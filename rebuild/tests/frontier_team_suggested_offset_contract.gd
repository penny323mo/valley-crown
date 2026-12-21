extends SceneTree
const TEAM=preload("res://frontier_team_view.tscn")
const REPEAT:=[4,6]
const CAUSES:=["exact_blocked","offset_valid","offset_blocked","exact_clear","offset_snap"]
const GENERIC:="未能建造：揀可見空地，避開資源、地標同通道。"
const SELF:="村民企咗喺地基內。點外圍空地移開，再揀建築。"
var failures:=0
var baseline:=false

func _initialize():call_deferred("run")
func need(ok:bool,label:String):
	if not ok:
		printerr("FAIL ",label)
		failures+=1
func tap(v,pos:Vector2):
	for down in [true,false]:
		var e:=InputEventScreenTouch.new()
		e.index=0
		e.position=pos
		e.pressed=down
		v._unhandled_input(e)
func until(g,predicate:Callable,max_ticks:int)->bool:
	for _i in max_ticks:
		if predicate.call():return true
		g.advance_ticks()
	return predicate.call()
func drive(v,n:int,kind:String):
	var prefix:="%d/%s" % [n,kind]
	need(v.open_map(n),prefix+" open real Team scene")
	v.set_process(false)
	var g=v.sim
	var who:int=g.players[0].worker_ids[0]
	var actor:Dictionary=g.people[who]
	var pad:=1 if n==4 else 0
	var center:Vector2i=g.map.seats[0].yards[pad]
	var valid:=Vector2i(47,-9) if n==4 else Vector2i(47,-12)
	var invalid:=center+Vector2i(1,0)
	var actor_pos:=center if kind in ["exact_blocked","offset_valid","offset_blocked"] else center+Vector2i(0,5)
	if not g._free(actor_pos): actor_pos=center+Vector2i(0,6)
	need(g._free(actor_pos),prefix+" fixture actor destination clear")
	need(g.order_move(0,who,actor_pos) and until(g,func():return actor.pos==actor_pos and actor.mode=="idle",800), prefix+" normal worker order arrived")
	need(actor.cargo==0,prefix+" empty-handed")
	var target:=center
	if kind in ["offset_valid","offset_snap"]:target=valid
	elif kind=="offset_blocked":target=invalid
	need(g.map.distance(target-center)<=g.map.yard_radius,prefix+" tested within snap radius")
	var mask:Array=g.site_footprint("barracks",target)
	if kind=="offset_valid":
		need(actor.pos in g.site_footprint("barracks",center,true),prefix+" snap foundation blocked by worker")
		need(not actor.pos in mask,prefix+" exact foundation avoids worker")
	if kind=="offset_blocked":need(actor.pos in mask,prefix+" manual also blocked by worker")
	v.focus=v.where(center)
	v.pan(Vector3.ZERO)
	v.refresh(0)
	if kind=="offset_valid":
		need(mask.all(func(p):return v.visible_now(p) and g._free(p)),prefix+" exact foundation completely clear, currently visible")
	var worker_node:Node3D=v.units[who]
	tap(v,v.camera.unproject_position(worker_node.position+Vector3.UP*.52))
	need(v.selected==who,prefix+" select with native touch")
	v.command("barracks")
	need(v.pending=="barracks",prefix+" arm original button action")
	var initial:int=g.bank(0)[1]
	need(initial>=70,prefix+" initial normal bank affords barracks")
	var old_sites:int=g.sites.size()
	var old_pledges:Array=g.players[0].pledges.duplicate()
	var old_blockers:int=g.blockers.hash()
	tap(v,v.camera.unproject_position(v.where(target)))
	var built_case:bool=kind in ["exact_clear","offset_snap"] or (kind=="offset_valid" and not baseline)
	if built_case:
		need(g.sites.size()==old_sites+1,prefix+" one owned accepted site")
		need(initial-g.bank(0)[1]==70,prefix+" exactly 70 charged")
		need(v.pending=="",prefix+" placement exits after payment")
		if g.sites.size()<=old_sites:return
		var s:Dictionary=g.sites[old_sites]
		var manual:=kind=="offset_valid"
		need(s.owner==0 and s.builder==who and s.pos==(target if manual else center) and s.legacy_pad==not manual,prefix+" identity and active desired placement mode")
		need(g.players[0].pledges==(old_pledges if manual else [pad]),prefix+" only original suggested build claims pad")
		need(until(g,func():return s.done,800),prefix+" exact paid foundation completed")
		print("PASS ",prefix," target=",target," accepted=",s.pos," legacy=",s.legacy_pad," debit=70 completed=",s.done)
	else:
		need(g.sites.size()==old_sites and g.bank(0)[1]==initial and g.players[0].pledges==old_pledges and g.blockers.hash()==old_blockers,prefix+" no side effect")
		var should_self:=baseline or kind=="exact_blocked"
		need(v.pending==("" if should_self else "barracks"),prefix+" correct post-denial placement mode")
		need(v.status==(SELF if should_self else GENERIC),prefix+" correct rejection; got "+v.status)
		print("PASS ",prefix," target=",target," debit=0 status=",v.status)
func run():
	root.size=Vector2i(844,390)
	baseline="--baseline" in OS.get_cmdline_user_args()
	var view=TEAM.instantiate()
	view.enable_bots=false
	root.add_child(view)
	for mode in REPEAT:
		for kind in CAUSES:drive(view,mode,kind)
	print("VERDICT failures=",failures," baseline=",baseline)
	quit(1 if failures else 0)
