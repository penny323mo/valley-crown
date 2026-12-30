extends RefCounted
## Genuine existing authored shrub donor on exact current typed satellite.
## Original native marker remains in its resource_views, logically visible
## and queryable. Separate render-only node has no gameplay/query identity.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Authority=preload("res://frontier_v26_current_outpost_stock_presentation.gd")
const Photo=preload("res://frontier_realm_photo_berry.gd")
const PROFILE="vc-r171-native-current-satellite-berry-private/1"
const MAX_ACTIVE=2
const SOURCE_TRIANGLES=384
const FRUIT_TRIANGLES=1200
const LEAF_ALPHA=.26
var model_id:int=0
var last_frame:int=-1
var active:Dictionary={}
var qualified_leaf:Array[StandardMaterial3D]=[]
var donor_mesh:Mesh
var fruit_mesh:Mesh
var fruit_material:StandardMaterial3D
var error:=""
var fit_held:Dictionary={}

func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)
func _restore(id:int)->void:
 var row:Dictionary=active[id]
 if is_instance_valid(row.donor):row.donor.hide();row.donor.queue_free()
 var old:MeshInstance3D=row.old
 if is_instance_valid(old) and old.mesh==row.old_mesh and old.get_parent()==row.marker:
  if old.layers==0:old.layers=row.old_layers
  if old.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:old.cast_shadow=row.old_shadow
 active.erase(id)
func reset()->void:
 for id:int in active.keys():_restore(id)
 model_id=0;last_frame=-1;qualified_leaf.clear();donor_mesh=null;fruit_mesh=null;fruit_material=null;error="";fit_held.clear()

func _eligible(v,id:int)->Dictionary:
 var g=v.sim
 if id<0 or id>=g.stock.size() or not v.resource_views.has(id):return {}
 var p:Dictionary=g.stock[id]
 # Read current position first; no hidden ownership, donor or quantity.
 if not _current(v,p.pos):return {}
 if p.id!=id or p.kind!=0 or p.left<=0 or p.owner<0 or p.source<=0 or p.source>=g.outposts.size() or p.has("farm_site") or p.has("woodlot_site"):return {}
 var outpost:Dictionary=g.outposts[p.source]
 if outpost.owner!=p.owner or id not in outpost.stocks or int(g.flag_stock_cells.get(p.pos,-1))!=id:return {}
 if not Authority._exact_masked_satellite(g,p,id,p.source):return {}
 var mask:Array=g.map.stock_mask[p.pos]
 if mask.size()!=9 or not mask.all(func(c):return _current(v,c)):return {}
 var rows:Array=v.resource_views[id]
 if rows.size()!=1:return {}
 var marker:=rows[0] as Node3D
 if marker==null or not marker.is_visible_in_tree() or marker.get_parent()!=v.world or not marker.position.is_equal_approx(v.where(p.pos)) or not marker.scale.is_equal_approx(Vector3.ONE) or marker.get_child_count()!=1:return {}
 var old:=marker.get_child(0) as MeshInstance3D
 if old==null or old.name!="BerryBrake" or not old.is_visible_in_tree() or old.mesh==null or old.mesh.get_surface_count()!=1 or not old.position.is_equal_approx(Vector3.ZERO) or not old.scale.is_equal_approx(Vector3(1.16,1.,1.16)):return {}
 if not active.has(id) and old.layers==0:return {}
 if active.has(id):
  var saved:Dictionary=active[id]
  if old!=saved.old or old.mesh!=saved.old_mesh or marker!=saved.marker or old.layers!=0 or old.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:return {}
 var screen:Vector2=v.camera.unproject_position(marker.global_position+Vector3.UP*.3)
 var viewport:Rect2=v.get_viewport().get_visible_rect()
 if v.camera.is_position_behind(marker.global_position) or not viewport.grow(24.).has_point(screen):return {}
 var projected_height:float=screen.distance_to(v.camera.unproject_position(marker.global_position+Vector3.UP*.9))
 if projected_height<(12. if active.has(id) else 16.):return {}
 return {"id":id,"marker":marker,"old":old,"mask":mask,"center":marker.global_position,"rank":screen.distance_squared_to(viewport.get_center())}

func _fruit_vertex(st:SurfaceTool,p:Vector3,r:float,lat:float,lon:float)->void:
 var n:=Vector3(cos(lat)*cos(lon),sin(lat),cos(lat)*sin(lon))
 st.set_normal(n)
 st.add_vertex(p+n*r)
func _fruit_tri(st:SurfaceTool,p:Vector3,r:float,a:Vector2,b:Vector2,c:Vector2,col:Color)->void:
 # Godot clockwise front face; analytic outward normals preserve a
 # deliberately small round shape rather than the old octahedral dots.
 st.set_color(col);_fruit_vertex(st,p,r,a.x,a.y)
 st.set_color(col);_fruit_vertex(st,p,r,b.x,b.y)
 st.set_color(col);_fruit_vertex(st,p,r,c.x,c.y)
