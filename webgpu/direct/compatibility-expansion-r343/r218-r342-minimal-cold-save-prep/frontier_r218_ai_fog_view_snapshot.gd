extends RefCounted
## R218 checkpoint phase 3, exact native AI + view record component only.
## Existing phase1/2 source drafts must be separately mounted and qualified.
## No model/controller/view assignment, save slot, title action or Web output.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Phase2=preload("res://frontier_r218_actor_site_snapshot.gd")
const Growth=preload("res://frontier_r135_parallel_growth.gd")
const FORMAT="vc-r218-private-ai-fog-view-component/1"
const WIRE_BUILD="2a5a53102875f5cce772064f659434f990fe7c21ace51379b5bae7d9da8c72cd"
const MODEL_ID="v218_parallel_fronts_equal_service_model_v1"
const MAP_ID="v218_parallel_fronts_equal_service_geometry_v1"
const PHASE2_BUILD="fa4dc5f8edf2090e563ec166b2048c7a3849ab2ff037c3627c1bb5509a37075f"
const WIDTH:=337
const FOG_SIZE:=113569
const MAX_NODES:=350000
const MAX_DEPTH:=24
const MAX_TEXT:=16*1024*1024
const MAX_TRACE_ROWS:=24000
# Every current exact native six AI field is deliberately listed. Match
# state is linked through phase2, the growth object is flattened separately.
const AI_FIELDS=["human_seat","next_tick","plans","campaigns","supply","budget","committed","observed_orders","campaign_orders","civic_orders","siege_proofs","military_receipts","market_receipts","civic_receipts","recovery_orders","recovery_paid","fortification_orders","fortification_paid","counter_siege_orders","counter_moves","counter_active","counter_visited","storehouse_orders","storehouse_paid","storehouse_next_probe","storehouse_fallback_probes","_unified_economy_active","_unified_ordinary_resume","doctrine_orders","doctrine_paid","doctrine_observed","doctrine_pending","doctrine_next_probe","_doctrine_economy_active","_doctrine_ordinary_resume","sequential_probes","_sequential_scope","satellite_expeditions","satellite_next_probe","satellite_orders","satellite_receipts","retained_guards","guard_events","second_haul_events","affordable_reinforcement_receipts","home_recall_receipts","secure_composition_receipts","r165_plan","r165_next","r165_decision_seat","r165_ordinary_seen","r165_candidate","r165_orders","r165_reason_counts","r165_latest","r165_gate_counts","r165_gate_latest","r186_forestry_due","r186_forestry_cursor","r186_forestry_reasons","r186_forestry_latest","r186_forestry_orders"]
const TRACE_FIELDS=["observed_orders","campaign_orders","civic_orders","siege_proofs","military_receipts","market_receipts","civic_receipts","recovery_orders","recovery_paid","fortification_orders","fortification_paid","counter_siege_orders","counter_moves","storehouse_orders","storehouse_paid","storehouse_fallback_probes","doctrine_orders","doctrine_paid","doctrine_observed","sequential_probes","satellite_orders","satellite_receipts","guard_events","second_haul_events","affordable_reinforcement_receipts","home_recall_receipts","secure_composition_receipts","r165_orders","r186_forestry_orders"]
const SEAT_FIELDS=["budget","counter_visited","storehouse_next_probe","doctrine_pending","doctrine_next_probe","satellite_expeditions","satellite_next_probe","retained_guards","r165_plan","r165_next","r165_reason_counts","r165_latest","r165_gate_counts","r165_gate_latest","r186_forestry_due","r186_forestry_cursor","r186_forestry_reasons","r186_forestry_latest"]
const VIEW_FIELDS=["focus","zoom","camera_offset","remainder","flags","stocks","sites","keeps","towers","selected","selected_group","selected_facility","selected_resource","deck_category","grid_want_open","high_quality"]
const TYPED_ARRAYS=[TYPE_BOOL,TYPE_INT,TYPE_FLOAT,TYPE_STRING,TYPE_STRING_NAME,TYPE_VECTOR2I,TYPE_VECTOR2,TYPE_VECTOR3,TYPE_DICTIONARY,TYPE_ARRAY]
var error:=""
var nodes:=0
func _fail(why:String)->Dictionary:return {"ok":false,"reason":why,"durable_save_qualified":false,"full_restore_qualified":false}
func _bad(why:String)->Variant:
	if error.is_empty():error=why
	return null
