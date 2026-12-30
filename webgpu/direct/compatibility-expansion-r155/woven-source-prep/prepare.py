from pathlib import Path
import json,hashlib
B=Path('../vc-r143-four-chainmail-ridge-private-source')
R153=Path('../vc-r153-work-cues-woodland-ore-integrated-prep')
R145=Path('../vc-r145-prep/armored-woven-material')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def emit(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');return sha(p)
r=js(R145/'overlay-receipt.json')
assert sha(R145/'overlay-receipt.json')=='b0635ffd58940746202dd60fbac3a711cedbc157e231726a5f34e0e7627af601'
r153=js(R153/'receipt.json')
patch={v['path']:v for v in r['exact_files']}
assert set(patch).isdisjoint(r153['changed_source'])
base_source=js(B/'actual-source-files.json');base_import=js(B/'actual-import-files.json');base_full=js(B/'actual-full-files.json')
for k,row in patch.items():
 assert sha(R145/'overlay'/k)==row['sha256']
 assert base_source.get(k)==row['base_sha256'] and base_full.get(k)==row['base_sha256']
 if row['base_sha256'] is not None:assert sha(B/'project'/k)==row['base_sha256']
for name,src,full,im in [
 ('r143-woven-only',base_source,base_full,base_import),
 ('r153-plus-woven',js(R153/'expected-source-files.json'),js(R153/'expected-pre-import-full-files.json'),js(R153/'expected-import-files.json'))]:
 folder=Path(name);folder.mkdir(exist_ok=True)
 for k,row in patch.items():assert src.get(k)==row['base_sha256'] and full.get(k)==row['base_sha256']
 assert im==base_import
 nsrc={**src,**{k:row['sha256'] for k,row in patch.items()}}
 nfull={**full,**{k:row['sha256'] for k,row in patch.items()}}
 receipt={
 'schema':'vc-r155-source-only-ledger/1','candidate':name,'base_actual_source_files_sha256':sha(B/'actual-source-files.json'),'base_actual_import_files_sha256':sha(B/'actual-import-files.json'),'base_actual_full_files_sha256':sha(B/'actual-full-files.json'),'base_actual_native_chainmail_log_sha256':sha(B/'actual-native-chainmail.log'),'base_actual_chainmail_exit':(B/'actual-native-chainmail.exit').read_text().strip(),
 'r145_receipt_sha256':sha(R145/'overlay-receipt.json'),'overlay_pointer':str(R145.resolve()/'overlay'),'r153_receipt_sha256':sha(R153/'receipt.json') if name.startswith('r153') else None,'r153_overlay_pointer':str(R153.resolve()/'overlay') if name.startswith('r153') else None,
 'changed_files':patch,'disjoint_r153_source':True,'source_count_pre_import':len(nsrc),'full_count_pre_import':len(nfull),'import_count_pre_import':len(im),
 'allowed_new_post_import_source_uid_sidecars':['frontier_r145_armored_woven.gd.uid','frontier_r145_armored_woven_detail.gdshader.uid']+(['frontier_r147_native_paid_work_cues.gd.uid'] if name.startswith('r153') else []),
 'expected_source_files_sha256':emit(folder/'expected-source-files.json',nsrc),'expected_import_files_sha256':emit(folder/'expected-import-files.json',im),'expected_pre_import_full_files_sha256':emit(folder/'expected-pre-import-full-files.json',nfull),
 'actual_source_materialized':False,'actual_import':False,'actual_runtime':False,'actual_raster':False,
 'source_check':'Use exact same source/import/full inventory convention as R143 and R153. Apply only named files to independent copy, no proof fixture inside project. Godot import may create only the declared UID sidecars plus ephemeral editor/cache state; original 788 imported artifacts unchanged. Verify before native test.'}
 # exact pin structure from already qualified narrow fixture.
 old=Path('../vc-r143-prep/combined-armored-ridge/proof_r143_native_chainmail_current.gd').read_text()
 def rep(a,b):
  global old
  assert old.count(a)==1,(a,old.count(a));old=old.replace(a,b)
 for k in ['frontier_r51_spacing_view.gd','frontier_r130_native_armored_spear.gd','frontier_r133_armored_leather.gd','frontier_r140_armored_chainmail.gd']:
  previous=base_source[k]
  if previous!=nsrc[k]:rep(previous,nsrc[k])
 addkeys=['frontier_r145_armored_woven.gd','frontier_r145_armored_woven_detail.gdshader']+[k for k in patch if k.startswith('art/native-r145-woven/')]
 rep('const PINS={','const PINS={\n'+''.join(f' "{k}":"{nsrc[k]}",\n' for k in addkeys).rstrip('\n'))
 # ensure candidate-specific concurrent source pinned only when present
 if name.startswith('r153'):
  rep('const MAIL_SHA=', 'const R153_PINS={'+','.join(f'"{k}":"{nsrc[k]}"' for k in r153['changed_source'] if k!='frontier_r51_spacing_view.gd')+'}\nconst MAIL_SHA=')
  rep(' for arg:String in ', ' for file:String in R153_PINS:\n  if not check(FileAccess.get_sha256("res://"+file)==R153_PINS[file],"exact R153 concurrent source "+file):finish();return\n for arg:String in ')
 rep('const EXACT_UV2_SCALE=1.912365775','''const EXACT_UV2_SCALE=1.912365775
const WOVEN_UV2_SCALE=3.7108023167
const WOVEN_SHA={"color":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","normal":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","rough":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f"}
const LEATHER_SHA={"color":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","normal":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","rough":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83"}''')
 rep('"--r140-armored-chainmail-pilot"]:', '"--r140-armored-chainmail-pilot","--r145-armored-woven-pilot"]:')
 rep('range(12):','range(16):')
 rep('or not current.native_chainmail_semantic_source.error.is_empty():break','or not current.native_chainmail_semantic_source.error.is_empty() or not current.native_woven_semantic_source.error.is_empty():break')
 rep(' var mesh:=body.mesh as ArrayMesh', ''' var woven:Dictionary=current.native_woven_semantic_source
 if not check(woven.actual_current_bound and woven.actual_source_woven_leg_triangles==454 and woven.actual_2k_detail_pixels==[2048,2048,2048] and woven.original_atlas_pixels==512 and woven.actual_original_dye_pattern_skin_retained and not woven.full_body_hd_claim,"actual exact current woven role: "+str(woven.error)):finish();return
 var mesh:=body.mesh as ArrayMesh''')
 rep('mesh.get_surface_count()==4 and tris(mesh,0)==1928','mesh.get_surface_count()==5 and tris(mesh,0)==1474')
 rep('tris(mesh,3)==672 and tris(hands.mesh,0)==736','tris(mesh,3)==672 and tris(mesh,4)==454 and tris(hands.mesh,0)==736')
 rep('mesh==cp.actual_mesh and mesh==lp.exact_chainmail_downstream','mesh==cp.exact_woven_downstream and mesh==lp.exact_woven_downstream and cp.actual_mesh==lp.exact_chainmail_downstream')
 rep(' var prev:Array=lp.actual_mesh.surface_get_arrays(2);var now:Array=mesh.surface_get_arrays(2)', ''' var wp=pilot.r145_woven
 var wm:=mesh.surface_get_material(4) as ShaderMaterial
 if not check(wm!=null and wm==wp.actual_material and mesh==wp.actual_mesh and wp.prior_mesh==cp.actual_mesh and wm.shader.code.sha256_text()==PINS["frontier_r145_armored_woven_detail.gdshader"] and wm.get_shader_parameter("original_color")==lp.base_material.albedo_texture and wm.get_shader_parameter("original_normal")==lp.base_material.normal_texture and wm.get_shader_parameter("original_mr")==lp.base_material.roughness_texture,"actual current woven shader, 512 original atlas objects and exact prior four-role mesh"):finish();return
 for key:String in WOVEN_SHA:
  var tex:Texture2D=wp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(WOVEN_SHA[key]) and wm.get_shader_parameter("woven_"+key)==tex,"actual original 2K woven map object "+key):finish();return
 for key:String in LEATHER_SHA:
  var tex:Texture2D=lp.textures.get(key)
  if not check(tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(LEATHER_SHA[key]) and lp.actual_material.get_shader_parameter("leather_"+key)==tex,"actual prior original 2K leather map object "+key):finish();return
 for slot:int in [1,2,3]:
  var prev_slot:Array=cp.actual_mesh.surface_get_arrays(slot);var next_slot:Array=mesh.surface_get_arrays(slot)
  if not check(cp.actual_mesh.surface_get_material(slot)==mesh.surface_get_material(slot) and lp._skin_array_same(prev_slot,next_slot,slot) and cp._same_uv2(prev_slot,next_slot),"actual unchanged prior role material/skin/topology/UV "+str(slot)):finish();return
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
 var prev:Array=lp.actual_mesh.surface_get_arrays(2);var now:Array=mesh.surface_get_arrays(2)''')
 rep('evidence["actual_current_native_surface_counts"]=[tris(mesh,0),tris(mesh,1),tris(mesh,2),tris(mesh,3)]','evidence["actual_current_native_surface_counts"]=[tris(mesh,0),tris(mesh,1),tris(mesh,2),tris(mesh,3),tris(mesh,4)]')
 old=old.replace('R143_NATIVE_CURRENT_CHAINMAIL_PROOF','R155_NATIVE_CURRENT_FIVE_ROLE_PROOF').replace('R143_CHAINMAIL_ORIGINAL','R155_WOVEN_ORIGINAL').replace('R143_CHAINMAIL_CURRENT','R155_WOVEN_CURRENT').replace('vc-r143-native-current-chainmail/1','vc-r155-native-current-five-role/1').replace('exact R143 source','exact R155 source')
 fixture=folder/'proof_r155_native_five_role_current.gd';fixture.write_text(old)
 receipt['fixture_sha256']=sha(fixture)
 receipt['fixture_command']='godot --headless --path <independent-imported-product-project> --script '+str(fixture.resolve())+' -- --r130-armored-spear-pilot --r133-armored-leather-pilot --r140-armored-chainmail-pilot --r145-armored-woven-pilot'
 receipt['success_marker']='R155_NATIVE_CURRENT_FIVE_ROLE_PROOF'
 print(name,emit(folder/'receipt.json',receipt),len(nsrc),len(im),len(nfull),receipt['fixture_sha256'])