func _build_fruit()->bool:
 var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
 # The established game-authored berry cluster positions are unchanged.
 # Smooth geometric fruit is original game art, not a photographic asset.
 for center:Vector3 in [Vector3(-.29,.45,.22),Vector3(-.24,.48,-.23),Vector3(.24,.37,.32),Vector3(.20,.36,-.31),Vector3(.05,.32,.51)]:
  for j:int in range(5):
   var angle:float=TAU*float(j)/5.
   var p:Vector3=center+Vector3(cos(angle)*.078,sin(float(j)*2.1)*.024,sin(angle)*.078)
   var r:float=.048 if j%2==0 else .043
   var col:Color=Color("#a9332e") if j%2==0 else Color("#cf5947")
   for band:int in range(4):
    var lo:float=-PI*.5+PI*float(band)/4.
    var hi:float=-PI*.5+PI*float(band+1)/4.
    for i:int in range(8):
     var a:float=TAU*float(i)/8.;var b:float=TAU*float(i+1)/8.
     if band!=0:_fruit_tri(st,p,r,Vector2(lo,a),Vector2(lo,b),Vector2(hi,a),col)
     if band!=3:_fruit_tri(st,p,r,Vector2(lo,b),Vector2(hi,b),Vector2(hi,a),col)
 st.index();fruit_mesh=st.commit()
 if not fruit_mesh is ArrayMesh or fruit_mesh.get_surface_count()!=1 or (fruit_mesh as ArrayMesh).surface_get_array_index_len(0)!=FRUIT_TRIANGLES*3:return false
 fruit_material=StandardMaterial3D.new();fruit_material.vertex_color_use_as_albedo=true
 fruit_material.roughness=.65;fruit_material.metallic=0.;fruit_material.metallic_specular=.20
 fruit_material.cull_mode=BaseMaterial3D.CULL_DISABLED
 return true

func _qualified(v)->bool:
 if donor_mesh!=null:return qualified_leaf.size()==2 and fruit_mesh!=null
 if not Photo._load() or Photo.foliage==null or not Photo.foliage is ArrayMesh or Photo.foliage.get_surface_count()!=2 or Photo.materials.size()!=2:return false
 var mesh:=Photo.foliage as ArrayMesh
 var expected:Array[int]=[264,120]
 var leaves:Array[StandardMaterial3D]=[]
 for slot:int in range(2):
  var original:=mesh.surface_get_material(slot) as StandardMaterial3D
  var p:StandardMaterial3D=Photo.materials[slot]
  if original==null or original.resource_name!=["branch-1-01","branch-1-02"][slot] or mesh.surface_get_array_index_len(slot)!=expected[slot]*3 or original.albedo_texture==null or original.albedo_texture.get_size()!=Vector2(512,512) or p.albedo_texture!=original.albedo_texture:return false
  var mat:=p.duplicate() as StandardMaterial3D
  if mat==null:return false
  mat.alpha_scissor_threshold=LEAF_ALPHA
  mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  mat.diffuse_mode=BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
  mat.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL
  mat.roughness=.84;mat.metallic=0.;mat.metallic_specular=.025
  mat.emission_enabled=true;mat.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
  mat.emission_texture=original.albedo_texture;mat.emission=Color(.88,.97,.85);mat.emission_energy_multiplier=.12
  leaves.append(mat)
 if not _build_fruit():return false
 donor_mesh=mesh;qualified_leaf=leaves
 return true

func _fit(v,rec:Dictionary,p:Node3D)->bool:
 # Entire conservative physical and actual orthographic ground-projected
 # AABB for both new mesh parts must remain within the exact same convex
 # current 3x3 stock mask. No shaded pixels over walkable/fog cells.
 var mask:Array=rec.mask
 for mesh:MeshInstance3D in p.find_children("*","MeshInstance3D",true,false):
  if mesh.mesh==null:return false
  var lo:=Vector2i(2147483647,2147483647);var hi:=Vector2i(-2147483647,-2147483647)
  for i:int in range(8):
   var q:Vector3=mesh.global_transform*mesh.mesh.get_aabb().get_endpoint(i)
   if v.camera.is_position_behind(q):return false
   var projected:Vector3=v.ground_on_screen(v.camera.unproject_position(q))
   for point:Vector3 in [q,projected]:
    var c:Vector2i=v.cell_at(point)
    lo=Vector2i(mini(lo.x,c.x),mini(lo.y,c.y));hi=Vector2i(maxi(hi.x,c.x),maxi(hi.y,c.y))
  for y:int in range(lo.y,hi.y+1):
   for x:int in range(lo.x,hi.x+1):
    var c:=Vector2i(x,y)
    if c not in mask or not _current(v,c):return false
 return true

