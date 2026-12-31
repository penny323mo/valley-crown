extends RefCounted
## Exact current 4P own paid AgeIII siege workshop art only, no new
## blacksmith facility/production/tech or native query changes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const OLD_SOURCE="res://art/settlement/siege-workshop.glb"
const OLD_SHA="ce1c27ae3ea7a893dd04b121a56a7589e614fe7bcf6a16d7f11d18ad0ccf08d3"
const SOURCE="res://art/native-r121-forge/tevy-blacksmith-forge-lod0-standard.glb"
const SOURCE_SHA="0ee382e9f4f25b083440605708fd15ea5e203861858d9e046f1ac9389a5bb533"
const ROOF_ROOT="res://art/native-r121-forge/roof/"
const FIT:=.25
const OFFSET:=Vector3(-.02126247,.02000280,-.00040212)
const NEW_BOX:=AABB(Vector3(-1.1737625,0.,-.87855765),Vector3(2.347525,1.83530423,1.7571153))
const OLD_BOX:=AABB(Vector3(-1.629,0.,-.972),Vector3(3.258,1.90346751,1.944))
const OLD_ROLES={"Stone":324,"Stone_Trim":676,"Timber":358,"Boards":44,"Door_Wood":29,"Tile_Red":74,"Iron":340,"Glass_Lead":120,"Water":44,"Ember":44}
const ROLES={"bellows_iron":{"role":"iron","tri":64,"band":""},"bellows_leather":{"role":"leather","tri":32,"band":""},"bellows_plank":{"role":"plank","tri":40,"band":""},"body_coal":{"role":"coal","tri":712,"band":""},"body_dark":{"role":"dark","tri":12,"band":""},"body_daub":{"role":"daub","tri":280,"band":"daub","repeat":1.9955586638327265,"target":1.0},"body_dressed":{"role":"dressed","tri":96,"band":"dressed","repeat":2.0001540651696463,"target":0.95},"body_earth":{"role":"earth","tri":320,"band":""},"body_ember":{"role":"ember","tri":168,"band":""},"body_iron":{"role":"iron","tri":764,"band":""},"body_oak":{"role":"oak","tri":4708,"band":"timber","repeat":3.2713574717497256,"target":1.2},"body_plank":{"role":"plank","tri":356,"band":"timber","repeat":3.5226106896776774,"target":1.2},"body_rope":{"role":"rope","tri":24,"band":""},"body_sack":{"role":"sack","tri":392,"band":""},"body_shingle":{"role":"shingle","tri":352,"band":"shingle","repeat":3.966737794433992,"target":1.8},"body_stone":{"role":"stone","tri":254,"band":"stone","repeat":1.3261984481631994,"target":0.9},"body_water":{"role":"water","tri":24,"band":""},"body_wood":{"role":"wood","tri":520,"band":"timber","repeat":3.0321288213815976,"target":1.2},"grindstone_dressed":{"role":"dressed","tri":108,"band":""},"grindstone_iron":{"role":"iron","tri":32,"band":""},"grindstone_wood":{"role":"wood","tri":76,"band":""}}
const MAP_PINS={"timber_diff":["architecture","timber_diff","90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413",2048],"timber_normal":["architecture","timber_normal","2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99",1024],"timber_arm":["architecture","timber_arm","24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095",1024],"dressed_diff":["architecture","dressed_diff","63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902",2048],"dressed_normal":["architecture","dressed_normal","01b4627577ee7269a0ccc489fc21ab77fd43f1b72c01ba9c3a94ed3e2d676cf5",1024],"dressed_arm":["architecture","dressed_arm","4c3cccfda22b631aaf484f2fdf0f06b3eab0a3842e7182e6908747b29373469a",1024],"stone_diff":["stone","fort_wall_diff","de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041",2048],"stone_normal":["stone","fort_wall_normal","080194537d44e4a262f95483ee2cf4914c7b6da99859021b318a4d98ce2f13c2",1024],"stone_arm":["stone","fort_wall_arm","b111d00447fb85811441d0c573a1c8df261f8c574f5b99984f92a017b0ebf3fe",1024],"daub_diff":["daub","daub_diff","194545715b5c03e8715cbedf2f3ae9de164789ad7eb6c7a74a640f6483b0a89d",2048],"daub_normal":["daub","daub_normal","f9d15f0adb27a3cbcffe11bea7a14d486d036b0251e01ec24c3ca0ae05aef54b",1024],"daub_arm":["daub","daub_arm","a9097eddee7fa503f8baa0f19406a67796d1b9ef6ca4e33d5f4d49298ae48c5f",1024],"shingle_diff":["roof","WoodSiding012_2K-JPG_Color.jpg.bin","393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1",2048,4437524],"shingle_normal":["roof","WoodSiding012_2K-JPG_NormalGL_r121_1k.png.bin","338ad277dafc4ce488101132c40f2dbd5b5afef20079452f60ee0399310f7f45",1024,2075360],"shingle_arm":["roof","WoodSiding012_2K-JPG_ARM_r121_1k.png.bin","0b2b26e6baf5d9728df5fbcf9e61179570791f145616453e2f3f7d177858c315",1024,1660867]}
# Existing original genuine 2K auxiliary maps for the same exact colour
# sources. Desktop/native only; keep old Web material staging unchanged.
const NATIVE_AUX={
 "timber_normal":["barracks_original_timber_normal","499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56"],
 "timber_arm":["barracks_original_timber_arm","73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2"],
 "dressed_normal":["r198_dressed_normal","16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe"],
 "dressed_arm":["r198_dressed_arm","50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c"],
 "stone_normal":["barracks_original_stone_normal","86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f"],
 "stone_arm":["barracks_original_stone_arm","41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de"]}
