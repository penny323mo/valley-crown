extends SceneTree
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const Route=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Gate=preload("res://frontier_current_timber_military_stance_route_gate.gd")
const GeometryScope=preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd")
var h
var v
var checks:int=0
var failures:Array=[]
var raw_rows:Array=[]
var screens:Array=[]
var actual_receipt:Dictionary={}
var phase:String
var out:String
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("CHECK ",checks," ",ok," ",msg)
 if not ok:failures.append(msg);push_error(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1800)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw_button(b:Button,tag:String)->bool:
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled and root.get_visible_rect().encloses(b.get_global_rect()),"actual current enabled native button "+tag):return false
 var native:Rect2=b.get_global_rect();var physical:Rect2=root.get_stretch_transform()*native
 if not ck(native.size.x>40 and native.size.y>40,"native button nontrivial geometry "+tag):return false
 raw_rows.append({"name":b.name,"label":b.text,"native_rect":[native.position.x,native.position.y,native.size.x,native.size.y],"physical_point":[physical.get_center().x,physical.get_center().y],"native_physical_touch":true})
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=physical.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func raw(name_:String)->bool:
 return await raw_button(v.find_child(name_,true,false) as Button,name_)
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return Route.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and Route.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended native title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func capture(label:String)->bool:
 await frames()
 var image:=root.get_texture().get_image()
 if not ck(image!=null and not image.is_empty(),"actual original native visible viewport "+label):return false
 var path:String=out+"/"+label+".png"
 if not ck(image.save_png(path)==OK,"actual native viewport PNG "+label):return false
 screens.append({"file":label+".png","sha256":FileAccess.get_sha256(path),"width":image.get_width(),"height":image.get_height(),"native_not_webgpu":true})
 return true
func files()->Dictionary:
 var a:Dictionary={};var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func open_new(ver:int,name_:String)->bool:
 if not await raw("NewPockets4"):return false
 if not ck(is_instance_valid(v.find_child("CrossroadsNewStandard",true,false)) and is_instance_valid(v.find_child("CrossroadsNewTimber",true,false)),"actual unchanged original standard/Timber choices"):return false
 var new_button:=v.find_child("CrossroadsNewStance",true,false) as Button
 if not ck(is_instance_valid(new_button)==Gate.enabled(),"new explicit mode appears only with private native gate"):return false
 if Gate.enabled() and not await capture("actual-explicit-new-title-picker"):return false
 if not await raw(name_):return false
 var settled:bool=await wait_for(ready)
 var model=v.sim
 var observe:Dictionary={"requested_version":ver,"ready":settled,"title_active":v.title_active,"transition_pending":v.transition_pending,"opening_pending":v.opening_frame_pending,"pocket_busy":v.pocket_busy,"hero_pending":v.hero_route_pending,"lab_ready":v.lab_ready,"lab_error":v.lab_error,"gate":Gate.enabled(),"native_model_script":model.get_script().resource_path if model!=null else "","native_bot_script":v.bots.get_script().resource_path if v.bots!=null else "","native_version":Versions.version(v.bots),"geometry_scope_exact":GeometryScope.exact(model) if model!=null else false,"native_tick":model.ticks if model!=null else -1,"ridge_reason":v.crossroads_ridge.reason,"civic_ready":v.civic_ready,"landscape_mounted":is_instance_valid(v.product_landscape)}
 if not actual_receipt.has("opening_observations"):actual_receipt["opening_observations"]=[]
 actual_receipt.opening_observations.append(observe)
 print("ACTUAL_OPENING_OBSERVER ",JSON.stringify(observe))
 if not settled:await capture("actual-new-opening-hold-original")
 if not ck(settled,"actual native opening settled"):return false
 if not ck(Versions.version(v.bots)==ver and v.sim.players.size()==4 and v.sim.map.radius==128 and v.sim.map.width==257 and not v.sim.map.hex and v.sim.current_military_stance_scope()==(ver==Versions.STANCE) and Versions.controller(v.sim,v.bots),"actual exact new/old model, controller and same square4 geometry"):return false
 if not ck(v.civic_ready and v.gateway_art_ready and v.ash_bastion_ready and is_instance_valid(v.product_landscape) and v.product_landscape.get_script().resource_path=="res://frontier_v19_timber_gate_forecourt.gd" and v.product_landscape.apron_initialized,"actual native known Timber architecture/gate terrain mounted without fake model"):return false
 return true
