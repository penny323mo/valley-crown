extends RefCounted
## Distinct current 4P paid-market visual layer, after exact R114 baseline.
## Original source partitions, native root/roof/query/21 cells and original
## retained goods/rail material refs. 2K wood; original 1K fabric design
## with genuine photographic 2K detail, NOT a full 2K fabric atlas.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const LinenSource=preload("res://frontier_r83_native_worker_detail.gd")
var six_linen=LinenSource.new()
# Retain at most four exact semantic material resources while the one
# market's render nodes retire/return. Never recycle a shader RID during
# a deferred render-node retire; immutable source samplers stay shared.
var six_material_cache:Dictionary={}
func _scope(v)->bool:return Scope.active_view(v) or (v.has_method("r116_native_six_market_mode") and v.r116_native_six_market_mode())
const TownArt=preload("res://frontier_stronghold_town_art.gd")
const ASSET_ROOT="res://art/native-r116-market/"
const SHADER_PATH="res://frontier_r116_market_semantic_pbr.gdshader"
const SHADER_SHA="18254c7ad5b255bbf32baba9091f51e87847ae8c3a834d506beb462f38776055"
const ROLE_PINS=[
 {"key":"baker","file":"tevy-bakers-awning-stall-lod0-semantic-r115.glb","sha":"62e7a54a897d0133d9691620f52a412a192a095051aa7c6554e9024a174a17a2","prior_sha":"b57853d577b3cef1a48f156a9587b6a55520136fd1c04114bf64a49abe6c02f1","node":"awning_stall_mesh","total":4546,"center_x":-.47,"source_min":Vector3(-1.2599525,0.,-.5700178),"source_max":Vector3(1.2599525,2.527,.7874533),"roles":{"R115_retained_bread_basket_sack":{"tri":3608,"kind":"retained"},"R115_wood_frame_counter":{"tri":234,"kind":"wood"},"R115_striped_awning":{"tri":704,"kind":"fabric"}}},
 {"key":"cloth","file":"tevy-cloth-merchants-stall-lod0-semantic-r115.glb","sha":"560285e13f0abc1c40ec19442092ff9e13f90888851a291edfe09bb91d92324a","prior_sha":"57cfbc763c3215f3fbaebc9f45f338aa42b590970d9aab490a22d4289ab7f942","node":"cloth_stall_mesh","total":4584,"center_x":.46,"source_min":Vector3(-.9899711,0.,-.6748960),"source_max":Vector3(.9899711,2.03,.3970073),"roles":{"R115_retained_rail_degenerate_original_uv":{"tri":40,"kind":"retained"},"R115_wood_frame_counter":{"tri":212,"kind":"wood"},"R115_dyed_merchant_fabric":{"tri":4332,"kind":"fabric"}}}]
const MAP_PINS={
 "wood_diff":{"owner":"architecture","key":"timber_diff","sha":"90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413","size":Vector2i(2048,2048)},
 "wood_normal":{"owner":"architecture","key":"timber_normal","sha":"2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99","size":Vector2i(1024,1024)},
 "wood_arm":{"owner":"architecture","key":"timber_arm","sha":"24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095","size":Vector2i(1024,1024)},
 "linen_diff":{"owner":"worker","key":"diff","sha":"7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682","size":Vector2i(2048,2052)},
 "linen_normal":{"owner":"worker","key":"normal","sha":"90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661","size":Vector2i(1024,1026)}}
const MAP_ORDER=["wood_diff","wood_normal","wood_arm","linen_diff","linen_normal"]
const SCALE:=.37
const UV_RATIO:=1024./700.
var packs:Dictionary={}
var textures:Dictionary={}
var shader:Shader
var rows:Dictionary={}
var attempted:Dictionary={}
var failures:Dictionary={}
var fail_source:=""
var model_id:=0
var last_frame:=-1

func reset():
 for r:Dictionary in rows.values():
  for k:Dictionary in r.prior_nodes:
   if is_instance_valid(k.node):k.node.visible=k.was_visible
  if is_instance_valid(r.group):
   if r.group.get_parent()!=null:r.group.get_parent().remove_child(r.group)
   r.group.queue_free()
 rows.clear();attempted.clear();failures.clear();packs.clear();textures.clear();shader=null;six_linen.reset();six_material_cache.clear()
 fail_source="";model_id=0;last_frame=-1

