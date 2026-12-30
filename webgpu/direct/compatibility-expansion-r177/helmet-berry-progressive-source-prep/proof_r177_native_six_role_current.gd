extends SceneTree
## One narrow actual seeded opening source witness for combined R143 body.
## No paid gameplay, scout order, movement, combat or ridge replay.
## Existing native own spear8, current native fog and old query, no grants.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PINS={
 "frontier_r161_native_render_quality.gd":"c2f1397d4009380a33cf9d88c2f328e94982f3ce84736255794368a7e4934fb0",
 "art/native-r170-helmet/Metal053A_2K-JPG_Color.jpg.bin":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c",
 "art/native-r170-helmet/Metal053A_2K-JPG_Metalness.jpg.bin":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4",
 "art/native-r170-helmet/Metal053A_2K-JPG_NormalGL.jpg.bin":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7",
 "art/native-r170-helmet/Metal053A_2K-JPG_Roughness.jpg.bin":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138",
 "art/native-r170-helmet/SOURCE-CREDITS.md":"4e5bff23bfce23e97fca4126d337dc7d3e10587c18420a03ae83360202cbec7f",
 "art/native-r170-helmet/helmet-role-uv2-tangent.bin":"6140083c31d539d932e36059a890c3d196ed6abe6eb44632f8096e27c51c3723",
 "art/native-r170-helmet/source-files.json":"2170606658dcb5705953a76c45287b2a46207c930dc0cbed3c90cb2858a48100",
 "frontier_r170_helmet_detail.gdshader":"38bf39c5af2a875633d4e142a1c26149d3c3d4009c2b155b47d815659f33ccdf",
 "frontier_r170_native_helmet.gd":"41a2f2be0e656fb307dde7b1e326f612a7028478583973f4c2ced6d6d145fe05",
 "frontier_r171_native_satellite_berry.gd":"10929a703c626fcce6ec2fe7c76974dd1f90747f86b7a9e3e357d6f8cf723220",
 "frontier_r145_armored_woven.gd":"69f823eb58f96a7393c7f97539ab081b09f4ca04032684cbbbd1e40ed76852f8",
 "frontier_r145_armored_woven_detail.gdshader":"556024611317854d7953f31d65875232a0f98bf3c5d986292b9d76ad850fc7ed",
 "art/native-r145-woven/Fabric019_2K-JPG_Color.jpg.bin":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f",
 "art/native-r145-woven/Fabric019_2K-JPG_NormalGL.jpg.bin":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666",
 "art/native-r145-woven/Fabric019_2K-JPG_Roughness.jpg.bin":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f",
 "art/native-r145-woven/SOURCE-CREDITS.md":"981dcbb14810903fc3fb39b9e4e69e84fcf714c27e0a70a6ccbb50725f7d6256",
 "art/native-r145-woven/source-files.json":"b71b9e6ceccc45ea6c5bdf62f02568c29a311d6d6811dbfebab5a27ca88c00c2",
 "frontier_r51_spacing_view.gd":"e4f3aa2f333dbf1e323cede8a119fc3268747310716b10e3d866d496a57653fc",
 "frontier_r130_native_armored_spear.gd":"b757031a0e4b2ffcc4b3750b6f73eecdb0c32ee60519c6bcbe281cf8a79a58de",
 "frontier_r133_armored_leather.gd":"90cbbed729cd4312aff8ff21fa616d1b972d2d13602bde657c706200b08c4086",
 "frontier_r140_armored_chainmail.gd":"3034bf2f61ca395332727f6b4ea22c98e01e89e51c822d48863c0a80b09024e9",
 "frontier_r140_armored_chainmail_detail.gdshader":"91fa6f4973b2edfc84c21198dfb1c5059b85c6741171678a34e80d2f8a6e18ab",
 "frontier_r134_existing_r50_ridges.gd":"5ad7b86b011cd074d93dfc55697f2235c0447f9de2f66a86d50dd299abeefbe7",
 "frontier_r134_existing_r50_ridges.gdshader":"b31de73081ddea25ed621ce1f15707e9826839253d6f384700ed58ff93dbf80f",
 "art/native-r130-actor-body/man-at-arms-skinned-body.bin":"b81c8f076dd469fee2b28d55035171651de9cf034c78a358148d62ba9a661cc6",
 "art/native-r140-chainmail/Chainmail004_2K_Roughness-Metalness-Opacity.png.bin":"78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb",
 "art/native-r140-chainmail/Chainmail004_2K-JPG_Color.jpg.bin":"f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d",
 "art/native-r140-chainmail/Chainmail004_2K-JPG_NormalGL.jpg.bin":"193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce",
 "art/native-r140-chainmail/SOURCE-RECEIPT.json":"a61740af5c42f24d4c7e48c452651036d3174d74ed1dce1ce0b1080ace407162",
 "art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8",
 "art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98",
 "art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83",
 "art/frontier_donor/man-at-arms.glb":"bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468",
 "art/frontier_units/spearman-role-art.glb":"3fcaa584746aab8b6819324c23cd0cf63d6e4f85dd03a3d32f3d3b6492ae59ef"}
