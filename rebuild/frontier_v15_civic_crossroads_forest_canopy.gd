extends RefCounted
## Visual-only mature woodland. Existing photo bark/branch and opaque
## inner-crown geometry; unchanged masks, resources and original fallback.
const Prior=preload("res://frontier_v9_r043_woodland_shell.gd")
const DenseShell=preload("res://frontier_v15_civic_crossroads_forest_dense_shell.gd")
const Volume=preload("res://frontier_v9_woodland_volume.gd")
const Pine=preload("res://frontier_recovery_pine_grove.gd")
const Occ=preload("res://frontier_team_role_occupancy.gd")
const WHORL=[1.12,1.28,1.38,1.36,1.27,1.16,1.08,1.]
static var cache:Dictionary={}
static func idx(ix:PackedInt32Array,i:int)->int:return ix[i] if not ix.is_empty() else i
static func ntri(m:Mesh)->int:
 var count:=0
 for i:int in m.get_surface_count():
  var a:Array=m.surface_get_arrays(i);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  count+=int((ix.size() if not ix.is_empty() else a[Mesh.ARRAY_VERTEX].size())/3)
 return count
static func forbidden(view,center:Vector2i,relative:Array)->Array:
 var out:Array=[]
 for c:Vector2i in view.sim.map.area(Vector2i.ZERO,5):
  if c in relative:continue
  var at:Vector2=view.sim.map.world_position(c,.85)
  var poly:Array[Vector2]=[]
  for point:Vector2 in Occ.vertices(view.sim.map):poly.append(at+point)
  var box:=Rect2(poly[0],Vector2.ZERO)
  for point:Vector2 in poly:box=box.expand(point)
  out.append({"poly":poly,"box":box})
 return out
static func tri_fit(view,center:Vector2i,mask:Array,forbid:Array,a:Vector3,b:Vector3,c:Vector3)->bool:
 var origin:Vector3=view.where(center)
 for point:Vector3 in [a,b,c]:
  if not view.cell_at(origin+point) in mask:return false
 var tri:Array[Vector2]=[Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z)]
 var box:=Rect2(tri[0],Vector2.ZERO).expand(tri[1]).expand(tri[2])
 for row:Dictionary in forbid:
  if box.intersects(row.box,true) and Occ.convex_overlap(tri,row.poly):return false
 return true
static func warp(p:Vector3,root:Vector2,factor:float)->Vector3:
 var q:=root+(Vector2(p.x,p.z)-root)*factor
 return Vector3(q.x,p.y,q.y)
static func mesh_fit(view,center:Vector2i,mask:Array,forbid:Array,m:ArrayMesh)->bool:
 for i:int in m.get_surface_count():
  var a:Array=m.surface_get_arrays(i);var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
  var n:int=ix.size() if not ix.is_empty() else v.size()
  if n%3!=0:return false
  for t:int in range(0,n,3):
   if not tri_fit(view,center,mask,forbid,v[idx(ix,t)],v[idx(ix,t+1)],v[idx(ix,t+2)]):return false
 return true
