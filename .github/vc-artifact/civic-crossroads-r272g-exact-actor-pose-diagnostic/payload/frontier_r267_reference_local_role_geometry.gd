extends RefCounted
## Reference-only extraction of legal actual native source geometry, current
## authoritative pose, and exact comparisons. Not renderer path or public
## data. Typed catalog wire excludes all actual instance identity/pose.
const Catalog=preload("res://frontier_r267_cpu_role_catalog.gd")
const Terrain=preload("res://frontier_v22_current_terrain_authority.gd")
const Hall=preload("res://frontier_production_hall_art.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Architecture=preload("res://frontier_compact_production_architecture.gd")
var catalog=Catalog.new()

static func _chain(root:Node3D,node:Node3D)->Array:
 var stack:Array=[]
 var n:Node3D=node
 while n!=root:
  if n==null or n.top_level:return []
  stack.push_front(n.transform)
  n=n.get_parent() as Node3D
 return stack

static func _surfaces(m:MeshInstance3D)->Array:
 var rows:Array=[]
 for i:int in m.mesh.get_surface_count():
  if m.mesh is ArrayMesh and (m.mesh as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
  var a:Array=m.mesh.surface_get_arrays(i)
  if a.is_empty() or a[Mesh.ARRAY_VERTEX]==null or a[Mesh.ARRAY_NORMAL]==null:continue
  var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
  if vertices.size()!=normals.size():continue
  rows.append({"vertices":vertices,"normals":normals})
 return rows
static func _record(root:Node3D,m:MeshInstance3D)->Dictionary:
 if not is_instance_valid(m) or m.mesh==null:return {}
 var chain:=_chain(root,m)
 if chain.is_empty() and root!=m:return {}
 # Same original source geometry arrays, not simplified or invented shape.
 var faces:PackedVector3Array=Hall.mesh_faces(m)
 var source_contact:bool=m.layers!=0 and m.name not in ["FoundationContact","WornDoorApron","WornDoorApronMesh","StrongholdStoneCourt","PrecinctGround"]
 return {"chain":chain,"bounds":m.mesh.get_aabb(),"faces":faces,"surfaces":_surfaces(m),"source_contact":source_contact}

static func _transform_delta(a:Transform3D,b:Transform3D)->Dictionary:
 var d0:Vector3=(a.basis.x-b.basis.x).abs()
 var d1:Vector3=(a.basis.y-b.basis.y).abs()
 var d2:Vector3=(a.basis.z-b.basis.z).abs()
 var mx:=maxf(maxf(d0.x,maxf(d0.y,d0.z)),maxf(maxf(d1.x,maxf(d1.y,d1.z)),maxf(d2.x,maxf(d2.y,d2.z))))
 return {"basis_max_abs":mx,"origin_distance":a.origin.distance_to(b.origin)}
static func _keep_pose(v,p:Dictionary,holder:Node3D,m:MeshInstance3D)->Dictionary:
 # Native base holder source yaw from the exact map entry vector. Native
 # civic_mount sets castle body global transform using Curtain.seat_transform.
 var offset:Vector2=v.sim.map.world_position(p.entry-p.keep,v.CELL)
 var yaw:=atan2(offset.x,offset.y)
 var parent:=Transform3D(Basis.from_euler(Vector3(0.,yaw,0.)),v.where(p.keep))
 var desired:Transform3D=Curtain.seat_transform(v.sim.map,p.keep,p.entry,v.CELL)
 # Native global setter under parent stores local then recomposes. Keep
 # every multiplication explicit, no copied instance transform or tolerance.
 var local:=parent.affine_inverse()*desired
 var recomposed:=parent*local
 var exact_parent:bool=parent==holder.global_transform
 var exact_body:bool=recomposed==m.global_transform
 return {"root_pose":recomposed,"exact":exact_parent and exact_body,"parent_exact":exact_parent,"body_exact":exact_body,"desired_exact":desired==m.global_transform,"actual_local_exact":local==m.transform,"parent_delta":_transform_delta(parent,holder.global_transform),"body_delta":_transform_delta(recomposed,m.global_transform)}

static func _hall_pose(v,s:Dictionary,holder:Node3D)->Dictionary:
 # Actual native refined source chooses physical gate heading and optional
 # hierarchy scale. Product metadata identifies genuine chosen art variant,
 # never fabricates a world pose or expands real paid footprint.
 if not holder.has_meta("compact_architecture_paid_footprint") or holder.get_meta("compact_architecture_role","")!=s.kind:return {}
 var refined:bool=holder.get_meta("compact_architecture_refined",false)
 var turn:int=Architecture.heading(v.sim.map,v.sim.players[s.owner],refined and s.kind=="stable")
 if int(holder.get_meta("compact_architecture_turn",-1))!=turn:return {}
 var scale:=1.
 if holder.has_meta("compact_architecture_hierarchy_scale"):
  scale=float(Architecture.HIERARCHY_SCALE[s.kind])
  if float(holder.get_meta("compact_architecture_hierarchy_scale"))!=scale:return {}
 var yaw:=TAU*float(turn)/(6. if v.sim.map.hex else 4.)
 var root:=Transform3D(Basis.from_euler(Vector3(0.,yaw,0.)).scaled(Vector3.ONE*scale),v.where(s.pos))
 return {"root_pose":root,"exact":root==holder.global_transform,"actual_turn":turn,"actual_hierarchy_scale":scale,"body_delta":_transform_delta(root,holder.global_transform)}

func _role_compare(label:String,root:Node3D,mesh_nodes:Array,pose:Dictionary)->Dictionary:
 if pose.is_empty():return {"pass":false,"reason":"actual source pose unavailable","role":label}
 var records:Array=[];var vis:Array=[]
 for node:MeshInstance3D in mesh_nodes:
  var row:=_record(root,node)
  if not Catalog.valid_mesh(row):return {"pass":false,"reason":"actual source typed mesh unsupported","role":label}
  records.append(row);vis.append(node.visible)
 var seal:Dictionary=catalog.seal(label,records)
 if seal.is_empty():return {"pass":false,"reason":"typed roundtrip","role":label}
 var rows:Array=catalog.instantiate_cpu(seal.key,pose.root_pose,vis)
 if rows.size()!=mesh_nodes.size():return {"pass":false,"reason":"CPU instantiate","role":label}
 var exact:=true;var surfaces:=0;var triangles:=0;var chain_steps:=0;var mismatches:Array=[]
 for i:int in rows.size():
  var node:MeshInstance3D=mesh_nodes[i];var r:Dictionary=rows[i]
  var matched:bool=r.source_transform==node.global_transform and r.inverse==node.global_transform.affine_inverse() and r.bounds==node.mesh.get_aabb() and r.faces==Hall.mesh_faces(node) and r.cpu_surfaces==_surfaces(node) and r.visible==node.visible
  exact=exact and matched
  if not matched:mismatches.append({"mesh_ordinal":i,"transform_exact":r.source_transform==node.global_transform,"inverse_exact":r.inverse==node.global_transform.affine_inverse(),"bounds_exact":r.bounds==node.mesh.get_aabb(),"faces_exact":r.faces==Hall.mesh_faces(node),"surfaces_exact":r.cpu_surfaces==_surfaces(node),"visibility_exact":r.visible==node.visible,"world_delta":_transform_delta(r.source_transform,node.global_transform)})
  surfaces+=r.cpu_surfaces.size();triangles+=int(r.faces.size()/3);chain_steps+=records[i].chain.size()
 return {"pass":exact and pose.exact,"role":label,"typed_catalog_key":seal.key,"typed_catalog_bytes":seal.bytes,"typed_geometry_sha256":seal.source_sha256,"typed_roundtrip_exact":seal.typed_roundtrip_exact,"actual_source_meshes":rows.size(),"actual_source_surfaces":surfaces,"actual_source_triangles":triangles,"actual_local_chain_steps":chain_steps,"actual_reconstructed_meshes_exact":exact,"actual_authoritative_root_pose_exact":pose.exact,"actual_parent_pose_exact":pose.get("parent_exact",true),"actual_direct_desired_pose_exact":pose.get("desired_exact",true),"actual_native_local_pose_exact":pose.get("actual_local_exact",true),"actual_instance_pose_not_in_wire":true,"actual_native_root_delta":pose.get("body_delta",{}),"actual_native_parent_delta":pose.get("parent_delta",{}),"actual_mesh_mismatches":mismatches}

func compare(v)->Dictionary:
 if not Terrain.exact_map_scope(v,4) or not v.civic_ready or v.world.global_transform!=Transform3D.IDENTITY:return {"pass":false,"reason":"exact Timber4/current native world scope"}
 var out:Array=[];var ok:=true
 for p:Dictionary in v.sim.players:
  if not v.civic_full(p.seat) or p.hp<=0.:continue
  var holder:Node3D=v.keep_views[p.seat];var m:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
  if not is_instance_valid(m) or not m.is_visible_in_tree():return {"pass":false,"reason":"actual current keep source unavailable"}
  # Treat body itself as reusable root because current native civic_mount
  # sets its authored global transform; no instance-dependent local chain.
  var row:=_role_compare("keep:team"+str(p.team),m,[m],_keep_pose(v,p,holder,m))
  ok=ok and row.pass;out.append(row)
 for id:int in v.sim.sites.size():
  var s:Dictionary=v.sim.sites[id]
  if s.owner!=v.seat or not s.done or s.hp<=0. or not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos):continue
  if s.kind not in ["barracks","stable"]:return {"pass":false,"reason":"unsupported current site kind"}
  for c:Vector2i in v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):
   if not v.visible_now(c) or not v.sim._visible(v.seat,c):return {"pass":false,"reason":"not full current hull"}
  if not v.facilities.has(id) or not is_instance_valid(v.facilities[id].model):return {"pass":false,"reason":"actual paid source unavailable"}
  var holder:Node3D=v.facilities[id].model
  var row:=_role_compare(s.kind+":team"+str(v.sim.players[s.owner].team),holder,Hall.meshes(holder),_hall_pose(v,s,holder))
  ok=ok and row.pass;out.append(row)
 # No live player/world coordinates or mesh arrays exported in receipt.
 var catalog_bytes:=0
 for encoded:PackedByteArray in catalog.entries.values():catalog_bytes+=encoded.size()
 return {"pass":ok and not out.is_empty(),"actual_current_source_instances":out.size(),"actual_unique_role_source_prototypes":catalog.entries.size(),"actual_typed_catalog_bytes":catalog_bytes,"actual_instance_pose_records":out,"catalog_local_only":true,"public":false}