func _keys(d:Variant,k:Array)->bool:return d is Dictionary and d.size()==k.size() and k.all(func(x):return d.has(x))
func _int(x:Variant,lo:int,hi:int)->bool:return x is int and x>=lo and x<=hi
func _num(x:Variant,lo:float,hi:float)->bool:return (x is int or x is float) and is_finite(float(x)) and x>=lo and x<=hi
func _intstr(x:Variant)->bool:return x is String and x.length()<=18 and x.is_valid_int() and str(int(x))==x
func _hex(x:Variant,n:int)->bool:
	if not x is String or x.length()!=n:return false
	for i:int in n:
		var c:int=x.unicode_at(i)
		if not ((c>=48 and c<=57) or (c>=97 and c<=102)):return false
	return true
func _bits(x:float)->String:
	var b:=PackedByteArray();b.resize(8);b.encode_double(0,x);return b.hex_encode()
func _float(x:Variant)->Variant:
	if not _hex(x,16):return _bad("float_bits")
	var b:PackedByteArray=x.hex_decode();var n:float=b.decode_double(0)
	if not is_finite(n) or _bits(n)!=x:return _bad("nonfinite_bits")
	return n
func _budget(depth:int)->bool:
	nodes+=1
	return nodes<=MAX_NODES and depth<=MAX_DEPTH
# Independent bounded tags preserve exact built-in Array typing and key
# types, not arbitrary Object/class scripts. Dictionary order preserved.
func _pack(v:Variant,depth:int=0)->Variant:
	if not _budget(depth):return _bad("pack_limits")
	match typeof(v):
		TYPE_NIL:return ["z"]
		TYPE_BOOL:return ["b",v]
		TYPE_INT:return ["i",str(v)] if _intstr(str(v)) else _bad("int_range")
		TYPE_FLOAT:return ["f",_bits(v)] if is_finite(v) else _bad("nonfinite")
		TYPE_STRING,TYPE_STRING_NAME:
			return ["n" if v is StringName else "s",str(v)] if str(v).to_utf8_buffer().size()<=1024 else _bad("string_limit")
		TYPE_VECTOR2I:return ["vi",str(v.x),str(v.y)]
		TYPE_VECTOR2:
			return ["v2",_bits(v.x),_bits(v.y)] if v.is_finite() else _bad("vector2_nonfinite")
		TYPE_VECTOR3:
			return ["v3",_bits(v.x),_bits(v.y),_bits(v.z)] if v.is_finite() else _bad("vector3_nonfinite")
		TYPE_ARRAY:
			var tag:int=v.get_typed_builtin() if v.is_typed() else 0
			if tag!=0 and (tag not in TYPED_ARRAYS or v.get_typed_script()!=null or not v.get_typed_class_name().is_empty()):return _bad("array_type_not_supported")
			var rows:Array=[]
			for x:Variant in v:
				rows.append(_pack(x,depth+1))
				if not error.is_empty():return null
			return ["a",str(tag),rows]
		TYPE_DICTIONARY:
			# Godot typed Dictionary is not silently generalized. Existing
			# decision tables are ordinary native Dictionaries.
			if v.is_typed():return _bad("typed_dictionary_not_supported")
			var rows:Array=[]
			for k:Variant in v:
				if not (k is String or k is StringName or k is int or k is Vector2i):return _bad("dict_key_type")
				rows.append([_pack(k,depth+1),_pack(v[k],depth+1)])
				if not error.is_empty():return null
			return ["d",rows]
	return _bad("unsupported_variant_"+type_string(typeof(v)))
func _unpack(v:Variant,depth:int=0)->Variant:
	if not _budget(depth) or not v is Array or v.is_empty() or not v[0] is String:return _bad("unpack_shape")
	match v[0]:
		"z":return null if v.size()==1 else _bad("nil_shape")
		"b":return v[1] if v.size()==2 and v[1] is bool else _bad("bool_shape")
		"i":return int(v[1]) if v.size()==2 and _intstr(v[1]) else _bad("int_shape")
		"f":return _float(v[1]) if v.size()==2 else _bad("float_shape")
		"n","s":
			if v.size()!=2 or not v[1] is String or v[1].to_utf8_buffer().size()>1024:return _bad("string_shape")
			return StringName(v[1]) if v[0]=="n" else v[1]
		"vi":
			if v.size()!=3 or not _intstr(v[1]) or not _intstr(v[2]) or absi(int(v[1]))>100000 or absi(int(v[2]))>100000:return _bad("vector2i_shape")
			return Vector2i(int(v[1]),int(v[2]))
		"v2","v3":
			if v.size()!=(3 if v[0]=="v2" else 4):return _bad("vector_shape")
			var parts:Array=[]
			for i:int in range(1,v.size()):
				parts.append(_float(v[i]))
				if not error.is_empty():return null
			return Vector2(parts[0],parts[1]) if v[0]=="v2" else Vector3(parts[0],parts[1],parts[2])
		"a":
			if v.size()!=3 or not _intstr(v[1]) or not v[2] is Array:return _bad("array_shape")
			var tag:int=int(v[1]);var out:Array=[]
			if tag!=0 and tag not in TYPED_ARRAYS:return _bad("array_tag")
			for x:Variant in v[2]:
				var y:Variant=_unpack(x,depth+1)
				if not error.is_empty():return null
				if tag!=0 and typeof(y)!=tag:return _bad("array_value_type")
				out.append(y)
			return Array(out,tag,&"",null) if tag!=0 else out
		"d":
			if v.size()!=2 or not v[1] is Array:return _bad("dict_shape")
			var out:Dictionary={}
			for row:Variant in v[1]:
				if not row is Array or row.size()!=2:return _bad("dict_pair")
				var k:Variant=_unpack(row[0],depth+1)
				if not error.is_empty() or not (k is String or k is StringName or k is int or k is Vector2i) or out.has(k):return _bad("dict_key_or_duplicate")
				out[k]=_unpack(row[1],depth+1)
				if not error.is_empty():return null
			return out
	return _bad("unknown_tag")