func _base(v,id:int)->Dictionary:
 var g:Dictionary=v.r114_authored_market._current(v,id)
 if g.is_empty():return {}
 # Cross-check actual model sight in addition to existing current view sight.
 for c:Vector2i in g.cells:
  if not v.sim._visible(v.seat,c):return {}
 var h:Node3D=g.holder
 var r:Dictionary=v.r114_authored_market.rows.get(h.get_instance_id(),{})
 if r.is_empty() or not is_instance_valid(r.group) or not r.group.is_visible_in_tree() or g.cells!=r.cells or g.owner!=r.owner or g.pos!=r.pos or TownArt.meshes(h)!=r.query or r.old.mesh!=r.old_mesh or r.old.transform!=r.old_transform or not r.old.visible or r.old.layers!=0 or r.roof.mesh!=r.roof_mesh or r.roof.transform!=r.roof_transform or not r.roof.is_visible_in_tree() or r.stalls.size()!=2:return {}
 var rear:=r.group.get_node_or_null("RetainedOldRearVisual") as MeshInstance3D
 if not is_instance_valid(rear) or not rear.is_visible_in_tree() or rear.mesh!=v.r114_authored_market.rear_mesh:return {}
 return {"g":g,"r":r,"rear":rear}

func _orm(base:BaseMaterial3D)->Texture2D:
 if base is ORMMaterial3D:return base.orm_texture
 if base is StandardMaterial3D and base.ao_enabled and base.ao_texture!=null and base.roughness_texture==base.ao_texture:return base.ao_texture
 return null

func _load_map(v,k:String,frame:int)->bool:
 var p:Dictionary=MAP_PINS[k]
 var tex:Texture2D
 # Borrow the already verified exact existing GPU resources; only if absent
 # let their existing owner do one exact pinned map decode/upload per frame.
 if p.owner=="architecture":
  var owner=v.r142_keep.r296_ashlar if v.r114_authored_market.native_six(v) else v.r82_native_architecture
  if not owner.textures.has(p.key):
   if owner.last_upload_frame==frame:return true
   owner.last_upload_frame=frame
   if not owner._texture(p.key):return false
  tex=owner.textures.get(p.key)
 else:
  var owner=six_linen if v.r114_authored_market.native_six(v) else v.r83_worker_detail
  if not owner.cloth_textures.has(p.key):
   if owner.last_load_frame==frame:return true
   owner.last_load_frame=frame
   if not owner._load_tex(p.key):return false
  tex=owner.cloth_textures.get(p.key)
 if tex==null or Vector2i(tex.get_width(),tex.get_height())!=p.size or not tex.resource_name.contains(p.sha):return false
 textures[k]=tex
 return true

func _prior_mat(old:Dictionary,p:Dictionary)->BaseMaterial3D:
 var m:=old.node as MeshInstance3D
 if not is_instance_valid(m) or not m.is_visible_in_tree() or old.source_sha!=p.prior_sha or old.triangles!=p.total or not m.mesh is ArrayMesh or m.mesh.get_surface_count()!=1 or m.mesh.surface_get_array_index_len(0)/3!=p.total:return null
 var mat:=m.get_active_material(0) as BaseMaterial3D
 if mat==null or mat.albedo_texture!=old.diffuse or mat.normal_texture!=old.normal or _orm(mat)!=old.orm or mat.albedo_texture.get_size()!=Vector2(1024,1024) or mat.normal_texture.get_size()!=Vector2(512,512) or old.orm.get_size()!=Vector2(256,256):return null
 return mat

func _uv2_valid(mesh:ArrayMesh,slot:int,role_kind:String)->bool:
 var arr:Array=mesh.surface_get_arrays(slot)
 var n:int=arr[Mesh.ARRAY_VERTEX].size()
 if n==0 or arr[Mesh.ARRAY_NORMAL]==null or arr[Mesh.ARRAY_NORMAL].size()!=n or arr[Mesh.ARRAY_COLOR]==null or arr[Mesh.ARRAY_COLOR].size()!=n:return false
 var uv=arr[Mesh.ARRAY_TEX_UV]
 if uv==null or uv.size()!=n:return false
 # Original retained bread/basket/sack/degenerate rail never samples UV2.
 if role_kind=="retained":return true
 var uv2=arr[Mesh.ARRAY_TEX_UV2]
 if uv2==null or uv2.size()!=n:return false
 for i:int in n:
  if uv2[i].distance_to(uv[i]*UV_RATIO)>.0015:return false
 # No degenerate UV triangles on texture-upgraded roles; original rail
 # component specifically held offline because 20 faces were degenerate.
 var ix=arr[Mesh.ARRAY_INDEX]
 if ix==null or ix.is_empty():return false
 for j:int in range(0,ix.size(),3):
  var a:Vector2=uv[ix[j+1]]-uv[ix[j]]
  var b:Vector2=uv[ix[j+2]]-uv[ix[j]]
  if absf(a.cross(b))<0.000000001:return false
 return true

