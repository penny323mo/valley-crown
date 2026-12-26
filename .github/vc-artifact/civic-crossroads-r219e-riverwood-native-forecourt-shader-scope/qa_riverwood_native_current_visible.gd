extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const RiverOpen=preload("res://frontier_v23_crossroads_riverwood_initial.gd")
const RiverAI=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
const Bridge=preload("res://frontier_v23_riverwood_native_capture_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var records:Array=[]
var scout_receipts:Array=[]
var stage:="title"
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R219_NATIVE ", "PASS " if ok else "HOLD ",msg)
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
 var d:Dictionary={"schema":"vc-r219-native-riverwood-current-view/1","stage":stage,"checks":checks,"failures":failures,"frames":records,"scout_orders":scout_receipts,"public":false,"native_only":true,"actual_product_menu":false,"actual_product_save":false,"actual_bridge_host_input":false}
 var f:=FileAccess.open(OS.get_environment("VC_OUT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(d,"  ",true));f.close()
 else:quit(4);return
 print("R219_RESULT ",JSON.stringify({"stage":stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func xy(c:Vector2i)->Array:return [c.x,c.y]
func capture(b,label:String,out:String)->bool:
 var g=v.sim;var s:Dictionary=b.snapshot(true)
 if not ck(s.get("active",false) and s.lineage==Versions.RIVERWOOD and s.tick==g.ticks and not s.input_allowed,"actual native view exact private Riverwood current packet "+label):return false
 var current:=Marshalls.base64_to_raw(s.terrain.current_b64);var explored:=Marshalls.base64_to_raw(s.terrain.explored_b64);var known:=Marshalls.base64_to_raw(s.terrain.known_terrain_b64)
 if not ck(current==v.sight_now and explored==v.sight_then and current.size()==g.map.width*g.map.width and known.size()==current.size(),"actual native fog bytes preserved "+label):return false
 var counts:=[0,0,0,0];var mismatch:=0;var leak:=0
 for i:int in current.size():
  var c:Vector2i=g.map.decode(i);var allowed:int=g.riverwood_current_terrain_kind(0,c)
  if current[i]>0:
   if explored[i]==0 or not v.visible_now(c) or allowed==0 or known[i]!=allowed:mismatch+=1
   else:counts[allowed]+=1
  elif explored[i]==0 and known[i] not in [0,255]:leak+=1
 if not ck(mismatch==0 and leak==0,"no hidden/unqualified native current terrain codes "+label):return false
 for row:Dictionary in s.stocks:
  var c:=Vector2i(row.cell[0],row.cell[1]);var original:Dictionary=g.stock[row.id]
  ck(v.visible_now(c) and g._visible(0,c) and original.left==row.left and original.pos==c and row.left>0,"actual current finite stock packet row")
 for row:Dictionary in s.stock_art_current.rows:
  var original:Dictionary=g.stock[row.id];var actual:Array=g.map.stock_mask[original.pos]
  ck(row.cells.size()==actual.size() and row.cells.all(func(x):return Vector2i(x[0],x[1]) in actual and g.riverwood_current_terrain_kind(0,Vector2i(x[0],x[1]))!=0),"actual fully-current finite timber art mask")
 var camera_counts:=[0,0,0,0]
 var rect:Rect2=root.get_visible_rect()
 for i:int in current.size():
  if current[i]==0 or known[i]<2 or known[i]>3:continue
  var c:Vector2i=g.map.decode(i);var screen:Vector2=v.camera.unproject_position(v.where(c))
  if rect.has_point(screen):camera_counts[known[i]]+=1
 var atlas_hash:String=v.product_landscape.material.shader.code.sha256_text() if v.product_landscape!=null and is_instance_valid(v.product_landscape.material) and v.product_landscape.material.shader!=null else ""
 if not ck(s.terrain_art_current.get("eligible",false),"exact current native atlas "+label+" / reason="+str(s.terrain_art_current.get("reason",""))+" / view="+str([v.product_landscape!=null,v.product_landscape_attempted,v.console_active,v.console_plan.size(),v.terrain_art.paid_court_enabled])+" / actual shader="+atlas_hash):return false
 var packet_path:String=out+"/"+label+"-packet.json";var png_path:String=out+"/"+label+"-native.png"
 var f:=FileAccess.open(packet_path,FileAccess.WRITE)
 if not ck(f!=null,"actual packet write"):return false
 f.store_string(JSON.stringify(s));f.close()
 await RenderingServer.frame_post_draw
 var image:Image=root.get_texture().get_image()
 if not ck(image!=null and image.get_size()==Vector2i(844,390) and image.save_png(png_path)==OK,"actual native viewport original PNG "+label):return false
 records.append({"label":label,"tick":g.ticks,"session":s.session,"sequence":s.sequence,"current_counts":counts,"camera_current_counts":camera_counts,"packet_sha256":FileAccess.get_sha256(packet_path),"png_sha256":FileAccess.get_sha256(png_path),"current_timber_rows":s.stock_art_current.rows.size(),"terrain_atlas_eligible":s.terrain_art_current.get("eligible",false),"terrain_atlas_reason":s.terrain_art_current.get("reason",""),"no_hidden_leak":true})
 return true
func scout_to(kind:int)->bool:
 var g=v.sim;var scouts:Array=g.players[0].troop_ids.filter(func(id):return g.people[id].hp>0.).slice(0,2)
 if not ck(scouts.size()==2,"actual two living original own troops for genuine broad reconnaissance"):return false
 var source:Dictionary=g.map.pond_cells if kind==2 else g.map.highland_cells
 var contacts:Dictionary={};var nearest:=99999;var start:Vector2i=g.people[scouts[0]].pos
 # Test fixture chooses legal survey contacts from actual terrain geometry,
 # never uses enemy state, never teleports, changes fog, or exports unseen cells.
 for c:Vector2i in source:
  for q:Vector2i in g.map.area(c,2):
   if contacts.has(q) or not g._free(q):continue
   var visible_potential:Array=g.map.area(q,7).filter(func(x):return source.has(x))
   if visible_potential.is_empty() or not visible_potential.any(func(x):return g.riverwood_current_terrain_kind(0,x)==0):continue
   var distance:int=g.map.distance(start-q);nearest=mini(nearest,distance);contacts[q]={"contact":q,"potential":visible_potential,"distance":distance}
 var options:Array=contacts.values().filter(func(x):return x.distance<=nearest+36)
 options.sort_custom(func(a,b):return a.potential.size()>b.potential.size() or (a.potential.size()==b.potential.size() and (a.distance<b.distance or (a.distance==b.distance and (a.contact.x<b.contact.x or (a.contact.x==b.contact.x and a.contact.y<b.contact.y))))))
 var first:Dictionary={}
 for e:Dictionary in options:
  if g.order_move(0,scouts[0],e.contact):first=e;break
 if not ck(not first.is_empty(),"actual first legal broad terrain scout order code "+str(kind)):return false
 var second_options:Array=[]
 for e:Dictionary in options:
  if e.contact==first.contact or g.map.distance(e.contact-first.contact)>13:continue
  var new_cells:Array=e.potential.filter(func(x):return not x in first.potential)
  if new_cells.size()<5:continue
  second_options.append({"contact":e.contact,"gain":new_cells.size(),"distance":g.map.distance(g.people[scouts[1]].pos-e.contact)})
 second_options.sort_custom(func(a,b):return a.gain>b.gain or (a.gain==b.gain and (a.distance<b.distance or (a.distance==b.distance and (a.contact.x<b.contact.x or (a.contact.x==b.contact.x and a.contact.y<b.contact.y))))))
 var second:Dictionary={}
 for e:Dictionary in second_options:
  if g.order_move(0,scouts[1],e.contact):second=e;break
 if not ck(not second.is_empty(),"actual second distinct legal scout contact covering additional true terrain"):return false
 var before_tick:int=g.ticks;var arrived:=false
 for i:int in 2000:
  if g.people[scouts[0]].pos==first.contact and g.people[scouts[1]].pos==second.contact:arrived=true;break
  if g.people[scouts[0]].hp<=0 or g.people[scouts[1]].hp<=0 or g.winner>=0:break
  v.bots.update();g.advance_ticks(1)
 if not ck(arrived,"actual two scouts reach their legal contacts through ordinary ticks"):return false
 var visible_count:=0
 for c:Vector2i in source:
  if g.riverwood_current_terrain_kind(0,c)==kind:visible_count+=1
 v.refresh(0.);var midpoint:Vector3=v.where(g.people[scouts[0]].pos).lerp(v.where(g.people[scouts[1]].pos),.5)
 # Explicit private QA camera framing, same real original camera and state.
 # Never edits sight, simulation or model; no raw camera-input claim.
 v.camera.size=25.;v.pan(midpoint-v.focus);v.refresh(0.);await frames(6);v.refresh(0.)
 scout_receipts.append({"kind":kind,"actual_scout_ids":scouts,"actual_first_contact":xy(first.contact),"actual_second_contact":xy(second.contact),"actual_first_coverage":first.potential.size(),"predicted_extra_contact_cells":second.gain,"actual_order_tick":before_tick,"actual_arrival_tick":g.ticks,"actual_current_kind_cells":visible_count,"actual_camera_size":v.camera.size,"actual_legal_orders_only":true})
 return ck(visible_count>=(45 if kind==2 else 80),"actual broad current terrain count, no fog mutation")
func run():
 if not OS.get_cmdline_user_args().is_empty() or DisplayServer.get_name()=="headless":quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var out:String=OS.get_environment("VC_FRAME_DIR");var initial:=files();var profile:String=ProjectSettings.globalize_path("user://").simplify_path();var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(out.is_absolute_path() and profile.begins_with(data_home+"/") and initial.is_empty(),"fresh isolated profile, no user save"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 stage="explicit_private_riverwood_model_view"
 # Private direct explicit Riverwood model initialization. Does not expose a
 # game menu label, not a raw New button or pretense old Timber is Riverwood.
 var next=RiverOpen.fresh(4)
 if not ck(next!=null and next.riverwood_enabled(),"exact actual qualified standalone model constructed"):finish();return
 v.set_process(false);v.release_pocket_title_art()
 if v.sim!=null and v.sim.watchtower_fired.is_connected(v.on_tower_fired):v.sim.watchtower_fired.disconnect(v.on_tower_fired)
 v.sim=next;v.realm_difficulty="normal";v.lab_count=4;v.lab_wide=true;v.lab_ready=true;v.lab_error="";v.enable_bots=false
 var built:bool=v.rebuild_map_view("grand_estates_realm","stronghold")
 if not ck(built,"actual original native scene rebuild for explicit Riverwood: "+v.lab_error+" / ridge="+v.crossroads_ridge.reason+" / source_counts="+str([next.map.crossroads_ridges.size(),next.map.highland_cells.size()])):finish();return
 v.bots=RiverAI.new(v.sim,0,5);v.enable_bots=true;v.set_process(false);await frames(8);v.refresh(0.)
 if not ck(v.sim==next and v.sim.ticks==0 and v._lab_scope() and Versions.controller(v.sim,v.bots) and v.bots._selected(1) and not is_instance_valid(v.pause_ui.save_button),"actual distinct new model/controller/view, old save UI absent"):finish();return
 var b=Bridge.new(v,true)
 if not await capture(b,"opening",out):b.dispose();finish();return
 stage="actual_scout_water"
 if not await scout_to(2):b.dispose();finish();return
 if not await capture(b,"scouted-water",out):b.dispose();finish();return
 ck(records[-1].camera_current_counts[2]>=40,"actual water physically visible in same native viewport")
 stage="actual_scout_relief"
 if not await scout_to(3):b.dispose();finish();return
 if not await capture(b,"scouted-relief",out):b.dispose();finish();return
 ck(records[-1].camera_current_counts[3]>=75,"actual relief physically visible in same native viewport")
 ck(files()==initial,"no original or disposable game save bytes changed")
 b.dispose();stage="actual_terminal";finish()
