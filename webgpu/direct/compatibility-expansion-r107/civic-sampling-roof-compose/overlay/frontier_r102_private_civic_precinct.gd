extends RefCounted
## Private visual candidate; release remains held for independently matching
## actual matched raster and device qualification. No simulation writes.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const FOLDER="res://art/native-r102-civic/"
const SHINGLE_FOLDER="res://art/native-r106-shingle/"
const SCALE:=0.11297098242418291
const SHIFT:=Vector3(0.025994386511992172,0.,0.1659281631422484)
const HALL_SHIFT:=Vector3(-6.,0.019794892663966834,2.6070805417609053)
const TOWER_SHIFT:=Vector3(8.,0.05000000074505806,-5.)
const OLD_BOUNDS:=AABB(Vector3(-1.858,0.,-1.448368515),Vector3(3.716,3.261199911,3.195568526))
const EXPECTED:=AABB(Vector3(-1.511540699,.0,-.980705202),Vector3(3.023081399,2.965488375,2.260241901))
const HOLD_REASON="Full matching 2K WoodSiding012 roof source is prepared; actual visual/phone qualification remains outstanding."
const PINS:Dictionary={"daub_diff":{"file":"white_plaster_rough_01_diff_2k.jpg.bin","bytes":2771885,"sha":"194545715b5c03e8715cbedf2f3ae9de164789ad7eb6c7a74a640f6483b0a89d","size":2048},"daub_normal":{"file":"white_plaster_rough_01_nor_gl_1k.jpg.bin","bytes":384190,"sha":"f9d15f0adb27a3cbcffe11bea7a14d486d036b0251e01ec24c3ca0ae05aef54b","size":1024},"daub_arm":{"file":"white_plaster_rough_01_arm_1k.jpg.bin","bytes":310235,"sha":"a9097eddee7fa503f8baa0f19406a67796d1b9ef6ca4e33d5f4d49298ae48c5f","size":1024},"shingle_diff":{"file":"WoodSiding012_2K-JPG_Color.jpg.bin","bytes":4437524,"sha":"393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1","size":2048},"shingle_normal":{"file":"WoodSiding012_2K-JPG_NormalGL.jpg.bin","bytes":8035989,"sha":"0649be06406cd8c9b9bce048a3456569a510681afbca2b19dca1122f9aa0d01d","size":2048},"shingle_arm":{"file":"WoodSiding012_2K-JPG_ARM_2K.png.bin","bytes":6518541,"sha":"a4e7d7b682eb12f7daf4ae25298d471d97b11b1cb90a336c749055879952553e","size":2048}}
const EXPECTED_ROLES:Dictionary={"hall":{"body_dark":["dark",56,0],"body_daub":["daub",1168,0.49908376957912975],"body_dressed":["dressed",2048,0.4999985401802082],"body_ember":["ember",144,1.547014023107882],"body_glow":["glow",156,0],"body_iron":["iron",2016,1.907219548316298],"body_oak":["oak",7932,0.8287219945763714],"body_plank":["plank",4028,0.9511967648822683],"body_sack":["sack",392,1.9379451003715298],"body_shingle":["shingle",1012,0.9921693829174406],"body_stone":["stone",1244,0.333355173951711],"body_wood":["wood",1628,0.7441432108813855],"door_iron":["iron",372,1.9954675984408579],"door_wood":["wood",20,0.9999596272199218]},"tower":{"body_dark":["dark",700,0],"body_dressed":["dressed",3840,0.49305123260363654],"body_glow":["glow",56,0],"body_iron":["iron",812,1.788181924618887],"body_slate":["slate",1106,0.5490033522889572],"body_stone":["stone",2588,0.3124826599454898],"body_wood":["wood",96,1.0004174840910924],"door_L_iron":["iron",372,1.9958230919464008],"door_L_wood":["wood",44,0.9982042203340441],"door_R_iron":["iron",372,1.9958230963073194],"door_R_wood":["wood",44,0.9982042203340441]}}
const PACKS={"hall":"tevy-medieval-tavern-lod0-standard.glb","tower":"tevy-round-tower-lod0-standard.glb"}
const PACK_SHAS={"hall":"de6b1816a8d3fef08d70024cc4421477087337203a67b8be4fc842ff8730d17b","tower":"6ec2e9661d907e3c1a157b566c1862fa397c2eff1511e185ae03c75cfb9335fc"}
const MAPPED={"dressed":"dressed","stone":"stone","oak":"timber","plank":"timber","wood":"timber","slate":"roof","daub":"daub","shingle":"shingle"}
const TARGET={"dressed":.95,"timber":1.5,"roof":1.3,"daub":1.0,"shingle":2.35}
var group:Node3D
var query:MeshInstance3D
var query_mesh:Mesh
var query_pose:Transform3D
var old_nodes:Array[Dictionary]=[]
var rows:Array[Dictionary]=[]
var sampling_rows:Array[Dictionary]=[]
var new_assets:Dictionary={}
var model_id:=0
var last_frame:=-1
var attempted:=false
var reason:=""
var actual_bounds:=AABB()

