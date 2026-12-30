extends SceneTree
## Headless actual production-native method proof. NO InputEvent synthesis,
## no signal emission, no model setup override, no fabricated selection.
## Direct calls enter the same production router/button/world-point handlers.
## Physical touch delivery remains independently unverified.
const Router=preload("res://frontier_r121_native_match_router.gd")
const Slot=preload("res://frontier_r118_four_manual_slot.gd")
const Placement=preload("res://frontier_r72_duel_house_placement.gd")
const Duel=preload("res://frontier_r62_duel_art_scope.gd")
const Six=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Footprint=preload("res://frontier_team_role_occupancy.gd")
const FRAME_BOUND:=160
const LAYOUT_READY_FRAME_BOUND:=12
var failures:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r127-current-quality-combined-native-layout-routes-proof/1","title_readiness":[],"modal_readiness":[],"prior_title_hold_receipt_sha256":"62ea94a747d146b02b30401624a0e1447883feba380cf2e96b9e1543c060c764","actual_native_method_scope":true,"physical_touch":false,"synthetic_input_events":false,"browser":false,"phone":false,"public":false,"routes":[]}
var deposit_events:Array=[]

func _initialize():call_deferred("run")
func check(ok:bool,message:String)->bool:
	if not ok:failures.append(message);printerr("FAIL ",message)
	return ok
func finish():
	evidence["failures"]=failures
	evidence["duel_exact_hd_binding_qualified"]=evidence.routes.any(func(r):return r.count==2 and r.get("duel_exact_hd_binding_qualified",false))
	evidence["pass"]=failures.is_empty() and evidence.routes.size()==2 and evidence.routes.all(func(r):return r.get("returned_to_shared_title",false))
	print("R127_CURRENT_QUALITY_COMBINED_NATIVE_ROUTES "+JSON.stringify(evidence))
	quit(0 if evidence.pass else 1)
func xy(q:Vector2i)->Array:return [q.x,q.y]
func current(v,q:Vector2i)->bool:
	return v.sim.map.distance(q)<v.sim.map.radius and v.visible_now(q) and v.sim._visible(0,q)
func exact(v,count:int)->bool:
	return Duel.active_view(v) if count==2 else Six.active_view(v)
func ui_clear(v,at:Vector2)->bool:
	var vp:Rect2=v.get_viewport().get_visible_rect()
	if not vp.has_point(at):return false
	for n:Node in v.find_children("*","Control",true,false):
		var c:=n as Control
		if not is_instance_valid(c) or not c.is_visible_in_tree() or (c.mouse_filter!=Control.MOUSE_FILTER_STOP and not c is Button):continue
		var rect:Rect2=c.get_global_rect().intersection(vp)
		if rect.has_point(at):return false
	return true
func button_live(v,b:Button)->bool:
	if not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree() or b.pressed.get_connections().is_empty():return false
	var r:Rect2=b.get_global_rect().intersection(v.get_viewport().get_visible_rect())
	var parent:Node=b.get_parent()
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:r=r.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	return r.size.x>=44. and r.size.y>=44.
# Preserve original button_live criterion exactly. Record actual geometry
# before the first bounded wait and after engine's own deferred layout,
# not fake input, forced layout, resize or an arbitrary fixed delay.
func _rect_tuple(r:Rect2)->Array:return [r.position.x,r.position.y,r.size.x,r.size.y]

