from pathlib import Path
import hashlib,json,zstandard
R=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).parent;BASE=Path('/tmp/vc-r113-prep/forest-staged-work/proof_r113_staged_forest_native_external.final.gd');C=Path('/tmp/vc-r114-prep/forest-coverage');A=C/'actual-derivative-audit.json';F=D/'proof_r116_private_forest_coverage_native_external.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(BASE)=='d8fab1aaa3f74610ad7e2c5b20b4ca8a924f44f40a9c1db3009f86fe008cdbde' and sha(A)=='bdcb833c7773cb87d317ab0b7a35f57c3864388fa78f68134d7ceb748cc59b9f' and sha(C/'private-source-receipt-final.json')=='45b7897b7c8a4e8963fbaf3c8f2ecb4310c6e02d524f43526cfcc91e81d85443'
assert sha(R/'vc-r115-four-market-web-clothing-private-source/project/frontier_r82_native_environment.gd')=='705f7242127e76aa016c523a8056a3375a3c0b673b063122c722a238dba418b8'
pins={};source=json.loads(A.read_text())
for role,p in source['actual_offline_derivative_hashes'].items():
 file=R/'vc-r115-four-market-web-clothing-private-source/project/art/native-r96-forest'/p['source_file'];encoded=file.read_bytes();assert hashlib.sha256(encoded).hexdigest()==p['source_compressed_sha256'];raw=zstandard.ZstdDecompressor().decompress(encoded,max_output_size=p['source_raw_bytes']);assert hashlib.sha256(raw).hexdigest()==p['source_raw_sha256'];top=hashlib.sha256(raw[:2048*2048*4]).hexdigest();del raw,encoded
 pins[role]={'file':'res://art/native-r96-forest/'+p['source_file'],'compressed_sha':p['source_compressed_sha256'],'raw_sha':p['source_raw_sha256'],'raw_bytes':p['source_raw_bytes'],'top_rgba_sha':top,'derived_sha':p['derived_raw_sha256'],'changes':[[x['raw_byte_offset'],x['prior_alpha_byte'],x['new_alpha_byte']] for x in p['alpha_byte_changes']]}
