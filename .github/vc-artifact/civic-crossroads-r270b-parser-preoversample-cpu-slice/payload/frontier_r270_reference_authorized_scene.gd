extends RefCounted
## Reference fixture bridge only. Seals exact local prototypes from legal
## actual current native source; all runtime instance transforms rebuilt.
const Slice=preload("res://frontier_r270_cpu_projection_actor_slice.gd")
const Scene=preload("res://frontier_r270_cpu_authorized_scene.gd")
const Ref=preload("res://frontier_r267_reference_local_role_geometry.gd")
const WoodRef=preload("res://frontier_r270_reference_wood_catalog.gd")
const Provider=preload("res://frontier_r265_terrain_bytes_provider.gd")
const Plans=preload("res://frontier_r270_cpu_gate_plans.gd")
const Crop=preload("res://frontier_r265_cpu_terrain_crop.gd")
const NativeCrop=preload("res://frontier_v22_current_terrain_authority.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Hall=preload("res://frontier_production_hall_art.gd")
var view=Slice.new()
var scene=Scene.new()
var provider=Provider.new()
var plans=Plans.new()
var last_reason:=""
func open(v,parent:Node)->bool:
 if not Crop.exact_map_scope(v,4) or not (v.compact_unified_mechanics_active() or v.compact_v4_product_match_active() or v.compact_v3_product_match_active()):return false
 var logical:Vector2i=Vector2i(v.get_viewport().get_visible_rect().size)
 var pv:Viewport=v.get_viewport()
 var native_window:Window=pv as Window
 if native_window==null:return false
 var physical:Vector2i=native_window.size
 var scale:Vector2=Vector2(physical)/Vector2(logical)
 var expected:=Transform2D(Vector2(scale.x,0.),Vector2(0.,scale.y),Vector2.ZERO)
 if pv.get_stretch_transform()!=expected or expected*Vector2(logical)!=Vector2(physical):return false
 if not view.open(parent,v.sim,logical,physical,pv.global_canvas_transform,v.realm_actor_lifecycle_enabled()):return false
 if view.viewport.get_stretch_transform()!=expected or view.viewport.get_visible_rect()!=pv.get_visible_rect() or view.viewport.global_canvas_transform!=pv.global_canvas_transform:return false
 scene.wood=WoodRef.build()
 if scene.wood==null or not provider.begin(view,4):return false
 plans.layout=view.sim.map;plans.cell_size=view.CELL;plans.atlas=provider.atlas
 return sync(v,0.)
func sync(v,delta:float)->bool:
 return view.refresh_sight() and view.sight_now==v.sight_now and view.sight_then==v.sight_then and view.set_camera(v.camera.projection,v.camera.global_transform,v.camera.size,v.camera.near,v.camera.far,v.camera.keep_aspect,v.camera.h_offset,v.camera.v_offset) and view.set_focus(v.focus) and view.advance_visual(delta)
func _seal(v)->bool:
 for p:Dictionary in v.sim.players:
  if not view.civic_full(p.seat) or p.hp<=0.:continue
  var m:MeshInstance3D=v.keep_views[p.seat].get_node_or_null("LicensedCompleteCastle")
  if m==null or not m.is_visible_in_tree():return false
  if not scene.register("keep:team"+str(p.team),[Ref._record(m,m)],false,[m.visible]):return false
 for id:int in v.sim.sites.size():
  var s:Dictionary=v.sim.sites[id]
  if not view.civic_current(s.pos) or not s.done or s.hp<=0. or s.get("ruined",false):continue
  if not view.full(v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))):continue
  if s.owner!=view.seat or s.kind!="barracks" or not v.facilities.has(id):return false
  var holder:Node3D=v.facilities[id].model
  if holder==null or not holder.is_visible_in_tree():return false
  var rows:Array=[];var visibility:Array=[]
  for m:MeshInstance3D in Hall.meshes(holder):
   rows.append(Ref._record(holder,m));visibility.append(m.visible)
  var g:Dictionary=v.civic_guard_tower.records.get(id,{})
  var court:bool=g.get("active",false) and g.has("compound") and g.get("compound_facts",{}).get("real_joint_witnesses",{}).size()==5
  if not court:return false # exact qualified garrison scope only, no guess
  if not scene.register("barracks:team"+str(v.sim.players[s.owner].team),rows,court,visibility):return false
 return true
