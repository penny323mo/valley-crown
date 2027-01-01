extends RefCounted
## Exact current 4P visible paid market visual only. Authored CC0 original
## baked atlases are 1K diffuse, NOT a qualified 2K market material set.
## Keep old authoritative query mesh references/transforms and model/footprint;
## disable only the old front render layer/shadow after exact visual fit. No new paid capability.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const MarketArt=preload("res://frontier_market.gd")
const TownArt=preload("res://frontier_stronghold_town_art.gd")
const ROOT="res://art/native-r114-market/"
const SCALE:=.37
const PINS=[
 {"key":"baker","file":"tevy-bakers-awning-stall-lod0-standard.glb","sha":"b57853d577b3cef1a48f156a9587b6a55520136fd1c04114bf64a49abe6c02f1","tri":4546,"role":"awning_stall_0","node":"awning_stall_mesh","center_x":-.47,"source_min":Vector3(-1.2599525,0.,-.5700178),"source_max":Vector3(1.2599525,2.527,.7874533)},
 {"key":"cloth","file":"tevy-cloth-merchants-stall-lod0-standard.glb","sha":"57cfbc763c3215f3fbaebc9f45f338aa42b590970d9aab490a22d4289ab7f942","tri":4584,"role":"cloth_stall_0","node":"cloth_stall_mesh","center_x":.46,"source_min":Vector3(-.9899711,0.,-.6748960),"source_max":Vector3(.9899711,2.03,.3970073)}]
var packs:Dictionary={}
var rows:Dictionary={}
var attempted:Dictionary={}
var rear_mesh:ArrayMesh
var failed:=""
var last_frame:=-1
var model_id:=0
var six_mask:Array=[]

func reset():
 for r:Dictionary in rows.values():
  if is_instance_valid(r.old):
   r.old.layers=r.old_layers
   r.old.cast_shadow=r.old_shadow
  if is_instance_valid(r.group):
   if r.group.get_parent()!=null:r.group.get_parent().remove_child(r.group)
   r.group.queue_free()
 rows.clear();attempted.clear();packs.clear();rear_mesh=null
 failed="";last_frame=-1;model_id=0;six_mask.clear()

# Actual standard native 337 only. Keep legacy 4P and Web admissions.
func native_six(v)->bool:
 return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and SixScope.active_view(v) and v.get_tree().current_scene==v and v.sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity() and not v.sim.large_identity() and not v.r_native_six_practice_mode()

func _scope(v)->bool:return Scope.active_view(v) or native_six(v)

func _current(v,id:int)->Dictionary:
 if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return {}
 var s:Dictionary=v.sim.sites[id]
 if s.kind!="market" or not s.done or s.hp<=0. or s.get("ruined",false) or s.get("legacy_pad",false):return {}
 if not v.visible_now(s.pos):return {}
 var cells:Array=v.sim.site_footprint(s.kind,s.pos)
 if not v.sim.foundation_size("market").is_equal_approx(Vector2(2.70,2.00)):return {}
 var six:bool=native_six(v)
 if six:
  if s.owner!=v.seat or not v.sim.map.hex:return {}
  if six_mask.is_empty():six_mask=Occupancy.cells(v.sim.map,"market",true)
  if cells.size()!=six_mask.size() or not six_mask.all(func(c):return s.pos+c in cells):return {}
 else:
  if cells.size()!=21:return {}
  # Source square-rotate symmetric union of 5x3 and 3x5 native cells.
  for dx:int in range(-2,3):
   for dz:int in range(-2,3):
    if abs(dx)==2 and abs(dz)==2:continue
    if not (s.pos+Vector2i(dx,dz) in cells):return {}
 for cell in cells:
  if not v.visible_now(cell) or (six and not v.sim._visible(v.seat,cell)):return {}
 var h:Node3D=v.facilities[id].get("model")
 if not is_instance_valid(h) or not h.is_visible_in_tree() or h.name!="GrandPaidMarket":return {}
 var old:=h.get_node_or_null("MasonryAndOpenMarket") as MeshInstance3D
 var roof:=h.get_node_or_null("WeatheredRoof") as MeshInstance3D
 if not is_instance_valid(old) or not is_instance_valid(roof) or not old.visible or not roof.visible or old.mesh!=MarketArt.market_mesh or roof.mesh!=MarketArt.roof_mesh:return {}
 if not h.position.is_equal_approx(v.where(s.pos)) or not h.scale.is_equal_approx(Vector3.ONE) or not h.rotation.is_zero_approx():return {}
 if six and (h.get_parent()!=v.world or v.camera.is_position_behind(h.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position+Vector3.UP*.5))):return {}
 return {"holder":h,"old":old,"roof":roof,"cells":cells.duplicate(),"pos":s.pos,"owner":s.owner,"site":id}

func _orm(mat:BaseMaterial3D)->Texture2D:
 if mat is ORMMaterial3D:return mat.orm_texture
 if mat is StandardMaterial3D and mat.ao_enabled and mat.ao_texture!=null and mat.roughness_texture==mat.ao_texture:return mat.ao_texture
 return null

