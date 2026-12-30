extends SceneTree
## Actual current native R136 private source body and material witness.
## Normal native start, one real production native move, original authored
## animation clip source samples. No fixture funds/units/positions/fog.
## Direct source attack sample is NOT a native committed combat event.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PINS={
 "frontier_r51_spacing_view.gd":"a174ed018e2483986bbd44ef213b55858ac69362166065bf0af16a7a061003a4",
 "frontier_r130_native_armored_spear.gd":"740dc6d6efa896e44ba7fe3c0e309d866e720edc83c21826832b0473c6eaff0b",
 "frontier_r133_armored_leather.gd":"eebe949a66edce1b7ff2cdf50e74831e824f9c4b8967a42e7db620ec7f50aad1",
 "frontier_r133_armored_leather_detail.gdshader":"4d638f8d997295f79c73a3651cb5f286202c1082e2e99b4d741330cbc5173060",
 "art/native-r130-actor-body/man-at-arms-skinned-body.bin":"b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6",
 "art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8",
 "art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98",
 "art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83",
 "art/frontier_donor/man-at-arms.glb":"bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468",
 "art/frontier_units/spearman-role-art.glb":"3fcaa584746aab8b6819324c23cd0cf63d6e4f85dd03a3d32f3d3b6492ae59ef",
 "art/frontier_units/spearman.glb":"b8c3771d00fe23903a1626f3b6f07ccc32157425c8a00b4f6eceb59a0e4bddc1"}
var v
var errors:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r136-native-private-armored-body/1","actual_raster":false,"actual_browser":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"source_attack_sample_not_combat":true}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:errors.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence["pass"]=errors.is_empty();evidence["failures"]=errors
 print("R136_NATIVE_PRIVATE_ARMORED_BODY_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if errors.is_empty() else 1)
func state()->Dictionary:
 var g=v.sim
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks}
func triangles(mesh:Mesh,slot:int)->int:return int(mesh.surface_get_arrays(slot)[Mesh.ARRAY_INDEX].size()/3)
func xy(p:Vector2i)->Array:return [p.x,p.y]
func same_pose_sk(sk:Skeleton3D)->Array:
 var a:Array=[]
 for i:int in sk.get_bone_count():a.append(sk.get_bone_global_pose(i))
 return a
func choose_actor()->int:
 var ids:Array=v.sim.people.keys();ids.sort()
 for id:int in ids:
  var a:Dictionary=v.sim.people[id]
  if a.kind=="spear" and a.seat==v.seat and a.hp>0. and v.visible_now(a.pos) and v.sim._visible(v.seat,a.pos) and v.units.has(id):return id
 return -1
func query_actor(actor:Node3D)->int:
 var point:Vector2=v.camera.unproject_position(actor.position+Vector3.UP*.52)
 return v.preview_worker_tap_direct_id(point)
func choose_move(id:int)->Dictionary:
 var g=v.sim;var pos:Vector2i=g.people[id].pos
 for c:Vector2i in g.map.area(pos,4):
  if g.map.distance(c-pos)<2 or not g._free(c) or not g._visible(v.seat,c) or not v.visible_now(c) or g.people.values().any(func(a):return a.hp>0. and a.pos==c):continue
  var world:Vector3=v.where(c)
  if v.camera.is_position_behind(world):continue
  var p:Vector2=v.camera.unproject_position(world)
  if not v.get_viewport().get_visible_rect().has_point(p) or v.cell_at(v.ground_on_screen(p))!=c or v.preview_worker_tap_direct_id(p)>=0 or not v.preview_worker_tap_clear_ground(p):continue
  return {"point":p,"cell":c}
 return {}
