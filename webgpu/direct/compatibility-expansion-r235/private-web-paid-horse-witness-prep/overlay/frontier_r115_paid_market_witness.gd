extends RefCounted
## Passive private native actual browser observation, never issues an order.
## Records genuine existing UI callback bank/age/site changes atomically.
## Only known local fixture plots; current native fog and legal occupancy
## gate applied before exposing the actual screen point. No hidden paths.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PLOTS={"barracks":Vector2i(67,8),"market":Vector2i(62,9),"stable":Vector2i(67,8)}
func horse_witness_enabled()->bool:return "--r219-native-authored-horse-pilot" in OS.get_cmdline_user_args() and "--r235-private-paid-horse-observer" in OS.get_cmdline_user_args()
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
 if not _scope(v) or (label not in ["grand_age","barracks","market"] and (not horse_witness_enabled() or label not in ["stable","horse"])):return {}
 _session(v)
 var d:=_snapshot(v);d["label"]=label
 if label=="horse":
  var id:int=v.selected_facility
  if id<0 or id>=v.sim.sites.size():return {}
  var site:Dictionary=v.sim.sites[id]
  if site.owner!=v.seat or site.kind!="stable" or not site.done or not v.visible_now(site.pos) or not v.sim._visible(v.seat,site.pos):return {}
  d["facility"]=id;d["queue"]=site.queue.duplicate(true);d["own_horse_ids"]=_own_horses(v)
 elif label!="grand_age":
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
 elif label=="horse":
  var id:int=b.facility
  if id>=0 and id<v.sim.sites.size() and v.selected_facility==id:
   var site:Dictionary=v.sim.sites[id]
   if site.owner==v.seat and site.kind=="stable" and site.done and v.visible_now(site.pos) and v.sim._visible(v.seat,site.pos):
    record["actual_training"]={"facility":id,"prior_queue":b.queue,"current_queue":site.queue.duplicate(true),"own_horse_ids_before":b.own_horse_ids,"own_horse_ids_after":_own_horses(v),"actual_native_seconds":v.sim.training_seconds(v.seat,"horse")}
    record["accepted"]=delta==[43,12,15] and site.queue.size()==b.queue.size()+1 and site.queue.slice(0,b.queue.size())==b.queue and site.queue.back().kind=="horse" and is_equal_approx(site.queue.back().left,record.actual_training.actual_native_seconds) and b.own_horse_ids==record.actual_training.own_horse_ids_after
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
 if not PLOTS.has(kind) or (kind=="stable" and not horse_witness_enabled()):return {}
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
 var target:Vector3=v.where(c)
 if v.camera.is_position_behind(target):return {}
 var projected:Vector2=v.camera.unproject_position(target)
 var screen:=_actual_screen(v,c)
 if screen.is_empty():screen={"cell":[c.x,c.y],"point":[]}
 screen["projected_point"]=[projected.x,projected.y];screen["tap_ready"]=not screen.point.is_empty()
 # Full native build command remains authoritative. Do NOT invoke _search,
 # route cache, build_open or preview repeatedly during a Web readback.
 # Existing native known-plot candidate is only local visible preflight.
 screen.merge({"kind":kind,"worker":worker,"footprint_count":fp.size(),"actual_tick":g.ticks,"actual_visible_local_preflight":true,"route_and_payment_not_admitted_until_native_callback":true})
 return screen
func _own_keep_point(v)->Dictionary:
 var p:Dictionary=v.sim.players[v.seat]
 if p.hp<=0. or (not v.picked_units().is_empty() and p.hp<v.sim.HOME_HP):return {}
 var cells:Array=v.sim.civic_keep_footprint(v.seat)
 if not cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):return {}
 var h:Node3D=v.keep_views.get(v.seat)
 if not is_instance_valid(h):return {}
 var mesh:=h.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if mesh==null or mesh.mesh==null or not mesh.is_visible_in_tree():return {}
 var vp:Rect2=v.get_viewport().get_visible_rect()
 var excludes:Array=v.spacing_render_bridge._world_input_exclusions()
 # Query existing native hit body at center and inside actual roof, not
 # a decorative image bounding box. No actor or repair action intercept.
 var b:=mesh.mesh.get_aabb()
 for at:Vector3 in [v.where(p.keep),mesh.to_global(b.get_center()),mesh.to_global(Vector3(b.get_center().x,b.end.y*.75,b.get_center().z))]:
  if v.camera.is_position_behind(at):continue
  var s:Vector2=v.camera.unproject_position(at)
  if not vp.has_point(s) or excludes.any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(s)):continue
  var ground:Vector3=v.ground_on_screen(s);var cell:Vector2i=v.cell_at(ground)
  if not v.visible_now(cell) or not v.sim._visible(v.seat,cell):continue
  if v.stronghold_at(cell,ground,-v.camera.global_transform.basis.z)!=v.seat or v.preview_worker_tap_direct_id(s)>=0:continue
  return {"point":[s.x,s.y],"actual_native_keep":v.seat,"actual_direct_actor_absent":true,"actual_owner_keep_no_repair_context":true}
 return {}

