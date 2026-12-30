extends SceneTree
## One actual native synthetic-input acceptance; no browser/hardware claim.
const Scene=preload("res://frontier_r62_duel_art_view.tscn")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Placement=preload("res://frontier_r72_duel_house_placement.gd")
var failures:Array[String]=[]
var result:Dictionary={"schema":"vc-r87-duel-native-camera-touch-proof/1","pass":false,"native_synthetic_input":true,"browser":false,"raster":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 result.merge({"pass":failures.is_empty(),"failures":failures},true)
 print("R87_DUEL_NATIVE_CAMERA_TOUCH_PROOF ",JSON.stringify(result));quit(0 if failures.is_empty() else 1)
func rays(v,old:MeshInstance3D)->Array:
 var b:AABB=old.mesh.get_aabb()
 var ray:Vector3=-v.camera.global_transform.basis.z
 var out:Array=[]
 for x:int in 9:
  for z:int in 9:
   var at:Vector3=old.to_global(Vector3(lerpf(b.position.x,b.end.x,float(x)/8.),b.position.y,lerpf(b.position.z,b.end.z,float(z)/8.)))
   out.append([Precinct.ray_hit(old.get_parent(),at,ray),v.stronghold_at(v.cell_at(at),at,ray)])
 return out
func clear(v,at:Vector2)->bool:
 return v.get_viewport().get_visible_rect().has_point(at) and not v._web72_exclusions().any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at))
func tap(v,at:Vector2):
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=at;e.pressed=down
  v._unhandled_input(e)
func settle(v):
 v.refresh(0.)
 for frame:int in 5:await process_frame
func choose_worker(v)->Dictionary:
 var g=v.sim
 for id:int in g.players[0].worker_ids:
  var a:Dictionary=g._actor(0,id,true)
  if a.is_empty() or a.cargo!=0 or a.mode=="build" or not v.units.has(id) or not v.units[id].visible or not v.visible_now(a.pos) or not g._visible(0,a.pos):continue
  var at:Vector2=v.camera.unproject_position(v.units[id].position+Vector3.UP*.52)
  if clear(v,at) and v.preview_worker_tap_direct_id(at)==id and v.preview_worker_tap_clear_ground(at):
   return {"id":id,"at":at}
 return {}
func plan_plot(v,worker:int)->Dictionary:
 var g=v.sim
 var entry:Vector2i=g.players[0].entry
 var old:=Vector2i(53,-6)
 var candidates:Array=[old]
 var rest:Array=g.map.area(entry,18)
 rest.sort_custom(func(a,b):return g.map.distance(a-entry)<g.map.distance(b-entry))
 for q:Vector2i in rest:
  if q!=old and g.map.distance(q-entry)>=g.map.yard_radius+2 and q not in g.map.seats[0].yards:candidates.append(q)
 var full_checks:int=0
 for q:Vector2i in candidates:
  var xy:Vector2=v.camera.unproject_position(v.where(q))
  if not clear(v,xy) or not Placement.inspect(v,worker,q,false).ok:continue
  full_checks+=1
  if Placement.inspect(v,worker,q,true).ok:return {"cell":q,"point":xy,"read_only_checks":full_checks}
  if full_checks>=12:break
 return {}
