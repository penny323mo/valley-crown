extends SceneTree
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const RiverView=preload("res://frontier_v23_crossroads_riverwood_product_view_checkpoint.gd")
const RiverSession=preload("res://frontier_v23_crossroads_riverwood_session.gd")
var h
var v
var checks:=0
var failures:Array=[]
var facts:Dictionary={}
var packets:Dictionary={}
var trace:Array=[]
var actual_wood_deposits:Array=[]
var rid:=0
var stage:="title"
var initial:Dictionary={}
var shot_dir:=""
var arm:=OS.get_environment("VC_ARM")
var width:=int(OS.get_environment("VC_W"))
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R238_NATIVE ","PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1000)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func hashes()->Dictionary:
 var d:Dictionary={};var a:=DirAccess.open("user://")
 if a==null:return {"PROFILE_UNREADABLE":true}
 for fn:String in a.get_files():
  if fn.ends_with(".json") or fn.ends_with(".tmp"):d[fn]=FileAccess.get_sha256("user://"+fn)
 return d
func old_unchanged()->bool:
 var after:=hashes()
 for name:String in initial:
  if name.begins_with("realm-session-civic-crossroads-riverwood-v1-"):continue
  if after.get(name,"")!=initial[name]:return false
 return true
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func actual_picker_geometry(names:Array)->bool:
 var rects:Array=[]
 for n:String in names:
  var b:=v.find_child(n,true,false) as Button
  if not ck(is_instance_valid(b) and b.is_visible_in_tree(),"actual visible picker "+n):return false
  var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
  if not ck(r.size.x>=44 and r.size.y>=44 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"actual picker target ≥44 screen px "+n):return false
  var f:Font=b.get_theme_font("font")
  for ch:String in b.text:
   if ch!=" " and not ck(f!=null and f.has_char(ch.unicode_at(0)),"actual picker glyph "+ch):return false
  for q:Rect2 in rects:
   if not ck(not r.intersects(q),"actual non-overlap "+n):return false
  rects.append(r)
 return true
func screenshot(label:String):
 await RenderingServer.frame_post_draw
 var im:Image=root.get_texture().get_image()
 var p:=shot_dir.path_join(label+".png")
 return ck(im!=null and im.get_size()==root.size and im.save_png(p)==OK,"actual native viewport PNG "+label)
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"actual intended title route")
func version_live(ver:int)->bool:
 return not v.title_active and v.sim!=null and v.bots!=null and Versions.version(v.bots)==ver and Versions.controller(v.sim,v.bots) and v.sim.players.size()==4
func wait_clear()->bool:
 return await wait_for(func():return not v.pocket_busy and not v.transition_pending and v.hero_route_pending.is_empty() and not v.opening_frame_pending)
func choose(ver:int)->bool:
 if not await raw("ContinuePockets4"):return false
 if not ck(is_instance_valid(v.pocket_picker),"actual same-count four-lineage picker"):return false
 if not actual_picker_geometry(["CrossroadsContinueVersion1","CrossroadsContinueVersion2","CrossroadsContinueVersion3","CrossroadsContinueVersion4","CrossroadsCancelPicker"]):return false
 if not await raw("CrossroadsContinueVersion"+str(ver)) or not await wait_clear():return false
 return ck(version_live(ver) and v.match_paused and v.pocket_last_load.get("ok",false) and v.pocket_last_load.version==ver,"actual strict paused restore exact lineage")
func title_return()->bool:
 if not v.match_paused:
  if not await raw("PauseMatch"):return false
 if not await raw("ReturnPocketTitle") or not await raw("ConfirmPocketAction") or not await wait_clear():return false
 return ck(v.title_active,"actual title return")
func norm(s:Dictionary)->Dictionary:
 var x:=s.duplicate(true);x.erase("sequence");x.erase("session")
 return x
func authority(s:Dictionary)->Dictionary:
 if not s.active:return {"active":false}
 return {"active":true,"lineage":s.lineage,"tick":s.tick,"paused":s.paused,"input":s.input_allowed,"bank":s.hud.bank,"age":s.hud.age,"camera":s.view,"terrain":s.terrain,"actors":s.actors,"sites":s.sites,"stocks":s.stocks,"keeps":s.keeps,"flags":s.flags,"riverwood":s.get("riverwood_live",{}),"settlement":s.get("settlement_authority",{}),"stock":s.get("stock_art_current",{})}