func choose_actor(kind:String)->int:
 for id:int in v.sim.people:
  var a:Dictionary=v.sim.people[id]
  if a.seat!=0 or a.kind!=kind or a.hp<=0 or not v.units.has(id) or not v.units[id].visible or not v.visible_now(a.pos):continue
  var pos:Vector3=v.units[id].global_position+Vector3.UP*.52
  if v.camera.is_position_behind(pos):continue
  var q:Vector2=v.camera.unproject_position(pos)
  if not root.get_visible_rect().has_point(q):continue
  var blocked:bool=false
  for b:Node in v.find_children("*","Button",true,false):
   if b.is_visible_in_tree() and b.get_global_rect().has_point(q):blocked=true;break
  if blocked:continue
  var p:Vector2=root.get_stretch_transform()*q
  raw_rows.append({"name":"actual-native-current-world-select","kind":kind,"actor":id,"native_point":[q.x,q.y],"physical_point":[p.x,p.y]})
  for down:bool in [true,false]:
   var e:=InputEventScreenTouch.new();e.index=0;e.position=p;e.pressed=down
   Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
  await frames()
  if not ck(v.picked_units()==[id],"actual trusted native selected exact actor "+str(id)):return -1
  return id
 ck(false,"no genuine current visible native actor point "+kind);return -1
func page_to(name_:String)->bool:
 for i:int in 4:
  var b:=v.find_child(name_,true,false) as Button
  if is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled:return true
  var opener:=v.find_child("CompactGridReopen",true,false) as Button
  if is_instance_valid(opener) and opener.is_visible_in_tree() and not opener.disabled:
   if not await raw_button(opener,"actual native open deck"):return false
   continue
  var next:=v.find_child("NextCommandPage",true,false) as Button
  if is_instance_valid(next) and next.is_visible_in_tree() and not next.disabled:
   if not await raw_button(next,"actual native next command page"):return false
   continue
  break
 return ck(false,"actual native command not physically reachable "+name_)
func pause_now()->bool:
 if not v.match_paused:
  if not await raw_button(v.pause_ui.open_button,"actual native Pause"):return false
 return ck(await wait_for(func():return v.match_paused and not v.pocket_busy),"actual paused native authoritative state")
func save_now(ver:int)->Dictionary:
 if not v.match_paused:
  if not ck(await wait_for(func():return v.bots.next_tick>v.sim.ticks and v.bots.committed.is_empty()),"actual ordinary AI stable native save boundary before Pause"):return {}
 if not await pause_now():return {}
 var s=Versions.slot(ver,4);var before:Dictionary=files()
 if not await raw("SavePocketMatch") or not await raw("ConfirmPocketAction"):return {}
 if not ck(await wait_for(func():return not v.pocket_busy and v.pocket_last_save.get("ok",false)),"actual confirmed native slot Save"):return {}
 var disk:Dictionary=s.read_verified()
 if not ck(disk.ok and not disk.text.is_empty() and FileAccess.file_exists(s.slot_path()),"actual verified stored correct native typed envelope"):return {}
 var decoded:Dictionary=Versions.view(ver).decode(disk.text)
 if not ck(decoded.ok and Versions.version(decoded.bot)==ver and decoded.model.ticks==v.sim.ticks and decoded.current==v.sight_now and decoded.explored==v.sight_then,"actual stored/still-paused native model and full fog exact"):return {}
 return {"slot":s.slot_path(),"key":s.slot_key(),"sha256":FileAccess.get_sha256(s.slot_path()),"text_sha256":disk.text.sha256_text(),"tick":v.sim.ticks,"before":before,"after":files(),"current_sha256":v.sight_now.hex_encode().sha256_text(),"explored_sha256":v.sight_then.hex_encode().sha256_text()}
