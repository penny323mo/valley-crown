extends RefCounted
## Dedicated private product scene; never activates a historic title or save scope.
const Entry=preload("res://frontier_v36_civic_crossroads_food_access_private.gd")
const Scene="res://frontier_v37_food_access_view.gd"
const Session=preload("res://frontier_v36_civic_crossroads_food_access_session.gd")
static func enabled()->bool:return true
static func model(g)->bool:
	return g!=null and g.get_script()==Entry.Model and g.players.size()==6 and Session.new().codec._typed_scope(g)
static func controller(g,bot)->bool:
	return model(g) and bot!=null and bot.get_script()==Entry.AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func scene(v)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==Scene
static func live_view(v)->bool:
	return scene(v) and v._lab_scope() and v.match_paused and not v.title_active and not v.transition_pending and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and controller(v.sim,v.bots) and v.sim.winner<0 and v.sim._live(0)