func _camera_ratio(v)->Vector2:
 var axis:Vector3=v.camera.global_transform.basis.z
 if axis.y<=.001:return Vector2(INF,INF)
 return Vector2(axis.x,axis.z)/axis.y
func _same_fit(v,rec:Dictionary,row:Dictionary)->bool:
 return is_instance_valid(row.donor) and row.donor.get_parent()==v.world and row.donor.global_transform.is_equal_approx(row.pose) and _camera_ratio(v).is_equal_approx(row.camera_ratio) and rec.mask==row.mask
func _mount(v,rec:Dictionary)->bool:
 var id:int=rec.id
 var p:=Node3D.new();p.name="R171CurrentBerryPresentation";p.set_meta("r171_render_only",true)
 p.position=rec.center;p.rotation.y=.17+(id%3)*.37;p.hide()
 var leaf:=MeshInstance3D.new();leaf.mesh=donor_mesh
 for i:int in range(qualified_leaf.size()):leaf.set_surface_override_material(i,qualified_leaf[i])
 leaf.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;p.add_child(leaf)
 var fruit:=MeshInstance3D.new();fruit.mesh=fruit_mesh;fruit.material_override=fruit_material
 fruit.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;p.add_child(fruit)
 v.world.add_child(p)
 var fit:=false
 for s:float in [1.15,1.0,.90,.80,.70]:
  p.scale=Vector3.ONE*s
  if _fit(v,rec,p):fit=true;break
 if not fit:p.free();return false
 var old:MeshInstance3D=rec.old
 # No modification of old mesh, transform, visibility, or query identity.
 # Keep donor outside resource_views: actual inspection/command geometry
 # still traverses only the original native marker's retained old child.
 active[id]={"donor":p,"leaf":leaf,"fruit":fruit,"old":old,"old_mesh":old.mesh,"old_layers":old.layers,"old_shadow":old.cast_shadow,"marker":rec.marker,"pose":p.global_transform,"camera_ratio":_camera_ratio(v),"mask":rec.mask.duplicate()}
 old.layers=0;old.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 p.show()
 return true

func tick(v)->void:
 if not Scope.active_view(v) or v.camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:
  if not active.is_empty():reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 for id:int in active.keys():
  var rec:=_eligible(v,id)
  if rec.is_empty() or not _same_fit(v,rec,active[id]):_restore(id)
 if active.size()>=MAX_ACTIVE or not error.is_empty():return
 var rows:Array=[]
 for id:int in v.sim.satellite_fields:
  if active.has(id) or (fit_held.has(id) and Vector2(fit_held[id]).is_equal_approx(_camera_ratio(v))):continue
  var rec:=_eligible(v,id)
  if not rec.is_empty():rows.append(rec)
 if rows.is_empty():return
 rows.sort_custom(func(a,b):return a.rank<b.rank)
 var frame:int=Engine.get_process_frames()
 if frame==last_frame:return
 last_frame=frame
 if not _qualified(v):error="exact current authored shrub source held";return
 if not _mount(v,rows[0]):fit_held[rows[0].id]=_camera_ratio(v)

func receipt(v)->Dictionary:
 var rows:Array=[]
 if Scope.active_view(v) and model_id==v.sim.get_instance_id():
  for id:int in active:
   var rec:=_eligible(v,id);var row:Dictionary=active[id]
   if rec.is_empty() or not is_instance_valid(row.donor) or not row.donor.is_visible_in_tree() or row.leaf.mesh!=donor_mesh or row.fruit.mesh!=fruit_mesh or not _same_fit(v,rec,row):continue
   var texture_ok:=true
   for slot:int in range(2):
    if row.leaf.get_active_material(slot)!=qualified_leaf[slot] or qualified_leaf[slot].albedo_texture!=donor_mesh.surface_get_material(slot).albedo_texture:texture_ok=false
   if not texture_ok or row.fruit.material_override!=fruit_material:continue
   rows.append({"id":id,"actual_native_marker_query_retained":true,"actual_full_current_mask_cells":rec.mask.size(),"actual_physical_projected_fit":true,"actual_authored_foliage_triangles":SOURCE_TRIANGLES,"actual_original_leaf_map_pixels":[512,512],"actual_original_leaf_maps_bound":true,"actual_smooth_original_game_fruit_triangles":FRUIT_TRIANGLES,"actual_donor_scale":row.donor.scale.x,"native_original_marker_render_hidden_only":true})
 return {"schema":PROFILE,"actual_current_satellite_berry_rows":rows,"max_current":MAX_ACTIVE,"actual_raster_verified":false,"physical_phone_verified":false,"error":error}
