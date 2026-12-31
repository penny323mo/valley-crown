extends RefCounted
## Contiguous actual branch-derived opaque inner crown, not billboard
## or detached geometric foliage. Retain exact existing bark and outer
## photo-needle surfaces; add a low-frequency linked irregular shell
## from measured original roots/whorls. True current stock mask only.
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Pine=preload("res://frontier_recovery_pine_grove.gd")
const PinePhotoDetail=preload("res://frontier_r93_pine_photo_detail.gd")
const PHOTO="res://art/landscape/pine_atlas.png"
const PATCHES:=[Vector2(92,119),Vector2(45,133),Vector2(110,177),Vector2(58,142),Vector2(73,114),Vector2(52,78),Vector2(118,106),Vector2(111,154)]
const ATLAS:=Vector2(209.,427.)
const SIDES:=8
static var cache:Dictionary={}
static var fit_cache:Dictionary={}
static var finish:StandardMaterial3D
static func material()->StandardMaterial3D:
 if finish!=null:return finish
 var tex:=PinePhotoDetail.photo()
 if tex==null:
  tex=load(PHOTO) as Texture2D
  if tex==null or tex.get_width()!=209 or tex.get_height()!=427:return null
 finish=StandardMaterial3D.new();finish.albedo_texture=tex
 finish.albedo_color=Color(.82,.87,.78);finish.vertex_color_use_as_albedo=true
 finish.roughness=.98;finish.metallic_specular=.035
 finish.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 return finish
static func index_at(a:PackedInt32Array,i:int)->int:return a[i] if not a.is_empty() else i
static func roots(source:ArrayMesh,ratio:float)->Array:
 var arrays:Array=source.surface_get_arrays(1)
 var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
 var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
 var n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
 var total:=ix.size() if not ix.is_empty() else p.size()
 if total%12!=0:return []
 var data:Array=[]
 for start:int in range(0,total,12):
  var ids:Array[int]=[]
  for i:int in 6:ids.append(index_at(ix,start+i))
  if p[ids[0]]!=p[ids[3]] or p[ids[2]]!=p[ids[4]] or absf(n[ids[0]].y)<.65:return []
  var center:Vector3=(p[ids[0]]+p[ids[1]])*.5
  var tip:Vector3=(p[ids[2]]+p[ids[5]])*.5
  center.y*=ratio;tip.y*=ratio
  var root:=Vector2(center.x,center.z)
  var idx:=-1
  for i:int in data.size():
   if root.distance_to(data[i].root)<.002:idx=i;break
  if idx<0:data.append({"root":root,"levels":[]});idx=data.size()-1
  var levels:Array=data[idx].levels
  var level:=-1
  for i:int in levels.size():
   if absf(levels[i].y-center.y)<.002:level=i;break
  if level<0:levels.append({"y":center.y,"tips":[]});level=levels.size()-1
  levels[level].tips.append(tip)
 for tree:Dictionary in data:
  var levels:Array=tree.levels;levels.sort_custom(func(a,b):return a.y<b.y)
  if levels.size()!=8:return []
  for level:Dictionary in levels:
   if level.tips.size() not in [4,5]:return []
 return data
static func vertex(st:SurfaceTool,p:Vector3,root:Vector2,patch:Vector2,shade:float):
 var radial:=Vector3(p.x-root.x,0.,p.z-root.y)
 var normal:Vector3=(radial.normalized()+Vector3.UP*.42).normalized() if radial.length_squared()>.0001 else Vector3.UP
 st.set_normal(normal);st.set_uv(patch/ATLAS);st.set_color(Color(shade,shade,shade));st.add_vertex(p)