func _market_rect(v,id:int)->Dictionary:
 # Exact current authored visual mesh group and old retained roof. Clip
 # actual geometry projection, not a generated screenshot or label.
 if not v.facilities.has(id):return {}
 var h:Node3D=v.facilities[id].get("model")
 if not is_instance_valid(h):return {}
 var grp:=h.get_node_or_null("R114AuthoredMerchantVisualOnly") as Node3D
 var roof:=h.get_node_or_null("WeatheredRoof") as MeshInstance3D
 if grp==null or not grp.is_visible_in_tree() or roof==null or not roof.is_visible_in_tree():return {}
 # All current visible market geometry, excluding ONLY the two known
 # R114 donor meshes hidden by the exact admitted R116 semantic helper.
 # The retained R114 rear and native WeatheredRoof remain mandatory.
 var nodes:Array=grp.find_children("*","MeshInstance3D",true,false)
 var semantic:=grp.get_node_or_null("R116SemanticMarketVisualOnly") as Node3D
 if semantic!=null:
  if not semantic.is_visible_in_tree():return {}
  var matching:Array=v.r116_market_hd.receipt(v).actual_markets.filter(func(row):return row.site==id and row.owner==v.seat and row.actual_native_cells==21 and row.actual_original_query_and_roof_preserved and row.actual_stalls.size()==2)
  if matching.size()!=1:return {}
  var active:Dictionary=v.r116_market_hd.rows.get(h.get_instance_id(),{})
  if active.is_empty() or active.holder!=h or active.group!=semantic:return {}
  if active.prior_nodes.size()!=2 or active.stalls.size()!=2 or active.rear==null or not is_instance_valid(active.rear) or not active.rear.is_visible_in_tree() or active.rear.mesh!=active.rear_mesh or not nodes.has(active.rear):return {}
  var allowed_hidden:Array=[]
  for k:Dictionary in active.prior_nodes:
   var donor:MeshInstance3D=k.node
   if not is_instance_valid(donor) or donor.visible or donor.is_visible_in_tree() or not nodes.has(donor):return {}
   var replacement:Array=active.stalls.filter(func(s):return s.prior_node==donor and donor.mesh==s.prior_mesh and donor.global_transform.is_equal_approx(s.prior_transform) and is_instance_valid(s.node) and s.node.is_visible_in_tree() and s.node.mesh==s.mesh and nodes.has(s.node))
   if replacement.size()!=1:return {}
   allowed_hidden.append(donor)
  if allowed_hidden.size()!=2 or allowed_hidden[0]==allowed_hidden[1]:return {}
  var visible:Array=[]
  for n:MeshInstance3D in nodes:
   if allowed_hidden.has(n):continue
   if not n.is_visible_in_tree():return {}
   visible.append(n)
  nodes=visible
  if nodes.size()!=3 or not nodes.has(active.rear):return {}
 nodes.append(roof)
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 for n:MeshInstance3D in nodes:
  if n.mesh==null or not n.is_visible_in_tree():return {}
  var b:=n.mesh.get_aabb()
  for x:float in [b.position.x,b.end.x]:
   for y:float in [b.position.y,b.end.y]:
    for z:float in [b.position.z,b.end.z]:
     var p:=n.to_global(Vector3(x,y,z))
     if v.camera.is_position_behind(p):return {}
     var q:Vector2=v.camera.unproject_position(p);lo=lo.min(q);hi=hi.max(q)
 var rect:=Rect2(lo,hi-lo)
 var vp:Rect2=v.get_viewport().get_visible_rect()
 return {"actual_visual_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_canvas_contains":vp.encloses(rect),"actual_hud_overlap":v.spacing_render_bridge._world_input_exclusions().any(func(x):return Rect2(x[0],x[1],x[2],x[3]).intersects(rect)),"actual_authored_mesh_count":nodes.size()}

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
  var rect:=_market_rect(v,i)
  if not rect.is_empty():
   var row:Dictionary={"id":i,"cell":[s.pos.x,s.pos.y],"point":point.get("point",[]),"actual_current_completed":true,"actual_footprint_cells":21}
   row.merge(rect);market.append(row)
 var result:Dictionary={"schema":"vc-r115-paid-market-passive-native-witness/1","model_instance":str(g.get_instance_id()),"actual_tick":g.ticks,"observation_only":true,"actual_callback_trace":rows.duplicate(true),"actual_visible_plot":_candidate(v),"actual_keep_select_point":_own_keep_point(v),"actual_current_market_screen_points":market}
 if horse_witness_enabled():result["r235_paid_horse_observer"]=_horse_receipt(v)
 return result
