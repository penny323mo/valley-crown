extends RefCounted
const SUB=3
const KERNEL=.55
var layout
var cell_size:float
var authority_bytes:PackedByteArray
var sparse_cache:Dictionary={}
var last_cached_sources:=0
var last_new_sources:=0
var last_points:=0
static func current(view,c:Vector2i)->bool:
 return view.visible_now(c) and view.sim._visible(view.seat,c)

static func full(view,cells:Array)->bool:
 if cells.is_empty():return false
 for c:Vector2i in cells:
  if not current(view,c):return false
 return true

func _axis(p:Vector2)->Vector2:
 var w:=p/cell_size
 if not layout.hex:return w
 var r:=w.y/.8660254038
 return Vector2(w.x-.5*r,r)

func _world(a:Vector2)->Vector2:
 return Vector2(a.x+.5*a.y,.8660254038*a.y)*cell_size if layout.hex else a*cell_size

func _cell(p:Vector2)->Vector2i:
 var a:=_axis(p)
 if not layout.hex:return Vector2i(roundi(a.x),roundi(a.y))
 var s:=-a.x-a.y;var v:=Vector3(roundf(a.x),roundf(a.y),roundf(s));var d:=(v-Vector3(a.x,a.y,s)).abs()
 if d.x>d.y and d.x>d.z:v.x=-v.y-v.z
 elif d.y>d.z:v.y=-v.x-v.z
 return Vector2i(int(v.x),int(v.y))

func _point_points(parts:Array,mask:Dictionary)->Dictionary:
 var out:Dictionary={}
 for row:Dictionary in parts:
  var t:Transform3D=row.transform
  var normal_basis:=t.basis.inverse().transposed()
  # Exactly same ordered vertex/normal surfaces, captured from genuine
  # reference donor only. No Mesh, material, rendering RID or node required.
  for a:Dictionary in row.cpu_surfaces:
   var verts:PackedVector3Array=a.vertices;var normals:PackedVector3Array=a.normals
   if verts.size()!=normals.size():continue
   for n:int in verts.size():
    var w:Vector3=t*verts[n]
    if w.y<-.05 or w.y>.44:continue
    var normal:Vector3=(normal_basis*normals[n]).normalized()
    if absf(normal.y)>.70:continue
    var xz:=Vector2(w.x,w.z)
    if not mask.has(_cell(xz)):continue
    var axy:Vector2=(_axis(xz)+Vector2.ONE*(layout.radius+.5))*SUB
    var px:=Vector2i(floori(axy.x),floori(axy.y))
    # Quantized unique contact points, not raw vertex density.
    out[px]=true
 return out

func source_sparse(item:Dictionary)->Dictionary:
 var size:int=layout.width*SUB
 var bytes:Dictionary={}
 var mask:Dictionary={}
 var low:Vector2i=item.cells[0];var high:Vector2i=low
 for c:Vector2i in item.cells:
  mask[c]=true;low=low.min(c);high=high.max(c)
 var points:=_point_points(item.parts,mask)
 for px:Vector2i in points:
  var center:=_world((Vector2(px)+Vector2(.5,.5))/SUB-Vector2.ONE*(layout.radius+.5))
  for dy:int in range(-5,6):
   for dx:int in range(-5,6):
    var q:=px+Vector2i(dx,dy)
    if q.x<0 or q.y<0 or q.x>=size or q.y>=size:continue
    var w:=_world((Vector2(q)+Vector2(.5,.5))/SUB-Vector2.ONE*(layout.radius+.5))
    if not mask.has(_cell(w)):continue
    var v:=1.-smoothstep(.10,.68,center.distance_to(w))
    var at:=(q.y*size+q.x)*4
    bytes[at]=maxi(int(bytes.get(at,0)),roundi(v*255.))
    if item.kind=="wood":
     var floor:=1.-smoothstep(.35,1.27,center.distance_to(w))
     bytes[at+2]=maxi(int(bytes.get(at+2,0)),roundi(floor*255.))
 # Rounded genuine occupied working surface around actual authentic
 # building front, never a new road, building or terrain obstacle.
 # Existing farm crops and native keep court are unchanged, only true
 # contact texture. All four channels share exact paid mask authorization.
 if item.kind=="keep":
  var yard:=keep_yard_sparse(item,mask,low,high,bytes)
  return {"bytes":bytes,"points":points.size(),"keep_courtyard":yard}
 if item.kind not in ["housing","siege_workshop","barracks","stable","market","storehouse"]:return {"bytes":bytes,"points":points.size()}
 var start:Vector2i=(low+Vector2i.ONE*layout.radius-Vector2i.ONE)*SUB
 var end:Vector2i=(high+Vector2i.ONE*layout.radius+Vector2i.ONE*2)*SUB
 for y:int in range(maxi(0,start.y),mini(size,end.y)):
  for x:int in range(maxi(0,start.x),mini(size,end.x)):
   var p:=_world((Vector2(x+.5,y+.5))/SUB-Vector2.ONE*(layout.radius+.5))
   if not mask.has(_cell(p)):continue
   var relative:=p-Vector2(item.center.x,item.center.z)
   var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)
   var radial:=0.
   var cover:=0.
   var is_stone:=false
   if item.kind=="housing":
    # Actual fixed-yaw front arch +Z, model width2.13m depth1.89m.
    radial=Vector2(relative.x/1.28,(relative.y-.36)/1.10).length()
   elif item.kind=="siege_workshop":
    # Actual source Smithy open forge on +X, real wide canopy.
    radial=Vector2((relative.x-.30)/2.03,relative.y/1.23).length()
   elif item.kind=="barracks":
    radial=Vector2(local.x/1.60,(local.z-.46)/1.32).length();is_stone=true
   elif item.kind=="stable":
    radial=Vector2(local.x/1.98,(local.z-.48)/1.24).length()
   else:
    radial=Vector2(relative.x/1.75,relative.y/1.28).length();is_stone=true
   var edge:=.90+.09*sin(p.x*2.31+p.y*1.73)*cos(p.y*2.13-p.x*.73)
   cover=1.-smoothstep(.42,edge,radial)
   var at:=(y*size+x)*4+(3 if is_stone else 1)
   bytes[at]=maxi(int(bytes.get(at,0)),roundi(cover*255.))
 return {"bytes":bytes,"points":points.size()}

