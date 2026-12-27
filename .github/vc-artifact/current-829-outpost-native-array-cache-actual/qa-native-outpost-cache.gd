extends SceneTree
## Actual current 717/724 PCK baseline or exact one-view source overlay, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const OutpostCache=preload("res://frontier_v26_current_outpost_stock_presentation.gd")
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

# Reproduce the exact accepted raw 800 scout route with actual native inputs
# on the immutable official 57c18ac7... PCK. No art/collision/fog/model edits.
func reach_tick(t:int)->bool:
 while int(v.sim.ticks)<t:
  v.advance_one()
  v.refresh(0.0)
 return ck(int(v.sim.ticks)==t,"exact native tick "+str(t))
func observed_stock43(b)->Dictionary:
 var s:Dictionary=b.snapshot(true)
 var g=v.sim
 var rows:Array=g.stock.filter(func(x):return int(x.id)==43)
 if not ck(rows.size()==1 and int(rows[0].kind)==1,"actual native finite timber stock43"):return {}
 var pile:Dictionary=rows[0]
 var p:Vector2i=pile.pos
 var mask:Variant=g.map.stock_mask.get(p,[])
 var has_mask:bool=g.map.stock_mask.has(p)
 var paid_kind:String="woodlot" if pile.has("woodlot_site") else ("farm" if pile.has("farm_site") else "")
 var paid_id:int=int(pile.get("woodlot_site",pile.get("farm_site",-1)))
 var paid_row:Dictionary={}
 if paid_id>=0 and paid_id<g.sites.size():
  var st:Dictionary=g.sites[paid_id]
  paid_row={"id":paid_id,"site":st.duplicate(true),"current_center":v.visible_now(st.pos) and g._visible(0,st.pos),"wire_site":s.sites.filter(func(x):return int(x.id)==paid_id)}
 var source_id:int=int(pile.get("source",-1))
 var attachment:Dictionary={}
 if source_id>=0 and source_id<g.outposts.size() and v.resource_views.has(43):
  var f:Dictionary=g.outposts[source_id]
  var children:Array=v.resource_views[43]
  if children.size()==1 and children[0] is Node3D:
   var marker:Node3D=children[0]
   var descendant_meshes:int=marker.find_children("*","MeshInstance3D",true,false).size()
   attachment={"outpost_id":source_id,"stock_member":43 in f.stocks,"cell_mapping":g.flag_stock_cells.get(p,-1)==43,"marker_count":children.size(),"native_marker_visible":marker.visible,"native_marker_tree_visible":marker.is_visible_in_tree(),"native_marker_scale":marker.scale.is_equal_approx(Vector3.ONE*.4),"native_marker_world":marker.global_position.is_equal_approx(v.where(p)),"descendant_meshes":descendant_meshes,"outpost_owner":f.owner}
 if not ck(has_mask or not paid_kind.is_empty() or not attachment.is_empty(),"actual finite timber wild, paid or original native outpost source"):pass
 var cells:Array=[];var current:Array=[];var model_current:Array=[]
 for c:Vector2i in mask:
  cells.append([c.x,c.y])
  if v.visible_now(c):current.append([c.x,c.y])
  if g._visible(0,c):model_current.append([c.x,c.y])
 var wire:Array=s.stocks.filter(func(x):return int(x.id)==43)
 var authority:Array=s.stock_art_current.rows.filter(func(x):return int(x.id)==43)
 var same_current:bool=current.size()==model_current.size() and current.all(func(c):return c in model_current)
 var center_current:bool=v.visible_now(p) and g._visible(0,p)
 var raw:Dictionary={"tick":g.ticks,"actor8_cell":[g.people[8].pos.x,g.people[8].pos.y],"stock":pile.duplicate(true),"has_map_mask":has_mask,"paid_kind":paid_kind,"paid_site":paid_row,"source_attachment":attachment,"center_current":center_current,"physical_mask":cells,"current_cells":current,"native_current_cells":model_current,"view":s.view,"wire_stock":wire,"wire_full_authority":authority,"native_model_and_view_current_equal":same_current}
 ck(same_current and (wire.size()==1)==center_current and authority.size()<=1 and (authority.size()==1)==(has_mask and paid_kind.is_empty() and not cells.is_empty() and current.size()==cells.size() and center_current and int(pile.left)>0),"actual native producer current center vs full mask stock43")
 return raw
