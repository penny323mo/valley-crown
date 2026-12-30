extends RefCounted
## Current-only, collision-free authentic understory on exact native 4P.
## No model nodes, resource_views, navigation, shadow, fog or query writes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Photo=preload("res://frontier_realm_photo_berry.gd")
const PROFILE="vc-r178-native-authored-meadow-understory-private/1"
const CAP=24
const STRIDE=3
const MAX_SCAN_RADIUS=25
const MAX_ZOOM=24.
const RESCAN_TICKS=16
var model_id:int=0
var node:MultiMeshInstance3D
var batch:MultiMesh
var source:Mesh
var display_mesh:ArrayMesh
var rows:Array=[]
var road_cache:Dictionary={}
var protected_yards:Dictionary={}
var actor_cells:Dictionary={}
var last_actor_tick:int=-1
var last_scan_tick:int=-100000
var last_scan_center:=Vector2i(100000,100000)
var last_scan_zoom:float=-1.
var last_scan_frame:int=-1
var error:=""

func reset()->void:
 if is_instance_valid(node):node.hide();node.queue_free()
 node=null;batch=null;source=null;display_mesh=null;rows.clear();road_cache.clear();protected_yards.clear();actor_cells.clear()
 model_id=0;last_actor_tick=-1;last_scan_tick=-100000;last_scan_center=Vector2i(100000,100000);last_scan_zoom=-1.;last_scan_frame=-1;error=""

func _ground(v)->Dictionary:
 var g:Dictionary=v.r89_courtyard._ground(v,true)
 if g.is_empty() or v.terrain_art==null:return {}
 var atlas=v.terrain_art.civic_atlas
 var land=v.product_landscape
 var m:ShaderMaterial=g.material
 var width:int=v.sim.map.width
 if atlas==null or atlas.layout!=v.sim.map or not atlas.ready or atlas.image==null or atlas.exact_cpu_legal_image==null or atlas.mature_image==null or atlas.projected_wheel_image==null:return {}
 if atlas.image.get_size()!=Vector2i(width,width) or atlas.exact_cpu_legal_image.get_size()!=Vector2i(width,width) or atlas.mature_image.get_size()!=Vector2i(width*3,width*3) or atlas.projected_wheel_image.get_size()!=Vector2i(width*3,width*3):return {}
 if m.get_shader_parameter("civic_atlas")!=atlas.atlas or m.get_shader_parameter("civic_legal")!=atlas.legal_mask or m.get_shader_parameter("mature_road_atlas")!=atlas.mature_atlas or m.get_shader_parameter("projected_wheel_atlas")!=atlas.projected_wheel_atlas:return {}
 if land.authority_bytes.size()!=width*width or land.apron_cells.size()!=width*width:return {}
 return {"atlas":atlas,"land":land,"material":m}
func _protected(v)->void:
 protected_yards.clear()
 # Authored construction reserve plus a conservative 4-cell apron around
 # each suggested yard/entry. No hidden actor/stock/building input.
 for seat:Dictionary in v.sim.map.seats:
  for center:Vector2i in seat.yards:
   for q:Vector2i in v.sim.map.area(center,3):protected_yards[q]=true
  var keep:Vector2i=seat.keep
  for q:Vector2i in v.sim.map.area(keep,5):protected_yards[q]=true
  for q:Vector2i in v.sim.map.area(seat.entry,2):protected_yards[q]=true
 for flag:Vector2i in v.sim.map.neutral:
  for q:Vector2i in v.sim.map.area(flag,2):protected_yards[q]=true
func _road_free(v,ground:Dictionary,c:Vector2i)->bool:
 # Immutable exact CPU road art already bound by original ground shader.
 # Cache only immutable static raster result in current model; no fog,
 # dynamic site, stock, road occupation or actual visibility cached.
 if road_cache.has(c):return road_cache[c]
 var atlas=ground.atlas
 var cp:Vector2i=c+Vector2i.ONE*int(v.sim.map.radius)
 var legal:float=atlas.exact_cpu_legal_image.get_pixelv(cp).r
 var base:Color=atlas.image.get_pixelv(cp)
 var ok:bool=legal>=.25 and legal<.75 and base.r<=.001 and base.g<=.001
 if ok:
  for y:int in range(3):
   for x:int in range(3):
    var fine:Vector2i=cp*3+Vector2i(x,y)
    var road:Color=atlas.mature_image.get_pixelv(fine)
    if maxf(maxf(road.r,road.g),maxf(road.b,road.a))>.001 or atlas.projected_wheel_image.get_pixelv(fine).r>.001:ok=false;break
   if not ok:break
 # Bound cache; no full-map extra build or binary textures.
 if road_cache.size()>=4096:road_cache.clear()
 road_cache[c]=ok
 return ok
