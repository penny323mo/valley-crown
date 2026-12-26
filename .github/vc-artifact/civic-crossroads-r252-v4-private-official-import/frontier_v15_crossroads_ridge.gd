extends RefCounted
## R132 Crossroads-only visual landform. No model mutation, blockers,
## collision shapes, visibility sources or remembered ridge geometry.
const Map=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const Model=preload("res://frontier_v15_civic_crossroads_match.gd")
const MaterialShader=preload("res://frontier_v15_crossroads_ridge.gdshader")
const CELL:float=.85
const RiverwoodModel=preload("res://frontier_v23_crossroads_riverwood_match.gd")
const RiverGeometry=preload("res://frontier_riverwood_geometry_v1.gd")
const LIMITS:Dictionary={2:1188,4:1800,6:3564}
const SQ:Array[Vector2i]=[Vector2i(-1,-1),Vector2i(1,-1),Vector2i(1,1),Vector2i(-1,1)]
const HX:Array[Vector2i]=[Vector2i(0,-2),Vector2i(1,-1),Vector2i(1,1),Vector2i(0,2),Vector2i(-1,1),Vector2i(-1,-1)]
var node:MeshInstance3D
var material:ShaderMaterial
var authority:ImageTexture
var layout
var mask:Dictionary={}
var cells:Array[Vector2i]=[]
var depth:Dictionary={}
var vertices:Dictionary={}
var acc:Dictionary={}
var face_rows:Array=[]
var authority_bytes:=PackedByteArray()
var last_sight:=PackedByteArray()
var last_tick:int=-1
var metrics:Dictionary={}
var reason:String=""
var riverwood_added:Array[Vector2i]=[]
func exact_private_riverwood(v)->bool:
 return v!=null and v.sim!=null and v.sim.get_script()==RiverwoodModel and v.sim.riverwood_enabled() and v.sim.players.size()==4
func eligible(v)->bool:
 return v!=null and v.sim!=null and not v.title_active and not v.staff_overview and (preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(v.sim) or exact_private_riverwood(v)) and v.sim.openlands_enabled() and v.sim.roster_enabled() and v.sim.map.get_script()==Map and v.sim.map.mirror_layout_id==Map.OPENLANDS_IDS.get(v.sim.players.size(),"") and LIMITS.has(v.sim.players.size())
func center_key(c:Vector2i)->Vector2i:
 return Vector2i(2*c.x+c.y,3*c.y) if layout.hex else c*2
func position(key:Vector2i)->Vector2:
 return Vector2(float(key.x)*CELL*.5,float(key.y)*CELL*(.5/sqrt(3.) if layout.hex else .5))
func height_at(key:Vector2i,d:float)->float:
 if d<=0.:return 0.
 var p:=position(key)
 var variation:float=.84+.13*sin(p.x*.23+p.y*.16)+.10*cos(p.y*.34-p.x*.13)
 # Broad weathered shoulders and linked crest/saddle; no per-cell noise.
 return 3.45*smoothstep(0.,6.7,d)*variation
func key_offsets()->Array[Vector2i]:
 return HX if layout.hex else SQ
func physical(key:Vector2i,d:float)->Vector3:
 var p:=position(key);return Vector3(p.x,height_at(key,d)+.018,p.y)
func audit_mask()->bool:
 if layout==null or layout.get_script()!=Map or not LIMITS.has(layout.player_count):return false
 mask=layout.crossroads_ridges.duplicate()
 if mask.size()!=LIMITS[layout.player_count]+riverwood_added.size():reason="exact immutable ridge size mismatch "+str([mask.size(),LIMITS[layout.player_count],riverwood_added.size()]);return false
 if not riverwood_added.is_empty():
  if layout.highland_cells.size()!=riverwood_added.size() or not riverwood_added.all(func(c):return layout.highland_cells.has(c) and mask.has(c)):reason="exact measured Riverwood relief mask mismatch";return false
 cells.clear()
 for c:Vector2i in mask:
  if not bool(mask[c]) or layout.distance(c)>=layout.radius or layout.can_walk(c) or layout.static_solid[layout.index(c)]!=1 or layout.artery_cells.has(c):reason="ridge authority";return false
  if layout.district_cells.any(func(d):return d.has(c)):reason="ridge invades legal home district";return false
  if int(layout.stock_cover.get(layout.index(c),0))>0:reason="ridge overlaps stock";return false
  cells.append(c)
 cells.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
 return true