static func face(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,root:Vector2,seed:int,shade:float):
 var center:Vector3=(a+b+c)/3.
 var outward:=Vector3(center.x-root.x,.02,center.z-root.y)
 var cross:Vector3=(b-a).cross(c-a)
 if cross.length_squared()<.000000001:return
 var patch:Vector2=PATCHES[posmod(seed,PATCHES.size())]
 vertex(st,a,root,patch+Vector2(.5,-1.5),shade)
 if (-cross).dot(outward)>=0.:
  vertex(st,b,root,patch+Vector2(-1.5,2.5),shade);vertex(st,c,root,patch+Vector2(2.5,2.5),shade)
 else:
  vertex(st,c,root,patch+Vector2(2.5,2.5),shade);vertex(st,b,root,patch+Vector2(-1.5,2.5),shade)
static func derive(source:ArrayMesh,old:ArrayMesh)->Dictionary:
 if source==null or old==null or source.get_surface_count()!=2 or old.get_surface_count()!=2:return {}
 var key:Array=[source,old]
 if cache.has(key):return cache[key]
 var ratio:float=old.get_aabb().end.y/maxf(source.get_aabb().end.y,.001)
 if ratio<.99 or ratio>1.25:return {}
 var trees:=roots(source,ratio)
 if trees.size() not in [5,7]:return {}
 var m:=material()
 if m==null:return {}
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(m)
 for t:int in trees.size():
  var tree:Dictionary=trees[t];var root:Vector2=tree.root
  var rings:Array=[]
  for li:int in tree.levels.size():
   var level:Dictionary=tree.levels[li];var tips:Array=level.tips
   tips.sort_custom(func(a,b):return atan2(a.z-root.y,a.x-root.x)<atan2(b.z-root.y,b.x-root.x))
   var ring:Array[Vector3]=[]
   for j:int in SIDES:
    var angle:=TAU*float(j)/SIDES+.12*float(t%3)
    var dir:=Vector2(cos(angle),sin(angle))
    var hit:=Vector2.ZERO;var found:=false
    for k:int in tips.size():
     var a:Vector3=tips[k];var b:Vector3=tips[(k+1)%tips.size()]
     var x:Variant=Geometry2D.segment_intersects_segment(root,root+dir*3.,Vector2(a.x,a.z),Vector2(b.x,b.z))
     if x!=null:hit=x;found=true;break
    if not found:return {}
    # True measured actual branch polygon, all crown vertices inside it.
    # Linked shell connects successive authored whorls; variable radius
    # follows real branches rather than identical regular cone slices.
    var r:Vector2=root.lerp(hit,.94+.025*sin(float(t*7+li*5+j*3)))
    var yy:float=level.y-.045+.025*sin(float(t*13+li*5+j*3))
    ring.append(Vector3(r.x,yy,r.y))
   rings.append(ring)
  # Bottom actual first branch shell boundary, top follows actual existing
  # skyline without any higher artificial leader.
  var first:Array=rings[0];var last:Array=rings[-1]
  var lower:=Vector3(root.x,maxf(.18,float(tree.levels[0].y)-.24),root.y)
  var upper:=Vector3(root.x,minf(old.get_aabb().end.y,float(tree.levels[-1].y)+.16),root.y)
  for j:int in SIDES:
   face(st,lower,first[(j+1)%SIDES],first[j],root,t*11+j,.65)
   face(st,upper,last[j],last[(j+1)%SIDES],root,t*17+j,.88)
  for li:int in rings.size()-1:
   var a:Array=rings[li];var b:Array=rings[li+1]
   for j:int in SIDES:
    var next:=(j+1)%SIDES
    var bend:float=.74+.12*float(li)/7.+.025*sin(float(t*8+li*3+j))
    face(st,a[j],a[next],b[next],root,t*13+li*9+j,bend)
    face(st,a[j],b[next],b[j],root,t*13+li*9+j+1,bend)
 st.index()
 var out:=ArrayMesh.new()
 var raw:Variant=old.get("_surfaces")
 if not raw is Array or raw.size()!=2:return {}
 out.set("_surfaces",raw)
 if out.get_surface_count()!=2 or out.get("_surfaces")!=raw:return {}
 st.commit(out)
 if out.get_surface_count()!=3 or out.get("_surfaces").slice(0,2)!=raw:return {}
 var oldbox:=old.get_aabb();var newbox:=out.get_aabb()
 if not oldbox.is_equal_approx(newbox):return {}
 var shell:=out.surface_get_arrays(2)
 var shell_faces:int=shell[Mesh.ARRAY_INDEX].size()/3
 if shell_faces<=0 or shell_faces>900:return {}
 var result={"mesh":out,"old":old,"roots":trees.size(),"shell_faces":shell_faces}
 cache[key]=result;return result
