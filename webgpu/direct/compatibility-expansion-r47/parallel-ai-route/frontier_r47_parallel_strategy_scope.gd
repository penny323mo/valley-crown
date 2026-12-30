extends RefCounted
## Additive model/controller-only scope. No scene, host, PCK or save route.
const Previous=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Strategy=preload("res://frontier_r47_parallel_fronts_strategy_ai.gd")
const PRESET="parallel_fronts_6p_strategy_private_r47_v1"
const STRATEGY_ID="r47_parallel_front_objective_supply_strategy_v1"
const FUTURE_SLOT_KEY="valley-crown.realm.session.parallel-fronts-strategy-6p-private.v1"
static func model(g)->bool:return Previous.model(g)
static func controller(g,bot)->bool:
	return model(g) and bot!=null and bot.get_script()==Strategy and bot.STRATEGY_ID==STRATEGY_ID and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
