extends "res://frontier_v15_civic_crossroads_barracks_guard_tower.gd"
## Exact Timber V3-only composition of the already-paid real compact hall.
## Existing source meshes, material objects, hierarchy and gameplay unchanged;
## only reversible instance transforms of authenticated components.
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const StanceModel=preload("res://frontier_current_timber_military_stance_match.gd")
const StanceGate=preload("res://frontier_current_timber_military_stance_route_gate.gd")
func _timber_native_model(g)->bool:
 return g!=null and (g.get_script()==Timber or (g.get_script()==StanceModel and StanceGate.count_allowed(g.players.size()) and g.current_military_stance_scope()))
var compound_failure:=""
var qualified_count:=0

func scope(v)->bool:
 return v.sim!=null and _timber_native_model(v.sim) and super.scope(v)

static func local_box(node:MeshInstance3D)->AABB:
 return node.transform*node.mesh.get_aabb()

static func box_fit(node:MeshInstance3D,size:Vector3,center:Vector3,holder_scale:float)->Transform3D:
 var box:=node.mesh.get_aabb()
 var source_anchor:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
 var basis:=Basis.from_scale(size/(box.size*holder_scale))
 return Transform3D(basis,center/holder_scale-basis*source_anchor)

static func moved(node:MeshInstance3D,at:Vector3,holder_scale:float)->Transform3D:
 var old:=node.transform
 var box:=local_box(node)
 var prior:=Vector3(box.get_center().x,box.position.y,box.get_center().z)
 old.origin+=at/holder_scale-prior
 return old

static func add_transform(rows:Array,node:Node3D,after:Transform3D):
 rows.append({"node":node,"before":node.transform,"after":after})

static func apply_transforms(rows:Array,key:String):
 for row:Dictionary in rows:
  if is_instance_valid(row.node):row.node.transform=row[key]

static func world_holder_box(h:Node3D,m:MeshInstance3D)->AABB:
 var b:=local_box(m)
 return AABB(b.position*h.scale.x,b.size*h.scale.x)

static func intersects_xz(a:AABB,b:AABB,margin:float=.005)->bool:
 return a.position.x<b.end.x-margin and a.end.x>b.position.x+margin and a.position.z<b.end.z-margin and a.end.z>b.position.z+margin

# Actual source triangle junction witness, not an attractive AABB overlap.
# Transform into the shared holder coordinates. Positive-height masonry
# surface crossings only (shared ground does not prove connection).
static var joint_cache:Dictionary={}
static func transformed_triangles(node:MeshInstance3D,overlap:AABB)->Array:
 var faces:PackedVector3Array=node.mesh.get_faces()
 var result:Array=[]
 for i:int in range(0,faces.size(),3):
  var a:Vector3=node.transform*faces[i]
  var b:Vector3=node.transform*faces[i+1]
  var c:Vector3=node.transform*faces[i+2]
  var box:=AABB(a,Vector3.ZERO).expand(b).expand(c).grow(.0005)
  if box.intersects(overlap) and box.end.y>.045:result.append([a,b,c,box])
 return result
static func joint_witness(a:MeshInstance3D,b:MeshInstance3D)->Dictionary:
 var ab:=local_box(a);var bb:=local_box(b)
 var key:Array=[a.mesh.get_instance_id(),b.mesh.get_instance_id(),str(a.transform),str(b.transform)]
 if joint_cache.has(key):return joint_cache[key]
 var out:Dictionary={}
 if ab.intersects(bb):
  var overlap: AABB=ab.intersection(bb).grow(.0005)
  var aa:=transformed_triangles(a,overlap);var ba:=transformed_triangles(b,overlap)
  for x:Array in aa:
   for y:Array in ba:
    if not x[3].intersects(y[3]):continue
    var point:Variant=null
    for i:int in 3:
     point=Geometry3D.segment_intersects_triangle(x[i],x[(i+1)%3],y[0],y[1],y[2])
     if point is Vector3 and point.y>.045:break
     point=Geometry3D.segment_intersects_triangle(y[i],y[(i+1)%3],x[0],x[1],x[2])
     if point is Vector3 and point.y>.045:break
     point=null
    if point is Vector3 and point.y>.045:
     out={"point":str(point),"a":str(a.name),"b":str(b.name)}
     break
   if not out.is_empty():break
 joint_cache[key]=out
 return out