func _actors(v)->void:
 if last_actor_tick==v.sim.ticks:return
 last_actor_tick=v.sim.ticks;actor_cells.clear()
 for a:Dictionary in v.sim.people.values():
  var c:Vector2i=a.pos
  if v.visible_now(c) and v.sim._visible(v.seat,c) and a.hp>0.:actor_cells[c]=true
func _cell_ok(v,ground:Dictionary,c:Vector2i)->bool:
 var map=v.sim.map
 # First current sight on exact safe interior; never infer stock/building
 # state from fog. Avoid original static ridge/shore height transitions.
 if map.distance(c)>=map.radius-8 or absi(map.distance(c)-map.inner_ring)<=4 or not v.visible_now(c) or not v.sim._visible(v.seat,c):return false
 if protected_yards.has(c) or actor_cells.has(c) or map.static_solid[map.index(c)]!=0 or not v.sim._free(c) or map.artery_cells.has(c) or int(map.stock_cover.get(map.index(c),0))>0:return false
 if ground.land.authority_bytes[map.index(c)]!=0 or ground.land.apron_cells[map.index(c)]!=0:return false
 return _road_free(v,ground,c)
func _project_cells(v,t:Transform3D)->Array[Vector2i]:
 var lo:=Vector2i(2147483647,2147483647);var hi:=Vector2i(-2147483647,-2147483647)
 for i:int in range(8):
  var q:Vector3=t*display_mesh.get_aabb().get_endpoint(i)
  if v.camera.is_position_behind(q):return []
  var projected:Vector3=v.ground_on_screen(v.camera.unproject_position(q))
  for point:Vector3 in [q,projected]:
   var c:Vector2i=v.cell_at(point)
   lo=Vector2i(mini(lo.x,c.x),mini(lo.y,c.y));hi=Vector2i(maxi(hi.x,c.x),maxi(hi.y,c.y))
 if hi.x-lo.x>2 or hi.y-lo.y>2:return []
 var result:Array[Vector2i]=[]
 for y:int in range(lo.y,hi.y+1):
  for x:int in range(lo.x,hi.x+1):result.append(Vector2i(x,y))
 return result
func _make(v)->bool:
 if node!=null:return true
 if not Photo._load() or not Photo.foliage is ArrayMesh or Photo.foliage.get_surface_count()!=2 or Photo.materials.size()!=2:return false
 var original:=Photo.foliage as ArrayMesh
 var mesh:=original.duplicate() as ArrayMesh
 if mesh==null:return false
 for slot:int in range(2):
  var src:=original.surface_get_material(slot) as StandardMaterial3D
  if src==null or src.resource_name!=["branch-1-01","branch-1-02"][slot] or original.surface_get_array_index_len(slot)!=[264,120][slot]*3 or src.albedo_texture==null or src.albedo_texture.get_size()!=Vector2(512,512) or Photo.materials[slot].albedo_texture!=src.albedo_texture:return false
  var mat:=Photo.materials[slot].duplicate() as StandardMaterial3D
  if mat==null:return false
  mat.alpha_scissor_threshold=.26
  mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  mat.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
  mat.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
  mat.albedo_color=Color(.83,.93,.74)
  mat.roughness=.9;mat.metallic=0.;mat.metallic_specular=.02
  mesh.surface_set_material(slot,mat)
 source=original;display_mesh=mesh
 batch=MultiMesh.new();batch.transform_format=MultiMesh.TRANSFORM_3D;batch.mesh=mesh
 batch.instance_count=CAP;batch.visible_instance_count=0
 node=MultiMeshInstance3D.new();node.name="R178CurrentMeadowUnderstory";node.multimesh=batch
 node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node.hide();v.world.add_child(node)
 return true
func _show(rows_now:Array)->void:
 if not is_instance_valid(node):return
 # One existing MultiMesh, two actual source surfaces, max24 instances.
 for i:int in range(rows_now.size()):batch.set_instance_transform(i,rows_now[i].pose)
 batch.visible_instance_count=rows_now.size();node.visible=not rows_now.is_empty()
 rows=rows_now
func _camera_ratio(v)->Vector2:
 var axis:Vector3=v.camera.global_transform.basis.z
 return Vector2(axis.x,axis.z)/axis.y if axis.y>.001 else Vector2(INF,INF)
