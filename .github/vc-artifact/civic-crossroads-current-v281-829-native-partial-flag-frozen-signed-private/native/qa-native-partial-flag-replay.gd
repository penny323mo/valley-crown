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
 var payload:Dictionary={"schema":"vc-current-v281-R7-native-partial-flag-replay-v1","arm":arm,"checks":checks,"failures":failures,"lineage":lineage,"native_only":true,"webgpu_rendered":false,"actual_paid":result.get("actual_paid",false),"actual_readonly_preview":result.get("actual_readonly_preview",false),"public":false,"result":result,"trace":trace}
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
 b.set("qa_r281_outpost_stock_presentation",true)
 result["map_metrics"]=exact_map_metrics(g,count)
 var opening:Dictionary=b.snapshot(true)
 if not fog_check(v,opening) or not ck(opening.active and opening.lineage==3 and opening.terrain_art_current.get("eligible",false) and opening.settlement_authority.get("eligible",false) and opening.stock_art_current.has("rows") and opening.nonwood_stock_art_current.has("rows"),"actual current count geometry/stock/fog authority"):b.dispose();finish();return
 if not await flag_partial_replay(b):b.dispose();finish();return
 result["actual_count"]=count;result["actual_partial_flag_native_wire"]=true;result["actual_renderer_or_webgpu"]=false;result["actual_v281_source_preserved"]=true
 ck(files().is_empty(),"actual native R7 partial flag route did not write persistent save")
 b.dispose();finish()

func ridge_static_guard(g)->String:
 return Marshalls.raw_to_base64(var_to_bytes({"static":g.map.static_solid,"artery":g.map.artery_paths,"district":g.map.district_cells,"seats":g.map.seats,"ridges":g.map.crossroads_ridges})).sha256_text()
