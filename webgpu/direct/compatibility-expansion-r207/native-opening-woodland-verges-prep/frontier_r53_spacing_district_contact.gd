extends RefCounted
## Current-visible static geometry grounding; never simulation / collision.
const Ground=preload("res://frontier_v14_civic_product_district_ground.gdshader")
const SUB=3
const KERNEL=.55
var material:ShaderMaterial
var texture:ImageTexture
var authority:ImageTexture
var authority_bytes:PackedByteArray
var last_explored:PackedByteArray
var combined_authority:PackedByteArray
var sparse_cache:Dictionary={}
var authority_uploads:=0
var last_cached_sources:=0
var last_new_sources:=0
var previous_shader:Shader
var parameters:Dictionary={}
var signature:Array=[]
var has_signature:=false
var uploads:=0
var shade:PackedByteArray
var last_sources:=0
var last_points:=0
var last_cpu_usec:=0
var last_source_usec:=0
var last_tick:=-1
var last_sight:PackedByteArray
var layout
var cell_size:float
var failure:=""
static func current(view,c:Vector2i)->bool:
 return view.visible_now(c) and view.sim._visible(view.seat,c)
static func full(view,cells:Array)->bool:
 if cells.is_empty():return false
 for c:Vector2i in cells:
  if not current(view,c):return false
 return true
func mount(view)->bool:
 if not preload("res://frontier_r51_spacing_scope.gd").active_view(view) or not view.sim.openlands_enabled():return false
 layout=view.sim.map;cell_size=view.CELL
 if layout.landscape_profile!="plain" or not view.terrain_art.paid_court_enabled:return false
 var land:=view.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 if land==null or not land.material_override is ShaderMaterial:return false
 material=land.material_override as ShaderMaterial;previous_shader=material.shader
 for u:Dictionary in material.shader.get_shader_uniform_list():
  var value:Variant=material.get_shader_parameter(u.name)
  if value!=null:parameters[u.name]=value
 var im:=Image.create_empty(layout.width*SUB,layout.width*SUB,false,Image.FORMAT_RGBA8);im.fill(Color(0.,0.,0.,0.))
 var auth:=Image.create_empty(layout.width,layout.width,false,Image.FORMAT_RG8);auth.fill(Color.BLACK)
 texture=ImageTexture.create_from_image(im);authority=ImageTexture.create_from_image(auth)
 var floor:=load("res://art/landscape/forest.jpg") as Texture2D
 if texture==null or authority==null or floor==null:return false
 material.shader=Ground
 for k:String in parameters:material.set_shader_parameter(k,parameters[k])
 for k:String in parameters:
  if material.get_shader_parameter(k)!=parameters[k]:
   failure="actual ground shader parameter mismatch "+k;restore();return false
 material.set_shader_parameter("paid_court_atlas",texture)
 material.set_shader_parameter("paid_court_authority",authority)
 material.set_shader_parameter("highland_soil",floor)
 material.set_shader_parameter("district_landscape",true)
 material.set_shader_parameter("district_contact_enabled",true)
 return true
func restore()->void:
 if material==null or previous_shader==null:return
 material.shader=previous_shader
 for k:String in parameters:material.set_shader_parameter(k,parameters[k])
func _meshes(root:Node3D,from_stock:bool)->Array:
 var nodes:Array[Node]=root.find_children("*","MeshInstance3D",true,false)
 if root is MeshInstance3D:nodes.push_front(root)
 var records:Array=[]
 for n:Node in nodes:
  var mi:=n as MeshInstance3D
  if mi.mesh==null or mi.layers==0 or not mi.is_visible_in_tree():continue
  if mi.name in ["FoundationContact","WornDoorApron","WornDoorApronMesh","StrongholdStoneCourt","PrecinctGround"]:continue
  records.append({"mesh":mi.mesh,"transform":mi.global_transform,"stock":from_stock})
 return records
