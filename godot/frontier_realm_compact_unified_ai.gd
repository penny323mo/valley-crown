extends "res://frontier_realm_compact_fortification_ai.gd"
## New unified compact controller prototype: exact V4 territorial doctrine
## + exact R133b storage policy on exact patched V5 StorehouseMatch.
## Never attach to V3/V4 slots or source scopes.
const StorehouseModel=preload("res://frontier_compact_storehouse_match.gd")
var storehouse_orders:Array=[]
var storehouse_paid:Array=[]
# Bound new planning work to one probe per seat each 13 simulated seconds.
var storehouse_next_probe:Dictionary={}
# Read-only diagnostics; not an input to policy or the old controller.
var storehouse_fallback_probes:Array=[]
# Local call scratch; not persisted, no decision state survives the single
# synchronous economy call. Record only actual inherited resume orders.
var _unified_economy_active:=false
var _unified_ordinary_resume:=false
func _selected(seat:int)->bool:
	return super._enabled() and match_state.get_script()==StorehouseModel and match_state.storehouse_enabled() and seat!=human_seat
# Exact inherited V4 canonical transform/tie order used by both policies.
func _idle_new(seat:int,p:Dictionary)->Array:
	var g=match_state
	return p.worker_ids.filter(func(id):var a:Dictionary=g.people[id];return a.hp>0. and a.cargo==0 and a.mode=="idle" and g._visible(seat,a.pos) and g.home_survey[seat].has(a.pos))
func _storehouse_workers(seat:int,p:Dictionary)->Array:
	var g=match_state;var rows:Array=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or a.phase!="seek" or not g._visible(seat,a.pos) or not g._eligible_source(seat,a.job):continue
		var node:Dictionary=g.stock[a.job]
		# Estimate only using actual worker gather destination and fully
		# visible routes; remaining finite stock must justify at least two loads.
		if node.left<2*g.GRAND_BUNDLE or not g._visible(seat,a.goal) or not g._free(a.goal):continue
		if not g.home_survey[seat].has(a.goal):continue
		var baseline:Dictionary=g._repair_path(seat,a.goal,[g._deposit_target(a)])
		if baseline.is_empty() or baseline.cells.size()<g.STOREHOUSE_MIN_ROUTE_SAVING+2:continue
		rows.append({"id":id,"node":node.id,"contact":a.goal,"old":baseline.cells.size()})
	return rows
func _candidate_saving(seat:int,at:Vector2i,rows:Array)->Dictionary:
	var g=match_state;var affected:Array=[];var sum:=0
	var cells:Array[Vector2i]=g.site_footprint("storehouse",at)
	if not cells.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return {}
	if cells.any(func(c):return not g._free(c) or g.map.artery_cells.has(c) or g.live_flag_stock_at(c)):return {}
	var contacts:Array[Vector2i]=g.site_contact("storehouse",at).filter(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c) and g._free(c))
	if contacts.is_empty():return {}
	for r:Dictionary in rows:
		if r.contact in cells or g.map.distance(g.stock[r.node].pos-at)>g.STOREHOUSE_SERVICE_RADIUS:continue
		var route:Dictionary=g._repair_path(seat,r.contact,contacts)
		if route.is_empty() or route.cells.any(func(c):return c in cells):continue
		var saved:int=r.old-route.cells.size()
		if saved<g.STOREHOUSE_MIN_ROUTE_SAVING:continue
		affected.append({"worker":r.id,"node":r.node,"old":r.old,"planned":route.cells.size(),"saving":saved});sum+=saved
	return {"workers":affected,"saving":sum} if affected.size()>=2 else {}
func _visible_dirs(seat:int)->Array:
	var m=match_state.map
	var dirs:Array=m.HEX_DIRS if m.hex else m.SQUARE_DIRS
	return dirs.map(func(d):return m.seat_local(d,seat))

func _distance_map(start:Vector2i,visible:Dictionary,limit:int,dirs:Array)->Dictionary:
	var g=match_state
	if not visible.has(start) or not g._free(start):return {}
	var dist:Dictionary={start:0};var queue:Array[Vector2i]=[start];var cursor:=0
	while cursor<queue.size():
		var at:Vector2i=queue[cursor];cursor+=1
		var d:int=dist[at]
		if d>=limit:continue
		for step:Vector2i in dirs:
			var q:=at+step
			if dist.has(q) or not visible.has(q) or not g._free(q):continue
			dist[q]=d+1;queue.append(q)
	return dist

