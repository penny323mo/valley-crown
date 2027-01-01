extends RefCounted
## Bounded normal-native337 ground-only current composition. No new route,
## query, collision or paid-cell authority. The visual slots are siblings of
## the actual building holders, never part of any selectable model.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Compact=preload("res://frontier_compact_production_architecture.gd")
const Cobble=preload("res://frontier_r106_native_cobblestone.gd")
const ShaderSource=preload("res://frontier_native_six_workyards.gdshader")
const SOURCE_PINS={"barracks":"9ca9d9bcae9351937a7b13a0ea2ed5a0255fdd22712eb1e0a24b1b396f624fcf","stable":"4539422edfadb091a1394f16952b0a0013b075e7a91a0fe4f70b4e69a2fb7694"}
const MAX_VISIBLE:=2
const Y:=.009
var slots:Array[Dictionary]=[]
var source_ok:Dictionary={}
var held:Dictionary={}
var model_id:=0
var last_tick:=-1
var last_focus:=Vector3(INF,INF,INF)
var last_zoom:=-1.
var last_sight:=PackedByteArray()
var last_frame:=-1
var gate_reason:="waiting"

func scope(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and Scope.active_view(v) and v.get_tree().current_scene==v and v.sim.open_identity==Scope.Model.PARALLEL_MODEL_ID and v.sim.map.get_script()==Scope.Geometry and v.sim.map.mirror_layout_id==Scope.Geometry.CANDIDATE_ID and v.sim.map.width==337 and v.sim.map.hex and not v.sim.r218_identity() and not v.sim.large_identity() and not v.r_native_six_practice_mode() and is_instance_valid(v.world) and v.world.global_transform.is_equal_approx(Transform3D.IDENTITY)

func _maps(v)->Dictionary:
 var g=v.r142_ground
 if not g.receipt(v).get("native_r102_original_scan_cartway",false) or g.atlas.source_manifest_sha!=Scope.Geometry.MANIFEST_SHA or g.atlas.primary_count!=18 or g.land.material_override!=g.current:return {}
 var cobble:Dictionary=v.r142_keep.r296_cobble.textures
 var t:Dictionary={"pavers":cobble.get("diff"),"pavers_normal":cobble.get("normal"),"pavers_arm":cobble.get("arm"),"earth":v.r70_native_hd.textures.get("earth_diff"),"earth_normal":g.normals.get("r82_track_normal"),"sight_cells":v.sight_texture}
 for key:String in ["pavers","pavers_normal","pavers_arm","earth","earth_normal"]:
  var tex:Texture2D=t[key]
  if tex==null or tex.get_size()!=Vector2(2048.,2048.):return {}
 for k:String in ["diff","normal","arm"]:
  if not cobble[k].resource_name.contains(Cobble.PINS[k].sha):return {}
 if g.current.get_shader_parameter("track_photo")!=t.earth or g.current.get_shader_parameter("r82_track_normal")!=t.earth_normal or g.current.get_shader_parameter("sight_cells")!=t.sight_cells:return {}
 return t

func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _actors_clear(v,cells:Array)->bool:
 # These are entirely current-authorized cells. No hidden actor determines
 # any exposed cosmetic state. Ordinary troops and workers are untouched.
 for a:Dictionary in v.sim.people.values():
  if a.hp>0. and a.pos in cells and _current(v,a.pos):return false
 return true
func _screen(v,p:Vector3)->bool:return not v.camera.is_position_behind(p) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(p))

