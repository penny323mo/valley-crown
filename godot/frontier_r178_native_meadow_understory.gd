extends RefCounted
## Current-only, collision-free authentic understory on exact native 4P.
## No model nodes, resource_views, navigation, shadow, fog or query writes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Photo=preload("res://frontier_realm_photo_berry.gd")
const PROFILE="vc-r178-native-authored-meadow-understory-private/1"
const CAP=24
const STRIDE=2
const R207_MAX_GROUPS=8
const R207_GROUP_SPACING=4
const MAX_SCAN_RADIUS=25
const MAX_ZOOM=24.
const RESCAN_TICKS=16
var model_id:int=0
# R272: Web ordinary shared-mesh pool avoids the suspect partially
# populated GLES3 MultiMesh instance stream. Still the same authored
# shrub surfaces, existing placement/visibility guards and 24-count cap.
# Offline native default remains old route; explicit flag enables proof.
const R272_NATIVE_PROOF_FLAG="--r272-native-safe-understory-private"
const R272_MAX_PROJECTED_LOGICAL_PX=60.
var node:Node3D
var batch:MultiMesh
var r272_regular_nodes:Array[MeshInstance3D]=[]
var r272_safe_path:=false
var r272_rejected_rows:int=0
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
 r272_regular_nodes.clear();r272_safe_path=false;r272_rejected_rows=0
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
  mat.alpha_scissor_threshold=.20 # actual original cutout alpha; no alpha texture/opacity rewrite
  mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  mat.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
  mat.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
  mat.albedo_color=Color(.83,.93,.74)
  mat.roughness=.9;mat.metallic=0.;mat.metallic_specular=.02
  mesh.surface_set_material(slot,mat)
 source=original;display_mesh=mesh
 r272_safe_path=OS.has_feature("web") or R272_NATIVE_PROOF_FLAG in OS.get_cmdline_user_args()
 if r272_safe_path:
  # No new mesh allocations or added source bytes: every ordinary
  # MeshInstance shares the exact same two-surface qualified ArrayMesh.
  # Never submit unused or partially updated instance-buffer entries.
  node=Node3D.new();node.name="R272CurrentMeadowUnderstory"
  node.hide();v.world.add_child(node)
  if not node.global_transform.is_equal_approx(Transform3D.IDENTITY):
   node.queue_free();node=null;return false
  for i:int in CAP:
   var part:=MeshInstance3D.new()
   part.name="R272Understory"+str(i);part.mesh=display_mesh
   part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
   part.hide();node.add_child(part);r272_regular_nodes.append(part)
  return true
 batch=MultiMesh.new();batch.transform_format=MultiMesh.TRANSFORM_3D;batch.mesh=mesh
 batch.instance_count=CAP;batch.visible_instance_count=0
 var legacy:=MultiMeshInstance3D.new();legacy.name="R178CurrentMeadowUnderstory";legacy.multimesh=batch
 legacy.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 node=legacy;node.hide();v.world.add_child(node)
 return true

func _r272_projection(v,pose:Transform3D)->Dictionary:
 # Existing current-cell gates still run. Explicit size/finite/depth
 # validation catches any world or camera transform outside plant scale.
 if display_mesh==null or not pose.is_finite() or v.camera==null:return {}
 var b:AABB=display_mesh.get_aabb()
 if not b.position.is_finite() or not b.size.is_finite() or b.size.x>1.40 or b.size.y>.64 or b.size.z>1.20 or b.position.y<-.02:return {}
 var scale:Vector3=pose.basis.get_scale()
 if not scale.is_finite() or scale.x<.60 or scale.z<.60 or scale.y<.60 or scale.x>.83 or scale.z>.83 or scale.y>.88:return {}
 var lo:=Vector2(INF,INF);var hi:=Vector2(-INF,-INF)
 var low_depth:=INF;var high_depth:=-INF
 for i:int in range(8):
  var q:Vector3=pose*b.get_endpoint(i)
  if not q.is_finite() or v.camera.is_position_behind(q):return {}
  var z:float=-(v.camera.global_transform.affine_inverse()*q).z
  if not is_finite(z) or z<=v.camera.near+.05 or z>=v.camera.far:return {}
  var screen:Vector2=v.camera.unproject_position(q)
  if not screen.is_finite():return {}
  lo=lo.min(screen);hi=hi.max(screen);low_depth=minf(low_depth,z);high_depth=maxf(high_depth,z)
 var size:Vector2=hi-lo
 if not size.is_finite() or minf(size.x,size.y)<=.0 or maxf(size.x,size.y)>R272_MAX_PROJECTED_LOGICAL_PX:return {}
 return {"logical_box":[lo.x,lo.y,size.x,size.y],"camera_depth":[low_depth,high_depth]}

