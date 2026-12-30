extends RefCounted
## Separate fresh-only four-seat native route, not old Timber codec identity.
const Model=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
const Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const AI=preload("res://frontier_r51_spacing_ai.gd")
const VIEW_PATH="res://frontier_r51_spacing_view.gd"
const PRESET="crossroads_timber_spacing_4p_private_r51_v1"
const PROFILE="vc-r51-spacing-four/1"
const WIRE="vc-r51-native-spacing-render/1"
const HOST="ValleyCrownSpacingRenderBridge"
const MODEL_ID="vc-r50-timber-reserved-contacts/1"
const GEOMETRY_ID="v15_civic_crossroads_4p_geometry_v1"
static func model(g)->bool:
	if g==null or g.get_script()!=Model or g.players.size()!=4 or g.open_identity!=Model.OPEN_MODEL_IDS[4] or g.THROUGHPUT_ID!=MODEL_ID:return false
	var m=g.map
	return m!=null and m.get_script()==Geometry and not m.hex and m.player_count==4 and m.radius==128 and m.width==257 and m.mirror_layout_id==GEOMETRY_ID and m.team_symmetry_layout() and m.profile_id=="stronghold" and m.resource_profile=="belt" and m.landscape_profile=="plain" and m.resource_pattern==0 and g.economy_profile=="grand_estates_realm" and g.victory_profile=="conquest" and g.development_profile==Model.OPEN_MODEL_PROFILE and g.settlement_profile==Model.VALLEY_COMPACT_HALL_COMBAT and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()
static func controller(g,bot)->bool:
	return model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func scene(v)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==VIEW_PATH
static func active_view(v)->bool:
	return scene(v) and v._lab_scope() and not v.staff_overview and not v.title_active and not v.transition_pending and v.lab_count==4 and v.lab_wide and v.seat==0 and is_instance_valid(v.camera) and playable_controller(v.sim,v.bots) and v.sight_now.size()==257*257 and v.sight_then.size()==257*257 and is_equal_approx(v.CELL,.85)

# Keep historical codec identity exact; these are live fresh-play gates only.
static func river_model(g)->bool:
	return g!=null and g.get_script()==Model and g.r192_river_identity() and g.roster_enabled() and g.satellite_enabled() and g.traffic_scope() and g.throughput_scope()
static func playable_model(g)->bool:return model(g) or river_model(g)
static func playable_controller(g,bot)->bool:
	if controller(g,bot):return true
	return river_model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