s=BASE.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a[:110];s=s.replace(a,b,1)
rep('const Scope=preload("res://frontier_r51_spacing_scope.gd")','const Scope=preload("res://frontier_r51_spacing_scope.gd")\nconst COVERAGE_PINS:Dictionary='+json.dumps(pins,sort_keys=True,separators=(',',':')))
rep('"schema":"vc-r113-staged-native-cobble-forest-proof/1"','"schema":"vc-r116-private-native-forest-tiny-mip-coverage-proof/1"')
rep('print("R113_NATIVE_COBBLE_FOREST_PROOF "+JSON.stringify(e))','print("R116_NATIVE_FOREST_COVERAGE_PROOF "+JSON.stringify(e))')
rep('func run():','''func _sha_bytes(bytes:PackedByteArray)->String:
 var h:=HashingContext.new()
 if h.start(HashingContext.HASH_SHA256)!=OK or h.update(bytes)!=OK:return ""
 return h.finish().hex_encode()

func _source_archive_hashes()->Dictionary:
 var hashes:Dictionary={}
 for role:String in COVERAGE_PINS:
  hashes[role]=FileAccess.get_sha256(COVERAGE_PINS[role].file)
 return hashes

# Independent native source byte audit, not GPU texture readback. The actual
# renderer helper separately verified source SHA and derivative SHA on real
# stage operations before upload; the proof matches both to actual bound
# texture objects and independently recomputes the six exact changes.
func _verify_exact_derivative_sources(environment,coverage:Dictionary)->Dictionary:
 var actual:Dictionary={}
 var verified:Dictionary=coverage.actual_verified_leaf_raw_sha_pairs
 var edits_total:=0
 if not check(coverage.private_pilot_configured and coverage.actual_current_complete_derivative_groves_bound and not coverage.claimed_all_original_mip_alpha_preserved and not coverage.actual_gpu_selected_mip_measured and not coverage.actual_raster_qualified and verified.size()==2,"actual private derived source binding, honest no all-mip/GPU/raster claim"):return actual
 for role:String in COVERAGE_PINS:
  var pin:Dictionary=COVERAGE_PINS[role]
  var observed:Dictionary=verified.get(role,{})
  if not check(observed.get("actual_original_raw_sha_verified","")==pin.raw_sha and observed.get("actual_derived_raw_sha_verified","")==pin.derived_sha and observed.get("actual_corrected_alpha_bytes",-1)==pin.changes.size(),"actual renderer stage source/derivative exact raw hash pair "+role):return actual
  var encoded:=FileAccess.get_file_as_bytes(pin.file)
  var compressed_hash:=_sha_bytes(encoded)
  if not check(compressed_hash==pin.compressed_sha,"actual original archived encoded source SHA "+role):return actual
  var raw:=encoded.decompress(int(pin.raw_bytes),FileAccess.COMPRESSION_ZSTD)
  encoded.clear()
  var source_hash:=_sha_bytes(raw)
  var top_before:=_sha_bytes(raw.slice(0,16777216))
  if not check(raw.size()==pin.raw_bytes and source_hash==pin.raw_sha and top_before==pin.top_rgba_sha,"actual archived decoded source and original 2048x2048 full RGBA top mip SHA "+role):return actual
  var changes:Array=[]
  var unique:Dictionary={}
  for edit:Array in pin.changes:
   var at:int=edit[0];var prior:int=edit[1];var next:int=edit[2]
   # 2048..16 full levels occupy bytes [0,22369280); only width8/4
   # alpha positions are legal, never top RGB/alpha, zero or 2/1 mip.
   if not check(at>=22369280 and at<22369600 and posmod(at,4)==3 and at<raw.size() and not unique.has(at) and prior>0 and prior<92 and next==92 and raw[at]==prior,"actual exact nonzero subthreshold original tiny-mip alpha offset "+role):return actual
   unique[at]=true;raw[at]=next;changes.append({"offset":at,"actual_prior_alpha":prior,"actual_derived_alpha":raw[at]})
  var derived_hash:=_sha_bytes(raw)
  var top_after:=_sha_bytes(raw.slice(0,16777216))
  if not check(derived_hash==pin.derived_sha and derived_hash!=source_hash and top_after==top_before,"actual exact recomputed derivative SHA and unchanged full top RGBA "+role):return actual
  var tex:Texture2D=environment.leaf_textures.get(role)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048,"actual bound full resolution leaf texture object "+role):return actual
  # Runtime's verified byte SHA pair ties this real object to the independent
  # exact recomputation. No ImageTexture.get_image GPU readback in headless.
  actual[role]={"actual_original_compressed_sha":compressed_hash,"actual_original_raw_sha":source_hash,"actual_original_top_rgba_sha":top_before,"actual_recomputed_top_rgba_sha":top_after,"actual_recomputed_derivative_sha":derived_hash,"actual_runtime_verified_pair":observed,"actual_unique_changed_alpha_offsets":changes,"actual_bound_leaf_texture_object":str(tex.get_instance_id()),"actual_bound_leaf_pixels":[tex.get_width(),tex.get_height()],"actual_gpu_texture_readback":false}
  edits_total+=changes.size();raw.clear()
 check(edits_total==6,"actual independently recomputed six exact source-supported alpha changes only")
 e["actual_total_verified_nonzero_alpha_edits"]=edits_total
 return actual

func run():''')
rep(' e["proof_scope"]="A binding only" if bind_only else "A plus B authorized shader enabled"',''' e["proof_scope"]="original current paver and castle context, private tiny-mip derivative exact native method"
 var archived_before:=_source_archive_hashes()
 e["actual_archived_leaf_sha_before"]=archived_before
 for role:String in COVERAGE_PINS:
  if not check(archived_before.get(role,"")==COVERAGE_PINS[role].compressed_sha,"actual exact archived original before scene "+role):finish();return''')
rep('''  check(grove.triangles==37114 and grove.surface_count==6 and grove.trees==5 and grove.species==["beech","beech","beech","beech","spruce"] and grove.actual_2k_surface_texture_groups=={"leaf_groups":{"beech":2,"spruce":1},"bark_groups":{"beech":1,"spruce":2},"actual_all_bound":true},"actual exact complete 37114-triangle six-surface source groups")''','''  check(grove.triangles==37114 and grove.surface_count==6 and grove.trees==5 and grove.species==["beech","beech","beech","beech","spruce"] and grove.actual_2k_surface_texture_groups=={"leaf_groups":{"beech":2,"spruce":1},"bark_groups":{"beech":1,"spruce":2},"actual_all_bound":true},"actual exact complete 37114-triangle six-surface source groups")
  check(not grove.source_color_grade_alpha_preserved and grove.actual_top_source_alpha_preserved and grove.actual_tiny_mip_coverage_derivative_bound and grove.actual_native_grove_aabb.size()==6 and grove.actual_native_fitted_source_height>=1.5 and grove.actual_native_fitted_source_height<=3.3 and grove.actual_native_grove_variant_rotation_key>=0 and grove.actual_native_grove_variant_rotation_key<=3 and grove.actual_native_projected_height_logical_px>=38.,"actual current derived grove with real bounded geometry/rotation/projection evidence")''')