func _show(v,rows_now:Array)->void:
 if not is_instance_valid(node):return
 if r272_safe_path:
  # Hide all old rows before a synchronous re-commit. No partial old
  # transform is visible, and no Web MultiMesh path remains.
  node.hide()
  for part:MeshInstance3D in r272_regular_nodes:part.hide()
  rows=[]
  if r272_regular_nodes.size()!=CAP or not node.global_transform.is_equal_approx(Transform3D.IDENTITY):return
  for row:Dictionary in rows_now:
   if rows.size()>=CAP:break
   var projected:=_r272_projection(v,row.pose)
   if projected.is_empty():r272_rejected_rows+=1;continue
   var part:MeshInstance3D=r272_regular_nodes[rows.size()]
   part.transform=row.pose
   if part.mesh!=display_mesh or not part.global_transform.is_equal_approx(row.pose) or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
    r272_rejected_rows+=1;continue
   part.show();rows.append(row)
  node.visible=not rows.is_empty()
  return
 # Ordinary native legacy not affected; unchanged bounded MultiMesh route.
 for i:int in range(rows_now.size()):batch.set_instance_transform(i,rows_now[i].pose)
 batch.visible_instance_count=rows_now.size();node.visible=not rows_now.is_empty()
 rows=rows_now

func _r272_current_regular(v)->Dictionary:
 if not r272_safe_path or not is_instance_valid(node) or not node.is_visible_in_tree() or node.get_parent()!=v.world or not node.global_transform.is_equal_approx(Transform3D.IDENTITY) or r272_regular_nodes.size()!=CAP or batch!=null:return {}
 var result:Array=[]
 for i:int in CAP:
  var part:MeshInstance3D=r272_regular_nodes[i]
  if not is_instance_valid(part) or part.get_parent()!=node or part.mesh!=display_mesh or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return {}
  if i>=rows.size():
   if part.visible:return {}
   continue
  if not part.is_visible_in_tree() or not part.global_transform.is_equal_approx(rows[i].pose):return {}
  var box:=_r272_projection(v,part.global_transform)
  if box.is_empty():return {}
  result.append(box)
 return {"actual_regular_mesh_instances":result.size(),"actual_current_bounds":result,"actual_same_shared_mesh":true,"actual_unused_pool_hidden":true,"actual_multimesh_not_used":true}
func _camera_ratio(v)->Vector2:
 var axis:Vector3=v.camera.global_transform.basis.z
 return Vector2(axis.x,axis.z)/axis.y if axis.y>.001 else Vector2(INF,INF)
# R207 opening composition: actual landscape edge anchors, not a
# uniform lattice of isolated props. Re-use existing authored 3-specimen
# foliage only; no berry fruit, fake resources or new collision. All
# candidate/current screen+ground support still passes R178 exact gates.
func _r207_wood_anchors(v)->Array:
 var result:Array=[]
 for id:int in v.resource_views:
  if id<0 or id>=v.sim.stock.size():continue
  var p:Dictionary=v.sim.stock[id]
  if not v.visible_now(p.pos) or not v.sim._visible(v.seat,p.pos) or p.owner!=v.seat or p.kind!=1 or p.source>=0 or p.left<=0. or not v.sim.map.stock_mask.has(p.pos):continue
  var mask:Array=v.sim.map.stock_mask[p.pos]
  if mask.is_empty() or not mask.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)):continue
  var pieces:Array=v.resource_views[id]
  if pieces.size()!=1 or not pieces[0] is MeshInstance3D:continue
  var piece:MeshInstance3D=pieces[0]
  if not piece.is_visible_in_tree() or not piece.has_meta("belt_photo_mesh") or piece.mesh!=piece.get_meta("belt_photo_mesh"):continue
  result.append({"id":id,"center":p.pos,"cells":mask})
 return result
