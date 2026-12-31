extends RefCounted
## Research planner only: transform already qualified canonical records;
## never mutate their cells, actor, stock, layout or current saved game.
const STANDARD="crossroads_standard"
const TIMBER="crossroads_timber_frontier"
static func transform(records:Array,variant:String)->Array[Dictionary]:
	var out:Array[Dictionary]=[]
	if variant not in [STANDARD,TIMBER]:return out
	for record:Dictionary in records:
		if not record.has("center") or not record.has("kind") or not record.has("amount") or not record.has("radius") or record.radius!=1:return []
		if record.kind not in [0,1,2] or record.amount!=[90,105,65][record.kind]:return []
		var f:=record.duplicate(true)
		if variant==TIMBER and f.kind!=2:
			f.kind=1-f.kind
			f.amount=[90,105,65][f.kind]
		out.append(f)
	return out
