from __future__ import annotations
import pathlib,json,hashlib,difflib,subprocess,tempfile
from PIL import Image
import numpy as np
W=pathlib.Path(__file__).resolve().parent
BASE=W.parent/'vc-r336-integrated-private-source'; PROJECT=BASE/'project'
PROOF=W.parent/'vc-r341-six-barracks-training-browser-proof'
PRIOR=W.parent/'vc-r330-six-gameplay-first-browser-proof'
NAME='frontier_r332_six_pine_alpha.gd'
def h(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def exact(p,s):assert h(p)==s,(p,h(p),s)
def dump(n,o):
 p=W/n;p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');return h(p)
R336='09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8'
R330='49d28f20158e4fbaa06db097164301bd0d5709ebce08a0cc8db23f0ccceb8050'
R341='7f3121b7b603f5d8b77aa35525b798e0ccf75494efc3c943a06c5bda134780d6'
SL='642146cee24abb7051ef96c8ec5169010a106e987d551dfc2618b684e4bc49c7';FL='4f9c1db9cb73dd44d0aa82532e2ef3aa611745510c30fe3ab1c014884b0bec3b'
IL='d98e491c274cb36d5252573116f5f383751832594845eb97d543038d19bbdffb';UL='68579b568d0229127a4317ed6c78be75b97a27889f607f2945d3592b9bd04d91'
for n,s in [('actual-import-receipt.json',R336),('actual-source-files.json',SL),('actual-full-files.json',FL),('actual-import-files.json',IL),('actual-uid-path-map-files.json',UL)]:exact(BASE/n,s)
source=json.loads((BASE/'actual-source-files.json').read_text());full=json.loads((BASE/'actual-full-files.json').read_text());imports=json.loads((BASE/'actual-import-files.json').read_text())
assert (len(source),len(full),len(imports))==(2647,3549,810)
PINS={
 NAME:'afbd52eb3b96a9b2ccbb939869615d00eeae6d7f805269b0735ff22cac72e4a8',
 'frontier_recovery_pine_grove.gd':'b404e09f4eb38e59c36c6a8d2240097ff3e71fc73a7a358ea127b5c7d8d9f8d2',
 'frontier_flora.gd':'88f588e7957964f7982998b05626f834ca27f950e6642ec2f87c06200a4963ba',
 'frontier_r93_pine_photo_detail.gd':'af6953fa5cc3a7b0ed80b7124d4970c1baf53187487e9387ac892f0541de5ce8',
 'frontier_r293_six_woodland.gd':'901029efccd655dfcf44bc3e2cdb34a87c6dcfe966284d8fc9c2456814f0f87b',
 'frontier_r46_parallel_fronts_view.gd':'0d6f4dc75dca8086b09797fe6df08b48a09b83ee5040330dd9b09e911506e0c5',
 'art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin':'2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4',
 'art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin':'a597c33c593fff8aa2233e60ff4ac59909c9e18c34ede9165051eb0c9cfb5b11'}
for n,s in PINS.items():
 assert source[n]==full[n]==s;exact(PROJECT/n,s)
assert source[NAME+'.uid']==full[NAME+'.uid'];exact(PROJECT/(NAME+'.uid'),source[NAME+'.uid'])
legacy=(PROJECT/'frontier_recovery_pine_grove.gd').read_text()
flora=(PROJECT/'frontier_flora.gd').read_text()
assert all(x in legacy for x in ['green_finish=flora.needle.duplicate()', 'green_finish.albedo_color=Color.WHITE','green_finish.emission_enabled=true','green_finish.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY','green_finish.emission_texture=green_finish.albedo_texture','green_finish.emission=Color(.72,.82,.62)','green_finish.emission_energy_multiplier=.18'])
assert all(x in flora for x in ['needle=StandardMaterial3D.new()','needle.cull_mode=BaseMaterial3D.CULL_DISABLED','needle.roughness=1.0','needle.metallic_specular=0.0'])
exact(PROOF/'receipt.json',R341);exact(PRIOR/'receipt.json',R330)
CMP='c46cf8b1c1b6c6a42bd8b69b0e2d401b52eda51757eeb2c3799f77a91e18fd25';exact(PROOF/'opening-r330-direct-road-pine-original-pixel-comparison.json',CMP)
cur=json.loads((PROOF/'receipt.json').read_text());prior=json.loads((PRIOR/'receipt.json').read_text());cmp=json.loads((PROOF/'opening-r330-direct-road-pine-original-pixel-comparison.json').read_text())
assert cur['actual_same_R330_opening_ground_projection'] and cur['actual_opening_pine_fallback_bracket_qualified'] and cmp['actual_same_native_ground_projection']
pre=cur['actual_opening_pine_fallback_pre_native'];post=cur['actual_opening_pine_fallback_post_native']
assert pre==post and pre['actual_exact_original_source_verified'] and len(pre['actual_current_fallback_rows'])==2 and not pre['2k_fallback_claim']
def lights(x):
 rows=[]
 def walk(o):
  if isinstance(o,dict):
   if 'r142_native_lighting' in o:rows.append(o['r142_native_lighting'])
   for z in o.values():walk(z)
  elif isinstance(o,list):
   for z in o:walk(z)
 walk(x);return rows
l1,l2=lights(prior),lights(cur);light=l1[0]['actual_live_light']
assert l1[0]['actual_current_light_properties_bound'] and l2[0]['actual_current_light_properties_bound'] and light==l2[0]['actual_live_light']
names=['actual-before-r330-opening-tree-fallback-original-pixels.png','actual-after-current-opening-tree-fallback-original-pixels.png']
files=[PROOF/n for n in names]
hashes=['9a8fffff2583026827e5aa438a482eb256a9d0c0c4a3a8b3befe3521ce3d7ef4','f81c5334cd3d674ddfbdabae64727754a9bc7df6bd648c5939e05973f7ffbada']
for f,s in zip(files,hashes):exact(f,s)
arr=[np.array(Image.open(f).convert('RGB'),dtype=np.int16) for f in files]
assert all(a.shape==(150,150,3) for a in arr)
yy,xx=np.indices(arr[0].shape[:2]);roi=(xx<125)&(yy>=12)&(yy<=145)
mask=[roi&(a[:,:,1]-a[:,:,0]>=12)&(a[:,:,1]-a[:,:,2]>=20) for a in arr]
shared=mask[0]&mask[1]
def stats(a,m):
 q=a[m];return {'count':len(q),'median_rgb':np.median(q,axis=0).tolist(),'green_170_count':int(np.count_nonzero(q[:,1]>=170))}
metrics=dump('actual-opening-pixel-and-light-evidence.json',{
 'schema':'vc-r343-real-openings-diagnostic-only/1','prior_receipt':R330,'current_receipt':R341,'comparison_receipt':CMP,
 'actual_same_native_ground_projection':True,'actual_full_3d_camera_pose_not_measured':True,'separate_runs_ticks':True,
 'actual_source_crop_rows':[{'file':n,'sha256':s} for n,s in zip(names,hashes)],
 'actual_same_live_light_properties':light,
 'actual_current_pine_bracket':pre,
 'diagnostic_selection':'Original crop x<125, 12<=y<=145 (omit most UI/top), G-R>=12 and G-B>=20. Color-only proxy, not exact tree silhouette. Shared means qualifying pixels at same image coordinates in both separate runs, not same foliage texels.',
 'color_proxy_per_image':[stats(a,m) for a,m in zip(arr,mask)],'color_proxy_shared_coordinates':[stats(a,shared) for a in arr],
 'causal_limit':'R332 corrected alpha mip is itself a substantive difference; this does NOT isolate emission effects, tonemapping, actual surface normal/light, or prove removal improves raster. No new render, no material edit to images.',
 'actual_candidate_raster':False})
old=(PROJECT/NAME).read_bytes();text=old.decode();new=text
def replace(a,b):
 global new
 assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b)
