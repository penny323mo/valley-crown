extends RefCounted
## Offline model-only checkpoint. No file/credential/network access, no Variant
## deserialization, no arbitrary object or script construction. Schema bound
## to the exact current deterministic model and static map.
const Match=preload("res://r3_frozen/frontier_team_match.gd")
const FORMAT:="valley-crown-match-r3-v1"
const MODEL:="567395342a53105e3035c61dbb08c56e9aecc4fe342908dc365294c98c440749"
const MAP:="4cfa17c79424436bff5a3334aa5560227904d83b85faa478d31dac364d2f611e"
const FOOTPRINT:="0a735fb54b0347bf51494c81ca9e4ce69c35141746cc49c537c79e6ab457ed9d"
const MAX_TEXT:=8*1024*1024
const MAX_NODES:=300000
const MAX_DEPTH:=16
const MAX_ACTORS:=4096
const MAX_SITES:=2048
const MAX_TICKS:=100000000
# Only names the exact model can create via dot-field assignments.
const SAFE_NAMES:=["age","age_ready","attack","builder","cargo","charter_choice","charter_pending","charter_ready","charter_site","cool","crop","crop_delivered","crop_origin","cursor","done","exit","farm_contact","farm_owner","farm_site","generation","goal","guild_ready","guild_site","hp","id","job","kind","left","managed_wood_delivered","march","march_speed","market_order","material","mode","owner","pace","path","phase","pos","produced","rally","remaining","repair_order","replanting","retry_at","seat","team","timber","valid","woodlot_origin","woodlot_owner","woodlot_site","work","worker_ready","role","bank","deposited","keep","entry","stocks","worker_ids","troop_ids","pledges","source","queue","legacy_pad","from","to","paid","amount","ready","target","solo","flank_ccw","flank_cw","support","watch_ready","target","blocked","tie","cavalry_commission_until","phase","sector","flag","cleared","blocked_sector","blocked_flag","guard","reported","tick","actor","age","guard_dist","secure","army","spear","bow","visible_keep","before","after","proof","cost","visible_siege","visible_bow","ordinary_field","escort","quote","choice_intent","field","crop","paid_troops","food","home_reserve","choice","kind","site","seat"]
var error:=""
var nodes:=0

func _fail(why:String)->Dictionary:
	return {"ok":false,"error":why}

func _bad(why:String)->bool:
	if error.is_empty():error=why
	return false

func _budget(depth:int)->bool:
	nodes+=1
	return (depth<=MAX_DEPTH and nodes<=MAX_NODES) or _bad("codec_limits")

func _pack(v:Variant,depth:int=0)->Variant:
	if not _budget(depth):return null
	match typeof(v):
		TYPE_BOOL:return v
		TYPE_STRING:
			if v.length()>128:_bad("string_limit");return null
			return v
		TYPE_STRING_NAME:
			if str(v) not in SAFE_NAMES:_bad("unsupported_name");return null
			return ["n",str(v)]
		TYPE_INT:return ["i",str(v)]
		TYPE_FLOAT:
			if not is_finite(v):_bad("nonfinite");return null
			var raw:=PackedByteArray();raw.resize(8);raw.encode_double(0,v)
			return ["f",raw.hex_encode()]
		TYPE_VECTOR2I:return ["v",str(v.x),str(v.y)]
		TYPE_ARRAY:
			var out:Array=["a"]
			for x in v:
				out.append(_pack(x,depth+1))
				if not error.is_empty():return null
			return out
		TYPE_DICTIONARY:
			var out:Array=["d"]
			for k in v:
				out.append([_pack(k,depth+1),_pack(v[k],depth+1)])
				if not error.is_empty():return null
			return out
	_bad("unsupported_variant_"+type_string(typeof(v)));return null

func _integer(v:Variant)->bool:
	if not v is String or v.length()>18 or not v.is_valid_int():return false
	return str(int(v))==v

