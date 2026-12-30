#!/usr/bin/env python3
"""Compose exact independent source ledgers only; no actual import/runtime."""
from pathlib import Path
import hashlib,json,subprocess
D=Path(__file__).resolve().parent; W=D.parent
A=W/'vc-r276-integrated-horse-web-understory-prep'; B=W/'vc-r278-real-fort-watchtower-pair-prep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
a=read(A/'source-receipt.json','47e8377f781aeffdacb444bd5a6e472a61fb3435fd81cfd935c8f56fca0b1c90')
b=read(B/'source-receipt.json','837575121f5ff74dd9ee33ea855992099cfb7577977dddf61e935b7e65452c51')
p=Path(a['base']);k=b['source_change']['path']; c=b['source_change']
assert sha(p/k)==sha(W/'vc-r273-integrated-private-source/project'/k)==c['before']
patch=B/(k+'.patch'); assert sha(patch)==c['patch'] and sha(B/k)==c['after']
assert subprocess.check_output(['patch','--silent','-o','-','-i',str(patch),str(p/k)])==(B/k).read_bytes()
assert subprocess.check_output(['patch','--silent','-R','-o','-','-i',str(patch),str(B/k)])==(p/k).read_bytes()
s=read(A/'expected-source-files.json',a['expected_source_files_sha256']);i=read(A/'expected-import-files.json',a['expected_import_files_sha256']);f=read(A/'expected-pre-import-full-files.json',a['expected_pre_import_full_files_sha256'])
assert s[k]==f[k]==a['unchanged_critical_source_pins'][k]==c['before']
assert b['new_raw_bytes']==b['new_source_assets']==0 and not b['new_uid'] and not b['actual_source_runtime']
assert a['new_immutable_raw']=={} and a['actual_expected_new_source_sidecars']==[] and a['actual_expected_new_import_paths']==[]
assert sha(p/'art/fort/fort.gltf')=='5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e'
assert sha(p/'art/fort/modular_fort_01.bin')==b['source_binary_sha256']
prov=p/'art/REALM-FORT-PROVENANCE.json';credit=read(prov)
for rel,h in [('art/fort/fort.gltf','86eb13112a1465aeea1f887dbe8f85b9'),('art/fort/modular_fort_01.bin','49bfa2a55e65c997840799099ad6ffa5')]:
 assert hashlib.md5((p/rel).read_bytes()).hexdigest()==h
s[k]=f[k]=c['after']
for name,data,outkey in [('expected-source-files',s,'expected_source_files_sha256'),('expected-import-files',i,'expected_import_files_sha256'),('expected-pre-import-full-files',f,'expected_pre_import_full_files_sha256')]:
 out=D/(name+'.json');dump(out,data);a[outkey]=sha(out)
a['changed_source'][k]={'before':c['before'],'after':c['after'],'bytes':(B/k).stat().st_size,'from':str((B/k).relative_to(W)),'exact_forward_inverse_restores_r270':True}
del a['unchanged_critical_source_pins'][k]
for rel in ['art/fort/fort.gltf','art/fort/modular_fort_01.bin','art/REALM-FORT-PROVENANCE.json']:a['unchanged_critical_source_pins'][rel]=sha(p/rel)
for d in (A,B):
 q=d/'source-receipt.json';a['source_component_receipt_pins'][str(q.relative_to(W))]=sha(q)
a.update(schema='vc-r279-integrated-paid-horse-web-safe-understory-round-shoulders-source/1',scope=a['scope']+' R279 adds exact R278 R78 source-only private opt-in round keep shoulders (default off, existing R263 actual-current guard); original Poly Haven donor and no new assets/UID/imports. Combined runtime/raster not proven.',r279_prior_r276_source_receipt_sha256=sha(A/'source-receipt.json'),r279_exact_r278_source_receipt_sha256=sha(B/'source-receipt.json'),r279_r278_patch_sha256=sha(patch),r279_explicit_round_towers_native_flag=b['explicit_private_flag'],r279_requires_actual_current_r263=True,r279_source_round_tower_geometry=b['source_footprint_conservative_cardinal_proofs'],r279_original_donor_license=b['credit'],r279_original_donor_provenance_sha256=sha(prov),r279_local_gltf_md5_differs_from_original_provenance=True,r279_original_geometry_bin_md5_matches_provenance=True,r279_actual_round_towers_runtime=False,r279_actual_round_towers_raster=False)
dump(D/'source-receipt.json',a)
print('R279_SOURCE_ONLY',sha(D/'source-receipt.json'),len(s),len(i),len(f))
