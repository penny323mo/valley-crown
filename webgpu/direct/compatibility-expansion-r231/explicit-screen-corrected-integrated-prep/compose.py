#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
P228=W/'vc-r228-minimap-indent-corrected-integrated-prep';H=W/'vc-r228-integrated-private-source'
C=W/'vc-r230-keep-logistics-explicit-screen-prep';B=W/'vc-r214-integrated-private-source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
r228=load(P228/'source-receipt.json','38f31112c689c3c7b3e330eab5663b898b56870e1c483a596778c49de6666c8a')
hold=load(H/'actual-import-HOLD-receipt.json','82929137c58895f049778e0e4c09e092b7c603951aa2ab7ccc26303c977b59bf')
r230=load(C/'receipt.json','f8ac9e282f8449867beb372a2e87890827aa27489bcd5dd5d6d1f1c714f6a891')
assert not hold['actual_import_pass'] and hold['original_R214_unchanged'] and hold['prior_R223_hold_preserved']=='5c563ca998256a5e640d8059bcfcc0f9e0a478e4fd466141c21b9a29317ecdf8'
assert sha(H/'actual-import.log')==hold['raw_sha256']==r230['failed_import_log']['sha256']=='98a6667037d992d66bbe3e67a1b713443afc7a5dbac4ecf53b5209dbc510574d'
assert 'Cannot infer the type of "screen"' in (H/'actual-import.log').read_text()
assert r230['check']['exit']==0 and sha(C/'check.log')==r230['check']['raw_sha256'] and (C/'check.exit').read_text().strip()=='0'
assert 'Godot Engine v4.6.3.stable.official.7d41c59c4' in (C/'check.log').read_text() and 'ERROR' not in (C/'check.log').read_text()
row=r230['overlay'];rel=row['path'];prior=r228['changed_source'][rel]
original=W/prior['from'];fixed=C/rel
assert sha(original)==prior['after']==row['before_sha256']==sha(H/'project'/rel)
assert sha(fixed)==row['after_sha256']=='75220b540504ccb43214ebdb665b366f08b27942e647d43b76cf199a027177eb'
a=original.read_text();b=fixed.read_text()
assert a.count(row['old'])==1 and b==a.replace(row['old'],row['new'])
changes=dict(r228['changed_source'])
changes[rel]={'before':prior['before'],'after':sha(fixed),'bytes':fixed.stat().st_size,'from':str(fixed.relative_to(W)),'correction_of_R228_after':prior['after'],'explicit_type_only_line':151}
assert len(changes)==16
pins=dict(r228['source_component_receipt_pins'])
for p in [P228/'source-receipt.json',H/'actual-import-HOLD-receipt.json',C/'receipt.json']:pins[str(p.relative_to(W))]=sha(p)
bi=load(B/'actual-import-receipt.json',r228['base_actual_import_receipt_sha256'])
old=load(B/'actual-full-files.json',r228['base_full_files_sha256'])
old_source=load(B/'actual-source-files.json',r228['base_source_files_sha256'])
old_import=load(B/'actual-import-files.json',r228['base_import_files_sha256'])
for k,v in changes.items():
 assert old.get(k)==v['before'] and sha(W/v['from'])==v['after'] and (W/v['from']).stat().st_size==v['bytes'],k
 if v['before'] is not None:assert sha(B/'project'/k)==v['before']
target=old|{k:v['after'] for k,v in changes.items()}
ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
priorfull=load(P228/'expected-pre-import-full-files.json',r228['expected_pre_import_full_files_sha256'])
assert target==priorfull|{rel:sha(fixed)} and ts==old_source|{k:v['after'] for k,v in changes.items()} and ti==old_import
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
r=dict(r228)
r.update({'schema':'vc-r231-explicit-screen-corrected-source/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'prior_R228_hold_receipt_sha256':sha(H/'actual-import-HOLD-receipt.json'),'prior_R228_raw_import_sha256':hold['raw_sha256'],'actual_R230_corrected_targeted_check_sha256':sha(C/'check.log'),'actual_R230_corrected_targeted_check_exit':0,'actual_new_import':False,'actual_native':False,'actual_browser':False,'actual_export':False,'required_pre_import_direct_check_paths':['frontier_r121_native_match_router.gd','frontier_r46_parallel_fronts_view.gd','frontier_r51_spacing_view.gd'],'exact_only_correction':'R228 exact expected source, one explicit Rect2 type annotation R212 line151; previous R221 five-line indentation fix retained','scope':'Distinct R231 exact R228 correction, all original 16 overlay paths except one explicit type identical, two actual failed imports and diagnostics preserved. Mandatory direct check-only before one actual import; no R219 horse.'})
dump(D/'source-receipt.json',r);print(sha(D/'source-receipt.json'))