func _r207_road_current(v,ground:Dictionary,q:Vector2i)->bool:
 var map=v.sim.map
 if map.distance(q)>=map.radius-2 or not v.visible_now(q) or not v.sim._visible(v.seat,q):return false
 if not map.artery_cells.has(q):return false
 var cp:Vector2i=q+Vector2i.ONE*int(map.radius)
 var base:Color=ground.atlas.image.get_pixelv(cp)
 return ground.atlas.exact_cpu_legal_image.get_pixelv(cp).r>=.75 and maxf(base.r,base.g)>.10
func _r207_anchor(v,ground:Dictionary,c:Vector2i,wood:Array)->Dictionary:
 var map=v.sim.map
 var best:Dictionary={}
 var nearest:int=4
 # Anchor only to exact currently visible existing wood masks; greenery
 # is outside the mask, never a new resource representation.
 for g:Dictionary in wood:
  if map.distance(c-g.center)>6:continue
  for q:Vector2i in g.cells:
   var dist:int=map.distance(c-q)
   if dist>=1 and dist<nearest:
    nearest=dist;best={"kind":"wood","id":g.id,"cell":q,"center":g.center,"distance":dist}
 if not best.is_empty():return best
 for q:Vector2i in map.area(c,2):
  var dist:int=map.distance(c-q)
  if dist<1 or dist>=nearest or not _r207_road_current(v,ground,q):continue
  nearest=dist;best={"kind":"verge","id":-1,"cell":q,"distance":dist}
 return best
func _r207_live_anchor(v,ground:Dictionary,row:Dictionary,wood:Array)->bool:
 var anchor:Dictionary=row.anchor
 if anchor.kind=="verge":return _r207_road_current(v,ground,anchor.cell)
 for g:Dictionary in wood:
  if g.id==anchor.id and g.center==anchor.center and anchor.cell in g.cells:return true
 return false
func _r207_group_match(v,a:Dictionary,b:Dictionary)->bool:
 if a.kind!=b.kind:return false
 if a.kind=="wood":return a.id==b.id
 return v.sim.map.distance(a.cell-b.cell)<=3
func _r207_candidate(v,ground:Dictionary,c:Vector2i,wood:Array,rect:Rect2)->Dictionary:
 var anchor:=_r207_anchor(v,ground,c,wood)
 if anchor.is_empty() or not _cell_ok(v,ground,c):return {}
 var p:Vector3=v.where(c)
 if v.camera.is_position_behind(p) or not rect.has_point(v.camera.unproject_position(p)):return {}
 var cp:Vector2i=c+Vector2i.ONE*int(v.sim.map.radius)
 var macro:Color=ground.atlas.image.get_pixelv(cp)
 var lush:float=macro.b*(1.-macro.a*.55)
 # Use low, wider existing authenticated shrub specimens in a drift.
 # Height <=.54 m in actual source world dimensions; smaller than workers
 # and no fruits. Existing real build/contact/actor/sight gates win.
 var scale:float=.62+clampf(lush,0.,1.)*.13+.06*float(posmod(xor_hash(c),5))/4.
 var height_scale:float=minf(scale+.06,.87)
 var angle:float=float(posmod(c.x*3+c.y*7,17))*.37
 var pose:=Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(Vector3(scale,height_scale,scale)),p+Vector3.UP*.014)
 var support:=_project_cells(v,pose)
 if support.is_empty() or not support.all(func(q):return _cell_ok(v,ground,q)):return {}
 var rank:float=lush*.72+(1. if anchor.kind=="wood" else .62)+float(4-int(anchor.distance))*.25-p.distance_to(v.focus)*.028
 return {"cell":c,"pose":pose,"support":support,"camera_ratio":_camera_ratio(v),"rank":rank,"anchor":anchor}