func _safe_json(s:String,limit:int)->bool:
	if s.is_empty() or s.length()>MAX_TEXT or s.to_utf8_buffer().size()>MAX_TEXT:return false
	var depth:=0;var quoted:=false;var escaped:=false
	for i:int in s.length():
		var c:int=s.unicode_at(i)
		if quoted:
			if escaped:escaped=false
			elif c==92:escaped=true
			elif c==34:quoted=false
		elif c==34:quoted=true
		elif c==91 or c==123:
			depth+=1
			if depth>limit:return false
		elif c==93 or c==125:
			depth-=1
			if depth<0:return false
	return depth==0 and not quoted and not escaped
func _pack_text(d:Dictionary)->Dictionary:
	error="";nodes=0
	var packed:Variant=_pack(d)
	if not error.is_empty():return _fail(error)
	var text:=JSON.stringify(packed)
	return {"ok":true,"text":text} if _safe_json(text,MAX_DEPTH*3) else _fail("packed_limit")
func _unpack_text(text:String)->Dictionary:
	if not _safe_json(text,MAX_DEPTH*3):return _fail("typed_json_limit")
	var p:=JSON.new()
	if p.parse(text)!=OK or JSON.stringify(p.data)!=text:return _fail("typed_json_canonical")
	error="";nodes=0
	var d:Variant=_unpack(p.data)
	if not error.is_empty() or not d is Dictionary:return _fail("decode_"+error)
	var re:Dictionary=_pack_text(d)
	if not re.ok or re.text!=text:return _fail("typed_reencode")
	return {"ok":true,"data":d}
func _stable(v)->bool:
	return Scope.active_view(v) and v.sim.r218_identity() and v.session_seed==6 and v.match_paused and v.enable_bots and v.debrief==null and not v.orientation_suspended and not v.save_busy and not v.pocket_busy and not v._pocket_restoring and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and not v.depot_abandon_confirm and v.touch.positions.is_empty() and not v.expanded_map_open() and not v.match_menu_open() and v.practice_guide==null and is_instance_valid(v.pause_ui) and (not is_instance_valid(v.pause_ui.confirmation) or not v.pause_ui.confirmation.is_visible_in_tree()) and v.camera.projection==Camera3D.PROJECTION_ORTHOGONAL and (v.camera.position-v.focus).is_equal_approx(v.match_camera_offset) and v.r272_hold_model==0 and (not OS.has_feature("web") or v.r272_web_route_gate_valid(false))
func _ai_capture(bot)->Dictionary:
	if bot.parallel_growth==null or bot.parallel_growth.get_script()!=Growth:return _fail("exact_growth_object")
	var out:Dictionary={}
	for name:String in AI_FIELDS:out[name]=bot.get(name)
	out["growth"]={"due":bot.parallel_growth.due,"plot_cursor":bot.parallel_growth.plot_cursor,"receipts":bot.parallel_growth.receipts}
	return {"ok":true,"data":out}
func _view_capture(v)->Dictionary:
	var towers:Array=v.enemy_tower_memory.keys();towers.sort()
	return {"focus":Vector2(v.focus.x,v.focus.z),"zoom":v.camera.size,"camera_offset":v.match_camera_offset,"remainder":v.clock_remainder,"flags":v.seen_flags,"stocks":v.seen_stocks,"sites":v.seen_sites,"keeps":v.seen_keeps,"towers":towers,"selected":v.selected,"selected_group":v.selected_group,"selected_facility":v.selected_facility,"selected_resource":v.selected_resource,"deck_category":v.deck_category,"grid_want_open":v.compact_grid_want_open,"high_quality":v.realm_high_quality}