func ridge_snapshot(b,tag:String,require_rows:bool)->Dictionary:
 var g=v.sim
 v.refresh(0.);await frames(3);v.refresh(0.)
 var guard:=model_guard();var fog_now:PackedByteArray=v.sight_now.duplicate();var fog_then:PackedByteArray=v.sight_then.duplicate()
 b.qa_current_ridge_art=false
 var old:Dictionary=b.snapshot(true)
 b.qa_current_ridge_art=true
 var packet:Dictionary=b.snapshot(true)
 b.qa_current_ridge_art=false
 var restored:Dictionary=b.snapshot(true)
 var raw:Dictionary=packet.get("native_ridge_art_current",{})
 var n:Dictionary=packet.duplicate(true);n.erase("native_ridge_art_current")
 var v281:Dictionary=old.get("outpost_stock_presentation",{})
 var v281_exact:bool=old.has("outpost_stock_presentation")==(g.players.size()==4)
 if g.players.size()==4:v281_exact=v281_exact and v281.get("schema","")=="vc-r281-current-outpost-stock-presentation/1" and v281.get("valid",false) and v281.get("eligible",false)
 if not ck(v281_exact and not old.has("native_ridge_art_current") and not restored.has("native_ridge_art_current") and normalized(old)==normalized(n) and normalized(restored)==normalized(old) and old.tick==packet.tick and old.tick==restored.tick and old.session==packet.session and old.session==restored.session and packet.sequence==old.sequence+1 and restored.sequence==packet.sequence+1 and model_guard()==guard and v.sight_now==fog_now and v.sight_then==fog_then,"actual default off/on/off pure native model/view/fog and V281/V3/Ash unrelated current fields exact"):return {}
 if g.players.size()==4:
  # Real native source classification check using only previously exported
  # current raw stock rows. Fully current masked role must use its actual
  # current source art row; partial geometry remains absent, never copied.
  var masked:Array=[]
  var attachment:Dictionary=packet.outpost_stock_presentation
  for stock_row:Dictionary in packet.stocks:
   var id:int=int(stock_row.id)
   var live:Dictionary=g.stock[id]
   if int(live.get("source",-1))<0 or not g.map.stock_mask.has(live.pos):continue
   var mask:Array=g.map.stock_mask[live.pos]
   var full:bool=mask.all(func(c):return v.visible_now(c) and g._visible(0,c))
   var rows:Array=packet.stock_art_current.rows if int(stock_row.kind)==1 else packet.nonwood_stock_art_current.rows
   var matching:Array=rows.filter(func(x):return int(x.id)==id)
   var marker:Node3D=(v.resource_views[id][0] as Node3D) if v.resource_views.has(id) and v.resource_views[id].size()==1 else null
   var marker_visible:bool=is_instance_valid(marker) and marker.is_visible_in_tree()
   if not ck(g.satellite_fields.has(id) and not attachment.rows.any(func(x):return int(x.id)==id) and matching.size()==(1 if full else 0),"actual masked finite satellite routes only through actual full-current stock geometry"):return {}
   if full:
    var expected:Array=[]
    for c:Vector2i in mask:expected.append([c.x,c.y])
    expected.sort_custom(func(a,b):return a[0]<b[0] or (a[0]==b[0] and a[1]<b[1]))
    var got:Array=matching[0].cells.duplicate(true)
    got.sort_custom(func(a,b):return a[0]<b[0] or (a[0]==b[0] and a[1]<b[1]))
    if not ck(got==expected and matching[0].left==stock_row.left and matching[0].owner==stock_row.owner and matching[0].kind==stock_row.kind,"actual exact original fully current masked stock geometry"):return {}
   masked.append({"id":id,"kind":stock_row.kind,"owner":stock_row.owner,"current_full":full,"source_art_rows":matching.size(),"actual_native_marker_visible":marker_visible,"mask_cell_count":mask.size()})
  if tag=="ridge-revealed" and not ck(masked.map(func(x):return x.id).has(62) and masked.map(func(x):return x.id).has(66) and masked.map(func(x):return x.id).has(70) and masked.map(func(x):return x.id).has(74) and attachment.rows.any(func(x):return x.id==47),"actual diagnosed same four genuine masked source stocks and original unmasked attachment"):return {}
  result[tag+"-source-classification"]={"masked_current":masked,"unmasked_attachment_rows":attachment.rows}
 if not ck(raw.get("schema","")=="vc-current-native-civic-ridge/1" and raw.get("eligible",false) and raw.get("source_current_only",false) and raw.map_count==g.players.size() and raw.native_hex==g.map.hex,"actual exact native mounted ridge source wire"):return {}
 var crop:Dictionary=preload("res://frontier_v22_current_terrain_authority.gd")._crop(v)
 var origin:Vector2i=crop.origin;var size:Vector2i=crop.size
 var data:PackedByteArray=Marshalls.base64_to_raw(raw.data_b64);var actual:Dictionary={}
 var expected:Dictionary={}
 for dz:int in size.y:
  for dx:int in size.x:
   var c:=origin+Vector2i(dx,dz)
   if g.map.crossroads_ridges.has(c) and g._visible(0,c) and v.visible_now(c):expected[g.map.index(c)]=true
 if not ck(raw.current_cells==expected.size() and data.size()==raw.current_cells*raw.stride and (not require_rows or expected.size()>=16),"actual exact current camera ridge source cell set"):return {}
 var corners:int=6 if g.map.hex else 4
 for i:int in range(0,data.size(),int(raw.stride)):
  var idx:int=data.decode_u32(i)
  if not ck(expected.has(idx) and not actual.has(idx),"actual ridge row current and unique"):return {}
  actual[idx]=true
  var c:Vector2i=g.map.decode(idx)
  if not ck(not g.map.can_walk(c) and g.map.static_solid[idx]==1 and not g.map.artery_cells.has(c) and not g.map.district_cells.any(func(d):return d.has(c)) and int(g.map.stock_cover.get(idx,0))==0,"actual blocking source only no roads/collision changed"):return {}
  for j:int in corners+1:
   var at:int=i+4+j*32
   var pos:=Vector3(data.decode_float(at),data.decode_float(at+4),data.decode_float(at+8))
   var norm:=Vector3(data.decode_float(at+12),data.decode_float(at+16),data.decode_float(at+20))
   var h:float=data.decode_float(at+24);var skirt:float=data.decode_float(at+28)
   if not ck(pos.is_finite() and norm.is_finite() and pos.y>=.017 and pos.y<=4.1 and norm.y>0. and h>=0. and h<=1. and skirt>=0. and skirt<=1.,"actual native source vertex physical bounds"):return {}
 var out:=OS.get_environment("VC_R198_OUT")
 var f:=FileAccess.open(out.path_join(tag+"-native-packet.json"),FileAccess.WRITE)
 if f==null:return {}
 f.store_string(JSON.stringify(packet));f.close()
 result[tag]={"tick":g.ticks,"cells":raw.current_cells,"rows_sha":raw.row_sha256,"ids":actual.keys(),"camera_size":v.camera.size,"packet_sha":FileAccess.get_sha256(out.path_join(tag+"-native-packet.json"))}
 result[tag]["native_image_captured"]=false
 result[tag]["headless_mesh_and_packet_only"]=true
 return packet