func build_geometry(map)->ArrayMesh:
 layout=map;depth.clear();vertices.clear();acc.clear();face_rows.clear();metrics.clear()
 if not audit_mask():return null
 var dirs:Array=layout.HEX_DIRS if layout.hex else layout.SQUARE_DIRS
 var queue:Array[Vector2i]=[]
 for c:Vector2i in cells:
  if dirs.any(func(d):return not mask.has(c+d)):
   depth[c]=1;queue.append(c)
 var at:int=0
 while at<queue.size():
  var c:Vector2i=queue[at];at+=1
  for d:Vector2i in dirs:
   var q:Vector2i=c+d
   if not mask.has(q) or depth.has(q):continue
   depth[q]=int(depth[c])+1;queue.append(q)
 if depth.size()!=mask.size():reason="disconnected boundary depth";return null
 var corners:Dictionary={}
 var offsets:=key_offsets()
 for c:Vector2i in cells:
  var mid:=center_key(c);var d:float=float(depth[c])-.45
  vertices[mid]=physical(mid,d)
  for offset:Vector2i in offsets:
   var k:=mid+offset;var record:Vector2=corners.get(k,Vector2.ZERO)
   corners[k]=record+Vector2(d,1.)
 var expected:float=3. if layout.hex else 4.
 var outer:int=0
 for k:Vector2i in corners:
  var row:Vector2=corners[k]
  var d:float=maxf(0.,row.x/row.y-.35) if row.y==expected else 0.
  if row.y!=expected:outer+=1
  vertices[k]=physical(k,d)
 # Build every top triangle in its convex authorized polygon; outer shared
 # corners return exactly to ground, no slab side or terrain spill.
 for c:Vector2i in cells:
  var mid:=center_key(c)
  for j:int in offsets.size():
   var k1:Vector2i=mid+offsets[j];var k2:Vector2i=mid+offsets[(j+1)%offsets.size()]
   var a:Vector3=vertices[mid];var b:Vector3=vertices[k1];var e:Vector3=vertices[k2]
   var normal:Vector3=-(b-a).cross(e-a)
   if normal.y<=.00001:reason="degenerate/upwind top";return null
   for k:Vector2i in [mid,k1,k2]:acc[k]=Vector3(acc.get(k,Vector3.ZERO))+normal
   face_rows.append([c,mid,k1,k2])
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 var top:float=0.
 for face:Array in face_rows:
  var c:Vector2i=face[0];var cell_uv:Vector2=(Vector2(c)+Vector2.ONE*(float(layout.radius)+.5))/float(layout.width)
  for k:Vector2i in [face[1],face[2],face[3]]:
   var p:Vector3=vertices[k];var n:Vector3=Vector3(acc[k]).normalized()
   top=maxf(top,p.y)
   var slope:float=clampf(1.-n.y,0.,1.)
   var rock:float=smoothstep(.16,.58,slope)*.82+smoothstep(.60,2.8,p.y)*.36
   st.set_normal(n);st.set_color(Color(clampf(rock,0.,1.),smoothstep(.15,1.,p.y),0.,1.))
   st.set_uv(Vector2(p.x,p.z));st.set_uv2(cell_uv);st.add_vertex(p)
 st.generate_tangents();st.index()
 var m:=st.commit()
 if m==null or m.get_surface_count()!=1 or face_rows.size()!=mask.size()*offsets.size() or top<1.5 or top>4.1:reason="ridge complexity or crest bound";return null
 metrics={"cells":mask.size(),"triangles":face_rows.size(),"shared_vertices":vertices.size(),"exterior_corners":outer,"peak_m":top,"surfaces":1}
 # Release transient builder arrays after the actual mesh exists.
 depth.clear();vertices.clear();acc.clear();face_rows.clear()
 return m
func mount(v)->bool:
 retire()
 if not eligible(v) or not is_instance_valid(v.world) or not v.world.global_transform.is_equal_approx(Transform3D.IDENTITY):reason="typed view/world scope";return false
 if exact_private_riverwood(v):
  riverwood_added=RiverGeometry.cells(RiverGeometry.LAYOUTS[4].relief)
  if riverwood_added.size()!=1304:reason="exact measured Riverwood relief count";return false
 var m:=build_geometry(v.sim.map)
 if m==null:return false
 var rock_d:=load("res://art/landscape/photo-ore-cluster_boulder_01_diff_1k.jpg") as Texture2D
 var rock_n:=load("res://art/landscape/photo-ore-cluster_boulder_01_nor_gl_1k.jpg") as Texture2D
 var rock_a:=load("res://art/landscape/photo-ore-cluster_boulder_01_arm_1k.jpg") as Texture2D
 # Keep the exact ridge geometry/material scope and authority; use the same
 # licensed meadow photograph as surrounding Civic Crossroads turf for its
 # mineral/vegetated skirt instead of the previous warm forest-floor photo.
 var ground:=load("res://art/civic/meadow_photo.jpg") as Texture2D
 if rock_d==null or rock_n==null or rock_a==null or ground==null:reason="licensed textures unavailable";return false
 authority_bytes.resize(layout.width*layout.width);authority_bytes.fill(0)
 authority=ImageTexture.create_from_image(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_R8,authority_bytes))
 if authority==null:return false
 material=ShaderMaterial.new();material.shader=MaterialShader
 material.set_shader_parameter("visible_cells",authority)
 material.set_shader_parameter("rock_diff",rock_d);material.set_shader_parameter("rock_normal",rock_n);material.set_shader_parameter("rock_arm",rock_a);material.set_shader_parameter("soil_diff",ground)
 node=MeshInstance3D.new();node.name="CrossroadsActualRidge";node.mesh=m;node.material_override=material
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.visible=false;v.world.add_child(node)
 last_tick=-1;last_sight.clear()
 refresh(v)
 return true
func refresh(v)->void:
 if not is_instance_valid(node):return
 if not eligible(v) or v.sim.map!=layout or mask!=layout.crossroads_ridges:
  retire();return
 if last_tick==v.sim.ticks and last_sight==v.sight_now:return
 last_tick=v.sim.ticks;last_sight=v.sight_now.duplicate()
 var next:=PackedByteArray();next.resize(layout.width*layout.width);next.fill(0)
 var count:int=0
 for c:Vector2i in cells:
  if v.visible_now(c) and v.sim._visible(v.seat,c):
   next[layout.index(c)]=255;count+=1
 if next!=authority_bytes:
  authority.update(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_R8,next))
  authority_bytes=next
 node.visible=count>0
 metrics["actual_current_cells"]=count
func retire()->void:
 if is_instance_valid(node):
  node.hide();node.queue_free()
 node=null;material=null;authority=null;layout=null;riverwood_added.clear()
 last_tick=-1;last_sight.clear();authority_bytes.clear()
