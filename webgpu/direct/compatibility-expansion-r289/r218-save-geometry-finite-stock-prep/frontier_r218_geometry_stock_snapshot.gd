extends RefCounted
## Standalone private R218 checkpoint component. NOT a playable saved match.
## No slot, legacy save codec, JavaScript, filesystem write or live restore.
## Decoder constructs only a detached original geometry; returned records
## are internal model checkpoint data, never player-visible observations.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Geometry=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const FORMAT="vc-r218-private-geometry-finite-stock-component/1"
# Exact current model/geometry-chain source fingerprint, not a generic codec alias.
const WIRE_BUILD="4152557285119345e3758a65148b8729b0a2accffe383c9a4e0c2b25042b256b"
const MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
const MAP_ID="v218_parallel_fronts_equal_service_geometry_v1"
const MANIFEST="res://candidate-layout-balanced-r218.json"
const MANIFEST_SHA="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf"
const WIDTH:=337
const RADIUS:=168
const FINITE_STOCKS:=109
const FLAGS:=7
const MAX_TICKS:=100000000
const MAX_TEXT:=131072
const MAX_BANK:=1000000000
const BODY_KEYS=["tick","time_bits","seats","stocks","flags","occupancy_sha256"]
const STATIC_FIELDS=["seats","neutral","district_cells","artery_paths","artery_cells","civic_keep_cells","neutral_stock_rows","crossroads_ridges","opening_roster","home_muster_cells","highland_cells","pond_cells","pond_centers","static_solid"]

func _fail(reason:String)->Dictionary:return {"ok":false,"reason":reason,"durable_save_qualified":false,"model_restore_qualified":false}
func _keys(d:Variant,keys:Array)->bool:
	return d is Dictionary and d.size()==keys.size() and keys.all(func(k):return d.has(k))
func _int_text(x:Variant,minimum:int,maximum:int)->bool:
	return x is String and x.length()<=12 and x.is_valid_int() and str(int(x))==x and int(x)>=minimum and int(x)<=maximum
func _finite_triplet(x:Variant)->bool:
	return x is Array and x.size()==3 and x.all(func(v):return _int_text(v,0,MAX_BANK))
func _native_triplet(x:Variant)->bool:
	return x is Array and x.size()==3 and x.all(func(v):return v is int and v>=0 and v<=MAX_BANK)
func _float_bits(value:float)->String:
	if not is_finite(value):return ""
	var bytes:=PackedByteArray();bytes.resize(8);bytes.encode_double(0,value)
	return bytes.hex_encode()
func _hex(x:Variant,n:int)->bool:
	if not x is String or x.length()!=n:return false
	for i:int in n:
		var c:int=x.unicode_at(i)
		if not ((c>=48 and c<=57) or (c>=97 and c<=102)):return false
	return true
func _read_float(x:Variant,minimum:float,maximum:float)->Dictionary:
	if not _hex(x,16):return {}
	var raw:PackedByteArray=x.hex_decode()
	if raw.size()!=8 or raw.hex_encode()!=x:return {}
	var f:float=raw.decode_double(0)
	return {"value":f} if is_finite(f) and f>=minimum and f<=maximum and _float_bits(f)==x else {}
func _json_safe(text:String,max_depth:int)->bool:
	if text.is_empty() or text.length()>MAX_TEXT or text.to_utf8_buffer().size()>MAX_TEXT:return false
	var depth:=0;var quoted:=false;var escape:=false
	for i:int in text.length():
		var c:int=text.unicode_at(i)
		if quoted:
			if escape:escape=false
			elif c==92:escape=true
			elif c==34:quoted=false
			continue
		if c==34:quoted=true
		elif c==91 or c==123:
			depth+=1
			if depth>max_depth:return false
		elif c==93 or c==125:
			depth-=1
			if depth<0:return false
	return depth==0 and not quoted and not escape

