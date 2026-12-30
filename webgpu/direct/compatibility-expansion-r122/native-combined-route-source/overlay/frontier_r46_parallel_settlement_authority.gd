extends RefCounted
const SixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
## Source-only additional opt-in R180/181 presentation packet builder.
## Does not mutate view/model, expose hidden geometry, or change legacy packets.
## Call only from independently qualified new private bridge revision; not installed.
const Schema:="vc-r183-settlement-authority/1"
const StorehouseArt=preload("res://frontier_realm_storehouse_art.gd")
const PRODUCTION_PROFILE:="vc-r84-six-paid-production-art/1"
const STOREHOUSE_PROFILE:="vc-r83-six-paid-storehouse-art/1"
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
 if requested_count!=6 or not SixScope.active_view(v) or not v.sim.has_method("civic_keep_footprint") or v.sim.production_halls_enabled():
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
  if s.kind=="storehouse":
   # Exact current own paid completed native Granary, no old foundation/proxy.
   if not g.storehouse_enabled() or not s.done or s.hp<=0 or s.owner!=v.seat or bool(s.get("legacy_pad",false)) or not v.facilities.has(id):continue
   var facility:Dictionary=v.facilities[id]
   var holder:Node3D=facility.model as Node3D
   if not is_instance_valid(holder) or holder==facility.foundation or holder.global_transform.basis.get_scale().distance_to(Vector3.ONE)>.00001:continue
   var body:=holder.get_node_or_null("GranaryBody") as MeshInstance3D
   if not is_instance_valid(body) or not body.is_visible_in_tree() or body.mesh!=StorehouseArt.body or body.scale.distance_to(Vector3.ONE*StorehouseArt.SCALE)>.00001 or body.position.distance_to(StorehouseArt.local_origin)>.00001 or body.mesh.get_faces().size()!=7284:continue
   var current_cells:Array=g.site_footprint(s.kind,s.pos,false)
   if current_cells.size()!=31 or current_cells.size()!=g.role_masks["storehouse"].size() or not _all_current(v,current_cells):continue
   var mount_pose:Dictionary=_pose(v,holder,s.pos)
   if mount_pose.is_empty():continue
   rows.append({"key":"site:"+str(id),"kind":"storehouse","team":g.players[s.owner].team,"owner":s.owner,"id":id,"cell":[s.pos.x,s.pos.y],"cells":_cells(current_cells),"pose":mount_pose,"complete":true,"storehouse_profile":STOREHOUSE_PROFILE,"actual_factory_mesh":true,"actual_triangles":2428})
   continue
  if s.kind in ["barracks","stable"] and s.owner==v.seat:
   if not s.done or s.hp<=0 or bool(s.get("legacy_pad",false)) or not v.facilities.has(id):continue
   var production:Dictionary=v.facilities[id]
   var holder:Node3D=production.model as Node3D
   if not is_instance_valid(holder) or holder==production.foundation or not holder.get_meta("compact_architecture_paid_footprint",false) or holder.get_meta("compact_architecture_role","")!=s.kind or not holder.get_meta("compact_architecture_refined",false):continue
   var main:=holder.get_node_or_null("AuthenticStoneDrillHall" if s.kind=="barracks" else "AuthenticShelteredStable") as MeshInstance3D
   if not is_instance_valid(main) or not main.is_visible_in_tree() or main.mesh==null:continue
   var cells_:Array=g.site_footprint(s.kind,s.pos,false)
   if cells_.size()!=(19 if s.kind=="barracks" else 31) or not _all_current(v,cells_):continue
   var pose_:Dictionary=_pose(v,holder,s.pos)
   if pose_.is_empty():continue
   rows.append({"key":"site:"+str(id),"kind":s.kind,"team":g.players[s.owner].team,"owner":s.owner,"id":id,"cell":[s.pos.x,s.pos.y],"cells":_cells(cells_),"pose":pose_,"complete":true,"production_profile":PRODUCTION_PROFILE,"actual_native_authentic_paid_factory":true,"actual_native_factory_role":s.kind})
   continue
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
 return {"schema":Schema,"eligible":true,"rows":rows,"road_current_b64":Marshalls.raw_to_base64(code),"road_encoding":{"none_or_not_current":0,"actual_current_reserved_artery":1},"no_new_model_geometry":true,"no_paid_workcourt_exported_yet":true,"storehouse_profile":STOREHOUSE_PROFILE,"production_profile":PRODUCTION_PROFILE}