func _shortest_excluding(start:Vector2i,visible:Dictionary,goals:Array,excluded:Dictionary,limit:int,dirs:Array)->int:
	var g=match_state
	if not visible.has(start) or excluded.has(start) or not g._free(start):return -1
	var targets:Dictionary={}
	for q:Vector2i in goals:
		if visible.has(q) and not excluded.has(q) and g._free(q):targets[q]=true
	if targets.is_empty():return -1
	if targets.has(start):return 0
	var dist:Dictionary={start:0};var queue:Array[Vector2i]=[start];var cursor:=0
	while cursor<queue.size():
		var at:Vector2i=queue[cursor];cursor+=1
		var d:int=dist[at]+1
		if d>limit:continue
		for step:Vector2i in dirs:
			var q:=at+step
			if dist.has(q) or excluded.has(q) or not visible.has(q) or not g._free(q):continue
			if targets.has(q):return d
			dist[q]=d;queue.append(q)
	return -1

func _prefilter_plot(seat:int,at:Vector2i,visible:Dictionary,actors:Dictionary)->Dictionary:
	var g=match_state
	var footprint:Array[Vector2i]=g.site_footprint("storehouse",at)
	if not footprint.all(func(q):return g.home_survey[seat].has(q) and visible.has(q)):return {}
	if footprint.any(func(q):return not g._free(q) or g.map.artery_cells.has(q) or g.live_flag_stock_at(q) or actors.has(q)):return {}
	# Mirror public portions of ordinary build_open as a cheap screening
	# pass; the real model still checks anti-severance, reachability and fee.
	for j:int in g.outposts.size():
		var f:Dictionary=g.outposts[j]
		if g.map.distance(at-f.pos)>g.map.yard_radius+2:continue
		if j==0 or not visible.has(f.pos) or f.owner!=seat or g._flag_contested(j):return {}
		if footprint.any(func(q):return g.map.distance(q-f.pos)<=1):return {}
	for p:Dictionary in g.players:
		if g.map.distance(at-p.entry)>g.map.yard_radius+1:continue
		if p.seat!=seat or not g._clears_home_drive(p,footprint):return {}
	var contacts:Array[Vector2i]=g.site_contact("storehouse",at).filter(func(q):return g.home_survey[seat].has(q) and visible.has(q) and g._free(q))
	if contacts.is_empty():return {}
	var excluded:Dictionary={}
	for q:Vector2i in footprint:excluded[q]=true
	return {"contacts":contacts,"excluded":excluded}

func _optimistic_score(seat:int,at:Vector2i,shape:Dictionary,rows:Array,maps:Dictionary)->Dictionary:
	var g=match_state;var affected:Array=[];var sum:=0
	for r:Dictionary in rows:
		if shape.excluded.has(r.contact) or g.map.distance(g.stock[r.node].pos-at)>g.STOREHOUSE_SERVICE_RADIUS:continue
		var dist:Dictionary=maps[r.contact]
		var best:int=r.old+1
		for q:Vector2i in shape.contacts:
			if dist.has(q):best=mini(best,int(dist[q]))
		if r.old-best<g.STOREHOUSE_MIN_ROUTE_SAVING:continue
		affected.append(r);sum+=r.old-best
	return {"rows":affected,"saving":sum} if affected.size()>=2 else {}