func _paid(v,id:int)->Dictionary:
 if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return {}
 var g=v.sim;var s:Dictionary=g.sites[id]
 if s.owner!=v.seat or s.kind not in ["barracks","stable"] or not s.done or s.hp<=0. or s.get("ruined",false) or s.get("legacy_pad",false):return {}
 var f:Dictionary=v.facilities[id];var h:Node3D=f.model
 if not is_instance_valid(h) or h==f.foundation or h.get_parent()!=v.world or not h.is_visible_in_tree() or not h.get_meta("compact_architecture_paid_footprint",false) or h.get_meta("compact_architecture_role","")!=s.kind or not h.get_meta("compact_architecture_refined",false) or not h.global_position.is_equal_approx(v.where(s.pos)) or not _screen(v,h.global_position):return {}
 var body:=h.get_node_or_null("AuthenticStoneDrillHall" if s.kind=="barracks" else "AuthenticShelteredStable") as MeshInstance3D
 if not is_instance_valid(body) or not body.is_visible_in_tree() or body.mesh==null:return {}
 # Godot gives later sibling instances unique runtime labels. Use the
 # exact native factory role/paid/refined metadata above and real semantic
 # source child meshes, not the first sibling's decorative holder label.
 if s.kind=="stable":
  for name_:String in ["AuthenticThreeStallFrontPanels","AuthenticThreeStallStrawThresholds"]:
   var part:=body.get_node_or_null(NodePath(name_)) as MeshInstance3D
   if not is_instance_valid(part) or not part.is_visible_in_tree() or part.mesh==null:return {}
 else:
  var portal:=h.get_node_or_null("AuthenticStoneGuardPortal") as MeshInstance3D
  if not is_instance_valid(portal) or not portal.is_visible_in_tree() or portal.mesh==null:return {}
 var count:int=19 if s.kind=="barracks" else 31
 var cells:Array=g.site_footprint(s.kind,s.pos,false)
 if cells.size()!=count or g.role_masks[s.kind].size()!=count or not g.role_masks[s.kind].all(func(c):return s.pos+c in cells):return {}
 for c:Vector2i in cells:
  if not _current(v,c) or not g.blockers.has(c) or g.map.static_solid[g.map.index(c)]!=0 or g.map.artery_cells.has(c) or int(g.map.stock_cover.get(g.map.index(c),0))>0 or g.live_flag_stock_at(c):return {}
 if not _actors_clear(v,cells):return {}
 if not source_ok.has(s.kind):source_ok[s.kind]=FileAccess.get_sha256("res://art/settlement/"+s.kind+".glb")==SOURCE_PINS[s.kind]
 if not source_ok[s.kind]:return {}
 var forward:Vector3=h.global_transform.basis.z.normalized();var scale:Vector3=h.global_transform.basis.get_scale()
 if absf(forward.y)>.001 or absf(scale.x-scale.z)>.001 or scale.x<.99 or scale.x>1.12:return {}
 # Actual mounted door-facing axis and the existing canonical four-yard
 # physical proportions; surface is clipped/feathered to paid hex cells.
 var shape:=Vector3(1.62,1.18,1.05) if s.kind=="barracks" else Vector3(2.,1.05,1.08)
 return {"key":"site:"+str(id),"kind":s.kind,"id":id,"cells":cells.duplicate(),"origin":h.global_position,"forward":Vector2(forward.x,forward.z),"shape":shape*scale.x,"holder":h,"body":body,"original_mesh":body.mesh,"original_pose":body.global_transform,"original_h_pose":h.global_transform,"mode":1 if s.kind=="barracks" else 2}

func _gate(v)->Dictionary:
 gate_reason="actual current own gate not ready"
 var g=v.sim;var p:Dictionary=g.players[v.seat]
 if p.hp<=0. or not v.r142_keep.current_visible_detail(v) or not v.keep_views.has(v.seat) or g.map.home_muster_cells[v.seat].size()!=24 or g.map.artery_paths[v.seat].size()!=3:return {}
 if not g.map.artery_paths[v.seat].all(func(path):return not path.is_empty() and path[0]==p.entry):return {}
 var h:Node3D=v.keep_views[v.seat];var old:MeshInstance3D=v.r142_keep.original
 if not is_instance_valid(old) or old.get_parent()!=h or old.name!="LicensedCompleteCastle" or old.mesh!=v.r142_keep.original_mesh or not _screen(v,h.global_position):return {}
 var keep:Array=g.civic_keep_footprint(v.seat)
 if keep.size()!=60 or not keep.all(func(c):return _current(v,c)):return {}
 var door:Vector3=old.to_global(Vector3(0.,0.,1.99));door.y=0.
 var entry:Vector3=v.where(p.entry);var along:Vector3=(entry-door).normalized();var length:float=entry.distance_to(door)
 if length<.9 or length>4.2 or old.global_transform.basis.z.normalized().dot(along)<.96:return {}
 var drive:Array=g.map.home_muster_cells[v.seat]
 if not p.entry in drive:return {}
 var centreline:Array[Vector2i]=[]
 for i:int in 65:
  var c:Vector2i=v.cell_at(door.lerp(entry,float(i)/64.))
  if not _current(v,c) or (c not in keep and c not in drive):return {}
  if c not in centreline:centreline.append(c)
 if centreline.is_empty() or centreline[-1]!=p.entry:return {}
 # Connection must reach the existing arterial start, but paint ONLY
 # original currently-clear nearby muster cells outside the old keep/roads.
 # A narrow gate connector may legitimately hold when no such cell exists.
 var allowed:Array[Vector2i]=[]
 for c:Vector2i in centreline:
  for q:Vector2i in g.map.area(c,1):
   if q in allowed or q in keep or q not in drive or g.map.artery_cells.has(q) or not _current(v,q) or not g._free(q) or not v.r142_ground.atlas.can_walk(q) or int(g.map.stock_cover.get(g.map.index(q),0))>0 or g.live_flag_stock_at(q):continue
   allowed.append(q)
 if allowed.is_empty() or allowed.size()>8 or not _actors_clear(v,allowed):gate_reason="no clear visible non-road gate support";return {}
 # Require actual support adjacent to the existing entry/road and actual
 # keep boundary, not isolated ornamental patches in the muster region.
 if not allowed.any(func(c):return g.map.distance(c-p.entry)<=1) or not allowed.any(func(c):return keep.any(func(q):return g.map.distance(c-q)==1)):gate_reason="gate contact chain held";return {}
 gate_reason="exact gate/entry and non-road support"
 return {"key":"gate","kind":"gate","id":-1,"cells":allowed,"origin":door,"forward":Vector2(along.x,along.z),"shape":Vector3(.86,length*.56,length*.5),"holder":h,"body":old,"original_mesh":old.mesh,"original_pose":old.global_transform,"original_h_pose":h.global_transform,"mode":0}