func run():
 arm="4";lineage=3
 if not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 if not ck(files().is_empty() and ProjectSettings.globalize_path("user://").begins_with(OS.get_environment("XDG_DATA_HOME")+"/"),"actual fresh isolated native profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter() or not await raw("NewPockets4") or not await raw("CrossroadsNewTimber") or not ck(await wait_for(ready),"actual fresh ordinary Timber4"):finish();return
 v.set_process(false)
 if not ck(v.sim.ticks in [0,1],"actual initial tick0/1"):finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.0)
 var g=v.sim;var b=Bridge.new(v,true)
 b.set("qa_r190_count_art",true);b.set("qa_r216_nonwood_art",true);b.set("qa_r198_grand_slots",true);b.set("qa_r280_ash_settlement_art",true)
 if not ck(Versions.version(v.bots)==3 and Versions.controller(g,v.bots) and g.players.size()==4 and g.map.width==257 and g.map.radius==128 and not g.map.hex and g.people.has(8) and g.people[8].pos==Vector2i(60,4),"exact actual Timber4 model and spear8"):b.dispose();finish();return
 if not reach_tick(28):b.dispose();finish();return
 var select:Vector2=v.camera.unproject_position(v.units[8].global_position+Vector3.UP*.52)
 var r:Dictionary=request(b,"world_tap_px",{"at":xy(select)})
 if not ck(r.accepted and v.picked_units()==[8],"actual native raw selected spear8 at observed tick28"):b.dispose();finish();return
 var legs:Array=[[44,Vector2i(49,4)],[71,Vector2i(43,-2)],[116,Vector2i(35,0)],[141,Vector2i(27,0)],[163,Vector2i(19,0)]]
 var arrived:Array=[]
 var prior:Vector2i=Vector2i(60,4)
 for l:Array in legs:
  var command_tick:int=l[0];var dest:Vector2i=l[1]
  if command_tick==116:
   if not reach_tick(104):b.dispose();finish();return
   var logical:Array=b.snapshot(true).view.logical_rect
   var pan:=Vector2(-330.26279883181826*float(logical[2])/1168.,335.538684247645*float(logical[3])/540.)
   r=request(b,"camera",{"pan":xy(pan),"zoom":1.})
   if not ck(r.accepted,"actual observed minimap-equivalent native camera pan at104"):b.dispose();finish();return
  if not reach_tick(command_tick):b.dispose();finish();return
  if not ck(g.people[8].pos==prior and v.picked_units()==[8] and g._visible(0,dest) and v.visible_now(dest),"actual prior arrival and current target at"+str(command_tick)):b.dispose();finish();return
  var point:Vector2=v.camera.unproject_position(v.where(dest))
  if not ck(b._world_point(v,point),"actual current uncovered native destination "+str(dest)):b.dispose();finish();return
  r=request(b,"world_tap_px",{"at":xy(point)})
  if not ck(r.accepted and v.picked_units()==[8] and String(v.status)=="已落移動指令。","actual ordinary move "+str(dest)):b.dispose();finish();return
  arrived.append({"tick":command_tick,"from":[prior.x,prior.y],"target":[dest.x,dest.y],"accepted":true})
  prior=dest
 if not reach_tick(175) or not ck(g.people[8].pos==Vector2i(19,0),"actual five-leg spear arrival tick175"):b.dispose();finish();return
 var samples:Array=[]
 var cache_probe=OutpostCache.NativeSurfaceCache.new()
 for tick:int in range(175,187):
  if not reach_tick(tick):b.dispose();finish();return
  var a:Dictionary=observed_stock43(b)
  var raw_packet:Dictionary=b.snapshot(true)
  a["full_outpost_authority_candidate"]=capture_full_outpost_stock(v,raw_packet.stocks)
  ck(a.full_outpost_authority_candidate.valid and a.full_outpost_authority_candidate.eligible,"actual valid all-role source-support authority "+str(tick))
  b.set("qa_r281_outpost_stock_presentation",false)
  var off:Dictionary=b.snapshot(true)
  b.set("qa_r281_outpost_stock_presentation",true)
  var on:Dictionary=b.snapshot(true)
  b.set("qa_r281_outpost_stock_presentation",false)
  var restored:Dictionary=b.snapshot(true)
  var stripped:Dictionary=on.duplicate(true);stripped.erase("outpost_stock_presentation")
  var exact:bool=not off.has("outpost_stock_presentation") and not restored.has("outpost_stock_presentation") and on.get("outpost_stock_presentation",{})==a.full_outpost_authority_candidate and normalized(off)==normalized(stripped) and normalized(off)==normalized(restored) and off.tick==on.tick and on.tick==restored.tick and off.session==on.session and on.session==restored.session and on.sequence==off.sequence+1 and restored.sequence==on.sequence+1
  a["actual_bridge_default_off_on_off_exact"]=exact
  var prior_cache:Dictionary=cache_probe.evidence()
  var original_authority:Dictionary=OutpostCache.capture(v,raw_packet.stocks)
  var cached_authority:Dictionary=OutpostCache.capture(v,raw_packet.stocks,cache_probe)
  var fresh_cache:Dictionary=cache_probe.evidence()
  var again_authority:Dictionary=OutpostCache.capture(v,raw_packet.stocks,cache_probe)
  var again_cache:Dictionary=cache_probe.evidence()
  var parity:bool=original_authority==cached_authority and cached_authority==again_authority and original_authority==a.full_outpost_authority_candidate
  ck(parity,"actual current native source authority cache off/on/repeat exact "+str(tick))
  if tick==183:
   var marker:Node3D=v.resource_views[43][0] as Node3D
   var clone_proof:Dictionary=check_cache_geometry_clone(v,marker)
   result["actual_local_clone_adversarial"]=clone_proof
   ck(clone_proof.valid,"actual local immutable geometry clone movement/hide/reveal/replacement/invalidation exact")
   b.set("qa_r281_outpost_stock_presentation",true)
   b.set("qa_r281_outpost_support_cpu_cache",true)
   var cached_bridge:Dictionary=b.snapshot(true)
   var cached_bridge_repeat:Dictionary=b.snapshot(true)
   var bridge_stats:Dictionary=b.get("_outpost_support_cpu_cache").evidence()
   b.set("qa_r281_outpost_support_cpu_cache",false)
   var uncached_bridge:Dictionary=b.snapshot(true)
   b.set("qa_r281_outpost_stock_presentation",false)
   ck(normalized(cached_bridge)==normalized(cached_bridge_repeat) and normalized(cached_bridge)==normalized(uncached_bridge) and cached_bridge.tick==tick and cached_bridge.session==on.session and bridge_stats.hits>0 and bridge_stats.misses>0,"actual explicit bridge cache off/on/repeat full normalized packet exact")
   result["actual_bridge_cache_counts"]=bridge_stats
   result["actual_bridge_cache_reset"]=b.get("_outpost_support_cpu_cache").evidence()
  a["actual_cache_authority_exact"]=parity
  a["actual_cache_counts_before"]=prior_cache
  a["actual_cache_counts_first"]=fresh_cache
  a["actual_cache_counts_repeat"]=again_cache
  ck(exact,"actual candidate bridge off/on/off source field only and exact unrelated wire "+str(tick))
  if tick in [175,181,183,186]:
   var f:=FileAccess.open(OS.get_environment("VC_R198_OUT").path_join("actual-r281-wire-tick"+str(tick)+"-on.json"),FileAccess.WRITE)
   if f==null:b.dispose();finish();return
   f.store_string(JSON.stringify(on));f.close()
  samples.append(a)
 cache_probe.reset()
 result["actual_cache_final_reset"]=cache_probe.evidence()
 result["actual_route"]=arrived
 result["actual_stock43_samples"]=samples
 var all_scope:bool=true
 for witness:Dictionary in samples:
  var t:int=witness.tick
  var rows:Array=witness.full_outpost_authority_candidate.rows
  var timber:Array=rows.filter(func(x):return int(x.id)==43)
  if t<181:
   all_scope=all_scope and timber.is_empty()
  elif t in [181,182]:
   all_scope=all_scope and timber.size()==1 and timber[0].state=="native_neutral_hidden" and timber[0].actual_support_cell_count==0 and timber[0].actual_current_support_cells.is_empty()
  else:
   all_scope=all_scope and timber.size()==1 and timber[0].state=="native_owned_current_full" and timber[0].actual_support_cell_count==5 and timber[0].actual_current_support_cells.size()==5
  if t==175:
   for x:Array in [[46,8,6],[47,5,4],[48,8,5]]:
    var match_rows:Array=rows.filter(func(z):return int(z.id)==int(x[0]))
    all_scope=all_scope and match_rows.size()==1 and match_rows[0].state=="native_owned_current_partial" and match_rows[0].actual_support_cell_count==x[1] and match_rows[0].actual_current_support_cells.size()==x[2]
  if t==183:
   for x:Array in [[40,8],[43,5],[44,8]]:
    var match_rows:Array=rows.filter(func(z):return int(z.id)==int(x[0]))
    all_scope=all_scope and match_rows.size()==1 and match_rows[0].state=="native_owned_current_full" and match_rows[0].actual_support_cell_count==x[1] and match_rows[0].actual_current_support_cells.size()==x[1]
 result["actual_outpost_all_role_current_authority"]=all_scope
 ck(all_scope,"actual no pre-sight rows, neutral hidden, actual ally partial and enemy all three full current supports")
 var at:Array=samples.filter(func(x):return x.get("tick")==181)
 var hit:bool=at.size()==1 and at[0].get("center_current",false) and at[0].get("wire_stock",[]).size()==1 and at[0].get("wire_full_authority",[]).is_empty() and at[0].get("current_cells",[]).size()>0 and at[0].get("current_cells",[]).size()<at[0].get("physical_mask",[]).size()
 var paid_hit:bool=at.size()==1 and at[0].get("center_current",false) and at[0].get("wire_stock",[]).size()==1 and at[0].get("wire_full_authority",[]).is_empty() and not at[0].get("paid_kind","").is_empty() and not at[0].get("paid_site",{}).is_empty()
 var attach:Dictionary=at[0].get("source_attachment",{}) if at.size()==1 else {}
 var source_hit:bool=at.size()==1 and at[0].get("center_current",false) and at[0].get("wire_stock",[]).size()==1 and at[0].get("wire_full_authority",[]).is_empty() and int(at[0].stock.owner)==-1 and attach.get("stock_member",false) and attach.get("cell_mapping",false) and attach.get("marker_count",0)==1 and not attach.get("native_marker_visible",true) and not attach.get("native_marker_tree_visible",true) and attach.get("native_marker_scale",false) and attach.get("native_marker_world",false) and attach.get("descendant_meshes",0)>0 and attach.get("outpost_owner",0)==-1
 result["actual_tick181_partial_withheld"]=hit
 result["actual_tick181_paid_source_excluded"]=paid_hit
 result["actual_tick181_neutral_outpost_native_hidden"]=source_hit
 result["actual_classification"]="native_neutral_outpost_attachment_hidden_by_design" if source_hit else ("native_partial_mask_absent_by_design" if hit else ("native_paid_source_excluded_by_design" if paid_hit else "HOLD exact prior stock43 condition not reproduced"))
 ck(hit or paid_hit or source_hit,"actual stock43 tick181 visible center and exact native role art authority absence")
 ck(files().is_empty(),"actual no save file writes")
 if not capture(b,"actual-stock43-tick186-native-wire.json"):b.dispose();finish();return
 b.dispose();finish()