const MAP_ORDER=["timber_diff","timber_normal","timber_arm","dressed_diff","dressed_normal","dressed_arm","stone_diff","stone_normal","stone_arm","daub_diff","daub_normal","daub_arm","shingle_diff","shingle_normal","shingle_arm"]
var pack:PackedScene
var textures:Dictionary={}
var rows:Dictionary={}
var attempted:Dictionary={}
var holds:Dictionary={}
var source_hold:=""
var model_id:=0
var last_frame:=-1
var native_aux_acquired:Dictionary={}
var native_aux_new_uploads:Dictionary={}

func reset():
 for r:Dictionary in rows.values():
  if is_instance_valid(r.old_body):r.old_body.visible=r.old_visible
  if is_instance_valid(r.group):
   if r.group.get_parent()!=null:r.group.get_parent().remove_child(r.group)
   r.group.queue_free()
 rows.clear();attempted.clear();holds.clear();textures.clear();pack=null
 source_hold="";model_id=0;last_frame=-1;native_aux_acquired.clear();native_aux_new_uploads.clear()

func _eligible(v,id:int,onscreen:bool)->Dictionary:
 if not v.sim.siege_enabled() or id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return {}
 var s:Dictionary=v.sim.sites[id]
 if s.kind!="siege_workshop" or s.owner!=v.seat or not s.done or s.hp<=0. or s.get("ruined",false) or s.get("legacy_pad",false):return {}
 if v.sim.players[v.seat].age!=3 or v.sim.siege_workshop(v.seat)!=id or not v.sim.foundation_size(s.kind).is_equal_approx(Vector2(3.68,2.42)):return {}
 var cells:Array=v.sim.site_footprint(s.kind,s.pos)
 # Actual fixed square profile symmetric union of 5x3 and 3x5 cells.
 if cells.size()!=21:return {}
 for x:int in range(-2,3):
  for z:int in range(-2,3):
   if abs(x)==2 and abs(z)==2:continue
   if not (s.pos+Vector2i(x,z) in cells):return {}
 for c:Vector2i in cells:
  if not v.visible_now(c) or not v.sim._visible(v.seat,c):return {}
 var h:Node3D=v.facilities[id].get("model")
 if not is_instance_valid(h) or not h.is_visible_in_tree() or h.get_parent()!=v.world or not h.position.is_equal_approx(v.where(s.pos)) or not h.scale.is_equal_approx(Vector3.ONE) or not h.rotation.is_zero_approx() or h.get_child_count()<1:return {}
 if onscreen and not v.camera.is_position_in_frustum(h.global_position+Vector3.UP*.8):return {}
 var body:=h.get_child(0) as Node3D
 if not is_instance_valid(body) or body.scene_file_path!=OLD_SOURCE or not body.scale.is_equal_approx(Vector3.ONE*.36):return {}
 var meshes:Array=[]
 if body is MeshInstance3D:meshes.append(body)
 meshes.append_array(body.find_children("*","MeshInstance3D",true,false))
 if meshes.size()!=1:return {}
 var mesh:=meshes[0] as MeshInstance3D
 if mesh==null or not mesh.mesh is ArrayMesh or mesh.mesh.get_surface_count()!=10:return {}
 var seen:Dictionary={}
 for slot:int in range(mesh.mesh.get_surface_count()):
  var mat:=mesh.mesh.surface_get_material(slot) as BaseMaterial3D
  if mat==null or not OLD_ROLES.has(mat.resource_name) or seen.has(mat.resource_name) or int(mesh.mesh.surface_get_array_index_len(slot)/3)!=OLD_ROLES[mat.resource_name]:return {}
  seen[mat.resource_name]=true
 if seen.size()!=10:return {}
 var bounds:AABB=(h.global_transform.affine_inverse()*mesh.global_transform)*mesh.mesh.get_aabb()
 if bounds.position.distance_to(OLD_BOX.position)>.025 or bounds.end.distance_to(OLD_BOX.end)>.025:return {}
 return {"holder":h,"old_body":body,"old_node":mesh,"old_mesh":mesh.mesh,"old_bounds":bounds,"cells":cells.duplicate(),"pos":s.pos,"owner":s.owner}

