extends SceneTree
## Future exact real native-context fixture only, not browser or phone.
## Actual source geometry, native view and semantic callback; enemy fixture
## is explicit native spawn, no direct HP/bank manipulation or fake result.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Bridge=preload("res://frontier_r75_six_semantic_context_bridge.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
var failures:Array[String]=[]
var serial:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish(detail:Dictionary):
 detail.merge({"pass":failures.is_empty(),"failures":failures,"scope":"real native R73 callback fixture only; enemy/own military spawned for controlled attack; no actual browser/phone gesture, no arrival/damage claim","browser":false,"public":false,"physical_touch":false})
 print("R75_SIX_SEMANTIC_CONTEXT_PROOF "+JSON.stringify(detail));quit(0 if failures.is_empty() else 1)
func req(b,p:Dictionary,type:String,at:Vector2,fields:Dictionary)->Dictionary:
 serial+=1
 var ids:Array=p.hud.selected.duplicate();ids.sort()
 var q:Dictionary={"schema":Bridge.SEMANTIC,"type":type,"session":p.session,"request_id":serial,"sequence":p.sequence,"tick":p.tick,"at":[at.x,at.y],"camera":b._camera_key(p.view),"selected":ids}
 q.merge(fields,true);return q
func at_row(b,p:Dictionary,row:Dictionary)->Vector2:return b._project(p.view,b._vec(row.world)+Vector3.UP*.52)
func box_candidate(b,p:Dictionary,view,filters:Array)->Dictionary:
 var old:Dictionary=b.semantic_frames.back()
 for row:Dictionary in p.actors:
  if row.seat!=0 or row.id not in filters:continue
  var point:=at_row(b,p,row)
  var rect:=Rect2(point-Vector2(7.,7.),Vector2(14.,14.))
  if b._box_hits_old(view,old,rect)!=[row.id] or b._box_hits_now(view,old,rect)!=[row.id]:continue
  var a:Vector2=rect.position;var z:Vector2=rect.end
  if not b._world_point(view,a) or not b._world_point(view,z):continue
  if (old.exclusions+b._world_input_exclusions()).any(func(r):return rect.intersects(Rect2(r[0],r[1],r[2],r[3]).grow(2.))):continue
  if [a,z].any(func(p2):var w:Vector3=b._ground(old.view,p2);return not w.is_finite() or not b._current_cell(view,old,view.cell_at(w))):continue
  return {"at":z,"fields":{"box_start":[a.x,a.y],"actor_ids":[row.id],"actor_rows":[{"id":row.id,"cell":row.cell,"world":row.world}]}}
 return {}
func multi_candidate(b,p:Dictionary,view,filters:Array)->Dictionary:
 var old:Dictionary=b.semantic_frames.back()
 var candidates:Array=p.actors.filter(func(r):return r.seat==0 and r.id in filters)
 for i:int in candidates.size():
  for j:int in range(i+1,candidates.size()):
   var a:=at_row(b,p,candidates[i]);var z:=at_row(b,p,candidates[j])
   var rect:=Rect2(a,z-a).abs().grow(6.)
   if rect.size.x<8. or rect.size.y<8.:continue
   var hits:Array=b._box_hits_old(view,old,rect)
   if hits.size()<2 or hits.size()>Bridge.MAX_BOX_ACTORS or not hits.all(func(id):return id in filters) or b._box_hits_now(view,old,rect)!=hits:continue
   if not b._world_point(view,rect.position) or not b._world_point(view,rect.end):continue
   if (old.exclusions+b._world_input_exclusions()).any(func(r):return rect.intersects(Rect2(r[0],r[1],r[2],r[3]).grow(2.))):continue
   if [rect.position,rect.end].any(func(p2):var w:Vector3=b._ground(old.view,p2);return not w.is_finite() or not b._current_cell(view,old,view.cell_at(w))):continue
   var rows:Array=[]
   for id:int in hits:
    var r:Dictionary=b._source_row(old,"actors",id)
    rows.append({"id":id,"cell":r.cell,"world":r.world})
   return {"at":rect.end,"fields":{"box_start":[rect.position.x,rect.position.y],"actor_ids":hits,"actor_rows":rows}}
 return {}
