extends RefCounted
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const Pocket=preload("res://frontier_v9_openlands_pocket_flag_sight_match.gd")
const Codec=preload("res://frontier_v9_pocket_match_checkpoint.gd")
const AI=preload("res://opening_frontier_hold_ai.gd")
static func enabled()->bool:
	var args:=OS.get_cmdline_user_args()
	return Layout.STORAGE_READY and args.size()==1 and args[0]=="--pocket-opening-ready-save-v1"
static func model(g)->bool:return g!=null and g.get_script()==Pocket and g.players.size()==6 and Codec.new()._typed_scope(g)
static func controller(g,bot)->bool:
	return model(g) and bot is AI and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func live_view(v)->bool:
	return v!=null and enabled() and v.has_method("_lab_scope") and v._lab_scope() and v.match_paused and not v.title_active and not v.transition_pending and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and controller(v.sim,v.bots) and v.sim.winner<0 and v.sim._live(0)
