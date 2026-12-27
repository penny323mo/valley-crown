extends RefCounted
## Strict route dispatcher: keep both underlying storage authorities exact.
const OLD=1
const NEW=2
const TIMBER=3
const STANCE=5
const StanceGate=preload("res://frontier_current_timber_military_stance_route_gate.gd")
const StanceModel=preload("res://frontier_current_timber_military_stance_match.gd")
const StanceAI=preload("res://frontier_current_timber_military_stance_ai.gd")
const StanceScope=preload("res://frontier_current_timber_military_stance_product_save_scope.gd")
const StanceSlot=preload("res://frontier_current_timber_military_stance_product_slot.gd")
const StanceView=preload("res://frontier_current_timber_military_stance_product_view_checkpoint.gd")
static func new_allowed(count:int,ver:int)->bool:
	return ver in [NEW,TIMBER] or (ver==STANCE and StanceGate.count_allowed(count))
static func continue_allowed(count:int,ver:int)->bool:
	return ver in [OLD,NEW,TIMBER] or (ver==STANCE and StanceGate.count_allowed(count))
static func timber_geometry_model(g)->bool:
	return g!=null and (g.get_script()==TimberModel or (g.get_script()==StanceModel and StanceGate.count_allowed(g.players.size()) and g.current_military_stance_scope()))
static func fresh_stance(count:int)->Variant:
	if not StanceGate.count_allowed(count):return null
	var g:=StanceModel.new()
	if not g.setup(count,"grand_estates_realm","stronghold","belt","plain",StanceModel.VALLEY_COMPACT_HALL_COMBAT,0,StanceModel.OPEN_MODEL_PROFILE,StanceModel.OPEN_MODEL_IDS[count]):return null
	return g if g.current_military_stance_scope() and g.roster_enabled() else null
const TimberModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const StandardModel=preload("res://frontier_v15_civic_crossroads_match.gd")
const TimberAI=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd")
const TimberScope=preload("res://frontier_v19_civic_crossroads_timber_product_save_scope.gd")
const TimberSlot=preload("res://frontier_v19_civic_crossroads_timber_product_slot.gd")
const TimberView=preload("res://frontier_v19_civic_crossroads_timber_product_view_checkpoint.gd")
const OldAI=preload("res://frontier_v15_civic_crossroads_bounded_ai.gd")
const NewAI=preload("res://frontier_v16_civic_crossroads_affordable_ai.gd")
const OldScope=preload("res://frontier_v15_civic_crossroads_product_save_scope.gd")
const NewScope=preload("res://frontier_v16_civic_crossroads_product_save_scope.gd")
const OldSlot=preload("res://frontier_v15_civic_crossroads_product_slot.gd")
const NewSlot=preload("res://frontier_v16_civic_crossroads_product_slot.gd")
const OldView=preload("res://frontier_v15_civic_crossroads_product_view_checkpoint.gd")
const NewView=preload("res://frontier_v16_civic_crossroads_product_view_checkpoint.gd")
static func version(bot)->int:
	if bot==null:return 0
	if bot.get_script()==OldAI:return OLD
	if bot.get_script()==NewAI:return NEW
	if bot.get_script()==TimberAI:return TIMBER
	if bot.get_script()==StanceAI and StanceGate.enabled():return STANCE
	return 0
static func slot(ver:int,count:int)->Variant:
	if ver==OLD:return OldSlot.new(count)
	if ver==NEW:return NewSlot.new(count)
	if ver==TIMBER:return TimberSlot.new(count)
	if ver==STANCE and StanceGate.count_allowed(count):return StanceSlot.new(count)
	return null
static func view(ver:int)->Variant:
	if ver==OLD:return OldView.new()
	if ver==NEW:return NewView.new()
	if ver==TIMBER:return TimberView.new()
	if ver==STANCE and StanceGate.enabled():return StanceView.new()
	return null
static func controller(g,bot)->bool:
	var ver:=version(bot)
	if ver==STANCE:return StanceScope.controller(g,bot)
	return OldScope.controller(g,bot) if ver==OLD else (NewScope.controller(g,bot) if ver==NEW else (TimberScope.controller(g,bot) if ver==TIMBER else false))
static func live_view(v)->bool:
	if not is_instance_valid(v):return false
	var ver:=version(v.bots)
	if ver==STANCE:return StanceScope.live_view(v)
	return OldScope.live_view(v) if ver==OLD else (NewScope.live_view(v) if ver==NEW else (TimberScope.live_view(v) if ver==TIMBER else false))
static func lineage(ver:int)->String:
	if ver==STANCE and StanceGate.enabled():return "木材前線 · 軍事指令"
	return "標準・原版" if ver==OLD else ("標準・新版" if ver==NEW else ("木材前線" if ver==TIMBER else ""))
static func envelope_version(text:String)->int:
	# Header is only a dispatch discriminator; matching strict decoder
	# remains responsible for all canonical, checksum, model/AI/fog checks.
	if text.is_empty() or text.to_utf8_buffer().size()>OldSlot.MAX_BYTES:return 0
	var j:Variant=JSON.parse_string(text)
	if not j is Dictionary:return 0
	var format:Variant=j.get("format")
	var build:Variant=j.get("build")
	if format==OldView.GUARDED_VIEW_FORMAT and build==OldView.GUARDED_VIEW_BUILD:return OLD
	if format==NewView.GUARDED_VIEW_FORMAT and build==NewView.GUARDED_VIEW_BUILD:return NEW
	if format==TimberView.GUARDED_VIEW_FORMAT and build==TimberView.GUARDED_VIEW_BUILD:return TIMBER
	if StanceGate.enabled() and format==StanceView.GUARDED_VIEW_FORMAT and build==StanceView.GUARDED_VIEW_BUILD:return STANCE
	return 0
static func inventory(count:int)->Dictionary:
	var rows:Array=[];var available:Array=[];var errors:=0
	for ver:int in ([NEW,TIMBER,STANCE,OLD] if StanceGate.count_allowed(count) else [NEW,TIMBER,OLD]):
		var raw:Dictionary=slot(ver,count).read_slot()
		var ok:bool=raw.get("ok",false)
		var text:String=raw.get("text","")
		var present:bool=ok and not text.is_empty()
		if present:available.append(ver)
		if not ok:errors+=1
		rows.append({"version":ver,"present":present,"error":not ok,"sha":text.sha256_text() if present else ""})
	return {"rows":rows,"available":available,"errors":errors}
static func continue_text(info:Dictionary)->String:
	if info.available.size()>1:return "繼續（%d）"%info.available.size()
	if info.available.size()==1:return "繼續"
	return "未能讀取" if info.errors>0 else "未有存檔"

static func map_scope(g)->bool:
	return g!=null and (g.get_script()==StandardModel or timber_geometry_model(g)) and g.roster_enabled() and g.satellite_enabled()
