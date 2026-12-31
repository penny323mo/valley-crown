extends RefCounted
const SixScope=preload("res://frontier_v37_food_access_scope.gd")
## Explicit private opt-in renderer art geometry authority, not stock/economy
## authority. Existing visible stock packet is the only starting list.
const SCHEMA:="vc-r188-current-stock-art/1"
static func _xy(p:Vector2i)->Array:return [p.x,p.y]
static func _full(v,cells:Array)->bool:
 if cells.is_empty() or cells.size()>256:return false
 for c:Variant in cells:
  if not c is Vector2i or not v.visible_now(c) or not v.sim._visible(v.seat,c):return false
 return true
static func capture(v,visible_stock_rows:Array,requested_count:int=4)->Dictionary:
 var rows:Array=[]
 if requested_count!=6:
  return {"schema":SCHEMA,"rows":[]}
 if requested_count==4:
  if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim==null or v.sim.map.hex or v.sim.players.size()!=4:
   return {"schema":SCHEMA,"rows":rows}
 elif requested_count not in [2,6] or not (SixScope.scene(v) and SixScope.controller(v.sim,v.bots) and v._lab_scope() and requested_count==6 and v.sim.map.mirror_layout_id=="v35_civic_crossroads_6p_food_access_geometry_v1" and v.sim.map.hex and v.sim.map.width==337):
  return {"schema":SCHEMA,"rows":rows}
 var g=v.sim
 for source:Dictionary in visible_stock_rows:
  # Do not query any model stock absent from the already authorized packet.
  if source.get("kind",-1)!=1 or int(source.get("left",0))<=0:continue
  var id:int=int(source.get("id",-1))
  if id<0 or id>=g.stock.size():continue
  var pile:Dictionary=g.stock[id]
  if pile.id!=id or pile.kind!=1 or pile.left<=0 or pile.left!=source.left or pile.owner!=source.owner or _xy(pile.pos)!=source.cell:continue
  # Paid forestry/farm use their own site art; never substitute a wild grove.
  if pile.has("woodlot_site") or pile.has("farm_site"):continue
  if not v.visible_now(pile.pos) or not g._visible(v.seat,pile.pos):continue
  var center:Vector3=v.where(pile.pos)
  if source.world!=[center.x,center.y,center.z]:continue
  var original:Variant=g.map.stock_mask.get(pile.pos,[])
  if not original is Array or not _full(v,original):continue
  var cells:Array=original.duplicate()
  cells.sort_custom(func(a,b):return a.x<b.x or (a.x==b.x and a.y<b.y))
  var encoded:Array=[];var seen:Dictionary={}
  for q:Vector2i in cells:
   if seen.has(q):break
   seen[q]=true;encoded.append(_xy(q))
  if encoded.size()!=original.size():continue
  # Actual complete positive finite stock row plus legal original shape,
  # no hidden world addresses, no future/depleted quantity, no other art.
  rows.append({"id":id,"kind":1,"left":pile.left,"owner":pile.owner,"cell":source.cell.duplicate(),"world":source.world.duplicate(),"cells":encoded})
 rows.sort_custom(func(a,b):return a.id<b.id)
 return {"schema":SCHEMA,"rows":rows}
