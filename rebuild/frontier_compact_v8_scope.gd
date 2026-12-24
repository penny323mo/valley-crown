extends RefCounted
## Source-only isolated adapter for explicit sole private qualification arg.
## Product default remains disabled; no broad legacy widening.
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const Fortified=preload("res://frontier_compact_fortified_match.gd")
const Codec=preload("res://frontier_compact_v7_fortified_match_checkpoint.gd")
const AI=preload("res://frontier_realm_compact_fortified_sequential_ai.gd")
const V8_PRIVATE_READY:=true
const V8_PRODUCT_READY:=false
static func product_enabled()->bool:
	return V8_PRODUCT_READY and Layout.STORAGE_READY and OS.get_cmdline_user_args().is_empty()
static func enabled()->bool:
	var args:=OS.get_cmdline_user_args()
	return Layout.STORAGE_READY and (product_enabled() or (V8_PRIVATE_READY and args.size()==1 and args[0]=="--compact-v8-sequential-ui"))
static func model(g)->bool:
	return g is Fortified and g.get_script()==Fortified and Codec.new()._typed_scope(g) and g.players.size() in [2,4,6] and Layout.valid_identity(g.map.mirror_layout_id,g.players.size())
static func controller(g,bot)->bool:
	return model(g) and bot is AI and bot.get_script()==AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume and not bot._doctrine_economy_active and not bot._doctrine_ordinary_resume and bot._sequential_scope==-1
static func live_view(v)->bool:
	return v!=null and enabled() and v.has_method("compact_v8_slot_active") and v.compact_v8_slot_active() and v.match_paused and not v.title_active and not v.transition_pending and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and controller(v.sim,v.bots) and v.sim.winner<0 and v.sim._live(0)
