from pathlib import Path
import hashlib,json
R=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).parent;P=R/'vc-r113-four-hd-staged-forest-private-source/project';N='frontier_r82_native_environment.gd';F=P/N;O=D/'private-overlay-final'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(F)=='705f7242127e76aa016c523a8056a3375a3c0b673b063122c722a238dba418b8'
A=D/'actual-derivative-audit.json';assert sha(A)=='bdcb833c7773cb87d317ab0b7a35f57c3864388fa78f68134d7ceb748cc59b9f';q=json.loads(A.read_text());pins={}
for role,p in q['actual_offline_derivative_hashes'].items():pins[role]={'source_sha':p['source_raw_sha256'],'derived_sha':p['derived_raw_sha256'],'changes':[[x['raw_byte_offset'],x['prior_alpha_byte'],x['new_alpha_byte']] for x in p['alpha_byte_changes']]}
s=F.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,a[:100];s=s.replace(a,b,1)
rep('''const FOREST_QUALITY_HOLD="r107_official_2k_mapped_lush_woodland_private_pending_real_raster"
const FOREST_PROFILE="vc-r107-native-official-2k-lush-woodland/1"''','''const FOREST_QUALITY_HOLD="r114_six_source_supported_tiny_mip_alpha_threshold_correction_private_pending_matched_real_raster_and_pan"
const FOREST_PROFILE="vc-r114-native-tiny-mip-coverage-derivative-private/1"
# Optional private candidate ONLY. Preserve genuine official source archive,
# top and all >=16 mips, all RGB; six lower nonzero alpha bytes corrected
# to existing .36 threshold using exact top coverage support. Never public
# until actual matched raster/interaction admission; no blanket alpha gain.
const R114_COVERAGE_PILOT=true
const R114_COVERAGE_PINS:Dictionary='''+json.dumps(pins,separators=(',',':'),sort_keys=True))
rep('var forest_job_generation:int=0','''var forest_job_generation:int=0
var forest_coverage_verified:Dictionary={}''')
rep('forest_work_trace.clear();forest_grove_job.clear();forest_failed_variants.clear();forest_job_generation=0','forest_work_trace.clear();forest_grove_job.clear();forest_failed_variants.clear();forest_job_generation=0;forest_coverage_verified.clear()')
rep('forest_load_compressed.clear();forest_load_raw.clear();species.clear();leaf_textures.clear();bark_textures.clear();bark_materials.clear();beech_shade=null','forest_load_compressed.clear();forest_load_raw.clear();species.clear();leaf_textures.clear();bark_textures.clear();bark_materials.clear();beech_shade=null;forest_coverage_verified.clear()')
rep('''\t\t"raw_sha":
\t\t\tif not _r113_hash_matches(forest_load_raw,pin.raw_sha):return false
\t\t\tforest_load_phase="upload"
\t\t"upload":''','''\t\t"raw_sha":
\t\t\tif not _r113_hash_matches(forest_load_raw,pin.raw_sha):return false
\t\t\tforest_load_phase="coverage_sha" if leaf and R114_COVERAGE_PILOT else "upload"
\t\t"coverage_sha":
\t\t\t# Actual exact source hash verified on previous separate process frame.
\t\t\t# Change only explicitly verified nonzero alpha bytes; no RGB, source
\t\t\t# archive or full-resolution change. Extra derivative SHA is one
\t\t\t# actual staged operation, never double-load or create a new asset.
\t\t\tif not leaf or not R114_COVERAGE_PILOT or not R114_COVERAGE_PINS.has(role):return false
\t\t\tvar cp:Dictionary=R114_COVERAGE_PINS[role]
\t\t\tif cp.source_sha!=pin.raw_sha or forest_load_raw.size()!=pin.raw_bytes:return false
\t\t\tfor change:Array in cp.changes:
\t\t\t\tvar at:int=change[0];var prior:int=change[1];var next:int=change[2]
\t\t\t\tif at<0 or at>=forest_load_raw.size() or posmod(at,4)!=3 or prior<=0 or prior>=92 or next!=92 or forest_load_raw[at]!=prior:return false
\t\t\t\tforest_load_raw[at]=next
\t\t\tif not _r113_hash_matches(forest_load_raw,cp.derived_sha):return false
\t\t\tforest_coverage_verified[role]={"actual_original_raw_sha_verified":cp.source_sha,"actual_derived_raw_sha_verified":cp.derived_sha,"actual_corrected_alpha_bytes":cp.changes.size()}
\t\t\tforest_load_phase="upload"
\t\t"upload":
\t\t\tif leaf and R114_COVERAGE_PILOT and not forest_coverage_verified.has(role):return false''')
rep('# Genuine authored 2048² source, exact original alpha at ALL mips.','# Genuine authored 2048² source; optional private six-byte derived tiny mip correction explicitly verified, top unchanged.')
rep('if forest_load_phase=="ready":return species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2','if forest_load_phase=="ready":return species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2 and (not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2)')
rep('if forest_load_phase=="ready":ok=species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2','if forest_load_phase=="ready":ok=species.size()==2 and beech_shade!=null and leaf_textures.size()==2 and bark_textures.size()==2 and (not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2)')
rep('"source_color_grade_alpha_preserved":true,"actual_2k_surface_texture_groups"','"source_color_grade_alpha_preserved":not R114_COVERAGE_PILOT,"actual_top_source_alpha_preserved":not R114_COVERAGE_PILOT or forest_coverage_verified.size()==2,"actual_tiny_mip_coverage_derivative_bound":R114_COVERAGE_PILOT and forest_coverage_verified.size()==2,"actual_2k_surface_texture_groups"')
rep('''\t\t\t\trows.append({"id":id,"triangles":GROVE_TRIANGLES''','''\t\t\t\tvar bounds:AABB=r.mesh.get_aabb()
\t\t\t\tvar prior_mesh:Mesh=r.prior_photo
\t\t\t\tvar base:Vector3=v.where(pile.pos)
\t\t\t\tvar actual_projected_height:float=v.camera.unproject_position(base).distance_to(v.camera.unproject_position(base+Vector3.UP*bounds.end.y))
\t\t\t\trows.append({"id":id,"actual_native_grove_aabb":[bounds.position.x,bounds.position.y,bounds.position.z,bounds.size.x,bounds.size.y,bounds.size.z],"actual_native_fitted_source_height":floorf(minf(prior_mesh.get_aabb().end.y,3.35)*10.)/10.,"actual_native_grove_variant_rotation_key":posmod(hash(pile.pos),4),"actual_native_projected_height_logical_px":actual_projected_height,"triangles":GROVE_TRIANGLES''')
rep('"forest_quality_hold":FOREST_QUALITY_HOLD','"forest_tiny_mip_coverage_derivative":{"schema":"vc-r114-tiny-mip-coverage-private/1","private_pilot_configured":R114_COVERAGE_PILOT,"actual_verified_leaf_raw_sha_pairs":forest_coverage_verified.duplicate(true),"actual_current_complete_derivative_groves_bound":R114_COVERAGE_PILOT and forest_coverage_verified.size()==2 and not rows.is_empty() and rows.all(func(x):return x.actual_2k_surface_texture_groups.actual_all_bound),"original_archive_unchanged":true,"claimed_all_original_mip_alpha_preserved":not R114_COVERAGE_PILOT,"actual_gpu_selected_mip_measured":false,"actual_raster_qualified":false},"forest_quality_hold":FOREST_QUALITY_HOLD')
assert not O.exists();O.mkdir();(O/N).write_text(s)
q={'schema':'vc-r114-private-tiny-mip-coverage-source-variant/1','base_r113_helper_sha256':sha(F),'actual_derivative_audit_sha256':sha(A),'projection_estimate_sha256':sha(D/'projected-footprint-audit.json'),'new_private_helper_sha256':sha(O/N),'source_asset_files_added_or_changed':0,'exact_original_raw_sha_first_then_six_explicit_subthreshold_nonzero_alpha_byte_changes_then_derivative_sha':True,'source_top_and_ge16_mips_unchanged':True,'new_private_forest_profile':'vc-r114-native-tiny-mip-coverage-derivative-private/1','two_extra_actual_staged_coverage_sha_operations_expected':True,'actual_engine_runtime_or_raster':False,'public':False}
(D/'private-source-receipt-final.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(D/'private-source-receipt-final.json'),sha(O/N))
