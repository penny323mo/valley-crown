"""Offline source-only copy plan; never mutate base, import/export or run Godot."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
BASE=D.parent/'vc-r139-four-stable-command-armored-private-source'
def h(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert h(BASE/'source-receipt.json')=='634eaf40f14b5d3f0b834953377748f0e0859f7e93715318460b0170b5e80dce'
assert h(BASE/'actual-import-receipt.json')=='cf61ebf2d8532a85db02503cea8191cc5a71555db8527141e0026c5acbc00c4c'
assert h(BASE/'actual-source-files.json')=='0c05aa373a1f22ee743bd129c3565944211b3a779ac8ccb22f8c96f476f09097'
assert h(BASE/'actual-native-receipt.json')=='8850b22b7aeafb61a74fb1219eec6348289b027b9c8009280596f67e671fa4cd'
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
assert all(h(D/n)==h(D.parent/'vc-r135-four-web-save-persistence-prep'/n) for n in ['frontier_r118_spacing_records_title.gd','frontier_r121_native_save_observer.gd'])
def new(name,value):
 path=D/name;data=json.dumps(value,indent=2,sort_keys=True)+'\n'
 if path.exists():assert path.read_text()==data
 else:path.write_text(data)
new('expected-pre-import-source-files.json',expected)
new('source-receipt.json',{'schema':'vc-r142-four-save-persistence-source-overlay/1','source_only':True,'actual_runtime':False,'actual_export':False,'actual_web':False,'actual_storage':False,'continue_enabled':False,'base_source_receipt_sha256':h(BASE/'source-receipt.json'),'base_import_receipt_sha256':h(BASE/'actual-import-receipt.json'),'base_actual_native_stable_hud_signal_receipt_sha256':h(BASE/'actual-native-receipt.json'),'prior_save_observer_source_receipt_sha256':h(prior),'prior_r135_rebase_source_receipt_sha256':h(D.parent/'vc-r135-four-web-save-persistence-prep/source-receipt.json'),'identical_r135_records_and_observer_sources':True,'prior_actual_r118_native_save_receipt_sha256':'b8553613314a29b5fd606fa4cecf7221cc09fcabbe9d5b11d3a81f8690bc4190','base_source_count':len(old),'expected_pre_import_source_count':len(expected),'expected_pre_import_source_manifest_sha256':h(D/'expected-pre-import-source-files.json'),'changed_source':changes,'slot_namespace':'valley-crown.realm.session.four-r118-private.v1.','native_slot_model_codec_unchanged':True,'no_new_persistence_api':True,'browser_fixture_source_sha256':h(D/'prove_web_save_reopen_once.py'),'source_only_static_syntax_checks':True,'public':False})
print(h(D/'source-receipt.json'))