replace('const CAP:=2\n','const CAP:=2\nconst R343_LEGACY_FILL_ENERGY:=.18\nconst R343_NON_EMISSIVE_ENERGY:=0.0\n')
replace('var source_verified:=false\n','var source_verified:=false\nvar r343_non_emissive_ready:=false\n')
replace('stage="compressed";error="";compressed.clear();tex=null;material=null;source_verified=false','stage="compressed";error="";compressed.clear();tex=null;material=null;source_verified=false;r343_non_emissive_ready=false')
replace('func step(owner,v)->bool:\n','''# R343 is a one-parameter material correction for the authenticated
# legacy pine-card clone only. The recovered alpha-aware mip already
# restores genuine needle colour; pine is not an emissive surface.
# Keep the known texture-multiplied emission setup (and its texture)
# but zero its radiance multiplier. No hue/texture/geometry/light
# modification. If the old exact fill is not present, retain R332.
func _r343_legacy_fill_exact(m:StandardMaterial3D)->bool:
 return m!=null and m==Pine.green_finish and m.emission_enabled and m.emission_operator==BaseMaterial3D.EMISSION_OP_MULTIPLY and m.emission_texture==m.albedo_texture and m.emission.is_equal_approx(Color(.72,.82,.62)) and is_equal_approx(m.emission_energy_multiplier,R343_LEGACY_FILL_ENERGY) and m.albedo_color.is_equal_approx(Color.WHITE)
func _r343_non_emissive_exact(clone:StandardMaterial3D,original:StandardMaterial3D)->bool:
 if clone==null or clone==original or not _r343_legacy_fill_exact(original):return false
 return clone.albedo_texture==tex and clone.emission_texture==tex and clone.emission_enabled==original.emission_enabled and clone.emission_operator==original.emission_operator and clone.emission.is_equal_approx(original.emission) and is_zero_approx(clone.emission_energy_multiplier) and clone.albedo_color.is_equal_approx(original.albedo_color) and clone.shading_mode==original.shading_mode and clone.transparency==original.transparency and is_equal_approx(clone.alpha_scissor_threshold,original.alpha_scissor_threshold) and clone.cull_mode==original.cull_mode and clone.texture_filter==original.texture_filter and is_equal_approx(clone.roughness,original.roughness) and is_equal_approx(clone.metallic,original.metallic) and is_equal_approx(clone.metallic_specular,original.metallic_specular) and clone.normal_enabled==original.normal_enabled and clone.normal_texture==original.normal_texture and is_equal_approx(clone.normal_scale,original.normal_scale)
func _r343_try_non_emissive(original:StandardMaterial3D)->bool:
 if not _r343_legacy_fill_exact(original) or material==null or material==original:return false
 material.emission_energy_multiplier=R343_NON_EMISSIVE_ENERGY
 if _r343_non_emissive_exact(material,original):return true
 # Failure never forfeits the existing R332 mip correction.
 material.emission_energy_multiplier=original.emission_energy_multiplier
 return false
func step(owner,v)->bool:
''')
replace('''    material=(first.mesh.surface_get_material(1) as StandardMaterial3D).duplicate() as StandardMaterial3D
    ok=material!=null''','''    var original:=first.mesh.surface_get_material(1) as StandardMaterial3D
    material=original.duplicate() as StandardMaterial3D
    ok=material!=null and material!=original''')