func _ref(d:Dictionary,id:Variant,seat:int,worker:bool)->bool:
	return id is int and d.people.has(id) and d.people[id].seat==seat and (d.people[id].kind=="worker")==worker
func _point(m,p:Variant)->bool:return p is Vector2i and m.distance(p)<m.radius
func _seat_dict(x:Variant)->bool:return x is Dictionary and x.size()<=5 and x.keys().all(func(k):return _int(k,1,5))
func _trip(x:Variant)->bool:return x is Array and x.size()==3 and x.all(func(v):return _int(v,0,1000000000))
func _timers(x:Variant,tick:int,slack:int)->bool:return _seat_dict(x) and x.values().all(func(t):return _int(t,0,tick+slack))
func _blocked(x:Variant,tick:int,max_id:int)->bool:
	return x is Dictionary and x.size()<=max_id+1 and x.keys().all(func(k):return _int(k,0,max_id) and _int(x[k],0,tick+Scope.AI.SCOUT_MEMORY_TICKS))
func _trace(x:Variant,tick:int,cap:int=MAX_TRACE_ROWS)->bool:
	if not x is Array or x.size()>cap:return false
	var last:=0
	for row:Variant in x:
		var t:Variant=null;var seat:Variant=null
		if row is Dictionary:t=row.get("tick");seat=row.get("seat")
		elif row is Array and row.size()>=2:t=row[0];seat=row[1]
		if not _int(t,last,tick) or not _int(seat,1,5):return false
		last=t
	return true
