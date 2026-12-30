#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
P223=W/'vc-r223-private-integrated-native-prep'
H=W/'vc-r223-integrated-private-source'
C=W/'vc-r226-minimap-parse-correction-prep'
R214=W/'vc-r214-integrated-private-source'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
r223=load(P223/'source-receipt.json','c50d910f65ef2e56242e9d94b662207977061b16fcc08cb052323c8fa24ebfa3')
hold=load(H/'actual-import-HOLD-receipt.json','5c563ca998256a5e640d8059bcfcc0f9e0a478e4fd466141c21b9a29317ecdf8')
assert not hold['actual_import_pass'] and hold['original_R214_unchanged']
assert sha(H/'actual-import.log')==hold['raw_sha256']=='4f4c58ec5d609867b7218b4e27e80e6d0df358d0f120c014a6e299d6c15d3638'
assert sha(H/'actual-minimap-targeted-parse.log')=='f548e37d93023e28795f19d1c2bcfdf7fdc051dc1d8a109f4e43333697939c36'
assert (H/'actual-minimap-targeted-parse.exit').read_text().strip()=='1'
assert 'Used space character for indentation instead of tab' in (H/'actual-minimap-targeted-parse.log').read_text()
assert sha(C/'original-check.log')==sha(H/'actual-minimap-targeted-parse.log') and (C/'original-check.exit').read_text().strip()=='1'
assert sha(C/'corrected-check.log')=='a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da' and (C/'corrected-check.exit').read_text().strip()=='0'
assert 'Godot Engine v4.6.3.stable.official.7d41c59c4' in (C/'corrected-check.log').read_text()
assert 'ERROR' not in (C/'corrected-check.log').read_text()
rel='frontier_team_minimap.gd';before=r223['changed_source'][rel]
original=W/before['from'];fixed=C/rel
assert sha(original)==before['after']==sha(H/'project'/rel)=='e0dc6b1200a63d8e5fd1da2f474642d7538229a72b2293c1687912ac60c4226b'
assert sha(fixed)=='b8ef2b13e2001d795f6eeab7b1f343d8707e998e5c8658b0ac1f692a6d09613d'
a=original.read_text().splitlines(keepends=True);b=fixed.read_text().splitlines(keepends=True)
assert len(a)==len(b)
lines=[i for i,(x,y) in enumerate(zip(a,b),1) if x!=y]
assert lines==[199,200,201,202,203],lines
for i in lines:
 o,n=a[i-1],b[i-1];ind=len(o)-len(o.lstrip(' '))
 assert ind in (1,2) and n=='\t'*ind+o[ind:]
changes=dict(r223['changed_source'])
changes[rel]={'before':before['before'],'after':sha(fixed),'bytes':fixed.stat().st_size,'from':str(fixed.relative_to(W)),'correction_of_R223_after':before['after'],'only_five_indentation_lines':lines}
assert len(changes)==16
pins=dict(r223['source_component_receipt_pins'])
pins[str((P223/'source-receipt.json').relative_to(W))]=sha(P223/'source-receipt.json')
pins[str((H/'actual-import-HOLD-receipt.json').relative_to(W))]=sha(H/'actual-import-HOLD-receipt.json')
# R56 correction receipt included when exact frozen metadata is present.
r226_path=C/'receipt.json'
r226=load(r226_path,'188543e7537cd247b3198e21f41a211ebee811d22db5d30a38f887443082ce43')
pins[str(r226_path.relative_to(W))]=sha(r226_path)
# END CORRECTION RECEIPT
bi=load(R214/'actual-import-receipt.json',r223['base_actual_import_receipt_sha256'])
old=load(R214/'actual-full-files.json',r223['base_full_files_sha256'])
old_source=load(R214/'actual-source-files.json',r223['base_source_files_sha256'])
old_import=load(R214/'actual-import-files.json',r223['base_import_files_sha256'])
for k,row in changes.items():
 assert old.get(k)==row['before'] and sha(W/row['from'])==row['after'] and (W/row['from']).stat().st_size==row['bytes'],k
 if row['before'] is not None:assert sha(R214/'project'/k)==row['before']
target=old|{k:v['after'] for k,v in changes.items()}
ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
prior=load(P223/'expected-pre-import-full-files.json',r223['expected_pre_import_full_files_sha256'])
assert target==prior|{rel:sha(fixed)} and ti==old_import
assert ts==old_source|{k:v['after'] for k,v in changes.items()}
for name,ledger in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{name}-files.json',ledger)
r=dict(r223)
r.update({'schema':'vc-r228-five-line-minimap-indent-corrected-source/1','changed_source':changes,'source_component_receipt_pins':pins,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'prior_R223_hold_receipt_sha256':sha(H/'actual-import-HOLD-receipt.json'),'prior_R223_raw_import_sha256':hold['raw_sha256'],'actual_targeted_parser_fail_sha256':sha(H/'actual-minimap-targeted-parse.log'),'actual_corrected_targeted_parser_pass_sha256':sha(C/'corrected-check.log'),'actual_corrected_targeted_parser_exit':0,'actual_new_import':False,'actual_native':False,'actual_browser':False,'actual_export':False,'exact_only_correction':'five leading indentation lines in existing R221 minimap read-only receipt, content/semantics unchanged','scope':'Distinct R228 exact R223 correction, all original 16 overlay paths except five-line tab indentation identical, new actual full import required. R219 remains separate.'})
dump(D/'source-receipt.json',r);print(sha(D/'source-receipt.json'))