func bake(items:Array)->PackedByteArray:
 var size:int=layout.width*SUB
 var bytes:=PackedByteArray();bytes.resize(size*size*4);bytes.fill(0)
 authority_bytes.resize(layout.width*layout.width);authority_bytes.fill(0)
 last_points=0;last_cached_sources=0;last_new_sources=0
 var next_cache:Dictionary={}
 for item:Dictionary in items:
  for c:Vector2i in item.cells:authority_bytes[layout.index(c)]=255
  var old:Dictionary=sparse_cache.get(item.id,{})
  var sparse:Dictionary={}
  if not old.is_empty() and old.item==item:
   sparse=old.sparse;last_cached_sources+=1
  else:
   sparse=source_sparse(item);last_new_sources+=1
  last_points+=int(sparse.points)
  next_cache[item.id]={"item":item,"sparse":sparse}
  for at:int in sparse.bytes:
   var value:int=sparse.bytes[at]
   if value>0:bytes[at]=maxi(bytes[at],value)
 sparse_cache=next_cache
 return bytes

func edge_mask(explored:PackedByteArray)->PackedByteArray:
 # Public explored mask exact, same neighbor directions as shader.
 # Only affected when a new legally remembered cell appears.
 var packed:=PackedByteArray();packed.resize(layout.width*layout.width*2);packed.fill(0)
 var dirs:Array=[Vector2i(1,0),Vector2i(0,1),Vector2i(-1,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,-1)] if layout.hex else [Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(-1,-1),Vector2i(-1,1),Vector2i(1,-1),Vector2i(1,1)]
 for i:int in explored.size():
  packed[i*2]=authority_bytes[i] if i<authority_bytes.size() else 0
  if explored[i]==0:continue
  var c:Vector2i=layout.decode(i)
  if layout.distance(c)>=layout.radius:continue
  var bits:=0
  for j:int in dirs.size():
   var q:Vector2i=c+dirs[j]
   if layout.distance(q)>=layout.radius or explored[layout.index(q)]==0:bits=bits|(1<<j)
  packed[i*2+1]=bits
 return packed

func keep_boundary(mask:Dictionary)->Array:
 var edges:Array=[]
 var n:int=6 if layout.hex else 4
 var phase:float=PI/6. if layout.hex else PI/4.
 var radius:float=cell_size/sqrt(3.) if layout.hex else cell_size/sqrt(2.)
 for c:Vector2i in mask:
  var center:Vector2=_world(Vector2(c))
  for j:int in n:
   var a:float=phase+TAU*float(j)/n
   var b:float=phase+TAU*float(j+1)/n
   var v0:=center+Vector2(cos(a),sin(a))*radius
   var v1:=center+Vector2(cos(b),sin(b))*radius
   var mid:Vector2=(v0+v1)*.5
   var neighbor:=_cell(mid+(mid-center).normalized()*.04)
   if not mask.has(neighbor):edges.append([v0,v1])
 return edges

func keep_yard_sparse(item:Dictionary,mask:Dictionary,low:Vector2i,high:Vector2i,bytes:Dictionary)->bool:
 var edges:=keep_boundary(mask)
 if edges.is_empty():return false
 var size:int=layout.width*SUB
 var start:Vector2i=(low+Vector2i.ONE*layout.radius-Vector2i.ONE)*SUB
 var finish:Vector2i=(high+Vector2i.ONE*layout.radius+Vector2i.ONE*2)*SUB
 var earthen:=0;var stone:=0
 for y:int in range(maxi(0,start.y),mini(size,finish.y)):
  for x:int in range(maxi(0,start.x),mini(size,finish.x)):
   var p:=_world((Vector2(x+.5,y+.5))/SUB-Vector2.ONE*(layout.radius+.5))
   if not mask.has(_cell(p)):continue
   var dist:=INF
   for edge:Array in edges:
    dist=minf(dist,p.distance_to(Geometry2D.get_closest_point_to_segment(p,edge[0],edge[1])))
   var rim:=smoothstep(.07,.82,dist)
   var patch:=.81+.12*sin(p.x*2.13+p.y*.87)*cos(p.y*1.46-p.x*.55)
   var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)
   var packed_earth:=roundi(255.*rim*patch*.79)
   var sideways:=1.-smoothstep(.42,.95+(.12*sin(local.z*2.3)),absf(local.x))
   var ahead:=smoothstep(.60,1.35,local.z)*(1.-smoothstep(1.95,2.65,local.z))
   var gate_stone:=roundi(255.*rim*sideways*ahead*.67)
   var at:=(y*size+x)*4
   if packed_earth>0:bytes[at+1]=maxi(int(bytes.get(at+1,0)),packed_earth);earthen+=1
   if gate_stone>0:bytes[at+3]=maxi(int(bytes.get(at+3,0)),gate_stone);stone+=1
 return earthen>0 and stone>0
# Only an uploaded exact current source may retire the original plinth.
