extends RefCounted
## New fresh-only 2P product-route candidate, existing qualified V17/V15 model.
## No new model or map identity, no old route/save alias or 4P renderer claim.
const Model=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const AI=preload("res://frontier_r90_duel_growth_ai.gd")
const VIEW_PATH="res://frontier_r62_duel_art_view.gd"
const PRESET="crossroads_timber_duel_2p_private_r90_growth_v1"
const PROFILE="vc-r90-crossroads-duel-concurrent-paid-growth-native/1"
const MODEL_ID="v17_civic_crossroads_timber_model_2p_v1"
const GEOMETRY_ID="v15_civic_crossroads_2p_geometry_v1"
const FUTURE_SLOT_KEY="valley-crown.realm.session.crossroads-duel-2p-private-r90-growth.v1"
const FUTURE_SLOT_PATH="user://realm-session-crossroads-duel-2p-private-r90-growth-v1.json"

static func model(g)->bool:
	if g==null or g.get_script()!=Model or g.players.size()!=2 or g.open_identity!=MODEL_ID:return false
	var m=g.map
	return m!=null and m.get_script()==Geometry and not m.hex and m.player_count==2 and m.radius==98 and m.width==197 and m.mirror_layout_id==GEOMETRY_ID and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.players[0].team==0 and g.players[1].team==1

static func controller(g,bot)->bool:
	return model(g) and bot!=null and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1

static func scene(v)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==VIEW_PATH

static func active_view(v)->bool:
	return scene(v) and v._lab_scope() and not v.staff_overview and not v.title_active and not v.transition_pending and v.lab_wide and v.seat==0 and is_instance_valid(v.camera) and controller(v.sim,v.bots) and v.sight_now.size()==197*197 and v.sight_then.size()==197*197 and is_equal_approx(v.CELL,.85)