func _layout_button_observation(v,b)->Dictionary:
	var row:Dictionary={"exists":is_instance_valid(b),"viewport":_rect_tuple(v.get_viewport().get_visible_rect()) if is_instance_valid(v) else [],"root_window_size":[root.size.x,root.size.y],"live":false}
	if not is_instance_valid(v) or not is_instance_valid(b):return row
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var r:Rect2=b.get_global_rect().intersection(vp)
	var parent:Node=b.get_parent()
	var clip_chain:Array=[]
	while is_instance_valid(parent):
		if parent is Control and parent.clip_contents:
			var prior:Rect2=r
			r=r.intersection(parent.get_global_rect())
			clip_chain.append({"name":String(parent.name),"before":_rect_tuple(prior),"after":_rect_tuple(r)})
		parent=parent.get_parent()
	var methods:Array=[]
	for conn:Dictionary in b.pressed.get_connections():
		var callback:Callable=conn.callable
		methods.append(String(callback.get_method()))
	var scale:Vector2=v.get_viewport().get_stretch_transform().get_scale().abs()
	row.merge({"name":String(b.name),"in_tree":b.is_inside_tree(),"visible":b.is_visible_in_tree(),"disabled":b.disabled,"pressed_connection_count":methods.size(),"pressed_methods":methods,"rect":_rect_tuple(b.get_global_rect()),"clip":_rect_tuple(r),"clip_chain":clip_chain,"logical_clip_meets_original_44_each":r.size.x>=44. and r.size.y>=44.,"viewport_stretch_scale":[scale.x,scale.y],"physical_clip_observation":[r.size.x*scale.x,r.size.y*scale.y],"live":button_live(v,b)},true)
	return row

func _hub_observation(router:Node,expected_view_id:int)->Dictionary:
	var h:Node=current_scene
	var row:Dictionary={"scene_present":is_instance_valid(h),"expected_view_id":expected_view_id,"current_count":router.current_count,"router_pending":router.pending,"route_epoch":router.r122_route_epoch,"exact_view":false,"title_active":false,"transition_pending":true,"lab_new_pending":true,"menu_valid":false,"records_modal_present":true,"router_current_hub":false,"layout_waiting":true,"button":{"exists":false,"live":false},"gate":false}
	if not is_instance_valid(h):return row
	row["current_view_id"]=h.get_instance_id()
	row["actual_script_path"]=h.get_script().resource_path if h.get_script()!=null else ""
	row["exact_view"]=router._exact_view(h,Router.MODES[4])
	if not row.exact_view:return row
	row["title_active"]=h.title_active
	row["transition_pending"]=h.transition_pending
	row["lab_new_pending"]=h.lab_new_pending
	row["menu_valid"]=is_instance_valid(h.lab_menu)
	row["records_modal_present"]=row.menu_valid and h.lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)!=null
	row["router_current_hub"]=router._current_hub(h)
	row["button"]=_layout_button_observation(h,h.title_new)
	if is_instance_valid(h.title_new):
		var title:Node=h.title_new.get_parent()
		if is_instance_valid(title):
			row["layout_waiting"]=bool(title.get("layout_waiting"))
			if title is Control:row["title_root_rect"]=_rect_tuple(title.get_global_rect())
	# Same original gate. Stability is an additional settle condition, never
	# replacing/shrinking any current actionable button geometry requirement.
	row["gate"]=row.current_view_id==expected_view_id and row.router_current_hub and router.current_count==4 and not router.pending and row.button.live
	return row

func await_actual_hub_layout(router:Node,next_count:int)->bool:
	var h:Node=current_scene
	var expected_id:int=h.get_instance_id() if is_instance_valid(h) else 0
	var samples:Array=[]
	var last:Array=[]
	for frame:int in range(LAYOUT_READY_FRAME_BOUND+1):
		var row:Dictionary=_hub_observation(router,expected_id)
		row["frame"]=frame
		samples.append(row)
		var geometry:Array=row.button.get("clip",[])
		if row.gate and not row.layout_waiting and not last.is_empty() and geometry==last:
			evidence.title_readiness.append({"next_count":next_count,"samples":samples,"qualified":true,"stable_current_layout_frame":frame})
			return true
		last=geometry if row.gate and not row.layout_waiting else []
		if frame<LAYOUT_READY_FRAME_BOUND:await process_frame
	evidence.title_readiness.append({"next_count":next_count,"samples":samples,"qualified":false,"last":samples[-1]})
	return false