const R153_PINS={"frontier_r121_native_save_observer.gd":"9f981ae5ba7429d462538a4eeb949241a617bd0b59f850965d9312079726eed1","frontier_r118_spacing_records_title.gd":"bc848b9a3e8cec84f20078bff4e112332914e860da9fc5fab4478fab44668370","frontier_r122_native_ore_detail.gd":"b561ef2fee96802796e0f458cd839385221836d61297fe7775c4d9c8ebddc9a4","frontier_r147_native_paid_work_cues.gd":"c544b391c60a1099a626e1ab8eeddec12d8379f10c726efffd9e726a3d07b239","frontier_r82_native_environment.gd":"6b0bc8b5c971cdc6a7c7a78d081edfd1199db767ddd3c3cbe69389081399f17c"}
const MAIL_SHA={"color":"f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d","normal":"193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce","rmo":"78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb"}
const EXACT_UV2_SCALE=1.912365775
const HELMET_SHA={"color":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c","normal":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7","rough":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138","metal":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4"}
const HELMET_RAW="res://art/native-r170-helmet/helmet-role-uv2-tangent.bin"
const HELMET_ROLE_SHA="6283cdaebb110ae18988cad3551bda62c342f830ab9e9288f886bd0b7d67a4c5"
const WOVEN_UV2_SCALE=3.7108023167
const WOVEN_SHA={"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"}
const LEATHER_SHA={"color":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","normal":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","rough":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83"}
var v
var errors:Array[String]=[]
var evidence:Dictionary={"schema":"vc-r177-native-current-six-role/1","actual_raster":false,"actual_browser":false,"phone":false,"public":false,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"paid_gameplay_repeated":false,"ridge_scout_repeated":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:errors.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence["pass"]=errors.is_empty();evidence["failures"]=errors
 print("R177_NATIVE_CURRENT_SIX_ROLE_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if errors.is_empty() else 1)
func state()->Dictionary:
 var g=v.sim
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks}
func tris(mesh:Mesh,slot:int)->int:return int(mesh.surface_get_arrays(slot)[Mesh.ARRAY_INDEX].size()/3)
func query(actor:Node3D)->int:return v.preview_worker_tap_direct_id(v.camera.unproject_position(actor.position+Vector3.UP*.52))
func run():
 for file:String in PINS:
  if not check(FileAccess.get_sha256("res://"+file)==PINS[file],"exact R177 source "+file):finish();return
 for file:String in R153_PINS:
  if not check(FileAccess.get_sha256("res://"+file)==R153_PINS[file],"exact R177 concurrent source "+file):finish();return
 for arg:String in ["--r130-armored-spear-pilot","--r133-armored-leather-pilot","--r140-armored-chainmail-pilot","--r145-armored-woven-pilot","--r170-armored-helmet-pilot"]:
  if not check(arg in OS.get_cmdline_user_args(),"exact private actor opt-in "+arg):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native seeded four-seat opening"):finish();return
 v.set_process(false);v.refresh(0.)
 var g=v.sim
 if not check(Scope.active_view(v) and v.session_seed==1 and g.people.has(8) and v.units.has(8),"actual prior same seed1 own opening actor8"):finish();return
 var id:=8;var a:Dictionary=g.people[id]
 if not check(a.kind=="spear" and a.seat==v.seat and a.hp>0. and a.mode=="idle" and v.visible_now(a.pos) and g._visible(v.seat,a.pos),"actual original current own idle spear8"):finish();return
 var actor:Node3D=v.units[id];var cell:Vector2i=a.pos
 v.pan(v.where(cell)-v.focus);v.refresh(0.)
 var pilot=v.r130_armored_spear
 var original:Dictionary=pilot._current(v,id)
 if not check(not original.is_empty(),"actual exact original native body/Skin/selection/shield gate"):evidence["original_gate"]=pilot.receipt(v);finish();return
 var old:MeshInstance3D=original.old;var old_mesh:Mesh=old.mesh;var old_material:=old.get_active_material(0)
 var skin:Skin=old.skin;var sk:Skeleton3D=original.sk;var anim:AnimationPlayer=original.anim;var selection:MeshInstance3D=original.selection;var shield:Node3D=original.shield
 var old_visible:=old.visible;var pose:Transform3D=old.transform;var query_before:=query(actor)
 evidence["original"]={"id":id,"position":[cell.x,cell.y],"tick":g.ticks,"actual_query":query_before,"skin_binds":skin.get_bind_count(),"native_mesh_triangles":[tris(old_mesh,0),tris(old_mesh,1)],"actual_shield":str(shield.name),"actual_clip":str(anim.current_animation)}
 print("R177_HELMET_ORIGINAL "+JSON.stringify(evidence.original))
 if not check(query_before==id and old_visible and skin.get_bind_count()==25 and tris(old_mesh,0)==4981 and tris(old_mesh,1)==44 and anim.current_animation=="idle","exact prior source query/rig/idle"):finish();return
 # Natural native ticks, distinct actual process frames. Prior body/three
 # leather maps and new three mail maps admitted by original bounded stages.
 # No retries of same failed source, no actor direction or gameplay order.
 var current:Dictionary={}
 for k:int in range(21):
  g.advance_ticks(26 if k==0 else 13)
  var stable:=state()
  v.refresh(0.);await process_frame
  if not check(state()==stable and g.people[id].pos==cell and v.units[id]==actor,"actual no model edits during native visual probe"):finish();return
  current=pilot.receipt(v)
  if current.current_rows.any(func(x):return x.id==id) or not current.error.is_empty() or not current.native_leather_semantic_source.error.is_empty() or not current.native_chainmail_semantic_source.error.is_empty() or not current.native_woven_semantic_source.error.is_empty() or not current.native_helmet_semantic_source.error.is_empty():break
 evidence["actual_current"]=current
 evidence["actual_tick"]=g.ticks
 print("R177_HELMET_CURRENT "+JSON.stringify(current))
 if not check(pilot.bound.has(id) and current.current_rows.any(func(x):return x.id==id),"actual current own mounted body: "+str(current.error)):finish();return
 var r:Dictionary=pilot.bound[id];var body:MeshInstance3D=r.new_body;var hands:MeshInstance3D=r.preserved
 var leather:Dictionary=current.native_leather_semantic_source
 var mail:Dictionary=current.native_chainmail_semantic_source
 if not check(leather.actual_current_bound and leather.actual_leather_triangles==349 and leather.actual_original_photo_detail_pixels==[2048,2048,2048] and leather.exact_downstream_chainmail_mesh,"actual prior R133 leather retained: "+str(leather.error)):finish();return
 if not check(mail.actual_current_bound and mail.actual_source_chainmail_triangles==672 and mail.actual_bound_original_color_normal_and_packed_rmo_pixels==[2048,2048,2048] and not mail.full_body_hd_claim and mail.actual_opaque_existing_backing,"actual exact current 672 chainmail: "+str(mail.error)):finish();return
 var woven:Dictionary=current.native_woven_semantic_source
 if not check(woven.actual_current_bound and woven.actual_source_woven_leg_triangles==454 and woven.actual_2k_detail_pixels==[2048,2048,2048] and woven.original_atlas_pixels==512 and woven.actual_original_dye_pattern_skin_retained and not woven.full_body_hd_claim,"actual exact current woven role: "+str(woven.error)):finish();return
 var helmet:Dictionary=current.native_helmet_semantic_source
 if not check(helmet.actual_current_bound and helmet.actual_role_triangles==1840 and helmet.actual_2k_original_color_normal_rough_metal_pixels==[2048,2048,2048,2048] and helmet.actual_current_prior_four_other_role_materials_direct_identity and helmet.actual_original_uv0_unchanged and not helmet.full_body_hd_claim,"actual current genuine iron role: "+str(helmet.error)):finish();return
 var mesh:=body.mesh as ArrayMesh
 if not check(mesh!=null and mesh.get_surface_count()==6 and tris(mesh,0)==1474 and tris(mesh,1)==544 and tris(mesh,2)==349 and tris(mesh,3)==672 and tris(mesh,4)==454 and tris(mesh,5)==1840 and tris(hands.mesh,0)==736,"actual authored body topology all 5333 + original736 hand/prop triangles"):finish();return
 var m:=mesh.surface_get_material(3) as ShaderMaterial
 var cp=pilot.r140_chainmail;var lp=pilot.r133_leather;var hp=pilot.r170_helmet
 if not check(m!=null and m==cp.actual_material and m.shader.code.sha256_text()==PINS["frontier_r140_armored_chainmail_detail.gdshader"] and hp.prior_mesh==cp.exact_woven_downstream and hp.prior_mesh==lp.exact_woven_downstream and cp.actual_mesh==lp.exact_chainmail_downstream and mesh.surface_get_material(2)==lp.actual_material,"actual material objects on current native body, both roles"):finish();return
 for key:String in MAIL_SHA:
  var tex:Texture2D=cp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(MAIL_SHA[key]) and m.get_shader_parameter("mail_"+key)==tex,"actual original map object 2K "+key):finish();return
 var wp=pilot.r145_woven
 var wm:=mesh.surface_get_material(4) as ShaderMaterial
 if not check(wm!=null and wm==wp.actual_material and hp.prior_mesh==wp.actual_mesh and wp.prior_mesh==cp.actual_mesh and wm.shader.code.sha256_text()==PINS["frontier_r145_armored_woven_detail.gdshader"] and wm.get_shader_parameter("original_color")==lp.base_material.albedo_texture and wm.get_shader_parameter("original_normal")==lp.base_material.normal_texture and wm.get_shader_parameter("original_mr")==lp.base_material.roughness_texture,"actual current woven shader, 512 original atlas objects and exact prior four-role mesh"):finish();return
 for key:String in WOVEN_SHA:
  var tex:Texture2D=wp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(WOVEN_SHA[key]) and wm.get_shader_parameter("woven_"+key)==tex,"actual original 2K woven map object "+key):finish();return
 for key:String in LEATHER_SHA:
  var tex:Texture2D=lp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(LEATHER_SHA[key]) and lp.actual_material.get_shader_parameter("leather_"+key)==tex,"actual prior original 2K leather map object "+key):finish();return
 for slot:int in [2,3]:
  var prev_slot:Array=cp.actual_mesh.surface_get_arrays(slot);var next_slot:Array=mesh.surface_get_arrays(slot)
  if not check(cp.actual_mesh.surface_get_material(slot)==mesh.surface_get_material(slot) and lp._skin_array_same(prev_slot,next_slot,slot) and cp._same_uv2(prev_slot,next_slot),"actual unchanged prior role material/skin/topology/UV "+str(slot)):finish();return
 # Exact actual sixth role and original current previous five material objects.
 var hm:=mesh.surface_get_material(5) as ShaderMaterial
 if not check(hm!=null and hm==hp.actual_material and mesh==hp.actual_mesh and hp.prior_mesh==wp.actual_mesh and hp.prior_for_receipt(mesh)==hp.prior_mesh and hm.shader.code.sha256_text()==PINS["frontier_r170_helmet_detail.gdshader"],"actual current six-role material source and exact prior identity"):finish();return
 for slot:int in 5:
  if not check(hp.prior_mesh.surface_get_material(slot)==mesh.surface_get_material(slot),"actual direct same prior material object slot "+str(slot)):finish();return
 for slot:int in [0,2,3,4]:
  var before:Array=hp.prior_mesh.surface_get_arrays(slot);var after:Array=mesh.surface_get_arrays(slot)
  if not check(lp._skin_array_same(before,after,slot) and cp._same_uv2(before,after),"actual same prior role source arrays/tangent/UV0/UV2 slot "+str(slot)):finish();return
 for key:String in HELMET_SHA:
  var tex:Texture2D=hp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(HELMET_SHA[key]) and hm.get_shader_parameter("steel_"+key)==tex,"actual original 2K iron source map object "+key):finish();return
 var source_mat:=hp.prior_mesh.surface_get_material(1) as StandardMaterial3D
 if not check(source_mat!=null and hm.get_shader_parameter("original_color")==source_mat.albedo_texture and hm.get_shader_parameter("original_mr")==source_mat.roughness_texture,"actual original exact 512 iron dye and metal source material retained"):finish();return
 var ha:Array=hp.prior_mesh.surface_get_arrays(1)
 var hi:PackedInt32Array=ha[Mesh.ARRAY_INDEX];var hu:PackedVector2Array=ha[Mesh.ARRAY_TEX_UV];var hb:PackedInt32Array=ha[Mesh.ARRAY_BONES];var hw:PackedFloat32Array=ha[Mesh.ARRAY_WEIGHTS]
 var original_rest:=PackedInt32Array();var original_helmet:=PackedInt32Array()
 for j:int in range(0,hi.size(),3):
  var tri:PackedInt32Array=hi.slice(j,j+3)
  if hp._helmet_uv(hu[tri[0]]) and hp._helmet_uv(hu[tri[1]]) and hp._helmet_uv(hu[tri[2]]):
   for i:int in tri:
    if not check(hp._head(i,hb,hw),"actual unchanged rigid native Head role"):finish();return
   original_helmet.append_array(tri)
  else:original_rest.append_array(tri)
 var expected_rest:Array=ha.duplicate();expected_rest[Mesh.ARRAY_INDEX]=original_rest
 var actual_helmet:Array=mesh.surface_get_arrays(5)
 var expected_helmet:Array=ha.duplicate();expected_helmet[Mesh.ARRAY_INDEX]=original_helmet
 expected_helmet[Mesh.ARRAY_TANGENT]=actual_helmet[Mesh.ARRAY_TANGENT]
 if not check(original_rest.size()==544*3 and original_helmet.size()==1840*3 and hp._digest(original_helmet)==HELMET_ROLE_SHA and lp._skin_array_same(expected_rest,mesh.surface_get_arrays(1),1) and lp._skin_array_same(expected_helmet,actual_helmet,5),"actual exact native constant/helmet source partition, original skin/positions/normals/UV0"):finish();return
 var raw:=FileAccess.get_file_as_bytes(HELMET_RAW)
 var actual_uv2:PackedVector2Array=actual_helmet[Mesh.ARRAY_TEX_UV2];var actual_tang:PackedFloat32Array=actual_helmet[Mesh.ARRAY_TANGENT];var actual_normals:PackedVector3Array=actual_helmet[Mesh.ARRAY_NORMAL]
 if not check(raw.size()==154572 and raw.decode_u32(8)==5520 and actual_uv2.size()==10082 and actual_tang.size()==40328,"exact geometric authored UV2/tangent source closure"):finish();return
 for j:int in 5520:
  var off:int=12+j*28;var i:int=raw.decode_s32(off)
  var expected_uv:=Vector2(raw.decode_float(off+4),raw.decode_float(off+8))
  var expected_t:=Vector3(raw.decode_float(off+12),raw.decode_float(off+16),raw.decode_float(off+20))
  var t:=Vector3(actual_tang[i*4],actual_tang[i*4+1],actual_tang[i*4+2])
  if not check(actual_uv2[i].distance_to(expected_uv)<.00001 and t.distance_to(expected_t)<.001 and absf(actual_tang[i*4+3]-raw.decode_float(off+24))<.0001 and absf(t.dot(actual_normals[i]))<.002,"actual direct original geometric UV2 tangent corner "+str(i)):finish();return
 for j:int in range(0,original_helmet.size(),3):
  var i:int=original_helmet[j];var k:int=original_helmet[j+1];var l:int=original_helmet[j+2]
  if not check(absf((actual_uv2[k]-actual_uv2[i]).cross(actual_uv2[l]-actual_uv2[i]))>1.e-10,"actual nondegenerate helmet UV2 face"):finish();return
 var pa:Array=cp.actual_mesh.surface_get_arrays(0)
 var pi:PackedInt32Array=pa[Mesh.ARRAY_INDEX];var pu:PackedVector2Array=pa[Mesh.ARRAY_TEX_UV]
 var rest:=PackedInt32Array();var cloth:=PackedInt32Array()
 for j:int in range(0,pi.size(),3):
  var tri:PackedInt32Array=pi.slice(j,j+3)
  if tri.size()==3 and wp._woven_uv(pu[tri[0]]) and wp._woven_uv(pu[tri[1]]) and wp._woven_uv(pu[tri[2]]):cloth.append_array(tri)
  else:rest.append_array(tri)
 var rest_expected:Array=pa.duplicate();rest_expected[Mesh.ARRAY_INDEX]=rest
 var cloth_expected:Array=pa.duplicate();cloth_expected[Mesh.ARRAY_INDEX]=cloth
 if not check(rest.size()==1474*3 and cloth.size()==454*3 and cp.actual_mesh.surface_get_material(0)==mesh.surface_get_material(0) and lp._skin_array_same(rest_expected,mesh.surface_get_arrays(0),0) and lp._skin_array_same(cloth_expected,mesh.surface_get_arrays(4),4),"actual exact current authored first/fifth role partition preserving original source UV0/skin"):finish();return
 var wa:Array=mesh.surface_get_arrays(4)
 var wi:PackedInt32Array=wa[Mesh.ARRAY_INDEX];var wu:PackedVector2Array=wa[Mesh.ARRAY_TEX_UV];var wu2:PackedVector2Array=wa[Mesh.ARRAY_TEX_UV2]
 for j:int in wi:
  if not check(wp._woven_uv(wu[j]) and wu2[j].distance_to((wu[j]*4.-Vector2(1.,2.))*WOVEN_UV2_SCALE)<.00001,"actual same authored woven UV chart with design-calibrated positive scale"):finish();return
 var prev:Array=lp.actual_mesh.surface_get_arrays(2);var now:Array=mesh.surface_get_arrays(2)
 if not check(lp._skin_array_same(prev,now,2) and cp._same_uv2(prev,now),"actual old R133 349 leather source arrays/UV2 unchanged"):finish();return
 var ar:Array=mesh.surface_get_arrays(3);var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var u:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var u2:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV2]
 for i:int in ix:
  var q:Vector2=u[i]*4.-Vector2(3.,1.)
  if not check(cp._mail_uv(u[i]) and u2[i].distance_to(Vector2(-q.y,q.x)*EXACT_UV2_SCALE)<.00001,"actual source tile rotated positive calibrated UV2"):finish();return
 if not check(body.skin==skin and hands.skin==skin and body.get_node_or_null(body.skeleton)==sk and hands.get_node_or_null(hands.skeleton)==sk and body.transform==pose and hands.transform==pose and old.mesh==old_mesh and not old.visible and hands.get_active_material(0)==old_material and r.actor==actor and r.anim==anim and r.selection==selection and r.shield==shield and shield.is_visible_in_tree() and query(actor)==query_before and anim.current_animation=="idle","actual same current original actor/rig/animation/props/selection/native query"):finish();return
 evidence["actual_current_native_surface_counts"]=[tris(mesh,0),tris(mesh,1),tris(mesh,2),tris(mesh,3),tris(mesh,4),tris(mesh,5)]
 evidence["actual_same_native_query_and_skin"]=true
 var stable:=state();var prior_gear:Array=r.hidden.duplicate()
 pilot.reset()
 if not check(old.mesh==old_mesh and old.skin==skin and old.transform==pose and old.visible==old_visible and old.get_active_material(0)==old_material and anim==original.anim and selection.is_inside_tree() and shield.is_visible_in_tree() and query(actor)==query_before and (not is_instance_valid(body) or body.get_parent()==null) and (not is_instance_valid(hands) or hands.get_parent()==null) and state()==stable,"actual exact previous native visual/query/model restored"):finish();return
 for row:Dictionary in prior_gear:
  if not check(is_instance_valid(row.node) and row.node.visible==row.was_visible,"actual exact original wardrobe restored"):finish();return
 evidence["actual_previous_visual_restored"]=true
 finish()