func _validate_ai(a:Dictionary,d:Dictionary,reference)->bool:
	if not _keys(a,AI_FIELDS+["growth"]) or not _int(a.human_seat,0,0) or not _int(a._sequential_scope,-1,-1) or not _int(a.r165_decision_seat,-1,-1) or a._unified_economy_active!=false or a._unified_ordinary_resume!=false or a._doctrine_economy_active!=false or a._doctrine_ordinary_resume!=false or not a.committed is Dictionary or not a.committed.is_empty() or not a.r165_ordinary_seen is bool or not a.r165_candidate is Dictionary:return false
	var tick:int=d.ticks;var m=reference.map
	if not _int(a.next_tick,tick+1,tick+Scope.AI.DECISION_TICKS):return false
	if not a.plans is Array or a.plans.size()!=6 or not a.campaigns is Array or a.campaigns.size()!=6 or not a.supply is Array or a.supply.size()!=6:return false
	# Exact seed6 tie values drawn by actual native controller constructor.
	# Only detached initial reference, no saved game/controller assignment.
	var initial=Scope.AI.new(reference,0,6)
	for seat:int in 6:
		var p:Variant=a.plans[seat];var c:Variant=a.campaigns[seat];var s:Variant=a.supply[seat]
		if not _keys(p,["target","blocked","tie","cavalry_commission_until"]) or not _int(p.target,-1,6) or not _blocked(p.blocked,tick,6) or not _int(p.tie,0,499) or p.tie!=initial.plans[seat].tie or not _int(p.cavalry_commission_until,-1,tick+Scope.AI.CAVALRY_COMMISSION_TICKS):return false
		if not _keys(c,["phase","sector","flag","cleared","blocked_sector","blocked_flag"]) or c.phase not in ["muster","expansion","assault"] or not _int(c.sector,-1,5) or not _int(c.flag,-1,6) or not _blocked(c.blocked_sector,tick,5) or not _blocked(c.blocked_flag,tick,6) or not c.cleared is Dictionary or not c.cleared.keys().all(func(k):return _int(k,0,5) and c.cleared[k] is bool and d.players[k].team!=d.players[seat].team):return false
		if not _keys(s,["flag","guard","reported"]) or not _int(s.flag,-1,6) or not (s.guard==-1 or _ref(d,s.guard,seat,false)) or not s.reported is bool:return false
	for name:String in SEAT_FIELDS:
		if not _seat_dict(a[name]):return false
	if not a.budget.values().all(func(v):return _trip(v)) or not a.counter_visited.values().all(func(v):return v is bool):return false
	for name:String in ["storehouse_next_probe","doctrine_next_probe","satellite_next_probe","r165_next","r186_forestry_due"]:
		if not _timers(a[name],tick,1000):return false
	if not a.r186_forestry_cursor.values().all(func(v):return _int(v,0,FOG_SIZE)):return false
	if not a.counter_active is Dictionary or a.counter_active.size()>d.people.size():return false
	for id:Variant in a.counter_active:
		var r:Variant=a.counter_active[id]
		if not id is int or not d.people.has(id) or d.people[id].kind!="siege_crew" or d.people[id].seat==0 or not _keys(r,["mode","site","goal"]) or r.mode not in ["move","attack"] or not _int(r.site,0,d.sites.size()-1) or not _point(m,r.goal):return false
	for seat:int in a.satellite_expeditions:
		var r:Variant=a.satellite_expeditions[seat]
		if not _keys(r,["worker","flag","phase","goal","node","started"]) or not _ref(d,r.worker,seat,true) or not _int(r.flag,0,6) or r.phase not in ["approach","survey","gather"] or not _point(m,r.goal) or not _int(r.started,0,tick) or not a.satellite_next_probe.has(seat) or not _int(r.node,-1,108):return false
		if r.node>=0 and (r.node<60 or d.stock[r.node].source!=r.flag):return false
		if r.phase=="gather" and r.node<0:return false
	for seat:int in a.retained_guards:
		var r:Variant=a.retained_guards[seat]
		if not _keys(r,["flag","worker","guard","started"]) or not _int(r.flag,0,6) or not _ref(d,r.worker,seat,true) or not _ref(d,r.guard,seat,false) or not _int(r.started,0,tick):return false
		if a.satellite_expeditions.has(seat):
			var ex:Dictionary=a.satellite_expeditions[seat]
			if ex.worker!=r.worker or ex.flag!=r.flag or r.started<ex.started:return false
	for seat:int in a.doctrine_pending:
		var r:Variant=a.doctrine_pending[seat]
		if not r is Dictionary or r.get("kind")!="research" or r.get("seat")!=seat or not _int(r.get("tick"),0,tick) or not _int(r.get("site"),0,d.sites.size()-1) or d.sites[r.site].owner!=seat or d.sites[r.site].kind!="market" or r.get("choice") not in ["economy","military"] or not _int(r.get("ready"),r.tick,tick+Scope.Model.CHARTER_TICKS):return false
	for seat:int in a.r165_plan:
		var r:Variant=a.r165_plan[seat]
		if not r is Dictionary or not ["started","until","paused","pause_count","resume_count"].all(func(k):return r.has(k)) or not r.keys().all(func(k):return k in ["started","until","paused","pause_count","resume_count","pause_reason","last_pause_tick","last_resume_tick"]) or not _int(r.started,0,tick) or not _int(r.until,0,tick+Scope.AI.R165_WINDOW_TICKS) or r.until!=r.started+Scope.AI.R165_WINDOW_TICKS or not r.paused is bool or not _int(r.pause_count,0,Scope.AI.R165_WINDOW_TICKS) or not _int(r.resume_count,0,r.pause_count):return false
		if r.has("last_pause_tick") and not _int(r.last_pause_tick,r.started,tick):return false
		if r.has("last_resume_tick") and not _int(r.last_resume_tick,r.started,tick):return false
		if r.has("pause_reason") and not r.pause_reason is String:return false
	var growth:Variant=a.growth
	if not _keys(growth,["due","plot_cursor","receipts"]) or not _timers(growth.due,tick,Growth.PLOT_COOLDOWN) or not _seat_dict(growth.plot_cursor) or not growth.plot_cursor.values().all(func(v):return _int(v,0,Growth.R135_AXIAL_HOUSE_OFFSETS.size()-1)) or not _trace(growth.receipts,tick,256):return false
	for name:String in TRACE_FIELDS:
		if not _trace(a[name],tick,512 if name=="observed_orders" else MAX_TRACE_ROWS):return false
	# Outstanding decisions retain their actual historical matching source
	# evidence. Do not derive an order from a guessed prior reservation.
	for seat:int in a.satellite_expeditions:
		var ex:Dictionary=a.satellite_expeditions[seat]
		var matching:Array=a.satellite_orders.filter(func(row):return row is Dictionary and row.get("seat")==seat and row.get("worker")==ex.worker and row.get("flag")==ex.flag and row.get("tick",-1)>=ex.started)
		if not matching.any(func(row):return row.get("kind")=="depart" and row.get("tick")==ex.started):return false
		if ex.node>=0 and not matching.any(func(row):return row.get("kind")=="gather" and row.get("node")==ex.node):return false
	for seat:int in a.retained_guards:
		var guard:Dictionary=a.retained_guards[seat]
		if not a.guard_events.any(func(row):return row is Dictionary and row.get("kind")=="retain" and row.get("seat")==seat and row.get("flag")==guard.flag and row.get("worker")==guard.worker and row.get("guard")==guard.guard and row.get("tick")==guard.started):return false
		if not a.satellite_expeditions.has(seat):
			var delivered:bool=a.satellite_receipts.any(func(row):return row is Dictionary and row.get("seat")==seat and row.get("worker")==guard.worker and row.get("tick",-1)>=guard.started and _int(row.get("node"),60,108) and d.stock[row.node].source==guard.flag and a.satellite_next_probe.get(seat,-1)==row.tick+Scope.AI.PROBE_INTERVAL)
			if not delivered:return false
	for seat:int in a.doctrine_pending:
		if not a.doctrine_pending[seat] in a.doctrine_paid:return false
	# Preserve full actual tapes, including renewal/departure/retention
	# callback evidence. No guessed missing rows or historical truncation.
	return true

