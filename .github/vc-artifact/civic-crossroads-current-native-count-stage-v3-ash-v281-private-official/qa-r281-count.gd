extends SceneTree
## Actual current 717/724 PCK baseline or exact one-view source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var trace:Array=[]
var result:Dictionary={}
var arm:String=""
var rid:int=0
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
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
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
 var payload:Dictionary={"schema":"vc-r724-count-profile-native-headless-compare/1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
 var f:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(payload));f.close()
 else:failures.append("actual receipt write failed")
 print("R198_NATIVE_RESULT ",JSON.stringify(payload));quit(0 if failures.is_empty() else 1)
func xy(p:Vector2)->Array:return [p.x,p.y]
func bank()->Array:return v.sim.bank(0).duplicate()
func request(b,typ:String,extra:Dictionary={},explicit_id:int=-1)->Dictionary:
 if explicit_id<0:rid+=1
 var id:int=rid if explicit_id<0 else explicit_id
 var q:Dictionary={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 var before:Array=bank();var tick:int=v.sim.ticks;var sites:int=v.sim.sites.size()
 var r:Dictionary=b.dispatch(JSON.stringify(q))
 trace.append({"type":typ,"request":q,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"tick_before":tick,"tick_after":v.sim.ticks,"bank_before":before,"bank_after":bank(),"site_count_before":sites,"site_count_after":v.sim.sites.size(),"pending":v.pending,"selected":v.picked_units().duplicate()})
 ck(v.sim.ticks==tick,"routed actual command did not advance native tick")
 return r
func rows(s:Dictionary,action:String)->Array:
 return s.hud.commands.filter(func(c):return c.action==action and c.method=="grand_slot")
func capture(b,path:String)->bool:
 var s:Dictionary=b.snapshot()
 var f:=FileAccess.open(OS.get_environment("VC_R198_OUT").path_join(path),FileAccess.WRITE)
 if f==null:return ck(false,"actual snapshot write "+path)
 f.store_string(JSON.stringify(s));f.close();return true
func normalized(s:Dictionary)->Dictionary:
 var x:Dictionary=s.duplicate(true);x.erase("sequence")
 for a:Dictionary in x.actors:
  if a.has("visual"):a.visual.erase("phase")
 for row:Dictionary in x.hud.commands:row.erase("token")
 for row:Dictionary in x.hud.lifecycle_commands:row.erase("token")
 x.hud.commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 x.hud.lifecycle_commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 return x
func actual_house_button()->Button:
 var node:=v.find_child("GrandAction0",true,false) as Button
 if node==null or not node.is_visible_in_tree() or node.disabled:return null
 var controls:Variant=v.get("grand_controls")
 if not is_instance_valid(controls) or not is_same(controls.buttons[0],node) or controls.actions[0]!="grand_house" or not controls._actions_open():return null
 return node
func select_worker(b)->int:
 var g=v.sim
 var ids:Array=g.players[0].worker_ids.duplicate();ids.sort()
 for id:int in ids:
  var a:Dictionary=g.people[id]
  if a.hp<=0. or not v.visible_now(a.pos) or not g._visible(0,a.pos) or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if not b._world_point(v,p):continue
  var r:Dictionary=request(b,"world_tap_px",{"at":xy(p)})
  if r.accepted and v.picked_units()==[id]:return id
 return -1

func model_guard()->String:
 var g=v.sim
 return Marshalls.raw_to_base64(var_to_bytes({"tick":g.ticks,"people":g.people,"sites":g.sites,"stock":g.stock,"players":g.players,"blockers":g.blockers,"bfs_epoch":g._bfs_epoch,"bfs_seen":g._bfs_seen,"bfs_target":g._bfs_target,"bfs_parent":g._bfs_parent,"files":files()})).sha256_text()
func exact_map_metrics(g,count:int)->Dictionary:
 var m=g.map
 var homes:Array=[]
 var expected:Dictionary={}
 var team_matchups:Array=[[],[]]
 for seat:int in count:
  var p:Dictionary=g.players[seat]
  var route_lengths:Array=[]
  var route_width_ok:=true
  for path:Array in m.artery_paths[seat]:
   route_lengths.append(path.size())
   for c:Vector2i in path:
    if not m.artery_cells.has(c):route_width_ok=false
    for x:Vector2i in m.area(c,1):
     if not m.artery_cells.has(x):route_width_ok=false
  route_lengths.sort()
  var stocks:Array=[0,0,0];var amount:Array=[0,0,0]
  var access:Array=[[],[],[]]
  var d:PackedInt32Array=m.distances_from(p.entry)
  for pile:Dictionary in g.stock:
   if int(pile.owner)!=seat or int(pile.left)<=0:continue
   var typ:int=pile.kind;stocks[typ]+=1;amount[typ]+=int(pile.left)
   var best:int=2147483647
   for c:Vector2i in m.area(pile.pos,3):
    var i:int=m.index(c)
    if i>=0 and i<d.size() and d[i]>=0:best=mini(best,d[i])
   access[typ].append(best)
  for bucket:Array in access:bucket.sort()
  var keep_separation:Array=[];var allies:Array=[];var enemies:Array=[]
  for other:Dictionary in g.players:
   if other.seat==seat:continue
   var gap:int=m.distance(p.keep-other.keep)
   keep_separation.append(gap)
   if other.team==p.team:allies.append(gap)
   else:enemies.append(gap)
  keep_separation.sort();allies.sort();enemies.sort()
  team_matchups[p.team].append(JSON.stringify([allies,enemies]))
  var yards:Array=[]
  for c:Vector2i in m.seats[seat].yards:yards.append(m.distance(c-p.keep))
  yards.sort()
  var row:Dictionary={"seat":seat,"team":p.team,"stock_count_by_kind":stocks,"stock_amount_by_kind":amount,"stock_access_sorted":access,"route_lengths_sorted":route_lengths,"route_width_reserved":route_width_ok,"keep_separation_sorted":keep_separation,"yard_distances_sorted":yards,"yard_count":yards.size(),"district_cell_count":m.district_cells[seat].size()}
  ck(route_lengths.size()==3 and route_width_ok and route_lengths[0]>0 and yards.size()==6 and access.all(func(x):return not x.is_empty() and not (2147483647 in x)),"actual each seat three resource routes and six expansion pads")
  if seat==0:
   expected=row.duplicate(true);expected.erase("seat");expected.erase("team")
  else:
   var cmp:Dictionary=row.duplicate(true);cmp.erase("seat");cmp.erase("team")
   ck(cmp==expected,"actual per-seat symmetric stock/path/expansion metrics")
  row["allied_keep_distances"]=allies;row["enemy_keep_distances"]=enemies
  homes.append(row)
 team_matchups[0].sort();team_matchups[1].sort();ck(team_matchups[0]==team_matchups[1],"actual mirrored team role access ally/enemy distances")
 var total_by_team:Array=[0,0]
 for p:Dictionary in g.players:total_by_team[p.team]+=1
 ck(total_by_team==[count/2,count/2],"actual equal team roster")
 return {"homes":homes,"team_counts":total_by_team,"routes":count*3,"actual_snapshot_private_aggregate_no_hidden_positions":true}
func fog_check(g,s:Dictionary)->bool:
 var m=g.sim.map
 var cur:PackedByteArray=Marshalls.base64_to_raw(s.terrain.current_b64)
 var ex:PackedByteArray=Marshalls.base64_to_raw(s.terrain.explored_b64)
 var known:PackedByteArray=Marshalls.base64_to_raw(s.terrain.known_terrain_b64)
 if not ck(cur==g.sight_now and ex==g.sight_then and cur.size()==m.width*m.width and known.size()==cur.size(),"actual full native fog arrays exact dimensions"):return false
 var current_count:=0;var explored_count:=0;var unknown_count:=0
 for i:int in cur.size():
  var c:Vector2i=m.decode(i)
  var expected:int=255 if m.distance(c)>=m.radius else (0 if ex[i]==0 else (2 if m.pond_cells.has(c) else (3 if m.highland_cells.has(c) else 1)))
  if known[i]!=expected or (cur[i]>0 and ex[i]==0):return ck(false,"actual false terrain or unexplored current cell")
  current_count+=int(cur[i]>0);explored_count+=int(ex[i]>0);unknown_count+=int(known[i]==0)
 if not ck(current_count>0 and explored_count>=current_count and unknown_count>0,"actual current/explored and unknown coexist"):return false
 for a:Dictionary in s.actors:
  var actor:Dictionary=g.sim.people[a.id]
  if not g.sim.allied(g.seat,actor.seat) and not (g.visible_now(actor.pos) and g.sim._visible(g.seat,actor.pos)):return ck(false,"hidden enemy actor exported")
 for a:Dictionary in s.stocks:
  var pile:Dictionary=g.sim.stock[a.id]
  if not (g.visible_now(pile.pos) and g.sim._visible(g.seat,pile.pos) and pile.left==a.left and pile.left>0):return ck(false,"hidden/depleted stock exported")
 for a:Dictionary in s.sites:
  var site:Dictionary=g.sim.sites[a.id]
  if not g.sim.allied(g.seat,site.owner) and not (g.visible_now(site.pos) and g.sim._visible(g.seat,site.pos)):return ck(false,"hidden enemy site exported")
 for a:Dictionary in s.keeps:
  var player:Dictionary=g.sim.players[a.id]
  if not g.sim.allied(g.seat,a.id) and not (g.visible_now(player.keep) and g.sim._visible(g.seat,player.keep)):return ck(false,"hidden enemy keep exported")
 for a:Dictionary in s.flags:
  var flag:Dictionary=g.sim.outposts[a.id]
  if not (g.visible_now(flag.pos) and g.sim._visible(g.seat,flag.pos)):return ck(false,"hidden flag exported")
 result["actual_fog"]={"current":current_count,"explored":explored_count,"unknown":unknown_count,"actors":s.actors.size(),"stocks":s.stocks.size(),"sites":s.sites.size(),"keeps":s.keeps.size(),"flags":s.flags.size()}
 return ck(true,"actual current visible finite stock/flag and no hidden enemy")

func run():
 arm=OS.get_environment("VC_R198_ARM");lineage=3
 var count:int=int(arm)
 if count not in [2,4,6] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 if not ck(files().is_empty() and ProjectSettings.globalize_path("user://").begins_with(OS.get_environment("XDG_DATA_HOME")+"/"),"actual fresh isolated native profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets%d"%count) or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual ordinary fresh typed Timber count ready"):finish();return
 v.set_process(false)
 if not ck(v.sim.ticks in [0,1],"actual initial tick0/1 only"):finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.0)
 var g=v.sim;var b=Bridge.new(v,true)
 b.set("qa_r190_count_art",true);b.set("qa_r216_nonwood_art",true);b.set("qa_r198_grand_slots",true)
 b.set("qa_r280_ash_settlement_art",true)
 b.set("qa_construction_source_art_v2",true);b.set("qa_construction_progress_art_v3",true)
 if not ck(Versions.version(v.bots)==3 and Versions.controller(g,v.bots) and g.players.size()==count and g.map.radius==(98 if count==2 else (128 if count==4 else 168)) and g.map.hex==(count==6) and b._construction_source_art_v2_enabled() and b._construction_progress_art_v3_enabled(),"actual typed model/controller and V3 private flags preserved"):b.dispose();finish();return
 var samples:Array=[]
 for t:int in [1,20,40]:
  while int(g.ticks)<t:
   v.advance_one();v.refresh(0.0)
  var guard:String=model_guard()
  b.set("qa_r281_outpost_stock_presentation",false)
  var off:Dictionary=b.snapshot(true)
  b.set("qa_r281_outpost_stock_presentation",true)
  var on:Dictionary=b.snapshot(true)
  b.set("qa_r281_outpost_stock_presentation",false)
  var restored:Dictionary=b.snapshot(true)
  var stripped:Dictionary=on.duplicate(true);stripped.erase("outpost_stock_presentation")
  var exact:bool=not off.has("outpost_stock_presentation") and not restored.has("outpost_stock_presentation") and on.has("outpost_stock_presentation")==(count==4) and normalized(off)==normalized(stripped) and normalized(off)==normalized(restored) and off.tick==on.tick and on.tick==restored.tick and off.session==on.session and on.session==restored.session and on.sequence==off.sequence+1 and restored.sequence==on.sequence+1 and model_guard()==guard
  if count==4:
   var a:Dictionary=on.get("outpost_stock_presentation",{})
   exact=exact and a.get("schema","")=="vc-r281-current-outpost-stock-presentation/1" and a.get("valid",false) and a.get("eligible",false)
  ck(exact,"actual V281 count "+str(count)+" tick "+str(t)+" off/on/off unrelated wire/model exact")
  samples.append({"tick":t,"actual_off_on_off":exact,"actual_scope_field":on.has("outpost_stock_presentation"),"actual_on_rows":on.get("outpost_stock_presentation",{}).get("rows",[]),"normalized_off_sha256":JSON.stringify(normalized(off)).sha256_text()})
 result["actual_count_scope"]=count
 result["actual_v281_count_scope_samples"]=samples
 ck(files().is_empty(),"actual no native save writes")
 b.dispose();finish()