replace('''     ok=material.albedo_texture==tex and material.emission_texture==tex and is_equal_approx(material.alpha_scissor_threshold,.19) and material.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
   else:ok=false''','''     ok=material.albedo_texture==tex and material.emission_texture==tex and is_equal_approx(material.alpha_scissor_threshold,.19) and material.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
     if ok:r343_non_emissive_ready=_r343_try_non_emissive(original)
   else:ok=false''')
replace(''' var rows:Array=[]
 if owner._r293_scope(v)''',''' var rows:Array=[]
 var r343_rows:Array=[]
 if owner._r293_scope(v)''')
replace('''    rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_source_crop_dimensions":[836,1708],"actual_derived_mip_levels":11,"actual_existing_alpha_threshold":material.alpha_scissor_threshold})
 return {''','''    rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_source_crop_dimensions":[836,1708],"actual_derived_mip_levels":11,"actual_existing_alpha_threshold":material.alpha_scissor_threshold})
    var original:=n.mesh.surface_get_material(1) as StandardMaterial3D
    if r343_non_emissive_ready and _r343_non_emissive_exact(material,original):
     r343_rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_original_emission_energy":original.emission_energy_multiplier,"actual_clone_emission_energy":material.emission_energy_multiplier,"actual_same_albedo_color_and_shading_properties":true,"actual_same_original_alpha_threshold":material.alpha_scissor_threshold})
 return {''')
replace('''"native_alpha_to_coverage_claim":false,"actual_raster_verified":false}''','''"native_alpha_to_coverage_claim":false,"actual_raster_verified":false,"r343_non_emissive":{"configured_original_energy":R343_LEGACY_FILL_ENERGY,"configured_clone_energy":R343_NON_EMISSIVE_ENERGY,"candidate_ready":r343_non_emissive_ready,"actual_current_rows":r343_rows,"actual_raster_verified":false,"original_shared_material_unchanged":true}}''')
b=new.encode();(W/'project'/NAME).write_bytes(b)
def patch(a,b,out):
 p=W/out;p.write_text(''.join(difflib.unified_diff(a.decode().splitlines(keepends=True),b.decode().splitlines(keepends=True),fromfile='a/'+NAME,tofile='b/'+NAME)))
 with tempfile.TemporaryDirectory(dir=W) as d:
  d=pathlib.Path(d);(d/NAME).write_bytes(a)
  res=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0','-i',str(p)],cwd=d,capture_output=True,text=True)
  assert res.returncode==0,(res.stdout,res.stderr);assert (d/NAME).read_bytes()==b
 return h(p)