func title_now()->bool:
 if not await pause_now() or not await raw("ReturnPocketTitle") or not await raw("ConfirmPocketAction"):return false
 return ck(await wait_for(func():return v.title_active and not v.pocket_busy and not v.transition_pending),"actual native confirmed Return title")
func write_phase()->bool:
 if not ck(not Gate.enabled(),"native optional stance route default off"):return false
 if not await open_new(Versions.TIMBER,"CrossroadsNewTimber"):return false
 if not ck(not is_instance_valid(v.find_child("CurrentMilitaryStop",true,false)) and not is_instance_valid(v.find_child("CurrentMilitaryDefend",true,false)),"original Timber controls do not expose optional stance"):return false
 var old:Dictionary=await save_now(Versions.TIMBER)
 if old.is_empty():return false
 actual_receipt["old"]=old
 if not await title_now():return false
 Gate.qa_native_stance_enabled=true
 if not ck(Gate.enabled(),"explicit isolated native QA mode enabled only in ordinary route"):return false
 if not await open_new(Versions.STANCE,"CrossroadsNewStance"):return false
 var worker:int=await choose_actor("worker")
 if worker<0:return false
 var b:=v.find_child("CurrentMilitaryStop",true,false) as Button;var b2:=v.find_child("CurrentMilitaryDefend",true,false) as Button
 if not ck(is_instance_valid(b) and is_instance_valid(b2) and (not b.is_visible_in_tree() or b.disabled) and (not b2.is_visible_in_tree() or b2.disabled),"native selected worker cannot see or execute stance controls"):return false
 var own:int=await choose_actor("spear")
 if own<0:return false
 if not await page_to("CurrentMilitaryStop"):return false
 if not await capture("actual-current-military-stance-controls"):return false
 if not await raw("CurrentMilitaryStop"):return false
 var a:Dictionary=v.sim.people[own]
 if not ck(a.has("military_stance") and a.military_stance.kind=="stop" and a.pos==a.military_stance.anchor and a.path.is_empty(),"actual selected owned model STOP executed by native raw button"):return false
 if not await page_to("CurrentMilitaryDefend") or not await raw("CurrentMilitaryDefend"):return false
 if not ck(a.has("military_stance") and a.military_stance.kind=="defend" and v.sim._stance_inside(a.military_stance.anchor,a.pos),"actual selected owned model DEFEND executed by native raw button"):return false
 var new_save:Dictionary=await save_now(Versions.STANCE)
 if new_save.is_empty():return false
 if not ck(old.slot!=new_save.slot and old.key!=new_save.key and FileAccess.get_sha256(old.slot)==old.sha256 and v.sim.people[own].military_stance.kind=="defend","new actual stance save distinct old slot bytes untouched"):return false
 actual_receipt.merge({"old":old,"new":new_save,"actor":own,"anchor":[a.military_stance.anchor.x,a.military_stance.anchor.y],"kind":"defend","actual_old_storage_preserved":true},true)
 if not await capture("actual-new-stance-saved-native-paused"):return false
 return true
func continue_ver(ver:int)->bool:
 if not await raw("ContinuePockets4"):return false
 if not ck(await wait_for(func():return is_instance_valid(v.find_child("CrossroadsContinueVersion"+str(ver),true,false))),"actual native explicit Continue picker"):return false
 if not await raw("CrossroadsContinueVersion"+str(ver)):return false
 return ck(await wait_for(ready) and v.match_paused and Versions.version(v.bots)==ver and Versions.controller(v.sim,v.bots),"actual native cold selected typed mode restored and paused")