func pick_stock(b,p:Dictionary,view)->Dictionary:
 var old:Dictionary=b.semantic_frames.back()
 for row:Dictionary in old.stock_masks:
  if row.owner!=0 or row.kind not in [0,1] or row.left<=0:continue
  var cell:=Vector2i(row.cell[0],row.cell[1]);var at:Vector2=b._project(p.view,view.where(cell))
  if not b._world_point(view,at) or b._blocked(old.exclusions,at) or not b._current_cell(view,old,cell) or b._other_static_near(view,old,at,row.id):continue
  if b._neighbors_now(view,at,22.).size()>0:continue
  var ground:Vector3=b._ground(p.view,at);var ray:Vector3=-view.camera.global_transform.basis.z
  if not ground.is_finite() or view.cell_at(ground)!=cell or view.facility_at(ground,ray)>=0 or view.stronghold_at(cell,ground,ray)>=0 or view.hostile_tower_at(ground,ray)>=0 or view.hostile_hall_at(ground,ray)>=0:continue
  if old.stocks.any(func(x):return x.id!=row.id and x.owner==0 and x.left>0 and x.cell==row.cell):continue
  return {"at":at,"fields":{"target_id":row.id,"target_cell":row.cell,"target_world":row.world,"material":row.kind,"cell":row.cell}}
 return {}