func bind(v,id:int,h:Node3D,site:Dictionary)->Dictionary:
 var r:Dictionary=super.bind(v,id,h,site)
 if r.is_empty():return r
 if not _timber_native_model(v.sim):return r
 # Base guard tower has already qualified exact current occupied footprint
 # and reversible original source identity. If new composition fails,
 # preserve that previously qualified visual, not an undocumented partial.
 var hall:=h.get_node_or_null("AuthenticStoneDrillHall") as MeshInstance3D
 var gate:=h.get_node_or_null("AuthenticStoneGuardPortal") as MeshInstance3D
 var left:=h.get_node_or_null("AuthenticGuardPortalPierLeft") as MeshInstance3D
 var right:=h.get_node_or_null("AuthenticGuardPortalPierRight") as MeshInstance3D
 var tower:MeshInstance3D=r.node
 if hall==null or gate==null or left==null or right==null or tower==null:
  compound_failure="actual paid component missing"
  return r
 var scale:float=h.scale.x
 var old_hall:=world_holder_box(h,hall)
 var old_tower:=world_holder_box(h,tower)
 if absf(old_hall.size.x-2.999)>.02 or absf(old_hall.size.y-1.524)>.02 or absf(old_tower.size.y-2.46)>.002:
  compound_failure="exact imported hall/tower AABB mismatch"
  return r
 # Real broad rear hall, not extra geometry. Slightly narrower x,
 # taller authentic vertical profile, behind genuinely open court.
 var proposed_hall:=box_fit(hall,Vector3(2.88,1.86,1.25),Vector3(0.,0.,-.45),scale)
 var rows:Array=[]
 add_transform(rows,hall,proposed_hall)
 # Actual existing heraldry rotates/scales with real gable, so not left
 # floating at the old cottage wall. Keep exact two original cloth nodes.
 var delta:Transform3D=proposed_hall*hall.transform.affine_inverse()
 var signs:Array=[]
 for child:Node in h.get_children():
  if child is Node3D and child.get_node_or_null("ActualBarracksGableHeraldry") is MeshInstance3D:signs.append(child)
 if signs.size()!=2:
  compound_failure="exact original gable crest pair absent"
  return r
 for sign:Node3D in signs:add_transform(rows,sign,delta*sign.transform)
 # Front wing and a true open court lane. The authentic gate/portal
 # orientation is retained, new positions use actual holder scale.
 add_transform(rows,tower,box_fit(tower,Vector3(.88,2.46,1.04),Vector3(-1.08,0.,.53),scale))
 add_transform(rows,gate,moved(gate,Vector3(0.,.011,1.10),scale))
 # The existing real left thick-end masonry forms a bonded gate-to-tower
 # spur. The right existing module becomes a low returned courtyard wall
 # meeting rear hall and portal. No second mesh or stretch of texture UV:
 # existing facade uses world triplanar physical material scale.
 add_transform(rows,left,box_fit(left,Vector3(.30,.88,.44),Vector3(-.67,.011,1.02),scale))
 add_transform(rows,right,box_fit(right,Vector3(.28,.88,1.00),Vector3(.63,.011,.57),scale))
 apply_transforms(rows,"after")
 var hall_box:=world_holder_box(h,hall);var tower_box:=world_holder_box(h,tower);var gate_box:=world_holder_box(h,gate)
 var left_box:=world_holder_box(h,left);var right_box:=world_holder_box(h,right)
 var valid:bool=hall_box.end.z+.22<gate_box.position.z and not intersects_xz(tower_box,gate_box) and not intersects_xz(tower_box,right_box) and absf(hall_box.position.y)<.005 and absf(tower_box.position.y)<.005
 var joints:Dictionary={}
 if valid:
  # Require actual interface intersections on intended structural
  # seams only. No disconnected gateway accepted by envelope proxy.
  for pair:Array in [[hall,tower,"hall_tower"],[tower,left,"tower_left_return"],[left,gate,"left_return_gate"],[gate,right,"gate_right_return"],[right,hall,"right_return_hall"]]:
   var m1:MeshInstance3D=pair[0];var m2:MeshInstance3D=pair[1]
   var evidence:Dictionary=joint_witness(m1,m2)
   if evidence.is_empty():valid=false;compound_failure="actual disconnected masonry joint "+str(pair[2]);break
   joints[pair[2]]=evidence
 var samples:=0;var surfaces:=0
 if valid:
  # No cache proxy, genuine triangle vs authorized physical map cells
  # for each transformed component and each actual gable face.
  for node:Node in h.find_children("*","MeshInstance3D",true,false):
   var m:=node as MeshInstance3D
   if m==r.old or m.mesh==null:continue
   if not fit(v,site,m):
    valid=false;compound_failure="new compound projected outside actual paid polygon: "+str(m.name);break
   samples+=int(m.mesh.get_faces().size()/3)
   surfaces+=m.mesh.get_surface_count()
 apply_transforms(rows,"before")
 if not valid:
  if compound_failure.is_empty():compound_failure="actual hall/roof/portal court intersection"
  return r
 # Base source count and material identity untouched. Retain reversible
 # actual node transforms only; no new meshes, materials or draw surfaces.
 r.compound=rows
 r.compound_facts={"old_hall":str(old_hall),"new_hall":str(hall_box),"old_tower":str(old_tower),"new_tower":str(tower_box),"open_court_depth":gate_box.position.z-hall_box.end.z,"real_joint_witnesses":joints,"triangle_count":samples,"draw_surfaces":surfaces,"occupied_cells":site.get("legacy_pad",false)}
 qualified_count+=1
 return r

func switch(r:Dictionary,on:bool):
 if r.has("compound") and bool(r.active)!=on:
  apply_transforms(r.compound,"after" if on else "before")
 super.switch(r,on)