func cold_phase()->bool:
 Gate.qa_native_stance_enabled=true
 if not ck(Gate.enabled(),"actual independent process explicit native QA mode on"):return false
 var old_slot=Versions.slot(Versions.TIMBER,4);var new_slot=Versions.slot(Versions.STANCE,4)
 var old_hash:String=FileAccess.get_sha256(old_slot.slot_path());var new_hash:String=FileAccess.get_sha256(new_slot.slot_path())
 var before:Dictionary=files();var old:Dictionary=old_slot.read_verified();var new_save:Dictionary=new_slot.read_verified()
 if not ck(old.ok and not old.text.is_empty() and new_save.ok and not new_save.text.is_empty() and old_hash!=new_hash,"actual process inherited two exact independent saved slot bytes"):return false
 var expected:Dictionary=Versions.view(Versions.STANCE).decode(new_save.text)
 if not ck(expected.ok,"actual persisted new native decoded source before Continue"):return false
 var ids:Array=[]
 for id:int in expected.model.people:
  if expected.model.people[id].has("military_stance"):ids.append(id)
 if not ck(ids.size()==1 and expected.model.people[ids[0]].military_stance.kind=="defend","actual stored exactly one owned defender stance"):return false
 if not await continue_ver(Versions.STANCE):return false
 var id:int=ids[0]
 if not ck(v.sim.ticks==expected.model.ticks and v.sim.people[id].military_stance==expected.model.people[id].military_stance and v.sight_now==expected.current and v.sight_then==expected.explored and files()==before,"actual cold Continue exact stance/model tick/full fog; no storage rewrite"):return false
 if not await capture("actual-independent-cold-stance-paused"):return false
 if not await raw_button(v.pause_ui.resume_button,"actual new stance Continue Resume"):return false
 if not ck(await wait_for(func():return not v.match_paused and v.sim.ticks>expected.model.ticks) and v.sim.people[id].has("military_stance"),"actual resumed native stance survives real ticks after cold"):return false
 if not await title_now() or not await continue_ver(Versions.TIMBER):return false
 if not ck(not v.sim.current_military_stance_scope() and not v.sim.people.values().any(func(a):return a.has("military_stance")) and FileAccess.get_sha256(old_slot.slot_path())==old_hash and FileAccess.get_sha256(new_slot.slot_path())==new_hash and files()==before,"actual original old Continue exact no introduced stance; both stored bytes untouched"):return false
 actual_receipt={"old_sha256":old_hash,"new_sha256":new_hash,"old_text_sha256":old.text.sha256_text(),"new_text_sha256":new_save.text.sha256_text(),"actor":id,"restored_tick":expected.model.ticks,"current_sha256":expected.current.hex_encode().sha256_text(),"explored_sha256":expected.explored.hex_encode().sha256_text(),"actual_both_slot_bytes_unchanged":true,"actual_independent_native_process":true}
 return true
func finish(ok:bool):
 var f:=FileAccess.open(out+"/receipt.json",FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify({"schema":"vc-private-native-explicit-stance-title-ui-slot/1","phase":phase,"checks":checks,"failures":failures,"native_only":true,"browser":false,"public":false,"raw":raw_rows,"screens":screens,"actual":actual_receipt}, "  "))
 if is_instance_valid(h):h.queue_free();await frames(5)
 quit(0 if ok and failures.is_empty() else 1)
func run():
 phase=OS.get_environment("VC_STANCE_PRODUCT_PHASE");out=OS.get_environment("VC_STANCE_TYPED_OUT")
 if not phase in ["write","cold"]:quit(2);return
 Gate.qa_native_stance_enabled=false
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():await finish(false);return
 var ok:bool=false
 if phase=="write":ok=await write_phase()
 else:ok=await cold_phase()
 await finish(ok)
