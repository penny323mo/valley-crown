extends RefCounted
## No background/default V4 activation. Gate title, view capture, flow and slot.
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const R131_COMPACT_V4_READY:=true
const Scope5=preload("res://frontier_compact_v5_scope.gd")
static func debug_enabled()->bool:
	var args:=OS.get_cmdline_user_args()
	return R131_COMPACT_V4_READY and Layout.STORAGE_READY and "--compact-v4-fortification-ui" in args and "--compact-v3-timber-ui" not in args and "--compact-v2-ui" not in args and "--legacy-classic" not in args

# Permit exact older V4 historical Continue only from no-args product.
# TeamView keeps its New launcher exclusive to explicit debug.
static func enabled()->bool:
	return debug_enabled() or (R131_COMPACT_V4_READY and Scope5.product_enabled())
