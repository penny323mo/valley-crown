extends RefCounted
## Private R218 checkpoint component 2. Bounded typed actor/site/native player
## records only, linked to the exact independent R218 phase-1 geometry component.
## NO legacy save/restore method, live state assignment, UI, slot or browser data.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Phase1=preload("res://frontier_r218_geometry_stock_snapshot.gd")
# These exact lower-level scalar/reference/ledger validators are used only
# with a NEW detached exact R218 model constructor. Never call their public
# save_model(), restore_model(), _typed_scope() or legacy slot/session path.
const Typed=preload("res://frontier_compact_satellite_match_checkpoint.gd")
const FORMAT="vc-r218-private-actor-site-component/1"
const WIRE_BUILD="fa4dc5f8edf2090e563ec166b2048c7a3849ab2ff037c3627c1bb5509a37075f"
const MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
const MAP_ID="v218_parallel_fronts_equal_service_geometry_v1"
const PHASE1_BUILD="7d31ad2bb6d55a9e03bd2ffca9b58b3e87c326bd4c9fceeffc5a890a0e99291a"
const PHASE1_SHA="3d1b2b9e648d44c7dce87765d0ccd7cb51ee96a67fb785d902c4181c58c3c63c"
const FIELDS=["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development","satellite_layout","satellite_records","satellite_masks","typed_paths"]
var typed=Typed.new()

func _fail(reason:String)->Dictionary:return {"ok":false,"reason":reason,"durable_save_qualified":false,"model_restore_qualified":false}
func _keys(d:Variant,keys:Array)->bool:return d is Dictionary and d.size()==keys.size() and keys.all(func(k):return d.has(k))
func _scope(g)->bool:
	return Scope.model(g) and g.r218_identity() and g.home_food_handoff_seat==0 and g.winner==-1 and g._live(0) and g.reason=="" and not g._roster_boot and not g._doctrine_initializing and not g._fortified_initializing and g.forward_depots.is_empty()
func _new_reference():
	# Setup derives the fixed map, exactly 49 satellite fields, normal paid
	# opening and initial access evidence afresh; no saved payload is applied.
	var g=Scope.Model.new()
	if not g.setup(6,"grand_estates_realm","stronghold","belt","plain",Scope.Model.VALLEY_COMPACT_HALL_COMBAT,0,Scope.Model.PARALLEL_MODEL_PROFILE,MODEL_ID):return null
	g.enable_home_food_handoff(0)
	return g if _scope(g) else null
func _pack(v:Variant)->Dictionary:
	typed.error="";typed.nodes=0
	var p:Variant=typed._pack(v)
	if not typed.error.is_empty():return _fail("typed_pack_"+typed.error)
	var text:=JSON.stringify(p)
	if not typed._json_safe(text,typed.MAX_DEPTH*3):return _fail("typed_pack_limits")
	return {"ok":true,"text":text}
