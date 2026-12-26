extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Mask=preload("res://frontier_v23_nonwood_stock_art_authority.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var actual_masks:Array=[]
var count:int=0
var bridge_arm:String=""
var optout_packet:Dictionary={}
var opening_latch:Dictionary={}
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String,settle:bool=true)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 if settle:await frames()
 return true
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
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var data={"checks":checks,"failures":failures,"lineage":lineage,"actual_stock_rows":actual_stock_rows,"native_only":true,"webgpu_rendered":false,"actual_masks":actual_masks,"count":count,"native_stock_art_only":true,"opening_latch":opening_latch,"bridge_arm":bridge_arm}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 return b.dispatch(JSON.stringify(q))
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
func verify_masks(g,b,tag:String)->bool:
 var base:Dictionary=b.snapshot()
 var before:Dictionary={"bank":g.bank(0).duplicate(),"tick":g.ticks,"stock":g.stock.duplicate(true),"current":v.sight_now.duplicate(),"explored":v.sight_then.duplicate(),"cover":g.map.stock_cover.duplicate(true),"masks":g.map.stock_mask.duplicate(true)}
 var q:Dictionary=Mask.capture(v,base.stocks)
 if not ck(q.schema==Mask.SCHEMA and q.rows is Array,"exact separate food/ore authority schema"):return false
 var expected:Dictionary={}
 for row:Dictionary in base.stocks:
  var pile:Dictionary=g.stock[row.id]
  if pile.kind not in [0,2] or pile.left<=0 or pile.has("farm_site") or pile.has("woodlot_site"):continue
  var raw_cells:Variant=g.map.stock_mask.get(pile.pos,[])
  if not raw_cells is Array or raw_cells.is_empty():continue
  var full:=true;var cells:Array=[]
  for c:Vector2i in raw_cells:
   if not v.visible_now(c) or not g._visible(v.seat,c):full=false;break
   cells.append([c.x,c.y])
  if full:expected[row.id]=cells
 var found:Dictionary={};var totals:Dictionary={0:0,2:0};var prior:=-1
 for row:Dictionary in q.rows:
  if not ck(row.id>prior and expected.has(row.id) and not found.has(row.id) and row.kind in [0,2] and row.left>0,"sorted existing current finite mask id"):return false
  prior=row.id
  var src:Dictionary={}
  for r:Dictionary in base.stocks:
   if r.id==row.id:src=r;break
  if not ck(not src.is_empty() and row.cell==src.cell and row.world==src.world and row.owner==src.owner and row.left==src.left and row.kind==src.kind,"exact current stock row identity"):return false
  var own:Dictionary={}
  for x:Array in row.cells:
   var c:=Vector2i(x[0],x[1])
   if not ck(x in expected[row.id] and not own.has(c) and v.visible_now(c) and g._visible(v.seat,c),"unique genuine current physical food/ore cell"):return false
   own[c]=true
  if not ck(own.size()==expected[row.id].size() and own.size() in [7,9,19,25],"actual complete original mask of known bounded topology"):return false
  found[row.id]=true;totals[row.kind]+=1
  var fake:Dictionary=src.duplicate(true);fake.left+=1
  if not ck(Mask.capture(v,[fake]).rows.is_empty(),"tampered positive quantity cannot authorize art"):return false
  fake=src.duplicate(true);fake.kind=1
  if not ck(Mask.capture(v,[fake]).rows.is_empty(),"kind mismatch excluded"):return false
  fake=src.duplicate(true);fake.world[0]+=0.85
  if not ck(Mask.capture(v,[fake]).rows.is_empty(),"forged position excluded"):return false
 if not ck(expected.size()==found.size() and totals[0]>0 and totals[2]>0,"all genuinely current food and ore masks, no partial/hidden/nonwood stock substitution"):return false
 if not ck(Mask.capture(v,[]).rows.is_empty(),"empty authorized source cannot leak any stock"):return false
 if not ck(before.bank==g.bank(0) and before.tick==g.ticks and before.stock==g.stock and before.current==v.sight_now and before.explored==v.sight_then and before.cover==g.map.stock_cover and before.masks==g.map.stock_mask,"actual model bank stock masks fog/tick unchanged"):return false
 var next:Dictionary=b.snapshot();base.erase("sequence");next.erase("sequence")
 if not ck(base==next,"original bridge packet exact unchanged"):return false
 actual_masks.append({"tag":tag,"tick":g.ticks,"current":q.rows,"food":totals[0],"ore":totals[2],"native_count":count,"hex":g.map.hex})
 return true