func ridge_scout(b)->bool:
 var g=v.sim;var m=g.map;var original:=ridge_static_guard(g)
 var home:Dictionary=await ridge_snapshot(b,"ridge-home",false)
 if not ck(not home.is_empty() and home.native_ridge_art_current.current_cells==0,"actual ordinary opening has zero visible ridge rows"):return false
 var roster:Array=g.players[0].troop_ids.duplicate();roster.sort()
 var chosen:int=-1
 for id:int in roster:
  if g.people.has(id) and g.people[id].seat==0 and g.people[id].hp>0.:
   chosen=id;break
 if not ck(chosen>=0,"actual own ordinary opening military scout"):return false
 var start:Vector2i=g.people[chosen].pos
 var distances:PackedInt32Array=m.distances_from(start)
 var choices:Dictionary={}
 for c:Vector2i in m.crossroads_ridges:
  for p:Vector2i in m.area(c,2):
   if not m.can_walk(p) or not g._free(p) or m.distance(p)>=m.radius:continue
   if choices.has(p):continue
   var d:int=distances[m.index(p)]
   if d<0:continue
   var nearby:int=0
   for q:Vector2i in m.area(p,7):
    if m.crossroads_ridges.has(q):nearby+=1
   if nearby>=20:choices[p]=[d,nearby]
 var ordered:Array=choices.keys();ordered.sort_custom(func(a,b):
  var A:Array=choices[a];var B:Array=choices[b]
  if A[0]!=B[0]:return A[0]<B[0]
  if A[1]!=B[1]:return A[1]>B[1]
  return a.x<b.x if a.x!=b.x else a.y<b.y)
 var destination:=Vector2i.ZERO;var accepted:=false;var tries:=0
 for p:Vector2i in ordered:
  if tries>=12:break
  tries+=1;var bank0:Array=g.bank(0).duplicate();var old_tick:int=g.ticks
  if not g.order_move(0,chosen,p):continue
  if not ck(g.bank(0)==bank0 and g.ticks==old_tick,"actual ordinary scout move no debit or tick injection"):return false
  destination=p;accepted=true;break
 if not ck(accepted,"actual legal ordinary scout move accepted"):return false
 for i:int in 1200:
  if not g.people.has(chosen) or g.people[chosen].hp<=0.:return ck(false,"actual scout survived")
  if g.people[chosen].pos==destination:break
  var tick:int=g.ticks;v.advance_one()
  if g.ticks!=tick+1:return ck(false,"actual native scout one ordinary tick")
 if not ck(g.people[chosen].pos==destination,"actual scout naturally reached chosen current flank"):return false
 v.refresh(0.);await frames(4);v.refresh(0.)
 var point:Vector3=v.where(destination);var vp:Rect2=v.get_viewport().get_visible_rect();var camera_tick:int=g.ticks
 var dirs:Array=[]
 for k:int in 18:
  var d:Vector2=v.camera.unproject_position(point)-vp.get_center()
  if d.length()<2.:break
  d.x=clampf(d.x,-vp.size.x*.9,vp.size.x*.9);d.y=clampf(d.y,-vp.size.y*.9,vp.size.y*.9)
  var reply:Dictionary=request(b,"camera",{"pan":[d.x,d.y],"zoom":1.})
  if not ck(reply.accepted and g.ticks==camera_tick,"actual existing native authorized camera pan"):return false
  dirs.append([d.x,d.y]);await frames(3)
 if not ck(v.camera.unproject_position(point).distance_to(vp.get_center())<2. and ridge_static_guard(g)==original and not v.staff_overview,"actual native camera centered and existing map unchanged"):return false
 var revealed:Dictionary=await ridge_snapshot(b,"ridge-revealed",true)
 if revealed.is_empty():return false
 result["ridge_scout"]={"actor":chosen,"origin":[start.x,start.y],"destination":[destination.x,destination.y],"camera_orders":dirs,"actual_ordinary_model_move":true,"geometry_profile_unchanged":true}
 var retreat_options:Array=m.area(g.players[0].entry,3).filter(func(c):return g._free(c))
 retreat_options.sort_custom(func(a,b):return m.distance(a-g.players[0].entry)<m.distance(b-g.players[0].entry))
 var retreat:=Vector2i.ZERO;accepted=false
 for p:Vector2i in retreat_options:
  if g.order_move(0,chosen,p):retreat=p;accepted=true;break
 if not ck(accepted,"actual ordinary retreat move"):return false
 for i:int in 1200:
  if not g.people.has(chosen) or g.people[chosen].hp<=0.:return ck(false,"actual scout survived retreat")
  if g.people[chosen].pos==retreat:break
  var tick:int=g.ticks;v.advance_one()
  if g.ticks!=tick+1:return ck(false,"actual ordinary retreat tick")
 if not ck(g.people[chosen].pos==retreat,"actual ordinary retreat arrived"):return false
 var hidden:Dictionary=await ridge_snapshot(b,"ridge-retreated",false)
 if not ck(not hidden.is_empty() and ridge_static_guard(g)==original,"unchanged exact native corridors after scout/retreat"):return false
 var before:Array=result["ridge-revealed"].ids;var after:Array=result["ridge-retreated"].ids;var dropped:Array=before.filter(func(idx):return not after.has(idx))
 if not ck(dropped.size()>0 and dropped.all(func(idx):return not v.visible_now(m.decode(idx)) or not g._visible(0,m.decode(idx))),"actual genuine ridge visibility retreat with no remembered rows"):return false
 result["ridge_retreat"]={"actor":chosen,"destination":[retreat.x,retreat.y],"newly_hidden":dropped.size(),"actual_current_only":true}
 return true