func _new_mat(kind:String,prior:BaseMaterial3D,six:bool=false)->ShaderMaterial:
 var key:Array=[kind,prior]
 if six and six_material_cache.has(key):return six_material_cache[key]
 if six and six_material_cache.size()>=4:return null
 var mat:=ShaderMaterial.new()
 mat.shader=shader
 mat.set_shader_parameter("material_mode",0 if kind=="wood" else 1)
 mat.set_shader_parameter("original_colour",prior.albedo_texture)
 mat.set_shader_parameter("original_normal",prior.normal_texture)
 mat.set_shader_parameter("original_arm",_orm(prior))
 mat.set_shader_parameter("actual_detail_colour",textures.wood_diff if kind=="wood" else textures.linen_diff)
 mat.set_shader_parameter("actual_detail_normal",textures.wood_normal if kind=="wood" else textures.linen_normal)
 mat.set_shader_parameter("actual_wood_arm",textures.wood_arm)
 if six:six_material_cache[key]=mat
 return mat

func _mat_current(m:MeshInstance3D,row:Dictionary)->bool:
 var active:=m.get_active_material(row.slot)
 if active!=row.material:return false
 var prior:BaseMaterial3D=row.prior
 if row.kind=="retained":
  return active==prior and prior.albedo_texture==row.diff and prior.normal_texture==row.normal and _orm(prior)==row.arm
 var mat:=active as ShaderMaterial
 if mat==null or mat.shader!=shader or mat.shader.code.sha256_text()!=SHADER_SHA:return false
 var mode:Variant=mat.get_shader_parameter("material_mode")
 if typeof(mode)!=TYPE_INT or mode!=(0 if row.kind=="wood" else 1):return false
 return mat.get_shader_parameter("original_colour")==row.diff and mat.get_shader_parameter("original_normal")==row.normal and mat.get_shader_parameter("original_arm")==row.arm and mat.get_shader_parameter("actual_detail_colour")==(textures.wood_diff if row.kind=="wood" else textures.linen_diff) and mat.get_shader_parameter("actual_detail_normal")==(textures.wood_normal if row.kind=="wood" else textures.linen_normal) and mat.get_shader_parameter("actual_wood_arm")==textures.wood_arm

func _new_stall(group:Node3D,h:Node3D,old:Dictionary,p:Dictionary,six:bool=false)->Dictionary:
 var prior:=_prior_mat(old,p)
 if prior==null:return {}
 var pack:=packs[p.key] as PackedScene
 if pack==null:return {}
 var x:=pack.instantiate() as Node3D
 if x==null:return {}
 group.add_child(x)
 x.scale=Vector3.ONE*SCALE
 x.position=Vector3(p.center_x,0.,.221-p.source_min.z*SCALE)
 var meshes:Array=x.find_children("*","MeshInstance3D",true,false)
 if meshes.size()!=1:return {}
 var m:=meshes[0] as MeshInstance3D
 if m==null or m.name!=p.node or not m.mesh is ArrayMesh or m.mesh.get_surface_count()!=3:return {}
 var old_node:=old.node as MeshInstance3D
 if not m.global_transform.is_equal_approx(old_node.global_transform):return {}
 var b:AABB=(h.global_transform.affine_inverse()*m.global_transform)*m.mesh.get_aabb()
 if b.position.distance_to(old.bounds.position)>.004 or b.end.distance_to(old.bounds.end)>.004 or b.position.x<-.975 or b.end.x>.975 or b.position.z<.215 or b.end.z>.727 or absf(b.position.y)>.004:return {}
 var roles:Dictionary=p.roles
 var seen:Dictionary={}
 var out:Array=[]
 var tri:=0
 for slot:int in range(m.mesh.get_surface_count()):
  var original:=m.mesh.surface_get_material(slot) as BaseMaterial3D
  if original==null or not roles.has(original.resource_name) or seen.has(original.resource_name):return {}
  var pin:Dictionary=roles[original.resource_name]
  var count:int=int(m.mesh.surface_get_array_index_len(slot)/3)
  if count!=pin.tri or not _uv2_valid(m.mesh,slot,pin.kind):return {}
  if original.albedo_texture==null or original.normal_texture==null or original.albedo_texture.get_size()!=Vector2(1024,1024) or original.normal_texture.get_size()!=Vector2(512,512):return {}
  var old_arm:=_orm(original)
  if old_arm==null or old_arm.get_size()!=Vector2(256,256):return {}
  # Preserve the actual R114 original material instance for goods/rail,
  # not merely a same-shaped separately imported atlas. All fabric design
  # sampler uniforms also point to that exact prior material's textures.
  var new_mat:Material=prior if pin.kind=="retained" else _new_mat(pin.kind,prior,six)
  if new_mat==null:return {}
  m.set_surface_override_material(slot,new_mat)
  var row={"slot":slot,"role":original.resource_name,"kind":pin.kind,"triangles":count,"material":new_mat,"prior":prior,"diff":prior.albedo_texture,"normal":prior.normal_texture,"arm":_orm(prior),"mesh":m.mesh}
  if not _mat_current(m,row):return {}
  seen[original.resource_name]=true;tri+=count;out.append(row)
 if tri!=p.total or seen.size()!=3:return {}
 return {"node":m,"mesh":m.mesh,"prior_node":old_node,"prior_visible":old_node.visible,"prior_mesh":old_node.mesh,"prior_transform":old_node.global_transform,"source_sha":p.sha,"bounds":b,"surfaces":out}

