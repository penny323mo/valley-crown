extends RefCounted
## Explicit OFFLINE import of a strictly validated R3 view session.
## Never reads/writes a slot, never changes a view, and does not migrate
## automatically. Caller may choose whether to use the returned fresh R4
## canonical session; old R3 saves remain loadable only by old R3 code.
const OldView=preload("res://r3_frozen/frontier_realm_view_checkpoint.gd")
const OldModel=preload("res://r3_frozen/frontier_match_checkpoint.gd")
const OldSession=preload("res://r3_frozen/frontier_session_checkpoint.gd")
const Model=preload("res://frontier_match_checkpoint.gd")
const Session=preload("res://frontier_session_checkpoint.gd")
const View=preload("res://frontier_realm_view_checkpoint.gd")
func fail(reason:String)->Dictionary:return {"ok":false,"error":reason}
func import_r3_view(text:String)->Dictionary:
	# Complete old decode, canonical/typed/model/AI/sight/guide validation
	# executes exact frozen R3 classes, not R4 with renamed version fields.
	var old:Dictionary=OldView.new().decode(text)
	if not old.ok:return fail("r3_"+old.error)
	var g=old.model
	if g.forestry_enabled() or not g.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"]:return fail("unsupported_legacy_profile")
	for p:Dictionary in g.players:
		if p.has("managed_wood_delivered"):return fail("unexpected_legacy_woodlot_ledger")
	for site:Dictionary in g.sites:
		if site.kind=="woodlot" or site.has("timber") or site.has("replanting"):return fail("unexpected_legacy_woodlot")
	for node:Dictionary in g.stock:
		if node.has("woodlot_site") or node.has("woodlot_owner") or node.has("generation"):return fail("unexpected_legacy_stock")
	for actor:Dictionary in g.people.values():
		if actor.has("woodlot_origin"):return fail("unexpected_legacy_cargo")
	# Export actual decoded state through old model's detached typed snapshot
	# and convert through new strict typed schema. Static R4 map occupancy is
	# rebuilt by new constructor; never copy old derived role masks/caches.
	var source_model:=OldModel.new()
	var source_session:=OldSession.new()
	var codec:=Model.new()
	var decoded_payload:Dictionary=source_model._encode_payload(g)
	var payload:=JSON.stringify(codec._pack(decoded_payload))
	if not codec.error.is_empty():return fail("model_encode_"+codec.error)
	var converted_model:=JSON.stringify({"format":Model.FORMAT,"model":Model.MODEL,"map":Model.MAP,"footprint":Model.FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	# The current session decoder includes the exact strict current model
	# decode and canonical re-encode, so no standalone model restoration
	# is required before wrapping these still-untrusted converted bytes.
	# Reconstruct exact new approved controller using old validated seed,
	# plain ordered snapshot, and new controller schema. Human seat/seed
	# remain the original approved view's exact values.
	codec.error="";codec.nodes=0
	var ai:=JSON.stringify(codec._pack(source_session._snapshot(old.bot,old.kind)))
	if not codec.error.is_empty():return fail("controller_encode_"+codec.error)
	var body:=JSON.stringify({"kind":old.kind,"seed":"1","model":converted_model,"ai":ai})
	var converted_session:=JSON.stringify({"format":Session.FORMAT,"build":Session.BUILD,"body":body,"sha256":body.sha256_text()})
	var target_session:=Session.new()
	var rebuilt:Dictionary=target_session.restore_session(converted_session)
	if not rebuilt.ok:return fail("controller_"+rebuilt.error)
	# restore_session performs the complete current model and controller
	# validators, including both typed canonical re-encodes. Its second
	# independent invocation below (via the full view decoder) provides
	# the same detached-source/static equivalence check as save_session.
	if not rebuilt.model.realm_forestry_enabled():return fail("target_forestry_unavailable")
	for p:Dictionary in rebuilt.model.players:
		if p.has("managed_wood_delivered"):return fail("target_ledger_not_absent")
	# No hidden stock values or newly invented observations. Old memory
	# is the exact complete validated original; validate again under R4.
	codec.error="";codec.nodes=0
	var memory:=JSON.stringify(codec._pack(old.memory))
	if not codec.error.is_empty():return fail("memory_encode_"+codec.error)
	var new_body:=JSON.stringify({"session":converted_session,"explored":old.explored.hex_encode(),"memory":memory})
	var out:=JSON.stringify({"format":View.FORMAT,"build":View.VIEW_BUILD,"body":new_body,"sha256":new_body.sha256_text()})
	if not codec._json_safe(out,4):return fail("target_view_limits")
	var validated:Dictionary=View.new().decode(out)
	if not validated.ok:return fail("target_view_"+validated.error)
	# Preserve the old save_model() source-static and route invariants
	# explicitly, comparing the two independently strict restored models.
	var a=rebuilt.model
	var b=validated.model
	if b.map.solid!=a.map.solid or b.map.static_solid!=a.map.static_solid or b.map.stock_mask!=a.map.stock_mask or b.map.stock_cover!=a.map.stock_cover or b.map.reclaimed!=a.map.reclaimed or b.map.seats!=a.map.seats or b.map.neutral!=a.map.neutral or b.map.pond_cells!=a.map.pond_cells or b.map.pond_centers!=a.map.pond_centers or b.map.artery_paths!=a.map.artery_paths or b.map.artery_cells!=a.map.artery_cells or b.map.district_cells!=a.map.district_cells:return fail("target_model_terrain_mismatch")
	if b.home_survey!=a.home_survey or b.home_sight_indices!=a.home_sight_indices or b.role_masks!=a.role_masks or b.flag_stock_cells!=a.flag_stock_cells or b.team_report!=a.team_report:return fail("target_model_static_mismatch")
	if not a.deployment_dirty and b.deployment_reachable!=a.deployment_reachable:return fail("target_model_deployment_mismatch")
	if b.deployment_dirty!=a.deployment_dirty or not is_same(rebuilt.bot.match_state,a) or not is_same(validated.bot.match_state,b) or rebuilt.seed!=1 or rebuilt.kind!=old.kind or target_session._kind(rebuilt.bot)!=old.kind or target_session._kind(validated.bot)!=old.kind or not target_session._profile(a,old.kind) or not target_session._profile(b,old.kind):return fail("target_controller_mismatch")
	if validated.memory!=old.memory or validated.explored!=old.explored or validated.kind!=old.kind:return fail("target_view_mismatch")
	return {"ok":true,"text":out}
