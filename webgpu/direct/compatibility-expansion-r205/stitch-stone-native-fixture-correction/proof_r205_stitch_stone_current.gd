extends SceneTree
## Exact R204 actual current opening, only new seventh garment and
## same current own dressed ashlar original 2K auxiliary maps.
## No model grants, position/fog/pacing injection, combat order,
## paid gameplay, worker revalidation, previous six-role topology replay.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const PINS={"art/frontier_donor/man-at-arms_base.png":"1e7d0e33fee32b16c630f9528c965acc6ac003e43d8830c310ce5969ed13697d","art/frontier_donor/man-at-arms_metal-rough.png":"a3c3d0b01b5e8cf57c74bd54b96d754885674232bed616ec63462496007cd792","art/frontier_donor/man-at-arms_normal.png":"f40cd1b72bac836317c8b48711601b0ba0458e987c083395da8ae0d477893e4f","art/native-r130-actor-body/man-at-arms-skinned-body.bin":"b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6","art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f","art/native-r76-title/tevy-castle-keep-lod1-standard.glb":"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42","art/native-r82-architecture/R198-ORIGINAL-DRESSED-STONE-CC0.json":"dd8cb3c5f563b3601e8ce968e4265da53a67bf1430d40cffab59d7131c290bfd","art/native-r82-architecture/medieval_blocks_03_arm_2k.jpg.bin":"50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c","art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin":"63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","art/native-r82-architecture/medieval_blocks_03_nor_gl_2k.jpg.bin":"16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe","frontier_r130_native_armored_spear.gd":"4895f414a5b8e37c48430742b84631ce98a9a3b7e443320ef1bc25c81aa192d3","frontier_r133_armored_leather.gd":"90cbbed729cd4312aff8ff21fa616d1b972d2d13602bde657c706200b08c4086","frontier_r140_armored_chainmail.gd":"3034bf2f61ca395332727f6b4ea22c98e01e89e51c822d48863c0a80b09024e9","frontier_r145_armored_woven.gd":"69f823eb58f96a7393c7f97539ab081b09f4ca04032684cbbbd1e40ed76852f8","frontier_r170_native_helmet.gd":"41a2f2be0e656fb307dde7b1e326f612a7028478583973f4c2ced6d6d145fe05","frontier_r199_native_stitched_garment.gd":"a127c8b544d0418583e1441f11a49928ce08536c3da0d876002ead56e2f9e1c7","frontier_r199_stitched_garment.gdshader":"72eb0354317640a92c53745e2d853e9a69247274f359f4494523521bbded51bc","frontier_r51_spacing_scope.gd":"8d1a03dff1775f63b88a4b0d78220a637b26af132e41adc753cb41c3aa8b75ec","frontier_r51_spacing_view.gd":"4671b9bf1e092a36d64df4ca1b77954dff964afc328031942e891efaa1d269c0","frontier_r78_native_detailed_keep.gd":"e198961cd29539f7af1b3a02f89727d01c6182ce9bd5a3dd8cbe7bb88f4dd606","frontier_r82_native_architecture.gd":"ef9326f697fde9830495cf6b6c5d3b0693a8823ad3eb094b371cce74c1c4ec39","frontier_stronghold_precinct.gd":"b80b737ff78bf236871d665414eefb90d427f0b7b8bef34f09e29e7b5e8281ca"}
const FLAGS=["--r130-armored-spear-pilot","--r133-armored-leather-pilot","--r140-armored-chainmail-pilot","--r145-armored-woven-pilot","--r170-armored-helmet-pilot","--r199-armored-stitched-garment-pilot"]
const WOOL_SHA={"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"}
const DRESSED_SHA={"diffuse":"63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902","normal":"16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe","arm":"50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c"}
var v
var errors:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r204-native-current-stitch-stone/1","actual_browser":false,"actual_raster":false,"actual_gpu_completion":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"paid_gameplay_repeated":false,"prior_six_role_topology_repeated":false,"worker_proof_repeated":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:errors.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence["pass"]=errors.is_empty();evidence["failures"]=errors
 print("R204_NATIVE_CURRENT_STITCH_STONE_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if errors.is_empty() else 1)
func state()->Dictionary:
 var g=v.sim
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"footprint":g.civic_keep_footprint(v.seat).duplicate(),"ticks":g.ticks}
func spear_query(actor:Node3D)->int:return v.preview_worker_tap_direct_id(v.camera.unproject_position(actor.position+Vector3.UP*.52))
func castle_query(m:MeshInstance3D)->Dictionary:
 var cell:Vector2i=v.sim.players[v.seat].keep
 var ground:Vector3=v.where(cell)
 var ray:Vector3=-v.camera.global_transform.basis.z
 return {"hit":v.stronghold_at(cell,ground,ray),"precinct":Precinct.ray_hit(v.keep_views[v.seat],ground,ray),"mesh":m.mesh.get_instance_id(),"transform":str(m.global_transform),"layers":m.layers}