func _native_current(d:Dictionary,reference)->PackedByteArray:
	# Reproduce actual native refresh_sight union only from independently
	# validated phase2 records, not hidden browser values or old fog masks.
	var m=reference.map;var out:=PackedByteArray();out.resize(FOG_SIZE);out.fill(0)
	for p:Dictionary in d.players:
		if p.hp<=0. or p.team!=d.players[0].team:continue
		for c:Vector2i in m.district_cells[p.seat]:out[m.index(c)]=255
		for c:Vector2i in m.area(p.entry,10):
			if m.distance(c)<m.radius:out[m.index(c)]=255
	for a:Dictionary in d.people.values():
		if a.hp<=0. or d.players[a.seat].hp<=0. or d.players[a.seat].team!=d.players[0].team:continue
		for c:Vector2i in m.area(a.pos,8):
			if m.distance(c)<m.radius:out[m.index(c)]=255
	for s:Dictionary in d.sites:
		if s.kind!="watchtower" or not s.done or s.hp<=0. or d.players[s.owner].hp<=0. or d.players[s.owner].team!=d.players[0].team:continue
		for c:Vector2i in m.area(s.pos,Scope.Model.WATCHTOWER_SIGHT):
			if m.distance(c)<m.radius:out[m.index(c)]=255
	# Actual R46 inherits V15.refresh_sight: a live allied outer flag
	# contributes radius 4. Use only validated captured records, NOT
	# reference (which is a fresh tick-zero geometry model).
	if reference.satellite_enabled() and d.players[0].hp>0.:
		for i:int in range(1,d.outposts.size()):
			var f:Dictionary=d.outposts[i];var owner:int=f.owner
			if owner<0 or owner>=d.players.size() or f.hp<=0. or d.players[owner].hp<=0. or d.players[owner].team!=d.players[0].team:continue
			for c:Vector2i in m.area(f.pos,Scope.Model.FLAG_LOCAL_SIGHT):
				if m.distance(c)<m.radius:out[m.index(c)]=255
	return out
func _seen(m,bytes:PackedByteArray,p:Vector2i)->bool:return _point(m,p) and bytes[m.index(p)]>0
func _allied(d:Dictionary,seat:int)->bool:return d.players[seat].team==d.players[0].team
func _center_role(s:Dictionary)->bool:return s.kind in ["watchtower","woodlot","storehouse"]
func _site_current(d:Dictionary,reference,s:Dictionary,now:PackedByteArray)->bool:
	var m=reference.map
	return reference.site_footprint(s.kind,s.pos,s.legacy_pad).all(func(c):return _seen(m,now,c)) if _center_role(s) and not _allied(d,s.owner) else _seen(m,now,s.pos)
func _site_authority(d:Dictionary,s:Dictionary,visible:bool)->bool:
	return visible if s.kind=="woodlot" else (_allied(d,s.owner) or visible)
func _site_gone(d:Dictionary,s:Dictionary,visible:bool,reference)->bool:
	return (s.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] or reference._combat_hall(s.kind)) and s.get("hp",0.)<=0. and (visible or ((s.kind in ["watchtower","storehouse"] or reference._combat_hall(s.kind)) and _allied(d,s.owner)))