func _mount(base:Dictionary,v)->bool:
 var g:Dictionary=base.g;var r:Dictionary=base.r
 var h:Node3D=g.holder
 var group:=Node3D.new()
 group.name="R116SemanticMarketVisualOnly"
 r.group.add_child(group);group.hide()
 var ordered:Dictionary={}
 for old:Dictionary in r.stalls:ordered[old.source_sha]=old
 var six:bool=v.r114_authored_market.native_six(v)
 var a:=_new_stall(group,h,ordered.get(ROLE_PINS[0].prior_sha,{}),ROLE_PINS[0],six) if ordered.has(ROLE_PINS[0].prior_sha) else {}
 var b:=_new_stall(group,h,ordered.get(ROLE_PINS[1].prior_sha,{}),ROLE_PINS[1],six) if ordered.has(ROLE_PINS[1].prior_sha) else {}
 if a.is_empty() or b.is_empty() or a.bounds.end.x+.05>b.bounds.position.x or (v.r114_authored_market.native_six(v) and (not v.r114_authored_market._six_fit(v,g,a.node) or not v.r114_authored_market._six_fit(v,g,b.node))):
  r.group.remove_child(group);group.queue_free();return false
 var old_nodes:Array=[{"node":a.prior_node,"was_visible":a.prior_visible},{"node":b.prior_node,"was_visible":b.prior_visible}]
 # Both source packs and all five exact shared maps confirmed before
 # touching old visual visibility; no asset decode or upload in this commit.
 for k:Dictionary in old_nodes:k.node.hide()
 group.show()
 if TownArt.meshes(h)!=r.query or r.old.mesh!=r.old_mesh or r.old.transform!=r.old_transform or r.roof.mesh!=r.roof_mesh or r.roof.transform!=r.roof_transform or not base.rear.is_visible_in_tree():
  for k:Dictionary in old_nodes:k.node.visible=k.was_visible
  r.group.remove_child(group);group.queue_free();return false
 rows[h.get_instance_id()]={"group":group,"prior_nodes":old_nodes,"stalls":[a,b],"holder":h,"rear":base.rear,"rear_mesh":base.rear.mesh,"query":r.query,"cells":g.cells,"owner":g.owner,"pos":g.pos,"site":g.site}
 return true

func retire_six(v):
 if not v.r114_authored_market.native_six(v):return
 for hid:int in rows.keys():
  var r:Dictionary=rows[hid]
  if _base(v,r.site).is_empty():
   for k:Dictionary in r.prior_nodes:
    if is_instance_valid(k.node):k.node.visible=k.was_visible
   if is_instance_valid(r.group):
    if r.group.get_parent()!=null:r.group.get_parent().remove_child(r.group)
    r.group.queue_free()
   rows.erase(hid);attempted.erase(hid)

func tick(v,busy:bool=false):
 if not _scope(v):
  if not rows.is_empty():reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not fail_source.is_empty():return
 var six:bool=v.r114_authored_market.native_six(v)
 if six and (busy or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or not v.pending.is_empty() or not v.touch.positions.is_empty()):return
 var frame:=Engine.get_process_frames()
 if frame==last_frame or frame==v.r114_authored_market.last_frame:return
 if not six and (frame==v.r82_native_architecture.last_upload_frame or frame==v.r83_worker_detail.last_load_frame):return
 for id:int in range(v.sim.sites.size()):
  var base:=_base(v,id)
  if base.is_empty():continue
  var h:Node3D=base.g.holder
  var hid:int=h.get_instance_id()
  if attempted.has(hid):continue
  last_frame=frame
  for p:Dictionary in ROLE_PINS:
   if packs.has(p.key):continue
   if six and FileAccess.get_sha256(ASSET_ROOT+p.file)!=p.sha:fail_source="exact native semantic market SHA held";return
   var pack:=ResourceLoader.load(ASSET_ROOT+p.file,"PackedScene") as PackedScene
   if pack==null:fail_source="semantic original source pack import missing "+str(p.key)
   else:packs[p.key]=pack
   return
  for k:String in MAP_ORDER:
   if textures.has(k):continue
   if not _load_map(v,k,frame):fail_source="exact shared original map held "+k
   return
  if shader==null:
   var sh:=ResourceLoader.load(SHADER_PATH,"Shader") as Shader
   if sh==null or sh.code.sha256_text()!=SHADER_SHA:fail_source="exact semantic PBR shader source mismatch"
   else:shader=sh
   return
  attempted[hid]=true
  if not _mount(base,v):failures[hid]="semantic source role/UV2/actual material/retained query guard HOLD; R114 baseline retained"
  return

