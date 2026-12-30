"""Offline source-only copy plan; never mutate base, import/export or run Godot."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
BASE=D.parent/'vc-r131-four-coherent-ground-depth-command-private-source'
def h(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert h(BASE/'source-receipt.json')=='48f0cf6293851e7c25e5c0845df347c017eeffb6e16091e448bf7a3b04efead5'
assert h(BASE/'actual-import-receipt.json')=='ba2cd62de85157ad1c8773adc88c18b44c72f573ab88124e27a39eafff727471'
assert h(BASE/'actual-source-files.json')=='84418738366a37fb3c334f2e77c7a59140c75457f54cf37a0d2e2a4a820ac60a'
assert h(BASE/'actual-native-receipt.json')=='b724c6d0dfad3e864c1ef1e1f3ee4a311c855d6639c51052f013f41b100e8092'
prior=D.parent/'vc-r121-four-web-save-proof-prep/source-receipt.json'
raw=json.loads(prior.read_text())
old=json.loads((BASE/'actual-source-files.json').read_text())
changes={}
for n in ['frontier_r51_spacing_view.gd','frontier_r118_spacing_records_title.gd','frontier_r121_native_save_observer.gd']:
 before=old.get(n);after=h(D/n)
 assert before is None or h(BASE/'project'/n)==before
 changes[n]={'before':before,'after':after}
for n in ['frontier_r118_four_manual_slot.gd','frontier_r118_spacing_manual_pause.gd','frontier_r118_four_view_checkpoint.gd','frontier_r118_four_verified_mount.gd','frontier_r106_four_model_checkpoint.gd','frontier_r110_four_native_session.gd']:
 assert old[n]==h(BASE/'project'/n)==raw['input_pins'][n],n
expected={**old,**{k:x['after'] for k,x in changes.items()}}
def new(name,value):
 path=D/name;data=json.dumps(value,indent=2,sort_keys=True)+'\n'
 if path.exists():assert path.read_text()==data
 else:path.write_text(data)
new('expected-pre-import-source-files.json',expected)
new('source-receipt.json',{'schema':'vc-r135-four-save-persistence-source-overlay/1','source_only':True,'actual_runtime':False,'actual_export':False,'actual_web':False,'actual_storage':False,'continue_enabled':False,'base_source_receipt_sha256':h(BASE/'source-receipt.json'),'base_import_receipt_sha256':h(BASE/'actual-import-receipt.json'),'base_actual_native_ground_depth_receipt_sha256':h(BASE/'actual-native-receipt.json'),'prior_save_observer_source_receipt_sha256':h(prior),'prior_actual_r118_native_save_receipt_sha256':'b8553613314a29b5fd606fa4cecf7221cc09fcabbe9d5b11d3a81f8690bc4190','base_source_count':len(old),'expected_pre_import_source_count':len(expected),'expected_pre_import_source_manifest_sha256':h(D/'expected-pre-import-source-files.json'),'changed_source':changes,'slot_namespace':'valley-crown.realm.session.four-r118-private.v1.','native_slot_model_codec_unchanged':True,'no_new_persistence_api':True,'browser_fixture_source_sha256':h(D/'prove_web_save_reopen_once.py'),'source_only_static_syntax_checks':True,'public':False})
print(h(D/'source-receipt.json'))