func _unpack(v:Variant,depth:int=0)->Variant:
	if not _budget(depth):return null
	if v is bool:return v
	if v is String:
		if v.length()>128:_bad("string_limit");return null
		return v
	if not v is Array or v.is_empty() or not v[0] is String:_bad("invalid_tag");return null
	match v[0]:
		"n":
			if v.size()!=2 or not v[1] is String or v[1] not in SAFE_NAMES:_bad("name_schema");return null
			return StringName(v[1])
		"i":
			if v.size()!=2 or not _integer(v[1]):_bad("invalid_integer");return null
			return int(v[1])
		"f":
			if v.size()!=2 or not v[1] is String or v[1].length()!=16:_bad("invalid_float");return null
			for i:int in 16:
				if v[1].unicode_at(i) not in [48,49,50,51,52,53,54,55,56,57,97,98,99,100,101,102]:_bad("invalid_float");return null
			var bytes:PackedByteArray=v[1].hex_decode()
			if bytes.size()!=8 or bytes.hex_encode()!=v[1]:_bad("invalid_float");return null
			var f:=bytes.decode_double(0)
			if not is_finite(f):_bad("nonfinite");return null
			return f
		"v":
			if v.size()!=3 or not _integer(v[1]) or not _integer(v[2]) or absi(int(v[1]))>100000 or absi(int(v[2]))>100000:_bad("invalid_vector");return null
			return Vector2i(int(v[1]),int(v[2]))
		"a":
			var out:Array=[]
			for i in range(1,v.size()):
				out.append(_unpack(v[i],depth+1))
				if not error.is_empty():return null
			return out
		"d":
			var out:Dictionary={}
			for i in range(1,v.size()):
				var pair:Variant=v[i]
				if not pair is Array or pair.size()!=2:_bad("invalid_pair");return null
				var key:Variant=_unpack(pair[0],depth+1)
				if not (key is String or key is StringName or key is int or key is Vector2i) or out.has(key):_bad("invalid_or_duplicate_key");return null
				out[key]=_unpack(pair[1],depth+1)
				if not error.is_empty():return null
			return out
	_bad("unknown_tag");return null

func _json_safe(text:String,max_depth:int)->bool:
	# Bound parser depth before handing text to JSON. Only ASCII JSON
	# structure is relevant; escaped quotes cannot break string tracking.
	if text.is_empty() or text.length()>MAX_TEXT or text.to_utf8_buffer().size()>MAX_TEXT:return false
	var depth:=0;var quoted:=false;var escape:=false
	for i:int in text.length():
		var c:=text.unicode_at(i)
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

func _encode_payload(g)->Dictionary:
	var groups:Array=[];var refs:Array=[];var actors:Dictionary={}
	for id:int in g.people:
		var a:Dictionary=g.people[id]
		var copy:=a.duplicate(true)
		if a.has("march"):
			var cohort:int=-1
			for i:int in refs.size():
				if is_same(a.march,refs[i]):cohort=i;break
			if cohort<0:
				cohort=refs.size();refs.append(a.march);groups.append(a.march.duplicate())
			copy.erase("march");copy["checkpoint_march"]=cohort
		actors[id]=copy
	return {"players":g.players,"people":actors,"stock":g.stock,"outposts":g.outposts,"sites":g.sites,
		"blockers":g.blockers,"reclaimed":g.map.reclaimed,"groups":groups,"next_id":g.next_id,
		"ticks":g.ticks,"time":g.time,"hold":g.hold,"winner":g.winner,"reason":g.reason,
		"handoff":g.home_food_handoff_seat,"deployment_dirty":g.deployment_dirty,
		"count":g.players.size(),"economy":g.economy_profile,"layout":g.map.profile_id,"resource":g.map.resource_profile,"landscape":g.map.landscape_profile}

func save_model(g)->Dictionary:
	if g==null or not g is Match:return _fail("not_match")
	error="";nodes=0
	var data:=_encode_payload(g)
	var records:Variant=_pack(data)
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(records)
	var env:Dictionary={"format":FORMAT,"model":MODEL,"map":MAP,"footprint":FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()}
	var text:=JSON.stringify(env)
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("size_limit")
	# A malformed/unsupported live model is not offered as a usable save.
	var check:=restore_model(text)
	if not check.ok:return _fail("source_"+check.error)
	var rebuilt=check.model
	# Static and derived snapshots must correspond to the actual live
	# model, not merely form an independently valid geometry.
	if rebuilt.map.solid!=g.map.solid or rebuilt.map.static_solid!=g.map.static_solid or rebuilt.map.stock_mask!=g.map.stock_mask or rebuilt.map.stock_cover!=g.map.stock_cover or rebuilt.map.reclaimed!=g.map.reclaimed or rebuilt.map.seats!=g.map.seats or rebuilt.map.neutral!=g.map.neutral or rebuilt.map.pond_cells!=g.map.pond_cells or rebuilt.map.pond_centers!=g.map.pond_centers or rebuilt.map.artery_paths!=g.map.artery_paths or rebuilt.map.artery_cells!=g.map.artery_cells or rebuilt.map.district_cells!=g.map.district_cells:return _fail("source_terrain_mismatch")
	if rebuilt.home_survey!=g.home_survey or rebuilt.home_sight_indices!=g.home_sight_indices or rebuilt.role_masks!=g.role_masks or rebuilt.flag_stock_cells!=g.flag_stock_cells or rebuilt.team_report!=g.team_report:return _fail("source_static_mismatch")
	if not g.deployment_dirty and rebuilt.deployment_reachable!=g.deployment_reachable:return _fail("source_deployment_mismatch")
	return {"ok":true,"text":text}