func _validate_view(v:Dictionary,d:Dictionary,reference,current:PackedByteArray,explored:PackedByteArray)->bool:
	if not _keys(v,VIEW_FIELDS) or current.size()!=FOG_SIZE or explored.size()!=FOG_SIZE:return false
	if not v.focus is Vector2 or not v.focus.is_finite() or absf(v.focus.x)>168.*.85 or absf(v.focus.y)>168.*.85 or not _num(v.zoom,12.,145.) or not v.camera_offset is Vector3 or not v.camera_offset.is_finite() or v.camera_offset.length()<10. or v.camera_offset.length()>150. or not _num(v.remainder,0.,Scope.Model.DT) or v.remainder>=Scope.Model.DT:return false
	var m=reference.map
	var approach:Vector2=m.world_position(d.players[0].entry-d.players[0].keep,.85)
	var forward:=Vector3(approach.x,0.,approach.y).normalized()
	var exact_offset:Vector3=forward.rotated(Vector3.UP,PI/4.)*37.+Vector3.UP*37.
	if not v.camera_offset.is_equal_approx(exact_offset):return false
	var expected:=_native_current(d,reference)
	if expected!=current:return false
	for i:int in FOG_SIZE:
		var inside:bool=m.distance(m.decode(i))<m.radius
		if explored[i] not in [0,128] or (not inside and explored[i]!=0) or (current[i]>0 and explored[i]!=128):return false
	for name:String in ["flags","stocks","sites","keeps"]:
		if not v[name] is Dictionary:return false
	for id:Variant in v.flags:
		if not _int(id,0,6) or not _int(v.flags[id],-1,5):return false
		var f:Dictionary=d.outposts[id]
		if not _seen(m,explored,f.pos) or (_seen(m,current,f.pos) and v.flags[id]!=f.owner):return false
	for id:Variant in v.stocks:
		# Only original home stock has a remembered count. Neutral and paid
		# managed crops/woodlot are native current-only render state.
		if not _int(id,0,59) or not _int(v.stocks[id],0,1000000):return false
		var s:Dictionary=d.stock[id];var ordinal:int=d.players[s.owner].stocks.find(id)
		if s.source>=0 or ordinal<0 or v.stocks[id]<s.left or v.stocks[id]>m.seats[s.owner].resources[ordinal].amount:return false
		if s.owner!=0 and not _seen(m,explored,s.pos):return false
		if (s.owner==0 or _seen(m,current,s.pos)) and v.stocks[id]!=s.left:return false
	for id:Variant in v.keeps:
		if not _int(id,0,5) or not v.keeps[id] is bool:return false
		var p:Dictionary=d.players[id]
		if not _allied(d,id) and not _seen(m,explored,p.keep):return false
		if (_allied(d,id) or _seen(m,current,p.keep)) and v.keeps[id]!=(p.hp>0.):return false
	for id:Variant in v.sites:
		if not _int(id,0,d.sites.size()-1) or not v.sites[id] is bool:return false
		var s:Dictionary=d.sites[id];var allied:bool=_allied(d,s.owner);var visible:bool=_site_current(d,reference,s,current)
		if (not allied or s.kind=="woodlot") and not _seen(m,explored,s.pos):return false
		if s.kind=="storehouse" and not allied and not reference.site_footprint(s.kind,s.pos,s.legacy_pad).all(func(c):return _seen(m,explored,c)):return false
		if _site_authority(d,s,visible) and (_site_gone(d,s,visible,reference) or v.sites[id]!=s.done):return false
	if not v.towers is Array:return false
	var last:=-1
	for id:Variant in v.towers:
		if not _int(id,last+1,d.sites.size()-1):return false
		last=id;var s:Dictionary=d.sites[id]
		if not _center_role(s) or _allied(d,s.owner) or not _seen(m,explored,s.pos) or (_site_current(d,reference,s,current) and s.hp<=0.):return false
	# Require all current native memories, never add a missing entry during
	# decode. Historical explored sites are retained only as known values.
	for i:int in 7:
		if _seen(m,current,d.outposts[i].pos) and not v.flags.has(i):return false
	for i:int in 60:
		var s:Dictionary=d.stock[i]
		if (s.owner==0 or _seen(m,current,s.pos)) and not v.stocks.has(i):return false
	for p:Dictionary in d.players:
		if (_allied(d,p.seat) or _seen(m,current,p.keep)) and not v.keeps.has(p.seat):return false
	for i:int in d.sites.size():
		var s:Dictionary=d.sites[i];var visible:bool=_site_current(d,reference,s,current)
		if _site_authority(d,s,visible) and not _site_gone(d,s,visible,reference) and not v.sites.has(i):return false
		if _center_role(s) and not _allied(d,s.owner) and (v.sites.has(i) or (s.hp>0. and _seen(m,current,s.pos))) and not i in v.towers:return false
	# Preserve actual stable native selection/deck state only; no fabricated
	# current selection or target. Invalid/stale selection fails closed.
	if not _int(v.selected,-1,d.next_id-1) or not v.selected_group is Array or v.selected_group.size()>d.people.size() or not _int(v.selected_facility,-1,d.sites.size()-1) or not _int(v.selected_resource,-1,d.stock.size()-1):return false
	if v.deck_category not in ["build","train","economy"] or not v.grid_want_open is bool or not v.high_quality is bool:return false
	var picked:Array=v.selected_group if not v.selected_group.is_empty() else ([v.selected] if v.selected>=0 else [])
	if not v.selected_group.is_empty() and v.selected!=v.selected_group[0]:return false
	var seen:Dictionary={}
	for id:Variant in picked:
		if not id is int or seen.has(id) or not d.people.has(id):return false
		var a:Dictionary=d.people[id]
		if a.seat!=0 or a.hp<=0. or not _seen(m,current,a.pos):return false
		seen[id]=true
	if v.selected_facility>=0:
		var s:Dictionary=d.sites[v.selected_facility]
		if not picked.is_empty() or not _allied(d,s.owner) or s.hp<=0. or not reference.site_footprint(s.kind,s.pos,s.legacy_pad).all(func(c):return _seen(m,current,c)):return false
	if v.selected_resource>=0:
		var s:Dictionary=d.stock[v.selected_resource]
		if not _seen(m,current,s.pos):return false
	return true
