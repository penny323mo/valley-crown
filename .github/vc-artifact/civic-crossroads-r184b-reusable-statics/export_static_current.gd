extends RefCounted
## Actual R164 typed live holders only. No world geometry, no hidden map export.
## Reusable normalized per-kind sample, not identical every procedural variant.
const ASSET_CAP:=12*1024*1024
const TOTAL_CAP:=40*1024*1024
const MAX_MESHES:=200
const MAX_INSTANCES:=300
var rows:Array=[]
var holds:Array=[]
var seen:Dictionary={}
var total:=0
var out:=""
var credit_pins:Dictionary={}
func _init(path:String,pins:Dictionary):
 out=path;credit_pins=pins
func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _full(v,cells:Array)->bool:
 if cells.is_empty():return false
 for c:Vector2i in cells:
  if not _current(v,c):return false
 return true
func _vec(p:Vector3)->Array:return [p.x,p.y,p.z]
func _mask(v,a:AABB)->bool:
 # All potentially intersected square cells, conservative boundary inclusion.
 if v.sim.map.hex:return false
 var m:float=v.CELL
 var x0:=ceili(a.position.x/m-.5-.00001);var x1:=floori(a.end.x/m+.5+.00001)
 var z0:=ceili(a.position.z/m-.5-.00001);var z1:=floori(a.end.z/m+.5+.00001)
 if x1-x0>80 or z1-z0>80:return false
 for z:int in range(z0,z1+1):
  for x:int in range(x0,x1+1):
   if not _current(v,Vector2i(x,z)):return false
 return true
func _roots(r:Array)->Array:
 var result:Array=[]
 for node:Variant in r:
  if not is_instance_valid(node) or not node is Node3D or not node.is_visible_in_tree():continue
  if node is MeshInstance3D or node is MultiMeshInstance3D:result.append(node)
  for q:Node in node.find_children("*","MeshInstance3D",true,false):
   if (q as MeshInstance3D).is_visible_in_tree():result.append(q)
  for q:Node in node.find_children("*","MultiMeshInstance3D",true,false):
   if (q as MultiMeshInstance3D).is_visible_in_tree():result.append(q)
 return result
func _material(m:Material)->Dictionary:
 if not m is StandardMaterial3D:
  return {"ok":false,"reason":"actual nonstandard material requires explicit port","resource":m.resource_path if m!=null else ""}
 var sm:=m as StandardMaterial3D
 var textures:Array=[]
 for key:String in ["albedo_texture","normal_texture","roughness_texture","metallic_texture","ao_texture","emission_texture"]:
  var t:Texture2D=sm.get(key)
  if t!=null:textures.append({"slot":key,"resource_path":t.resource_path,"width":t.get_width(),"height":t.get_height()})
 return {"ok":true,"material":sm.duplicate(false),"source":sm.resource_path,"uv1_triplanar":sm.uv1_triplanar,"uv1_world_triplanar":sm.uv1_world_triplanar,"uv1_scale":_vec(sm.uv1_scale),"vertex_color_use_as_albedo":sm.vertex_color_use_as_albedo,"vertex_color_is_srgb":sm.vertex_color_is_srgb,"cull_mode":int(sm.cull_mode),"transparency":int(sm.transparency),"textures":textures}