# Actual native source-only replay of observed R7 route. No save, state or fog injection.
func flag_advance_to(tick:int)->bool:
 var g=v.sim
 if not ck(g.ticks<=tick,"actual recorded tick bound"):return false
 while g.ticks<tick:
  var prev:int=g.ticks
  v.advance_one()
  if g.ticks!=prev+1:return ck(false,"actual native one ordinary tick")
 v.refresh(0.);await frames(2);v.refresh(0.)
 return true

func flag_partial_replay(b)->bool:
 var g=v.sim
 if not ck(g.players.size()==4 and g.people.has(8) and g.people[8].seat==0 and g.people[8].pos==Vector2i(60,4) and g.people[8].hp>0 and not v.staff_overview,"actual exact R7 ordinary opening own scout8"):return false
 var static0:=ridge_static_guard(g)
 b.qa_current_ridge_art=true
 var events:Array=[
  [38,"world_tap_px",[589.5355450236967,440.3076923076923],Vector2i(60,4)],
  [96,"camera",[16.682824113835522,185.17662424440522],Vector2i(60,4)],
  [143,"world_tap_px",[685.0236966824644,340.6153846153846],Vector2i(60,4)],
  [226,"camera",[89.53430909080464,63.310475349445085],Vector2i(60,14)],
  [247,"world_tap_px",[696.0947867298578,348.92307692307696],Vector2i(60,14)],
  [291,"camera",[123.1097139081619,87.05158029754881],Vector2i(60,23)],
  [310,"world_tap_px",[662.8815165876777,325.38461538461536],Vector2i(60,23)],
  [339,"camera",[67.15067029931879,47.482688309821526],Vector2i(60,31)],
  [358,"world_tap_px",[685.0236966824644,340.6153846153846],Vector2i(60,31)]
 ]
 var targets:Dictionary={143:Vector2i(60,14),247:Vector2i(60,23),310:Vector2i(60,31),358:Vector2i(60,39)}
 for e:Array in events:
  var tick:int=int(e[0])
  if not await flag_advance_to(tick):return false
  if not ck(g.people.has(8) and g.people[8].hp>0 and g.people[8].pos==e[3],"actual prior recorded scout position before native route"):return false
  if targets.has(tick):
   var cell:Vector2i=targets[tick]
   if not ck(v.visible_now(cell) and g._visible(0,cell) and g.map.can_walk(cell),"actual ordinary current legal scout move endpoint"):return false
  var r:Dictionary=request(b,e[1],{"pan":e[2],"zoom":1.0} if e[1]=="camera" else {"at":e[2]})
  if not ck(r.get("accepted",false) and r.get("reason","")=="routed_native_input" and v.picked_units()==[8] and g.ticks==tick,"actual native route accepted, selected scout unchanged and no tick injection"):return false
  await frames(2)
 if not await flag_advance_to(383):return false
 if not ck(g.people[8].pos==Vector2i(60,39) and g.people[8].hp==95 and v.picked_units()==[8],"actual native fourth ordinary move arrived"):return false
 var support:Array[Vector2i]=[Vector2i(35,36),Vector2i(35,37),Vector2i(36,35),Vector2i(36,36),Vector2i(36,37),Vector2i(37,35),Vector2i(37,36)]
 var seen:Array=[]
 var found:=false
 var out:=OS.get_environment("VC_R198_OUT")
 for tick:int in range(383,431):
  if not await flag_advance_to(tick):return false
  if not ck(g.people.has(8) and g.people[8].hp>0 and g.people[8].pos==Vector2i(60,39) and v.picked_units()==[8] and ridge_static_guard(g)==static0 and not v.staff_overview,"actual natural current scout wait, no model/map injection"):return false
  var p:Dictionary=b.snapshot(true)
  var flags:Array=p.flags.filter(func(x):return int(x.id)==1)
  var vis:Array=[]
  for cell:Vector2i in support:
   if v.visible_now(cell) and g._visible(0,cell):vis.append([cell.x,cell.y])
  var row:Dictionary=flags[0] if flags.size()==1 else {}
  seen.append({"tick":tick,"flag":row,"actual_current_source_cells":vis,"current_count":vis.size()})
  if row.is_empty() or row.owner!=3 or row.owner_team!=1 or row.marker_shape!="outer" or row.cell!=[36,36] or not ([36,36] in vis) or vis.size()==support.size():continue
  if found:continue
  if not fog_check(v,p):return false
  var cur:PackedByteArray=Marshalls.base64_to_raw(p.terrain.current_b64)
  var ex:PackedByteArray=Marshalls.base64_to_raw(p.terrain.explored_b64)
  var known:PackedByteArray=Marshalls.base64_to_raw(p.terrain.known_terrain_b64)
  for cell:Vector2i in support:
   var index:int=g.map.index(cell)
   var current:bool=cur[index]>0 and ex[index]>0 and int(known[index]) in [1,2,3]
   if not ck(current==([cell.x,cell.y] in vis),"actual exact source support current wire parity"):return false
  if not ck(p.native_ridge_art_current.get("eligible",false) and p.outpost_stock_presentation.get("valid",false) and p.view.orthographic_size==29 and Vector2(p.view.focus[0]-51.,p.view.focus[2]-25.5).length()<.05,"actual exact R7 camera/other source authority"):return false
  var original:=model_guard()
  var fog_now:PackedByteArray=v.sight_now.duplicate()
  var fog_then:PackedByteArray=v.sight_then.duplicate()
  var file:=FileAccess.open(out.path_join("actual-partial-flag-native-packet.json"),FileAccess.WRITE)
  if file==null:return ck(false,"actual read-only packet file")
  file.store_string(JSON.stringify(p));file.close()
  if not ck(model_guard()==original and v.sight_now==fog_now and v.sight_then==fog_then,"actual snapshot no model/fog/save mutation"):return false
  result["actual_partial_flag"]={"tick":tick,"packet_sha":FileAccess.get_sha256(out.path_join("actual-partial-flag-native-packet.json")),"flag":row,"actual_current_support_cells":vis,"source_support_cells":7,"actual_same_R7_route":true,"actual_same_R7_tick":tick==418,"native_headless_only":true,"actual_screenshot":false}
  found=true
 result["actual_observed_flag_progression"]=seen
 return ck(found,"actual team1 outer flag partial current physical support observed, not fabricated")