func guard_values(b)->bool:
 var present:bool=b.has_method("_riverwood_live_result")
 if not ck(present==(arm=="candidate"),"exact candidate helper only in distinct patched overlay"):return false
 if not present:return true
 var negatives:Array=[true,false,1,0,null,"","vc-riverwood-live-absent","enabled","VC-RIVERWOOD-LIVE-ENABLED","vc-riverwood-live-enabled "," vc-riverwood-live-enabled",[],{}]
 if not ck(b.call("_riverwood_live_result","vc-riverwood-live-enabled")==true,"exact string sentinel accepted by actual native GDScript"):return false
 for x:Variant in negatives:
  if not ck(b.call("_riverwood_live_result",x)==false,"actual native rejects bool/number/null/wrong sentinel "+str(x)):return false
 facts["actual_native_sentinel_positive"]=1;facts["actual_native_sentinel_negatives"]=negatives.size()
 return true
func finish():
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify({"schema":"vc-r252j-actual-native-v4-string-guard/1","arm":arm,"stage":stage,"checks":checks,"failures":failures,"facts":facts,"packets":packets,"initial":initial,"final":hashes(),"native_only":true,"actual_live_web_host":false,"public":false},"  ",true));f.close()
 print("R252J_RESULT ",JSON.stringify({"arm":arm,"checks":checks,"failures":failures,"stage":stage}));quit(0 if failures.is_empty() else 1)
func run():
 if not OS.get_cmdline_user_args().is_empty() or not arm in ["baseline","candidate"] or width!=844 or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);shot_dir=OS.get_environment("VC_FRAME_DIR");await frames(3);initial=hashes()
 if not ck(initial.size()==4 and ProjectSettings.globalize_path("user://").simplify_path().begins_with(OS.get_environment("XDG_DATA_HOME").simplify_path()+"/"),"actual isolated exact prior four disposable native slots"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 for ver:int in [1,2,3,4]:
  stage="lineage_"+str(ver)
  var saved:Dictionary=Versions.slot(ver,4).read_verified()
  if not ck(saved.ok and not saved.text.is_empty(),"actual exact existing lineage slot "+str(ver)):finish();return
  if not await choose(ver):finish();return
  var b=Bridge.new(v,true)
  if ver==1 and not guard_values(b):b.dispose();finish();return
  var tick:int=v.sim.ticks;var bank:Array=v.sim.bank(0).duplicate();var current:PackedByteArray=v.sight_now.duplicate();var explored:PackedByteArray=v.sight_then.duplicate()
  var a:Dictionary=b.snapshot(true);var expected:bool=ver in [2,3]
  if not ck(b.scope()==expected and a.active==expected and not a.has("riverwood_live"),"v4 native opt-out preserves exact old/current bridge scope "+str(ver)):b.dispose();finish();return
  b.qa_riverwood_live=true
  var c:Dictionary=b.snapshot(true)
  if ver==4:
   if not ck(tick==479 and b.scope() and c.active and c.lineage==4 and c.paused and not c.input_allowed and c.riverwood_live.schema=="vc-riverwood-live-authority/1" and c.riverwood_live.actual_product_scope and not c.has("riverwood_current"),"actual genuine v4 paused tick479 QA opt-in only"):b.dispose();finish();return
   if not ck(Marshalls.base64_to_raw(c.terrain.current_b64)==current and Marshalls.base64_to_raw(c.terrain.explored_b64)==explored and c.settlement_authority.eligible and c.terrain_art_current.eligible,"actual v4 current fog and art unchanged"):b.dispose();finish();return
   if not ck(v.sim.sites.any(func(x):return x.owner==0 and x.kind=="housing" and x.done and x.hp>0.) and v.sim.sites.any(func(x):return x.owner==0 and x.kind=="barracks" and x.done and x.hp>0.),"actual original paid house and barracks exact restored"):b.dispose();finish();return
  else:
   if not ck(b.scope()==expected and c.active==expected and norm(a)==norm(c) and not c.has("riverwood_live"),"native old lineage does not change when v4 QA flag toggled "+str(ver)):b.dispose();finish();return
  b.qa_riverwood_live=false
  var z:Dictionary=b.snapshot(true)
  if not ck(b.scope()==expected and z.active==expected and norm(a)==norm(z),"exact default optout restored after v4 QA toggle "+str(ver)):b.dispose();finish();return
  if not ck(v.sim.ticks==tick and v.sim.bank(0)==bank and v.sight_now==current and v.sight_then==explored and hashes()==initial,"actual no native model/fog/storage mutation via guard tests "+str(ver)):b.dispose();finish();return
  packets[str(ver)]={"optout":authority(a),"qa_enabled":authority(c),"optout_again":authority(z),"slot_sha":saved.sha,"tick":tick}
  b.dispose()
  if ver<4 and not await title_return():finish();return
 stage="terminal"
 ck(hashes()==initial,"all four original raw slots exactly preserved")
 finish()