func _map_pin(key:String)->Array:
 if not OS.has_feature("web") and NATIVE_AUX.has(key):
  var p:Array=NATIVE_AUX[key]
  return ["native_aux",p[0],p[1],2048]
 return MAP_PINS[key]

func _load_map(v,key:String,frame:int)->bool:
 var p:Array=_map_pin(key)
 var tex:Texture2D
 if p[0]=="native_aux":
  var owner=v.r82_native_architecture
  var present:bool=owner.textures.has(p[1])
  var r263_role:String="normal" if key.ends_with("_normal") else "arm"
  var source_keep:Texture2D=v.r78_detailed_keep.r263_textures.get(r263_role) if key.begins_with("stone_") else null
  if not present:
   if owner.last_upload_frame==frame:return true
   owner.last_upload_frame=frame
   if not owner._barracks_aux_source(v,p[1],"forge"):return false
  tex=owner.textures.get(p[1])
  if tex==null or not owner._barracks_aux_texture_exact(p[1],tex):return false
  native_aux_acquired[key]=tex
  if not present and tex!=source_keep:native_aux_new_uploads[key]=frame
 elif p[0]=="architecture":
  var owner=v.r82_native_architecture
  if not owner.textures.has(p[1]):
   if owner.last_upload_frame==frame:return true
   owner.last_upload_frame=frame
   if not owner._texture(p[1]):return false
  tex=owner.textures.get(p[1])
 elif p[0]=="stone":
  tex=v.r70_native_hd.exact_texture(p[1])
 elif p[0]=="daub":
  var owner=v.r102_private_civic
  if not owner.new_assets.has(p[1]):
   if owner.last_frame==frame:return true
   owner.last_frame=frame
   if not owner._load_one(p[1]):return false
  tex=owner.new_assets.get(p[1])
 elif p[0]=="roof":
  var path:String=ROOF_ROOT+p[1]
  var raw:=FileAccess.get_file_as_bytes(path)
  if raw.size()!=p[4] or FileAccess.get_sha256(path)!=p[2]:return false
  var image:=Image.new()
  var decoded:Error=image.load_jpg_from_buffer(raw) if key.ends_with("_diff") else image.load_png_from_buffer(raw)
  if decoded!=OK or image.get_width()!=p[3] or image.get_height()!=p[3] or image.generate_mipmaps(key.ends_with("_normal"))!=OK:return false
  tex=ImageTexture.create_from_image(image)
  if tex==null:return false
  tex.resource_name="R121 exact authored wooden shingle "+key+" "+str(p[2])
 if tex==null or tex.get_width()!=p[3] or tex.get_height()!=p[3] or not tex.resource_name.contains(p[2]):return false
 textures[key]=tex
 return true

func _material_current(n:MeshInstance3D,r:Dictionary)->bool:
 if n.mesh!=r.mesh or n.get_active_material(0)!=r.material:return false
 if r.band.is_empty():return r.material==r.original
 var mat:=r.material as StandardMaterial3D
 if mat==null:return false
 return mat.albedo_texture==textures[r.band+"_diff"] and mat.normal_enabled and mat.normal_texture==textures[r.band+"_normal"] and mat.ao_enabled and mat.ao_texture==textures[r.band+"_arm"] and mat.roughness_texture==textures[r.band+"_arm"] and mat.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and mat.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and mat.metallic==0. and mat.uv1_scale.is_equal_approx(Vector3(r.uv_scale,r.uv_scale,1.))

