extends RefCounted
## Presentation-only current native 4P atmosphere. No shader, geometry
## authority, resources, commands, collisions, map or model mutations.
## Plant skirts occupy only existing current woodland stock cells; tiny
## neutral stones occupy the existing current own 81-cell keep yard.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const RockPath="res://art/landscape/photo-ore-cluster.glb"
const RockPin="26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74"
const RockMap="res://art/landscape/photo-ore-cluster_boulder_01_diff_1k.jpg"
const BeechPin="3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f"
const MAX_SHRUBS=2
const MAX_STONES=2
const SHRUB_SIZE=Vector3(.65,.24,.47)
const STONE_SIZE=Vector3(.42,.11,.34)
var model_id:int=0
var shrubs:Dictionary={}
var stones:Array[MeshInstance3D]=[]
var stone_mesh:Mesh
var stone_finish:StandardMaterial3D
var rock_attempted:=false
var reason:=""
var checked_tick:int=-1

func reset():
 for id:int in shrubs.keys():_free_shrub(id)
 for n:MeshInstance3D in stones:
  if is_instance_valid(n):n.free()
 stones.clear();stone_mesh=null;stone_finish=null;rock_attempted=false;model_id=0;checked_tick=-1;reason=""

func _free_shrub(id:int):
 var n:MeshInstance3D=shrubs[id].node
 if is_instance_valid(n):n.free()
 shrubs.erase(id)

func _current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(v.seat,c)

func _fit(m:Mesh,size:Vector3,at:Vector3,yaw:float)->Transform3D:
 var b:=m.get_aabb()
 var basis:=Basis(Vector3.UP,yaw)*Basis.from_scale(size/b.size)
 return Transform3D(basis,at-basis*Vector3(b.get_center().x,b.position.y,b.get_center().z))

func _bounds(m:Mesh,tr:Transform3D)->AABB:
 var b:=m.get_aabb();var out:=AABB();var first:=true
 for x:float in [b.position.x,b.end.x]:
  for y:float in [b.position.y,b.end.y]:
   for z:float in [b.position.z,b.end.z]:
    var p:Vector3=tr*Vector3(x,y,z)
    if first:out=AABB(p,Vector3.ZERO);first=false
    else:out=out.expand(p)
 return out

func _contained(v,b:AABB,cells:Array)->bool:
 if cells.is_empty() or not cells.all(func(c):return _current(v,c)):return false
 var lo:Vector2i=v.cell_at(b.position-Vector3(.015,0,.015))
 var hi:Vector2i=v.cell_at(b.end+Vector3(.015,0,.015))
 for x:int in range(lo.x,hi.x+1):
  for y:int in range(lo.y,hi.y+1):
   var c:=Vector2i(x,y)
   if c not in cells or not _current(v,c) or v.sim.map.artery_cells.has(c):return false
 return true

func _onscreen(v,at:Vector3)->bool:
 return not v.camera.is_position_behind(at) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at))

func _triangle_count(m:Mesh)->int:
 if m==null:return 0
 var total:=0
 for i:int in m.get_surface_count():
  var a:Array=m.surface_get_arrays(i)
  if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()%3!=0:return 0
  total+=int(a[Mesh.ARRAY_INDEX].size()/3)
 return total

func _leaf(v)->Dictionary:
 var env=v.r82_environment
 if not env.species.has("beech") or env.beech_shade==null or env.TREES.beech.sha!=BeechPin:return {}
 var rows:Array=env.species.beech.rows
 for row:Dictionary in rows:
  var mat:=row.material as StandardMaterial3D
  if mat==null or mat.resource_name!="beech_leaves_lod2" or row.triangles!=3930 or row.slot!=0 or row.mesh.get_surface_count()!=1 or _triangle_count(row.mesh)!=3930:continue
  if mat.albedo_texture!=env.leaf_textures.get("beech") or mat.albedo_texture.get_width()!=2048 or mat.albedo_texture.get_height()!=2048 or env.beech_shade.albedo_texture!=mat.albedo_texture:return {}
  if mat.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or not is_equal_approx(mat.alpha_scissor_threshold,.36):return {}
  return {"mesh":row.mesh,"mat":env.beech_shade}
 return {}