func encode_component(v)->Dictionary:
	if not _stable(v):return _fail("stable_paused_exact_six_view")
	var model:Dictionary=Phase2.new().encode_component(v.sim)
	if not model.ok:return _fail("phase2_"+model.reason)
	var ai:Dictionary=_ai_capture(v.bots)
	if not ai.ok:return ai
	var records:Dictionary=_pack_text({"ai":ai.data,"view":_view_capture(v)})
	if not records.ok:return records
	if v.sight_now.size()!=FOG_SIZE or v.sight_then.size()!=FOG_SIZE:return _fail("live_fog_size")
	var body:=JSON.stringify({"phase2":model.text,"records":records.text,"current":v.sight_now.hex_encode(),"explored":v.sight_then.hex_encode()})
	var text:=JSON.stringify({"format":FORMAT,"build":WIRE_BUILD,"model":MODEL_ID,"geometry":MAP_ID,"phase2_build":PHASE2_BUILD,"body":body,"sha256":body.sha256_text()})
	if not _safe_json(text,4):return _fail("component_limits")
	var proof:Dictionary=decode_component(text)
	if not proof.ok:return _fail("live_roundtrip_"+proof.reason)
	if not _stable(v) or v.sim.ticks!=proof.model_records.ticks:return _fail("live_route_changed")
	var again:Dictionary=_ai_capture(v.bots)
	if not again.ok:return again
	var packed:Dictionary=_pack_text({"ai":again.data,"view":_view_capture(v)})
	if not packed.ok or packed.text!=records.text or v.sight_now!=proof.current or v.sight_then!=proof.explored:return _fail("live_view_changed")
	return {"ok":true,"text":text,"tick":v.sim.ticks,"component_only":true,"durable_save_qualified":false,"full_restore_qualified":false}
func decode_component(text:String)->Dictionary:
	if not _safe_json(text,4):return _fail("envelope_limits")
	var p:=JSON.new()
	if p.parse(text)!=OK or JSON.stringify(p.data)!=text:return _fail("envelope_canonical")
	var env:Variant=p.data
	if not _keys(env,["format","build","model","geometry","phase2_build","body","sha256"]) or env.format!=FORMAT or env.build!=WIRE_BUILD or env.model!=MODEL_ID or env.geometry!=MAP_ID or env.phase2_build!=PHASE2_BUILD or not env.body is String or not _hex(env.sha256,64) or env.body.sha256_text()!=env.sha256 or not _safe_json(env.body,4):return _fail("envelope_identity")
	if p.parse(env.body)!=OK or JSON.stringify(p.data)!=env.body:return _fail("body_canonical")
	var body:Variant=p.data
	if not _keys(body,["phase2","records","current","explored"]) or not body.phase2 is String or not body.records is String or not _hex(body.current,FOG_SIZE*2) or not _hex(body.explored,FOG_SIZE*2):return _fail("body_schema")
	var current:PackedByteArray=body.current.hex_decode();var explored:PackedByteArray=body.explored.hex_decode()
	if current.hex_encode()!=body.current or explored.hex_encode()!=body.explored:return _fail("fog_hex")
	var phase=Phase2.new();var model:Dictionary=phase.decode_component(body.phase2)
	if not model.ok:return _fail("phase2_"+model.reason)
	var records:Dictionary=_unpack_text(body.records)
	if not records.ok:return records
	if not _keys(records.data,["ai","view"]) or not records.data.ai is Dictionary or not records.data.view is Dictionary:return _fail("typed_record_shape")
	var reference=phase._new_reference()
	if reference==null:return _fail("exact_reference_geometry")
	if not _validate_ai(records.data.ai,model.records,reference):return _fail("ai_native_validation")
	if not _validate_view(records.data.view,model.records,reference,current,explored):return _fail("view_native_validation")
	# Internal records only. No game state assigned, no render exposure.
	return {"ok":true,"model_records":model.records,"ai_records":records.data.ai,"view_records":records.data.view,"current":current,"explored":explored,"component_only":true,"durable_save_qualified":false,"full_restore_qualified":false}
