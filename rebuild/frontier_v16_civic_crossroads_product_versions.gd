extends RefCounted
## Strict route dispatcher: keep both underlying storage authorities exact.
const OLD=1
const NEW=2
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
	return 0
static func slot(ver:int,count:int)->Variant:
	if ver==OLD:return OldSlot.new(count)
	if ver==NEW:return NewSlot.new(count)
	return null
static func view(ver:int)->Variant:
	if ver==OLD:return OldView.new()
	if ver==NEW:return NewView.new()
	return null
static func controller(g,bot)->bool:
	var ver:=version(bot)
	return OldScope.controller(g,bot) if ver==OLD else (NewScope.controller(g,bot) if ver==NEW else false)
static func live_view(v)->bool:
	if not is_instance_valid(v):return false
	var ver:=version(v.bots)
	return OldScope.live_view(v) if ver==OLD else (NewScope.live_view(v) if ver==NEW else false)
static func lineage(ver:int)->String:
	return "原有版本" if ver==OLD else ("新版對局" if ver==NEW else "")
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
	return 0
static func inventory(count:int)->Dictionary:
	var rows:Array=[];var available:Array=[];var errors:=0
	for ver:int in [NEW,OLD]:
		var raw:Dictionary=slot(ver,count).read_slot()
		var ok:bool=raw.get("ok",false)
		var text:String=raw.get("text","")
		var present:bool=ok and not text.is_empty()
		if present:available.append(ver)
		if not ok:errors+=1
		rows.append({"version":ver,"present":present,"error":not ok,"sha":text.sha256_text() if present else ""})
	return {"rows":rows,"available":available,"errors":errors}
static func continue_text(info:Dictionary)->String:
	if info.available.size()>1:return "繼續（2）"
	if info.available.size()==1:return "繼續"
	return "未能讀取" if info.errors>0 else "未有存檔"