func _fallback_candidates(seat:int,p:Dictionary,ids:Array,rows:Array)->Dictionary:
	var g=match_state;var visible:Dictionary=g._repair_visible_cells(seat)
	var occupied:Dictionary={}
	for a:Dictionary in g.r435_exposed_people():
		if visible.has(a.pos) and a.hp>0.:occupied[a.pos]=true
	var dirs:=_visible_dirs(seat)
	var limits:Dictionary={}
	for r:Dictionary in rows:limits[r.contact]=maxi(int(limits.get(r.contact,0)),mini(64,int(r.old)-g.STOREHOUSE_MIN_ROUTE_SAVING))
	var distance_maps:Dictionary={}
	for contact:Vector2i in limits:distance_maps[contact]=_distance_map(contact,visible,limits[contact],dirs)
	# At most four real gather rows and a bounded radius8 per source.
	var centers:Dictionary={}
	for r:Dictionary in rows:
		for at:Vector2i in g.map.area(g.stock[r.node].pos,8):
			if g.map.distance(at-g.stock[r.node].pos)<3 or g.map.distance(at-p.keep)<6 or not g.home_survey[seat].has(at) or not visible.has(at):continue
			centers[at]=true
	var shortlisted:Array=[];var legal_count:=0
	for at:Vector2i in centers:
		var shape:=_prefilter_plot(seat,at,visible,occupied)
		if shape.is_empty():continue
		legal_count+=1
		var estimate:=_optimistic_score(seat,at,shape,rows,distance_maps)
		if estimate.is_empty():continue
		var builder_distance:int=g.map.distance(at-g.people[ids[0]].pos)
		for id:int in ids.slice(0,2):builder_distance=mini(builder_distance,g.map.distance(at-g.people[id].pos))
		shortlisted.append({"at":at,"shape":shape,"estimate":estimate,"builder":builder_distance})
	shortlisted.sort_custom(func(a,b):
		if a.estimate.rows.size()!=b.estimate.rows.size():return a.estimate.rows.size()>b.estimate.rows.size()
		if a.estimate.saving!=b.estimate.saving:return a.estimate.saving>b.estimate.saving
		if a.builder!=b.builder:return a.builder<b.builder
		return _canonical_less(seat,a.at,b.at,p.entry))
	# Exact candidate routes account for proposed footprint WITHOUT inserting
	# blockers or touching model; only current visible walkable cells searched.
	# Reuse path result for multiple workers on the same actual contact.
	var exact:Array=[]
	for row:Dictionary in shortlisted.slice(0,16):
		var affected:Array=[];var total:=0;var lengths:Dictionary={}
		for r:Dictionary in row.estimate.rows:
			if not lengths.has(r.contact):
				lengths[r.contact]=_shortest_excluding(r.contact,visible,row.shape.contacts,row.shape.excluded,limits[r.contact],dirs)
			var length:int=lengths[r.contact]
			if length<0 or r.old-length<g.STOREHOUSE_MIN_ROUTE_SAVING:continue
			affected.append({"worker":r.id,"node":r.node,"old":r.old,"planned":length,"saving":r.old-length});total+=r.old-length
		if affected.size()>=2:exact.append({"at":row.at,"score":{"workers":affected,"saving":total},"builder":row.builder})
	exact.sort_custom(func(a,b):
		if a.score.workers.size()!=b.score.workers.size():return a.score.workers.size()>b.score.workers.size()
		if a.score.saving!=b.score.saving:return a.score.saving>b.score.saving
		if a.builder!=b.builder:return a.builder<b.builder
		return _canonical_less(seat,a.at,b.at,p.entry))
	return {"raw":centers.size(),"legal":legal_count,"optimistic":shortlisted.size(),"exact":exact.size(),"choices":exact}

func _try_fallback(seat:int,p:Dictionary,ids:Array,rows:Array,ordinary:Dictionary,old_raw:int,old_choices:int)->bool:
	var g=match_state
	var result:=_fallback_candidates(seat,p,ids,rows)
	var diagnostic:Dictionary={"tick":g.ticks,"seat":seat,"old_ranked":old_raw,"old_choices":old_choices,"raw":result.raw,"legal":result.legal,"optimistic":result.optimistic,"exact":result.exact,"attempts":0,"accepted":-1}
	for row:Dictionary in result.choices.slice(0,8):
		var before:Array=g.bank(seat)
		for id:int in ids.slice(0,2):
			diagnostic.attempts+=1
			if not g.build_open(seat,id,"storehouse",row.at):continue
			var site:int=g.sites.size()-1
			_paid_civic(seat,"compact_storehouse_build",site,before,g.STOREHOUSE_SPEC.cost)
			var receipt:Dictionary={"tick":g.ticks,"seat":seat,"kind":"build","site":site,"worker":id,"before":before,"after":g.bank(seat),"cost":g.STOREHOUSE_SPEC.cost.duplicate(),"reserve":ordinary.goal.duplicate(),"estimated_visible_saving":row.score}
			storehouse_paid.append(receipt);storehouse_orders.append(receipt.duplicate(true))
			diagnostic.accepted=site;_note_fallback(diagnostic);return true
	_note_fallback(diagnostic)
	return false

func _note_fallback(row:Dictionary):
	if storehouse_fallback_probes.size()>=64:storehouse_fallback_probes.pop_front()
	storehouse_fallback_probes.append(row)