forward=patch(old,b,'r343-forward.patch');inverse=patch(b,old,'r343-inverse.patch')
src2=dict(source);full2=dict(full);src2[NAME]=full2[NAME]=sha(b)
assert sum(src2[k]!=source[k] for k in source)==sum(full2[k]!=full[k] for k in full)==1
sh=dump('expected-source-files.json',src2);fh=dump('expected-full-files.json',full2)
assert text.split('func _eligible')[1].split('func step')[0].split('# R343')[0]==new.split('func _eligible')[1].split('# R343')[0]
assert text.split('func _bind')[1].split('func receipt')[0]==new.split('func _bind')[1].split('func receipt')[0]
assert 'material.emission_energy_multiplier=R343_NON_EMISSIVE_ENERGY' in new
assert 'material.emission_energy_multiplier=original.emission_energy_multiplier' in new
assert 'original.emission_energy_multiplier=' not in new
assert 'material.albedo_color=' not in new
assert 'material.shading_mode=' not in new
assert 'set_surface_override_material' in new and 'actual_raster_verified":false' in new
receipt={
 'schema':'vc-r343-exact-six-fallback-non-emissive-source-only/1',
 'base_actual_import_receipt_sha256':R336,'base_actual_source_files_sha256':SL,'base_actual_full_files_sha256':FL,
 'base_actual_import_files_sha256':IL,'base_actual_uid_semantic_map_sha256':UL,'prior_actual_uid_records':1193,
 'actual_prior_R330_receipt_sha256':R330,'actual_R341_genuine_opening_receipt_sha256':R341,
 'actual_R341_direct_original_pixels_receipt_sha256':CMP,'actual_pixel_light_diagnostic_sha256':metrics,'critical_exact_source_pins':PINS,
 'forward_existing_source_changes':{NAME:{'old':sha(old),'new':sha(b)}},
 'inverse_existing_source_changes':{NAME:{'old':sha(b),'new':sha(old)}},
 'expected_preimport_counts':{'source':2647,'imports':810,'full':3549,'new_uid':0},
 'expected_preimport_source_files_sha256':sh,'expected_preimport_full_files_sha256':fh,
 'source_patch_sha256':forward,'inverse_patch_sha256':inverse,'recipe_sha256':h(W/'compose.py'),
 'source_evidence':'R341 genuine 2 R332 current fallback rows bracketed, exact 836x1708 source crop and corrected 11 mip levels at old alpha .19; source clone carries old texture-multiplied colored emission .18 atop genuine alpha-aware source; both R330/R341 current light metadata equal .49 ambient,1.15 directional. Shared green-dominant image-coordinate diagnostic brighter; cannot isolate emission as sole cause.',
 'candidate':'Exact guarded material clone only, old shared Pine.green_finish stays unchanged; keep prior R332 source/raw/mip hashes and all alpha, albedo RGB/tint, existing normal/shading, roughness/metallic/specular, cull/filter and shadow/node rules. Set only clone emissive multiplier .18→0; physically non-emissive pine. If exact old fill/clone properties fail, preserve or restore original R332 fill. Actual bound current row reports original/clone multiplier and preserved shading. No new art, geometry, assets, UV, fog, query or beech changes.',
 'disjoint':'One existing R332 helper source; no R293/R338 authored beech, shared Pine/Flora, R46/R301/R135/R142, or R340/R342 changes. No new UID, save state, or gameplay mutation.',
 'qualification_next':'Actual engine parser/import then one private real R218 opening at same native projection, verify current native 2 fallback rows with actual clone multiplier 0 and same material/mesh/pose/layers/original source and actual original alpha; compare genuine original-pixel crop to actual R341 opening (same previous projection, separate runs/ticks). If dark or no current qualified row, HOLD without claiming visual improvement. Beech remains separate.',
 'actual_materialization':False,'actual_import':False,'actual_runtime':False,'actual_export':False,'actual_browser':False,'actual_candidate_raster':False,'actual_public':False,'source_only':True}
rh=dump('source-receipt.json',receipt)
print(json.dumps({'receipt':rh,'new':sha(b),'forward':forward,'inverse':inverse,'metrics':metrics,'source':sh,'full':fh},indent=2))
