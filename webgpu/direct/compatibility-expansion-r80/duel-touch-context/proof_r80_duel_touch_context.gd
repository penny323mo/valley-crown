extends SceneTree
# Single future native-only synthetic input scenario; no browser/device claim.
const Scene=preload("res://frontier_r62_duel_art_view.tscn")
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Placement=preload("res://frontier_r72_duel_house_placement.gd")
var failures:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r80-duel-native-touch-context-proof/1","actual_native_scene":true,"synthetic_native_input":true,"physical_browser_input":false,"pass":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence.merge({"pass":failures.is_empty(),"failures":failures},true)
	print("R80_DUEL_NATIVE_TOUCH_CONTEXT_PROOF ",JSON.stringify(evidence));quit(0 if failures.is_empty() else 1)
func tap(v,at:Vector2):
	# Invoke actual native gesture entry with synthetic down/up. The
	# caller independently confirms current projection and GUI exclusion.
	for down:bool in [true,false]:
		var event:=InputEventScreenTouch.new()
		event.index=0;event.position=at;event.pressed=down
		v._unhandled_input(event)
func clear(v,at:Vector2)->bool:
	var vp:Rect2=v.get_viewport().get_visible_rect()
	return vp.has_point(at) and not v._web72_exclusions().any(func(r):return Rect2(r[0],r[1],r[2],r[3]).has_point(at))
func settled(v):
	v.refresh(0.0)
	for frame:int in 5:await process_frame
func button(v,b:Button)->bool:
	if not is_instance_valid(b) or not b.is_visible_in_tree() or b.disabled or b.pressed.get_connections().is_empty():return false
	var rect:Rect2=v._web72_clip(b)
	return rect.size.x>0 and rect.size.y>0
func run():
	root.size=Vector2i(1168,540)
	var v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.has_method("start_lab") and v.has_method("r80_context_worker"),"actual R80 script loaded"):finish();return
	v.title_new.pressed.emit()
	for i:int in 8:
		await process_frame
		if Scope.active_view(v):break
	v.set_process(false)
	if not check(Scope.active_view(v),"actual two-seat native scene"):finish();return
	await settled(v)
	var g=v.sim
	var worker:int=1
	var actor:Dictionary=g._actor(0,worker,true)
	if not check(not actor.is_empty() and v.units.has(worker) and v.units[worker].visible and v.visible_now(actor.pos) and g._visible(0,actor.pos),"worker 1 actual owned current-visible native model"):finish();return
	var at:Vector2=v.camera.unproject_position(v.units[worker].position+Vector3.UP*.52)
	if not check(clear(v,at) and v.preview_worker_tap_direct_id(at)==worker and v.preview_worker_tap_clear_ground(at),"native exact projected worker outside actual UI"):finish();return
	var bank:Array=g.bank(0)
	tap(v,at)
	await settled(v)
	if not check(v.picked_units()==[worker] and v.deck_category=="build" and v.compact_grid_want_open and v.compact_action_grid.is_visible_in_tree(),"one native worker touch opens build context"):finish();return
	var ix:int=v.grand_controls.actions.find("grand_house")
	if not check(ix>=0,"current actual housing action exists"):finish();return
	var house:Button=v.grand_controls.buttons[ix]
	if not check(button(v,house) and button(v,v.deck_build_tab) and button(v,v.compact_grid_close),"actual build/house/close buttons reachable"):finish();return
	evidence["selected"]={"worker":worker,"point":[at.x,at.y],"deck":v.deck_category,"house":v._web80_deck_state(house),"bank":g.bank(0)}
	if not check(bank==g.bank(0) and v.pending.is_empty(),"selection not paid or armed"):finish();return
	v.compact_grid_close.pressed.emit()
	await settled(v)
	if not check(not v.compact_grid_want_open and not v.compact_action_grid.is_visible_in_tree() and button(v,v.compact_grid_reopen) and v.picked_units()==[worker],"real native manual close retains selection and does not reopen on refresh"):finish();return
	evidence["closed"]=v._web80_deck_state(v.compact_grid_reopen)
	v.compact_grid_reopen.pressed.emit()
	await settled(v)
	if not check(button(v,house) and v.compact_grid_want_open,"same real housing Button reachable after native reopen"):finish();return
	var cell:=Vector2i(53,-6)
	if not check(Placement.inspect(v,worker,cell,true).ok,"previous admitted exact plot still actually legal"):finish();return
	var index:int=g.sites.size()
	house.pressed.emit()
	await settled(v)
	if not check(v.pending=="housing" and g.bank(0)==bank and g.sites.size()==index and button(v,house),"actual native house callback arms only and cancel remains reachable"):finish();return
	var xy:Vector2=v.camera.unproject_position(v.where(cell))
	if not check(clear(v,xy),"armed plot projected outside actual UI"):finish();return
	tap(v,xy)
	if not check(g.sites.size()==index+1 and g.bank(0)==[bank[0],bank[1]-45,bank[2]] and v.pending.is_empty(),"actual native ground gesture paid exactly 45 wood"):finish();return
	var s:Dictionary=g.sites[index]
	if not check(s.kind=="housing" and s.owner==0 and s.builder==worker and s.pos==cell and g.site_footprint(s.kind,cell).size()==9,"exact native house owner builder location footprint"):finish();return
	evidence["paid"]={"cell":[cell.x,cell.y],"bank_before":bank,"bank_after":g.bank(0),"site":index}
	for i:int in 400:
		if g.sites[index].done:break
		g.advance_ticks(1)
	if not check(g.sites[index].done,"actual native paid house completed"):finish();return
	v.refresh(0.)
	evidence["complete"]={"tick":g.ticks,"cap":g.worker_cap(0),"material":v.duel_product_materials.receipt(v)}
	finish()