const FULL_ATTACH_SCHEMA:="vc-r281-current-outpost-stock-presentation/1"
func capture_full_outpost_stock(v,raw_stocks:Array)->Dictionary:
 var g=v.sim
 var rows:Array=[]
 var valid:bool=true
 if g.players.size()!=4 or g.map.hex or g.map.radius!=128 or g.map.width!=257 or v.seat!=0:
  return {"schema":FULL_ATTACH_SCHEMA,"eligible":false,"valid":false,"rows":[],"public":false}
 for raw:Dictionary in raw_stocks:
  if int(raw.kind) not in [0,1,2]:continue
  var id:int=int(raw.id)
  if id<0 or id>=g.stock.size():valid=false;break
  var p:Dictionary=g.stock[id]
  if int(p.get("source",-1))<0:continue
  var source:int=int(p.source)
  if source>=g.outposts.size() or p.has("farm_site") or p.has("woodlot_site") or g.map.stock_mask.has(p.pos) or int(p.id)!=id or int(p.kind)!=int(raw.kind) or int(p.left)<=0 or int(p.left)!=int(raw.left) or int(p.owner)!=int(raw.owner) or [p.pos.x,p.pos.y]!=raw.cell or [v.where(p.pos).x,v.where(p.pos).y,v.where(p.pos).z]!=raw.world or not v.visible_now(p.pos) or not g._visible(v.seat,p.pos):
   valid=false;break
  var outpost:Dictionary=g.outposts[source]
  if not outpost.stocks.has(id) or int(g.flag_stock_cells.get(p.pos,-1))!=id or int(outpost.owner)!=int(p.owner):
   valid=false;break
  if not v.resource_views.has(id) or v.resource_views[id].size()!=1:
   valid=false;break
  var marker:Node3D=v.resource_views[id][0] as Node3D
  if not is_instance_valid(marker) or marker.position.distance_to(v.where(p.pos))>.0001 or marker.scale.distance_to(Vector3.ONE*(.40 if int(p.kind)==1 else 1.))>.0001:
   valid=false;break
  var native_visible:bool=marker.visible and marker.is_visible_in_tree()
  if native_visible!=(int(p.owner)>=0):
   valid=false;break
  var cells:Array=[]
  var support_count:int=0
  var full:bool=false
  if native_visible:
   var support:Dictionary=marker_support(v,marker)
   if support.is_empty():
    valid=false;break
   support_count=support.size()
   for c:Vector2i in support:
    if v.visible_now(c) and g._visible(v.seat,c):cells.append([c.x,c.y])
   cells.sort_custom(func(a,b):return a[1]<b[1] or (a[1]==b[1] and a[0]<b[0]))
   full=cells.size()==support_count
  rows.append({"id":id,"kind":int(p.kind),"owner":int(p.owner),"left":int(p.left),"cell":[p.pos.x,p.pos.y],"native_root_scale":[marker.scale.x,marker.scale.y,marker.scale.z],"native_marker_visible":native_visible,"role":"native_outpost_stock_attachment","state":("native_owned_current_full" if full else "native_owned_current_partial") if native_visible else "native_neutral_hidden","actual_support_full_current":full,"actual_support_cell_count":support_count,"actual_current_support_cells":cells})
 return {"schema":FULL_ATTACH_SCHEMA,"eligible":true,"valid":valid,"rows":rows if valid else [],"public":false}

