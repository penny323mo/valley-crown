#!/usr/bin/env python3
"""Read-only source/provenance and mesh audit, no runtime, import or raster qualification."""
import hashlib,json,math,re,struct,subprocess,difflib
from pathlib import Path
from PIL import Image,ImageStat
import numpy as np
W=Path(__file__).resolve().parent.parent; D=Path(__file__).resolve().parent; P=W/'vc-r346-integrated-private-source/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def exact(p,d):
 assert p.is_file() and not p.is_symlink() and sha(p)==d,(p,d)
 return json.loads(p.read_text()) if p.suffix=='.json' else None
base_pin='49b4ffb42fe68acd0d6a181e505706df0cedb86d4f630e3d0b73aa68b7be5889';L=exact(P.parent/'actual-source-files.json',base_pin)
import_pin='7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415';exact(P.parent/'actual-import-receipt.json',import_pin)
export_pin='d3b1f9bf1211129a9f4fea45b7b403c327d2d6b0a4c542477fd2378309f4fbed'; E=exact(W/'vc-r346-split-native-only-export/export-receipt.json',export_pin)
assert E['actual_export'] and E['actual_import_receipt_sha256']==import_pin and E['pack_sha256']=='c268a485cd888c894f5e5d6407e3983bcb99c662d66a5d18ee5d1661f5f76e40'
A=E['audit']; B=exact(W/'vc-r342-six-house-roof-browser-proof/receipt.json','bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9')
K=B['receipts']['actual_later_art_before']['n']['r142_native_keep']; assert K['actual_visible_detail'] and K['source_asset_sha256']=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42' and K['source_triangles']==15600 and K['original_visible_query_body_retained']
source='art/native-r76-title/tevy-castle-keep-lod1-standard.glb'; exact(P/source,L[source]);assert L[source]==K['source_asset_sha256']
with (P/source).open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8); n,t=struct.unpack('<II',f.read(8));assert t==0x4e4f534a;G=json.loads(f.read(n));n,t=struct.unpack('<II',f.read(8));assert t==0x004e4942;raw=f.read(n)
assert len(G['meshes'])==8 and len(G['materials'])==6 and G['nodes'][9]['children']==[0,1,2,3,4,5,8] and G['nodes'][8]['children']==[6,7]
def arr(i):
 a=G['accessors'][i];v=G['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];return np.ndarray((a['count'],k),dtype=dt,buffer=raw,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dt).itemsize*k),np.dtype(dt).itemsize)).copy()
roles={}; donor_maps={}; expected_names={2:'body_iron',5:'body_wood',6:'portcullis_iron',7:'portcullis_wood'}; all_roles={}
for i,mesh in enumerate(G['meshes']):
 pr=mesh['primitives'][0];m=G['materials'][pr['material']];r=m['name'];count=G['accessors'][pr['indices']]['count']//3;all_roles[r]=all_roles.get(r,0)+count
 if i not in expected_names:continue
 name=G['nodes'][i]['name'];assert name==expected_names[i] and m['doubleSided'] and 'normalTexture' in m and 'metallicRoughnessTexture' in m['pbrMetallicRoughness']
 p=arr(pr['attributes']['POSITION']).astype(float)*G['nodes'][i]['scale'];u=arr(pr['attributes']['TEXCOORD_0']).astype(float);ix=arr(pr['indices']).reshape(-1,3);assert len(ix)==count
 aa=p[ix];uu=u[ix];area3=np.linalg.norm(np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]),axis=1)/2;v1=uu[:,1]-uu[:,0];v2=uu[:,2]-uu[:,0];area2=np.abs(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0])/2
 assert np.all(area2>1e-10) and np.all(area3>1e-10)
 repeat=float(np.sqrt(area2.sum()/area3.sum())/K['uniform_fit_scale']);scale=.18 if r=='wood_l1' else .28
 roles[name]={'material':r,'triangles':count,'uv_non_degenerate_triangles':count,'source_uv_area':float(area2.sum()),'source_geometry_area':float(area3.sum()),'source_fit_estimated_repeats_per_world_m':repeat,'target_repeats_per_world_m':repeat*scale,'planned_uv_scale':scale,'actual_fit_from_r342_native':K['uniform_fit_scale'],'source_vertex_colors_present':'COLOR_0' in pr['attributes']}
 if r in donor_maps:continue
 donor_maps[r]={}
 for kind in ('color','normal','orm'):
  # GLB's embedded authored texture and actual extracted/imported reference
  # have independently verified dimensions. No assumption of current native
  # texture role binding is promoted beyond existing actual R342 mesh roles.
  rel=f'art/native-r76-title/tevy-castle-keep-lod1-standard_{r}_{kind}.png';exact(P/rel,L[rel]);rim=rel+'.import';exact(P/rim,L[rim]); remap=re.search(r'^path="res://([^\"]+)"$',(P/rim).read_text(),re.M)[1]; pin=A['packed_imports'][remap];exact(P/remap,pin)
  header=(P/remap).open('rb').read(16);assert header[:4]==b'GST2';dim=list(struct.unpack('<II',header[8:16]));
  with Image.open(P/rel) as im: actual=list(im.size);mean=[round(x,5) for x in ImageStat.Stat(im).mean]
  assert dim==actual==([128,128] if r=='wood_l1' else [64,64]);donor_maps[r][kind]={'actual_import_dimensions':dim,'source_image_sha256':L[rel],'packed_import_path':remap,'packed_import_sha256':pin,'source_color_mean':mean}