func _prepare_node(v,node:MeshInstance3D)->Dictionary:
 if node==null or not node.mesh is ArrayMesh or node.mesh.get_surface_count()!=1:return {}
 var role_name:=String(node.name)
 if not ROLES.has(role_name):return {}
 var pin:Dictionary=ROLES[role_name]
 var original:=node.mesh.surface_get_material(0) as BaseMaterial3D
 if original==null or original.resource_name!=pin.role or int(node.mesh.surface_get_array_index_len(0)/3)!=pin.tri:return {}
 var row={"node":node,"mesh":node.mesh,"original":original,"material":original,"band":pin.band,"role":pin.role,"tri":pin.tri,"uv_before":0.,"uv_scale":1.}
 # Leave all tiny props, emissive coals, tools, earth and water original;
 # particularly grindstone dressed material is not masonry.
 if pin.band.is_empty():return row
 var old:=original as StandardMaterial3D
 if old==null or old.albedo_texture==null or old.normal_texture==null or not old.normal_enabled or old.uv1_triplanar or not old.uv1_scale.is_equal_approx(Vector3.ONE) or old.roughness_texture==null:return {}
 var size:int=256 if pin.role=="dressed" else 512
 if old.albedo_texture.get_size()!=Vector2(size,size) or old.normal_texture.get_size()!=Vector2(256,256) or old.roughness_texture.get_size()!=Vector2(128,128):return {}
 var before:float=v.r82_native_architecture._r93_uv_repeats(node,0)
 if before<=0. or absf(before-pin.repeat)/pin.repeat>.045:return {}
 var scale:float=pin.target/before
 if scale<.25 or scale>.85:return {}
 var mat:=old.duplicate() as StandardMaterial3D
 if mat==null:return {}
 var band:String=pin.band
 mat.albedo_texture=textures[band+"_diff"]
 mat.normal_enabled=true;mat.normal_texture=textures[band+"_normal"]
 mat.normal_scale=.45 if band=="shingle" else .25 if band=="daub" else .32
 mat.roughness=1.;mat.roughness_texture=textures[band+"_arm"];mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
 mat.ao_enabled=true;mat.ao_texture=textures[band+"_arm"];mat.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
 mat.metallic=0.;mat.metallic_texture=null
 mat.uv1_scale=Vector3(scale,scale,1.)
 mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
 node.set_surface_override_material(0,mat)
 row.material=mat;row.uv_before=before;row.uv_scale=scale
 return row if _material_current(node,row) else {}

func _mount(v,g:Dictionary)->bool:
 var holder:Node3D=g.holder;var old_body:Node3D=g.old_body
 if not old_body.is_visible_in_tree() or holder.get_child_count()!=1:return false
 var group:=pack.instantiate() as Node3D
 if group==null:return false
 holder.add_child(group);group.hide()
 group.name="R121AuthoredForgeVisualOnly"
 group.scale=Vector3.ONE*FIT;group.position=OFFSET
 var nodes:Array=group.find_children("*","MeshInstance3D",true,false)
 if nodes.size()!=21:
  holder.remove_child(group);group.queue_free();return false
 var seen:Dictionary={};var material_rows:Array=[];var bound:=AABB();var first:=true;var total:=0;var mapped:=0
 for node:MeshInstance3D in nodes:
  if seen.has(node.name):
   holder.remove_child(group);group.queue_free();return false
  var row:=_prepare_node(v,node)
  if row.is_empty():
   holder.remove_child(group);group.queue_free();return false
  seen[node.name]=true;total+=row.tri
  if not row.band.is_empty():mapped+=1
  var bb:AABB=(holder.global_transform.affine_inverse()*node.global_transform)*node.mesh.get_aabb()
  bound=bb if first else bound.merge(bb);first=false
  material_rows.append(row)
 if total!=9334 or mapped!=7 or seen.size()!=21 or bound.position.distance_to(NEW_BOX.position)>.025 or bound.end.distance_to(NEW_BOX.end)>.025 or not g.old_bounds.grow(.005).encloses(bound):
  holder.remove_child(group);group.queue_free();return false
 # New actual fit within current authoritative footprint. No query model,
 # collider or selection code is replaced. Base current facility_at uses
 # the unchanged native 3.68x2.42 footprint and roof projection height.
 for ix:int in range(ceili(bound.size.x/.20)+1):
  for iz:int in range(ceili(bound.size.z/.20)+1):
   var point:=Vector3(minf(bound.position.x+ix*.20,bound.end.x),0.,minf(bound.position.z+iz*.20,bound.end.z))
   if v.cell_at(holder.to_global(point)) not in g.cells:
    holder.remove_child(group);group.queue_free();return false
 var r={"group":group,"old_body":old_body,"old_visible":old_body.visible,"old_transform":old_body.transform,"old_node":g.old_node,"old_mesh":g.old_mesh,"old_bounds":g.old_bounds,"new_bounds":bound,"holder":holder,"cells":g.cells,"owner":g.owner,"pos":g.pos,"roles":material_rows}
 # Complete exact source pack, shape, maps and seven mapped roles before
 # original Smithy visual retires. Original mesh and native site remain.
 old_body.hide();group.show()
 if g.old_node.mesh!=g.old_mesh or old_body.transform!=r.old_transform:
  old_body.visible=r.old_visible;holder.remove_child(group);group.queue_free();return false
 rows[holder.get_instance_id()]=r
 return true

