extends RefCounted
## Explicit R042 only. Actual current-owned paid body and existing physical
## footprint; no representative-roof rectangle, no scene-wide triangles.
const ASSET="res://art/settlement/siege-workshop.glb"
const EPS_FORCE:=0.0002 # local broadphase only, never a hit
const CLOSED_EDGE_WORLD_METRES:=0.00005
static func vec_diff(a:Vector3,b:Vector3)->Array[float]:
 return [float(a.x)-float(b.x),float(a.y)-float(b.y),float(a.z)-float(b.z)]
static func dot64(a:Array[float],b:Array[float])->float:
 return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
static func closed_edge_distance(a:Vector3,b:Vector3,c:Vector3,d:Vector3)->float:
 # Exact scalar double precision minimization of visual triangle EDGE to
 # finite world ray. Float32 inverse camera errors at roof extremities
 # measured <=2.42e-5m; tolerance <.00005m, not a world/tap hit halo.
 var r:=vec_diff(b,a);var u:=vec_diff(c,a);var e:=vec_diff(d,c)
 var rr:=dot64(r,r)
 if rr<=1.e-18:return INF
 var ur:=dot64(u,r)/rr;var er:=dot64(e,r)/rr
 var p:Array[float]=[u[0]-r[0]*ur,u[1]-r[1]*ur,u[2]-r[2]*ur]
 var q:Array[float]=[e[0]-r[0]*er,e[1]-r[1]*er,e[2]-r[2]*er]
 var qq:=dot64(q,q)
 var t:=clampf(-dot64(p,q)/qq,0.,1.) if qq>1.e-18 else 0.
 var s:=ur+t*er
 if s<0. or s>1.:return INF
 var x:=p[0]+t*q[0];var y:=p[1]+t*q[1];var z:=p[2]+t*q[2]
 return sqrt(x*x+y*y+z*z)

static var cache:Dictionary={}
static func eligible(view,id:int)->Node3D:
 if not view._r040_scope() or id<0 or id>=view.sim.sites.size() or not view.facilities.has(id):return null
 var s:Dictionary=view.sim.sites[id]
 if s.kind!="siege_workshop" or s.owner!=view.seat or view.sim.players[s.owner].team!=0 or not s.done or s.hp<=0.:return null
 for c:Vector2i in view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):
  if not view.visible_now(c) or not view.sim._visible(view.seat,c):return null
 var holder:Node3D=view.facilities[id].model
 if not is_instance_valid(holder) or not holder.is_visible_in_tree() or holder.get_child_count()!=1:return null
 var body:=holder.get_child(0) as Node3D
 if not is_instance_valid(body) or body.scene_file_path!=ASSET or not body.is_visible_in_tree() or not body.get_meta("r041_active",false):return null
 return body
static func source_chunks(mesh:Mesh)->Array:
 # Key by actual immutable source Resource. One mesh, 2053 triangles,
 # 32-triangle AABB groups. Exact triangles tested only in hit groups.
 if not cache.has(mesh):
  var faces:=mesh.get_faces()
  if faces.size()!=2053*3:return []
  var chunks:Array=[]
  for start:int in range(0,faces.size(),96):
   var end:=mini(start+96,faces.size())
   var bb:=AABB(faces[start],Vector3.ZERO)
   for i:int in range(start+1,end):bb=bb.expand(faces[i])
   chunks.append({"bounds":bb.grow(EPS_FORCE),"faces":faces.slice(start,end)})
  cache[mesh]=chunks
 return cache[mesh]
static func segment(body:Node3D,from:Vector3,to:Vector3)->bool:
 if not is_instance_valid(body) or not body.is_visible_in_tree():return false
 for node:MeshInstance3D in body.find_children("*","MeshInstance3D",true,false):
  if not node.is_visible_in_tree() or node.layers==0 or node.mesh==null:continue
  var a:=node.to_local(from);var b:=node.to_local(to)
  if node.mesh.get_aabb().grow(EPS_FORCE).intersects_segment(a,b)==null:continue
  var possible:Array=[]
  for chunk:Dictionary in source_chunks(node.mesh):
   if chunk.bounds.intersects_segment(a,b)==null:continue
   var faces:PackedVector3Array=chunk.faces
   for i:int in range(0,faces.size(),3):
    if Geometry3D.segment_intersects_triangle(a,b,faces[i],faces[i+1],faces[i+2])!=null:return true
   possible.append(faces)
  # Exact triangles have priority. Only a missed ray inside expanded
  # numerical broadphase tests 3 actual closed triangle edges. No
  # rectangle, arbitrary silhouette dilation or sample-center invention.
  for faces:PackedVector3Array in possible:
   for i:int in range(0,faces.size(),3):
    var face_box:=AABB(faces[i],Vector3.ZERO).expand(faces[i+1]).expand(faces[i+2]).grow(EPS_FORCE)
    if face_box.intersects_segment(a,b)==null:continue
    var p:=node.to_global(faces[i]);var q:=node.to_global(faces[i+1]);var r:=node.to_global(faces[i+2])
    if closed_edge_distance(from,to,p,q)<=CLOSED_EDGE_WORLD_METRES or closed_edge_distance(from,to,q,r)<=CLOSED_EDGE_WORLD_METRES or closed_edge_distance(from,to,r,p)<=CLOSED_EDGE_WORLD_METRES:return true
 return false
static func hit(view,id:int,ground:Vector3,ray:Vector3)->bool:
 var body:=eligible(view,id)
 if body==null:return false
 var s:Dictionary=view.sim.sites[id]
 if view.cell_at(ground) in view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):return true
 return segment(body,ground-ray*8.,ground)
static func occludes(body:Node3D,anchor:Vector3,ray:Vector3)->bool:
 return segment(body,anchor,anchor-ray*8.)
static func markers(view):
 # Base refresh has already processed all historical roles. Only add
 # actual currently visible own workshop obstruction to that result;
 # reused own marker is reset by base on every refresh.
 if not view._r040_scope():return
 var bodies:Array[Node3D]=[]
 for id:int in view.facilities:
  var body:=eligible(view,id)
  if body!=null:bodies.append(body)
 if bodies.is_empty():return
 var ray:Vector3=-view.camera.global_transform.basis.z
 for a:Dictionary in view.sim.people.values():
  if a.seat!=view.seat or a.hp<=0. or not view.units.has(a.id):continue
  var unit:Node3D=view.units[a.id]
  if not unit.is_visible_in_tree():continue
  var anchor:=unit.position+Vector3.UP*.52
  if not bodies.any(func(body):return occludes(body,anchor,ray)):continue
  if not view.own_keep_markers.has(a.id):
   var marker:=Label3D.new();marker.name="OwnOccludedKeepActor_%d"%a.id
   marker.text="◆";marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
   marker.no_depth_test=true;marker.font=view.locale.body;marker.font_size=30;marker.pixel_size=.017
   marker.modulate=Color("#f6e6b2");marker.outline_size=4
   view.world.add_child(marker);view.own_keep_markers[a.id]=marker
  var marker:Label3D=view.own_keep_markers[a.id]
  marker.position=anchor;marker.visible=true
