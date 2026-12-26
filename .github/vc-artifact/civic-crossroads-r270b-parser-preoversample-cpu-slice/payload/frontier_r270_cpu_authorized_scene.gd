extends RefCounted
## Current-only instance assembly from exact sealed local prototypes. No
## Node3D/Mesh/Shader creation. Catalog acquisition remains a separate
## reference fixture, never a runtime source of hidden world transforms.
const Catalog=preload("res://frontier_r267_cpu_role_catalog.gd")
const Picker=preload("res://frontier_r266_cpu_current_hit.gd")
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Architecture=preload("res://frontier_compact_production_architecture.gd")
var catalog=Catalog.new()
var keys:Dictionary={}
var has_garrison_court:Dictionary={}
var role_visibility:Dictionary={}
var wood
var gate_plans:Array=[]
var contact_rows:Array=[]
var picker=Picker.new()
var reason:=""
func register(role:String,records:Array,garrison_court:bool=false,visibility:Array=[])->bool:
 var seal:Dictionary=catalog.seal(role,records)
 if seal.is_empty():return false
 if keys.has(role) and keys[role]!=seal.key:return false
 if visibility.size()!=records.size():return false
 if role_visibility.has(role) and role_visibility[role]!=visibility:return false
 role_visibility[role]=visibility.duplicate()
 if has_garrison_court.has(role) and has_garrison_court[role]!=garrison_court:return false
 keys[role]=seal.key
 has_garrison_court[role]=garrison_court
 return true
func _keep_pose(v,p:Dictionary)->Transform3D:
 var offset:Vector2=v.sim.map.world_position(p.entry-p.keep,v.CELL)
 var parent:=Transform3D(Basis.from_euler(Vector3(0.,atan2(offset.x,offset.y),0.)),v.where(p.keep))
 var desired:Transform3D=Curtain.seat_transform(v.sim.map,p.keep,p.entry,v.CELL)
 return parent*(parent.affine_inverse()*desired)
func _hall_pose(v,s:Dictionary)->Transform3D:
 var turn:int=Architecture.heading(v.sim.map,v.sim.players[s.owner],false)
 var scale:float=Architecture.HIERARCHY_SCALE[s.kind]
 var yaw:=TAU*float(turn)/4.
 return Transform3D(Basis.from_euler(Vector3(0.,yaw,0.)).scaled(Vector3.ONE*scale),v.where(s.pos))
func _parts(rows:Array)->Array:
 var out:Array=[]
 for r:Dictionary in rows:
  if not r.source_contact or not r.visible:continue
  out.append({"cpu_surfaces":r.cpu_surfaces,"transform":r.source_transform,"stock":false})
 return out
func _rows(role:String,pose:Transform3D)->Array:
 if not keys.has(role):return []
 var decoded:Dictionary=catalog.decode(keys[role])
 if decoded.is_empty():return []
 var vis:Array=role_visibility[role]
 var rows:Array=catalog.instantiate_cpu(keys[role],pose,vis)
 for r:Dictionary in rows:r["visible_in_tree"]=r.visible
 return rows
func _hold(why:String)->bool:
 reason=why;contact_rows.clear();picker=Picker.new();return false
func assemble(v)->bool:
 picker=Picker.new();contact_rows.clear();reason=""
 if not v.eligible:return _hold("unsupported CPU current scope")
 for p:Dictionary in v.sim.players:
  if not v.civic_full(p.seat) or p.hp<=0.:continue
  var pose:=_keep_pose(v,p)
  var rows:=_rows("keep:team"+str(p.team),pose)
  if rows.size()!=1:return _hold("current keep prototype unavailable")
  var parts:=_parts(rows)
  if parts.is_empty():return _hold("current keep contact unavailable")
  contact_rows.append({"id":"keep:"+str(p.seat),"kind":"keep","center":v.where(p.keep),"inverse":pose.affine_inverse(),"cells":v.sim.civic_keep_footprint(p.seat),"parts":parts})
  picker.keep_rows.append({"id":p.seat,"visible":true,"mesh":rows[0]})
 for id:int in v.sim.sites.size():
  var s:Dictionary=v.sim.sites[id]
  if not v.civic_current(s.pos) or not s.done or s.hp<=0. or s.get("ruined",false):continue
  var cells:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
  if not v.full(cells):continue
  # No inferred enemy/ally site, art variants, or garrison court.
  if s.owner!=v.seat or s.kind!="barracks":return _hold("unsupported actual current paid site")
  var pose:=_hall_pose(v,s)
  var role:="barracks:team"+str(v.sim.players[s.owner].team)
  var rows:=_rows(role,pose)
  if rows.is_empty():return _hold("current hall prototype unavailable")
  var parts:=_parts(rows)
  if parts.is_empty():return _hold("current hall contact unavailable")
  contact_rows.append({"id":"paid:"+str(id),"kind":s.kind,"center":v.where(s.pos),"inverse":pose.affine_inverse(),"cells":cells,"parts":parts})
  if has_garrison_court.get(role,false):
   contact_rows[-1]["garrison_court"]=true
   contact_rows[-1]["garrison_scale"]=(Vector3.ONE*float(Architecture.HIERARCHY_SCALE[s.kind])).x
  picker.hall_rows.append({"id":id,"visible":true,"mesh_rows":rows})
 if wood==null:return _hold("licensed woodland local catalog unavailable")
 for stock:Dictionary in v.sim.stock:
  if not v.civic_current(stock.pos) or stock.kind!=1 or not v.sim.map.stock_mask.has(stock.pos) or not v.full(v.sim.map.stock_mask[stock.pos]) or stock.left<=0:continue
  if stock.owner<0 or stock.id not in v.sim.players[stock.owner].stocks:continue
  var row:Dictionary=wood.contact_row(v,stock)
  if row.is_empty():return _hold("current licensed woodland source unavailable")
  contact_rows.append(row)
 contact_rows.sort_custom(func(a,b):return a.id<b.id)
 picker.actor_rows=v.ordered_actor_rows()
 picker.eligible=true
 return true