func _own_horses(v)->Array:
 return v.sim.people.keys().filter(func(id):return v.sim.people[id].kind=="horse" and v.sim.people[id].seat==v.seat and v.sim.people[id].hp>0.)
func _horse_receipt(v)->Dictionary:
 var g=v.sim;var stable:Array=[];var horses:Array=[]
 for id:int in g.sites.size():
  var s:Dictionary=g.sites[id]
  if s.kind!="stable" or s.owner!=v.seat or not s.done or s.get("hp",1.)<=0. or not v.visible_now(s.pos) or not g._visible(v.seat,s.pos):continue
  var fp:Array=g.site_footprint("stable",s.pos,s.get("legacy_pad",false))
  if not fp.all(func(c):return v.visible_now(c) and g._visible(v.seat,c)):continue
  var projected:Vector2=v.camera.unproject_position(v.where(s.pos))
  var screen:Dictionary=_actual_screen(v,s.pos)
  var point:Array=[]
  if not screen.is_empty() and v.facility_at(v.ground_on_screen(projected),-v.camera.global_transform.basis.z)==id and v.preview_worker_tap_direct_id(projected)<0:point=screen.point
  stable.append({"id":id,"cell":[s.pos.x,s.pos.y],"actual_footprint":fp.map(func(c):return [c.x,c.y]),"actual_native_select_point":point,"actual_projected_center":[projected.x,projected.y],"actual_native_queue":s.queue.duplicate(true)})
 var helper=v.r219_horse_detail
 var witness:Dictionary=helper.receipt(v)
 for row:Dictionary in witness.actual_current_rows:
  var id:int=row.id
  if not helper.bound.has(id):continue
  var r:Dictionary=helper.bound[id]
  var n:MeshInstance3D=r.mesh
  if not n.is_visible_in_tree() or n.mesh==null:continue
  var b:=n.mesh.get_aabb();var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
  var valid:=true
  for x:float in [b.position.x,b.end.x]:
   for y:float in [b.position.y,b.end.y]:
    for z:float in [b.position.z,b.end.z]:
     var p:Vector3=n.to_global(Vector3(x,y,z))
     if v.camera.is_position_behind(p):valid=false
     var q:Vector2=v.camera.unproject_position(p);lo=lo.min(q);hi=hi.max(q)
  if not valid or not lo.is_finite() or not hi.is_finite():continue
  var rect:=Rect2(lo,hi-lo);var vp:Rect2=v.get_viewport().get_visible_rect()
  var projected:Vector2=v.camera.unproject_position(r.actor.position+Vector3.UP*.52)
  horses.append({"id":id,"actual_projected_mesh_local_aabb_rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"actual_projected_mesh_aabb_not_raster_or_animated_vertex_bounds":true,"actual_canvas_contains":vp.encloses(rect),"actual_hud_overlap":v.spacing_render_bridge._world_input_exclusions().any(func(x):return Rect2(x[0],x[1],x[2],x[3]).intersects(rect)),"actual_native_actor_query":v.preview_worker_tap_direct_id(projected),"actual_orthographic_size":v.camera.size})
 return {"schema":"vc-r235-private-native-paid-horse-passive/1","actual_observation_only":true,"actual_current_stables":stable,"actual_current_horse_mesh_rects":horses,"actual_owned_horse_ids":_own_horses(v),"actual_current_source_witness":witness}

