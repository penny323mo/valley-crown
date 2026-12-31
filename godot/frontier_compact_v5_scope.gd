extends RefCounted
## Isolated V5 storage/view qualification; this does NOT mount a title or publish.
## Deliberate later product source gate can enable the no-args route after proof.
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const Storehouse=preload("res://frontier_compact_storehouse_match.gd")
const ModelCodec=preload("res://frontier_compact_v5_match_checkpoint.gd")
const V5AI=preload("res://frontier_realm_compact_unified_ai.gd")
const V5_PRIVATE_READY:=true
const V5_PRODUCT_READY:=true
const V5_PRODUCT_BUILD:="r137-compact-unified-v5-ordinary-product-candidate"
static func product_enabled()->bool:
	return V5_PRODUCT_READY and Layout.STORAGE_READY and OS.get_cmdline_user_args().is_empty()
static func enabled()->bool:
	var args:=OS.get_cmdline_user_args()
	return V5_PRIVATE_READY and Layout.STORAGE_READY and ("--compact-v5-unified-ui" in args or product_enabled()) and not "--compact-v2-ui" in args and not "--compact-v3-timber-ui" in args and not "--compact-v4-fortification-ui" in args and not "--legacy-classic" in args
static func model(g)->bool:
	return g is Storehouse and g.get_script()==Storehouse and ModelCodec.new()._typed_scope(g) and g.players.size() in [2,4,6] and Layout.valid_identity(g.map.mirror_layout_id,g.players.size())
static func controller(g,bot)->bool:
	return model(g) and bot is V5AI and bot.get_script()==V5AI and is_same(g,bot.match_state) and bot.human_seat==0 and g.home_food_handoff_seat==0 and not bot._unified_economy_active and not bot._unified_ordinary_resume
static func live_view(v)->bool:
	return v!=null and enabled() and v.has_method("compact_v5_slot_active") and v.compact_v5_slot_active() and v.match_paused and not v.title_active and not v.transition_pending and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and controller(v.sim,v.bots) and v.sim.winner<0 and v.sim._live(0)