func reset():
 if is_instance_valid(group):group.free()
 for r:Dictionary in old_nodes:
  if is_instance_valid(r.node):
   r.node.layers=r.layers
   r.node.cast_shadow=r.shadow
 group=null;query=null;query_mesh=null
 old_nodes.clear();rows.clear();sampling_rows.clear();new_assets.clear()
 attempted=false;reason="";model_id=0;last_frame=-1

func _corners(b:AABB)->Array:
 var c:Array=[]
 for x in [b.position.x,b.end.x]:
  for y in [b.position.y,b.end.y]:
   for z in [b.position.z,b.end.z]:c.append(Vector3(x,y,z))
 return c

func _load_one(k:String)->bool:
 if new_assets.has(k):return true
 var p:Dictionary=PINS[k]
 var path:String=(SHINGLE_FOLDER if k.begins_with("shingle_") else FOLDER)+p.file
 var bytes:=FileAccess.get_file_as_bytes(path)
 if bytes.size()!=p.bytes or FileAccess.get_sha256(path)!=p.sha:return false
 var i:=Image.new()
 var e:int=i.load_png_from_buffer(bytes) if k=="shingle_arm" else i.load_jpg_from_buffer(bytes)
 if e!=OK or i.get_width()!=p.size or i.get_height()!=p.size:return false
 if i.generate_mipmaps(k.ends_with("_normal"))!=OK:return false
 var tex:=ImageTexture.create_from_image(i)
 if tex==null:return false
 tex.resource_name="R102 exact "+k+" "+str(p.sha)
 new_assets[k]=tex
 return true

func _mat_texture(v,k:String)->Texture2D:
 if new_assets.has(k):return new_assets[k]
 if k.begins_with("stone_"):return v.r70_native_hd.exact_texture("fort_wall_"+k.trim_prefix("stone_"))
 return v.r82_native_architecture.textures.get(k)

func _eligible(v)->bool:
 return Scope.active_view(v) and not v.staff_overview and v.r78_detailed_keep._current_own_keep(v) and v.sim.players[v.seat].team==0 and v.sim.players[v.seat].hp>0. and is_instance_valid(v.r78_detailed_keep.original) and is_instance_valid(v.r78_detailed_keep.donor)