func restore_model(text:String)->Dictionary:
	error="";nodes=0
	if not _json_safe(text,4):return _fail("envelope_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("envelope_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]):return _fail("envelope_schema")
	if env.format!=FORMAT or env.model!=MODEL or env.map!=MAP or env.footprint!=FOOTPRINT:return _fail("wrong_version")
	if not env.payload is String or not env.sha256 is String or env.payload.sha256_text()!=env.sha256:return _fail("checksum")
	if JSON.stringify(env)!=text:return _fail("noncanonical_envelope")
	if not _json_safe(env.payload,MAX_DEPTH*3):return _fail("payload_limits")
	if parser.parse(env.payload)!=OK:return _fail("payload_parse")
	var packed:Variant=parser.data
	if JSON.stringify(packed)!=env.payload:return _fail("noncanonical_payload")
	var d:Variant=_unpack(packed)
	if not error.is_empty() or not d is Dictionary:return _fail(error if not error.is_empty() else "payload_schema")
	if not _keys(d,["players","people","stock","outposts","sites","blockers","reclaimed","groups","next_id","ticks","time","hold","winner","reason","handoff","deployment_dirty","count","economy","layout","resource","landscape"]):return _fail("model_fields")
	if not _int_range(d.count,2,6) or d.count not in [2,4,6] or not d.economy is String or not d.layout is String or not d.resource is String or not d.landscape is String:return _fail("setup_schema")
	var candidate=Match.new()
	if not candidate.setup(d.count,d.economy,d.layout,d.resource,d.landscape):return _fail("unsupported_setup")
	if candidate.economy_profile!=d.economy or candidate.map.profile_id!=d.layout:return _fail("noncanonical_setup")
	if not _validate(candidate,d):return _fail(error)
	# Only the privately constructed candidate is mutated. Restore no
	# executable references, caller signals, view, AI, or file paths.
	candidate.players=d.players;candidate.people=d.people;candidate.stock=d.stock
	candidate.outposts=d.outposts;candidate.sites=d.sites;candidate.blockers=d.blockers
	candidate.map.reclaimed=d.reclaimed;candidate.next_id=d.next_id;candidate.ticks=d.ticks;candidate.time=d.time
	candidate.hold=d.hold;candidate.winner=d.winner;candidate.reason=d.reason;candidate.home_food_handoff_seat=d.handoff
	candidate.deployment_reachable.clear();candidate.deployment_dirty=true
	if not d.deployment_dirty:candidate._deployment_routes()
	# Canonical typed payload equality is a runtime restore invariant.
	# No reconstructed alias, field order or floating-point type may
	# silently alter the saved semantic model.
	error="";nodes=0
	var rebuilt:Variant=_pack(_encode_payload(candidate))
	if not error.is_empty() or JSON.stringify(rebuilt)!=env.payload:return _fail("model_reencode_mismatch")
	return {"ok":true,"model":candidate}

func _keys(d:Dictionary,required:Array,optional:Array=[])->bool:
	if not required.all(func(k):return d.has(k)):return false
	return d.keys().all(func(k):return (k is String or k is StringName) and (required.has(k) or optional.has(k)))