func _portable_uv(a:Array,src:StandardMaterial3D,local:Transform3D)->Array:
 # Same strict dominant-axis transport approach as R181b/c. World-triplanar
 # uses normalized local asset coordinates, not original absolute map phase.
 # This is explicitly NOT triplanar blend equivalence; source port required.
 var ps:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
 var ns:PackedVector3Array=a[Mesh.ARRAY_NORMAL] if a[Mesh.ARRAY_NORMAL] is PackedVector3Array else PackedVector3Array()
 if ps.is_empty() or ns.size()!=ps.size():return []
 var copy:Array=a.duplicate(true)
 var uv:=PackedVector2Array();uv.resize(ps.size())
 var tangents:=PackedFloat32Array();tangents.resize(ps.size()*4)
 var tr:Transform3D=local if src.uv1_world_triplanar else Transform3D.IDENTITY
 var normal_basis:Basis=tr.basis.inverse().transposed()
 var scale:Vector3=src.uv1_scale;var off:Vector3=src.uv1_offset
 for i:int in ps.size():
  var point:Vector3=tr*ps[i]
  var n:Vector3=(normal_basis*ns[i]).normalized()
  var u:=Vector3.RIGHT;var w:=Vector3.UP
  if absf(n.y)>=maxf(absf(n.x),absf(n.z)):
   uv[i]=Vector2(point.x*scale.x+off.x,point.z*scale.z+off.z);w=Vector3.BACK
  elif absf(n.x)>=absf(n.z):
   uv[i]=Vector2(point.z*scale.z+off.z,point.y*scale.y+off.y);u=Vector3.BACK
  else:uv[i]=Vector2(point.x*scale.x+off.x,point.y*scale.y+off.y)
  var lu:Vector3=tr.basis.inverse()*u
  var lv:Vector3=tr.basis.inverse()*w
  var nn:Vector3=ns[i].normalized()
  var tangent:Vector3=(lu-nn*nn.dot(lu)).normalized()
  if tangent.length_squared()<.9 or not uv[i].is_finite():return []
  tangents[i*4]=tangent.x;tangents[i*4+1]=tangent.y;tangents[i*4+2]=tangent.z;tangents[i*4+3]=1. if nn.cross(tangent).dot(lv)>=0. else -1.
 copy[Mesh.ARRAY_TEX_UV]=uv;copy[Mesh.ARRAY_TANGENT]=tangents
 for i:int in copy.size():
  if i!=Mesh.ARRAY_TEX_UV and i!=Mesh.ARRAY_TANGENT and copy[i]!=a[i]:return []
 return copy
func _add(v,holder:Node3D,mesh:Mesh,world:Transform3D,local:Transform3D,materials:Array,info:Dictionary,source_name:String)->bool:
 if mesh==null or not _mask(v,world*mesh.get_aabb()):info.reason="source geometry not entirely current";return false
 if info.meshes>=MAX_MESHES:info.reason="mesh cap";return false
 var bbox:AABB=local*mesh.get_aabb()
 if bbox.position.length()>45. or bbox.end.length()>45.:info.reason="nonlocal geometry or oversized asset";return false
 var copy:=ArrayMesh.new()
 for i:int in mesh.get_surface_count():
  # Godot 4.6 BoxMesh/PrimitiveMesh has no ArrayMesh surface_get_primitive_type.
  # Actual engine primitive mesh surface arrays are triangle geometry; verify
  # complete exact index/vertex triples below, no invented topology.
  var primitive:int=Mesh.PRIMITIVE_TRIANGLES
  if mesh is ArrayMesh:primitive=(mesh as ArrayMesh).surface_get_primitive_type(i)
  elif not mesh is PrimitiveMesh:info.reason="unsupported actual Mesh subtype "+mesh.get_class();return false
  if primitive!=Mesh.PRIMITIVE_TRIANGLES:info.reason="nontriangle source";return false
  var arr:Array=mesh.surface_get_arrays(i)
  if arr.is_empty() or not arr[Mesh.ARRAY_VERTEX] is PackedVector3Array or arr[Mesh.ARRAY_VERTEX].is_empty():info.reason="missing exact source triangles";return false
  var exact_indices:Variant=arr[Mesh.ARRAY_INDEX]
  var exact_count:int=exact_indices.size() if exact_indices is PackedInt32Array and not exact_indices.is_empty() else arr[Mesh.ARRAY_VERTEX].size()
  if exact_count<=0 or exact_count%3!=0:info.reason="actual source not complete triangle triples";return false
  if exact_indices is PackedInt32Array:
   for ix:int in exact_indices:
    if ix<0 or ix>=arr[Mesh.ARRAY_VERTEX].size():info.reason="actual source index outside vertex array";return false
  if arr[Mesh.ARRAY_BONES]!=null and arr[Mesh.ARRAY_BONES].size()>0:info.reason="skinned static source";return false
  var mat:Dictionary=_material(materials[i])
  if not mat.ok:info.reason=mat.reason;return false
  var normalized:StandardMaterial3D=mat.material
  if mat.uv1_triplanar or mat.uv1_world_triplanar:
   arr=_portable_uv(arr,materials[i] as StandardMaterial3D,local)
   if arr.is_empty():info.reason="actual triplanar UV transport failed";return false
   normalized.uv1_triplanar=false;normalized.uv1_world_triplanar=false
   normalized.uv1_scale=Vector3.ONE;normalized.uv1_offset=Vector3.ZERO
   info.requires_material_port=true
   mat["only_uv_and_tangent_changed"]=true
   mat["dominant_axis_local_transport_not_shader_equivalence"]=true
  elif not mat.textures.is_empty() and (not arr[Mesh.ARRAY_TEX_UV] is PackedVector2Array or arr[Mesh.ARRAY_TEX_UV].size()!=arr[Mesh.ARRAY_VERTEX].size()):
   info.reason="actual ordinary textured source missing UV";return false
  copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
  if copy.get_surface_count()!=i+1:info.reason="actual static surface append count";return false
  copy.surface_set_material(i,normalized)
  mat.erase("material");mat.erase("ok")
  info.materials.append(mat)
  var indices:Variant=arr[Mesh.ARRAY_INDEX]
  info.triangles+=int(indices.size()/3) if indices is PackedInt32Array and not indices.is_empty() else int(arr[Mesh.ARRAY_VERTEX].size()/3)
 var child:=MeshInstance3D.new();child.name="ActualStaticMesh_%03d"%info.meshes;child.mesh=copy;holder.add_child(child);child.transform=local
 info.meshes+=1
 info.source_meshes.append({"node":source_name,"mesh_resource":mesh.resource_path,"local_bounds":[_vec(bbox.position),_vec(bbox.size)]})
 return true
