extends RefCounted
## Separate exact six-person route. Never accepted by old food-access or
## 4P controller scopes, or by old codecs. No general-purpose alias.
const Model=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
const Geometry=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const AI=preload("res://frontier_r46_parallel_fronts_ai.gd")
const VIEW_PATH="res://frontier_r46_parallel_fronts_view.gd"
const PRESET="parallel_fronts_6p_balanced_private_r102_v1"
const PROFILE="vc-r102-parallel-fronts-balanced-six/1"
const LARGE_PRESET="parallel_fronts_6p_large_native_research_v1"
const R218_PRESET="parallel_fronts_6p_equal_iron_service_native_r218_v1"
# Reserved separately, but intentionally not opened or read/written by
# this fresh-only pilot. A new strict model/session/view codec is required.
const FUTURE_SLOT_KEY="valley-crown.realm.session.parallel-fronts-6p-balanced-private.v1"
const FUTURE_SLOT_PATH="user://realm-session-parallel-fronts-6p-balanced-private-v1.json"
const FUTURE_SLOT_TMP="user://realm-session-parallel-fronts-6p-balanced-private-v1.tmp"
static func model(g)->bool:
	if g==null or g.get_script()!=Model or g.players.size()!=6 or not g.parallel_identity_matches():return false
	var m=g.map
	return m!=null and m.get_script()==Geometry and m.candidate_ready and m.hex and m.player_count==6 and ((m.radius==168 and m.width==337 and not g.large_identity()) or g.large_identity()) and g.parallel_identity_matches() and not m.team_symmetry_layout() and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()
static func controller(g,bot)->bool:
	return model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func scene(v)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==VIEW_PATH
static func active_view(v)->bool:
	return scene(v) and v._lab_scope() and not v.staff_overview and not v.title_active and not v.transition_pending and v.lab_wide and v.seat==0 and is_instance_valid(v.camera) and controller(v.sim,v.bots) and v.sight_now.size()==v.sim.map.width*v.sim.map.width and v.sight_then.size()==v.sim.map.width*v.sim.map.width and is_equal_approx(v.CELL,.85)