func run():
 for path:String in PINS:
  if not check(FileAccess.get_sha256("res://"+path)==PINS[path],"exact R136 source "+path):finish();return
 if not check("--r130-armored-spear-pilot" in OS.get_cmdline_user_args() and "--r133-armored-leather-pilot" in OS.get_cmdline_user_args(),"explicit double private opt-in"):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native four-seat opening"):finish();return
 v.set_process(false);v.refresh(0.)
 if not check(Scope.active_view(v),"actual current 4P native scope"):finish();return
 var id:=choose_actor()
 if not check(id>=0,"actual existing current own Warden spear from normal opening"):finish();return
 var g=v.sim;var actor:Node3D=v.units[id]
 v.pan(v.where(g.people[id].pos)-v.focus);v.refresh(0.)
 var pilot=v.r130_armored_spear
 var original:Dictionary=pilot._current(v,id)
 if not check(not original.is_empty(),"actual exact original native body/Skin/Head/selection/shield gate"):evidence["initial_gate"]=pilot.receipt(v);finish();return
 var old:MeshInstance3D=original.old;var old_mesh:Mesh=old.mesh;var anim:AnimationPlayer=original.anim;var sk:Skeleton3D=original.sk;var skin:Skin=old.skin;var shield:Node3D=original.shield;var selection:MeshInstance3D=original.selection
 var old_material:=old.get_active_material(0)
 var old_visible:=old.visible;var pose:Transform3D=old.transform
 var initial_query:=query_actor(actor)
 evidence["initial"]={"id":id,"tick":g.ticks,"cell":xy(g.people[id].pos),"actual_query":initial_query,"body_source":original.rig.scene_file_path,"actual_skin_binds":skin.get_bind_count(),"actual_native_body_triangles":[triangles(old_mesh,0),triangles(old_mesh,1)],"actual_shield_name":str(shield.name),"actual_clip":str(anim.current_animation)}
 print("R136_ARMOR_INITIAL "+JSON.stringify(evidence.initial))
 if not check(initial_query==id and old_visible and skin.get_bind_count()==25 and triangles(old_mesh,0)==4981 and triangles(old_mesh,1)==44,"actual prior exact native body/query"):finish();return
 # Bounded real native tick probes. No fake placement or actor movement.
 # Each staged current material decode uses a distinct actual process frame.
 for k:int in range(9):
  g.advance_ticks(26 if k==0 else 13)
  var stable:=state()
  v.refresh(0.)
  await process_frame
  if not check(state()==stable,"same tick actual native state unchanged during art probe"):finish();return
  var r:Dictionary=pilot.receipt(v)
  if r.current_rows.any(func(row):return row.id==id) or not r.error.is_empty() or not r.native_leather_semantic_source.error.is_empty():break
 var mounted:Dictionary=pilot.receipt(v)
 evidence["actual_current_after_mount"]=mounted
 print("R136_ARMOR_CURRENT "+JSON.stringify(mounted))
 if not check(mounted.current_rows.size()>0 and pilot.bound.has(id),"actual private authored body mounted: "+str(mounted.error)):finish();return
 var row:Dictionary=pilot.bound[id];var body:MeshInstance3D=row.new_body;var retained:MeshInstance3D=row.preserved
 var leather:Dictionary=mounted.native_leather_semantic_source
 if not check(leather.actual_current_bound and leather.actual_leather_triangles==349 and leather.actual_original_photo_detail_pixels==[2048,2048,2048],"actual current exact 349 leather semantic detail: "+str(leather.error)):finish();return
 if not check(body.mesh.get_surface_count()==3 and triangles(body.mesh,0)==2600 and triangles(body.mesh,1)==2384 and triangles(body.mesh,2)==349 and retained.mesh.get_surface_count()==1 and triangles(retained.mesh,0)==736,"actual authored 5333 body plus exact 648 hands +88 spear"):finish();return
 if not check(body.skin==skin and retained.skin==skin and body.get_node_or_null(body.skeleton)==sk and retained.get_node_or_null(retained.skeleton)==sk and body.transform==pose and retained.transform==pose and old.mesh==old_mesh and not old.visible and retained.get_active_material(0)==old_material and row.actor==actor and row.anim==anim and row.selection==selection and row.shield==shield and shield.is_visible_in_tree() and query_actor(actor)==initial_query,"actual same native rig, original mesh/props/selection/query and exact visible render descendants"):finish();return
 var idle:=str(anim.current_animation)
 if not check(idle=="idle","actual existing native idle clip after source mount"):finish();return
 var current_pose:=same_pose_sk(sk)
 anim.advance(.15)
 if not check(str(anim.current_animation)=="idle" and same_pose_sk(sk)!=current_pose,"actual existing native idle animation bone motion"):finish();return
 # Native real current selection/movement endpoint, one actual order only.
 var bank_before:Array=g.bank(v.seat)
 v.point(v.camera.unproject_position(actor.position+Vector3.UP*.52))
 if not check(v.picked_units()==[id] and g.bank(v.seat)==bank_before,"actual native original selection route and no debit"):finish();return
 v.refresh(0.)
 var move:=choose_move(id)
 if not check(not move.is_empty(),"actual current visible legal distinct native destination"):finish();return
 var start:Vector2i=g.people[id].pos;v.point(move.point)
 if not check(g.people[id].mode=="move" and g.people[id].goal==move.cell and g.bank(v.seat)==bank_before,"actual genuine native move command accepted, no debit"):finish();return
 var observed_walk:=false;var actual_walk_pose:=false
 for k:int in range(100):
  g.advance_ticks(1);v.refresh(.05)
  if not check(pilot.bound.has(id) and pilot.bound[id].new_body==body and body.skin==skin and v.units[id]==actor,"same actual mounted actor during real native move"):finish();return
  if str(anim.current_animation)=="walk":
   observed_walk=true;var old_pose:=same_pose_sk(sk);anim.advance(.04)
   if same_pose_sk(sk)!=old_pose:actual_walk_pose=true
  if g.people[id].pos==move.cell and g.people[id].mode=="idle":break
 if not check(g.people[id].pos==move.cell and start!=move.cell and observed_walk and actual_walk_pose,"actual original actor moved, current existing walk clips and same skinned body"):finish();return
 evidence["actual_move"]={"from":xy(start),"to":xy(move.cell),"tick":g.ticks,"actual_walk_bone_motion":actual_walk_pose}
 # A short real source animation sample on the same actual current actor.
 # No projectile/damage/target/spawn/order/bank injection; no combat claim.
 var before_attack:=state();var original_pose:=same_pose_sk(sk)
 var source_clip:=anim.get_animation("attack")
 if not check(source_clip!=null and source_clip.length>0.,"actual existing native authored attack clip exists"):finish();return
 anim.play("attack",0.0);anim.advance(minf(.20,source_clip.length*.35))
 var sample_a:=same_pose_sk(sk)
 anim.advance(minf(.12,source_clip.length*.20))
 var sample_b:=same_pose_sk(sk)
 if not check(str(anim.current_animation)=="attack" and sample_a!=original_pose and sample_b!=sample_a and state()==before_attack and body.skin==skin and retained.skin==skin,"actual original attack source bone motion, no native combat or gameplay mutation"):finish();return
 evidence["actual_attack_source_sample"]={"clip":"attack","length":source_clip.length,"phase":anim.current_animation_position,"actual_two_distinct_bone_poses":true,"native_combat_committed":false}
 anim.play("idle",0.0);anim.advance(.05)
 var before_reset:=state();var old_gear:Array=row.hidden.duplicate()
 pilot.reset()
 if not check(old.mesh==old_mesh and old.skin==skin and old.transform==pose and old.visible==old_visible and old.get_active_material(0)==old_material and original.anim==anim and selection.is_inside_tree() and shield.is_visible_in_tree() and (not is_instance_valid(body) or body.get_parent()==null) and (not is_instance_valid(retained) or retained.get_parent()==null) and state()==before_reset,"actual exact prior native visual/reset and model state"):finish();return
 for gear:Dictionary in old_gear:
  if not check(is_instance_valid(gear.node) and gear.node.visible==gear.was_visible,"actual exact prior wardrobe reset"):finish();return
 evidence["actual_prior_visual_restored"]=true
 finish()