func _stall(parent:Node3D,p:Dictionary)->Dictionary:
 var base:=packs[p.key] as PackedScene
 if base==null:return {}
 var x:=base.instantiate() as Node3D
 if x==null:return {}
 parent.add_child(x)
 # Same uniform scale on both authored donors. Forebay begins +.221
 # world z, just beyond retained rear slab/front eave. Ground y=0.
 x.scale=Vector3.ONE*SCALE
 x.position=Vector3(p.center_x,0.,.221-p.source_min.z*SCALE)
 var meshes:Array=x.find_children("*","MeshInstance3D",true,false)
 if meshes.size()!=1:return {}
 var m:=meshes[0] as MeshInstance3D
 if m==null or m.name!=p.node or not m.mesh is ArrayMesh or m.mesh.get_surface_count()!=1 or m.mesh.surface_get_array_index_len(0)/3!=p.tri:return {}
 var mat:=m.get_active_material(0) as BaseMaterial3D
 if mat==null or mat.resource_name!=p.role or mat.albedo_texture==null or mat.normal_texture==null or not mat.normal_enabled or mat.albedo_texture.get_size()!=Vector2(1024,1024) or mat.normal_texture.get_size()!=Vector2(512,512):return {}
 var orm:=_orm(mat)
 if orm==null or orm.get_size()!=Vector2(256,256):return {}
 # Transform actual mesh AABB to old holder coordinates; reject changed
 # imported hierarchy, scale, orientation, out-of-footprint geometry.
 var b:AABB=(parent.get_parent().global_transform.affine_inverse()*m.global_transform)*m.mesh.get_aabb()
 var want_min:Vector3=x.position+p.source_min*SCALE
 var want_max:Vector3=x.position+p.source_max*SCALE
 if not b.position.is_equal_approx(want_min) and b.position.distance_to(want_min)>.004:return {}
 if not b.end.is_equal_approx(want_max) and b.end.distance_to(want_max)>.004:return {}
 if b.position.x<-.975 or b.end.x>.975 or b.position.z<.215 or b.end.z>.727 or absf(b.position.y)>.004:return {}
 return {"node":m,"role":p.role,"triangles":p.tri,"bounds":b,"diffuse":mat.albedo_texture,"normal":mat.normal_texture,"orm":orm,"source_sha":p.sha}

# Whole conservative actual world XZ AABB for each rendered new mesh
# must fit the pre-existing legal occupied axial-cell union. No fake
# blockage or projection outside the native model's paid footprint.
func _six_fit(v,g:Dictionary,mesh:MeshInstance3D)->bool:
 var origin:Vector3=v.where(g.pos)
 var box:AABB=mesh.global_transform*mesh.mesh.get_aabb()
 var lo:=Vector2(box.position.x-origin.x,box.position.z-origin.z)
 var hi:=Vector2(box.end.x-origin.x,box.end.z-origin.z)
 var rect:Array[Vector2]=[lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)]
 var farthest:float=0.
 for q:Vector2 in rect:farthest=maxf(farthest,q.length())
 var reach:int=ceili(farthest/(v.CELL*.5))+3
 if reach>10:return false
 var tile:=Occupancy.vertices(v.sim.map)
 for cell:Vector2i in v.sim.map.area(g.pos,reach):
  if cell in g.cells:continue
  var at:Vector3=v.where(cell)-origin
  var poly:Array[Vector2]=[]
  for q:Vector2 in tile:poly.append(q+Vector2(at.x,at.z))
  if Occupancy.convex_overlap(rect,poly):return false
 return box.position.y>=origin.y-.005

func _mount(g:Dictionary,v)->bool:
 var h:Node3D=g.holder
 var old:MeshInstance3D=g.old
 var roof:MeshInstance3D=g.roof
 var query:Array=TownArt.meshes(h)
 # Cache exact old gameplay hit/occlusion bodies before adding any new
 # visual nodes. Do not hide old mesh (visible drives TownArt query);
 # turn off rendering/shadow only once complete new visual is valid.
 if query.size()!=2 or not (old in query) or not (roof in query) or old.layers==0:return false
 if rear_mesh==null:rear_mesh=MarketArt.new().make_market(true)
 if rear_mesh==null:return false
 var group:=Node3D.new()
 group.name="R114AuthoredMerchantVisualOnly"
 h.add_child(group);group.hide()
 var rear:=MeshInstance3D.new()
 rear.name="RetainedOldRearVisual";rear.mesh=rear_mesh;group.add_child(rear)
 var a:=_stall(group,PINS[0]);var b:=_stall(group,PINS[1])
 if a.is_empty() or b.is_empty() or a.bounds.end.x+.05>b.bounds.position.x or (native_six(v) and (not _six_fit(v,g,rear) or not _six_fit(v,g,a.node) or not _six_fit(v,g,b.node))):
  h.remove_child(group);group.queue_free();return false
 # Old query exact mesh ref/transform/layers archived; root metadata still
 # includes only old authored-query geometry. Native selection and cells
 # remain unchanged. The old complete rendered front is retired.
 var row={"holder":h,"old":old,"roof":roof,"group":group,"old_layers":old.layers,"old_shadow":old.cast_shadow,"old_mesh":old.mesh,"old_transform":old.transform,"roof_mesh":roof.mesh,"roof_transform":roof.transform,"query":query.duplicate(),"stalls":[a,b],"cells":g.cells,"pos":g.pos,"owner":g.owner,"site":g.site}
 old.layers=0;old.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 group.show()
 if TownArt.meshes(h)!=query or old.mesh!=row.old_mesh or old.transform!=row.old_transform or roof.mesh!=row.roof_mesh or roof.transform!=row.roof_transform:
  old.layers=row.old_layers;old.cast_shadow=row.old_shadow
  h.remove_child(group);group.queue_free();return false
 rows[h.get_instance_id()]=row
 return true