func _stock_ok(v,id:int)->bool:
 var env=v.r82_environment
 if not env.installed.has(id) or id>=v.sim.stock.size():return false
 var row:Dictionary=env.installed[id];var pile:Dictionary=v.sim.stock[id]
 return pile.owner==v.seat and pile.kind==1 and pile.left>0 and is_instance_valid(row.piece) and row.piece.is_visible_in_tree() and row.piece.mesh==row.mesh and env._within_stock(v,pile,row.mesh) and env._in_camera(v,pile) and env._canopy_resolvable(v,pile,row.mesh) and v.sim.map.stock_mask.has(pile.pos) and v.sim.map.stock_mask[pile.pos].size()==25

func _mount_shrub(v,id:int,leaf:Dictionary)->void:
 if not _stock_ok(v,id):return
 var pile:Dictionary=v.sim.stock[id];var cells:Array=v.sim.map.stock_mask[pile.pos]
 # Current exact stock corners only. Favor the actual visible camera-side
 # corner. No open expansion tile or separate stock marker.
 var points:Array[Vector3]=[]
 for off:Vector2i in [Vector2i(-2,-2),Vector2i(-2,2),Vector2i(2,-2),Vector2i(2,2)]:
  var c:Vector2i=pile.pos+off
  if c not in cells:continue
  var at:Vector3=v.where(c)+Vector3(-float(off.x)*.09,.01,-float(off.y)*.09)
  if _onscreen(v,at):points.append(at)
 points.sort_custom(func(a,b):return v.camera.global_position.distance_squared_to(a)<v.camera.global_position.distance_squared_to(b))
 for at:Vector3 in points:
  var tr:=_fit(leaf.mesh,SHRUB_SIZE,at,float(id%7)*.31)
  if not _contained(v,_bounds(leaf.mesh,tr),cells):continue
  var n:=MeshInstance3D.new();n.name="WoodlandLowLeafSkirt"
  n.mesh=leaf.mesh;n.material_override=leaf.mat
  n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  v.world.add_child(n);n.global_transform=tr
  shrubs[id]={"node":n,"mesh":leaf.mesh,"mat":leaf.mat,"world_pose":tr};return

func _rock()->bool:
 if rock_attempted:return stone_mesh!=null and stone_finish!=null
 rock_attempted=true
 # Raw GLB bytes are pinned at source/pack audit; Godot export remaps the imported scene.
 if not ResourceLoader.exists(RockPath,"PackedScene"):return false
 var packed:=ResourceLoader.load(RockPath,"PackedScene") as PackedScene
 if packed==null:return false
 var source:=packed.instantiate()
 var rows:=source.find_children("*","MeshInstance3D",true,false)
 if rows.size()!=1:source.free();return false
 var n:MeshInstance3D=rows[0]
 var mesh:Mesh=n.mesh
 if mesh==null or mesh.get_surface_count()!=1 or _triangle_count(mesh)!=2040:source.free();return false
 var old:=n.get_active_material(0) as StandardMaterial3D
 if old==null or old.resource_name!="boulder_01" or old.albedo_texture==null or old.albedo_texture.get_width()!=512 or old.albedo_texture.resource_path!=RockMap:
  source.free();return false
 var m:=old.duplicate() as StandardMaterial3D
 source.free()
 if m==null:return false
 # Very small real scan stones, not another bright iron stock cluster.
 # No invented HD claim; source is actual 512 photo at micro-object scale.
 m.albedo_color=Color(.74,.70,.60)
 m.roughness=.94;m.metallic=0.;m.metallic_specular=.04
 m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 stone_mesh=mesh;stone_finish=m
 return true

func _yard(v)->Dictionary:
 if not v.keep_views.has(v.seat) or v.sim.players[v.seat].hp<=0.:return {}
 var cells:Array=v.sim.civic_keep_footprint(v.seat)
 if cells.size()!=81 or not cells.all(func(c):return _current(v,c)):return {}
 var h:Node3D=v.keep_views[v.seat]
 var old:=h.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if old==null or old.mesh==null or not old.is_visible_in_tree() or not v.r78_detailed_keep_receipt().original_visible_query_body_retained:return {}
 return {"holder":h,"cells":cells,"query":old}