func _unpack(text:String)->Dictionary:
	if not typed._json_safe(text,typed.MAX_DEPTH*3):return _fail("typed_record_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("typed_record_json_canonical")
	typed.error="";typed.nodes=0
	var d:Variant=typed._unpack(parser.data)
	if not typed.error.is_empty() or not d is Dictionary:return _fail("typed_unpack_"+typed.error)
	var again:Dictionary=_pack(d)
	if not again.ok or again.text!=text:return _fail("typed_record_reencode")
	return {"ok":true,"data":d}

# Preserve actor dictionary order and the actual shared Dictionary identity
# of each native mixed march. Separate equal-valued cohorts stay separate.
# Typed empty paths are supported too; no invented coordinates, class paths,
# or arbitrary object serialization. This stage fails closed on unknown types.
func _actor_records(people:Dictionary)->Dictionary:
	var actors:Dictionary={};var groups:Array=[];var refs:Array=[];var paths:Array=[]
	for id:Variant in people:
		var a:Variant=people[id]
		if not id is int or not a is Dictionary or not a.get("path") is Array:return _fail("live_actor_shape")
		var path:Array=a.path
		if path.is_typed():
			if path.get_typed_builtin()!=TYPE_VECTOR2I:return _fail("live_actor_path_type")
			paths.append(id)
		var copy:Dictionary=a.duplicate(true)
		if a.has("march"):
			if not a.march is Dictionary:return _fail("live_march_type")
			var cohort:=-1
			for j:int in refs.size():
				if is_same(a.march,refs[j]):cohort=j;break
			if cohort<0:
				cohort=refs.size();refs.append(a.march);groups.append(a.march.duplicate(true))
			copy.erase("march");copy["checkpoint_march"]=cohort
		actors[id]=copy
	paths.sort()
	return {"ok":true,"people":actors,"groups":groups,"typed_paths":paths}
func _payload(g)->Dictionary:
	var a:Dictionary=_actor_records(g.people)
	if not a.ok:return a
	var d:Dictionary={"players":g.players,"people":a.people,"stock":g.stock,"outposts":g.outposts,"sites":g.sites,"blockers":g.blockers,"reclaimed":g.map.reclaimed,"groups":a.groups,"next_id":g.next_id,"ticks":g.ticks,"time":g.time,"hold":g.hold,"winner":g.winner,"reason":g.reason,"handoff":g.home_food_handoff_seat,"deployment_dirty":g.deployment_dirty,"count":g.players.size(),"economy":g.economy_profile,"layout":g.map.profile_id,"resource":g.map.resource_profile,"landscape":g.map.landscape_profile,"settlement":g.settlement_profile,"valley_layout":g.map.mirror_layout_id,"development":g.development_profile,"satellite_layout":g.satellite_layout_identity,"satellite_records":typed._satellite_records(g),"satellite_masks":typed._satellite_masks(g),"typed_paths":a.typed_paths}
	return {"ok":true,"data":d}
func _identity(d:Variant)->bool:
	return _keys(d,FIELDS) and d.count is int and d.count==6 and d.handoff is int and d.winner is int and d.economy=="grand_estates_realm" and d.layout=="stronghold" and d.resource=="belt" and d.landscape=="plain" and d.settlement==Scope.Model.VALLEY_COMPACT_HALL_COMBAT and d.valley_layout==MAP_ID and d.development==Scope.Model.PARALLEL_MODEL_PROFILE and d.satellite_layout==MODEL_ID+"-fields" and d.handoff==0 and d.winner==-1 and d.reason==""
func _phase1_agrees(p:Dictionary,d:Dictionary)->bool:
	if not p.ok or d.ticks!=p.tick or d.time!=p.time or d.players.size()!=6 or d.stock.size()<109 or d.outposts.size()!=7:return false
	for i:int in 6:
		var saved:Dictionary=d.players[i];var row:Dictionary=p.seat_finance[i]
		if saved.seat!=row.seat or saved.hp!=row.hp or saved.bank!=row.bank or saved.deposited!=row.deposited:return false
	for i:int in 109:
		if d.stock[i]!=p.finite_stocks[i]:return false
	for i:int in 7:
		var saved:Dictionary=d.outposts[i];var row:Dictionary=p.flags[i]
		if saved.pos!=row.pos or saved.owner!=row.owner or saved.hp!=row.hp or saved.stocks!=row.stocks:return false
	return d.reclaimed==p.detached_geometry.reclaimed
func _restore_path_metadata(d:Dictionary)->bool:
	if not d.typed_paths is Array or d.typed_paths.size()>d.people.size():return false
	var last:=0
	for id:Variant in d.typed_paths:
		if not id is int or id<=last or not d.people.has(id):return false
		last=id
		var a:Dictionary=d.people[id]
		if not a.path is Array or not a.path.all(func(c):return c is Vector2i):return false
		var path:Array[Vector2i]=[];path.assign(a.path);a["path"]=path
	return true
func _static_cell(m,c:Variant)->bool:
	return c is Vector2i and m.distance(c)<m.radius and m.static_solid[m.index(c)]==0
func _r218_physical_records(g,d:Dictionary)->bool:
	# Static terrain may not be traversed by *any* saved route, including
	# historic paths on destroyed actors. Dynamic obstructions changed after
	# a legal order are intentionally allowed; native next-tick retry owns them.
	var m=g.map
	for a:Dictionary in d.people.values():
		if not _static_cell(m,a.pos) or not _static_cell(m,a.goal) or not a.path.all(func(c):return _static_cell(m,c)):return false
	for s:Dictionary in d.sites:
		var mask:Array[Vector2i]=g.site_footprint(s.kind,s.pos,s.legacy_pad)
		if mask.is_empty() or not mask.all(func(c):return _static_cell(m,c)) or not _static_cell(m,s.exit):return false
		# Exact existing open-ground immutable placement restrictions. Do not
		# require old flag owner or visibility because those can change legally.
		if s.legacy_pad:continue
		if mask.any(func(c):return m.artery_cells.has(c)):return false
		for j:int in g.outposts.size():
			var at:Vector2i=g.outposts[j].pos
			if m.distance(s.pos-at)>m.yard_radius+2:continue
			if j==0 or mask.any(func(c):return m.distance(c-at)<=1):return false
		for p:Dictionary in g.players:
			if m.distance(s.pos-p.entry)>m.yard_radius+1:continue
			if p.seat!=s.owner or not g._clears_home_drive(p,mask):return false
	return true
func _validated(d:Dictionary,p:Dictionary,expected_payload:String)->Dictionary:
	if not _identity(d):return _fail("exact_r218_actor_site_identity")
	# Guard every collection before existing low-level validation accesses
	# rows. A malformed dictionary cannot be accepted as a partial session.
	if not d.players is Array or d.players.size()!=6 or not d.people is Dictionary or not d.stock is Array or d.stock.size()<109 or not d.outposts is Array or d.outposts.size()!=7 or not d.sites is Array or not d.groups is Array or not d.blockers is Dictionary or not d.reclaimed is Dictionary:return _fail("native_collection_shape")
	if d.people.size()>typed.MAX_ACTORS or d.sites.size()>typed.MAX_SITES or d.stock.size()>109+typed.MAX_SITES or not d.players.all(func(row):return row is Dictionary) or not d.people.values().all(func(row):return row is Dictionary) or not d.stock.all(func(row):return row is Dictionary) or not d.sites.all(func(row):return row is Dictionary) or not d.outposts.all(func(row):return row is Dictionary):return _fail("native_collection_limits")
	var reference=_new_reference()
	if reference==null:return _fail("detached_exact_r218_setup")
	# Existing typed validation covers full player, site/paid queue/cooldown,
	# finite/managed resource ownership, physical blocker union, guild/market,
	# forestry, crop/haul ledger, repair and shared march references. It mutates
	# only this detached reference's finite masks and the local decoded actors.
	typed.error=""
	if not typed._validate(reference,d):return _fail("native_record_validation_"+typed.error)
	if not _phase1_agrees(p,d):return _fail("r218_phase1_cross_component_mismatch")
	var other=p.detached_geometry
	if reference.map.solid!=other.solid or reference.map.stock_mask!=other.stock_mask or reference.map.stock_cover!=other.stock_cover or reference.map.reclaimed!=other.reclaimed:return _fail("r218_phase1_cross_geometry_mismatch")
	if not _r218_physical_records(reference,d):return _fail("r218_immutable_path_or_placement")
	if not _restore_path_metadata(d):return _fail("r218_native_typed_paths")
	# Validator restored actual group references in the detached record set.
	# Flatten them again from identity, not just value, to prove strict
	# canonical records and typed metadata survived without substitution.
	var a:Dictionary=_actor_records(d.people)
	if not a.ok or a.groups!=d.groups or a.typed_paths!=d.typed_paths:return _fail("r218_shared_march_and_path_roundtrip")
	var canonical:Dictionary=d.duplicate()
	canonical["people"]=a.people;canonical["groups"]=a.groups;canonical["typed_paths"]=a.typed_paths
	var packed:Dictionary=_pack(canonical)
	if not packed.ok or packed.text!=expected_payload:return _fail("r218_native_record_roundtrip")
	# No actual live or detached playable model assignment here. Return only
	# validated internal records for later complete codec integration.
	return {"ok":true,"records":d,"component_only":true,"geometry_component_verified":true,"durable_save_qualified":false,"model_restore_qualified":false}

func encode_component(g)->Dictionary:
	if not _scope(g):return _fail("r218_live_scope")
	var geometry:Dictionary=Phase1.new().encode_component(g)
	if not geometry.ok:return _fail("phase1_"+geometry.reason)
	var payload:Dictionary=_payload(g)
	if not payload.ok:return payload
	var packed:Dictionary=_pack(payload.data)
	if not packed.ok:return packed
	var body:=JSON.stringify({"geometry_component":geometry.text,"records":packed.text})
	var text:=JSON.stringify({"format":FORMAT,"build":WIRE_BUILD,"model":MODEL_ID,"geometry":MAP_ID,"phase1_build":PHASE1_BUILD,"body":body,"sha256":body.sha256_text()})
	if not typed._json_safe(text,4):return _fail("component_envelope_limit")
	var proof:Dictionary=decode_component(text)
	if not proof.ok:return _fail("live_roundtrip_"+proof.reason)
	# Independent fresh live encoding confirms every field and actual group
	# identity remained exact. No callback/yield or native state is changed.
	var again:Dictionary=_payload(g)
	if not again.ok:return again
	var verify:Dictionary=_pack(again.data)
	if not verify.ok or verify.text!=packed.text:return _fail("live_component_changed")
	return {"ok":true,"text":text,"tick":g.ticks,"actor_count":g.people.size(),"site_count":g.sites.size(),"component_only":true,"durable_save_qualified":false,"model_restore_qualified":false}
func decode_component(text:String)->Dictionary:
	if not typed._json_safe(text,4):return _fail("envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("envelope_json")
	var env:Variant=parser.data
	if not _keys(env,["format","build","model","geometry","phase1_build","body","sha256"]) or env.format!=FORMAT or env.build!=WIRE_BUILD or env.model!=MODEL_ID or env.geometry!=MAP_ID or env.phase1_build!=PHASE1_BUILD or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or not typed._json_safe(env.body,4):return _fail("envelope_identity_or_hash")
	if parser.parse(env.body)!=OK or JSON.stringify(parser.data)!=env.body:return _fail("body_json")
	var body:Variant=parser.data
	if not _keys(body,["geometry_component","records"]) or not body.geometry_component is String or not body.records is String:return _fail("body_shape")
	var p:Dictionary=Phase1.new().decode_component(body.geometry_component)
	if not p.ok:return _fail("phase1_"+p.reason)
	var d:Dictionary=_unpack(body.records)
	if not d.ok:return d
	return _validated(d.data,p,body.records)