func _build(v)->bool:
 var old:MeshInstance3D=v.r78_detailed_keep.original
 var donor:Node3D=v.r78_detailed_keep.donor
 if old.layers!=0 or old.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not old.is_visible_in_tree():return false
 var prior:Dictionary=v.r78_detailed_keep_receipt()
 if not prior.get("original_visible_query_body_retained",false):return false
 var g:=Node3D.new();g.name="R102PrivateCivicPrecinct"
 g.visible=false;old.add_child(g)
 g.transform=Transform3D(Basis.from_scale(Vector3.ONE*SCALE),SHIFT)
 var candidate:Array[Dictionary]=[]
 var native_sampler_rows:Array[Dictionary]=[]
 var bound:=AABB();var first:=true
 for kind:String in ["hall","tower"]:
  var path:String=FOLDER+PACKS[kind]
  if not ResourceLoader.exists(path,"PackedScene"):g.free();return false
  var pack:=ResourceLoader.load(path,"PackedScene") as PackedScene
  if pack==null:g.free();return false
  var tree:=pack.instantiate() as Node3D
  if tree==null:g.free();return false
  tree.name="CivicHall" if kind=="hall" else "CivicTower"
  g.add_child(tree);tree.position=HALL_SHIFT if kind=="hall" else TOWER_SHIFT
  if kind=="hall":
   var sign:=tree.find_child("sign",true,false) as Node3D
   if sign==null:g.free();return false
   var omit:=0
   for n in sign.find_children("*","MeshInstance3D",true,false):
    if n.mesh==null or n.mesh.get_surface_count()!=1:g.free();return false
    var a:Array=n.mesh.surface_get_arrays(0)
    if a[Mesh.ARRAY_INDEX]==null:g.free();return false
    omit+=int(a[Mesh.ARRAY_INDEX].size()/3)
   if omit!=276:g.free();return false
   sign.free()
  var seen:Dictionary={}
  for n:Node in tree.find_children("*","Node",true,false):
   if n is CollisionObject3D or n is Light3D or n is Camera3D or n is AnimationPlayer:g.free();return false
  for n:MeshInstance3D in tree.find_children("*","MeshInstance3D",true,false):
   var mesh_name:=String(n.name)
   if seen.has(mesh_name) or not EXPECTED_ROLES[kind].has(mesh_name) or n.mesh==null or n.mesh.get_surface_count()!=1:g.free();return false
   var s:Array=EXPECTED_ROLES[kind][mesh_name]
   var a:Array=n.mesh.surface_get_arrays(0)
   if a[Mesh.ARRAY_INDEX]==null or a[Mesh.ARRAY_INDEX].size()!=int(s[1])*3:g.free();return false
   var original:=n.get_active_material(0) as StandardMaterial3D
   if original==null or original.resource_name!=s[0]:g.free();return false
   seen[mesh_name]=true
   var to_query:Transform3D=old.global_transform.affine_inverse()*n.global_transform
   for point:Vector3 in _corners(n.mesh.get_aabb()):
    var at:Vector3=to_query*point
    if first:bound=AABB(at,Vector3.ZERO);first=false
    else:bound=bound.expand(at)
   var band:String=MAPPED.get(s[0],"")
   if band.is_empty():
    if s[0] in ["iron","ember","sack"]:
     # Preserve every authored channel and UV; sampler-only private clone.
     # Source dimensions remain unchanged, never manufacture HD detail.
     var sampled:=original.duplicate() as StandardMaterial3D
     if sampled==null or original.albedo_texture==null:g.free();return false
     sampled.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
     n.set_surface_override_material(0,sampled)
     if n.get_active_material(0)!=sampled:g.free();return false
     native_sampler_rows.append({"mesh":n,"material":sampled,"original":original,"kind":kind,"name":mesh_name,"role":s[0]})
    continue
   var m:=original.duplicate() as StandardMaterial3D
   if m==null:g.free();return false
   var diff:=_mat_texture(v,band+"_diff")
   if diff==null or diff.get_width()!=2048 or diff.get_height()!=2048:g.free();return false
   m.albedo_texture=diff
   m.metallic=0.;m.metallic_texture=null
   m.uv1_triplanar=band=="stone";m.uv1_world_triplanar=band=="stone"
   var before:=float(v.r82_native_architecture._r93_uv_repeats(n,0))
   if before<=0.:g.free();return false
   var uv_scale:float=.8 if band=="stone" else float(TARGET[band])/before
   if uv_scale<.055 or uv_scale>1.4:g.free();return false
   m.uv1_scale=Vector3.ONE*uv_scale if band=="stone" else Vector3(uv_scale,uv_scale,1.)
   m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
   var nor:Texture2D;var arm:Texture2D
   nor=_mat_texture(v,band+"_normal");arm=_mat_texture(v,band+"_arm")
   var aux_size:int=2048 if band=="shingle" else 1024
   if nor==null or arm==null or nor.get_width()!=aux_size or nor.get_height()!=aux_size or arm.get_width()!=aux_size or arm.get_height()!=aux_size:g.free();return false
   m.normal_texture=nor;m.normal_enabled=true;m.normal_scale=.34 if band=="shingle" else .27
   m.roughness_texture=arm;m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
   m.ao_enabled=true;m.ao_texture=arm;m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
   if band=="shingle":
    # Same original WoodSiding012 2K color/NormalGL/AO/roughness;
    # direct channel packing, no displacement and no invented maps.
    m.roughness=1.;m.metallic=0.;m.metallic_texture=null
   n.set_surface_override_material(0,m)
   if n.get_active_material(0)!=m:g.free();return false
   candidate.append({"mesh":n,"material":m,"diff":diff,"normal":nor,"arm":arm,"kind":kind,"name":mesh_name,"role":s[0],"band":band,"triangles":s[1],"uv_before":before,"uv_scale":uv_scale})
  if seen.size()!=EXPECTED_ROLES[kind].size():g.free();return false
 if bound.position.distance_to(EXPECTED.position)>.035 or bound.size.distance_to(EXPECTED.size)>.045:g.free();return false
 if not OLD_BOUNDS.grow(.0002).encloses(bound):g.free();return false
 var cells:Array=v.sim.civic_keep_footprint(v.seat)
 for ix:int in range(ceili(bound.size.x/.20)+1):
  for iz:int in range(ceili(bound.size.z/.20)+1):
   var local:=Vector3(minf(bound.position.x+ix*.20,bound.end.x),bound.position.y,minf(bound.position.z+iz*.20,bound.end.z))
   var c:Vector2i=v.cell_at(old.to_global(local))
   if c not in cells or not v.r78_detailed_keep._current_cell(v,c):g.free();return false
 # Keep the existing native courtyard layer (R89), not a large fake
 # square pedestal. Two matched masonry components occupy one precinct.
 var prior_nodes:Array[Dictionary]=[]
 for n:MeshInstance3D in donor.find_children("*","MeshInstance3D",true,false):
  if n.layers==0:g.free();return false
  prior_nodes.append({"node":n,"layers":n.layers,"shadow":n.cast_shadow})
 if prior_nodes.size()!=8:g.free();return false
 for n:MeshInstance3D in g.find_children("*","MeshInstance3D",true,false):
  n.layers=prior_nodes[0].layers;n.cast_shadow=prior_nodes[0].shadow
 for r:Dictionary in prior_nodes:
  r.node.layers=0;r.node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 query=old;query_mesh=old.mesh;query_pose=old.global_transform
 group=g;old_nodes=prior_nodes;rows=candidate;sampling_rows=native_sampler_rows;actual_bounds=bound;g.visible=true
 return true