# Every mesh is precisely the same native Voronoi hex triangles at y=.009,
# with per-vertex distance-to-exterior feather (no new material atlas).
func _mesh(v,plan:Dictionary)->ArrayMesh:
 var tile:Array[Vector2]=Occupancy.vertices(v.sim.map);var cells:Array=plan.cells;var edges:Array=[]
 for c:Vector2i in cells:
  var at:Vector3=v.where(c);var o:=Vector2(at.x,at.z)
  for i:int in tile.size():
   var a:Vector2=tile[i];var b:Vector2=tile[(i+1)%tile.size()]
   var outside:Vector2=o+(a+b)*.625
   if v.cell_at(Vector3(outside.x,0.,outside.y)) not in cells:edges.append([o+a,o+b])
 if edges.is_empty():return null
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for c:Vector2i in cells:
  var at:Vector3=v.where(c);var o:=Vector2(at.x,at.z)
  for i:int in tile.size():
   for q:Vector2 in [o,o+tile[i],o+tile[(i+1)%tile.size()]]:
    var d:float=INF
    for row:Array in edges:
     d=minf(d,q.distance_to(Geometry2D.get_closest_point_to_segment(q,row[0],row[1])))
    st.set_color(Color(1.,1.,1.,clampf(d/.36,0.,1.)));st.set_normal(Vector3.UP);st.add_vertex(Vector3(q.x,Y,q.y))
 st.index()
 var mesh:=st.commit()
 if mesh==null or mesh.get_surface_count()!=1 or mesh.surface_get_array_index_len(0)!=cells.size()*18:return null
 return mesh

func _hide_all():
 for row:Dictionary in slots:
  if is_instance_valid(row.node):row.node.hide()

func reset():
 for row:Dictionary in slots:
  if is_instance_valid(row.node):row.node.hide();row.node.queue_free()
 slots.clear();source_ok.clear();held.clear();model_id=0;last_tick=-1;last_focus=Vector3(INF,INF,INF);last_zoom=-1.;last_sight.clear();last_frame=-1;gate_reason="waiting"

func _same(a:Dictionary,b:Dictionary)->bool:
 return a.key==b.key and a.cells==b.cells and a.mode==b.mode and a.origin.is_equal_approx(b.origin) and a.forward.is_equal_approx(b.forward) and a.shape.is_equal_approx(b.shape) and a.holder==b.holder and a.body==b.body and a.original_mesh==b.original_mesh and a.original_pose.is_equal_approx(b.original_pose) and a.original_h_pose.is_equal_approx(b.original_h_pose)

func _assign(v,row:Dictionary,plan:Dictionary,maps:Dictionary)->bool:
 var node:MeshInstance3D=row.node
 var mat:ShaderMaterial=row.material
 if row.get("plan",{}).is_empty() or not _same(row.plan,plan):
  var mesh:=_mesh(v,plan)
  if mesh==null:return false
  node.mesh=mesh;row.mesh=mesh;row.plan=plan
 for key:String in maps:mat.set_shader_parameter(key,maps[key])
 mat.set_shader_parameter("origin",Vector2(plan.origin.x,plan.origin.z));mat.set_shader_parameter("forward",plan.forward);mat.set_shader_parameter("shape",plan.shape);mat.set_shader_parameter("yard_mode",plan.mode)
 for key:String in maps:
  if mat.get_shader_parameter(key)!=maps[key]:return false
 if node.material_override!=mat or node.mesh!=row.mesh:return false
 row.maps=maps.duplicate();node.show();return true

