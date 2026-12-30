from pathlib import Path
import json,hashlib,re
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
R=Path('../vc-r156-five-role-fixture-prep/proof_r156_native_five_role_current.gd')
s=R.read_text(); ledger=json.loads(Path('expected-source-files.json').read_text()); receipt=json.loads(Path('receipt.json').read_text())
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
# All existing exact source pin names now taken from final actual R169 + overlays.
pins=dict(re.findall(r'"([^"\n]+\.(?:gd|gdshader|bin|json|glb|md))":"([0-9a-f]{64})"',s))
for k,v in pins.items():
 assert k in ledger,k
 if ledger[k]!=v:rep('"'+k+'":"'+v+'"','"'+k+'":"'+ledger[k]+'"')
new=[k for k in receipt['changed_source'] if k.startswith('art/native-r170-helmet/') or k in ['frontier_r170_native_helmet.gd','frontier_r170_helmet_detail.gdshader','frontier_r171_native_satellite_berry.gd']]
rep('const PINS={','const PINS={\n'+''.join(f' "{k}":"{ledger[k]}",\n' for k in new).rstrip('\n'))
rep('const EXACT_UV2_SCALE=1.912365775','''const EXACT_UV2_SCALE=1.912365775
const HELMET_SHA={"color":"60a0d63db9c2c3b47ff304d4c25e08de60081fce72357df33e89b5933d99350c","normal":"9a5dcecbac6d8ff8d8f2e7f1d4f4f2d9698b75d6d2ecce22f1fcaed7df449bf7","rough":"d6f63e5522620485f83763c900d0ebe3600fa35f52e66650c8f1d75d55122138","metal":"cf972a463225331ad37419d873e5077bf0c5a9978eebd98f2bed2aacd5ee3bc4"}
const HELMET_RAW="res://art/native-r170-helmet/helmet-role-uv2-tangent.bin"
const HELMET_ROLE_SHA="6283cdaebb110ae18988cad3551bda62c342f830ab9e9288f886bd0b7d67a4c5"''')
rep('"--r145-armored-woven-pilot"]:', '"--r145-armored-woven-pilot","--r170-armored-helmet-pilot"]:')
rep('range(16):','range(21):')
rep('or not current.native_woven_semantic_source.error.is_empty():break','or not current.native_woven_semantic_source.error.is_empty() or not current.native_helmet_semantic_source.error.is_empty():break')
rep(' var mesh:=body.mesh as ArrayMesh',''' var helmet:Dictionary=current.native_helmet_semantic_source
 if not check(helmet.actual_current_bound and helmet.actual_role_triangles==1840 and helmet.actual_2k_original_color_normal_rough_metal_pixels==[2048,2048,2048,2048] and helmet.actual_current_prior_four_other_role_materials_direct_identity and helmet.actual_original_uv0_unchanged and not helmet.full_body_hd_claim,"actual current genuine iron role: "+str(helmet.error)):finish();return
 var mesh:=body.mesh as ArrayMesh''')
rep('mesh.get_surface_count()==5 and tris(mesh,0)==1474 and tris(mesh,1)==2384','mesh.get_surface_count()==6 and tris(mesh,0)==1474 and tris(mesh,1)==544')
rep('tris(mesh,4)==454 and tris(hands.mesh,0)==736','tris(mesh,4)==454 and tris(mesh,5)==1840 and tris(hands.mesh,0)==736')
rep(' var cp=pilot.r140_chainmail;var lp=pilot.r133_leather',' var cp=pilot.r140_chainmail;var lp=pilot.r133_leather;var hp=pilot.r170_helmet')
rep('mesh==cp.exact_woven_downstream and mesh==lp.exact_woven_downstream','hp.prior_mesh==cp.exact_woven_downstream and hp.prior_mesh==lp.exact_woven_downstream')
rep('mesh==wp.actual_mesh and wp.prior_mesh==cp.actual_mesh','hp.prior_mesh==wp.actual_mesh and wp.prior_mesh==cp.actual_mesh')
rep(' for slot:int in [1,2,3]:',' for slot:int in [2,3]:')
rep(' var pa:Array=cp.actual_mesh.surface_get_arrays(0)',''' # Exact actual sixth role and original current previous five material objects.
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
 var pa:Array=cp.actual_mesh.surface_get_arrays(0)''')
rep('evidence["actual_current_native_surface_counts"]=[tris(mesh,0),tris(mesh,1),tris(mesh,2),tris(mesh,3),tris(mesh,4)]','evidence["actual_current_native_surface_counts"]=[tris(mesh,0),tris(mesh,1),tris(mesh,2),tris(mesh,3),tris(mesh,4),tris(mesh,5)]')
s=s.replace('R156_NATIVE_CURRENT_FIVE_ROLE_PROOF','R175_NATIVE_CURRENT_SIX_ROLE_PROOF').replace('R156_WOVEN_ORIGINAL','R175_HELMET_ORIGINAL').replace('R156_WOVEN_CURRENT','R175_HELMET_CURRENT').replace('vc-r156-native-current-five-role/1','vc-r175-native-current-six-role/1').replace('exact R156 source','exact R175 source').replace('exact R156 concurrent source','exact R175 concurrent source')
fix=Path('proof_r175_native_six_role_current.gd');fix.write_text(s)
pins=dict(re.findall(r'"([^"\n]+\.(?:gd|gdshader|bin|json|glb|md))":"([0-9a-f]{64})"',s))
assert all(ledger[k]==v for k,v in pins.items())
receipt['fixture_sha256']=sha(fix);receipt['actual_fixture_pins']=len(pins);receipt['fixture_success_marker']='R175_NATIVE_CURRENT_SIX_ROLE_PROOF';receipt['fixture_flags']=['--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r170-armored-helmet-pilot'];receipt['fixture_scope']='Same seed1 actual existing own spear8, 21 bounded natural probe intervals and one original actual query/rig/reset, 13 actual 2K maps and six actual surface counts, no battle orders, no save/berry/ridge/production repeats. Exact source-native binding only, no actual raster.'
Path('receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('fixture',sha(fix),'receipt',sha(Path('receipt.json')),'pins',len(pins))