assert all_roles==K['actual_mesh_roles']=={'dark_l1':1260,'dressed_l1':6702,'iron_l1':84,'lead_l1':94,'stone_l1':7232,'wood_l1':228}
wood_dir='art/native-r80-paid-halls/'; wood_cred=wood_dir+'SOURCE-MAPS.json';wood=exact(P/wood_cred,L[wood_cred]);metal_dir='art/native-r170-helmet/';metal_cred=metal_dir+'source-files.json';metal=exact(P/metal_cred,L[metal_cred]);metal_license=metal_dir+'SOURCE-CREDITS.md';exact(P/metal_license,L[metal_license]);assert 'ambientCG CC0' in (P/metal_license).read_text()
new={};future={}
for r in wood['assets']:
 if r['band']!='timber':continue
 rel=wood_dir+r['native_file'];exact(P/rel,L[rel]);assert L[rel]==r['sha256']==A['raw_native_hd_sources'][rel] and r['license']=='CC0 1.0';
 with Image.open(P/rel) as im:dim=list(im.size);mean=[round(x,5) for x in ImageStat.Stat(im).mean]
 assert dim==r['dimensions'];new['wood_'+r['role']]={'path':rel,'source_dimensions':dim,'sha256':L[rel],'bytes':(P/rel).stat().st_size,'original_source_not_upscaled':not r['derived'],'actual_r346_raw_packed':True,'license':r['license'],'provider_source_url':r['source_url'],'sample_mean':mean}
 if r['derived']:
  src=Path('/tmp/vc-r66-prep/architecture-materials/official-2k')/r['source_url'].split('/')[-1];exact(src,r['officialSha256']);
  with Image.open(src) as im:orig=list(im.size)
  assert orig==[2048,2048]; future_path=wood_dir+src.name+'.bin';assert not (P/future_path).exists() and future_path not in L and future_path not in A['raw_native_hd_sources'];future[r['role']]={'existing_original_cloud_file':str(src),'future_native_path':future_path,'actual_source_dimensions':orig,'sha256':sha(src),'bytes':src.stat().st_size,'actual_r346_packed':False,'same_device_as_workspace':src.stat().st_dev==P.stat().st_dev,'provider_source_url':r['source_url'],'license':r['license']}
for r in metal:
 rel=metal_dir+r['name']+'.bin';exact(P/rel,L[rel]);assert r['sha256']==L[rel]==A['raw_native_hd_sources'][rel] and r['bytes']==(P/rel).stat().st_size
 with Image.open(P/rel) as im:dim=list(im.size);mean=[round(x,5) for x in ImageStat.Stat(im).mean]
 assert dim==r['dimensions']==[2048,2048];new['iron_'+r['name'].removeprefix('Metal053A_2K-JPG_').removesuffix('.jpg').lower()]={'path':rel,'source_dimensions':dim,'sha256':L[rel],'bytes':r['bytes'],'original_source_not_upscaled':True,'actual_r346_raw_packed':True,'license':'ambientCG CC0','publisher_archive_member_crc32':r['crc32'],'sample_mean':mean}