func _scan(v,ground:Dictionary)->Array:
 var center:Vector2i=v.cell_at(v.focus)
 var rect:Rect2=v.get_viewport().get_visible_rect().grow(-12.)
 var candidate:Array=[]
 # Camera-near sparse deterministic lattice. Existing real meadow/fallow
 # atlas chooses lush pockets; no coordinate noise-generated resource.
 # Fixed 3-cell spacing leaves wide open passages, same no collision.
 for y:int in range(center.y-MAX_SCAN_RADIUS,center.y+MAX_SCAN_RADIUS+1):
  if posmod(y,STRIDE)!=1:continue
  for x:int in range(center.x-MAX_SCAN_RADIUS,center.x+MAX_SCAN_RADIUS+1):
   if posmod(x,STRIDE)!=1:continue
   var c:=Vector2i(x,y)
   if not _cell_ok(v,ground,c):continue
   var p:Vector3=v.where(c)
   if v.camera.is_position_behind(p) or not rect.has_point(v.camera.unproject_position(p)):continue
   var macro:Color=ground.atlas.image.get_pixelv(c+Vector2i.ONE*v.sim.map.radius)
   var lush:float=macro.b*(1.-macro.a*.55)
   # A coherent broad photographic undergrowth pocket with three fixed
   # silhouette sizes / orientations. Not a red berry resource silhouette.
   if lush<.10 and macro.a>.30:continue
   var scale:float=.42+clampf(lush,0.,1.)*.18
   var angle:float=float(posmod(x+y,9))*.35
   var pose:=Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(Vector3.ONE*scale),p+Vector3.UP*.014)
   var support:=_project_cells(v,pose)
   if support.is_empty() or not support.all(func(q):return _cell_ok(v,ground,q)):continue
   var rank:float=lush*2.-p.distance_to(v.focus)*.018
   candidate.append({"cell":c,"pose":pose,"support":support,"camera_ratio":_camera_ratio(v),"rank":rank})
 candidate.sort_custom(func(a,b):return a.rank>b.rank if not is_equal_approx(a.rank,b.rank) else (a.cell.y<b.cell.y if a.cell.y!=b.cell.y else a.cell.x<b.cell.x))
 return candidate.slice(0,CAP)
func tick(v)->void:
 if not Scope.active_view(v) or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:
  if is_instance_valid(node):reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id();_protected(v)
 var ground:=_ground(v)
 if ground.is_empty() or v.camera.size>MAX_ZOOM or not v.pending.is_empty() or v.rally_mode:
  if not rows.is_empty():_show([])
  return
 _actors(v)
 if is_instance_valid(node):
  var kept:Array=[]
  var rect:Rect2=v.get_viewport().get_visible_rect().grow(18.)
  var ratio:=_camera_ratio(v)
  for row:Dictionary in rows:
   if Vector2(row.camera_ratio).is_equal_approx(ratio) and rect.has_point(v.camera.unproject_position(row.pose.origin)) and row.support.all(func(c):return _cell_ok(v,ground,c)):kept.append(row)
  if kept.size()!=rows.size():_show(kept)
 var center:Vector2i=v.cell_at(v.focus)
 if not error.is_empty() or (v.sim.ticks<last_scan_tick+RESCAN_TICKS and center.distance_to(last_scan_center)<2. and absf(v.camera.size-last_scan_zoom)<1.):return
 var frame:int=Engine.get_process_frames()
 if frame==last_scan_frame:return
 last_scan_frame=frame;last_scan_tick=v.sim.ticks;last_scan_center=center;last_scan_zoom=v.camera.size
 if not _make(v):error="exact genuine leaf source or shared batch held";return
 _show(_scan(v,ground))
func receipt(v)->Dictionary:
 var actual:Array=[]
 if Scope.active_view(v) and model_id==v.sim.get_instance_id() and is_instance_valid(node) and node.visible and node.multimesh==batch and batch.mesh==display_mesh and batch.visible_instance_count==rows.size():
  var ground:=_ground(v)
  if not ground.is_empty():
   for row:Dictionary in rows:
    if row.support.all(func(c):return _cell_ok(v,ground,c)):actual.append([row.cell.x,row.cell.y])
 return {"schema":PROFILE,"actual_current_cluster_count":actual.size(),"actual_current_cluster_centers":actual,"actual_current_only_legal_authority":not actual.is_empty() and actual.size()==rows.size(),"authored_triangles_per_cluster":384,"max_clusters":CAP,"max_triangles":CAP*384,"source_maps_dimensions":[512,512],"actual_source_maps_bound":source!=null and display_mesh!=null and display_mesh.surface_get_material(0).albedo_texture==source.surface_get_material(0).albedo_texture and display_mesh.surface_get_material(1).albedo_texture==source.surface_get_material(1).albedo_texture,"actual_original_source_no_upscale":true,"new_stock_or_navigation_geometry":false,"actual_gpu_raster_verified":false,"phone_verified":false,"error":error}
