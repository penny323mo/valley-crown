extends RefCounted
## Read-only presentation of actual outer settlement preparation. No model
## command, observer, fee, scenario, save or hidden-state change.
static func _row(step:int,kind:String,caption:String,line:String,detail:String,ready:bool=false)->Dictionary:
	return {"step":step,"kind":kind,"caption":caption,"line":line,"detail":detail,"ready":ready,"flags":[],"builders":[]}
static func _seen(g,seat:int,cell:Vector2i,visible:Callable)->bool:
	return visible.call(cell) and g._visible(seat,cell)
static func _afford(g,seat:int,cost:Array)->bool:
	var bank:Array=g.bank(seat)
	for k:int in cost.size():
		if bank[k]<cost[k]:return false
	return true
static func current_flags(g,seat:int,visible:Callable)->Array:
	var result:Array=[]
	for j:int in range(1,g.outposts.size()):
		var f:Dictionary=g.outposts[j]
		if not _seen(g,seat,f.pos,visible):continue
		if g.frontier_flag_secure(seat,j):result.append(j)
	return result
static func build(g,seat:int,picked:Array,visible:Callable)->Dictionary:
	if not g.settlement_enabled() or not g._can_order(seat):return {}
	var p:Dictionary=g.players[seat]
	if p.age<2:
		if p.age_ready>g.ticks:return _row(1,"age","研發中","1/5 研發中\n%d秒"%ceili(float(p.age_ready-g.ticks)/10.),"時代II已付款，等待研發完成。")
		if g.age2_available(seat):return _row(1,"age","需時代II","1/5 選主城\n升時代II","兵營已完成，選主城升時代II（80糧60木30鐵）。")
		return _row(1,"age","需時代II","1/5 先建兵營\n升時代II","先完成兵營，再選主城升時代II（80糧60木30鐵）。")
	var own:Dictionary=g.settlement_own_state(seat)
	if own.get("site",-1)>=0 and not g._slot_available(seat):
		if own.status=="unobserved" or not _seen(g,seat,g.outposts[own.flag].pos,visible) or not g.site_footprint(g.SETTLEMENT_KIND,g.sites[own.site].pos).all(func(q):return _seen(g,seat,q,visible)):return _row(4,"unobserved","查看村落","4/5 查看村落\n先看清村落","先看清自己的村落；未確認村落已毀前不能再建。")
		if own.status=="founding":return _row(4,"building","建造中","4/5 建造中","已付款建造；選取村落查看進度。")
		return _row(5,"existing","已有村落","5/5 選村落\n招募村民","已建立村落；選取村落，再招募村民。每位35糧15木，人口上限不變。")
	var flags:=current_flags(g,seat,visible)
	if flags.is_empty():
		var contested:=false
		for j:int in range(1,g.outposts.size()):
			var f:Dictionary=g.outposts[j]
			if _seen(g,seat,f.pos,visible) and f.owner==seat and f.hp>0. and not g.frontier_flag_secure(seat,j):contested=true
		return _row(2,"flag","先佔外旗","2/5 派兵佔旗\n需外圍據點","先派兵探索、佔有及守住一個可見外圍據點（15糧25木）；主旗不計。" if not contested else "自己的可見外圍據點正受敵攻擊；先守住據點，未付款。")
	var eligible:Array=[];var near_cargo:=false;var near_busy:=false
	for id:int in picked:
		var a:Dictionary=g._actor(seat,id,true)
		if a.is_empty() or not _seen(g,seat,a.pos,visible):continue
		for j:int in flags:
			if g.map.distance(a.pos-g.outposts[j].pos)>g.SETTLEMENT_FOUNDER_RADIUS:continue
			if a.cargo>0:near_cargo=true;continue
			if a.mode=="build":near_busy=true;continue
			if not id in eligible:eligible.append(id)
	if eligible.is_empty():
		var r:=_row(3,"builder","先選村民","3/5 空手村民\n到外圍旗","選空手村民，移到自己的可見安全外圍旗9格內；不可選正在建造的村民。")
		if near_cargo:r.caption="先交貨";r.line="3/5 先交貨\n村民須空手"
		elif near_busy:r.caption="村民建造中";r.line="3/5 選村民\n不能建造中"
		r.flags=flags;return r
	if not _afford(g,seat,g.SETTLEMENT_SPEC.cost):
		var r:=_row(4,"fee","資源不足","4/5 儲足資源\n建前線村落","需要50糧70木20鐵。費用未達，不會扣款；查看價格。")
		r.flags=flags;r.builders=eligible;return r
	var ready:=_row(4,"plot","前線村落","4/5 選空地\n可見｜未付款","選外圍旗外4至7格的全可見空地。圖示標出旗外位置，遊戲仍會驗證地形、佔用、道路和通行。付款後18秒建造。",true)
	ready.flags=flags;ready.builders=eligible;return ready
