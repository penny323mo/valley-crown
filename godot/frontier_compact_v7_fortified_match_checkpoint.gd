extends "res://frontier_compact_v5_match_checkpoint.gd"
## Isolated strict V7 model-only codec. No V5/old slot or view changes.
const FortifiedMatch=preload("res://frontier_compact_fortified_match.gd")
const V7_FORMAT="valley-crown-match-city-compact-fortified-v7"
const V7_MODEL="b58cfb22a877e5b1a7aae05f04f5d28e878aada26645ac7347d9ffef0a08fff4"
const V6_PARENT_MODEL="c5094af754cad2750a7e82a1e73e6e2d60563eb129347968a2bbc6bfb66b3419"
const V7_FOOTPRINT=Valley.FOOTPRINT+"-"+V6_PARENT_MODEL+"-"+V7_MODEL
const V7_DEVELOPMENT=FortifiedMatch.FORTIFIED_PROFILE

func _typed_scope(g)->bool:
	return g is FortifiedMatch and g.get_script()==FortifiedMatch and g.doctrine_enabled() and g.storehouse_enabled() and g.development_profile==V7_DEVELOPMENT and g.settlement_profile==Match.VALLEY_COMPACT_HALL_COMBAT and not Valley.valid_model(g)

func _encode_payload(g)->Dictionary:
	var data:Dictionary=super._encode_payload(g)
	data["development"]=V7_DEVELOPMENT
	return data