func sources(view)->Array:
 var out:Array=[]
 if view.staff_overview:return out
 for key:int in view.keep_views:
  var p:Dictionary=view.sim.players[key]
  # Authorize actual center and entire keep footprint BEFORE current hp
  # or reading actual current visible mesh.
  if not current(view,p.keep):continue
  var cells:Array=view.sim.civic_keep_footprint(key)
  if not full(view,cells) or p.hp<=0.:continue
  var holder:Node3D=view.keep_views[key]
  var real:=holder.get_node_or_null("LicensedCompleteCastle") as Node3D
  if real==null or not real.is_visible_in_tree():continue
  out.append({"id":"keep:"+str(key),"kind":"keep","center":view.where(p.keep),"inverse":real.global_transform.affine_inverse(),"cells":cells,"parts":_meshes(real,false)})
 for id:int in view.facilities:
  if id<0 or id>=view.sim.sites.size():continue
  var s:Dictionary=view.sim.sites[id]
  if not current(view,s.pos):continue
  if not s.done or s.hp<=0. or s.get("ruined",false):continue
  var cells:Array=view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
  if not full(view,cells):continue
  var root:Node3D=view.facilities[id].model
  if root==null or not root.is_visible_in_tree():continue
  out.append({"id":"paid:"+str(id),"kind":s.kind,"center":view.where(s.pos),"inverse":root.global_transform.affine_inverse(),"cells":cells,"parts":_meshes(root,false)})
 for id:int in view.resource_views:
  var s:Dictionary=view.sim.stock[id]
  if not current(view,s.pos) or s.kind!=1 or not view.sim.map.stock_mask.has(s.pos):continue
  var cells:Array=view.sim.map.stock_mask[s.pos]
  if not full(view,cells) or s.left<=0:continue
  # Exact original qualified mature photo wood only, not fallback decor;
  # use actual currently mounted geometry and only its bark surface.
  for piece:Node in view.resource_views[id]:
   if not piece is MeshInstance3D or not piece.has_meta("belt_photo_mesh") or not piece.is_visible_in_tree() or piece.mesh!=piece.get_meta("belt_photo_mesh"):continue
   out.append({"id":"wood:"+str(id),"kind":"wood","center":view.where(s.pos),"inverse":piece.global_transform.affine_inverse(),"cells":cells,"parts":_meshes(piece,true)})
 out.sort_custom(func(a,b):return a.id<b.id)
 return out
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
  var m:Mesh=row.mesh;var t:Transform3D=row.transform
  var normal_basis:=t.basis.inverse().transposed()
  # Scan only actual low mesh vertices. Strip horizontal pad geometry:
  # real contact geometry is vertical/bark and below 0.44 world units.
  for i:int in (1 if row.stock else m.get_surface_count()):
   if m is ArrayMesh and (m as ArrayMesh).surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
   var a:Array=m.surface_get_arrays(i)
   if a.is_empty() or a[Mesh.ARRAY_VERTEX]==null or a[Mesh.ARRAY_NORMAL]==null:continue
   var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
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
func r207_woodland_floor(item:Dictionary,mask:Dictionary,low:Vector2i,high:Vector2i,bytes:Dictionary)->int:
 # Current-only source rows already require entire actual wood stock
 # footprint, live quantity and visible native original/HD photo mesh.
 # Broaden the old isolated contact spots into one coherent leaf-litter
 # carpet under the ACTUAL authored canopy; no extra terrain or stock.
 if layout.hex or item.kind!="wood" or item.parts.is_empty():return 0
 var minp:=Vector2(INF,INF)
 var maxp:=Vector2(-INF,-INF)
 for row:Dictionary in item.parts:
  var box:AABB=row.mesh.get_aabb()
  for k:int in range(8):
   var world:Vector3=row.transform*box.get_endpoint(k)
   minp=minp.min(Vector2(world.x,world.z));maxp=maxp.max(Vector2(world.x,world.z))
 if not minp.is_finite() or not maxp.is_finite():return 0
 var radius:Vector2=(maxp-minp)*.5
 if minf(radius.x,radius.y)<.30:return 0
 radius*=.88
 var center:Vector2=(minp+maxp)*.5
 var size:int=layout.width*SUB
 var start:Vector2i=(low+Vector2i.ONE*layout.radius)*SUB
 var finish:Vector2i=(high+Vector2i.ONE*layout.radius+Vector2i.ONE)*SUB
 var count:int=0
 for y:int in range(maxi(0,start.y),mini(size,finish.y)):
  for x:int in range(maxi(0,start.x),mini(size,finish.x)):
   var p:Vector2=_world(Vector2(x+.5,y+.5)/SUB-Vector2.ONE*(layout.radius+.5))
   var cell:Vector2i=_cell(p)
   if not mask.has(cell):continue
   # Exact current authorized mask remains hard. Feather from each
   # exposed internal edge, no square forest footprint border.
   var local:Vector2=_axis(p)-Vector2(cell)
   var edge:float=1.
   for d:Vector2i in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1)]:
    if mask.has(cell+d):continue
    edge=minf(edge,smoothstep(0.,.34,.5-local.dot(Vector2(d))))
   var relative:Vector2=(p-center)/radius
   var ragged:float=.90+.10*sin(p.x*3.1+p.y*1.7)*cos(p.y*2.3-p.x*.66)
   var coverage:float=(1.-smoothstep(.48,ragged,relative.length()))*edge
   if coverage<=.005:continue
   var at:int=(y*size+x)*4+2
   bytes[at]=maxi(int(bytes.get(at,0)),roundi(coverage*193.))
   count+=1
 return count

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
 if item.kind=="wood":
  var floor_samples:int=r207_woodland_floor(item,mask,low,high,bytes)
  return {"bytes":bytes,"points":points.size(),"r207_wood_floor_samples":floor_samples}
 if item.kind=="keep":
  var yard:=keep_yard_sparse(item,mask,low,high,bytes)
  return {"bytes":bytes,"points":points.size(),"keep_courtyard":yard.ok,"r89_earth_samples":yard.earth,"r89_stone_samples":yard.stone}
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
func upload_authority(view):
 combined_authority=edge_mask(view.sight_then)
 authority.update(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_RG8,combined_authority))
 last_explored=view.sight_then.duplicate();authority_uploads+=1