# Actual source marker mesh physical support; conservative triangle AABB.
# No hidden cell coordinates are emitted. Marker geometry itself is immutable.
func marker_support(v,marker:Node3D)->Dictionary:
 var cells:Dictionary={}
 var queue:Array=[marker]
 var m:float=.85
 while not queue.is_empty():
  var n:Node=queue.pop_front()
  queue.append_array(n.get_children())
  if not n is MeshInstance3D:continue
  var node:MeshInstance3D=n as MeshInstance3D
  if not node.is_visible_in_tree() or node.mesh==null:return {}
  if node.mesh is ArrayMesh and node.mesh.shadow_mesh!=null:return {}
  for si:int in node.mesh.get_surface_count():
   if node.mesh is ArrayMesh and node.mesh.surface_get_primitive_type(si)!=Mesh.PRIMITIVE_TRIANGLES:return {}
   var a:Array=node.mesh.surface_get_arrays(si)
   if not a[Mesh.ARRAY_VERTEX] is PackedVector3Array:return {}
   var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
   var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] is PackedInt32Array else PackedInt32Array()
   if ix.is_empty():
    ix.resize(pts.size())
    for k:int in ix.size():ix[k]=k
   if ix.size()%3!=0:return {}
   for k:int in range(0,ix.size(),3):
    var p:Array=[]
    for i:int in 3:
     var j:int=ix[k+i]
     if j<0 or j>=pts.size() or not pts[j].is_finite():return {}
     p.append(node.global_transform*pts[j])
    var x0:int=floori(minf(p[0].x,minf(p[1].x,p[2].x))/m+.5)
    var x1:int=floori(maxf(p[0].x,maxf(p[1].x,p[2].x))/m+.5)
    var z0:int=floori(minf(p[0].z,minf(p[1].z,p[2].z))/m+.5)
    var z1:int=floori(maxf(p[0].z,maxf(p[1].z,p[2].z))/m+.5)
    if (x1-x0+1)*(z1-z0+1)>64:return {}
    for z:int in range(z0,z1+1):
     for x:int in range(x0,x1+1):
      var c:=Vector2i(x,z)
      if v.sim.map.distance(c)>=v.sim.map.radius:return {}
      cells[c]=true
 if cells.size()>64:return {}
 return cells

