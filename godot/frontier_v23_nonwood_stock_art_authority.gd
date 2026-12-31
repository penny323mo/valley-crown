extends RefCounted
## Renderer authority for original positive finite food and ore only.
## Separate from old industrial timber stock and game rules.
const SCHEMA:="vc-r210-current-nonwood-stock-art/1"
static func pair(p:Vector2i)->Array:return [p.x,p.y]
static func current(v,c:Vector2i)->bool:
 return v.sim.map.distance(c)<v.sim.map.radius and v.visible_now(c) and v.sim._visible(v.seat,c)
static func capture(v,visible_stock_rows:Array)->Dictionary:
 var rows:Array=[]
 var denied:Dictionary={"schema":SCHEMA,"rows":rows}
 if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim==null:return denied
 var g=v.sim
 if g.players.size() not in [2,4,6] or not v._lab_scope():return denied
 var seen:Dictionary={}
 for source:Variant in visible_stock_rows:
  if not source is Dictionary:continue
  var kind:int=int(source.get("kind",-1))
  if kind not in [0,2] or int(source.get("left",0))<=0:continue
  var id:int=int(source.get("id",-1))
  if id<0 or id>=g.stock.size() or seen.has(id):continue
  var pile:Dictionary=g.stock[id]
  if pile.id!=id or pile.kind!=kind or pile.left<=0 or pile.left!=source.get("left") or pile.owner!=source.get("owner") or pair(pile.pos)!=source.get("cell"):continue
  if pile.has("woodlot_site") or pile.has("farm_site") or not current(v,pile.pos):continue
  var center:Vector3=v.where(pile.pos)
  if source.get("world")!=[center.x,center.y,center.z]:continue
  var original:Variant=g.map.stock_mask.get(pile.pos,[])
  if not original is Array or original.is_empty() or original.size()>25:continue
  var cells:Array=original.duplicate()
  var all_current:=true
  for q:Variant in cells:
   if not q is Vector2i or not current(v,q) or not g.map.stock_cover.has(g.map.index(q)):
    all_current=false;break
  if not all_current:continue
  cells.sort_custom(func(a,b):return a.x<b.x or (a.x==b.x and a.y<b.y))
  var encoded:Array=[];var unique:Dictionary={}
  for q:Vector2i in cells:
   if unique.has(q):break
   unique[q]=true;encoded.append(pair(q))
  if encoded.size()!=original.size() or not unique.has(pile.pos):continue
  seen[id]=true
  rows.append({"id":id,"kind":kind,"left":pile.left,"owner":pile.owner,"cell":source.cell.duplicate(),"world":source.world.duplicate(),"cells":encoded})
 rows.sort_custom(func(a,b):return a.id<b.id)
 return {"schema":SCHEMA,"rows":rows}