func _int_range(v:Variant,low:int,high:int)->bool:return v is int and v>=low and v<=high
func _number(v:Variant,low:float,high:float)->bool:return (v is float or v is int) and is_finite(float(v)) and float(v)>=low and float(v)<=high
func _point(g,v:Variant)->bool:return v is Vector2i and g.map.distance(v)<=g.map.radius
func _triplet(v:Variant)->bool:return v is Array and v.size()==3 and v.all(func(x):return _int_range(x,0,MAX_TICKS*10))
func _index(v:Variant,data:Array,allow_none:bool=false)->bool:return _int_range(v,-1 if allow_none else 0,data.size()-1)
func _unique_ids(v:Variant,low:int,high:int)->bool:
	if not v is Array:return false
	var seen:Dictionary={}
	for i in v:
		if not _int_range(i,low,high) or seen.has(i):return false
		seen[i]=true
	return true

func _validate(g,d:Dictionary)->bool:
	if not _int_range(d.ticks,0,MAX_TICKS) or not _number(d.time,0,MAX_TICKS) or d.time!=float(d.ticks)*Match.DT or not _int_range(d.next_id,1,MAX_ACTORS+1) or not _int_range(d.winner,-1,1) or not d.reason is String or not d.deployment_dirty is bool or not _int_range(d.handoff,-1,d.count-1):return _bad("clock_or_mode")
	if not d.hold is Array or d.hold.size()!=2 or not d.hold.all(func(x):return _number(x,0,Match.HOLD+.001)):return _bad("hold")
	if not d.players is Array or d.players.size()!=d.count or not d.people is Dictionary or d.people.size()!=d.next_id-1 or not d.stock is Array or d.stock.size()<g.stock.size() or d.stock.size()>g.stock.size()+MAX_SITES or not d.sites is Array or d.sites.size()>MAX_SITES or not d.outposts is Array or d.outposts.size()!=g.outposts.size() or not d.blockers is Dictionary or not d.reclaimed is Dictionary or not d.groups is Array or d.groups.size()>d.people.size():return _bad("collection_limits")
	var memberships:Dictionary={}
	for seat:int in d.count:
		var p:Variant=d.players[seat]
		if not p is Dictionary or not _keys(p,g.players[seat].keys()):return _bad("player_schema")
		var base:Dictionary=g.players[seat]
		for k in ["seat","team","role","keep","entry","stocks"]:
			if p[k]!=base[k]:return _bad("player_static")
		if not _int_range(p.seat,0,d.count-1) or not _int_range(p.team,0,1) or not _unique_ids(p.stocks,0,g.stock.size()-1) or not _number(p.hp,0,Match.HOME_HP) or not _triplet(p.bank) or not _triplet(p.deposited) or not _unique_ids(p.pledges,0,g.map.seats[seat].yards.size()-1):return _bad("player_economy")
		if not _unique_ids(p.worker_ids,1,d.next_id-1) or not _unique_ids(p.troop_ids,1,d.next_id-1):return _bad("membership")
		for list:Array in [p.worker_ids,p.troop_ids]:
			var worker:bool=is_same(list,p.worker_ids)
			for id:int in list:
				if memberships.has(id):return _bad("duplicate_actor")
				memberships[id]=[seat,worker]
		if g.grand_economy() and not _int_range(p.worker_ready,0,d.ticks+Match.WORKER_TICKS):return _bad("worker_timer")
		if g.guild_enabled():
			if not _int_range(p.age,1,3) or not _int_range(p.age_ready,0,d.ticks+Match.AGE2_TICKS) or not _int_range(p.crop_delivered,0,MAX_TICKS*10) or not _int_range(p.guild_ready,0,d.ticks+Match.GUILD_TICKS) or not _index(p.guild_site,d.sites,true):return _bad("guild_schema")
			if p.age_ready>0 and (p.age!=1 or p.age_ready<=d.ticks):return _bad("age_timer")
			if (p.guild_ready==0)!=(p.guild_site==-1) or (p.guild_ready>0 and (p.age!=2 or p.guild_ready<=d.ticks)):return _bad("guild_timer")
		if g.forestry_enabled() and not _int_range(p.managed_wood_delivered,0,MAX_TICKS*10):return _bad("forestry_schema")
		if g.charter_enabled():
			if p.charter_choice not in ["","economy","military"] or p.charter_pending not in ["","economy","military"] or not _index(p.charter_site,d.sites,true) or not _int_range(p.charter_ready,0,d.ticks+Match.CHARTER_TICKS):return _bad("charter_schema")
			if (p.charter_pending=="")!=(p.charter_ready==0) or (p.charter_ready==0)!=(p.charter_site==-1):return _bad("charter_timer")
			if p.charter_pending!="" and (p.charter_choice!="" or p.charter_ready<=d.ticks or p.age<2):return _bad("charter_conflict")
	if memberships.size()!=d.people.size():return _bad("actor_count")
	if not _validate_sites(g,d) or not _validate_stock(g,d) or not _validate_actors(g,d,memberships):return false
	var living:=[0,0]
	for p:Dictionary in d.players:
		if p.hp>0:living[p.team]+=1
	if d.winner==-1:
		if d.reason!="" or living.has(0):return _bad("winner_missing")
	elif d.reason=="keeps":
		if living[1-d.winner]!=0:return _bad("keep_victory")
	elif d.reason=="territory":
		if g.victory_profile!="standard" or d.hold[d.winner]<Match.HOLD-.00002:return _bad("territory_victory")
	else:return _bad("winner_reason")
	if g.victory_profile=="conquest" and d.hold!=[0.0,0.0]:return _bad("conquest_hold")
	return true

