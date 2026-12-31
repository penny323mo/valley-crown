extends "res://frontier_v15_civic_crossroads_product_title_view.gd"
## Guarded route only. Presentation overlay; codecs, model, bot, save keys,
## existing control signals, touch, camera and old routes remain unchanged.
const FieldHUD=preload("res://frontier_v9_pocket_guarded_field_hud.gd")
var field_hud_layout:Dictionary={}
func make_ui():
	super.make_ui()
	if SaveScope.enabled() and _lab_scope():FieldHUD.style_field(self)
func compact_grid_tile(button:Button,grand:bool=false):
	super.compact_grid_tile(button,grand)
	if SaveScope.enabled() and _lab_scope():FieldHUD.style_command(button)
func mount_player_pause()->bool:
	if not super.mount_player_pause():return false
	if not SaveScope.enabled():return false
	field_hud_layout.clear()
	if not pause_ui.resized.is_connected(reflow_guarded_pause):pause_ui.resized.connect(reflow_guarded_pause,CONNECT_DEFERRED)
	reflow_guarded_pause.call_deferred()
	settle_guarded_pause.call_deferred(pause_ui)
	return true
func reflow_guarded_pause():
	if SaveScope.enabled() and _lab_scope() and not title_active and is_instance_valid(pause_ui) and pause_ui.get_script()==PlayerPause:field_hud_layout=FieldHUD.layout_pause(self)
func settle_guarded_pause(expected:Control):
	# Allow Control minimum-size invalidation to finish, then reapply only
	# to the same still-mounted exact pause. No old scene or timer wiring.
	if not is_inside_tree():return
	await get_tree().process_frame
	if is_inside_tree() and is_instance_valid(expected) and is_same(pause_ui,expected) and expected.get_script()==PlayerPause:reflow_guarded_pause()
func set_match_paused(paused:bool,background:bool=false):
	super.set_match_paused(paused,background)
	if paused:reflow_guarded_pause()
func toggle_realm_render_quality():
	super.toggle_realm_render_quality()
	if match_paused and is_instance_valid(pause_ui) and pause_ui.get_script()==PlayerPause:
		reflow_guarded_pause()
		settle_guarded_pause.call_deferred(pause_ui)
