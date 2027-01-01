extends RefCounted
## Future explicit Continue controller only, not bound into title or legacy
## route until a real render and local storage qualification.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Slot=preload("res://frontier_r118_four_manual_slot.gd")
const Codec=preload("res://frontier_r118_four_view_checkpoint.gd")
const NativeHUD=preload("res://frontier_r70_native_battle_hud_layout.gd")
func fail(why:String)->Dictionary:return {"ok":false,"error":why}
func mount_verified(v,id:String,expected_sha:String)->Dictionary:
	if not Scope.scene(v) or not v.title_active or v.transition_pending or v.staff_overview or v._pocket_restoring or expected_sha.length()!=64:return fail("continue_exact_title")
	var checked:Dictionary=Slot.new().read_verified(id)
	if not checked.ok or checked.sha256!=expected_sha:return fail("continue_slot_changed")
	var r:Dictionary=checked.payload
	if not Scope.controller(r.model,r.bot) or r.seed!=1 or not v.Precinct.ready() or not v.GrandControls.assets_ready() or not v.StorehouseArt.prepare():return fail("continue_assets_or_controller")
	# Entire detached model+AI+fog validated before changing native view.
	v.set_process(false)
	if v.sim!=null and v.sim.watchtower_fired.is_connected(v.on_tower_fired):v.sim.watchtower_fired.disconnect(v.on_tower_fired)
	v.sim=r.model;v.session_seed=r.seed;v.lab_count=4;v.lab_wide=true;v.lab_ready=true;v.lab_error="";v.realm_difficulty="normal"
	v.enable_bots=true;v._pocket_restoring=true
	var ok:bool=v.rebuild_map_view("grand_estates_realm","stronghold",r)
	v._pocket_restoring=false
	if not ok:
		v._show_lab_menu();return fail("continue_rebuild_failed")
	if not v._mount_spacing_pause() or not Scope.active_view(v) or not v.match_paused or not is_same(v.sim,r.model) or not is_same(v.bots,r.bot):
		v._show_lab_menu();return fail("continue_native_binding")
	# Actual native reconstruction must match view mem/camera/clock/fog.
	var actual:Dictionary=Codec.new()._live_memory(v)
	if actual!=r.memory or v.sight_now!=r.current or v.sight_then!=r.explored or v.sim.ticks!=checked.tick:
		v._show_lab_menu();return fail("continue_native_view_mismatch")
	v.r90_compact_aim.reset()
	v.r86_tactical_camera_receipt.clear()
	v.r70_battle_hud=NativeHUD.new()
	if not v.r70_battle_hud.mount(v):v.r70_battle_hud=null
	if not r.get("control_groups",{}).is_empty():
		if not is_instance_valid(v.r70_battle_hud) or not v.r70_battle_hud.control_group_restore_saved(r.control_groups):
			v._show_lab_menu();return fail("continue_control_groups")
	# Keep restored game paused; ordinary native pause resumes.
	v.set_process(true)
	return {"ok":true,"id":id,"tick":v.sim.ticks,"actual_model_id":v.sim.get_instance_id(),"paused":v.match_paused,"view_ui_qualified":false}
