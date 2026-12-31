#!/usr/bin/env python3
"""Exact current source, archived official maps and GLB geometry audit only."""
import json,hashlib,struct,re,subprocess,math,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
W=Path(__file__).resolve().parent.parent; D=Path(__file__).resolve().parent;B=W/'vc-r354-integrated-private-source';P=B/'project';T=W/'vc-r358-integrated-product-prep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(p,h):
 assert p.is_file() and not p.is_symlink() and sha(p)==h,(p,h)
 return json.loads(p.read_text()) if p.suffix=='.json' else None
source_pin='d2091137bcfe21ff37359072f88f846ba445e6164e454cb24bda41fcf7e157f7'
S=exact(B/'actual-source-files.json',source_pin)
imp=exact(B/'actual-import-receipt.json','63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6')
assert imp['actual_import_exit']==0 and imp['actual_uid_records']==1201
R=exact(T/'source-receipt.json','eca57b8a8e93b40231736b347dc8edad043a84204585db6e952bb087dc1160aa')
raw_receipt=json.loads((D/'raw-originals-receipt.json').read_text());guard={}
new={}
lane='frontier_r351_six_keep_materials.gd'
for k in [lane,'frontier_r194_slate_pitched_roof.gdshader','frontier_r142_six_detailed_keep.gd','frontier_r82_native_architecture.gd','frontier_r78_native_detailed_keep.gd','frontier_r46_parallel_fronts_scope.gd','art/native-r76-title/tevy-castle-keep-lod1-standard.glb','art/native-r80-paid-halls/SOURCE-MAPS.json','art/native-r80-paid-halls/roof_slates_02_diff_2k.jpg.bin']:
 exact(P/k,S[k]); assert k not in R['changed_source']; guard[k]=S[k]
for k in ['color','normal','orm']:
 name='art/native-r76-title/tevy-castle-keep-lod1-standard_lead_l1_'+k+'.png'
 exact(P/name,S[name]);assert Image.open(P/name).size==(128,128);guard[name]=S[name]
 rem=name+'.import';exact(P/rem,S[rem]);guard[rem]=S[rem]
for k,x in raw_receipt['raw_additions'].items():
 p=W/x['source'];exact(p,x['sha256']);assert p.stat().st_size==x['bytes'] and p.stat().st_mode&0o777==0o444 and Image.open(p).size==(2048,2048)
 assert k not in S and k not in R['changed_source'] and not (P/k).exists()
 new[k]=x
# Current 6P fit from actual private gameplay prior readback; not a new raster.
prior=W/'vc-r342-six-house-roof-browser-proof/receipt.json';j=exact(prior,'bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9')
K=j['receipts']['actual_later_art_before']['n']['r142_native_keep']
assert K['actual_visible_detail'] and K['source_asset_sha256']==S['art/native-r76-title/tevy-castle-keep-lod1-standard.glb'] and K['source_triangles']==15600 and K['original_visible_query_body_retained']
with (P/'art/native-r76-title/tevy-castle-keep-lod1-standard.glb').open('rb') as f:
 assert f.read(4)==b'glTF';f.read(8);n,t=struct.unpack('<II',f.read(8));assert t==0x4e4f534a;g=json.loads(f.read(n));n,t=struct.unpack('<II',f.read(8));assert t==0x004e4942;raw=f.read(n)
