extends RefCounted
const SixScope=preload("res://frontier_v37_food_access_scope.gd")
## Source-only additional opt-in R180/181 presentation packet builder.
## Does not mutate view/model, expose hidden geometry, or change legacy packets.
## Call only from independently qualified new private bridge revision; not installed.
const Schema:="vc-r183-settlement-authority/1"
const KINDS:=["housing","barracks","market"]
static func _current(v,c:Vector2i)->bool:
 return v.visible_now(c) and v.sim._visible(v.seat,c)
static func _all_current(v,cells:Array)->bool:
 if cells.is_empty():return false
 for c:Vector2i in cells:
  if not _current(v,c):return false
 return true
static func _cells(cells:Array)->Array:
 var result:Array=[]
 for c:Vector2i in cells:result.append([c.x,c.y])
 return result
static func _pose(v,node:Node3D,cell:Vector2i)->Dictionary:
 if not is_instance_valid(node) or not node.is_visible_in_tree():return {}
 var p:Vector3=v.where(cell)
 if node.global_position.distance_to(p)>.001:return {}
 # Source mount rotation, not mesh scale. The new actual kit already uses
 # full owner footprint metres; never inherit an artistic old mesh scale.
 var y:float=node.global_rotation.y
 if not is_finite(y):return {}
 return {"world":[p.x,p.y,p.z],"yaw":y}
static func capture(v,requested_count:int=4)->Dictionary:
 if requested_count!=6:
  return {"schema":Schema,"eligible":false}
 if requested_count==4:
  if not is_instance_valid(v) or v.staff_overview or v.seat!=0 or v.sim.map.hex or v.sim.players.size()!=4 or not v.sim.has_method("civic_keep_footprint") or v.sim.production_halls_enabled():
   return {"schema":Schema,"eligible":false}
 elif requested_count not in [2,6] or not (SixScope.scene(v) and SixScope.controller(v.sim,v.bots) and v._lab_scope() and requested_count==6 and v.sim.map.mirror_layout_id=="v35_civic_crossroads_6p_food_access_geometry_v1" and v.sim.map.hex and v.sim.map.width==337) or not v.sim.has_method("civic_keep_footprint") or v.sim.production_halls_enabled():
  return {"schema":Schema,"eligible":false}
 var g=v.sim;var rows:Array=[]
 # Scope Warden existing team only; do not give Ash a clone/incorrect art.
 for p:Dictionary in g.players:
  if p.team!=0 or p.hp<=0 or not v.keep_views.has(p.seat):continue
  var cells:Array=g.civic_keep_footprint(p.seat)
  if not _all_current(v,cells):continue
  var pose:Dictionary=_pose(v,v.keep_views[p.seat],p.keep)
  if pose.is_empty():continue
  rows.append({"key":"keep:"+str(p.seat),"kind":"town_center","team":p.team,"id":p.seat,"cell":[p.keep.x,p.keep.y],"cells":_cells(cells),"pose":pose,"complete":true})
 for id:int in g.sites.size():
  var s:Dictionary=g.sites[id]
  if not s.kind in KINDS or not s.done or s.hp<=0 or g.players[s.owner].team!=0 or not v.facilities.has(id):continue
  var f:Dictionary=v.facilities[id];var model:Node3D=f.model as Node3D
  if not is_instance_valid(model) or model==f.foundation:continue
  var cells:Array=g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
  if bool(s.get("legacy_pad",false)) or not _all_current(v,cells):continue
  var pose:Dictionary=_pose(v,model,s.pos)
  if pose.is_empty():continue
  rows.append({"key":"site:"+str(id),"kind":s.kind,"team":0,"id":id,"cell":[s.pos.x,s.pos.y],"cells":_cells(cells),"pose":pose,"complete":true})
 # Ground design authority only for real currently visible cells. Never
 # export full static road layout, unseen resource sites or whole atlas.
 var w:int=g.map.width;var code:=PackedByteArray();code.resize(w*w);code.fill(0)
 for i:int in code.size():
  if v.sight_now[i]==0:continue
  var c:Vector2i=g.map.decode(i)
  if not _current(v,c):continue
  if g.map.artery_cells.has(c):code[i]=1
 return {"schema":Schema,"eligible":true,"rows":rows,"road_current_b64":Marshalls.raw_to_base64(code),"road_encoding":{"none_or_not_current":0,"actual_current_reserved_artery":1},"no_new_model_geometry":true,"no_paid_workcourt_exported_yet":true}