func _validate_sites(g,d:Dictionary)->bool:
	var pledges:Array=[]
	for seat:int in d.count:pledges.append([])
	for i:int in d.sites.size():
		var s:Variant=d.sites[i]
		if not s is Dictionary or not _keys(s,["owner","kind","pos","exit","legacy_pad","remaining","builder","queue","done"],["hp","market_order","crop","timber","replanting","rally","watch_ready"]):return _bad("site_schema")
		if not _int_range(s.owner,0,d.count-1) or not s.kind is String or not _point(g,s.pos) or not _point(g,s.exit) or not s.legacy_pad is bool or not s.done is bool or not _int_range(s.builder,-1,d.next_id-1) or s.builder==0 or not s.queue is Array or s.queue.size()>4:return _bad("site_values")
		var spec:Dictionary=g._building_spec(s.kind)
		if spec.is_empty() or not _number(s.remaining,0,spec.seconds+.001) or (s.done and s.remaining>.00001):return _bad("site_spec")
		if spec.has("hp")!=s.has("hp") or (s.has("hp") and not _number(s.hp,0,spec.hp)):return _bad("site_hp")
		if s.legacy_pad:
			var pad:int=g.map.seats[s.owner].yards.find(s.pos)
			if not Match.BUILD.has(s.kind) or pad<0 or pad in pledges[s.owner]:return _bad("site_pad")
			pledges[s.owner].append(pad)
		if not s.exit in g.site_contact(s.kind,s.pos,s.legacy_pad):return _bad("site_contact")
		if s.has("rally") and not _point(g,s.rally):return _bad("rally")
		if s.kind=="watchtower":
			if not g.watchtower_enabled() or not s.has("watch_ready") or not _int_range(s.watch_ready,0,d.ticks+Match.WATCHTOWER_INTERVAL):return _bad("tower_cooldown")
		elif s.has("watch_ready"):return _bad("unexpected_tower")
		if s.has("crop") and (s.kind!="farm" or not _index(s.crop,d.stock)):return _bad("farm_ref")
		if s.kind=="farm" and s.done and not s.has("crop"):return _bad("farm_missing")
		if s.has("timber") and (s.kind!="woodlot" or not _index(s.timber,d.stock)):return _bad("timber_ref")
		if s.kind=="woodlot" and s.done and not s.has("timber"):return _bad("timber_missing")
		if s.has("replanting") and (not s.replanting is bool or (s.replanting and (s.kind!="woodlot" or s.done or not s.has("timber")))):return _bad("replant")
		if s.kind=="market":
			if not s.has("market_order") or not s.market_order is Dictionary:return _bad("market_schema")
			var q:Dictionary=s.market_order
			if not q.is_empty():
				if not _keys(q,["from","to","paid","amount","ready"]) or not _int_range(q.from,0,2) or not _int_range(q.to,0,2) or q.from==q.to or not _int_range(q.ready,d.ticks+1,d.ticks+Match.MARKET_TRADE_TICKS) or not s.done or s.hp<=0:return _bad("market_order")
				var quote:Dictionary=g.market_quote(q.from,q.to)
				if not _int_range(q.paid,0,100) or not _int_range(q.amount,0,100) or q.paid!=quote.paid or q.amount!=quote.amount:return _bad("market_quote")
				if g.charter_enabled() and d.players[s.owner].charter_pending!="":return _bad("market_charter_conflict")
		elif s.has("market_order"):return _bad("unexpected_market")
		for q:Variant in s.queue:
			if not q is Dictionary or not _keys(q,["kind","left"],["retry_at"]) or not q.kind is String:return _bad("queue_schema")
			var unit:Dictionary=g.unit_spec(q.kind)
			if unit.is_empty() or unit.facility!=s.kind or not _number(q.left,0,unit.time+.001) or not s.done or (s.has("hp") and s.hp<=0):return _bad("queue_values")
			if q.has("retry_at") and not _int_range(q.retry_at,0,d.ticks+10):return _bad("queue_retry")
	for seat:int in d.count:
		var p:Dictionary=d.players[seat]
		if p.pledges!=pledges[seat]:return _bad("pledge_mismatch")
		if g.guild_enabled() and p.guild_site>=0:
			var s:Dictionary=d.sites[p.guild_site]
			if s.kind!="farm" or s.owner!=seat or not s.done or s.hp<=0:return _bad("guild_site")
		if g.charter_enabled() and p.charter_site>=0:
			var s:Dictionary=d.sites[p.charter_site]
			if s.kind!="market" or s.owner!=seat or not s.done or s.hp<=0:return _bad("charter_site")
	return true