assert len(new)==7 and len(future)==2 and not any(x['same_device_as_workspace'] for x in future.values())
for needle in [r['sha256'] for r in [*new.values(),*future.values()]]:assert needle in (D/'frontier_r351_six_keep_materials.gd').read_text()
assert sha(D/'frontier_r351_six_keep_iron.gdshader') in (D/'frontier_r351_six_keep_materials.gd').read_text()
# Rebase precise nonoverlapping R351 operations onto existing exact R349
# material source; no project copy/import nor changed old resource ledgers.
old='frontier_r142_six_detailed_keep.gd';exact(P/old,L[old]); patch=D/(old+'.patch'); original=(P/old).read_bytes();before349=subprocess.run(['patch','-s','--fuzz=0','-o','-','--',str(P/old),str(W/'vc-r349-integrated-apron-beech-military-stop-prep'/ (old+'.patch'))],check=True,capture_output=True).stdout
R349=exact(W/'vc-r349-integrated-apron-beech-military-stop-prep/source-receipt.json','5979e7a528fc3affbf050f874ccc73e25a67d30ba13795293f549972e60661d3');assert h(before349)==R349['changed_source'][old]['after']
base_target=(D/old).read_bytes();applied=subprocess.run(['patch','-s','--fuzz=0','-o','-','--',str(P/old),str(patch)],check=True,capture_output=True).stdout;assert applied==base_target
# Derive exact atomic edit anchors from SequenceMatcher differences. Only
# R349 growth adds the early court line between existing scope checks and
# frame check, so use individual exact old text replacement lines instead.
rebased=before349.decode(); orig=original.decode(); target=base_target.decode(); changes=[('const R306Caps=preload("res://frontier_r306_six_fort_caps.gd")\n','const R306Caps=preload("res://frontier_r306_six_fort_caps.gd")\nconst R351Materials=preload("res://frontier_r351_six_keep_materials.gd")\nvar r351_materials=R351Materials.new()\n'),('func reset():\n\tr306_caps.reset()','func reset():\n\tr351_materials.reset()\n\tr306_caps.reset()'),('if not _r296_scope(v):r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false','if not _r296_scope(v):r351_materials.restore();r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false'),('if not current_visible_detail(v):r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false','if not current_visible_detail(v):r351_materials.restore();r306_caps.hide();_r296_restore_court();_r296_restore_dressed();return false'),('\treturn _r296_court_tick(v,frame)\n','\tif _r296_court_tick(v,frame):return true\n\t# Existing keep art, paid construction, and native query remain authoritative.\n\tif r351_materials.tick(v,self,frame):r296_frame=frame;return true\n\treturn false\n'),('\tresult["r306_six_authentic_coping_gate"]=r306_caps.receipt(v,self)\n','\tresult["r306_six_authentic_coping_gate"]=r306_caps.receipt(v,self)\n\tresult["r351_native_six_keep_wood_iron"]=r351_materials.receipt(v,self)\n')]
for a,b in changes:
 assert orig.count(a)==rebased.count(a)==1;orig=orig.replace(a,b);rebased=rebased.replace(a,b)
assert orig==target
patch349=''.join(difflib.unified_diff(before349.decode().splitlines(True),rebased.splitlines(True),fromfile='a/'+old,tofile='b/'+old))
(D/'r349-frontier_r142_six_detailed_keep.gd.patch').write_text(patch349)
# Verify exact reversibility of composed text, every untouched R349 byte.
rev=rebased
for a,b in reversed(changes):assert rev.count(b)==1;rev=rev.replace(b,a)
assert rev.encode()==before349
new_files={n:sha(D/n) for n in ['frontier_r351_six_keep_materials.gd','frontier_r351_six_keep_iron.gdshader']};assert all(n not in L and not (P/n).exists() and not (D/(n+'.uid')).exists() for n in new_files)
receipt={'schema':'vc-r351-native-six-keep-source-only/1','source_only':True,'base_actual_import_receipt_sha256':import_pin,'base_actual_source_files_sha256':base_pin,'base_actual_export_receipt_sha256':export_pin,'base_actual_pck_sha256':E['pack_sha256'],'prior_actual_R342_native_current_model_role_counts':all_roles,'prior_actual_R342_source_fit':K['uniform_fit_scale'],'old_packed_donor_textures_without_per_role_live_binding':donor_maps,'exact_authored_roles_and_decoded_uv':roles,'candidate_exact_current_R346_packed_raw_maps':new,'optional_future_unpacked_original_2k_wood_aux':future,'optional_future_binary_bytes':sum(x['bytes'] for x in future.values()),'hardlink_possible':False,'source_changes':{'R346':{'before':h(original),'after':h(base_target),'patch':patch.name,'patch_sha256':sha(patch)},'R349':{'before':h(before349),'after':h(rebased.encode()),'patch':'r349-frontier_r142_six_detailed_keep.gd.patch','patch_sha256':sha(D/'r349-frontier_r142_six_detailed_keep.gd.patch'),'exact_forward_inverse':True}},'new_source_files':new_files,'new_uid_sidecars_pending_actual_Godot_import':list(new_files),'immutable_existing_pack_map_inputs_reused':True,'actual_import':False,'actual_runtime':False,'actual_render_or_screenshot':False,'actual_phone':False,'actual_full_keep_2k':False,'strict_scope':'existing R142 current own 6P visible native Warden keep only, existing query unchanged; four exact roles separate from dressed/stone/lead/dark','planned_bands':{'timber_packed_maps':[2048,1024,1024],'iron_packed_originals':[2048,2048,2048,2048],'metallic_base_remapped':.57,'roughness_calibration_midpoint':.62,'raw_iron_mean_diffuse_calibration_note':'authentic Metal053A color source bright; calibrated linear pigment keeps authored dark forged iron, not mirror polish','wood_aux_original_2k_available_outside_pack':True},'frame_policy':'R142 existing court/caps first; one 2K/1K upload per free frame; exact role guard before any decode; all four overrides atomic; restore on authority loss; no identical failure retries','secret_or_external_io':False,'changes_affect_native_geometry_or_rules':False,'release':False}
print(json.dumps(receipt,sort_keys=True,indent=2,ensure_ascii=False))
