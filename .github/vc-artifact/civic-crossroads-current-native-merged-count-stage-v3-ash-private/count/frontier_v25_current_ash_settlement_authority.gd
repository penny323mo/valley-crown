extends RefCounted
## Private exact native team1 visual authority. Never changes the existing
## Warden settlement_authority, model, visibility, saves, or command rules.
const SCHEMA:="vc-current-ash-settlement-authority/1"
const KINDS:=["housing","barracks","market"]
static func _current(v,c:Vector2i)->bool:
 return v.visible_now(c) and v.sim._visible(v.seat,c)
static func _cells(v,cs:Array,need:int)->Array:
 if cs.size()!=need:return []
 var seen:Dictionary={}
 var rows:Array=[]
 for c:Vector2i in cs:
  if seen.has(c) or not _current(v,c):return []
  seen[c]=true
  rows.append([c.x,c.y])
 return rows
static func _pose(v,n:Node3D,c:Vector2i)->Dictionary:
 if not is_instance_valid(n) or not n.is_visible_in_tree():return {}
 var p:Vector3=v.where(c)
 if n.global_position.distance_to(p)>.001:return {}
 var yaw:float=n.global_rotation.y
 if not is_finite(yaw):return {}
 return {"world":[p.x,p.y,p.z],"yaw":yaw}
static func capture(v)->Dictionary:
 var no:Dictionary={"schema":SCHEMA,"eligible":false,"rows":[]}
 if not is_instance_valid(v) or v.staff_overview or v.seat!=0:return no
 var g=v.sim
 if g==null or g.map.hex or g.map.width!=257 or g.players.size()!=4 or g.production_halls_enabled() or not g.has_method("civic_keep_footprint"):return no
 var rows:Array=[]
 for p:Dictionary in g.players:
  if p.team!=1 or p.hp<=0.0 or not v.keep_views.has(p.seat):continue
  var cs:Array=_cells(v,g.civic_keep_footprint(p.seat),81)
  if cs.is_empty():continue
  var pose:Dictionary=_pose(v,v.keep_views[p.seat],p.keep)
  if pose.is_empty():continue
  rows.append({"key":"keep:"+str(p.seat),"kind":"town_center","team":1,"id":p.seat,"cell":[p.keep.x,p.keep.y],"cells":cs,"pose":pose,"complete":true})
 for id:int in g.sites.size():
  var s:Dictionary=g.sites[id]
  if s.kind not in KINDS or not s.done or s.hp<=0.0 or bool(s.get("legacy_pad",false)) or g.players[s.owner].team!=1 or not v.facilities.has(id):continue
  var f:Dictionary=v.facilities[id];var n:Node3D=f.model as Node3D
  if not is_instance_valid(n) or n==f.foundation:continue
  var footprint:Array=g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
  if not footprint.all(func(c):return g.blockers.has(c)):continue
  var cs:Array=_cells(v,footprint,9 if s.kind=="housing" else 21)
  if cs.is_empty():continue
  var pose:Dictionary=_pose(v,n,s.pos)
  if pose.is_empty():continue
  rows.append({"key":"site:"+str(id),"kind":s.kind,"team":1,"id":id,"owner":s.owner,"cell":[s.pos.x,s.pos.y],"cells":cs,"pose":pose,"complete":true})
 return {"schema":SCHEMA,"eligible":true,"rows":rows,"actual_full_current_only":true,"no_new_model_geometry":true,"public":false}