func _validate_stock(g,d:Dictionary)->bool:
	for i:int in d.outposts.size():
		var f:Variant=d.outposts[i];var base:Dictionary=g.outposts[i]
		if not f is Dictionary or not _keys(f,["pos","owner","hp","stocks"]) or f.pos!=base.pos or f.stocks!=base.stocks or not _unique_ids(f.stocks,0,g.stock.size()-1) or not _int_range(f.owner,-1,d.count-1) or not _number(f.hp,0,Match.OUTPOST_HP) or ((f.owner==-1)!=(f.hp==0.0)):return _bad("flag_schema")
		if f.owner>=0 and d.players[f.owner].hp<=0:return _bad("dead_flag_owner")
	for i:int in d.stock.size():
		var s:Variant=d.stock[i]
		if not s is Dictionary or not _keys(s,["id","pos","kind","left","owner","source"],["farm_site","farm_owner","woodlot_site","woodlot_owner","produced","generation"]):return _bad("stock_schema")
		if not _int_range(s.id,0,d.stock.size()-1) or s.id!=i or not _point(g,s.pos) or not _int_range(s.kind,0,2) or not _int_range(s.left,0,MAX_TICKS) or not _int_range(s.owner,-1,d.count-1) or not _index(s.source,d.outposts,true):return _bad("stock_values")
		if i<g.stock.size():
			var base:Dictionary=g.stock[i]
			for k in ["id","pos","kind","source"]:
				if s[k]!=base[k]:return _bad("stock_static")
			var owner:int=base.owner if s.source<0 else d.outposts[s.source].owner
			if s.owner!=owner or s.left>base.left or s.size()!=6:return _bad("initial_stock")
			if s.source<0 and s.kind==1 and s.left==0:g.map.release_exhausted_stock(s.pos)
		elif s.has("farm_site"):
			if not g.guild_enabled() or not _keys(s,["id","pos","kind","left","owner","source","farm_site","farm_owner","produced"]) or not _index(s.farm_site,d.sites) or not _int_range(s.produced,0,MAX_TICKS*10) or s.kind!=0 or s.source!=-1 or s.left not in [0,Match.GRAND_BUNDLE]:return _bad("crop_schema")
			var f:Dictionary=d.sites[s.farm_site]
			if f.kind!="farm" or f.get("crop",-1)!=i or f.pos!=s.pos or not _int_range(s.farm_owner,0,d.count-1) or f.owner!=s.farm_owner or s.owner!=(f.owner if f.hp>0 else -1) or (f.hp<=0 and s.left!=0):return _bad("crop_provenance")
		elif s.has("woodlot_site"):
			if not g.forestry_enabled() or not _keys(s,["id","pos","kind","left","owner","source","woodlot_site","woodlot_owner","produced","generation"]) or not _index(s.woodlot_site,d.sites) or not _int_range(s.produced,0,MAX_TICKS*10) or not _int_range(s.generation,1,MAX_TICKS) or s.kind!=1 or s.source!=-1 or s.left>Match.WOODLOT_BATCH:return _bad("timber_schema")
			var f:Dictionary=d.sites[s.woodlot_site]
			if f.kind!="woodlot" or f.get("timber",-1)!=i or f.pos!=s.pos or not _int_range(s.woodlot_owner,0,d.count-1) or f.owner!=s.woodlot_owner or s.owner!=(f.owner if f.hp>0 else -1) or (f.hp<=0 and s.left!=0):return _bad("timber_provenance")
		else:return _bad("unexpected_stock")
	for i:int in d.sites.size():
		var site:Dictionary=d.sites[i]
		if site.has("crop") and d.stock[site.crop].get("farm_site",-1)!=i:return _bad("crop_reverse")
		if site.has("timber") and d.stock[site.timber].get("woodlot_site",-1)!=i:return _bad("timber_reverse")
	if d.reclaimed!=g.map.reclaimed or not d.reclaimed.keys().all(func(k):return k is Vector2i and d.reclaimed[k] is bool and d.reclaimed[k]):return _bad("reclaimed_mismatch")
	# Derive exact physical footprint union after real stock release.
	var blockers:Dictionary={}
	for s:Dictionary in d.sites:
		if s.get("hp",1.0)<=0:continue
		for c:Vector2i in g.site_footprint(s.kind,s.pos,s.legacy_pad):
			if blockers.has(c) or not g.map.can_walk(c):return _bad("invalid_occupied_footprint")
			blockers[c]=true
	if blockers!=d.blockers or not d.blockers.keys().all(func(k):return k is Vector2i and d.blockers[k] is bool and d.blockers[k]):return _bad("blockers_mismatch")
	return true

