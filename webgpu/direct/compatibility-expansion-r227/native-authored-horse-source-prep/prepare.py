#!/usr/bin/env python3
"""Source recipe only. Never import, materialize a project, or modify the base."""
from pathlib import Path
import hashlib,json,struct,io
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent;B=W/'vc-r223-integrated-private-source';P=B/'project';Q=W/'vc-r219-prep/native-mounted-art'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(p,pin):assert sha(p)==pin,p;return json.loads(p.read_text())
r=load(Q/'receipt.json','e29fa09c119f7df2038bbf15714603b5395a77db8f578f963ed3ab29e52f9315')
base=load(W/'vc-r223-private-integrated-native-prep/source-receipt.json','c50d910f65ef2e56242e9d94b662207977061b16fcc08cb052323c8fa24ebfa3')
actual=B/'actual-import-receipt.json'
# An invalid or unadmitted R223 actual is not described as clean; use deterministic expected R223 preimport ledger only.
ledger=load(W/'vc-r223-private-integrated-native-prep/expected-source-files.json',base['expected_source_files_sha256'])
imports=load(W/'vc-r223-private-integrated-native-prep/expected-import-files.json',base['expected_import_files_sha256'])
full=load(W/'vc-r223-private-integrated-native-prep/expected-pre-import-full-files.json',base['expected_pre_import_full_files_sha256'])
assert not actual.exists(), 'actual R223 now exists: forward with separate exact receipt, not this provisional recipe'
for rel,pin in r['actual_native_current_source_pins'].items():assert ledger[rel]==pin==sha(P/rel)
delta={}
def add(rel,src,before):
 assert ledger.get(rel)==before
 delta[rel]={'from':str(src.relative_to(W)),'before':before,'after':sha(src),'bytes':src.stat().st_size}
for rel,hooks in [('frontier_r51_spacing_view.gd',load(Q/'view-hooks.json',r['view_hooks_sha256'])['hooks']),('export_presets.cfg',[load(Q/'preset-hooks.json',r['preset_hooks_sha256'])])]:
 p=P/rel;assert sha(p)==ledger[rel]
 before=p.read_text();s=before
 for row in hooks:
  assert s.count(row['anchor'])==1
  s=s.replace(row['anchor'],row['replacement'],1)
 back=s
 for row in reversed(hooks):
  assert back.count(row['replacement'])==1
  back=back.replace(row['replacement'],row['anchor'],1)
 assert back==before
 out=D/'overlay'/rel;out.write_text(s)
 add(rel,out,ledger[rel])
for row in r['overlay_files']:
 rel=row['path'];src=Q/'overlay'/rel
 assert sha(src)==row['sha256'] and src.stat().st_size==row['bytes']
 add(rel,src,None)
core='art/native-r219-mounted/original-author-horse-lod1.glb';asset=Q/'overlay'/core;b=asset.read_bytes()
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);bs=28+n
audit=load(Q/'source-motion-audit.json',r['source_motion_audit_sha256'])
analog='art/frontier_donor/man-at-arms.glb';p=P/analog;bb=p.read_bytes();nn=struct.unpack_from('<I',bb,12)[0];gg=json.loads(bb[20:20+nn]);ab=28+nn
def pathcache(rel,ext):return '.godot/imported/'+Path(rel).name+'-'+hashlib.md5(('res://'+rel).encode()).hexdigest()+ext
def entry(doc,buff,base,i):
 v=doc['bufferViews'][i['bufferView']];start=base+v.get('byteOffset',0);return buff[start:start+v['byteLength']]
a=[]
for i in gg['images']:
 raw=entry(gg,bb,ab,i);rel=str(Path(analog).with_name(Path(analog).stem+'_'+i['name']+'.png'))
 assert (P/rel).read_bytes()==raw
 paths=[rel,rel+'.import',pathcache(rel,'.ctex'),pathcache(rel,'.md5')]
 assert all((P/x).exists() for x in paths)
 a.append({'embedded_image_name':i['name'],'raw_exact_embedded':True,'raw_sha256':h(raw),'observed_generated':[{ 'path':x,'sha256':sha(P/x)} for x in paths]})