func tick(v):
 if not Scope.active_view(v):
  if not rows.is_empty():reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if not source_hold.is_empty():return
 var frame:=Engine.get_process_frames()
 if frame==last_frame or frame==v.r82_native_architecture.last_upload_frame or frame==v.r102_private_civic.last_frame or frame==v.r83_worker_detail.last_load_frame or frame==v.r114_authored_market.last_frame or frame==v.r116_market_hd.last_frame:return
 for id:int in range(v.sim.sites.size()):
  var g:=_eligible(v,id,true)
  if g.is_empty():continue
  var h:Node3D=g.holder;var hid:int=h.get_instance_id()
  if attempted.has(hid):continue
  last_frame=frame
  if pack==null:
   pack=ResourceLoader.load(SOURCE,"PackedScene") as PackedScene
   if pack==null:source_hold="exact authored forge scene import missing"
   return
  for key:String in MAP_ORDER:
   if textures.has(key):continue
   if not _load_map(v,key,frame):source_hold="exact compatible original source material missing "+key
   return
  attempted[hid]=true
  if not _mount(v,g):holds[hid]="exact authored forge source role/UV/fit/original site guard HOLD; original Smithy retained"
  return

func receipt(v)->Dictionary:
 var actual:Array=[]
 if Scope.active_view(v):
  for id:int in range(v.sim.sites.size()):
   var g:=_eligible(v,id,false)
   if g.is_empty():continue
   var h:Node3D=g.holder;var r:Dictionary=rows.get(h.get_instance_id(),{})
   if r.is_empty() or not is_instance_valid(r.group) or not r.group.is_visible_in_tree() or r.old_body.visible or r.old_body.transform!=r.old_transform or r.old_node.mesh!=r.old_mesh or g.cells!=r.cells or g.owner!=r.owner or g.pos!=r.pos:continue
   var out:Array=[];var mapped:=0
   for role:Dictionary in r.roles:
    var node:MeshInstance3D=role.node
    if not is_instance_valid(node) or not node.is_visible_in_tree() or not _material_current(node,role):continue
    var detail:Dictionary={}
    if not role.band.is_empty():
     mapped+=1;var band:String=role.band
     detail={"diffuse_pixels":[textures[band+"_diff"].get_width(),textures[band+"_diff"].get_height()],"diffuse_source_sha256":_map_pin(band+"_diff")[2],"normal_pixels":[textures[band+"_normal"].get_width(),textures[band+"_normal"].get_height()],"normal_source_sha256":_map_pin(band+"_normal")[2],"arm_pixels":[textures[band+"_arm"].get_width(),textures[band+"_arm"].get_height()],"arm_source_sha256":_map_pin(band+"_arm")[2],"actual_original_uv_repeats":role.uv_before,"actual_material_uv_scale":role.uv_scale}
    out.append({"node":String(node.name),"role":role.role,"triangles":role.tri,"band":role.band,"original_source_material_retained":role.band.is_empty(),"actual_detail":detail})
   if out.size()==21 and mapped==7:actual.append({"site":id,"owner":r.owner,"actual_native_cells":r.cells.size(),"actual_original_smithy_mesh_preserved":true,"native_query_source_unchanged":true,"actual_forge_source_sha256":SOURCE_SHA,"actual_old_smithy_source_sha256":OLD_SHA,"actual_new_fit_bounds":[[r.new_bounds.position.x,r.new_bounds.position.y,r.new_bounds.position.z],[r.new_bounds.size.x,r.new_bounds.size.y,r.new_bounds.size.z]],"actual_roles":out})
 return {"schema":"vc-r121-paid-forge-authored/1","actual_forges":actual,"actual_authored_forge_current":not actual.is_empty(),"actual_seven_broad_2k_materials":not actual.is_empty(),"source_hold":source_hold,"site_holds":holds.duplicate(),"loaded_maps":textures.keys(),"actual_native_original_aux_maps":native_aux_acquired.keys(),"actual_native_new_aux_upload_frames":native_aux_new_uploads.duplicate(),"hd_quality_ready":false,"quality_hold":"actual source bind not raster/phone; accents/earth original source, no extra gameplay","actual_raster":false,"physical_phone":false}