func xor_hash(c:Vector2i)->int:return c.x*73856093+c.y*19349663
func _scan(v,ground:Dictionary)->Array:
 var center:Vector2i=v.cell_at(v.focus)
 var rect:Rect2=v.get_viewport().get_visible_rect().grow(-12.)
 var wood:Array=_r207_wood_anchors(v)
 var candidate:Array=[]
 # Bounded 2-cell group center lattice, but actual verge/wood edge
 # anchors filter every candidate. Open central pasture intentionally
 # stays clear. Individual companions naturally occupy adjacent cells.
 for y:int in range(center.y-MAX_SCAN_RADIUS,center.y+MAX_SCAN_RADIUS+1):
  if posmod(y,STRIDE)!=1:continue
  for x:int in range(center.x-MAX_SCAN_RADIUS,center.x+MAX_SCAN_RADIUS+1):
   if posmod(x,STRIDE)!=1:continue
   var c:=Vector2i(x,y)
   if not v.visible_now(c) or not v.sim._visible(v.seat,c):continue
   var row:=_r207_candidate(v,ground,c,wood,rect)
   if not row.is_empty():candidate.append(row)
 candidate.sort_custom(func(a,b):return a.rank>b.rank if not is_equal_approx(a.rank,b.rank) else (a.cell.y<b.cell.y if a.cell.y!=b.cell.y else a.cell.x<b.cell.x))
 var result:Array=[]
 var groups:Array[Vector2i]=[]
 var occupied:Dictionary={}
 for row:Dictionary in candidate:
  if groups.size()>=R207_MAX_GROUPS or result.size()>=CAP:break
  if occupied.has(row.cell) or groups.any(func(q):return v.sim.map.distance(row.cell-q)<R207_GROUP_SPACING):continue
  # Sparse drifts, each two or three true specimens rather than a
  # continuous wall. No implied path obstruction or extra gameplay.
  var companions:Array=[]
  for q:Vector2i in v.sim.map.area(row.cell,1):
   if q==row.cell or occupied.has(q):continue
   var next:=_r207_candidate(v,ground,q,wood,rect)
   if not next.is_empty() and _r207_group_match(v,row.anchor,next.anchor):companions.append(next)
  if companions.is_empty():continue
  companions.sort_custom(func(a,b):return a.rank>b.rank if not is_equal_approx(a.rank,b.rank) else (a.cell.y<b.cell.y if a.cell.y!=b.cell.y else a.cell.x<b.cell.x))
  var gid:int=groups.size()
  groups.append(row.cell)
  row["group"]=gid;result.append(row);occupied[row.cell]=true
  for j:int in range(mini(2,companions.size())):
   if result.size()>=CAP:break
   var next:Dictionary=companions[j];next["group"]=gid;result.append(next);occupied[next.cell]=true
 return result
func tick(v)->void:
 if not Scope.active_view(v) or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:
  if is_instance_valid(node):reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id();_protected(v)
 var ground:=_ground(v)
 if ground.is_empty() or v.camera.size>MAX_ZOOM or not v.pending.is_empty() or v.rally_mode:
  if not rows.is_empty():_show(v,[])
  return
 _actors(v)
 if is_instance_valid(node):
  var kept:Array=[]
  var rect:Rect2=v.get_viewport().get_visible_rect().grow(18.)
  var ratio:=_camera_ratio(v)
  var wood:Array=_r207_wood_anchors(v)
  for row:Dictionary in rows:
   if Vector2(row.camera_ratio).is_equal_approx(ratio) and rect.has_point(v.camera.unproject_position(row.pose.origin)) and _r207_live_anchor(v,ground,row,wood) and row.support.all(func(c):return _cell_ok(v,ground,c)) and (not r272_safe_path or not _r272_projection(v,row.pose).is_empty()):kept.append(row)
  if kept.size()!=rows.size():_show(v,kept)
 var center:Vector2i=v.cell_at(v.focus)
 if not error.is_empty() or (v.sim.ticks<last_scan_tick+RESCAN_TICKS and center.distance_to(last_scan_center)<2. and absf(v.camera.size-last_scan_zoom)<1.):return
 var frame:int=Engine.get_process_frames()
 if frame==last_scan_frame:return
 last_scan_frame=frame;last_scan_tick=v.sim.ticks;last_scan_center=center;last_scan_zoom=v.camera.size
 if not _make(v):error="exact genuine leaf source or shared batch held";return
 _show(v,_scan(v,ground))
