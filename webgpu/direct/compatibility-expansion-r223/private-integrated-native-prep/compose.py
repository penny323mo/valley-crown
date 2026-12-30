#!/usr/bin/env python3
"""Source-only next coherent batch. No project copy, import, export, or remote."""
from pathlib import Path
import hashlib,json,difflib,importlib.util
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r214-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='cdd21ca22b9761ffb5c901fa7e27b838a8bcdbade00423b80d964d08d4f92600'
bi=load(B/'actual-import-receipt.json',base_pin)
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256']
old=load(B/'actual-full-files.json',bi['full_files_sha256'])
source=load(B/'actual-source-files.json',bi['source_files_sha256'])
imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert {k:v for k,v in old.items() if not k.startswith('.godot/')}==source
assert {k:v for k,v in old.items() if k.startswith('.godot/imported/')}==imports
changes={};pins={};raw={}
def carry(path,h):
 pins[str(path.relative_to(W))]=h
 return load(path,h)
def add(rel,src,before,after):
 assert rel not in changes and old.get(rel)==before and sha(src)==after,rel
 if before is not None:assert sha(P/rel)==before,rel
 changes[rel]={'before':before,'after':after,'bytes':src.stat().st_size,'from':str(src.relative_to(W))}
def addrows(rows,default=None):
 for rel,row in rows.items():
  src=W/row['from'] if 'from' in row else default/rel
  if 'bytes' in row:assert src.stat().st_size==row['bytes']
  add(rel,src,row['before'],row['after'])
def guards(rows):
 for rel,h in rows.items():assert old.get(rel)==h and sha(P/rel)==h,rel