func refresh(view)->bool:
 if material==null or texture==null:return false
 # Model static contacts can change only on a simulation tick; also
 # observe exact view authority bytes so an unchanged tick never hides
 # a sight change. Pan/selection/idle render frames skip all geometry.
 if int(view.sim.ticks)==last_tick and last_sight==view.sight_now:return true
 last_tick=int(view.sim.ticks);last_sight=view.sight_now.duplicate()
 var collect_start:=Time.get_ticks_usec()
 var items:=sources(view);last_source_usec=Time.get_ticks_usec()-collect_start
 if has_signature and signature==items:
  if last_explored!=view.sight_then:upload_authority(view)
  return true
 var start:=Time.get_ticks_usec()
 shade=bake(items);last_cpu_usec=Time.get_ticks_usec()-start
 var size:int=layout.width*SUB
 texture.update(Image.create_from_data(size,size,false,Image.FORMAT_RGBA8,shade))
 upload_authority(view)
 signature=items;has_signature=true;uploads+=1;last_sources=items.size()
 return true

# Exact physical polygon support from Precinct.cell_mesh exterior segments.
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
func keep_yard_sparse(item:Dictionary,mask:Dictionary,low:Vector2i,high:Vector2i,bytes:Dictionary)->Dictionary:
 var edges:=keep_boundary(mask)
 if edges.is_empty():return {"ok":false,"earth":0,"stone":0}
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
   var rim:=smoothstep(.03,.86,dist)
   var delta:=p-Vector2(item.center.x,item.center.z)
   var basis:Basis=item.inverse.affine_inverse().basis
   var forward3:Vector3=basis.z.normalized()
   var forward:=Vector2(forward3.x,forward3.z).normalized()
   var side:=Vector2(forward.y,-forward.x)
   var local_world:=Vector2(delta.dot(side),delta.dot(forward))
   # Broad worn working oval around actual keep; the real entry lane is
   # narrower and asymmetrical, not a full beige paved square. Physical
   # 0.85m cell support and exact nearest authority remain unchanged.
   var breakup:=.13*sin(p.x*1.57+p.y*.64)+.078*cos(p.y*2.04-p.x*.38)
   var oval:=Vector2(local_world.x/2.76,local_world.y/2.43).length()
   var court:=1.-smoothstep(.54,1.10,oval+breakup)
   var entry_width:=lerpf(.86,.53,smoothstep(1.1,3.45,local_world.y))
   var entry_side:=1.-smoothstep(entry_width*.48,entry_width,absf(local_world.x)+breakup*.23)
   var entry_ahead:=smoothstep(.68,1.28,local_world.y)*(1.-smoothstep(3.02,3.69,local_world.y))
   var earth:=maxf(court,entry_side*entry_ahead)
   var patch:=.88+.08*sin(p.x*2.13+p.y*.87)*cos(p.y*1.46-p.x*.55)
   var packed_earth:=roundi(255.*rim*earth*patch*.81)
   # Same authored source stone: local small gate threshold only. Most
   # visible courtyard/road edge now uses actual original 2K worn track.
   var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)
   var sideways:=1.-smoothstep(.34,.73+(.08*sin(local.z*2.3)),absf(local.x))
   var ahead:=smoothstep(.60,1.35,local.z)*(1.-smoothstep(1.95,2.65,local.z))
   var gate_stone:=roundi(255.*rim*sideways*ahead*.76)
   var at:=(y*size+x)*4
   if packed_earth>0:bytes[at+1]=maxi(int(bytes.get(at+1,0)),packed_earth);earthen+=1
   if gate_stone>0:bytes[at+3]=maxi(int(bytes.get(at+3,0)),gate_stone);stone+=1
 return {"ok":earthen>0 and stone>0,"earth":earthen,"stone":stone}
# Only an uploaded exact current source may retire the original plinth.
func courtyard_ready(seat_id:int)->bool:
 if not has_signature or material==null or material.shader!=Ground or texture==null or authority==null:return false
 var cached:Dictionary=sparse_cache.get("keep:"+str(seat_id),{})
 return not cached.is_empty() and bool(cached.sparse.get("keep_courtyard",false))