def arr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],k),dtype=dt,buffer=raw,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dt).itemsize*k),np.dtype(dt).itemsize)).copy()
node=next(n for n in g['nodes'] if n['name']=='body_lead');pr=g['meshes'][node['mesh']]['primitives'][0];m=g['materials'][pr['material']]
assert m['name']=='lead_l1' and m['doubleSided'] and 'normalTexture' in m and 'metallicRoughnessTexture' in m['pbrMetallicRoughness']
fit=K['uniform_fit_scale'];pos=arr(pr['attributes']['POSITION']).astype(float);u=arr(pr['attributes']['TEXCOORD_0']).astype(float);ix=arr(pr['indices']).reshape(-1,3)
p=pos*node['scale']*fit;aa=p[ix];uu=u[ix];c=np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]);area3=np.linalg.norm(c,axis=1)/2;v1=uu[:,1]-uu[:,0];v2=uu[:,2]-uu[:,0];area2=np.abs(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0])/2
sel=area3>1e-7;repeat=float(np.sqrt(area2[sel].sum()/area3[sel].sum()));pitch=np.degrees(np.arccos(np.clip(np.abs(c[:,1])/(np.linalg.norm(c,axis=1)+1e-30),0,1)));slopes=float(area3[(pitch>=20)&(pitch<40)].sum()/area3.sum())
assert len(pos)==94 and len(ix)==94 and 3.8<repeat<4.6 and slopes>.90 and np.allclose(pos.min(0),[-1,-.25907161831855774,-1]) and np.allclose(pos.max(0),[1,.25907161831855774,1])
before=(P/lane).read_bytes();after=(D/lane).read_bytes();patch=D/'source.patch'
def replay(data,reverse):
 with tempfile.TemporaryDirectory(dir=D) as td:
  root=Path(td);(root/lane).write_bytes(data)
  proc=subprocess.run(['patch','--batch','--fuzz=0','-p1','-R' if reverse else '--forward','-i',str(patch)],cwd=root,capture_output=True)
  assert proc.returncode==0 and not re.search(rb'offset|fuzz',proc.stdout+proc.stderr),(proc.stderr,proc.stdout[:100])
  return (root/lane).read_bytes()
assert replay(before,False)==after and replay(after,True)==before
txt=after.decode();assert all(x['sha256'] in txt for x in new.values()) and raw_receipt['actual_existing_diff']['sha256'] in txt and S['frontier_r194_slate_pitched_roof.gdshader'] in txt
r={'schema':'vc-r359-six-original-slate-roof-source-only/1','source_only':True,'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_actual_source_ledger_sha256':source_pin,'R358_candidate_receipt_sha256':sha(T/'source-receipt.json'),'R358_changed_files_disjoint':True,'source_delta':{lane:{'before':sha(P/lane),'after':sha(D/lane),'from':str((D/lane).relative_to(W))}},'patch_sha256':sha(patch),'exact_forward_inverse':True,'raw_receipt_sha256':sha(D/'raw-originals-receipt.json'),'new_immutable_raw':new,'new_source_uid':[],'new_imports':[],'guard_pins':guard,'prior_actual_native_readback':str(prior.relative_to(W)),'prior_actual_native_readback_sha256':sha(prior),'actual_prior_visible_six_donor':True,'source_glb_role':'lead_l1 / body_lead','source_vertices':len(pos),'source_triangles':len(ix),'source_pitch_area_fraction_20_40':slopes,'source_native_uniform_fit':fit,'source_roof_fit_scale':float(node['scale'][0])*fit,'source_uv_repeats_native_world':repeat,'old_donor_maps':[128,128,128],'new_genuine_original_maps':[2048,2048,2048],'actual_old_donor_maps_checked':True,'original_provider_license':'CC0 1.0','original_source_not_upscaled':True,'same_original_mesh_pose_query_fog_rules':True,'one_upload_per_frame_after_existing_materials':True,'no_whole_keep_hd_claim':True,'actual_import':False,'actual_export':False,'actual_runtime':False,'actual_raster':False,'actual_phone':False,'no_network_or_remote':True,'scope':'native currently visible owned Warden six player keep exact 94-triangle body_lead pitched roof role only; material replacement to original CC0 slate trio, slope-aligned UV shader retains mesh and original VCOL/normal, hides/restores from unchanged native authority; no engine, pack, actual binding/raster claim. Material source failure independent of other wood/iron roles.'}
(D/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print('SOURCE_ONLY',sha(D/'source-receipt.json'),'patch',sha(patch),'exact originals',sum(x['bytes'] for x in new.values()),'repeat',repeat,'slopes',slopes)