func tris(m:Mesh,slot:int)->int:return int(m.surface_get_arrays(slot)[Mesh.ARRAY_INDEX].size()/3)
func current_spear()->bool:
 if not v.sim.people.has(8) or not v.units.has(8):return false
 var a:Dictionary=v.sim.people[8]
 return a.seat==v.seat and a.kind=="spear" and a.hp>0. and v.visible_now(a.pos) and v.sim._visible(v.seat,a.pos) and v.units[8].is_visible_in_tree()
func run():
 for file:String in PINS:
  if not check(FileAccess.get_sha256("res://"+file)==PINS[file],"exact R204 source "+file):finish();return
 for arg:String in FLAGS:
  if not check(arg in OS.get_cmdline_user_args(),"exact private source flag "+arg):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual existing four-seat native opening"):finish();return
 v.set_process(false);v.refresh(0.)
 if not check(Scope.active_view(v) and v.session_seed==1 and v.seat==0,"actual native seed1 current own opening"):finish();return
 # Capture existing original native current actor/query and donor before
 # material stages. No view position/fog/actor mutation by the fixture.
 var p=v.r130_armored_spear;var arc=v.r82_native_architecture
 if not check(current_spear(),"actual current original native spear8"):finish();return
 var actor:Node3D=v.units[8];var sr:Dictionary=p._current(v,8)
 if not check(not sr.is_empty(),"actual exact current original actor source gate"):finish();return
 var old:MeshInstance3D=sr.old;var old_mesh:Mesh=old.mesh;var old_skin:Skin=old.skin
 var old_pose:Transform3D=old.transform;var q0:=spear_query(actor)
 if not check(q0==8 and old_skin.get_bind_count()==25 and old.visible,"actual native original actor query/rig"):finish();return
 var castle_old:=v.keep_views[v.seat].get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
 if not check(castle_old!=null,"actual original native query keep in current scene"):finish();return
 var castle_old_mesh:Mesh=castle_old.mesh;var castle_old_pose:Transform3D=castle_old.global_transform
 var footprint:Array=v.sim.civic_keep_footprint(v.seat).duplicate()
 var initial_castle_query:=castle_query(castle_old)
 # R78 usually already bound during opening refresh. Allow only existing
 # source preparation on genuine process frames at same native tick.
 var holder:Node3D
 for j:int in range(8):
  holder=arc._castle_eligible(v)
  if holder!=null:break
  var stable:=state();await process_frame;v.refresh(0.)
  if not check(state()==stable,"native presentation only on actual current initial frame"):finish();return
 if not check(holder!=null and v.r78_detailed_keep.current_expected_detail(v,"111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42",15600) and castle_old.mesh==castle_old_mesh and castle_old.global_transform==castle_old_pose,"actual visible original own R78 donor/native query retained before R198 material"):finish();return
 var castle_q0:=castle_query(castle_old)
 if not check(castle_q0.hit==initial_castle_query.hit and castle_q0.precinct==initial_castle_query.precinct and castle_q0.layers==0,"actual native query unchanged through prior donor bind"):finish();return
 var dressed:=holder.find_child("body_dressed",true,false) as MeshInstance3D
 if not check(dressed!=null and dressed.mesh!=null and dressed.mesh.get_surface_count()==1 and tris(dressed.mesh,0)==6702,"exact current authored dressed ashlar 6702 triangles"):finish();return
 var dressed_mesh:Mesh=dressed.mesh;var dressed_pose:Transform3D=dressed.global_transform
 var dressed_original:=dressed.get_active_material(0) as StandardMaterial3D
 var dressed_uv:PackedVector2Array=dressed_mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
 if not check(dressed_original!=null and dressed_original.resource_name=="dressed_l1" and dressed_original.albedo_texture.get_width()==256 and dressed_original.normal_texture.get_width()==256 and dressed_original.uv1_scale.is_equal_approx(Vector3.ONE),"actual original prior donor dressed material/UV snapshot"):finish();return
 evidence["original"]={"spear":8,"native_spear_query":q0,"original_castle_query":castle_q0,"original_dressed_triangles":6702,"original_dressed_map_pixels":256,"actual_native_tick":v.sim.ticks,"actual_camera_size":v.camera.size,"actual_keep_footprint_cells":footprint.size()}
 # Normal actual simulation advancement to existing native source floor.
 v.sim.advance_ticks(26)
 var prior_actor_pos:Vector2i=v.sim.people[8].pos
 var spear_read:Dictionary={};var castle_read:Dictionary={}
 var garment_first:Dictionary={};var dressed_first:Dictionary={}
 var dressed_row:Dictionary={}
 for frame_index:int in range(36):
  var stable:=state();await process_frame;v.refresh(0.)
  if not check(state()==stable,"actual native presentation refresh changes no authoritative gameplay state"):finish();return
  spear_read=p.receipt(v);castle_read=arc.receipt(v)
  if garment_first.is_empty() and spear_read.native_stitched_garment_semantic_source.actual_current_bound and spear_read.current_rows.any(func(x):return x.id==8):
   garment_first={"native_tick":v.sim.ticks,"actual_process_frames":frame_index+1}
  for row:Dictionary in castle_read.current_onscreen_castle_roles:
   if row.role=="dressed_l1" and row.triangles==6702 and row.get("r198_original_2k_aux_bound",false):
    dressed_row=row
    if dressed_first.is_empty():dressed_first={"native_tick":v.sim.ticks,"actual_process_frames":frame_index+1}
  if not spear_read.error.is_empty() or not spear_read.native_stitched_garment_semantic_source.error.is_empty() or not castle_read.current_onscreen_errors.is_empty():break
  if not garment_first.is_empty() and not dressed_first.is_empty():break
 evidence["actual_first_garment"]=garment_first
 evidence["actual_first_dressed"]=dressed_first
 evidence["actual_spear_receipt"]=spear_read
 evidence["actual_castle_receipt"]=castle_read
 # Evaluate both lanes separately; do not disguise either HOLD.
 var garment_ok:bool=not garment_first.is_empty() and p.bound.has(8) and current_spear() and v.sim.people[8].pos==prior_actor_pos
 check(garment_ok,"actual current original own spear stitched garment mounted")
 if garment_ok:
  var row:Dictionary=p.bound[8];var body:MeshInstance3D=row.new_body;var g=p.r199_garment;var w=p.r145_woven
  var current:=body.mesh as ArrayMesh
  var material:=body.get_active_material(6) as ShaderMaterial
  var r:Dictionary=spear_read.native_stitched_garment_semantic_source
  garment_ok=check(current!=null and current==g.actual_mesh and current.get_surface_count()==7 and tris(current,6)==727 and material!=null and material==g.actual_material and current.surface_get_material(6)==material and g.prior_for_receipt(current)==p.r170_helmet.actual_mesh and r.actual_original_2k_shared_weave_color_normal_rough_pixels==[2048,2048,2048] and r.actual_stitched_padded_garment_triangles==727 and r.actual_prior_six_role_material_direct_identity and not r.source_2k_full_atlas_claim,"actual exact new 727 role and prior current source material continuity")
  if garment_ok:
   for slot:int in 6:
    check(current.surface_get_material(slot)==g.prior_mesh.surface_get_material(slot),"actual unchanged previous direct material object "+str(slot))
   for key:String in WOOL_SHA:
    var tex:Texture2D=g.textures.get(key)
    check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(WOOL_SHA[key]) and tex==w.textures.get(key) and material.get_shader_parameter("weave_"+key)==tex,"actual shared genuine 2K source object "+key)
   var a:Array=current.surface_get_arrays(6)
   var old_source:Array=g.prior_mesh.surface_get_arrays(0)
   var source_mat:=g.prior_mesh.surface_get_material(0) as StandardMaterial3D
   var old_indices:PackedInt32Array=old_source[Mesh.ARRAY_INDEX];var old_uv:PackedVector2Array=old_source[Mesh.ARRAY_TEX_UV]
   var selected:=PackedInt32Array()
   for i:int in range(0,old_indices.size(),3):
    var tri:PackedInt32Array=old_indices.slice(i,i+3)
    if g._match_uv(old_uv[tri[0]]) and g._match_uv(old_uv[tri[1]]) and g._match_uv(old_uv[tri[2]]):selected.append_array(tri)
   var expected:Array=old_source.duplicate();expected[Mesh.ARRAY_INDEX]=selected
   check(selected.size()==727*3 and g._digest(selected)==g.ROLE_SHA and p.r133_leather._skin_array_same(expected,a,6),"actual original role triangles/skin/UV0/tangent retained")
   var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
   for i:int in selected:
    if not check(uv2[i].distance_to((uv[i]*4.-Vector2(0.,2.))*g.PHYSICAL_UV_SCALE)<.00001,"actual exact original role positive-scale UV2 chart"):break
   check(source_mat!=null and material.get_shader_parameter("original_color")==source_mat.albedo_texture and material.get_shader_parameter("original_normal")==source_mat.normal_texture and material.get_shader_parameter("original_mr")==source_mat.roughness_texture,"actual old original dye, stitch normal and metal/rough atlas direct objects")
   check(row.actor==actor and row.old==old and old.mesh==old_mesh and body.skin==old_skin and body.transform==old_pose and row.anim==sr.anim and row.selection==sr.selection and row.shield==sr.shield and spear_query(actor)==q0,"actual original native actor/rig/animation/shield/query unchanged")
 var dressed_ok:bool=not dressed_first.is_empty() and not dressed_row.is_empty() and arc.bound.has(-1)
 check(dressed_ok,"actual current same original castle dressed ashlar 2K auxiliary source mounted")
 if dressed_ok:
  var actual:=dressed.get_active_material(0) as StandardMaterial3D
  var dressed_binding:Dictionary={}
  for item:Dictionary in arc.bound[-1]:
   if item.mesh==dressed:dressed_binding=item
  check(not dressed_binding.is_empty() and actual!=null and dressed_binding.material==actual and dressed_binding.old_mesh==dressed_mesh and dressed_binding.old==dressed_original and dressed.mesh==dressed_mesh and dressed.global_transform==dressed_pose and dressed.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]==dressed_uv,"actual same original dressed geometry/pose/source UV and old material")
  check(dressed_row.diffuse_pixels==2048 and dressed_row.normal_pixels==2048 and dressed_row.arm_pixels==2048 and dressed_row.diffuse_sha256==DRESSED_SHA.diffuse and dressed_row.normal_sha256==DRESSED_SHA.normal and dressed_row.arm_sha256==DRESSED_SHA.arm and dressed_row.r198_same_original_uv_mesh_transform and dressed_row.r198_prior_derived_aux_pixels==1024 and dressed_row.r198_optional_aux_error.is_empty(),"actual exact original 2K source diffuse/normal/ARM pins and prior 1K replacement")
  check(actual.albedo_texture==arc.textures.get("dressed_diff") and actual.normal_texture==arc.textures.get("r198_dressed_normal") and actual.roughness_texture==arc.textures.get("r198_dressed_arm") and actual.ao_texture==actual.roughness_texture and actual.normal_enabled and actual.ao_enabled and actual.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN and actual.ao_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_RED and actual.uv1_scale.is_equal_approx(Vector3(.20,.20,1.)),"actual direct original 2K texture objects, genuine normal/AO/rough channels and prior exact UV scale")
  check(castle_query(castle_old)==castle_q0 and castle_old.mesh==castle_old_mesh and castle_old.global_transform==castle_old_pose and v.sim.civic_keep_footprint(v.seat)==footprint and v.r78_detailed_keep.current_visible_detail(v),"actual unchanged original native keep query/footprint")
 var stable:=state();arc.reset();p.reset()
 check(state()==stable and old.mesh==old_mesh and old.skin==old_skin and old.visible,"actual native source resets restore original actor and do not change model")
 finish()