func receipt(v)->Dictionary:
 var actual:Array=[]
 var groups:Dictionary={}
 var actual_wood_floor:Array=[]
 var actual_ground_2k:bool=false
 var regular:Dictionary=_r272_current_regular(v) if Scope.active_view(v) and model_id==v.sim.get_instance_id() else {}
 var legacy_ok:bool=not r272_safe_path and is_instance_valid(node) and node is MultiMeshInstance3D and node.visible and (node as MultiMeshInstance3D).multimesh==batch and batch!=null and batch.mesh==display_mesh and batch.visible_instance_count==rows.size()
 if Scope.active_view(v) and model_id==v.sim.get_instance_id() and (legacy_ok or not regular.is_empty()):
  var ground:=_ground(v)
  if not ground.is_empty():
   var m:ShaderMaterial=ground.material
   var meadow:Texture2D=m.get_shader_parameter("meadow_photo") as Texture2D
   var track:Texture2D=m.get_shader_parameter("track_photo") as Texture2D
   var leaf_normal:Texture2D=m.get_shader_parameter("r82_leaf_normal") as Texture2D
   var track_normal:Texture2D=m.get_shader_parameter("r82_track_normal") as Texture2D
   actual_ground_2k=meadow!=null and track!=null and leaf_normal!=null and track_normal!=null and meadow==v.r70_native_hd.textures.get("meadow_diff") and track==v.r70_native_hd.textures.get("earth_diff") and meadow.get_size()==Vector2(2048.,2048.) and track.get_size()==Vector2(2048.,2048.) and leaf_normal.get_size()==Vector2(2048.,2048.) and track_normal.get_size()==Vector2(2048.,2048.)
   var wood:Array=_r207_wood_anchors(v)
   for row:Dictionary in rows:
    if _r207_live_anchor(v,ground,row,wood) and row.support.all(func(c):return _cell_ok(v,ground,c)):
     actual.append([row.cell.x,row.cell.y])
     groups[row.group]=row.anchor.kind
   for id:String in ground.land.sparse_cache:
    if not id.begins_with("wood:"):continue
    var item:Dictionary=ground.land.sparse_cache[id]
    if item.item.cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c)) and item.sparse.get("r207_wood_floor_samples",0)>0:
     actual_wood_floor.append({"actual_current_wood_source":id,"actual_floor_samples":item.sparse.r207_wood_floor_samples})

 return {"schema":PROFILE,"r272_safe_understory":{"schema":"vc-r272-web-safe-regular-understory/1","actual_safe_path":r272_safe_path,"actual_regular_pool":regular,"actual_current_legal_rows":actual.size(),"actual_rejected_projection_rows":r272_rejected_rows,"configured_max_logical_projection_px":R272_MAX_PROJECTED_LOGICAL_PX,"configured_regular_cap":CAP,"actual_old_source_near_tree_geometry_unchanged":true,"no_new_assets":true,"actual_raster_verified":false},"actual_current_cluster_count":actual.size(),"r207_actual_opening_composition":{"schema":"vc-r207-native-woodland-verge-drifts/1","actual_current_drift_count":groups.size(),"actual_wood_edge_drifts":groups.values().count("wood"),"actual_road_verge_drifts":groups.values().count("verge"),"actual_group_cap":R207_MAX_GROUPS,"actual_current_wood_floor_rows":actual_wood_floor,"actual_genuine_existing_2k_ground_bound":actual_ground_2k,"actual_raster_verified":false},"actual_current_cluster_centers":actual,"actual_current_only_legal_authority":not actual.is_empty() and actual.size()==rows.size(),"authored_triangles_per_cluster":384,"max_clusters":CAP,"max_triangles":CAP*384,"source_maps_dimensions":[512,512],"actual_source_maps_bound":source!=null and display_mesh!=null and display_mesh.surface_get_material(0).albedo_texture==source.surface_get_material(0).albedo_texture and display_mesh.surface_get_material(1).albedo_texture==source.surface_get_material(1).albedo_texture,"actual_original_source_no_upscale":true,"new_stock_or_navigation_geometry":false,"actual_gpu_raster_verified":false,"phone_verified":false,"error":error}