func compare(v)->Dictionary:
 if not _seal(v) or not scene.assemble(view):return {"pass":false,"reason":"source catalog / current scope "+scene.reason}
 var ps:Array=[]
 for p:Dictionary in view.sim.players:
  if not view.civic_full(p.seat) or p.hp<=0.:continue
  var q:Dictionary=plans.plan(view,p.seat,scene._keep_pose(view,p))
  if not q.is_empty():ps.append(q)
 ps.sort_custom(func(a,b):return a.seat<b.seat)
 var ref:Dictionary=provider.reference_inputs(v)
 if ref.is_empty():return {"pass":false,"reason":"reference inputs unavailable"}
 var rows_equal:bool=ref.rows==scene.contact_rows
 var plans_equal:bool=ref.plans==ps
 var source:Dictionary=provider.reference_arrays(v)
 var actual:Dictionary=provider.arrays_from_current_sources(view,scene.contact_rows,ps)
 var hashes:Array=[]
 for k:String in Provider.KEYS:
  if not source.has(k) or not actual.has(k):return {"pass":false,"reason":"exact source array missing"}
  hashes.append({"key":k,"native":Provider.sha256(source[k]),"cpu":Provider.sha256(actual[k]),"exact":source[k]==actual[k]})
 var crop:Dictionary=Crop.snapshot_arrays(view,4,actual)
 var prior:Dictionary=NativeCrop.snapshot(v,4)
 var crop_equal:bool=crop.get("eligible",false) and prior==crop
 var actor_exact:=true;var actors:=0
 for row:Dictionary in scene.picker.actor_rows:
  if not v.units.has(row.id):actor_exact=false;continue
  var n:Node3D=v.units[row.id];actors+=1
  actor_exact=actor_exact and row.position==n.position and row.yaw==n.rotation.y and n.visible
 var camera_exact:bool=v.camera.get_camera_projection()==view.camera.get_camera_projection() and v.camera.get_camera_transform()==view.camera.get_camera_transform() and v.get_viewport().get_stretch_transform()==view.viewport.get_stretch_transform()
 for p:Vector2 in [Vector2.ZERO,Vector2(180.,120.),Vector2(view.viewport.size)/2.,Vector2(view.viewport.size)]:
  camera_exact=camera_exact and v.camera.project_ray_origin(p)==view.camera.project_ray_origin(p) and v.camera.project_ray_normal(p)==view.camera.project_ray_normal(p)
 return {"pass":rows_equal and plans_equal and hashes.all(func(x):return x.exact) and crop_equal and actor_exact and camera_exact,"actual_contact_rows":scene.contact_rows.size(),"actual_reference_rows":ref.rows.size(),"actual_contact_rows_exact":rows_equal,"actual_gate_plans_exact":plans_equal,"actual_gate_count":ps.size(),"actual_arrays":hashes,"actual_crop_exact":crop_equal,"actual_actor_count":actors,"actual_actor_pose_exact":actor_exact,"actual_camera_exact":camera_exact,"actual_candidate_viewport_3d_disabled":view.viewport.disable_3d,"actual_candidate_camera_only":view.viewport.get_child_count()==1,"scope":"isolated current reference compared; not standalone game","public":false}

static func _projected_bounds(v,row:Dictionary)->Rect2:
 var b:AABB=row.bounds;var t:Transform3D=row.source_transform
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 for x:float in [b.position.x,b.end.x]:
  for y:float in [b.position.y,b.end.y]:
   for z:float in [b.position.z,b.end.z]:
    var q:Vector2=v.camera.unproject_position(t*Vector3(x,y,z))
    lo=lo.min(q);hi=hi.max(q)
 return Rect2(lo,hi-lo)