func await_actual_mode_layout(hub:Node,router:Node,selector:Node,count:int)->bool:
	var samples:Array=[]
	var last:Array=[]
	for frame:int in range(LAYOUT_READY_FRAME_BOUND+1):
		var item:Button=selector.find_child("R121ActualMode"+str(count),true,false) as Button if is_instance_valid(selector) else null
		var row:Dictionary=_layout_button_observation(hub,item)
		row["frame"]=frame
		row["same_current_hub"]=is_instance_valid(hub) and current_scene==hub and router._current_hub(hub)
		row["selector_current_tree"]=is_instance_valid(selector) and selector.is_inside_tree() and selector.is_visible_in_tree() and not selector.busy
		samples.append(row)
		var geometry:Array=row.get("clip",[])
		var gate:bool=row.live and row.same_current_hub and row.selector_current_tree
		if gate and not last.is_empty() and geometry==last:
			evidence.modal_readiness.append({"count":count,"samples":samples,"qualified":true,"stable_current_layout_frame":frame})
			return true
		last=geometry if gate else []
		if frame<LAYOUT_READY_FRAME_BOUND:await process_frame
	evidence.modal_readiness.append({"count":count,"samples":samples,"qualified":false,"last":samples[-1]})
	return false

func refresh(v):
	# Zero delta is the actual native view's exact pose snap for readback.
	v.refresh(0.)
	for _frame:int in 2:await process_frame
func advance_until(v,condition:Callable,limit:int)->bool:
	for _i:int in limit:
		if condition.call():return true
		if v.sim.winner>=0:return false
		v.advance_one() # actual normal per-tick model + bot update, not direct treasury mutation
	return condition.call()
func map_check(v,count:int,row:Dictionary)->bool:
	var g=v.sim
	var m=g.map
	if not check(exact(v,count) and g.players.size()==count and m.player_count==count and m.width==(197 if count==2 else 337) and m.radius==(98 if count==2 else 168) and m.hex==(count==6),"exact current map/model/controller "+str(count)):return false
	if not check(v.keep_views.size()==count and v.sight_now.size()==m.width*m.width and v.sight_then.size()==m.width*m.width and g.home_food_handoff_seat==0 and v.bots.human_seat==0 and is_same(v.bots.match_state,g),"actual current keep and fog arrays "+str(count)):return false
	var entries:Dictionary={};var keeps:Dictionary={};var teams:=[0,0];var homes:Array=[]
	for i:int in count:
		var p:Dictionary=g.players[i]
		if not check(p.seat==i and p.hp>0. and p.team in [0,1] and not entries.has(p.entry) and not keeps.has(p.keep),"distinct current living seat "+str(i)):return false
		entries[p.entry]=true;keeps[p.keep]=true;teams[p.team]+=1
		if i>0 and not check(v.bots._selected(i),"actual non-human bot selected "+str(i)):return false
		var totals:Array=[0,0,0]
		for stock:Dictionary in m.seats[i].resources:totals[stock.kind]+=stock.amount
		if not check(totals==[660,840,240],"authored equal home totals "+str(i)):return false
		if not check(p.worker_ids.size()==7 and p.troop_ids.size()==2,"actual opening roster "+str(i)):return false
		if not check(v.visible_now(p.entry)==g._visible(0,p.entry) and v.visible_now(p.keep)==g._visible(0,p.keep),"current initial sampled fog exact "+str(i)):return false
		if p.team!=g.players[0].team and not check(not v.visible_now(p.keep) and not g._visible(0,p.keep),"enemy keep not artificially revealed "+str(i)):return false
		homes.append({"seat":i,"team":p.team,"keep":xy(p.keep),"entry":xy(p.entry),"authored_totals":totals,"native_bank":g.bank(i),"workers":p.worker_ids.size(),"troops":p.troop_ids.size(),"bot":i>0})
	if not check(teams==[count/2,count/2],"equal native teams"):return false
	row["opening"]={"homes":homes,"width":m.width,"radius":m.radius,"hex":m.hex,"model":g.open_identity,"geometry":m.mirror_layout_id,"fog_cells":v.sight_now.size(),"tick":g.ticks,"instance_id":g.get_instance_id()}
	if count==6:
		var flags:Array=[];var n:=0
		for i:int in g.outposts.size():
			var f:Dictionary=g.outposts[i]
			var total:Array=[0,0,0]
			for id:int in f.stocks:
				var pile:Dictionary=g.stock[id]
				if not check(pile.source==i and pile.owner==-1,"initial true neutral same flag source"):return false
				total[pile.kind]+=pile.left;n+=1
			if not check(f.stocks.size()==7 and total==[230,260,85],"R102 native neutral flag totals"):return false
			flags.append({"flag":i,"stock_count":f.stocks.size(),"totals":total})
		if not check(flags.size()==7 and n==49,"R102 actual 49 physical neutral nodes"):return false
		row["neutral_fairness"]=flags
	return true
