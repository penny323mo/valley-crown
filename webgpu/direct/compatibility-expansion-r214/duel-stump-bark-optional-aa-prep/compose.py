#!/usr/bin/env python3
"""Exact source-only R214 overlay on actual R204. Never copies project/imports."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r204-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='a0616314a576d7d46ceb9771904287d5084f08450c3c0f4707f03d4103e1f6ef'
bi=read(B/'actual-import-receipt.json',base_pin)
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256']
old=read(B/'actual-full-files.json',bi['full_files_sha256'])
source=read(B/'actual-source-files.json',bi['source_files_sha256'])
imports=read(B/'actual-import-files.json',bi['import_files_sha256'])
assert source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
p211=W/'vc-r211-authentic-stump-bark-verge-integration-prep/source-receipt.json'
h211='1349f9a2fdb1dc156a838d6728fd44fbee411128fcbad4f6d1382f17c5e23932'
r211=read(p211,h211)
assert r211['base_actual_import_receipt_sha256']==base_pin and r211['base_source_files_sha256']==bi['source_files_sha256']
changes=dict(r211['changed_source'])
raw=dict(r211['new_immutable_raw'])
pins=dict(r211['source_component_receipt_pins']);pins[str(p211.relative_to(W))]=h211
for rel,h in pins.items():read(W/rel,h)
for rel,row in changes.items():
 assert old.get(rel)==row['before'] and sha(W/row['from'])==row['after'] and (W/row['from']).stat().st_size==row['bytes'],rel
 if row['before'] is not None:assert sha(P/rel)==row['before']
assert read(p211.parent/'expected-source-files.json',r211['expected_source_files_sha256'])==source|{k:v['after'] for k,v in changes.items()}
assert read(p211.parent/'expected-import-files.json',r211['expected_import_files_sha256'])==imports
assert read(p211.parent/'expected-pre-import-full-files.json',r211['expected_pre_import_full_files_sha256'])==old|{k:v['after'] for k,v in changes.items()}
# R209 dedicated route source remains immutable as fallback.
p209=W/'vc-r209-private-duel-web-route-prep/source-receipt.json'
h209='97fe0ba9f7735b28c4821aef6472d85344effa070b715535c68824d2f3bebd3d'
r209=read(p209,h209);pins[str(p209.relative_to(W))]=h209
assert r209['base_actual_import_receipt_sha256']==base_pin and r209['private_web_admitted']==[2,4] and r209['base_web_admitted']==[4] and r209['new_runtime_flags']==[]
for rel,h in r209['prior_actual_receipt_pins'].items():read(W/rel,h)
for rel,h in r209['unchanged_critical_paths'].items():assert old[rel]==h and sha(P/rel)==h,rel
assert set(r209['changed_source'])=={'frontier_r121_native_match_router.gd'}
def add(rel,src,row):
 assert rel not in changes and old.get(rel)==row['before'] and sha(P/rel)==row['before'] and sha(src)==row['after'],rel
 changes[rel]={'before':row['before'],'after':row['after'],'bytes':src.stat().st_size,'from':str(src.relative_to(W))}
for rel,row in r209['changed_source'].items():add(rel,p209.parent/'overlay'/rel,row)
# R210 optional AA source: current R204 exact view, quality block only.
p210=W/'vc-r210-native-bounded-msaa2-prep/source-receipt.json'
h210='943071c3008b98e7e1a3201a7a6b01989531c1f793d453698565fc9617ec9243'
r210=read(p210,h210);pins[str(p210.relative_to(W))]=h210
assert r210['actual_base_import_sha256']==base_pin and r210['default_off'] and r210['same_original_R202_SSAA_no_combine'] and r210['changed_source_paths']==['frontier_r51_spacing_view.gd']
rel='frontier_r51_spacing_view.gd'
old_view=(P/rel).read_text();new_view=(p210.parent/rel).read_text()
# Complete title/lifecycle/route/command/world/render suffix exact,
# R210 only modifies quality block. All R209 inline title APIs preserved.
marker='func _ready():'
assert old_view.count(marker)==new_view.count(marker)==1 and old_view[old_view.index(marker):]==new_view[new_view.index(marker):]
add(rel,p210.parent/rel,{'before':r210['base_view_sha256'],'after':r210['new_view_sha256']})
# R211 export filter forwarded from R209 old guard only for exact R205
# licensed provenance inclusion, no changed resource/route exclusions.
cfg='export_presets.cfg'
original=(P/cfg).read_text()
after=(W/changes[cfg]['from']).read_text()
anchor='art/native-r96-forest/*.bin,art/native-r96-forest/*.json,'
assert original.count(anchor)==1 and after==original.replace(anchor,anchor+'art/native-r205-woodlot/*.json,',1)
assert len(changes)==14
# Existing R209 guarded 4P/shared route scripts otherwise exact.
forwarded=set(r209['unchanged_critical_paths'])&set(changes)
assert forwarded=={cfg,rel}
target=old|{k:v['after'] for k,v in changes.items()}
ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert ti==imports and len(ts)==r211['expected_pre_import_source_count'] and len(target)==r211['expected_pre_import_full_count']
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
# Exact original R204 source flags, no automatic R210 request.
p204=W/'vc-r204-integrated-2k-woodland-strategy-prep/source-receipt.json'
r204=read(p204,'b761cc826de6e0f6af47324d0c24c81948fa67a09b9d18e45e627370cb84fe26')
pins[str(p204.relative_to(W))]=sha(p204)
flags=r204['private_existing_and_new_flags']
assert len(flags)==11 and r210['private_opt_in'] not in flags
result=dict(r211)
result.update({'schema':'vc-r214-source-only-duel-authentic-art-optional-aa-integration/1','actual_new_import':False,'actual_native':False,'actual_export':False,'actual_browser':False,'public':False,'changed_source':changes,'source_component_receipt_pins':pins,'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'native_admitted':[2,4,6],'original_public_web_admitted':[4],'private_web_admitted':[2,4],'private_default_four':True,'r209_dedicated_fallback_receipt_sha256':h209,'r209_dedicated_fallback_unchanged':True,'ordinary_four_and_private_duel_launch_flags':flags,'r210_optional_explicit_private_flag':r210['private_opt_in'],'r210_default_off':True,'r210_scope':'exact native 4P only; optional separate genuine GPU witness; no 2P AA admission, no automatic flag, no simultaneous SSAA','r210_separate_observation_witness':{'path':'vc-r210-native-bounded-msaa2-prep/webgl-msaa2-actual-target-witness.js','sha256':'16760bf9ed587947e4adc1a594217eb384a0d587ceaf36a10afc6167f3357186'},'scope':'R211 actual authored art/provenance + exact R209 distinct private native 2P route + R210 optional native 4P 2x edge AA source; default current R204 11 flags, no public admission or new runtime proof; R209 fallback remains separate. No new model, save, native authority or Web command host.'})
assert sha(W/result['r210_separate_observation_witness']['path'])==result['r210_separate_observation_witness']['sha256']
dump(D/'source-receipt.json',result);print(sha(D/'source-receipt.json'))