static func strict_shell(view,center:Vector2i,mesh:ArrayMesh)->bool:
 var mask:Array=view.sim.map.stock_mask[center]
 var relative:Array=[]
 for c:Vector2i in mask:relative.append(c-center)
 relative.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
 var key:Array=[mesh,view.sim.map.hex,str(relative)]
 if fit_cache.has(key):return fit_cache[key]
 var outside:Array=[]
 for c:Vector2i in view.sim.map.area(Vector2i.ZERO,5):
  if c in relative:continue
  var p:Vector2=view.sim.map.world_position(c,.85)
  var poly:Array[Vector2]=[]
  for v:Vector2 in Occupancy.vertices(view.sim.map):poly.append(p+v)
  var box:=Rect2(poly[0],Vector2.ZERO)
  for v:Vector2 in poly:box=box.expand(v)
  outside.append({"poly":poly,"box":box})
 var arr:Array=mesh.surface_get_arrays(2)
 var verts:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
 var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
 for i:int in range(0,ix.size(),3):
  var tri:Array[Vector2]=[]
  for j:int in 3:
   var v:Vector3=verts[ix[i+j]];tri.append(Vector2(v.x,v.z))
  var box:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2])
  for rec:Dictionary in outside:
   if box.intersects(rec.box,true) and Occupancy.convex_overlap(tri,rec.poly):fit_cache[key]=false;return false
 fit_cache[key]=true;return true
static func full(view,cells:Array)->bool:
 if cells.is_empty() or view.staff_overview:return false
 for c:Vector2i in cells:
  if not view.visible_now(c) or not view.sim._visible(view.seat,c):return false
 return true
static func present(view)->void:
 if not view._r040_scope():return
 for id:int in view.resource_views:
  var s:Dictionary=view.sim.stock[id]
  if not view.sim.map.stock_mask.has(s.pos):continue
  var authorized:=full(view,view.sim.map.stock_mask[s.pos])
  for piece:Node in view.resource_views[id]:
   if not piece is MeshInstance3D or not piece.has_meta("belt_photo_mesh"):continue
   if piece.has_meta("r043_prior_photo"):
    var prior:Mesh=piece.get_meta("r043_prior_photo")
    var shell:Mesh=piece.get_meta("r043_crown")
    if not authorized:
     piece.set_meta("belt_photo_mesh",prior)
     if piece.mesh==shell:piece.mesh=prior
     continue
    piece.set_meta("belt_photo_mesh",shell)
    if piece.visible and piece.mesh==prior:piece.mesh=shell
    continue
   if not authorized or not piece.visible or s.left<=0:continue
   var old:Mesh=piece.get_meta("belt_photo_mesh")
   if piece.mesh!=old or not old is ArrayMesh:continue
   var source:Mesh=piece.get_meta("v9_original_photo_mesh",old)
   if not source is ArrayMesh:continue
   var baked:=derive(source,old)
   if baked.is_empty() or not strict_shell(view,s.pos,baked.mesh):continue
   piece.set_meta("r043_prior_photo",old);piece.set_meta("r043_crown",baked.mesh)
   piece.set_meta("r043_shell_faces",baked.shell_faces)
   piece.set_meta("belt_photo_mesh",baked.mesh);piece.mesh=baked.mesh