# An adversarial local presentation-only clone, not a game/model edit.
# It exists for one same-tick observation and is removed synchronously.
func check_cache_geometry_clone(view,marker:Node3D)->Dictionary:
 var cache=OutpostCache.NativeSurfaceCache.new()
 cache.bind_scope(view)
 var clone:Node3D=marker.duplicate() as Node3D
 marker.get_parent().add_child(clone)
 clone.global_transform=marker.global_transform
 var queue:Array=[clone]
 var target:MeshInstance3D
 while not queue.is_empty():
  var n:Node=queue.pop_front()
  queue.append_array(n.get_children())
  if n is MeshInstance3D and n.mesh is ArrayMesh:
   target=n
   break
 if target==null:
  clone.free();cache.reset()
  return {"valid":false,"reason":"actual original marker clone does not contain an ArrayMesh"}
 var before:Dictionary=OutpostCache.marker_support(view,clone)
 var first:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var first_counts:Dictionary=cache.evidence()
 var repeat:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var repeat_counts:Dictionary=cache.evidence()
 clone.position+=Vector3(1.7,0,0)
 var translated0:Dictionary=OutpostCache.marker_support(view,clone)
 var translated1:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var translated_counts:Dictionary=cache.evidence()
 clone.hide()
 var hidden_before:Dictionary=cache.evidence()
 var hidden0:Dictionary=OutpostCache.marker_support(view,clone)
 var hidden1:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var hidden_after:Dictionary=cache.evidence()
 clone.show()
 var reveal0:Dictionary=OutpostCache.marker_support(view,clone)
 var reveal1:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var reveal_counts:Dictionary=cache.evidence()
 var original:Mesh=target.mesh
 var replacement:ArrayMesh=original.duplicate(true) as ArrayMesh
 target.mesh=replacement
 var replaced0:Dictionary=OutpostCache.marker_support(view,clone)
 var replaced1:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var replaced_counts:Dictionary=cache.evidence()
 # Explicit source-change event on the same actual replacement mesh.
 # Change one copied local source surface (all other native surfaces retained).
 var shape:Array=replacement.surface_get_arrays(0)
 var changed_pts:PackedVector3Array=shape[Mesh.ARRAY_VERTEX]
 for i:int in changed_pts.size():changed_pts[i]+=Vector3(.85,0,0)
 shape[Mesh.ARRAY_VERTEX]=changed_pts
 var changed_mesh:ArrayMesh=ArrayMesh.new()
 changed_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,shape)
 target.mesh=changed_mesh
 var changed0:Dictionary=OutpostCache.marker_support(view,clone)
 var changed1:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var changed_counts:Dictionary=cache.evidence()
 # Exercise exact same instance signal invalidation; no claim that arbitrary
 # un-signalled dynamic buffer updates are supported.
 changed_mesh.emit_changed()
 var invalidated_counts:Dictionary=cache.evidence()
 var after_signal:Dictionary=OutpostCache.marker_support(view,clone,cache)
 var after_signal_counts:Dictionary=cache.evidence()
 clone.free()
 cache.reset()
 var reset_counts:Dictionary=cache.evidence()
 var valid:bool=not before.is_empty() and first==before and repeat==before and repeat_counts.hits>first_counts.hits and not translated0.is_empty() and translated0!=before and translated1==translated0 and translated_counts.hits>repeat_counts.hits and hidden0.is_empty() and hidden1.is_empty() and hidden_before==hidden_after and reveal0==translated0 and reveal1==reveal0 and reveal_counts.hits>translated_counts.hits and replaced0==translated0 and replaced1==replaced0 and replaced_counts.misses>reveal_counts.misses and not changed0.is_empty() and changed1==changed0 and changed_counts.misses>replaced_counts.misses and invalidated_counts.invalidations>changed_counts.invalidations and after_signal==changed0 and after_signal_counts.misses>invalidated_counts.misses and reset_counts.mesh_count==0 and reset_counts.surface_count==0 and reset_counts.local_array_bytes_upper_bound==0
 return {"valid":valid,"scope":"isolated local presentation clone, no native gameplay state or fog export mutation","before":before.size(),"translated":translated0.size(),"changed":changed0.size(),"first_counts":first_counts,"repeat_counts":repeat_counts,"translated_counts":translated_counts,"hidden_before":hidden_before,"hidden_after":hidden_after,"reveal_counts":reveal_counts,"replaced_counts":replaced_counts,"changed_counts":changed_counts,"invalidated_counts":invalidated_counts,"after_signal_counts":after_signal_counts,"reset_counts":reset_counts}