func _storehouse_tick(seat:int,p:Dictionary)->bool:
	var g=match_state
	if not _selected(seat) or p.age<2 or _home_enemy(seat,p):return false
	var ids:=_idle_new(seat,p)
	if ids.is_empty():return false
	# Resume exact paid unfinished local foundation before planning a new one.
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.kind!="storehouse" or s.owner!=seat or s.hp<=0. or s.done or not g._visible(seat,s.pos):continue
		var previous:Dictionary=g.people.get(s.builder,{})
		if not previous.is_empty() and previous.hp>0. and previous.mode=="build" and previous.job==i:continue
		if not g.site_footprint("storehouse",s.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		var bank:Array=g.bank(seat);var remaining:float=s.remaining
		for id:int in ids:
			if g.resume_construction(seat,id,i):
				_civic(seat,"compact_storehouse_resume",i)
				storehouse_orders.append({"tick":g.ticks,"seat":seat,"kind":"resume","site":i,"worker":id,"remaining":remaining,"bank":bank})
				return true
	if g.storehouse_count(seat)>=1:return false # cautious AI; human model cap2
	var ordinary:=_ordinary_goal(seat,p)
	if _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="":return false
	if not _afford(p,g.STOREHOUSE_SPEC.cost,ordinary.goal):return false
	if g.ticks<int(storehouse_next_probe.get(seat,0)):return false
	storehouse_next_probe[seat]=g.ticks+130
	var candidates:Array=_storehouse_workers(seat,p).slice(0,4)
	if candidates.size()<2:return false
	# Score a bounded deterministic set, not every cell in the map.
	var plots:Dictionary={}
	for r:Dictionary in candidates:
		for d:Vector2i in g.map.area(g.stock[r.node].pos,6):
			if g.map.distance(d-g.stock[r.node].pos)<3 or g.map.distance(d-p.keep)<6 or not g.home_survey[seat].has(d) or not g._visible(seat,d):continue
			plots[d]=true
	var ranked:Array=plots.keys()
	ranked.sort_custom(func(a,b):var x:int=g.map.distance(a-g.people[ids[0]].pos);var y:int=g.map.distance(b-g.people[ids[0]].pos);return x<y if x!=y else _canonical_less(seat,a,b,p.entry))
	var choices:Array=[]
	for at:Vector2i in ranked.slice(0,16):
		var score:=_candidate_saving(seat,at,candidates)
		if not score.is_empty():choices.append({"at":at,"score":score})
	choices.sort_custom(func(a,b):return a.score.saving>b.score.saving if a.score.saving!=b.score.saving else _canonical_less(seat,a.at,b.at,p.entry))
	for row:Dictionary in choices.slice(0,8):
		var before:Array=g.bank(seat)
		for id:int in ids.slice(0,2):
			if not g.build_open(seat,id,"storehouse",row.at):continue
			var site:int=g.sites.size()-1
			_paid_civic(seat,"compact_storehouse_build",site,before,g.STOREHOUSE_SPEC.cost)
			var receipt:Dictionary={"tick":g.ticks,"seat":seat,"kind":"build","site":site,"worker":id,"before":before,"after":g.bank(seat),"cost":g.STOREHOUSE_SPEC.cost.duplicate(),"reserve":ordinary.goal.duplicate(),"estimated_visible_saving":row.score}
			storehouse_paid.append(receipt);storehouse_orders.append(receipt.duplicate(true));return true
	return _try_fallback(seat,p,ids,candidates,ordinary,ranked.size(),choices.size())
func _record(seat:int,command:String,target:int)->void:
	super._record(seat,command,target)
	if _unified_economy_active and command=="resume":_unified_ordinary_resume=true

func _play(seat:int)->void:
	if not _selected(seat):return # wrong model/controller scope fails closed
	super._play(seat)

func _economy(seat:int,p:Dictionary)->void:
	if not _selected(seat):return
	# Exact V4 calls V3/ordinary economy first, then territorial tower
	# investment/recovery. Never change that already-qualified behavior.
	# Storage additionally yields to accepted no-fee recovery/resume as
	# well as any bank change, prior tower order, or own existing reserve.
	var before_bank:Array=match_state.bank(seat)
	var before_recovery:int=recovery_orders.size()
	var before_fortification:int=fortification_orders.size()
	_unified_ordinary_resume=false
	_unified_economy_active=true
	super._economy(seat,p)
	_unified_economy_active=false
	var resumed:=_unified_ordinary_resume
	_unified_ordinary_resume=false
	if resumed or before_bank!=match_state.bank(seat) or before_recovery!=recovery_orders.size() or before_fortification!=fortification_orders.size():return
	_storehouse_tick(seat,p)