func run():
 var view=Scene.instantiate();root.add_child(view);await process_frame
 if not check(view.start_lab(6,true),"starts exact six scene"):finish({});return
 view.set_process(false)
 if not check(Scope.active_view(view),"exact six scope"):finish({});return
 var bridge=Bridge.new(view,true)
 var p:Dictionary=bridge.snapshot()
 if not check(p.get("six_semantic_input",{}).get("schema")==Bridge.SEMANTIC,"new capability"):finish({});return
 var bank:Array=view.sim.bank(0)
 var workers:Array=p.actors.filter(func(r):return r.seat==0 and r.kind=="worker" and not r.has_cargo).map(func(r):return r.id)
 # Source-current rectangle selects original native actual units.
 var multi:=multi_candidate(bridge,p,view,workers)
 if not check(not multi.is_empty(),"actual multi-unit native box candidate"):finish({});return
 var group_box:Dictionary=bridge.dispatch(JSON.stringify(req(bridge,p,"box_select",multi.at,multi.fields)))
 if not check(group_box.accepted and group_box.semantic_input.actual_selected==multi.fields.actor_ids and view.picked_units().size()>=2,"actual multiple unit box selection"):finish({});return
 p=group_box.snapshot
 var pick:=box_candidate(bridge,p,view,workers)
 if not check(not pick.is_empty(),"actual source-native box candidate"):finish({});return
 var wrong:Dictionary=req(bridge,p,"box_select",pick.at,pick.fields.duplicate(true));wrong.actor_rows[0].cell[0]+=1
 check(not bridge.dispatch(JSON.stringify(wrong)).accepted and view.picked_units()==multi.fields.actor_ids,"wrong box pose rejected")
 p=bridge.snapshot()
 var box:Dictionary=bridge.dispatch(JSON.stringify(req(bridge,p,"box_select",pick.at,pick.fields)))
 if not check(box.accepted and box.semantic_input.actual_selected==pick.fields.actor_ids and view.picked_units()==pick.fields.actor_ids,"actual native box selection "+box.reason):finish({});return
 p=box.snapshot
 var stock:=pick_stock(bridge,p,view)
 if not check(not stock.is_empty(),"actual current raw food/wood target"):finish({"box":box.semantic_input});return
 var actor:int=pick.fields.actor_ids[0]
 var before:Dictionary=view.sim.people[actor].duplicate(true)
 var bad:=req(bridge,p,"gather_stock",stock.at,stock.fields.duplicate(true));bad.target_id=-1
 check(not bridge.dispatch(JSON.stringify(bad)).accepted and view.sim.people[actor]==before,"bad stock ID rejected without order")
 p=bridge.snapshot()
 var gather:Dictionary=bridge.dispatch(JSON.stringify(req(bridge,p,"gather_stock",stock.at,stock.fields)))
 if not check(gather.accepted and view.sim.people[actor].mode=="gather" and view.sim.people[actor].job==stock.fields.target_id and gather.semantic_input.actual_ordered==[actor],"actual native gather "+gather.reason):finish({"box":box.semantic_input});return
 # Find two clear current open cells separated on screen, then explicitly
 # spawn known military via native fixture API. Neither damage nor banking changed.
 var old:Dictionary=bridge.semantic_frames.back()
 var plots:Array[Vector2i]=[]
 for c:Vector2i in view.sim.map.area(view.sim.players[0].entry,14):
  if not view.sim._free(c) or not bridge._current_cell(view,old,c):continue
  var at:Vector2=bridge._project(old.view,view.where(c)+Vector3.UP*.52)
  var ground:Vector3=bridge._ground(old.view,at)
  if not bridge._world_point(view,at) or bridge._blocked(old.exclusions,at) or bridge._static_near(view,old,at) or not ground.is_finite() or not bridge._current_context_clear(view,ground,view.cell_at(ground),at) or not bridge._neighbors_now(view,at,40.).is_empty():continue
  if plots.size()==0 or bridge._project(old.view,view.where(plots[0])+Vector3.UP*.52).distance_to(at)>40.:plots.append(c)
  if plots.size()==2:break
 if not check(plots.size()==2,"current open native fixture plots"):finish({"box":box.semantic_input,"gather":gather.semantic_input});return
 var opponent:=-1
 for seat:int in view.sim.players.size():
  if not view.sim.allied(0,seat):opponent=seat;break
 var own:int=view.sim._spawn(0,"spear",plots[0]);view.sim.players[0].troop_ids.append(own)
 var enemy:int=view.sim._spawn(opponent,"spear",plots[1]);view.sim.players[opponent].troop_ids.append(enemy)
 view.refresh(0.)
 p=bridge.snapshot()
 var own_box:=box_candidate(bridge,p,view,[own])
 if not check(not own_box.is_empty(),"fixture own native box current"):finish({});return
 var select:Dictionary=bridge.dispatch(JSON.stringify(req(bridge,p,"box_select",own_box.at,own_box.fields)))
 if not check(select.accepted and view.picked_units()==[own],"fixture unit selected"):finish({});return
 p=select.snapshot
 var row:Dictionary=bridge._source_row(bridge.semantic_frames.back(),"actors",enemy)
 if not check(not row.is_empty(),"enemy currently visible actual source"):finish({});return
 var hit_point:=at_row(bridge,p,row)
 var fields:Dictionary={"target_id":row.id,"target_cell":row.cell,"target_world":row.world}
 var prior:Dictionary=view.sim.people[own].duplicate(true)
 bad=req(bridge,p,"attack_actor",hit_point,fields.duplicate(true));bad.target_id=own
 check(not bridge.dispatch(JSON.stringify(bad)).accepted and view.sim.people[own]==prior,"friendly attack rejected without order")
 p=bridge.snapshot()
 var hp:float=view.sim.people[enemy].hp
 var attack:Dictionary=bridge.dispatch(JSON.stringify(req(bridge,p,"attack_actor",hit_point,fields)))
 check(attack.accepted and attack.semantic_input.actual_ordered==[own] and view.sim.people[own].mode=="attack" and view.sim.people[own].attack=={"kind":"unit","id":enemy},"actual native attack order "+attack.reason)
 check(view.sim.people[enemy].hp==hp and view.sim.bank(0)==bank,"no direct HP/payment mutation by command")
 finish({"multi_box":group_box.semantic_input,"box":box.semantic_input,"gather":gather.semantic_input,"attack":attack.get("semantic_input",{}),"native_target_hp_unchanged_before_tick":view.sim.people[enemy].hp==hp})