func receipt(v)->Dictionary:
 var actual:Array=[]
 if _scope(v):
  for id:int in range(v.sim.sites.size()):
   var base:=_base(v,id)
   if base.is_empty():continue
   var holder:Node3D=base.g.holder
   var r:Dictionary=rows.get(holder.get_instance_id(),{})
   if r.is_empty() or not is_instance_valid(r.group) or not r.group.is_visible_in_tree() or r.query!=base.r.query or r.cells!=base.g.cells or r.owner!=base.g.owner or r.pos!=base.g.pos or r.rear!=base.rear or r.rear.mesh!=r.rear_mesh:continue
   var stalls:Array=[]
   for p:Dictionary in r.stalls:
    var node:MeshInstance3D=p.node
    var old_node:MeshInstance3D=p.prior_node
    if not is_instance_valid(node) or not node.is_visible_in_tree() or node.mesh!=p.mesh or not is_instance_valid(old_node) or old_node.visible or old_node.mesh!=p.prior_mesh or not old_node.global_transform.is_equal_approx(p.prior_transform):continue
    var roles:Array=[]
    for role:Dictionary in p.surfaces:
     if node.mesh!=role.mesh or not _mat_current(node,role):continue
     var detail:Dictionary={}
     if role.kind!="retained":
      var colour:String="wood_diff" if role.kind=="wood" else "linen_diff"
      var normal:String="wood_normal" if role.kind=="wood" else "linen_normal"
      detail={"diffuse_pixels":[textures[colour].get_width(),textures[colour].get_height()],"diffuse_source_sha256":MAP_PINS[colour].sha,"normal_pixels":[textures[normal].get_width(),textures[normal].get_height()],"normal_source_sha256":MAP_PINS[normal].sha,"arm_pixels":[1024,1024] if role.kind=="wood" else [256,256],"arm_source_sha256":MAP_PINS.wood_arm.sha if role.kind=="wood" else null,"exact_original_pattern_retained":role.kind=="fabric","uv2_formula":"original decoded atlas pixel/700"}
     roles.append({"role":role.role,"kind":role.kind,"actual_triangles":role.triangles,"actual_material_bound":true,"actual_exact_original_atlas_identity":true,"actual_exact_original_atlas_pixels":[[role.diff.get_width(),role.diff.get_height()],[role.normal.get_width(),role.normal.get_height()],[role.arm.get_width(),role.arm.get_height()]],"actual_retained_original_material_identity":role.kind=="retained","actual_detail":detail})
    if roles.size()==3:stalls.append({"actual_source_geometry_sha256":p.source_sha,"actual_local_bounds":[[p.bounds.position.x,p.bounds.position.y,p.bounds.position.z],[p.bounds.size.x,p.bounds.size.y,p.bounds.size.z]],"actual_roles":roles})
   if stalls.size()==2:actual.append({"site":id,"owner":r.owner,"actual_native_cells":r.cells.size(),"actual_original_query_and_roof_preserved":true,"actual_stalls":stalls})
 return {"schema":"vc-r116-market-semantic-hd/1","actual_markets":actual,"actual_merchant_geometry":not actual.is_empty(),"actual_structural_wood_2k_bound":not actual.is_empty(),"actual_fabric_2k_weave_detail_bound":not actual.is_empty(),"hd_quality_ready":false,"fabric_original_1k_pattern_and_256_arm_retained":true,"retained_props_original_atlas":true,"quality_hold":"native source binding alone not raster/phone acceptance; 1K original cloth pattern + genuine 2K weave detail, original props/rail 1K, rear/roof unchanged","source_hold":fail_source,"market_holds":failures.duplicate(),"loaded_packs":packs.keys(),"loaded_shared_maps":textures.keys(),"actual_raster":false,"physical_phone":false}
