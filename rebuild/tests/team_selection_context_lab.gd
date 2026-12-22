extends SceneTree
const Team=preload("res://frontier_team_view.tscn")
var tests:=0
var fails:=0
func _initialize():call_deferred("run")
func check(ok:bool,description:String):
	tests+=1
	if not ok:
		fails+=1
		printerr("FAIL ",description)
func case(v,n:int,dimensions:Vector2i):
	root.size=dimensions
	await process_frame
	if not v.open_map(n):check(false,"open Team");return
	v.set_process(false)
	v.refresh(0.0)
	var g=v.sim
	var player:Dictionary=g.players[0]
	var enemy:Dictionary=g.players[n-1]
	check(not v.selection_summary.visible,"opening HUD does not reserve a line")
	v.selected=player.worker_ids[0]
	v.refresh(0.0)
	check(v.selection_summary.text=="已選 村1" and v.selection_summary.visible,"single own worker shown")
	var group:Array[int]=[]
	group.assign(player.troop_ids)
	group.append(enemy.troop_ids[0])
	v.selected_group=group
	v.refresh(0.0)
	check(v.selection_summary.text=="已選 槍1 弓1","injected opponent stale identifier never listed")
	g.people[player.troop_ids[0]].hp=0.0
	v.refresh(0.0)
	check(v.selection_summary.text=="已選 弓1","dead soldier removed, still-live own soldier retained")
	v.set_staff_overview(true)
	v.refresh(0.0)
	check(not v.selection_summary.visible,"staff has no persistent selection summary")
	v.set_staff_overview(false)
	v.selected=-1
	v.selected_group.clear()
	v.refresh(0.0)
	check(not v.selection_summary.visible,"deselect removes summary")
	var flagged:Array=v.build_map_marks().filter(func(m):return m.get("home",false))
	check(flagged.size()==1 and flagged[0].id==v.seat and flagged[0].kind=="keep","one own, already-known home keep bracket")
	var bank:Array=g.bank(0)
	var frame:Vector2=v.map_point(g.players[0].entry)
	v.jump_map(frame)
	check(g.bank(0)==bank and v.picked_units().is_empty(),"minimap pan cannot act or select")
	var deck:Control=v.hint_label.get_parent().get_parent().get_parent()
	await process_frame
	var deck_rect:=deck.get_global_transform_with_canvas()*Rect2(Vector2.ZERO,deck.size)
	check(v.get_viewport().get_visible_rect().encloses(deck_rect),"command deck fits logical viewport")
func run():
	var v=Team.instantiate()
	v.enable_bots=false
	root.add_child(v)
	for dims in [Vector2i(568,320),Vector2i(844,390)]:
		for n in [4,6]:await case(v,n,dims)
	print("SELECTION_CONTEXT ",tests-fails,"/",tests)
	quit(0 if fails==0 else 1)