func _build(v,roots:Array,anchor:Vector3,yaw:float)->Dictionary:
 var holder:=Node3D.new();holder.name="ActualReusableLocalStatic"
 var base:=Transform3D(Basis(Vector3.UP,yaw),anchor)
 var inv:Transform3D=base.affine_inverse()
 var info:Dictionary={"ok":false,"reason":"","meshes":0,"triangles":0,"instances":0,"source_meshes":[],"materials":[],"requires_material_port":false}
 var nodes:Array=_roots(roots)
 if nodes.is_empty():holder.free();info.reason="no actual visible source mesh";return info
 for q:Node3D in nodes:
  if q is MeshInstance3D:
   var node:=q as MeshInstance3D
   if node.mesh==null:continue
   if node.skin!=null:holder.free();info.reason="unexpected static skinned mesh";return info
   var mats:Array=[]
   for i:int in node.mesh.get_surface_count():mats.append(node.get_active_material(i))
   if not _add(v,holder,node.mesh,node.global_transform,inv*node.global_transform,mats,info,node.name):
    holder.free();return info
  elif q is MultiMeshInstance3D:
   var node:=q as MultiMeshInstance3D;var mm:MultiMesh=node.multimesh
   if mm==null or mm.mesh==null:continue
   if mm.use_colors or mm.use_custom_data or mm.transform_format!=MultiMesh.TRANSFORM_3D:
    holder.free();info.reason="multimesh color/custom requires exact port";return info
   var count:int=mm.visible_instance_count if mm.visible_instance_count>=0 else mm.instance_count
   var mats:Array=[]
   for i:int in mm.mesh.get_surface_count():mats.append(node.material_override if node.material_override!=null else mm.mesh.surface_get_material(i))
   for i:int in count:
    if info.instances>=MAX_INSTANCES:holder.free();info.reason="instance cap";return info
    var world:Transform3D=node.global_transform*mm.get_instance_transform(i)
    if not _add(v,holder,mm.mesh,world,inv*world,mats,info,node.name+"#"+str(i)):
     holder.free();return info
    info.instances+=1
 if info.meshes==0 or info.triangles<=0:holder.free();info.reason="empty geometry";return info
 info.ok=true;info.holder=holder
 return info