p217=W/'vc-r217-keep-logistics-ridge-source-prep/source-receipt.json'
r217=carry(p217,'98da633ead5845df3beaa039b26deb2cc6129eef7e61813f4d7ccc826102fcef')
assert r217['base_actual_import_receipt_sha256']==base_pin and r217['actual_new_raw_bytes']==0
for n,h in r217['source_component_receipt_pins'].items():carry(W/n,h)
addrows(r217['changed_source'])
assert load(p217.parent/'expected-source-files.json',r217['expected_source_files_sha256'])==source|{k:v['after'] for k,v in changes.items()}
p218=W/'vc-r218-six-fair-frontier-access-prep/source-receipt.json'
r218=carry(p218,'69f5abe64513d2380255dd1a1694930f5f586323e11f346ea621606d33742055')
assert r218['base_actual_import_receipt_sha256']==base_pin and r218['web_admission_changed']==False and r218['new_web_export_inclusion']==False
carry(p218.parent/'static-audit.json',r218['source_static_audit_sha256'])
carry(W/'vc-r102-fair-six-native-proof/actual-native-receipt.json',r218['prior_actual_r102_native_sha256'])
addrows(r218['changed_source'])
# Native-only map variant does not edit shared router, default six manifest,
# or export filter. Old wire identity scope explicitly preserved.
assert 'candidate-layout-balanced-r102.json' not in changes and 'export_presets.cfg' not in changes
p221=W/'vc-r221-native-strategic-atlas-readability-prep/receipt.json'
r221=carry(p221,'0db3e8839f61f0e0b10ed41a5658122cfa8f890b528d3e665ed8de0301e1b4d7')
assert r221['base_actual_import_receipt_sha256']==base_pin and r221['actual_input_unchanged'] and r221['actual_producer_unchanged']
guards(r221['guard_pins']);addrows(r221['changed_source'],p221.parent)
# Forward exact earlier R217 view to R220 optional IBL helper and shader.
p220=W/'vc-r220-native-static-sky-ibl-prep/source-receipt.json'
r220=carry(p220,'2ef0091fff55fa1367d41faafb260faa3e8856575f75a70f0d27a65129b60fad')
assert r220['actual_base_import_sha256']==base_pin and r220['default_off'] and r220['no_simultaneous_R210_option']
rel='frontier_r51_spacing_view.gd';prior=changes[rel]
assert prior['after']==r220['R217_forward_source_sha256'] and prior['before']==r220['actual_base_view_sha256']
spec=importlib.util.spec_from_file_location('r220_exact_additive',p220.parent/'compose.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
forward=p220.parent/'r217-forward-view.gd'
assert module.patch((W/prior['from']).read_text())==forward.read_text()
assert module.patch((P/rel).read_text())==(p220.parent/rel).read_text()
assert sha(forward)==r220['R217_forward_overlay_view_sha256']
del changes[rel];add(rel,forward,prior['before'],sha(forward))
changes[rel]['composition']={'R217_after':prior['after'],'R220_exact_forward':sha(forward)}
for rel,h in r220['new_resource_files'].items():add(rel,p220.parent/rel,None,h)
# R221 guard is forwarded only across R217 props/quality/lighting additive
# view changes. Preserve all prior producer/input/map callsite lines exactly.
orig=(P/'frontier_r51_spacing_view.gd').read_text().splitlines()
current=forward.read_text().splitlines()
for token in ['map_pixels','map_panel','minimap','expanded_map','destination_requested','_map_pan','focus_map']:
 assert [x for x in orig if token in x]==[x for x in current if token in x],token
assert set(r221['guard_pins'])&set(changes)=={'frontier_r51_spacing_view.gd'}
# R222 corrected concrete actual native title observer only; exact prior
# attempted R216 HOLD kept as evidence, no route/input authority relaxation.
p222=W/'vc-r222-native-real-title-route-observer-prep/receipt.json'
r222=carry(p222,'df8ff86742dbdb7146d2355b1dcbadc2a8097226386dd5f8b57411794d548a17')
assert r222['actual_base_import_receipt_sha256']==base_pin and r222['no_gameplay_or_route_dispatch_changes'] and r222['readback_schema']=='vc-r222-private-native-duel-route/1'
carry(W/'vc-r216-native-duel-physical-browser-proof/receipt.json',r222['actual_r216_hold_sha256'])
assert r222['exact_source_title_view_sha256']==old['frontier_r51_spacing_view.gd']
guards({'frontier_r122_cinematic_direct_title.gd':r222['exact_concrete_title_script_sha256']})
assert sha(p222.parent/'proof_r222_real_title_native.gd')==r222['fixture_sha256']
for token in ['R118RecordsTitle','r118_title_records','r158_start_selected','title_new=','lab_menu=','title_art.mount']:
 assert [x for x in orig if token in x]==[x for x in current if token in x],token
addrows(r222['source_delta'],p222.parent/'overlay')
router='frontier_r121_native_match_router.gd'
router_before=(P/router).read_text();router_after=(W/changes[router]['from']).read_text()
# Dispatch and sole admission table remain exactly current native.
marker='func _clear_route_observations(expected_count:int):'
assert router_before[:router_before.index(marker)]==router_after[:router_after.index(marker)]
assert 'const WEB_ADMITTED:Dictionary={2:true,4:true}' in router_after
# END R222
# R219 original authored horse is genuinely available but needs its own
# actual GLB embedded texture extraction/UID/import-cache qualification.
# Exclude from this corrected route slice; reserve distinct R227.
p219=W/'vc-r219-prep/native-mounted-art/receipt.json'
h219='e29fa09c119f7df2038bbf15714603b5395a77db8f578f963ed3ab29e52f9315'
r219=load(p219,h219)
assert r219['base_actual_import_receipt_sha256']==base_pin and r219['source_byte_count']==3813704
assert not any('r219' in k for k in changes)
# END R219
target=old|{k:v['after'] for k,v in changes.items()}
ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert ti==imports
side=sorted(k+'.uid' for k,v in changes.items() if v['before'] is None and Path(k).suffix in {'.gd','.gdshader'})
for name,ledger in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{name}-files.json',ledger)
p214=W/'vc-r214-duel-stump-bark-optional-aa-prep/source-receipt.json'
r214=carry(p214,'7cccddcd6954cba25a98eae75a6e909d6b83ad71dbd8c8179f42038a7f7082b4')
flags=r214['ordinary_four_and_private_duel_launch_flags']
assert len(flags)==11 and r214['r210_optional_explicit_private_flag'] not in flags and r220['private_opt_in'] not in flags and r218['native_direct_only_flag'] not in flags
receipt={'schema':'vc-r223-integrated-private-native-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_export':False,'actual_browser':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'new_immutable_raw':raw,'actual_expected_new_source_sidecars':side,'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts)+len(side),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'native_default_admitted':[2,4,6],'private_web_admitted':[2,4],'original_public_web_admitted':[4],'ordinary_private_launch_flags':flags,'private_native_direct_six_variant_flag':r218['native_direct_only_flag'],'optional_four_aa_flag':r214['r210_optional_explicit_private_flag'],'optional_four_ibl_flag':r220['private_opt_in'],'optional_aa_and_ibl_mutually_exclusive':True,'aa_and_ibl_default_off':True,'no_new_web_admission':True,'R219_scope':{'separate_next_cycle':'R227 after actual R223 source','source_receipt_sha256':h219,'raw_source_bytes':3813704,'reason':'exact GLB embedded texture extraction/import cache/UID expectations require separate qualification; no source/art/flag silently included'},'scope':'R217 mature keep logistics/ridges, R218 distinct explicit private native six neutral iron service equality, R221 minimap readability, R220 default-off native sky IBL, and exact R222 corrected private 2P route observer. Existing R214 source preserved; no new public mode or command host.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'))