func _retire(id:int):
 var r:Dictionary=rows[id]
 if is_instance_valid(r.old) and r.old.mesh==r.old_mesh and r.old.transform==r.old_transform:
  if r.old.layers==0:r.old.layers=r.old_layers
  if r.old.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:r.old.cast_shadow=r.old_shadow
 if is_instance_valid(r.group):
  if r.group.get_parent()!=null:r.group.get_parent().remove_child(r.group)
  r.group.queue_free()
 rows.erase(id);attempted.erase(id)

func retire_six(v):
 if not native_six(v):return
 for hid:int in rows.keys():
  var r:Dictionary=rows[hid]
  if _current(v,r.site).is_empty():_retire(hid)

func tick(v,busy:bool=false):
 if not _scope(v):
  if not rows.is_empty():reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 var six:bool=native_six(v)
 if six:
  retire_six(v)
  if busy or rows.size()>=1 or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or not v.touch.positions.is_empty():return
 if not failed.is_empty():return
 var frame:=Engine.get_process_frames()
 if frame==last_frame:return
 for id in v.sim.sites.size():
  var g:=_current(v,id)
  if g.is_empty():continue
  var h:Node3D=g.holder
  var hid:=h.get_instance_id()
  if attempted.has(hid):continue
  last_frame=frame
  for p:Dictionary in PINS:
   if packs.has(p.key):continue
   if six and FileAccess.get_sha256(ROOT+p.file)!=p.sha:failed="exact native market source SHA held";return
   var scene:=ResourceLoader.load(ROOT+p.file,"PackedScene") as PackedScene
   if scene==null:failed="exact authored market donor import unavailable: "+str(p.key)
   else:packs[p.key]=scene
   return
  attempted[hid]=true
  if not _mount(g,v):failed="authored market actual geometry/material/old query guard HOLD"
  return

func receipt(v)->Dictionary:
 var actual:Array=[]
 if _scope(v):
  for id in v.sim.sites.size():
   var g:=_current(v,id)
   if g.is_empty():continue
   var h:Node3D=g.holder
   var r:Dictionary=rows.get(h.get_instance_id(),{})
   if r.is_empty() or not is_instance_valid(r.group) or not r.group.is_visible_in_tree() or g.cells!=r.cells or g.owner!=r.owner or g.pos!=r.pos or TownArt.meshes(h)!=r.query or r.old.mesh!=r.old_mesh or r.old.transform!=r.old_transform or r.old.layers!=0 or r.roof.mesh!=r.roof_mesh or r.roof.transform!=r.roof_transform:continue
   var material_rows:Array=[]
   for p:Dictionary in r.stalls:
    if not is_instance_valid(p.node) or not p.node.is_visible_in_tree():continue
    var mat:=p.node.get_active_material(0) as BaseMaterial3D
    if mat==null or mat.albedo_texture!=p.diffuse or mat.normal_texture!=p.normal or _orm(mat)!=p.orm:continue
    material_rows.append({"role":p.role,"triangles":p.triangles,"diffuse_pixels":[1024,1024],"normal_pixels":[512,512],"orm_pixels":[256,256],"converted_source_sha256":p.source_sha,"actual_local_bounds":[[p.bounds.position.x,p.bounds.position.y,p.bounds.position.z],[p.bounds.size.x,p.bounds.size.y,p.bounds.size.z]]})
   if material_rows.size()==2:actual.append({"site":id,"owner":g.owner,"actual_query_mesh_preserved":true,"actual_native_cells":g.cells.size(),"actual_hex_fit":native_six(v),"actual_merchant_rows":material_rows})
 return {"schema":"vc-r114-authored-market/1","actual_markets":actual,"actual_merchant_geometry":not actual.is_empty(),"hd_quality_ready":false,"quality_hold":"mixed original 1K atlases with no separate source material mask; retained existing rear/roof not newly 2K; no fabricated 2K maps","reason":failed,"physical_phone":false,"actual_raster":false}