func _authored_geometry():
	if not Geometry.r218_variant_requested() or not FileAccess.file_exists(MANIFEST) or FileAccess.get_sha256(MANIFEST)!=MANIFEST_SHA:return null
	var m=Geometry.new()
	if not m.setup(6,"stronghold","belt","plain",0,MAP_ID):return null
	if not m.candidate_ready or m.mirror_layout_id!=MAP_ID or m.width!=WIDTH or m.radius!=RADIUS or not m.hex or m.player_count!=6 or m.static_solid.size()!=WIDTH*WIDTH or m.stock_mask.size()!=FINITE_STOCKS or m.neutral.size()!=FLAGS:return null
	return m
func _static_same(live,authored)->bool:
	if live==null or live.get_script()!=Geometry or live.mirror_layout_id!=MAP_ID or live.width!=WIDTH or live.radius!=RADIUS or not live.hex or live.player_count!=6 or not live.candidate_ready or live.profile_id!="stronghold" or live.resource_profile!="belt" or live.landscape_profile!="plain" or live.resource_pattern!=0:return false
	for name:String in STATIC_FIELDS:
		if live.get(name)!=authored.get(name):return false
	return live.keep_radius==authored.keep_radius and live.keep_entry_offset==authored.keep_entry_offset and live.yard_radius==authored.yard_radius and live.base_ring==0 and live.inner_ring==0
func _finite_templates(m)->Array:
	var rows:Array=[]
	for seat:int in 6:
		for r:Dictionary in m.seats[seat].resources:
			rows.append({"id":rows.size(),"owner":seat,"source":-1,"pos":r.cell,"kind":r.kind,"amount":r.amount,"radius":-1})
	for r:Dictionary in m.neutral_stock_rows:
		rows.append({"id":rows.size(),"owner":-1,"source":r.flag,"pos":r.center,"kind":r.kind,"amount":r.amount,"radius":r.radius})
	return rows
func _indices_for_flag(templates:Array,flag:int)->Array:
	var ids:Array=[]
	for row:Dictionary in templates:
		if row.source==flag:ids.append(row.id)
	return ids
func _occupancy_digest(m)->String:
	# Canonical by sorted flat indices, independent of order in which valid
	# native workers physically exhausted separate starting stocks.
	var reclaimed:Array=[];var covers:Array=[];var masks:Array=[]
	for c:Vector2i in m.reclaimed:
		if m.reclaimed[c]!=true:return ""
		reclaimed.append(m.index(c))
	reclaimed.sort()
	var cover_keys:Array=m.stock_cover.keys();cover_keys.sort()
	for i:int in cover_keys:covers.append([i,m.stock_cover[i]])
	var centers:Array=m.stock_mask.keys();centers.sort_custom(func(a,b):return m.index(a)<m.index(b))
	for c:Vector2i in centers:
		var flat:Array=[]
		for p:Vector2i in m.stock_mask[c]:flat.append(m.index(p))
		flat.sort();masks.append([m.index(c),flat])
	return JSON.stringify([m.solid.hex_encode().sha256_text(),reclaimed,covers,masks]).sha256_text()
func _native_stock_scope(g,m,templates:Array)->bool:
	if g.stock.size()<FINITE_STOCKS or templates.size()!=FINITE_STOCKS or g.satellite_fields.size()!=49 or g.flag_stock_cells.size()!=49 or g.outposts.size()!=FLAGS:return false
	for i:int in FINITE_STOCKS:
		var actual:Dictionary=g.stock[i];var original:Dictionary=templates[i]
		if not _keys(actual,["id","pos","kind","left","owner","source"]) or actual.id!=i or actual.pos!=original.pos or actual.kind!=original.kind or actual.source!=original.source or not actual.left is int or actual.left<0 or actual.left>original.amount:return false
		if original.source<0:
			if actual.owner!=original.owner:return false
		else:
			if actual.owner!=g.outposts[original.source].owner or g.flag_stock_cells.get(original.pos,-1)!=i:return false
			var field:Dictionary=g.satellite_fields.get(i,{})
			if field!={"center":original.pos,"radius":original.radius,"kind":original.kind,"amount":original.amount,"proposed_outer_flag":original.source}:return false
	for flag:int in FLAGS:
		if g.outposts[flag].pos!=m.neutral[flag] or g.outposts[flag].stocks!=_indices_for_flag(templates,flag):return false
	return true