func _stone_current(v,g:Dictionary,n:MeshInstance3D)->bool:
 if not is_instance_valid(n) or g.is_empty() or n.mesh!=stone_mesh or n.material_override!=stone_finish:return false
 return _contained(v,_bounds(n.mesh,n.global_transform),g.cells) and _onscreen(v,n.global_position)

func _mount_stones(v,g:Dictionary)->void:
 if g.is_empty() or not _rock():return
 var h:Node3D=g.holder;var query:MeshInstance3D=g.query
 # Actual castle query stays central; two low corner yard clusters well
 # away from the existing front gate (+Z). No obstruction/reservation.
 for offset:Vector3 in [Vector3(-2.65,.012,-.45),Vector3(2.65,.012,-.45)]:
  var at:Vector3=h.to_global(offset)
  if not _onscreen(v,at):continue
  var tr:=_fit(stone_mesh,STONE_SIZE,at,h.global_rotation.y+offset.x*.2)
  var b:=_bounds(stone_mesh,tr)
  if not _contained(v,b,g.cells) or query.mesh.get_aabb().grow(.08).has_point(query.to_local(at)):continue
  if stones.any(func(n):return is_instance_valid(n) and n.global_position.distance_to(tr.origin)<.2):continue
  var n:=MeshInstance3D.new();n.name="LowYardFieldstones";n.mesh=stone_mesh;n.material_override=stone_finish
  n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  v.world.add_child(n);n.global_transform=tr;stones.append(n)
  if stones.size()>=MAX_STONES:return

func tick(v):
 if not Scope.active_view(v):
  if model_id!=0:reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 # Remove immediately on fog/depletion/scope changes; only spawning is
 # tick-throttled. Same-frame pan/visibility changes cannot leak props.
 for id:int in shrubs.keys():
  var row:Dictionary=shrubs[id]
  if not _stock_ok(v,id) or not is_instance_valid(row.node) or not _onscreen(v,row.node.global_position):_free_shrub(id)
 var g:=_yard(v)
 for i:int in range(stones.size()-1,-1,-1):
  if not _stone_current(v,g,stones[i]):
   if is_instance_valid(stones[i]):stones[i].free()
   stones.remove_at(i)
 if checked_tick==v.sim.ticks:return
 checked_tick=v.sim.ticks
 var leaf:=_leaf(v)
 if not leaf.is_empty():
  for id:int in v.r82_environment.installed:
   if shrubs.size()>=MAX_SHRUBS:break
   if not shrubs.has(id):_mount_shrub(v,id,leaf)
 if stones.size()<MAX_STONES and not g.is_empty():_mount_stones(v,g)

func receipt(v)->Dictionary:
 var plant:Array=[];var yard:Array=[]
 if Scope.active_view(v):
  for id:int in shrubs:
   var row:Dictionary=shrubs[id];var n:MeshInstance3D=row.node
   if not _stock_ok(v,id) or not is_instance_valid(n) or not n.is_visible_in_tree() or n.mesh!=row.mesh or n.material_override!=row.mat:continue
   var pile:Dictionary=v.sim.stock[id]
   if _contained(v,_bounds(n.mesh,n.global_transform),v.sim.map.stock_mask[pile.pos]) and n.material_override.albedo_texture==v.r82_environment.leaf_textures.get("beech"):
    plant.append({"stock":id,"actual_source_triangles":3930,"actual_leaf_pixels":2048,"existing_current_stock_cells":25})
  var g:=_yard(v)
  for n:MeshInstance3D in stones:
   if _stone_current(v,g,n):yard.append({"actual_source_triangles":2040,"actual_source_photo_pixels":512,"source_asset_sha256":RockPin,"existing_current_keep_cells":81})
 return {"schema":"vc-r110-native-context-dressing/1","current_stock_skirts":plant,"current_yard_stones":yard,"extra_geometry_triangle_budget":MAX_SHRUBS*3930+MAX_STONES*2040,"native_model_changed":false,"new_stock_or_blockers":false,"actual_raster_verified":false,"private_source_only":true,"reason":reason}
