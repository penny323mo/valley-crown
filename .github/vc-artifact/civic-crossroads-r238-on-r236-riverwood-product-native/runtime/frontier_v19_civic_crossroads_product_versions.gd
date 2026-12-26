extends RefCounted
## Strict route dispatcher: keep both underlying storage authorities exact.
const OLD=1
const NEW=2
const TIMBER=3
const RIVERWOOD=4
const RiverwoodModel=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const RiverwoodAI=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
const RiverwoodScope=preload("res://frontier_v23_crossroads_riverwood_product_save_scope.gd")
const RiverwoodSlot=preload("res://frontier_v23_crossroads_riverwood_product_slot.gd")
const RiverwoodView=preload("res://frontier_v23_crossroads_riverwood_product_view_checkpoint.gd")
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
	if bot.get_script()==RiverwoodAI:return RIVERWOOD
	return 0
static func slot(ver:int,count:int)->Variant:
	if ver==OLD:return OldSlot.new(count)
	if ver==NEW:return NewSlot.new(count)
	if ver==TIMBER:return TimberSlot.new(count)
	if ver==RIVERWOOD and count==4:return RiverwoodSlot.new(count)
	return null
static func view(ver:int)->Variant:
	if ver==OLD:return OldView.new()
	if ver==NEW:return NewView.new()
	if ver==TIMBER:return TimberView.new()
	if ver==RIVERWOOD:return RiverwoodView.new()
	return null
static func controller(g,bot)->bool:
	var ver:=version(bot)
	if ver==RIVERWOOD:return RiverwoodScope.controller(g,bot)
	return OldScope.controller(g,bot) if ver==OLD else (NewScope.controller(g,bot) if ver==NEW else (TimberScope.controller(g,bot) if ver==TIMBER else false))
static func live_view(v)->bool:
	if not is_instance_valid(v):return false
	var ver:=version(v.bots)
	if ver==RIVERWOOD:return RiverwoodScope.live_view(v)
	return OldScope.live_view(v) if ver==OLD else (NewScope.live_view(v) if ver==NEW else (TimberScope.live_view(v) if ver==TIMBER else false))
static func lineage(ver:int)->String:
	if ver==RIVERWOOD:return "河谷"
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
	if format==RiverwoodView.GUARDED_VIEW_FORMAT and build==RiverwoodView.GUARDED_VIEW_BUILD:return RIVERWOOD
	return 0
static func inventory(count:int)->Dictionary:
	var rows:Array=[];var available:Array=[];var errors:=0
	for ver:int in ([NEW,TIMBER,OLD,RIVERWOOD] if count==4 else [NEW,TIMBER,OLD]):
		var raw:Dictionary=slot(ver,count).read_verified() if ver==RIVERWOOD else slot(ver,count).read_slot()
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
	if g!=null and g.get_script()==RiverwoodModel:return RiverwoodScope.model(g) and g.players.size()==4
	return g!=null and g.get_script() in [StandardModel,TimberModel] and g.roster_enabled() and g.satellite_enabled()