func _save_model(g,tx)->Dictionary:
	if tx!=null or not Valley.STORAGE_READY or not _typed_scope(g):return _fail("v7_exact_model_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":V7_FORMAT,"model":V7_MODEL,"map":Valley.MAP,"footprint":V7_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("v7_size")
	var checked:Dictionary=restore_model(text)
	if not checked.ok:return _fail("v7_source_"+checked.error)
	var same:Dictionary=_source_compare(checked.model,g,false)
	if not same.ok:return same
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	return _fail("v7_no_transaction")

func restore_model(text:String)->Dictionary:
	if not Valley.STORAGE_READY:return _fail("v7_private_gate")
	error="";nodes=0
	if not _json_safe(text,4):return _fail("v7_envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v7_envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=V7_FORMAT or env.model!=V7_MODEL or env.map!=Valley.MAP or env.footprint!=V7_FOOTPRINT:return _fail("v7_exact_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v7_envelope_canonical")
	if not _json_safe(env.payload,MAX_DEPTH*3) or parser.parse(env.payload)!=OK or JSON.stringify(parser.data)!=env.payload:return _fail("v7_payload_canonical")
	var d:Variant=_unpack(parser.data)
	if not error.is_empty() or not d is Dictionary:return _fail("v7_payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape","settlement","valley_layout","development"]):return _fail("v7_model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or d.economy!="grand_estates_realm" or d.layout!="stronghold" or d.resource!="belt" or d.landscape!="plain" or d.settlement!=Match.VALLEY_COMPACT_HALL_COMBAT or d.development!=V7_DEVELOPMENT or not Valley.valid_identity(d.valley_layout,d.count):return _fail("v7_setup_schema")
	var candidate:=FortifiedMatch.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape,d.settlement,0,V7_DEVELOPMENT,d.valley_layout) or not _typed_scope(candidate):return _fail("v7_unsupported_setup")
	# Exact inherited validation calls the V5-specific site/actor additions.
	if not _validate(candidate,d):return _fail(error)
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.outposts=d.outposts;candidate.sites=d.sites;candidate.blockers=d.blockers
	candidate.map.reclaimed=d.reclaimed;candidate.next_id=d.next_id;candidate.ticks=d.ticks;candidate.time=d.time
	candidate.hold=d.hold;candidate.winner=d.winner;candidate.reason=d.reason;candidate.home_food_handoff_seat=d.handoff
	candidate.deployment_reachable.clear();candidate.deployment_dirty=true
	if not d.deployment_dirty:candidate._deployment_routes()
	if not _typed_scope(candidate):return _fail("v7_reconstructed_scope")
	error="";nodes=0
	var rebuilt:Variant=_pack(_encode_payload(candidate))
	if not error.is_empty() or JSON.stringify(rebuilt)!=env.payload:return _fail("v7_model_reencode")
	return {"ok":true,"model":candidate}

# Call complete V5/base validation first; V7 only adds accepted doctrine
# state/cargo invariants. Candidate is still fresh setup here. Use the
# decoded authoritative d.players values, not initial g.players.
func _validate(g,d:Dictionary)->bool:
	if not super._validate(g,d):return false
	for p:Dictionary in d.players:
		if absf(float(p.hp)*5.0-roundf(float(p.hp)*5.0))>0.000001:return _bad("v7_keep_damage_quantum")
		if not p.charter_choice is String or not p.charter_pending is String:return _bad("v7_doctrine_type")
		if p.hp<=0. and (p.charter_choice!="" or p.charter_pending!=""):return _bad("v7_eliminated_doctrine")
		if (p.charter_choice!="" or p.charter_pending!="") and p.age!=3:return _bad("v7_doctrine_age3")
		if p.charter_pending!="":
			var s:Dictionary=d.sites[p.charter_site]
			if p.charter_choice!="" or p.charter_ready<=d.ticks or p.charter_ready>d.ticks+Match.CHARTER_TICKS or s.owner!=p.seat or s.kind!="market" or not s.done or s.hp<=0 or not s.market_order.is_empty():return _bad("v7_doctrine_pending")
		elif p.charter_ready!=0 or p.charter_site!=-1:return _bad("v7_doctrine_empty_timer")
	return _crop_ledger(d)

func _crop_ledger(d:Dictionary)->bool:
	var produced:Array=[];var carried:Array=[];var by_source:Dictionary={}
	for seat:int in d.count:produced.append(0);carried.append(0)
	for pile:Dictionary in d.stock:
		if not pile.has("farm_site"):continue
		# Both legal crop bundles (8 and 10) are even, no arbitrary crop.
		if pile.produced%2!=0:return _bad("v7_crop_production")
		produced[pile.farm_owner]+=pile.produced
	for a:Dictionary in d.people.values():
		if a.cargo==9:return _bad("v7_impossible_cargo9")
		if a.cargo>Match.GRAND_BUNDLE:
			if a.cargo!=Match.CHARTER_CROP_BUNDLE or a.kind!="worker" or a.material!=0 or not a.has("crop_origin") or a.has("woodlot_origin"):return _bad("v7_cargo10_provenance")
			var p:Dictionary=d.players[a.seat]
			# Former eliminated AgeIII owner can retain old cargo on a dead
			# or disabled actor; keep loss cleared history and warehouse marker.
			if p.age!=3 or (p.hp>0. and p.charter_choice!="economy") or (p.hp<=0. and a.has("storehouse_drop")):return _bad("v7_cargo10_doctrine")
		if not a.has("crop_origin"):continue
		# V5 actor provenance already validated reciprocal farm owner, ID,
		# material and positive cargo. Retasks can change job but not origin.
		if a.cargo not in [Match.GRAND_BUNDLE,Match.CHARTER_CROP_BUNDLE] or a.has("woodlot_origin"):return _bad("v7_crop_bundle")
		var origin:int=a.crop_origin
		by_source[origin]=int(by_source.get(origin,0))+a.cargo
		carried[a.seat]+=a.cargo
	for origin:int in by_source:
		if by_source[origin]>d.stock[origin].produced:return _bad("v7_crop_source_ledger")
	for seat:int in d.count:
		var total:int=d.players[seat].crop_delivered
		if total%2!=0 or total+carried[seat]>produced[seat]:return _bad("v7_crop_owner_ledger")
	return true

# <=8 exact old validator. Only actual physical 10-crop marker may use
# this stricter additional branch; unchanged stale marker semantics.
func _validate_storehouse_marker(g,d:Dictionary,a:Dictionary)->bool:
	if a.cargo<=Match.GRAND_BUNDLE:return super._validate_storehouse_marker(g,d,a)
	if a.cargo!=Match.CHARTER_CROP_BUNDLE or a.kind!="worker" or a.mode!="gather" or a.phase!="deliver" or a.material!=0 or d.players[a.seat].hp<=0. or d.players[a.seat].age!=3 or d.players[a.seat].charter_choice!="economy" or not _index(a.storehouse_drop,d.sites) or not _index(a.job,d.stock):return _bad("v7_drop_marker_schema")
	var s:Dictionary=d.sites[a.storehouse_drop];var pile:Dictionary=d.stock[a.job]
	if s.kind!="storehouse" or s.owner!=a.seat or not s.done or not a.goal in g.site_contact("storehouse",s.pos) or pile.source!=-1 or pile.kind!=a.material or g.map.distance(s.pos-pile.pos)>FortifiedMatch.STOREHOUSE_SERVICE_RADIUS:return _bad("v7_drop_marker_route")
	if not pile.has("farm_site") or pile.farm_owner!=a.seat or a.get("crop_origin",-1)!=a.job or a.has("woodlot_origin"):return _bad("v7_drop_crop_provenance")
	if pile.owner!=-1 and pile.owner!=a.seat:return _bad("v7_drop_source_owner")
	return true