func encode_component(g)->Dictionary:
	# No mid-call continuation, no UI mount and no asynchronous mutation.
	if not Scope.model(g) or not g.r218_identity() or g.home_food_handoff_seat!=0 or g.winner>=0 or not g._live(0):return _fail("live_r218_model_scope")
	var m=_authored_geometry()
	if m==null or not _static_same(g.map,m) or g.home_survey!=m.district_cells or g.roster_plan!={"plan_id":MODEL_ID+"-opening","seats":m.opening_roster} or g.home_sight_indices.size()!=6:return _fail("authoritative_static_geometry_mismatch")
	for i:int in 6:
		var indices:=PackedInt32Array()
		for c:Vector2i in m.district_cells[i]:indices.append(m.index(c))
		if g.home_sight_indices[i]!=indices:return _fail("authoritative_home_sight_index_identity")
	var templates:=_finite_templates(m)
	if not _native_stock_scope(g,m,templates):return _fail("native_finite_stock_identity")
	var seats:Array=[];var stocks:Array=[];var flags:Array=[]
	for i:int in 6:
		var p:Dictionary=g.players[i]
		if p.seat!=i or p.team!=m.seats[i].team or p.keep!=m.seats[i].keep or p.entry!=m.seats[i].entry or p.role!=m.seats[i].role or not _native_triplet(p.bank) or not _native_triplet(p.deposited):return _fail("native_seat_identity_or_bank")
		var ids:Array=[]
		for j:int in 10:ids.append(i*10+j)
		if p.stocks!=ids:return _fail("native_initial_stock_membership")
		seats.append([str(i),_float_bits(p.hp),p.bank.map(func(v):return str(v)),p.deposited.map(func(v):return str(v))])
	for i:int in FINITE_STOCKS:
		var s:Dictionary=g.stock[i]
		stocks.append([str(i),str(s.left),str(s.owner)])
	for i:int in FLAGS:
		var f:Dictionary=g.outposts[i]
		flags.append([str(i),str(f.owner),_float_bits(f.hp)])
	var body:=JSON.stringify({"tick":str(g.ticks),"time_bits":_float_bits(g.time),"seats":seats,"stocks":stocks,"flags":flags,"occupancy_sha256":_occupancy_digest(g.map)})
	var text:=JSON.stringify({"format":FORMAT,"build":WIRE_BUILD,"model":MODEL_ID,"geometry":MAP_ID,"manifest_sha256":MANIFEST_SHA,"body":body,"sha256":body.sha256_text()})
	var decoded:Dictionary=decode_component(text)
	if not decoded.ok:return _fail("live_component_roundtrip_"+decoded.reason)
	# Exact native current mask/cover/reclaimed reconstruction as well as
	# the canonical digest, not merely identity labels or a copied image.
	if decoded.detached_geometry.solid!=g.map.solid or decoded.detached_geometry.stock_mask!=g.map.stock_mask or decoded.detached_geometry.stock_cover!=g.map.stock_cover or decoded.detached_geometry.reclaimed!=g.map.reclaimed:return _fail("live_occupancy_roundtrip")
	return {"ok":true,"text":text,"actual_snapshot_tick":g.ticks,"component_only":true,"durable_save_qualified":false,"model_restore_qualified":false}