static func local(g,seat:int,site:int,visible:Callable)->Dictionary:
	if site<0 or site>=g.sites.size():return {}
	var s:Dictionary=g.sites[site]
	if s.owner!=seat or s.kind!=g.SETTLEMENT_KIND or not _seen(g,seat,s.pos,visible) or not g.site_footprint(s.kind,s.pos).all(func(q):return _seen(g,seat,q,visible)):return {}
	if not _seen(g,seat,g.outposts[s.frontier_flag].pos,visible):return _row(5,"unobserved","查看據點","5/5 查看據點","先看清自己的外圍據點，未付款。")
	if not g.frontier_flag_secure(seat,s.frontier_flag):return _row(5,"contested","受敵停工","5/5 據點受敵\n守住再招募","自己的據點不安全；停止建造或招募，已付款的招募保留原進度。")
	if not s.done:return _row(4,"building","建造中","4/5 建造中\n%d秒"%ceili(s.remaining),"村民正在建造，未完成不能招募。")
	if s.local_pending:
		var line:="5/5 招募中\n%d秒"%ceili(float(s.local_left)/10.) if s.local_left>0 else "5/5 等待空地"
		return _row(5,"queue","排隊中",line,"已付款；12秒有效工作後，有空地才會出現村民。")
	if g.worker_population(seat)+int(g.players[seat].worker_ready>0)+g._local_reservations(seat)>=g.worker_cap(seat):return _row(5,"cap","人口上限","5/5 人口上限\n先建民居","主城與前線村落的人口上限不變。")
	if not _afford(g,seat,g.WORKER_COST):return _row(5,"fee","資源不足","5/5 儲足資源\n35糧15木","招募需35糧15木，未付款。")
	return _row(5,"hire","村民","5/5 招募村民\n35糧15木","在自己的安全村落招募，12秒有效工作，村民在村落附近空地出現。",true)
static func collar(g,seat:int,r:Dictionary,visible:Callable)->Array:
	# The overlay is only an honest distance guide; no occupancy/hidden
	# terrain inspection and no implication that any highlighted cell is legal.
	var points:Dictionary={}
	if not r.get("ready",false):return []
	for j:int in r.flags:
		var f:Dictionary=g.outposts[j]
		if not _seen(g,seat,f.pos,visible) or not g.frontier_flag_secure(seat,j):continue
		if not r.builders.any(func(id):var a:Dictionary=g._actor(seat,id,true);return not a.is_empty() and _seen(g,seat,a.pos,visible) and a.cargo==0 and a.mode!="build" and g.map.distance(a.pos-f.pos)<=g.SETTLEMENT_FOUNDER_RADIUS):continue
		for q:Vector2i in g.map.area(f.pos,g.SETTLEMENT_MAX_RADIUS):
			var d:int=g.map.distance(q-f.pos)
			if d not in [g.SETTLEMENT_MIN_RADIUS,g.SETTLEMENT_MAX_RADIUS] or not _seen(g,seat,q,visible):continue
			points[q]=true
	var result:Array=points.keys();result.sort()
	return result