func tick(v):
 if not _eligible(v):
  if is_instance_valid(group):reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if attempted or v.sim.ticks<40:return
 var prior:Dictionary=v.r82_native_architecture.receipt(v)
 if prior.get("current_onscreen_castle_roles",[]).size()!=3:return
 if v.camera.is_position_behind(v.r78_detailed_keep.donor.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(v.r78_detailed_keep.donor.global_position)):return
 var frame:int=Engine.get_process_frames()
 if frame==last_frame:return
 last_frame=frame
 for k:String in ["daub_diff","daub_normal","daub_arm","shingle_diff","shingle_normal","shingle_arm"]:
  if new_assets.has(k):continue
  if not _load_one(k):attempted=true;reason="exact source map failed "+k
  return
 for k:String in ["roof_diff","roof_normal","roof_arm"]:
  if not v.r82_native_architecture.textures.has(k):
   if not v.r82_native_architecture._load_one("roof"):attempted=true;reason="exact existing slate map failed"
   return
 attempted=true
 if not _build(v):reason="exact native donor import, role, UV, footprint or authority guard held"

func receipt(v)->Dictionary:
 var active:=_eligible(v) and is_instance_valid(group) and group.is_visible_in_tree() and is_instance_valid(query) and query.mesh==query_mesh and query.global_transform.is_equal_approx(query_pose) and query.layers==0
 var actual:Array=[]
 var sampled_actual:Array=[]
 var sampling_current:=active
 if active:
  for prior:Dictionary in old_nodes:
   if not is_instance_valid(prior.node) or prior.node.layers!=0:active=false
  for row:Dictionary in rows:
   var n:MeshInstance3D=row.mesh;var m:StandardMaterial3D=row.material
   if not is_instance_valid(n) or not n.is_visible_in_tree() or n.layers==0 or n.get_active_material(0)!=m or m.albedo_texture!=row.diff or m.normal_texture!=row.normal or m.ao_texture!=row.arm:active=false;break
   actual.append({"component":row.kind,"node":row.name,"role":row.role,"triangles":row.triangles,"actual_diffuse_pixels":m.albedo_texture.get_width(),"actual_normal_pixels":m.normal_texture.get_width() if m.normal_texture!=null else 0,"actual_arm_pixels":m.ao_texture.get_width() if m.ao_texture!=null else 0,"uv_world_repeats_before":row.uv_before,"uv_scale":row.uv_scale,"actual_texture_resource":m.albedo_texture.resource_name})
  for row:Dictionary in sampling_rows:
   var body:MeshInstance3D=row.mesh;var sample:StandardMaterial3D=row.material;var old:StandardMaterial3D=row.original
   if not is_instance_valid(body) or not body.is_visible_in_tree() or body.layers==0 or body.get_active_material(0)!=sample or sample.texture_filter!=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC or sample.albedo_texture!=old.albedo_texture or sample.normal_texture!=old.normal_texture or sample.roughness_texture!=old.roughness_texture or sample.metallic_texture!=old.metallic_texture or sample.ao_texture!=old.ao_texture or sample.uv1_scale!=old.uv1_scale:
    sampling_current=false;break
   sampled_actual.append({"component":row.kind,"node":row.name,"role":row.role,"actual_original_diffuse_pixels":[sample.albedo_texture.get_width(),sample.albedo_texture.get_height()],"actual_sampler_filter":sample.texture_filter,"original_texture_objects_retained":true})
 return {"schema":"vc-r106-private-native-civic-full-shingle-pbr/1","actual_unmapped_sampler_current":active and sampling_current and sampled_actual.size()==sampling_rows.size() and not sampled_actual.is_empty(),"actual_unmapped_sampler_rows":sampled_actual if active and sampling_current else [],"actual_view_active":active,"private_preview_only":true,"release_qualified":false,"release_hold":HOLD_REASON,"actual_group_triangles":32246 if active else 0,"source_asset_shas":PACK_SHAS if active else {},"native_query_retained":active,"old_castle_art_hidden_only":active,"current_group_bounds":[actual_bounds.position.x,actual_bounds.position.y,actual_bounds.position.z,actual_bounds.size.x,actual_bounds.size.y,actual_bounds.size.z] if active else [],"actual_material_rows":actual if active else [],"reason":reason,"actual_raster_verified":false,"physical_phone_verified":false}
