extends RefCounted
## Detached native restore integration candidate; no slot/bridge/transport I/O.
## The only target is an exact R46 title inside this separately built route.
## Not included by the current R46/R47 routes. Never changes an active match.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Resume=preload("res://frontier_r47_parallel_resume_candidate.gd")
const View=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
static func title_scope(view)->bool:
	return Scope.scene(view) and view.title_active and not view.transition_pending and not view.lab_new_pending and not view.staff_overview and view.six_render_bridge==null and (not is_instance_valid(view.web_readback_timer) or view.web_readback_timer.is_stopped())

static func restore_from_transport(view,stored:String)->bool:
	# Decode again within the entry point, so no arbitrary caller-created
	# model or memory dictionary can be installed. Active match denied first.
	if not title_scope(view):return false
	var r:Dictionary=Resume.decode_transport(Resume.CANDIDATE_PRESET,6,stored)
	if not r.get("ok",false) or r.get("candidate_only")!=true or r.get("preset")!=Resume.CANDIDATE_PRESET or r.get("seed")!=6 or not Scope.controller(r.get("model"),r.get("bot")) or not title_scope(view):return false
	if not view.Precinct.ready() or not view.GrandControls.assets_ready() or not view.StorehouseArt.prepare():return false
	# Validation precedes any existing view changes. On reconstruction
	# failure only the isolated title is rebuilt; the saved bytes are untouched.
	view.set_process(false)
	if view.sim!=null and view.sim.watchtower_fired.is_connected(view.on_tower_fired):view.sim.watchtower_fired.disconnect(view.on_tower_fired)
	view.sim=r.model;view.session_seed=r.seed;view.lab_count=6;view.lab_wide=true;view.lab_ready=true;view.lab_error="";view.realm_difficulty="normal"
	view.enable_bots=false
	view._pocket_restoring=true
	var rebuilt:bool=view.rebuild_map_view("grand_estates_realm","stronghold",r)
	view._pocket_restoring=false
	view.bots=r.bot;view.enable_bots=true
	if not rebuilt or not Scope.active_view(view) or not view._mount_parallel_pause() or not view.match_paused or view.sight_now!=r.current or view.sight_then!=r.explored or not view.focus.is_equal_approx(Vector3(r.memory.focus[0],0,r.memory.focus[1])) or not is_equal_approx(view.camera.size,r.memory.zoom):
		view._show_lab_menu();return false
	# Native recapture independently checks reconstructed model, AI, fog and
	# view. Canonical text must match the original verified transport payload.
	var check:Dictionary=View.new().capture(view)
	if not check.ok or check.text.sha256_text()!=r.transport_view_sha256:
		view._show_lab_menu();return false
	# This is a real paused resume; original native resume button takes over.
	view.set_process(true)
	return true