func decode_component(text:String)->Dictionary:
	# Canonical bounded JSON using exact decimal strings and binary IEEE
	# float bits; absence of Variant deserialization prevents object loading.
	if not _json_safe(text,4):return _fail("envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK or JSON.stringify(parser.data)!=text:return _fail("envelope_canonical")
	var env:Variant=parser.data
	if not _keys(env,["format","build","model","geometry","manifest_sha256","body","sha256"]) or env.format!=FORMAT or env.build!=WIRE_BUILD or env.model!=MODEL_ID or env.geometry!=MAP_ID or env.manifest_sha256!=MANIFEST_SHA or not env.body is String or not _hex(env.sha256,64) or env.body.sha256_text()!=env.sha256 or not _json_safe(env.body,6):return _fail("envelope_identity_or_digest")
	if parser.parse(env.body)!=OK or JSON.stringify(parser.data)!=env.body:return _fail("body_canonical")
	var body:Variant=parser.data
	if not _keys(body,BODY_KEYS) or not _int_text(body.tick,0,MAX_TICKS) or not _hex(body.occupancy_sha256,64):return _fail("body_schema")
	var time:Dictionary=_read_float(body.time_bits,0.,MAX_TICKS*Scope.Model.DT)
	if time.is_empty() or time.value!=float(int(body.tick))*Scope.Model.DT:return _fail("native_time_bits_or_fixed_tick")
	if not body.seats is Array or body.seats.size()!=6 or not body.stocks is Array or body.stocks.size()!=FINITE_STOCKS or not body.flags is Array or body.flags.size()!=FLAGS:return _fail("exact_counts")
	var m=_authored_geometry()
	if m==null:return _fail("raw_authored_geometry_unavailable")
	var templates:=_finite_templates(m)
	if templates.size()!=FINITE_STOCKS:return _fail("original_template_count")
	var seats:Array=[];var stocks:Array=[];var flags:Array=[]
	for i:int in 6:
		var row:Variant=body.seats[i]
		if not row is Array or row.size()!=4 or row[0]!=str(i) or not _finite_triplet(row[2]) or not _finite_triplet(row[3]):return _fail("seat_numbers")
		var hp:Dictionary=_read_float(row[1],0.,Scope.Model.HOME_HP)
		if hp.is_empty() or (i==0 and hp.value<=0.):return _fail("seat_hp")
		seats.append({"seat":i,"hp":hp.value,"bank":row[2].map(func(v):return int(v)),"deposited":row[3].map(func(v):return int(v))})
	for i:int in FLAGS:
		var row:Variant=body.flags[i]
		if not row is Array or row.size()!=3 or row[0]!=str(i) or not _int_text(row[1],-1,5):return _fail("flag_numbers")
		var hp:Dictionary=_read_float(row[2],0.,Scope.Model.OUTPOST_HP)
		if hp.is_empty() or ((int(row[1])==-1)!=(hp.value==0.)):return _fail("flag_owner_hp")
		flags.append({"id":i,"pos":m.neutral[i],"owner":int(row[1]),"hp":hp.value,"stocks":_indices_for_flag(templates,i)})
	for i:int in FINITE_STOCKS:
		var row:Variant=body.stocks[i];var original:Dictionary=templates[i]
		if not row is Array or row.size()!=3 or row[0]!=str(i) or not _int_text(row[1],0,int(original.amount)) or not _int_text(row[2],-1,5):return _fail("finite_stock_numbers")
		var owner:int=original.owner if original.source<0 else flags[original.source].owner
		if int(row[2])!=owner:return _fail("finite_stock_ownership")
		var left:int=int(row[1])
		stocks.append({"id":i,"pos":original.pos,"kind":original.kind,"left":left,"owner":owner,"source":original.source})
		# Exactly two existing native depletion rules: original home wood
		# opens terrain; all 49 neutral satellite nodes open when exhausted.
		# Original food/iron home reservation stays even when consumed.
		if left==0 and (original.source>=0 or original.kind==1):
			if not m.release_exhausted_stock(original.pos):return _fail("finite_stock_reconstruction")
	if _occupancy_digest(m)!=body.occupancy_sha256:return _fail("detached_actual_occupancy_digest")
	return {"ok":true,"detached_geometry":m,"tick":int(body.tick),"time":time.value,"seat_finance":seats,"finite_stocks":stocks,"flags":flags,"component_only":true,"durable_save_qualified":false,"model_restore_qualified":false}