func run():
 root.size=Vector2i(1168,540)
 var v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.has_method("start_lab") and v.has_method("r84_sample_actual_pose"),"actual R87 script loaded"):finish();return
 v.title_new.pressed.emit()
 for i:int in 8:
  await process_frame
  if Scope.active_view(v):break
 v.set_process(false)
 if not check(Scope.active_view(v),"actual native 2P"):finish();return
 await settle(v)
 var camera:Dictionary=v.r87_tactical_camera_receipt
 result["camera"]=camera.duplicate(true)
 if not check(camera.get("applied",false) and camera.actual_visual_is_donor and camera.new_size<camera.old_size and camera.basis_unchanged and camera.new_castle_body[2]>camera.old_castle_body[2]*1.05,"actual closer native visible donor projection and preserved camera basis"):finish();return
 var actual:Dictionary=v.duel_detailed_keep.receipt(v)
 result["keep"]=actual.duplicate(true)
 if not check(actual.actual_visible_detail and actual.original_query_retained and actual.source_triangles==15600 and actual.actual_materials.size()==4,"actual same 15600-triangle HD keep and query"):finish();return
 var old:=v.keep_views[0].get_node("LicensedCompleteCastle") as MeshInstance3D
 var before:=rays(v,old)
 var mesh:Mesh=old.mesh;var pose:Transform3D=old.global_transform
 v.duel_detailed_keep._display(false)
 var fallback_same:bool=rays(v,old)==before and old.layers!=0 and old.mesh==mesh and old.global_transform.is_equal_approx(pose)
 v.duel_detailed_keep._display(true)
 if not check(fallback_same and rays(v,old)==before and old.layers==0 and old.mesh==mesh and old.global_transform.is_equal_approx(pose),"81 actual unchanged native query rays across original/donor render switch"):finish();return
 result["actual_query_ray_samples"]=before.size()
 var g=v.sim
 v.r84_sample_actual_pose()
 await create_timer(.30).timeout
 v.r84_sample_actual_pose()
 var chosen:=choose_worker(v)
 if not check(not chosen.is_empty(),"actual current direct worker classifier and unobscured point at new camera"):finish();return
 var id:int=chosen.id;var at:Vector2=chosen.at
 var oldbank:Array=g.bank(0)
 tap(v,at)
 await settle(v)
 var tr:Array=v.r84_touch_trace.duplicate(true)
 result["native_touch_trace"]=tr
 if not check(v.picked_units()==[id] and v.deck_category=="build" and v.compact_grid_want_open and v.compact_action_grid.is_visible_in_tree(),"actual direct native worker selection opens deck at tactical camera"):finish();return
 if not check(tr.size()>=2 and tr[-2].down and not tr[-1].down and tr[-2].own_direct_candidate.actor==id and tr[-2].owned_intent_after==id and tr[-1].picked_after==[id],"actual native R84 observation captured direct pick and selection"):finish();return
 var ix:int=v.grand_controls.actions.find("grand_house")
 if not check(ix>=0,"actual native original house action"):finish();return
 var house:Button=v.grand_controls.buttons[ix]
 if not check(is_instance_valid(house) and house.is_visible_in_tree() and not house.disabled and house.pressed.get_connections().size()>0 and v._web72_clip(house).has_area() and oldbank==g.bank(0),"actual native house action reachable and selection unpaid"):finish();return
 house.pressed.emit();await settle(v)
 if not check(v.pending=="housing" and oldbank==g.bank(0) and v.compact_grid_target_row.is_visible_in_tree(),"actual native house arm unpaid"):finish();return
 var plot:=plan_plot(v,id)
 if not check(not plot.is_empty(),"actual currently visible native legal house plot at closer camera"):finish();return
 var cell:Vector2i=plot.cell
 var at_plot:Vector2=plot.point
 var idx:int=g.sites.size()
 tap(v,at_plot)
 if not check(g.sites.size()==idx+1 and g.bank(0)==[oldbank[0],oldbank[1]-45,oldbank[2]] and v.pending.is_empty() and g.sites[idx].pos==cell and g.sites[idx].builder==id,"actual native projected ground gesture paid 45 wood"):finish();return
 result["paid"]={"worker":id,"cell":[cell.x,cell.y],"bank_before":oldbank,"bank_after":g.bank(0),"site":idx,"read_only_checks":plot.read_only_checks}
 for i:int in 400:
  if g.sites[idx].done:break
  g.advance_ticks(1)
 if not check(g.sites[idx].done,"actual native house completion"):finish();return
 result["complete"]={"tick":g.ticks,"capacity":g.worker_cap(0)}
 finish()
