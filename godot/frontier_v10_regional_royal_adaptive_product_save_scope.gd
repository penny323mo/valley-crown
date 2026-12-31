extends RefCounted
const Route=preload("res://frontier_v10_regional_royal_product_route_gate.gd")
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const Pocket=preload("res://frontier_v10_regional_royal_council_match.gd")
const Codec=preload("res://frontier_v10_regional_royal_council_match_checkpoint.gd")
const AI=preload("res://frontier_v10_regional_royal_adaptive_ai.gd")
static func enabled()->bool:return Layout.STORAGE_READY and Route.ordinary_active() and selected_for(Route._view.get_ref())
static func selected_for(v)->bool:return Route.ordinary_active_for(v) and v.royal_adaptive_selected
static func ordinary_active_for(v)->bool:return selected_for(v)
static func ordinary_count()->int:return Route.ordinary_count()
static func count_allowed(count:int)->bool:
	return enabled() and count in [2,4,6]
static func model(g)->bool:return g!=null and g.get_script()==Pocket and Codec.new()._typed_scope(g)
static func controller(g,bot)->bool:
	return model(g) and count_allowed(g.players.size()) and bot is AI and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1 and bot._opening_budget_seat==-1 and bot._opening_budget_tick==-1 and bot._opening_budget_role==""
static func live_view(v)->bool:
	return v!=null and enabled() and v.get_script()!=null and v.get_script().resource_path==Route.PRODUCT and selected_for(v) and v.has_method("_lab_scope") and v._lab_scope() and v.match_paused and not v.title_active and not v.transition_pending and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and controller(v.sim,v.bots) and v.sim.winner<0 and v.sim._live(0)