func query_compare(v)->Dictionary:
 var pick=scene.picker
 if not pick.eligible:return {"pass":false,"reason":"CPU reconstructed picker unavailable"}
 var area:Rect2=v.get_viewport().get_visible_rect()
 var points:Dictionary={}
 # Coarse actual screen plus dense genuine current source projected bounds.
 for y:int in range(0,int(area.size.y),24):
  for x:int in range(0,int(area.size.x),24):points[Vector2(area.position+Vector2(x,y))]=true
 var regions:Array=[]
 for row:Dictionary in pick.keep_rows:regions.append(_projected_bounds(v,row.mesh))
 for body:Dictionary in pick.hall_rows:
  for row:Dictionary in body.mesh_rows:regions.append(_projected_bounds(v,row))
 for box:Rect2 in regions:
  var r:=box.grow(6.).intersection(area)
  for y:int in range(floori(r.position.y),ceili(r.end.y),4):
   for x:int in range(floori(r.position.x),ceili(r.end.x),4):points[Vector2(x,y)]=true
 for actor:Dictionary in pick.actor_rows:
  if not actor.visible or not actor.alive:continue
  var p:Vector2=v.camera.unproject_position(actor.position+Vector3.UP*.52)
  if area.has_point(p):
   for off:Vector2 in [Vector2.ZERO,Vector2(3,0),Vector2(-3,0),Vector2(0,3),Vector2(0,-3),Vector2(8,0),Vector2(-8,0)]:points[p+off]=true
 var stats:Dictionary={"keep_hit":0,"keep_miss":0,"hall_hit":0,"hall_miss":0,"direct_hit":0,"direct_miss":0,"keep_occluded":0,"keep_clear":0,"hall_occluded":0,"hall_clear":0}
 var mismatches:Array=[];var n:=0
 var ray:Vector3=-v.camera.global_transform.basis.z
 for p:Vector2 in points:
  if not area.has_point(p):continue
  n+=1
  var ground:Vector3=v.ground_on_screen(p);var cell:Vector2i=v.cell_at(ground)
  var keep:int=v.stronghold_at(cell,ground,ray);var keep_cpu:int=pick.stronghold_at(view,view.cell_at(view.ground_on_screen(p)),view.ground_on_screen(p),-view.camera.global_transform.basis.z)
  var site:int=v.facility_at(ground,ray);var site_cpu:int=pick.facility_at(view,view.ground_on_screen(p),-view.camera.global_transform.basis.z)
  var actor:int=v.preview_worker_tap_direct_id(p);var actor_cpu:int=pick.direct_actor(view,p)
  stats["keep_hit" if keep>=0 else "keep_miss"]+=1
  stats["hall_hit" if site>=0 else "hall_miss"]+=1
  stats["direct_hit" if actor>=0 else "direct_miss"]+=1
  if keep!=keep_cpu or site!=site_cpu or actor!=actor_cpu:mismatches.append({"screen":[p.x,p.y],"native":[keep,site,actor],"cpu":[keep_cpu,site_cpu,actor_cpu]})
  for k:Dictionary in pick.keep_rows:
   var native_box:=Precinct.ray_hit(v.keep_views[k.id],ground,ray)
   if native_box!=pick.keep_box_hit(k.id,ground,ray):mismatches.append({"source_keep_historical_box":k.id,"screen":[p.x,p.y]})
   var m:MeshInstance3D=v.keep_views[k.id].get_node("LicensedCompleteCastle") as MeshInstance3D
   var native_distance:float=v.triangle_hit(m,ground-ray*10.,ground)
   var cpu_distance:float=pick.keep_triangle_distance(k.id,ground-ray*10.,ground)
   if native_distance!=cpu_distance:mismatches.append({"source_keep_current_triangle":k.id,"screen":[p.x,p.y],"native":native_distance,"cpu":cpu_distance})
  for h:Dictionary in pick.hall_rows:
   var native:=Hall.hit(v.facilities[h.id].model,ground,ray)
   if native!=pick.hall_hit(h.id,ground,ray):mismatches.append({"source_hall":h.id,"screen":[p.x,p.y]})
 for a:Dictionary in pick.actor_rows:
  if a.seat!=v.seat or not a.alive or not a.visible:continue
  var at:Vector3=a.position+Vector3.UP*.52
  for k:Dictionary in pick.keep_rows:
   var m:MeshInstance3D=v.keep_views[k.id].get_node("LicensedCompleteCastle") as MeshInstance3D
   var native:bool=v.triangle_hit(m,at-ray*10.,at)<INF
   stats["keep_occluded" if native else "keep_clear"]+=1
   if native!=pick.keep_occludes(k.id,at,ray):mismatches.append({"keep_occlusion":k.id,"actor":a.id})
  for h:Dictionary in pick.hall_rows:
   var native:=Hall.occludes(v.facilities[h.id].model,at,ray)
   stats["hall_occluded" if native else "hall_clear"]+=1
   if native!=pick.hall_occludes(h.id,at,ray):mismatches.append({"hall_occlusion":h.id,"actor":a.id})
 # The actual native rectangle method applies UI selection only. Compare
 # same CPU pose rows and original gesture classifier, no physical raw
 # gesture claim. Actual model guard is checked by outer fixture.
 var rects:Array=[area,Rect2(area.position,area.size*.42),Rect2(area.end-Vector2(3,3),Vector2(2,2))]
 for a:Dictionary in pick.actor_rows:
  if a.seat!=v.seat or not a.alive or not a.visible:continue
  var p:Vector2=v.camera.unproject_position(a.position+Vector3.UP*.52)
  if area.has_point(p):rects.append(Rect2(p-Vector2(2,2),Vector2(4,4)))
 var rect_matches:=0
 for r:Rect2 in rects:
  var ids:Array=pick.rectangle(view,r)
  v.select_rectangle(r)
  if ids==v.picked_units():rect_matches+=1
  else:mismatches.append({"rectangle":[r.position.x,r.position.y,r.size.x,r.size.y],"native":v.picked_units().duplicate(),"cpu":ids})
 # Receipt only actual counts/hash, not raw source geometry.
 var keep_triangles:=0
 for k:Dictionary in pick.keep_rows:keep_triangles+=int(k.mesh.faces.size()/3)
 var hall_triangles:=0
 for h:Dictionary in pick.hall_rows:
  for m:Dictionary in h.mesh_rows:hall_triangles+=m.faces.size()/3
 return {"pass":mismatches.is_empty() and n>0 and stats.keep_hit>0 and stats.keep_miss>0 and stats.direct_hit>0 and stats.direct_miss>0 and (pick.hall_rows.is_empty() or (stats.hall_hit>0 and stats.hall_miss>0)),"actual_query_count":n,"actual_current_keeps":pick.keep_rows.size(),"actual_current_halls":pick.hall_rows.size(),"actual_cpu_keep_triangles":keep_triangles,"actual_cpu_hall_triangles":hall_triangles,"actual_current_actor_rows":pick.actor_rows.size(),"stats":stats,"actual_rectangle_method_samples":rects.size(),"actual_rectangle_exact":rect_matches,"mismatches":mismatches,"actual_reference_geometry_required":true,"full_context_input_claim":false,"public":false}