func run():
 lineage=3;count=int(OS.get_environment("VC_N"));bridge_arm=OS.get_environment("VC_R216_ARM")
 if count not in [2,4,6] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and initial.is_empty(),"fresh isolated saves"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 if not await raw("NewPockets"+str(count)) or not await raw("CrossroadsNewTimber",false):finish();return
 var caught:=false
 for i:int in 1200:
  if v.opening_frame_pending:
   caught=true;break
  if ready():break
  await process_frame
 opening_latch={"caught_actual_opening_pending":caught,"tick_at_latch":int(v.sim.ticks) if not v.title_active else -1,"view_processing_at_latch":v.is_processing(),"scene_paused_before":paused}
 if not ck(caught and not v.title_active and v.sim.ticks==0 and not v.is_processing() and not paused,"actual opening latch before any model tick"):finish();return
 paused=true
 var settled:bool=await wait_for(ready)
 opening_latch["settled_while_paused"]=settled;opening_latch["tick_after_settle"]=v.sim.ticks
 v.set_process(false);paused=false
 if not ck(settled and v.sim.ticks==0 and not v.is_processing(),"actual settled before model tick"):finish();return
 v.refresh(0.)
 var g=v.sim
 if not ck(g.players.size()==count and Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact actual authoritative model/AI"):finish();return
 var b=Bridge.new(v,true)
 if not verify_masks(g,b,"opening"):b.dispose();finish();return
 # 20 actual ordinary simulation ticks, not synthetic fog manipulation.
 for i:int in 20:v.advance_one()
 v.refresh(0.)
 if not ck(g.ticks==20,"actual 20 authoritative ticks"):b.dispose();finish();return
 if not verify_masks(g,b,"tick20"):b.dispose();finish();return
 b.qa_r190_count_art=true
 var packet:Dictionary=b.snapshot()
 if not ck(packet.has("stock_art_current") and packet.has("settlement_authority") and packet.has("terrain_art_current"),"exact genuine full existing count art authority"):b.dispose();finish();return
 if not ck(not packet.has("nonwood_stock_art_current"),"original or candidate opt-out exact no extra nonwood field"):b.dispose();finish();return
 var expected:Dictionary=Mask.capture(v,packet.stocks)
 optout_packet=packet.duplicate(true)
 if bridge_arm=="candidate":
  b.set("qa_r216_nonwood_art",true)
  var actual:Dictionary=b.snapshot()
  if not ck(actual.has("nonwood_stock_art_current") and actual.nonwood_stock_art_current==expected,"actual explicit wire equals actual helper output"):b.dispose();finish();return
  var copy:Dictionary=actual.duplicate(true);copy.erase("sequence");copy.erase("nonwood_stock_art_current")
  var before:Dictionary=packet.duplicate(true);before.erase("sequence")
  if not ck(copy==before,"actual opt-in only adds one exact field, old packet content exact"):b.dispose();finish();return
  b.set("qa_r216_nonwood_art",false)
  var again:Dictionary=b.snapshot();again.erase("sequence")
  if not ck(again==before and not again.has("nonwood_stock_art_current"),"actual opt-out remains exact"):b.dispose();finish();return
  packet=actual
 actual_stock_rows=expected.rows.size()
 var path:String=OS.get_environment("VC_R211_PACKET")
 var out:=FileAccess.open(path,FileAccess.WRITE)
 if not ck(out!=null,"actual separate private packet writable"):b.dispose();finish();return
 out.store_string(JSON.stringify(packet));out.close()
 var baseline_out:=FileAccess.open(OS.get_environment("VC_R216_OPTOUT"),FileAccess.WRITE)
 if not ck(baseline_out!=null,"actual opt-out packet writable"):b.dispose();finish();return
 baseline_out.store_string(JSON.stringify(optout_packet));baseline_out.close()
 ck(files()==initial,"no user save writes")
 b.dispose();finish()