static func derive(view,center:Vector2i,source:ArrayMesh,old:ArrayMesh,baseline:ArrayMesh)->Dictionary:
 if source==null or old==null or baseline==null or source.get_surface_count()!=2 or baseline.get_surface_count()!=3:return {}
 var mask:Array=view.sim.map.stock_mask[center];var local:Array=[]
 for c:Vector2i in mask:local.append(c-center)
 local.sort_custom(func(a,b):return a.x<b.x if a.x!=b.x else a.y<b.y)
 var key:Array=[source,old,baseline,view.sim.map.hex,str(local)]
 if cache.has(key):return cache[key]
 var no:=forbidden(view,center,local)
 var roots:=Prior.roots(source,1.)
 if roots.size() not in [5,7]:return {}
 var a:Array=source.surface_get_arrays(1)
 var ps:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 var n:int=ix.size() if not ix.is_empty() else ps.size()
 if n%12!=0 or ps.size()!=ns.size() or ps.size()!=uv.size():return {}
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(source.surface_get_material(1))
 var expanded:=0;var groups:=0;var max_factor:=1.
 for start:int in range(0,n,12):
  var ids:Array[int]=[]
  for j:int in 12:ids.append(idx(ix,start+j))
  if ps[ids[0]]!=ps[ids[3]] or ps[ids[2]]!=ps[ids[4]] or absf(ns[ids[0]].y)<.65:return {}
  var base:Vector3=(ps[ids[0]]+ps[ids[1]])*.5
  var root:=Vector2(base.x,base.z);var ti:=-1;var li:=-1
  for j:int in roots.size():
   if root.distance_to(roots[j].root)<.002:ti=j;break
  if ti<0:return {}
  var levels:Array=roots[ti].levels
  for j:int in levels.size():
   if absf(float(levels[j].y)-base.y)<.002:li=j;break
  if li<0 or li>=WHORL.size():return {}
  var desired:float=maxf(1.,float(WHORL[li])+.025*sin(float(ti*11+li*5+groups*3)))
  var factor:=1.
  for test:float in [desired,1.+(desired-1.)*.70,1.+(desired-1.)*.40,1.]:
   var fits:=true
   for k:int in range(0,12,3):
    if not tri_fit(view,center,mask,no,warp(ps[ids[k]],root,test),warp(ps[ids[k+1]],root,test),warp(ps[ids[k+2]],root,test)):fits=false;break
   if fits:factor=test;break
  if factor>=1.12:expanded+=1
  max_factor=maxf(max_factor,factor);groups+=1
  for j:int in ids:
   var normal:=Vector3(ns[j].x/factor,ns[j].y,ns[j].z/factor).normalized()
   st.set_normal(normal);st.set_uv(uv[j]);st.add_vertex(warp(ps[j],root,factor))
 if expanded*3<groups:return {}
 st.index();var widened:=ArrayMesh.new()
 var raw:Variant=source.get("_surfaces")
 if not raw is Array or raw.size()!=2:return {}
 widened.set("_surfaces",raw.slice(0,1));st.commit(widened)
 if widened.get_surface_count()!=2 or widened.get("_surfaces")[0]!=raw[0]:return {}
 var volume:=Volume.derive(widened)
 if volume.is_empty():return {}
 var shell:=DenseShell.derive(widened,volume.mesh)
 if shell.is_empty():return {}
 var result:ArrayMesh=shell.mesh
 if ntri(result)!=ntri(baseline) or result.get_surface_count()!=baseline.get_surface_count() or result.get_aabb().end.y>baseline.get_aabb().end.y+.13:return {}
 if not mesh_fit(view,center,mask,no,result) or not Pine.fits_stock(view,center,result):return {}
 if result.get("_surfaces")[0]!=baseline.get("_surfaces")[0]:return {}
 var rec={"mesh":result,"expanded":expanded,"groups":groups,"max_factor":max_factor,"tris":ntri(result),"baseline":baseline}
 cache[key]=rec;return rec
static func full(view,cells:Array)->bool:return Prior.full(view,cells)
static func present(view)->void:
 if not view._r040_scope():return
 for id:int in view.resource_views:
  var stock:Dictionary=view.sim.stock[id]
  if stock.kind!=1 or not view.sim.map.stock_mask.has(stock.pos):continue
  var authorized:=full(view,view.sim.map.stock_mask[stock.pos])
  for piece:Node in view.resource_views[id]:
   if not piece is MeshInstance3D or not piece.has_meta("belt_photo_mesh"):continue
   if not authorized:
    if piece.has_meta("r043_prior_photo"):piece.set_meta("belt_photo_mesh",piece.get_meta("r043_prior_photo"))
    if piece.has_meta("belt_original_mesh") and piece.has_meta("belt_original_material") and piece.has_meta("belt_original_scale") and piece.mesh!=piece.get_meta("belt_original_mesh"):
     piece.mesh=piece.get_meta("belt_original_mesh")
     piece.material_override=piece.get_meta("belt_original_material")
     piece.scale=piece.get_meta("belt_original_scale")
    continue
   if piece.has_meta("r043_prior_photo"):
    var prior:Mesh=piece.get_meta("r043_prior_photo");var crown:Mesh=piece.get_meta("r043_crown")
    piece.set_meta("belt_photo_mesh",crown)
    if piece.visible and piece.mesh==prior:piece.mesh=crown
    continue
   if not authorized or not piece.visible or stock.left<=0:continue
   # Cold restore has a valid bot before TeamView's first refresh, but
   # parent RecoveryWood has not installed canonical volume yet. Defer.
   if not piece.has_meta("v9_original_photo_mesh") or not piece.has_meta("v9_volume_record"):continue
   var old:Mesh=piece.get_meta("belt_photo_mesh")
   var source:Mesh=piece.get_meta("v9_original_photo_mesh")
   var volume:Variant=piece.get_meta("v9_volume_record")
   if not old is ArrayMesh or not source is ArrayMesh or source==old or piece.mesh!=old:continue
   if not volume is Dictionary or volume.get("mesh",null)!=old or int(volume.get("folds",0))<=0:continue
   var baseline:=Prior.derive(source,old)
   if baseline.is_empty() or not Prior.strict_shell(view,stock.pos,baseline.mesh):continue
   var candidate:=derive(view,stock.pos,source,old,baseline.mesh)
   var actual:Mesh=baseline.mesh if candidate.is_empty() else candidate.mesh
   piece.set_meta("r043_prior_photo",old);piece.set_meta("r043_crown",actual)
   piece.set_meta("r043_shell_faces",baseline.shell_faces)
   if not candidate.is_empty():piece.set_meta("r117_actual",candidate)
   piece.set_meta("belt_photo_mesh",actual);piece.mesh=actual