rows=[]
for i in g['images']:
 raw=entry(g,b,bs,i);im=Image.open(io.BytesIO(raw));im.load();assert im.size==(2048,2048) and im.format=='PNG'
 ar=next(x for x in audit['textures'] if x['name']==i['name']);assert h(raw)==ar['sha256']
 rel=str(Path(core).with_name(Path(core).stem+'_'+i['name']+'.png'))
 rows.append({'embedded_name':i['name'],'encoded_bytes':len(raw),'encoded_sha256':h(raw),'decoded_mode':im.mode,'decoded_pixel_sha256':h(im.tobytes()),'decoded_dimensions':list(im.size),'decoded_extrema':im.getextrema(),'anticipated_extracted_path':rel,'anticipated_texture_import_sidecar':rel+'.import','anticipated_ctex':pathcache(rel,'.ctex'),'anticipated_md5':pathcache(rel,'.md5')})
src=ledger|{k:v['after'] for k,v in delta.items()};tot=full|{k:v['after'] for k,v in delta.items()}
dump(D/'expected-provisional-source-files.json',src);dump(D/'expected-provisional-full-files.json',tot)
dump(D/'import-closure-plan.json',{'schema':'vc-r227-horse-import-closure-plan/1','reference_actual_preserved_glb':analog,'reference_actual_glb_sidecar_sha256':sha(P/(analog+'.import')),'reference_actual_glb_cache':[{'path':x,'sha256':sha(P/x)} for x in [pathcache(analog,'.scn'),pathcache(analog,'.md5')]],'reference_actual_extracted_images':a,'source_sha256':sha(asset),'source_texture_rows':rows,'anticipated_new_script_uid':'frontier_r219_native_horse_detail.gd.uid','anticipated_glb_sidecar':core+'.import','anticipated_glb_scene':pathcache(core,'.scn'),'anticipated_glb_md5':pathcache(core,'.md5'),'anticipated_only_not_verified':'Godot 4.6.3 extraction filenames and cache naming extrapolated from actual preserved same PNG embedding/import default analog; no exact postimport count or new UID value claimed. Actual importer may add or vary files. Admit only actual enumerated exact expected image identity, all before source/import unchanged, unique UID remaps/resolvable packed scene, actual material objects and rig/native fixture. Report unexpected file paths rather than accepting blind count.'})
out={'schema':'vc-r227-native-horse-source-only-prep/1','base_expected_r223_recipe_sha256':sha(W/'vc-r223-private-integrated-native-prep/source-receipt.json'),'base_expected_preimport_source_sha256':base['expected_source_files_sha256'],'base_expected_preimport_import_sha256':base['expected_import_files_sha256'],'base_expected_preimport_full_sha256':base['expected_pre_import_full_files_sha256'],'base_r223_actual_import_admitted':False,'observed_r223_actual_import_log_sha256':sha(B/'actual-import.log'),'observed_r223_actual_import_log_held':'frontier_r51_spacing_view.gd:1 unresolved parent class despite exit0; require exact clean successor receipt','source_overlay_r219_sha256':sha(Q/'receipt.json'),'changes':delta,'expected_provisional_source_count':len(src),'expected_provisional_source_files_sha256':sha(D/'expected-provisional-source-files.json'),'expected_provisional_full_files_sha256':sha(D/'expected-provisional-full-files.json'),'prior_imports_count_preserved':len(imports),'import_closure_plan_sha256':sha(D/'import-closure-plan.json'),'flags_ordinary_unchanged':base['ordinary_private_launch_flags'],'explicit_private_horse_opt_in':r['private_flag'],'source_import_runtime_raster_public':False,'post_import_count_claim':None}
dump(D/'source-receipt.json',out);print(sha(D/'source-receipt.json'))