func _validate_actors(g,d:Dictionary,memberships:Dictionary)->bool:
	var groups:Array=d.groups
	var group_refs:Dictionary={}
	for cohort:Variant in groups:
		if not cohort is Dictionary or not _keys(cohort,["valid"]) or not cohort.valid is bool:return _bad("march_group")
	var dirs:Array=Match.Layout.HEX_DIRS if g.map.hex else Match.Layout.SQUARE_DIRS
	var expected_id:=1
	for id:Variant in d.people:
		if id!=expected_id or not id is int or not memberships.has(id):return _bad("actor_id_order")
		expected_id+=1
		var a:Variant=d.people[id]
		if not a is Dictionary or not _keys(a,["id","seat","kind","hp","pos","goal","path","cursor","pace","mode","cool","job","phase","work","cargo","material","attack"],["crop_origin","woodlot_origin","farm_contact","march_speed","checkpoint_march","repair_order"]):return _bad("actor_schema")
		var owner:Array=memberships[id]
		if not _int_range(a.id,1,d.next_id-1) or not _int_range(a.seat,0,d.count-1) or a.id!=id or a.seat!=owner[0] or (a.kind=="worker")!=owner[1] or not a.kind is String:return _bad("actor_owner")
		var spec:Dictionary={} if a.kind=="worker" else g.unit_spec(a.kind)
		if a.kind!="worker" and spec.is_empty():return _bad("actor_kind")
		if not _number(a.hp,0,30.0 if a.kind=="worker" else spec.hp) or not _point(g,a.pos) or not _point(g,a.goal) or not _number(a.pace,0,100) or not _number(a.cool,0,2) or not _number(a.work,0,100) or not _int_range(a.cargo,0,Match.CHARTER_CROP_BUNDLE) or not _int_range(a.material,-1,2) or not _int_range(a.job,-1,maxi(d.sites.size(),d.stock.size())-1):return _bad("actor_values")
		if not a.path is Array or a.path.size()>g.map.width*g.map.width or not _int_range(a.cursor,0,a.path.size()) or not a.path.all(func(c):return _point(g,c)):return _bad("actor_path")
		if a.path.is_empty():
			if a.goal!=a.pos:return _bad("empty_path_goal")
		else:
			if a.goal!=a.path[-1] or (a.cursor>0 and a.pos!=a.path[a.cursor-1]) or (a.cursor==0 and not (a.path[0]-a.pos) in dirs):return _bad("path_cursor")
			for i:int in range(1,a.path.size()):
				if not (a.path[i]-a.path[i-1]) in dirs:return _bad("path_adjacency")
		if a.mode not in ["idle","move","gather","build","repair","attack","house_lost_delivery"] or a.phase not in ["seek","deliver"] or (a.cargo==0)!=(a.material==-1):return _bad("actor_mode")
		if a.kind!="worker" and (a.cargo>0 or a.mode in ["gather","build","repair","house_lost_delivery"]):return _bad("troop_mode")
		if a.kind=="worker" and a.mode=="attack":return _bad("worker_attack")
		if a.mode=="gather" and not _index(a.job,d.stock):return _bad("gather_ref")
		if a.mode=="build":
			if not _index(a.job,d.sites):return _bad("build_ref")
			var s:Dictionary=d.sites[a.job]
			if s.owner!=a.seat or (a.hp>0 and d.players[a.seat].hp>0 and (s.builder!=id or s.done)):return _bad("build_owner")
		if a.mode=="house_lost_delivery" and a.cargo<=0:return _bad("lost_delivery")
		if a.has("farm_contact") and not _point(g,a.farm_contact):return _bad("farm_contact")
		if a.has("crop_origin"):
			if not _index(a.crop_origin,d.stock) or not d.stock[a.crop_origin].has("farm_site") or d.stock[a.crop_origin].farm_owner!=a.seat or a.cargo<=0 or a.material!=0:return _bad("cargo_crop")
		if a.has("woodlot_origin"):
			if not _index(a.woodlot_origin,d.stock) or not d.stock[a.woodlot_origin].has("woodlot_site") or d.stock[a.woodlot_origin].woodlot_owner!=a.seat or a.cargo<=0 or a.material!=1:return _bad("cargo_woodlot")
		if not a.attack is Dictionary:return _bad("attack_schema")
		if not a.attack.is_empty():
			var attack:Dictionary=a.attack
			if not _keys(attack,["kind","id"]):return _bad("attack_fields")
			match attack.kind:
				"unit":
					if not _int_range(attack.id,1,d.next_id-1) or not d.people.has(attack.id):return _bad("attack_unit")
				"keep":
					if not _int_range(attack.id,0,d.count-1):return _bad("attack_keep")
				"facility":
					if not _index(attack.id,d.sites):return _bad("attack_facility")
				"outpost":
					if not _index(attack.id,d.outposts):return _bad("attack_flag")
				_:return _bad("attack_kind")
		elif a.mode=="attack":return _bad("attack_missing")
		if a.has("repair_order"):
			var r:Variant=a.repair_order
			if not g.repair_enabled() or a.mode!="repair" or a.kind!="worker" or a.cargo!=0 or not r is Dictionary or not _keys(r,["kind","target","left"]) or not _int_range(r.left,1,Match.REPAIR_TICKS):return _bad("repair_schema")
			if r.kind=="keep":
				if not _int_range(r.target,0,d.count-1) or r.target!=a.seat or d.players[a.seat].hp<=0 or d.players[a.seat].hp>=Match.HOME_HP:return _bad("repair_keep")
			elif r.kind=="facility":
				if not _index(r.target,d.sites):return _bad("repair_site")
				var s:Dictionary=d.sites[r.target]
				if s.owner!=a.seat or s.kind not in ["housing","farm","market","siege_workshop","watchtower"] or not s.done or s.hp<=0 or s.hp>=g._building_spec(s.kind).hp:return _bad("repair_target")
			else:return _bad("repair_kind")
		elif a.mode=="repair":return _bad("repair_missing")
		if a.has("checkpoint_march"):
			if not _index(a.checkpoint_march,groups) or not a.has("march_speed") or not _number(a.march_speed,1,10) or a.kind=="worker":return _bad("march_ref")
			var cohort:int=a.checkpoint_march
			if group_refs.has(cohort) and group_refs[cohort]!=[a.seat,a.march_speed]:return _bad("march_members")
			group_refs[cohort]=[a.seat,a.march_speed]
			a["march"]=groups[cohort];a.erase("checkpoint_march")
		elif a.has("march_speed"):return _bad("march_speed_without_group")
	if group_refs.size()!=groups.size():return _bad("unused_cohort")
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i]
		if s.builder>=0 and (not memberships.has(s.builder) or memberships[s.builder]!=[s.owner,true]):return _bad("site_builder")
	# Live duplicate repair commitments never exist under ordinary commands.
	var reserved:Dictionary={}
	for a:Dictionary in d.people.values():
		if a.mode!="repair" or a.hp<=0 or d.players[a.seat].hp<=0:continue
		var job:Dictionary=a.repair_order
		var key:=":%d:%s:%d"%[a.seat,job.kind,job.target]
		if reserved.has(key):return _bad("duplicate_repair")
		reserved[key]=true
	return true
