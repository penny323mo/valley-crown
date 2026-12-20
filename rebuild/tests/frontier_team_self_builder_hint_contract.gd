extends SceneTree
const Team=preload("res://frontier_team_view.tscn")

func _initialize():call_deferred("run")

func until(m:RefCounted,ready:Callable,max_ticks:int)->bool:
	for i in max_ticks:
		if ready.call():return true
		m.advance_ticks()
	return ready.call()

func run():
	root.size=Vector2i(844,390)
	var view=Team.instantiate()
	view.enable_bots=false
	root.add_child(view)
	view.set_process(false)
	assert(view.open_map(6))
	await process_frame
	view.seat=2
	var g:RefCounted=view.sim
	var me:Dictionary=g.players[view.seat]
	var worker:int=me.worker_ids[0]
	var second_plot:Vector2i=g.map.seats[view.seat].yards[1]
	var first_plot:Vector2i=g.map.seats[view.seat].yards[0]
	view.selected=worker
	view.focus=view.where(me.entry)
	view.pan(Vector3.ZERO)
	assert(g.build(2,worker,"barracks",0))
	assert(until(g,func():return g.sites[0].done and g.bank(2)[1]>=84,2000))
	assert(g.sites[0].pos==first_plot)
	var actor:Dictionary=g.people[worker]
	assert(actor.pos==Vector2i(-44,52) and second_plot==Vector2i(-45,56))
	# A distinct own occupant forces the old generic denial, even though
	# the selected builder also stands inside. The fixture uses move orders.
	var spear:int=me.troop_ids[0]
	assert(g.order_move(2,spear,actor.pos))
	assert(until(g,func():return g.people[spear].pos==actor.pos,200))
	view.refresh(0.0)
	var before:Array=g.bank(2)
	view.command("stable")
	view.point(view.camera.unproject_position(view.where(second_plot)))
	assert(view.pending=="stable" and view.status=="未能建造：選村民，確認有木材同空地。")
	assert(g.bank(2)==before and g.sites.size()==1)
	assert(g.order_move(2,spear,me.entry))
	assert(until(g,func():return g.people[spear].pos==me.entry,200))
	view.refresh(0.0)
	before=g.bank(2)
	view.point(view.camera.unproject_position(view.where(second_plot)))
	assert(view.pending.is_empty() and view.selected==worker and "企咗喺地基內" in view.status)
	assert(g.bank(2)==before and g.sites.size()==1 and actor.pos==Vector2i(-44,52))
	var found:=false
	var escape:=Vector2i.ZERO
	for cell in g.map.area(second_plot,8):
		if g.map.distance(cell-second_plot)<=g.map.yard_radius or not g._free(cell):continue
		var px:Vector2=view.camera.unproject_position(view.where(cell))
		if g.stock.any(func(p):return p.owner==2 and g.map.distance(cell-p.pos)<=2):continue
		if view.units.values().any(func(unit):return unit.visible and view.camera.unproject_position(unit.position+Vector3.UP*0.52).distance_to(px)<23.0):continue
		var route:Dictionary=g._search(actor.pos,[cell])
		if route.is_empty() or route.cells.size()>10:continue
		escape=cell
		found=true
		break
	assert(found)
	view.point(view.camera.unproject_position(view.where(escape)))
	assert(actor.mode=="move" and actor.goal==escape)
	assert(until(g,func():return actor.pos==escape,80))
	before=g.bank(2)
	view.command("stable")
	view.point(view.camera.unproject_position(view.where(second_plot)))
	assert(view.pending.is_empty() and g.sites.size()==2 and g.sites[1].pos==second_plot)
	assert(g.bank(2)[1]==before[1]-84)
	assert(until(g,func():return g.sites[1].done,500))
	print("SELF_BUILDER_HINT real six-seat pad 1: generic other actor, specific sole-builder, exact charge after real move and retry")
	quit()
