import hashlib,json,pathlib
import numpy as np
from PIL import Image
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r143-four-chainmail-ridge-private-source')
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
assert sha(P/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
F=P/'project/frontier_r122_native_ore_detail.gd'; assert sha(F)=='ae241f66f64a929548243dc00436614cfcf14d920ecdd23b3985e237f8e5bcdf'
A=P/'project/art/native-r122-ore'
R=P.parent/'vc-r139-native-opening-paid-barracks-browser-proof'
assert sha(R/'receipt.json')=='dc999b38d25b74419ca4bb48a1296a36b8eef15f20b64866880e9fb4a4dbae4e'
assert sha(R/'actual-r139-opening-native-battlefield-960x540.png')=='3ee7d1032dfa77c08685dc30de06ff237c4e3ebb109d5c96d5bf96eedc2391a9'
s=F.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('const MAX_ACTIVE=2','''const MAX_ACTIVE=2
# Genuine Poly Haven weathered rock, not an iron ore specimen scan.
# Mineral-reading cool charcoal finish, preserve the exact photo streaks.
const R151_MATERIAL_PROFILE="vc-r151-native-weathered-mineral-rock-private/1"
const R151_ROCK_TINT=Color(.73,.90,1.16)
const R151_NORMAL_STRENGTH=1.0
const R151_ROCK_SPECULAR=.38
const R151_AO_DIRECT_AFFECT=.35''')
sub('''	m.normal_enabled=true;m.normal_scale=.70;m.ao_enabled=true
	m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED''','''	m.normal_enabled=true;m.normal_scale=R151_NORMAL_STRENGTH;m.ao_enabled=true
	# Source normal is matched to the original scan and UV, not synthetic
	# displacement. Authored AO crevices affect a modest fraction of the
	# existing key light as well as ambient, without adding a shadow caster.
	m.ao_light_affect=R151_AO_DIRECT_AFFECT
	m.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED''')
sub('''	m.metallic_specular=.24;m.albedo_color=Color(.91,.97,1.04)''','''	m.metallic_specular=R151_ROCK_SPECULAR;m.albedo_color=R151_ROCK_TINT
	m.shading_mode=BaseMaterial3D.SHADING_MODE_PER_PIXEL''')
sub('''"actual_arm_pixels":source_material.ao_texture.get_width(),"source_pins"''','''"actual_arm_pixels":source_material.ao_texture.get_width(),"actual_r151_material_properties":{"profile":R151_MATERIAL_PROFILE,"actually_bound":source_material.albedo_color.is_equal_approx(R151_ROCK_TINT) and is_equal_approx(source_material.normal_scale,R151_NORMAL_STRENGTH) and is_equal_approx(source_material.metallic_specular,R151_ROCK_SPECULAR) and is_equal_approx(source_material.ao_light_affect,R151_AO_DIRECT_AFFECT) and source_material.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL and is_zero_approx(source_material.metallic),"actual_tint":[source_material.albedo_color.r,source_material.albedo_color.g,source_material.albedo_color.b],"actual_normal_strength":source_material.normal_scale,"actual_ao_direct_affect":source_material.ao_light_affect,"actual_specular":source_material.metallic_specular,"actual_metallic":source_material.metallic,"actual_shading_mode":int(source_material.shading_mode),"actual_source_roughness_multiplier":source_material.roughness,"actual_raster_verified":false},"source_pins"''')
out=O/F.name;out.write_text(s)
maps={}
for f in A.glob('*.jpg.bin'):
 im=np.asarray(Image.open(f).convert('RGB'))
 maps[f.name]={'sha256':sha(f),'size':[int(im.shape[1]),int(im.shape[0])],'rgb_percentiles':np.percentile(im.reshape(-1,3),[10,25,50,75,90],axis=0).tolist()}
# Actual source diffuse byte sample only; illustrative channel multiplication
# is not the engine's color-space/light calculation and never a raster.
median=maps['boulder_01_diff_2k.jpg.bin']['rgb_percentiles'][2]
data={'schema':'vc-r151-native-source-material-evidence/1','source_rgb_percentile_order':[10,25,50,75,90],'actual_original_maps':maps,'actual_source_diffuse_median_rgb':median,'illustrative_source_median_times_old_tint':[round(m*t,2) for m,t in zip(median,[.91,.97,1.04])],'illustrative_source_median_times_candidate_tint':[round(m*t,2) for m,t in zip(median,[.73,.90,1.16])],'illustrative_only_not_linearized_godot_raster':True,'actual_previous_opening_png_sha256':sha(R/'actual-r139-opening-native-battlefield-960x540.png'),'actual_previous_opening_receipt_sha256':sha(R/'receipt.json'),'actual_previous_ore_visual_logical_rect':[167.769470214844,256.922088623047,51.0791320800781,59.3063049316406]}
(O/'source-material-evidence.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r151-native-ore-source-overlay/1','status':'source only; actual R139 prior raster and source map audit, candidate no runtime or raster','base_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'replace':{'path':F.name,'base_sha256':sha(F),'candidate_sha256':sha(out)},'source_evidence_sha256':sha(O/'source-material-evidence.json'),'source_credits_sha256':sha(A/'SOURCE-CREDITS.md'),'source_receipt_sha256':sha(A/'SOURCE-RECEIPT.json'),'route_evidence':{'scope_sha256':sha(P/'project/frontier_r51_spacing_scope.gd'),'geometry_sha256':sha(P/'project/frontier_v15_civic_crossroads_geometry.gd'),'current_route':'plain exact four-seat; river profile is separate, no active river shown in actual R139 opening; no water claim or edit'},'scope':'same original authored photogrammetry geometry 2040tri, exact 2K diffuse + matched1K normal and ARM, same UV/texture objects, original 9-cell whole-mask current visibility/query/pose and cap2 unchanged; only StandardMaterial3D finish; no new asset, light, shaders, draw, mask, geometry, query or gameplay change; not an iron mineral chemistry scan','quality_gate':'before-after real opening ore crop at same native camera/stock tick/hud-clear actual readback; preserve original texture pixels; source-only candidate not public admission'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(out),sha(O/'source-overlay-receipt.json'))
