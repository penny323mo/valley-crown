extends SceneTree
var v
func _initialize():call_deferred("run")
func snap()->Dictionary:
 var d=v.r78_detailed_keep
 var rr:Dictionary=v.r78_detailed_keep_receipt()
 var foot:Array=v.sim.civic_keep_footprint(v.seat)
 var ray:Vector3=-v.camera.global_transform.basis.z
 var cells:Array=[];var actor_hits:Array=[];var part_bounds:Array=[]
 for part:MeshInstance3D in d.r278_parts:
  var box:AABB=part.mesh.get_aabb()
  var projections:Array=[]
  for local:Vector3 in d._corners(box):
   var world:Vector3=part.to_global(local);var cell:Vector2i=v.cell_at(world)
   var ground:Vector3=v.ground_on_screen(v.camera.unproject_position(world))
   cells.append({"in_footprint":cell in foot,"visible":d._current_cell(v,cell),"ray_query":v.stronghold_at(v.cell_at(ground),ground,ray),"cell":str(cell)})
   var xy:Vector2=v.camera.unproject_position(world);projections.append([xy.x,xy.y])
  part_bounds.append({"name":str(part.name),"surface_count":part.mesh.get_surface_count(),"projections":projections,"source_mesh_same":part.mesh==d.r278_source_mesh})
  for a:Dictionary in v.sim.people.values():
   if v.sim.map.distance(a.pos-v.sim.players[v.seat].keep)>10 or not d._current_cell(v,a.pos) or a.hp<=0. or not v.units.has(a.id):continue
   var u:Node3D=v.units[a.id]
   if not is_instance_valid(u) or not u.is_visible_in_tree():continue
   var at:Vector3=u.global_position+Vector3.UP*.52
   if part.mesh.get_aabb().intersects_segment(part.to_local(at),part.to_local(at-ray*10.))!=null:
    actor_hits.append({"id":a.id,"seat":a.seat,"old_occludes":d.Precinct.occludes_anchor(v.keep_views[v.seat],at,ray)})
 return {"tick":v.sim.ticks,"native_footprint_count":foot.size(),"r263":rr.r263_original_fort_masonry,"r278":rr.r278_authentic_round_shoulders,"holder_visible":is_instance_valid(d.r278_holder) and d.r278_holder.is_visible_in_tree(),"query_corners":cells,"actor_intersections":actor_hits,"parts":part_bounds}
func run():
 var path:="res://frontier_r78_native_detailed_keep.gd"
 var expected:="0f9a80c37089c6f2646e050a2c121b89d91e3cd3db6efe59fedda3ce522c72c7"
 if FileAccess.get_sha256(path)!=expected:
  print("R279_NATIVE_HOLD source SHA");quit(2);return
 var scene:=load("res://frontier_r51_spacing_view.tscn") as PackedScene
 if scene==null:print("R279_NATIVE_HOLD scene");quit(2);return
 v=scene.instantiate();root.add_child(v);await process_frame
 if v.get_script()==null or v.r78_detailed_keep.get_script().resource_path!=path or not v.start_lab(4,true):
  print("R279_NATIVE_HOLD scene identity");quit(2);return
 var started:=Time.get_ticks_msec()
 var rows:Array=[];var last:=-1
 while Time.get_ticks_msec()-started<35000:
  await process_frame
  if v.sim.ticks==last:continue
  last=v.sim.ticks
  if last<40:continue
  var d=v.r78_detailed_keep
  if is_instance_valid(d.r278_holder) or not d.r278_error.is_empty():
   rows.append(snap())
   if rows.size()>=3 or not d.r278_error.is_empty():break
 var ok:bool=not rows.is_empty() and rows[-1].r278.actual_current_count==2
 var actor_guard_witness:bool=false
 for row:Dictionary in rows:
  if not row.holder_visible:
   for a:Dictionary in row.actor_intersections:
    if not a.old_occludes:actor_guard_witness=true
 print("R279_NATIVE_RESULT "+JSON.stringify({"schema":"vc-r279-exact-isolated-readonly-native-observer/1","exact_candidate_sha":expected,"pass":ok,"actual_native_scene":true,"actual_render":false,"actor_occlusion_hide_witness":actor_guard_witness,"observations":rows,"elapsed_ms":Time.get_ticks_msec()-started,"public":false}))
 root.remove_child(v);v.queue_free()
 quit(0 if ok else 2)
