#!/usr/bin/env python3
"""Exact R269 actual broken Web source baseline; single R272 understory substitution."""
from pathlib import Path
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r269-integrated-private-source';P=B/'project';R272=W/'vc-r272-web-understory-safe-presentation-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,(str(p),sha(p),h);return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
I='453cc88b3f6085fe01353dc061d193b75ddd885a4d9d650ee56dfea5054b17ad';S='88c6399a3b85aeffb3b2cab577f619f5c83cd52971fc1392c4f76025d17e81f3'
bi=load(B/'actual-import-receipt.json',I);sr=load(B/'source-receipt.json',S)
assert bi['source_receipt_sha256']==S and bi['actual_import_exit']==0 and not bi['changed_imports']
assert sr['actual_materialization'] and sr['candidate_overlay_receipt_sha256']==bi['candidate_overlay_receipt_sha256']
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(source)==2618 and len(imports)==804 and len(old)==3511 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
priorp=W/'vc-r269-integrated-original-masonry-prep/source-receipt.json';prior=load(priorp,bi['candidate_overlay_receipt_sha256'])
p272=R272/'source-receipt.json';r272=load(p272,'2d39a4dd748920e8d9dc029e9f20ea8433ef7a4d09366670cae2331474a941d8')
pdiag=W/'vc-r271-native-world-aabb-diagnostic/receipt.json';diag=load(pdiag,'04d76f7aea28be1b4d9501e57b39e734f4ba8f7de3a71c92f7f0466df7a36188')
pweb=W/'vc-r271-native-original-masonry-browser-proof/receipt.json';web=load(pweb,'5277fc55b28aa841cc0d3346f1bfee68aaaf7132214ddaadb2c67967f7924c73')
k='frontier_r178_native_meadow_understory.gd';row=r272['source_changes'][k];after=R272/k;patch=R272/(k+'.patch')
assert sha(P/k)==source[k]==row['before'] and sha(after)==row['after'] and sha(patch)==row['patch']
assert subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(P/k)],check=True,capture_output=True).stdout==after.read_bytes()
assert subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(after)],check=True,capture_output=True).stdout==(P/k).read_bytes()
target=old|{k:row['after']};ts=source|{k:row['after']};ti=imports
assert len(old)==len(target) and len(source)==len(ts)
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
guard={name:h for name,h in prior['unchanged_critical_source_pins'].items() if name!=k}
for name in prior['changed_source']:guard[name]=source[name]
assert all(sha(P/name)==h for name,h in guard.items())
receipt={**{name:prior[name] for name in prior if name.endswith('_flags') or name in ('optional_flags_default_off','private_web_admitted','original_public_web_admitted','r263_source_triangle_scope')},'schema':'vc-r273-r269-web-safe-understory-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':I,'base_source_receipt_sha256':S,'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':{str(p.relative_to(W)):sha(p) for p in (priorp,p272,pdiag,pweb)},'changed_source':{k:{'before':row['before'],'after':row['after'],'bytes':after.stat().st_size,'from':str(after.relative_to(W)),'exact_forward_inverse_restores_r269':True}},'unchanged_critical_source_pins':guard,'new_immutable_raw':{},'actual_expected_new_source_sidecars':[],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r272_native_proof_flag':r272['native_proof_flag'],'web_safe_path_default':True,'actual_raster_fix_proven':False,'scope':'R269 exact source baseline underlying broken R271 Web proof, only R178 decorative Web mesh pool substitution. No R270 horse or six route changes. Native default old path unchanged except explicit R272 private proof flag. Native grove CPU diagnosis ruled out malformed/near-plane giant CPU geometry but GPU cause unknown. Raster reproduction necessary; no actual run or screenshot claimed.'}
dump(D/'source-receipt.json',receipt)
print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