rep(' ids.sort();check(ids==[1,4],"actual current two own groves 1/4")',''' ids.sort();check(ids==[1,4],"actual current two own groves 1/4")
 if not check(env.authored_forest_profile=="vc-r114-native-tiny-mip-coverage-derivative-private/1","actual exact private derivative profile, no normal public admission"):finish();return
 # Directly confirm leaf and bark roles on actual current mounted mesh surfaces,
 # not just claimed counts. Material objects use the helper's real source textures.
 var leaf_ids:Dictionary={};var actual_surface_rows:Array=[]
 for stock_id:int in ids:
  var installed:Dictionary=environment.installed[stock_id]
  var mesh:Mesh=installed.mesh
  for slot:int in mesh.get_surface_count():
   var mat:=mesh.surface_get_material(slot) as StandardMaterial3D
   var role:="";var band:=""
   if mat!=null:
    for species_name:String in ["beech","spruce"]:
     if mat.albedo_texture==environment.leaf_textures.get(species_name):role=species_name;band="leaf"
     if mat.albedo_texture==environment.bark_textures.get(species_name):role=species_name;band="bark"
   if not check(not role.is_empty() and not band.is_empty(),"actual mounted authored surface texture role identity"):finish();return
   if band=="leaf":
    if not check(mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and absf(mat.alpha_scissor_threshold-.36)<.0001,"actual unchanged authored leaf scissor cutoff"):finish();return
    leaf_ids[role]=str(mat.albedo_texture.get_instance_id())
   else:check(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"actual unchanged opaque bark role")
   actual_surface_rows.append({"stock":stock_id,"slot":slot,"role":role,"band":band,"actual_texture_object":str(mat.albedo_texture.get_instance_id()),"actual_pixels":[mat.albedo_texture.get_width(),mat.albedo_texture.get_height()]})
 e["actual_current_surface_source_texture_roles"]=actual_surface_rows
 var exact_sources:=_verify_exact_derivative_sources(environment,env.forest_tiny_mip_coverage_derivative)
 e["actual_exact_source_derivative_recomputation"]=exact_sources
 if not check(exact_sources.size()==2 and leaf_ids.size()==2,"actual both derivative source-role objects independently verified"):finish();return
 for role:String in leaf_ids:
  check(leaf_ids[role]==exact_sources[role].actual_bound_leaf_texture_object,"actual current mounted texture identity matches exact derivative helper object "+role)''')
rep(' check(operations.get("species_spruce",0)==1 and operations.get("species_beech",0)==1,"actual both source imports one stage each")',''' check(operations.get("spruce_leaf:coverage_sha",0)==1 and operations.get("beech_leaf:coverage_sha",0)==1 and operations.get("spruce_bark:coverage_sha",0)==0 and operations.get("beech_bark:coverage_sha",0)==0,"actual one derivative SHA stage per leaf, no bark edit")
 check(operations.get("species_spruce",0)==1 and operations.get("species_beech",0)==1,"actual both source imports one stage each")''')
rep(' e["actual_reset_complete"]=failures.is_empty()\n finish()',''' e["actual_reset_complete"]=failures.is_empty()
 var archived_after:=_source_archive_hashes()
 e["actual_archived_leaf_sha_after"]=archived_after
 check(archived_after==archived_before,"actual archived original source files unchanged after derivative and current mount")
 e["actual_camera_logical_reference"]=[v.get_viewport().get_visible_rect().size.x,v.get_viewport().get_visible_rect().size.y]
 e["actual_camera_orthographic_size"]=v.camera.size
 e["actual_gpu_mip_choice_measured"]=false;e["actual_gpu_texture_readback"]=false
 finish()''')
assert not F.exists();F.write_text(s)
q={'schema':'vc-r116-external-native-tiny-mip-coverage-proof-source/1','base_r113_passed_fixture_sha256':sha(BASE),'base_r114_private_source_receipt_sha256':sha(C/'private-source-receipt-final.json'),'actual_offline_source_derivative_audit_sha256':sha(A),'external_fixture_sha256':sha(F),'exact_r115_base_forest_helper_sha256':sha(R/'vc-r115-four-market-web-clothing-private-source/project/frontier_r82_native_environment.gd'),'native_4_6_3_actual_run_required':True,'original_archived_bytes_sha_before_after':True,'original_top_rgba_sha_and_exact_derivative_byte_recomputation':True,'actual_gpu_mip_choice_not_measured':True,'bounded_process_frames':96,'source_only':True,'actual_run':False,'public':False}
(D/'fixture-source-receipt.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(F),sha(D/'fixture-source-receipt.json'))