func retire(v)->void:
 # Visibility or context loss cannot wait behind other optional stages.
 if not scope(v) or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or v.rally_mode or not v.touch.positions.is_empty():_hide_all();last_tick=-1;return
 var maps:=_maps(v)
 for row:Dictionary in slots:
  if not is_instance_valid(row.node) or not row.node.visible:continue
  var p:Dictionary=row.get("plan",{})
  var actual:Dictionary={} if p.is_empty() else (_gate(v) if p.mode==0 else _paid(v,p.id))
  if actual.is_empty() or not _same(p,actual) or maps.is_empty() or row.maps!=maps:row.node.hide();last_tick=-1

func tick(v)->bool:
 if not scope(v):_hide_all();last_tick=-1;return false
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or v.rally_mode or not v.touch.positions.is_empty():_hide_all();last_tick=-1;return false
 var maps:=_maps(v)
 if maps.is_empty():_hide_all();last_tick=-1;return false
 if last_tick==v.sim.ticks and last_focus==v.focus and last_zoom==v.camera.size and last_sight==v.sight_now:return false
 last_tick=v.sim.ticks;last_focus=v.focus;last_zoom=v.camera.size;last_sight=v.sight_now.duplicate()
 var plans:Array[Dictionary]=[]
 for id:int in v.sim.sites.size():
  var p:=_paid(v,id)
  if not p.is_empty() and held.get(p.key,-1)!=p.holder.get_instance_id():plans.append(p)
 plans.sort_custom(func(a,b):return a.origin.distance_squared_to(v.focus)<b.origin.distance_squared_to(v.focus) if not is_equal_approx(a.origin.distance_squared_to(v.focus),b.origin.distance_squared_to(v.focus)) else a.id<b.id)
 if plans.size()>MAX_VISIBLE:plans.resize(MAX_VISIBLE)
 var gate:=_gate(v)
 if plans.size()<MAX_VISIBLE and not gate.is_empty() and held.get(gate.key,-1)!=gate.holder.get_instance_id():plans.append(gate)
 # Hide now-invalid rows before admitting any new source. Two live mesh
 # nodes/materials total; retired slots keep their last exact mesh for return.
 for row:Dictionary in slots:
  if not plans.any(func(p):return not row.get("plan",{}).is_empty() and _same(row.plan,p)):row.node.hide()
 var frame:int=Engine.get_process_frames()
 for plan:Dictionary in plans:
  var found:Dictionary={}
  for row:Dictionary in slots:
   if not row.get("plan",{}).is_empty() and _same(row.plan,plan):found=row;break
  if not found.is_empty():
   if not _assign(v,found,plan,maps):found.node.hide();held[plan.key]=plan.holder.get_instance_id()
   continue
  if last_frame==frame:continue
  # One local mesh build/frame, no GPU texture upload or large map allocation.
  for row:Dictionary in slots:
   if not row.node.visible and not plans.any(func(p):return not row.get("plan",{}).is_empty() and _same(row.plan,p)):found=row;break
  if found.is_empty() and slots.size()<MAX_VISIBLE:
   var node:=MeshInstance3D.new();node.name="NativeSixLocalWorkyard";node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;node.hide();v.world.add_child(node)
   var mat:=ShaderMaterial.new();mat.shader=ShaderSource;node.material_override=mat
   found={"node":node,"material":mat};slots.append(found)
  if not found.is_empty():
   last_frame=frame
   if not _assign(v,found,plan,maps):found.node.hide();held[plan.key]=plan.holder.get_instance_id()
   # Next frame can admit the second candidate even if native tick frozen.
   last_tick=-1
   return true
 return false

func receipt(v)->Dictionary:
 var out:Array=[]
 if scope(v):
  for row:Dictionary in slots:
   if row.get("plan",{}).is_empty() or not is_instance_valid(row.node) or not row.node.is_visible_in_tree() or row.node.mesh!=row.mesh or row.node.material_override!=row.material:continue
   var p:Dictionary=row.plan;var actual:Dictionary=_gate(v) if p.mode==0 else _paid(v,p.id)
   if actual.is_empty() or not _same(p,actual) or row.maps!=_maps(v):continue
   out.append({"key":p.key,"kind":p.kind,"actual_support_cells":p.cells.map(func(c):return [c.x,c.y]),"actual_triangles":int(row.mesh.surface_get_array_index_len(0)/3),"same_original_query":p.body.mesh==p.original_mesh and p.body.global_transform.is_equal_approx(p.original_pose),"actual_original_2k_maps":5,"actual_current_sight_bound":row.material.get_shader_parameter("sight_cells")==v.sight_texture})
 return {"schema":"vc-native337-local-settlement-workyards/1","actual_visible":out,"actual_mesh_slots":slots.size(),"max_visible":MAX_VISIBLE,"gate_reason":gate_reason,"geometry_query_or_model_changed":false,"actual_raster_verified":false}
