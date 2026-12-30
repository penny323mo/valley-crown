extends SceneTree
## One future actual native opening only; no synthetic actions, no map,
## stock, bank, unit, visibility or time mutation. No omitted old route claim.
const Entry=preload("res://frontier_r46_parallel_fronts_private.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func require(ok:bool,why:String):
	if not ok:failures.append(why)
func finish(row:Dictionary):
	row["schema"]="vc-r218-six-native-equal-service-opening/1"
	row["pass"]=failures.is_empty();row["failures"]=failures
	row["actual_raster"]=false;row["actual_browser"]=false;row["fixture_grants"]=false
	print("R218_NATIVE ",JSON.stringify(row))
	quit(0 if failures.is_empty() else 1)
func run():
	var opened:Dictionary=Entry.start(Scope.R218_PRESET,6,6)
	if not opened.get("ok",false):
		require(false,"actual variant entry "+str(opened.get("error","")));finish({});return
	var g=opened.model
	var ai=opened.bot
	require(Scope.controller(g,ai) and g.r218_identity() and g.open_identity=="v218_parallel_fronts_equal_service_model_v1" and g.map.mirror_layout_id=="v218_parallel_fronts_equal_service_geometry_v1","actual variant controller identity")
	require(g.ticks==0 and g.winner<0 and g.people.size()==54 and g.stock.size()==109 and g.sites.is_empty() and g.outposts.size()==7,"actual initial native world")
	var expected=[Vector2i(0,-21),Vector2i(0,-116),Vector2i(0,-111),Vector2i(0,-26),Vector2i(0,64),Vector2i(0,69),Vector2i(0,154)]
	var ore_rows:Array=[]
	for j:int in 7:
		var actual:Array=[]
		var totals:Array=[0,0,0]
		var f:Dictionary=g.outposts[j]
		for id:int in f.stocks:
			var s:Dictionary=g.stock[id]
			totals[s.kind]+=s.left
			if s.kind==2 and s.left==65:
				require(s.owner==-1 and s.source==j and s.pos==expected[j] and g.map.stock_mask[s.pos].size()==7 and g.map.stock_mask[s.pos].all(func(c):return not g.map.can_walk(c)),"actual bonus physical native stock")
				actual.append(id)
		require(f.owner==-1 and actual.size()==1 and f.stocks.size()==7 and totals==[230,260,85],"actual flag inventory")
		ore_rows.append({"flag":j,"stock_ids":actual,"totals":totals})
	for i:int in 6:
		var p:Dictionary=g.players[i]
		require(p.bank==[115,110,24] and p.worker_ids.size()==7 and p.troop_ids.size()==2,"actual equal original opening")
		if i>0:require(ai._selected(i),"actual ordinary AI seat")
	require(g.r218_access_evidence.get("actual_equal_per_lane",false) and g.r218_access_evidence.rows.size()==6 and g.r218_access_evidence.rows.all(func(r):return r.actual_native_bonus_contact_steps==[43,44,87]),"actual native BFS equal assigned iron service")
	finish({"actual_geometry":g.map.mirror_layout_id,"actual_model":g.open_identity,"actual_ore_rows":ore_rows,"actual_access":g.r218_access_evidence.duplicate(true),"actual_bots":5,"actual_ticks":g.ticks})