func _emit(v,key:String,roots:Array,cell:Vector2i,yaw:float,id:int,detail:Dictionary)->void:
 if seen.has(key):return
 if not _current(v,cell):return
 var data:Dictionary=_build(v,roots,v.where(cell),yaw)
 if not data.ok:
  holds.append({"key":key,"source_id":id,"tick":v.sim.ticks,"reason":data.reason});return
 var holder:Node3D=data.holder
 var doc:=GLTFDocument.new();var state:=GLTFState.new()
 var err:int=doc.append_from_scene(holder,state)
 if err!=OK:holder.free();holds.append({"key":key,"source_id":id,"tick":v.sim.ticks,"reason":"actual GLTF append failed "+str(err)});return
 var glb:PackedByteArray=doc.generate_buffer(state);holder.free();data.erase("holder")
 if glb.is_empty() or glb.size()>ASSET_CAP or total+glb.size()>TOTAL_CAP:
  holds.append({"key":key,"source_id":id,"tick":v.sim.ticks,"reason":"actual GLB empty or byte cap", "observed_bytes":glb.size()});return
 var file:String=key.replace(":","-")+".glb"
 var path:String=out.path_join(file)
 if FileAccess.file_exists(path):holds.append({"key":key,"reason":"output already exists"});return
 var f:=FileAccess.open(path,FileAccess.WRITE)
 if f==null:holds.append({"key":key,"reason":"output open failed"});return
 f.store_buffer(glb);f.close();total+=glb.size()
 data.merge({"key":key,"category":"static","file":file,"bytes":glb.size(),"sha256":FileAccess.get_sha256(path),"actual_reusable_audit":false,"requires_independent_glb_and_license_audit":true,"world_geometry":false,"source_license_pins":credit_pins,"source_id":id,"source_tick":int(v.sim.ticks),"scope":"private current actual assembled local-origin asset; one observed variant, not map stock geometry exact for every stock","yaw_normalized":yaw,"dynamic_pose_required":true,"detail":detail},true)
 data.erase("ok");data.erase("reason");rows.append(data);seen[key]=true
func capture(v,label:String)->void:
 if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim.map.hex:return
 var g=v.sim
 # only original finite three material kinds. Stone is iron appearance, no
 # new economy type or fabricated remaining quantities.
 for st:Dictionary in g.stock:
  if st.kind not in [0,1,2] or st.left<=0 or not v.resource_views.has(st.id) or not _current(v,st.pos):continue
  if st.has("farm_site") or st.has("woodlot_site"):continue
  if not g.map.stock_mask.has(st.pos) or not _full(v,g.map.stock_mask[st.pos]):continue
  _emit(v,"stock:"+str(st.kind),v.resource_views[st.id],st.pos,0.,st.id,{"label":label,"kind":st.kind,"variant_scope":"observed single real stock art; remaining amounts live only","source_origin_not_exported":true})
 for id:int in g.outposts.size():
  var flag:Dictionary=g.outposts[id]
  if not _current(v,flag.pos) or not v.seen_flags.has(id) or v.seen_flags[id]!=flag.owner or not v.flags.has(id):continue
  var node:Node3D=v.flags[id]
  var shape:="central" if id==0 else "outer"
  var owner:int=flag.owner
  var team:int=g.players[owner].team if owner>=0 else -1
  _emit(v,"flag:"+shape+":owner:"+str(owner),v.flag_pieces[id],flag.pos,node.global_rotation.y,id,{"label":label,"shape":shape,"actual_owner":owner,"actual_owner_team":team,"yaw_from_actual_holder":true})
 # Candidate explicit current full physical footprints only. Old licensed
 # castle/site art source, no unqualified new R183 substitution.
 for p:Dictionary in g.players:
  if p.hp<=0. or not v.keep_views.has(p.seat) or not _current(v,p.keep):continue
  if not g.has_method("civic_keep_footprint") or not _full(v,g.civic_keep_footprint(p.seat)):continue
  var node:Node3D=v.keep_views[p.seat]
  _emit(v,"keep:"+str(p.team),[node],p.keep,node.global_rotation.y,p.seat,{"label":label,"team":p.team,"yaw_from_actual_holder":true})
 for id:int in g.sites.size():
  var s:Dictionary=g.sites[id]
  if float(s.get("hp",0.))<=0. or not v.facilities.has(id) or not _current(v,s.pos):continue
  if not _full(v,g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))):continue
  var f:Dictionary=v.facilities[id]
  var node:Node3D=f.model if s.done else f.foundation
  if not is_instance_valid(node) or not node.is_visible_in_tree():continue
  var team:int=g.players[s.owner].team
  _emit(v,"site:"+s.kind+":"+str(team)+":"+("complete" if s.done else "construction"),[node],s.pos,node.global_rotation.y,id,{"label":label,"team":team,"kind":s.kind,"complete":s.done,"yaw_from_actual_holder":true})
func finish()->Dictionary:
 return {"schema":"vc-r184-static-source-candidate/1","rows":rows,"holds":holds,"total_bytes":total,"public_admission":false,"actual_static_catalog_admission":false,"complete_role_coverage":false,"stone_economy_exists":false,"scope":"only sampled actual current holders at actual checkpoints; no hidden world positions; existing source pins require independent per-asset license linkage"}
