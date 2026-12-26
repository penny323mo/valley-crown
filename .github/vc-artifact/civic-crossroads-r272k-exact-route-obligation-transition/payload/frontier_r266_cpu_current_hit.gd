extends RefCounted
## Pure CPU exact actual reference picker. No Mesh/Node/RenderingServer
## dependencies in query kernels. Scope private Timber4 keep/barracks/
## current actor direct and rectangle inputs; no unsupported site fallback.
const SelectionGesture=preload("res://frontier_team_selection.gd")
var keep_rows:Array=[]
var hall_rows:Array=[]
var actor_rows:Array=[]
var eligible:=false

# Precinct original keep hit is the actual source mesh's local AABB (not
# generic building radius). Hall original hit uses exact actual faces.
static func box_segment(row:Dictionary,from:Vector3,to:Vector3)->bool:
 if not row.visible:return false
 var a:Vector3=row.inverse*from;var b:Vector3=row.inverse*to
 return row.bounds.intersects_segment(a,b)!=null
static func hall_segment(body:Dictionary,from:Vector3,to:Vector3)->bool:
 if not body.visible:return false
 for row:Dictionary in body.mesh_rows:
  if not row.visible:continue
  var a:Vector3=row.inverse*from;var b:Vector3=row.inverse*to
  if row.bounds.intersects_segment(a,b)==null:continue
  var faces:PackedVector3Array=row.faces
  for j in range(0,faces.size(),3):
   if Geometry3D.segment_intersects_triangle(a,b,faces[j],faces[j+1],faces[j+2])!=null:return true
 return false

# Retain historical Precinct low-level AABB separately; actual current
# Timber product chooses nearest exact visible triangles, not this box.
func keep_box_hit(id:int,ground:Vector3,ray:Vector3)->bool:
 for body:Dictionary in keep_rows:
  if body.id==id:return box_segment(body.mesh,ground-ray*8.,ground)
 return false
static func triangle_distance(row:Dictionary,start:Vector3,finish:Vector3)->float:
 if not row.visible_in_tree:return INF
 var a:Vector3=row.inverse*start;var b:Vector3=row.inverse*finish
 if row.bounds.intersects_segment(a,b)==null:return INF
 var faces:PackedVector3Array=row.faces
 var best:=INF
 for i:int in range(0,faces.size(),3):
  var hit:Variant=Geometry3D.segment_intersects_triangle(a,b,faces[i],faces[i+1],faces[i+2])
  if hit!=null:best=minf(best,start.distance_to(row.source_transform*hit))
 return best
func keep_triangle_distance(id:int,start:Vector3,finish:Vector3)->float:
 for body:Dictionary in keep_rows:
  if body.id==id:return triangle_distance(body.mesh,start,finish)
 return INF
func keep_occludes(id:int,anchor:Vector3,ray:Vector3)->bool:
 return keep_triangle_distance(id,anchor-ray*10.,anchor)<INF
func hall_hit(id:int,ground:Vector3,ray:Vector3)->bool:
 for body:Dictionary in hall_rows:
  if body.id==id:return hall_segment(body,ground-ray*8.,ground)
 return false
func hall_occludes(id:int,anchor:Vector3,ray:Vector3)->bool:
 for body:Dictionary in hall_rows:
  if body.id==id:return hall_segment(body,anchor,anchor-ray*8.)
 return false

# Current authorization/model footprint, distances, iteration and tie
# ordering preserved exactly from actual native picker for this scope.
func stronghold_at(v,cell:Vector2i,ground:Vector3,ray:Vector3)->int:
 if not eligible or not v.civic_ready or not v._lab_scope():return -1
 var chosen:=-1;var best:=INF
 for p:Dictionary in v.sim.players:
  if not v.civic_full(p.seat) or p.hp<=0.:continue
  var distance:=keep_triangle_distance(p.seat,ground-ray*10.,ground)
  if distance<best:best=distance;chosen=p.seat
 if chosen>=0:return chosen
 if not v.civic_current(cell):return -1
 var logical:int=v.sim.civic_keep_at(v.seat,cell)
 return logical if logical>=0 and v.civic_current(v.sim.players[logical].keep) else -1
func facility_at(v,ground:Vector3,ray:Vector3)->int:
 if not eligible:return -1
 var picked:=-1;var best:=INF
 for i:int in v.sim.sites.size():
  var site:Dictionary=v.sim.sites[i]
  if site.owner!=v.seat or (not site.done and site.kind!="woodlot") or not v.visible_now(site.pos) or site.get("hp",1.0)<=0.0:continue
  # Only actual completed barracks/stable source admitted in this research.
  if site.kind not in ["barracks","stable"]:return -1
  var at:Vector3=v.where(site.pos)
  var footprint:Array=v.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)) if v.sim.valley_compact_hall_combat_enabled() else v.sim.site_footprint(site.kind,site.pos)
  if v.cell_at(ground) in footprint or hall_hit(i,ground,ray):
   var d:=Vector2(ground.x-at.x,ground.z-at.z).length_squared()
   if d<best:picked=i;best=d
 return picked

# Original direct actor primitive with identical ordering/radius, not a new
# picking rule, command or full context-priority claim.
func direct_actor(v,screen:Vector2)->int:
 var radius:=clampf(v.get_viewport().get_visible_rect().size.y/v.camera.size*.8,3.,v.DIRECT_ACTOR_RADIUS_MAX)
 var closest:=-1;var best:=22.0
 for a:Dictionary in actor_rows:
  if not a.alive or not a.visible:continue
  var at:Vector3=a.position+Vector3.UP*.52
  if v.camera.is_position_behind(at):continue
  var distance:float=v.camera.unproject_position(at).distance_to(screen)
  if distance<best:best=distance;closest=a.id
 return closest if closest>=0 and best<=radius else -1

func rectangle(v,rect:Rect2)->Array:
 var projected:Array=[]
 for a:Dictionary in actor_rows:
  if a.seat!=v.seat:continue
  var pos:Vector3=a.position+Vector3.UP*.52
  projected.append({"id":a.id,"seat":a.seat,"alive":a.alive,"visible":a.visible and not v.camera.is_position_behind(pos),"screen":v.camera.unproject_position(pos)})
 return SelectionGesture.pick(rect,v.seat,projected)