func choose_worker(v)->Dictionary:
	for id:int in v.sim.players[0].worker_ids:
		var a:Dictionary=v.sim._actor(0,id,true)
		if a.is_empty() or a.cargo!=0 or a.mode=="build" or not v.units.has(id) or not v.units[id].is_visible_in_tree() or not current(v,a.pos):continue
		var at:Vector2=v.camera.unproject_position(v.units[id].position+Vector3.UP*.52)
		if not ui_clear(v,at) or v.preview_worker_tap_direct_id(at)!=id or not v.preview_worker_tap_clear_ground(at):continue
		return {"id":id,"point":at}
	return {}
func no_actor_near(v,at:Vector2)->bool:
	for id:int in v.units:
		var m:Node3D=v.units[id]
		if m.is_visible_in_tree() and v.camera.unproject_position(m.position+Vector3.UP*.52).distance_to(at)<=22.:return false
	return true
func choose_move(v,id:int)->Dictionary:
	var g=v.sim
	var a:Dictionary=g.people[id]
	var cells:Array=g.map.area(a.pos,10)
	cells.sort_custom(func(x,y):
		var da:int=g.map.distance(x-a.pos)
		var db:int=g.map.distance(y-a.pos)
		return da<db if da!=db else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var checks:=0
	for q:Vector2i in cells:
		var distance:int=g.map.distance(q-a.pos)
		if distance<4 or distance>10 or not current(v,q) or not g._free(q) or not g.home_survey[0].has(q):continue
		if g.people.values().any(func(x):return x.hp>0. and x.pos==q):continue
		if g.stock.any(func(x):return x.owner==0 and x.left>0 and g.map.distance(x.pos-q)<=3):continue
		if g.outposts.any(func(x):return g.map.distance(x.pos-q)<=3):continue
		var at:Vector2=v.camera.unproject_position(v.where(q))
		if not ui_clear(v,at) or not no_actor_near(v,at) or not v.preview_worker_tap_clear_ground(at):continue
		if v.cell_at(v.ground_on_screen(at))!=q:continue
		if checks>=6:break
		checks+=1
		var route:Dictionary=g._repair_path(0,a.pos,[q])
		if route.is_empty() or route.cells.is_empty() or route.goal!=q or route.cells.size()>14:continue
		return {"cell":q,"point":at,"read_only_visible_steps":route.cells.size()}
	return {}
func gather_target(v,id:int)->Dictionary:
	var g=v.sim
	var a:Dictionary=g.people[id]
	var choices:Array=[]
	for stock_id:int in g.players[0].stocks:
		var p:Dictionary=g.stock[stock_id]
		if p.owner!=0 or p.kind!=0 or p.source>=0 or p.left<16 or not current(v,p.pos):continue
		var at:Vector2=v.camera.unproject_position(v.where(p.pos))
		if not ui_clear(v,at) or not no_actor_near(v,at) or not v.preview_worker_tap_clear_ground(at) or v.cell_at(v.ground_on_screen(at))!=p.pos:continue
		choices.append({"id":stock_id,"point":at,"pos":p.pos,"dist":g.map.distance(a.pos-p.pos)})
	choices.sort_custom(func(x,y):return x.dist<y.dist if x.dist!=y.dist else x.id<y.id)
	for p:Dictionary in choices.slice(0,3):
		var path:Dictionary=g._repair_path(0,a.pos,g.map.area(p.pos,3))
		if not path.is_empty():return p
	return {}
func record_deposit(seat:int,worker:int,kind:int,amount:int,origin:int):
	if seat==0:deposit_events.append({"worker":worker,"kind":kind,"amount":amount,"crop_origin":origin})
func choose_house(v,id:int,count:int)->Dictionary:
	var g=v.sim;var a:Dictionary=g.people[id];var entry:Vector2i=g.players[0].entry
	var cells:Array=g.map.area(entry,17)
	cells.sort_custom(func(x,y):
		var da:int=g.map.distance(x-a.pos);var db:int=g.map.distance(y-a.pos)
		return da<db if da!=db else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var full_checks:=0
	for q:Vector2i in cells:
		if not current(v,q) or not g.home_survey[0].has(q) or g.map.distance(q-entry)<5 or q in g.map.seats[0].yards:continue
		var mask:Array=g.site_footprint("housing",q)
		if mask.size()!=(9 if count==2 else 13) or not mask.all(func(c):return current(v,c) and g._free(c) and not g.live_flag_stock_at(c) and not g.map.artery_cells.has(c)):continue
		if g.people.values().any(func(x):return x.hp>0. and x.pos in mask):continue
		if g.players.any(func(p):return g.map.distance(q-p.entry)<=g.map.yard_radius+1 and (p.seat!=0 or not g._clears_home_drive(p,mask))):continue
		if g.outposts.any(func(f):return g.map.distance(q-f.pos)<=g.map.yard_radius+2):continue
		var at:Vector2=v.camera.unproject_position(v.where(q))
		if not ui_clear(v,at) or v.cell_at(v.ground_on_screen(at))!=q:continue
		if full_checks>=3:break
		full_checks+=1
		if count==2:
			if not Placement.inspect(v,id,q,true).ok:continue
		else:
			var extra:Dictionary={}
			for c:Vector2i in mask:extra[c]=true
			var contacts:Array=g.site_contact("housing",q)
			if not g._preview_barracks_routes_survive(entry,0,extra) or not g._preview_barracks_path_exists(a.pos,contacts,extra):continue
		return {"cell":q,"point":at,"mask":mask,"readonly_checks":full_checks}
	return {}

func actual_slice(v,count:int,row:Dictionary)->bool:
	var g=v.sim
	v.set_process(false) # deterministic advancement through v.advance_one below
	await refresh(v)
	if not check(map_check(v,count,row),"opening binding "+str(count)):return false
	var worker:=choose_worker(v)
	if not check(not worker.is_empty(),"one actual currently visible owned worker with exact direct classifier "+str(count)):return false
	var id:int=worker.id
	var start:Vector2i=g.people[id].pos
	var before:Array=g.bank(0)
	v.point(worker.point) # production native physical-release endpoint, NOT fake InputEvent
	if not check(v.picked_units()==[id] and g.bank(0)==before,"native exact select no fee"):return false
	await refresh(v)
	var move:=choose_move(v,id)
	if not check(not move.is_empty(),"current legal clear ground exact projected plan"):return false
	v.point(move.point)
	if not check(g.people[id].mode=="move" and g.people[id].goal==move.cell and v.picked_units()==[id] and g.bank(0)==before,"actual same worker native move accepted"):return false
	if not check(advance_until(v,func():return g.people[id].pos==move.cell and g.people[id].mode=="idle",160),"same actual worker distinct native arrival"):return false
	row["movement"]={"id":id,"start":xy(start),"destination":xy(move.cell),"arrival_tick":g.ticks,"actual_arrival":xy(g.people[id].pos),"native_mode":g.people[id].mode}
	await refresh(v)
	var target:=gather_target(v,id)
	if not check(not target.is_empty() and v.picked_units()==[id],"actual same worker visible own finite food target"):return false
	deposit_events.clear()
	g.resource_deposited.connect(record_deposit)
	v.point(target.point)
	if not check(g.people[id].mode=="gather" and g.people[id].job==target.id,"native stock point actual gather order"):return false
	if not check(advance_until(v,func():return deposit_events.any(func(d):return d.worker==id and d.kind==0 and d.amount>0),260),"actual same worker genuine deposit"):return false
	g.resource_deposited.disconnect(record_deposit)
	row["gather"]={"id":id,"stock":target.id,"native_deposits":deposit_events.filter(func(d):return d.worker==id),"actual_tick":g.ticks}
	await refresh(v)
	if not check(g.people[id].cargo==0 and v.picked_units()==[id],"same unloaded worker pre-build"):return false
	if not v.compact_grid_want_open and button_live(v,v.compact_grid_reopen):v.compact_grid_manual(true)
	await refresh(v)
	var slot:int=v.grand_controls.actions.find("grand_house")
	if not check(slot>=0 and button_live(v,v.grand_controls.buttons[slot]),"real native house action visible and connected"):return false
	var bank_before:Array=g.bank(0);var site_count:int=g.sites.size()
	v.grand_controls._invoke(slot) # existing connected button callback, no emitted event
	if not check(v.pending=="housing" and g.bank(0)==bank_before and g.sites.size()==site_count,"native housing arming only"):return false
	await refresh(v)
	var plot:=choose_house(v,id,count)
	if not check(not plot.is_empty(),"one current native paid housing plan"):return false
	var exact_before:Array=g.bank(0);var ownership_before:int=g.housing_count(0)
	v.point(plot.point)
	var actual_fee:Array=[exact_before[0]-g.bank(0)[0],exact_before[1]-g.bank(0)[1],exact_before[2]-g.bank(0)[2]]
	if not check(actual_fee==[0,45,0] and g.sites.size()==site_count+1 and v.pending.is_empty(),"single actual native 45W paid foundation"):return false
	var paid:Dictionary=g.sites[site_count]
	if not check(paid.owner==0 and paid.kind=="housing" and paid.builder==id and paid.pos==plot.cell and not paid.done and not paid.legacy_pad and plot.mask==g.site_footprint("housing",paid.pos) and plot.mask.all(func(c):return g.blockers.has(c) and current(v,c)),"actual exact current native paid footprint/owner/builder"):return false
	if not check(advance_until(v,func():return g.sites[site_count].done,450),"complete original single paid house on native clock"):return false
	await refresh(v)
	if not check(paid.hp>0 and g.housing_count(0)==ownership_before+1 and v.facilities.has(site_count) and is_instance_valid(v.facilities[site_count].model) and v.facilities[site_count].model.is_visible_in_tree() and plot.mask.all(func(c):return current(v,c) and g.blockers.has(c)),"actual same completed visible paid house and native mask"):return false
	row["paid_house"]={"site":site_count,"worker":id,"cell":xy(plot.cell),"footprint":plot.mask.map(xy),"actual_fee":actual_fee,"completed_tick":g.ticks,"actual_native_model_visible":true}
	if count==2:
		var material:Dictionary=v.duel_product_materials.receipt(v)
		row["duel_native_material_readback"]=material
		var keep:Dictionary=v.duel_detailed_keep.receipt(v)
		row["duel_native_keep_readback"]=keep
		row["duel_exact_hd_binding_qualified"]=material.actual_ground_bound and material.actual_ground_normals_bound and material.ground_sizes==[2048,2048] and material.ground_normal_sizes==[2048,2048] and material.paid_houses.any(func(h):return h.site==site_count and h.actual_footprint_cells==9 and h.native_geometry_triangles==1779 and h.actual_query_body_swapped and h.roles.size()==3) and keep.actual_visible_detail and keep.original_query_retained
	return true

func run():
	root.size=Vector2i(1168,540)
	var router:Node=root.get_node_or_null("R121NativeMatchRouter")
	if not check(router!=null and router.get_script()==Router and router.admitted_rows().map(func(r):return r.count)==[2,4,6],"actual private fixture-only router admission present"):finish();return
	if not check(not OS.has_feature("web") and Router.NATIVE_ADMITTED=={2:true,4:true,6:true} and Router.WEB_ADMITTED=={4:true},"private native-only candidate admission; Web remains four only"):finish();return
	var before_slots:Dictionary=Slot.new().list_ids()
	if not check(before_slots.ok and before_slots.ids.is_empty(),"isolated fresh user slot namespace"):finish();return
	if not check(change_scene_to_file(Router.HUB)==OK,"actual hub scene request"):finish();return
	await scene_changed
	var last_instance:=0
	for count:int in [2,6]:
		var hub:Node=current_scene
		var row:Dictionary={"count":count}
		var title_ready:bool=await await_actual_hub_layout(router,count)
		if not check(title_ready and router._current_hub(hub) and router.current_count==4 and not router.pending and button_live(hub,hub.title_new),"actual common title stable ready and no stale prior route; see title_readiness"):finish();return
		hub._r122_open_match_selector(hub.title_new.get_parent(),router) # actual bound native title callback
		var selector:Node=hub.lab_menu.find_child("R121ActualModeSelector",true,false)
		var modal_ready:bool=await await_actual_mode_layout(hub,router,selector,count)
		var item:Button=selector.find_child("R121ActualMode"+str(count),true,false) as Button if is_instance_valid(selector) else null
		if not check(modal_ready and is_instance_valid(selector) and button_live(hub,item),"actual current native admission stable button visible "+str(count)+"; see modal_readiness"):finish();return
		var hub_ref:WeakRef=weakref(hub)
		selector._choose(count) # actual native modal callback; no synthetic Button.pressed
		for _frame:int in FRAME_BOUND:
			await process_frame
			if not router.pending and router.current_count==count:break
		var v:Node=current_scene
		if not check(not router.pending and router.current_count==count and router._actual_match(v,Router.MODES[count]) and hub_ref.get_ref()==null,"actual native scene transition, old title freed "+str(count)):finish();return
		if not check(last_instance==0 or v.sim.get_instance_id()!=last_instance,"fresh distinct native model instance"):finish();return
		last_instance=v.sim.get_instance_id()
		if not check(not v.capture_realm_session().ok and not v.restore_lab_text("{}") and not is_instance_valid(v.pause_ui.save_button),"actual route fresh-only save fence"):finish();return
		var slice_ok:bool=await actual_slice(v,count,row)
		if not slice_ok:
			evidence.routes.append(row);finish();return
		v.toggle_match_pause()
		if not check(v.match_paused,"actual native pause before return"):finish();return
		if count==2:v._request_duel_title()
		else:v._request_parallel_title()
		if not check(v.pause_ui.pending_action=="title" and v.pause_ui.confirmation.is_visible_in_tree() and button_live(v,v.pause_ui.confirmed_button),"actual visible native confirmation"):finish();return
		var previous_ref:WeakRef=weakref(v)
		var previous_world:WeakRef=weakref(v.world)
		var previous_epoch:int=router.r122_route_epoch
		# Same native confirmation receiver called after actual confirm UI
		# boundary; not a physical click or a forged simulated signal.
		v.pause_ui.cancel_confirmation()
		if count==2:v._confirm_duel_title("title")
		else:v._confirm_parallel_title("title")
		for _frame:int in FRAME_BOUND:
			await process_frame
			if not router.pending and router.current_count==4 and router._current_hub(current_scene):break
		if not check(router._current_hub(current_scene) and not router.pending and router.current_count==4 and current_scene.world==null and previous_ref.get_ref()==null and previous_world.get_ref()==null and router.r122_route_epoch==previous_epoch+1,"actual previous battle scene/world freed and new shared title"):finish();return
		var after_slots:Dictionary=Slot.new().list_ids()
		if not check(after_slots==before_slots,"no stale/new four-player slot from fresh-only route"):finish();return
		row["returned_to_shared_title"]=true
		row["stale_route_destroyed"]=true
		row["return_epoch"]=router.r122_route_epoch
		evidence.routes.append(row)
	finish()
