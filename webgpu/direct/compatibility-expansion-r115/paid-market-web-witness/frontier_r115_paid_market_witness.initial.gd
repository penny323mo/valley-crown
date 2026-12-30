extends RefCounted
## Passive private native actual browser observation, never issues an order.
## Records genuine existing UI callback bank/age/site changes atomically.
## Only known local fixture plots; current native fog and legal occupancy
## gate applied before exposing the actual screen point. No hidden paths.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PLOTS={"barracks":Vector2i(67,8),"market":Vector2i(62,9)}
var model_id:int=0
var rows:Array[Dictionary]=[]
func reset():
 model_id=0;rows.clear()
func _scope(v)->bool:return Scope.active_view(v) and not v.get_viewport().disable_3d and v.spacing_render_bridge!=null and v.spacing_render_bridge.transition_state=="native"
func _session(v):
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
func _snapshot(v)->Dictionary:
 var p:Dictionary=v.sim.players[v.seat]
 return {"tick":v.sim.ticks,"bank":v.sim.bank(v.seat).duplicate(),"age":p.age,"age_left":maxi(0,int(p.age_ready)-v.sim.ticks),"site_count":v.sim.sites.size(),"picked":v.picked_units().duplicate(),"pending":v.pending,"model_instance":str(v.sim.get_instance_id())}
func before(v,label:String,screen:Vector2=Vector2.ZERO)->Dictionary:
 if not _scope(v) or label not in ["grand_age","barracks","market"]:return {}
 _session(v)
 var d:=_snapshot(v);d["label"]=label
 if label!="grand_age":
  if v.pending!=label:return {}
  var c:Vector2i=v.cell_at(v.ground_on_screen(screen))
  if not v.visible_now(c) or not v.sim._visible(v.seat,c):return {}
  d["actual_screen"]=[screen.x,screen.y];d["actual_cell"]=[c.x,c.y]
 return d
func after(v,b:Dictionary):
 if b.is_empty() or not _scope(v) or str(v.sim.get_instance_id())!=b.model_instance:return
 var a:=_snapshot(v);var label:String=b.label
 # Both snapshots are the same native UI callback; no simulation tick
 # advance can be inserted between debit observations.
 var delta:Array=[]
 for i:int in 3:delta.append(int(b.bank[i])-int(a.bank[i]))
 var record:Dictionary={"label":label,"before":b,"after":a,"actual_bank_delta":delta,"same_native_tick":b.tick==a.tick,"actual_native_callback_only":true,"accepted":false}
 if label=="grand_age":
  record["accepted"]=b.age==1 and a.age==1 and b.age_left==0 and a.age_left>0 and delta==[80,60,30]
 elif a.site_count==b.site_count+1:
  var id:int=a.site_count-1;var site:Dictionary=v.sim.sites[id]
  if site.owner==v.seat and site.kind==label and v.visible_now(site.pos) and v.sim._visible(v.seat,site.pos):
   var fp:Array=v.sim.site_footprint(label,site.pos,site.get("legacy_pad",false))
   if fp.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):
    record["paid_site"]={"id":id,"kind":site.kind,"builder":site.builder,"cell":[site.pos.x,site.pos.y],"footprint":fp.map(func(c):return [c.x,c.y]),"done":site.done}
    record["accepted"]=delta==v.sim._building_spec(label).cost
 rows.append(record)
 if rows.size()>8:rows.pop_front()
func _actual_screen(v,c:Vector2i)->Dictionary:
 var at:Vector3=v.where(c)
 if v.camera.is_position_behind(at):return {}
 var s:Vector2=v.camera.unproject_position(at)
 if not v.get_viewport().get_visible_rect().has_point(s):return {}
 if v.spacing_render_bridge._world_input_exclusions().any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(s)):return {}
 if v.cell_at(v.ground_on_screen(s))!=c:return {}
 return {"cell":[c.x,c.y],"point":[s.x,s.y]}
func _candidate(v)->Dictionary:
 var g=v.sim;var kind:String=v.pending
 if not PLOTS.has(kind):return {}
 var picked:Array=v.picked_units()
 if picked.size()!=1:return {}
 var worker:int=picked[0];var a:Dictionary=g._actor(v.seat,worker,true)
 if a.is_empty() or a.mode=="build":return {}
 var c:Vector2i=PLOTS[kind]
 var fp:Array=g.site_footprint(kind,c)
 if not fp.all(func(q):return v.visible_now(q) and g._visible(v.seat,q)):return {}
 if fp.any(func(q):return not g._free(q) or g.live_flag_stock_at(q) or g.map.artery_cells.has(q)):return {}
 if g.people.values().any(func(q):return q.hp>0. and q.pos in fp):return {}
 for player:Dictionary in g.players:
  if g.map.distance(c-player.entry)<=g.map.yard_radius+1 and (player.seat!=v.seat or not g._clears_home_drive(player,fp)):return {}
 for flag:Dictionary in g.outposts:
  if g.map.distance(c-flag.pos)<=g.map.yard_radius+2:return {}
 var cost:Array=g._building_spec(kind).cost
 if not range(3).all(func(i):return g.bank(v.seat)[i]>=cost[i]):return {}
 if kind=="market" and (not g.market_enabled() or g.players[v.seat].age<2 or g.market_count(v.seat)>=1 or fp.size()!=21):return {}
 var contacts:Array=g.site_contact(kind,c).filter(func(q):return v.visible_now(q) and g._visible(v.seat,q) and g._free(q))
 if contacts.is_empty():return {}
 var screen:=_actual_screen(v,c)
 if screen.is_empty():return {}
 # Full native build command remains authoritative. Do NOT invoke _search,
 # route cache, build_open or preview repeatedly during a Web readback.
 # Existing native known-plot candidate is only local visible preflight.
 screen.merge({"kind":kind,"worker":worker,"footprint_count":fp.size(),"actual_tick":g.ticks,"actual_visible_local_preflight":true,"route_and_payment_not_admitted_until_native_callback":true})
 return screen
func receipt(v)->Dictionary:
 if not _scope(v):return {}
 _session(v)
 var g=v.sim
 var market:Array=[]
 for i:int in g.sites.size():
  var s:Dictionary=g.sites[i]
  if s.kind!="market" or s.owner!=v.seat or not s.done or s.hp<=0.:continue
  var fp:Array=g.site_footprint("market",s.pos,s.get("legacy_pad",false))
  if fp.size()!=21 or not fp.all(func(c):return v.visible_now(c) and g._visible(v.seat,c)):continue
  var point:=_actual_screen(v,s.pos)
  if not point.is_empty():market.append({"id":i,"cell":point.cell,"point":point.point,"actual_current_completed":true,"actual_footprint_cells":21})
 return {"schema":"vc-r115-paid-market-passive-native-witness/1","model_instance":str(g.get_instance_id()),"actual_tick":g.ticks,"observation_only":true,"actual_callback_trace":rows.duplicate(true),"actual_visible_plot":_candidate(v),"actual_current_market_screen_points":market}
