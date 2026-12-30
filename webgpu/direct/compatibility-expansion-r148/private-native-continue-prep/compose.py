"""Exact R142 additive three-file overlay; no full project copy/runtime/storage/repo."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;B=D.parent/'vc-r142-four-web-save-persistence-private-source'
def h(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert h(B/'source-receipt.json')=='642e8042673a94f3583c105c5c4372c227c9547da8a51947d06480578c6cb25a'
assert h(B/'actual-import-receipt.json')=='09bef54cf6ee996319ec464cf10c7f6f42eca248825673c9a9a4887fae9db286'
assert h(B/'actual-source-files.json')=='f7ecace938fcc04290979885814b742bd038a89408693860c3ac33f9a114d5da'
assert h(B/'actual-import-files.json')=='3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b'
r=D.parent/'vc-r142-native-save-reopen-browser-proof/receipt.json';assert h(r)=='c315e12565ac39b206375b5d4ab72ad8c4ed11047ae166776d30d81a4e238b06'
proof=json.loads(r.read_text());assert proof['pass'] and proof['actual_browser_run'] and proof['same_origin_reopened'] and not proof['continue_enabled'] and proof['after_reopen']['same_exact_stored_bytes'] and proof['first_save']['model_tick']==proof['after_reopen']['model_tick']==59 and proof['first_save']['view_sha256']==proof['after_reopen']['view_sha256'] and proof['first_save']['stored_sha256']==proof['after_reopen']['stored_sha256']
old=json.loads((B/'actual-source-files.json').read_text());changes={}
for n in ['frontier_r51_spacing_view.gd','frontier_r118_spacing_records_title.gd','frontier_r121_native_save_observer.gd']:
 assert h(B/'project'/n)==old[n]
 changes[n]={'before':old[n],'after':h(D/n),'patch_sha256':h(D/(n+'.patch'))}
for n,pin in {'frontier_r118_four_verified_mount.gd':'64fcaaf2d719ee9c8761a3f6c5f4a42f713750907379126489a285ecea66a3b2','frontier_r118_four_manual_slot.gd':'1e27bdd0a31823a4b7ebf55ac1b5215da696b0bb4e581d7b2ebee9424c9f024c','frontier_r118_four_view_checkpoint.gd':'52de9a67038b14047f5b0ab2e365f563a70d78c49a1a3504a92cfc880a24dff4','frontier_r118_spacing_manual_pause.gd':'1ae64d53bfefebc38734504325b93a7f271402202b06d9034834920b6b399681','frontier_r106_four_model_checkpoint.gd':'2dd064043bfb0bcf4a2623b4012392e9188d47ae4ab189759f4c15dca7bd3ae5','frontier_r110_four_native_session.gd':'d480769bc7d946bc27ebcf082fde950f3beb5b424e5e4e70c3158a35d4a21146','frontier_r123_native_command_trace.gd':'8ffbf1b61e6401a953dc00a0b2bf0f4a8dc0d2a41d0510285b9ea62b9cffae60','frontier_r70_native_battle_hud_layout.gd':'22d4bd1a09d4fab73521bf6500c2028cfe5bb56ab4da47f991735ff74cc7a643'}.items():
 assert old[n]==h(B/'project'/n)==pin,n
expected={**old,**{k:v['after'] for k,v in changes.items()}}
def save(n,d):
 p=D/n;text=json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
 if p.exists():assert p.read_text()==text
 else:p.write_text(text)
save('expected-source-files.json',expected)
save('source-receipt.json',{'schema':'vc-r148-private-native-continue-source-overlay/1','source_only':True,'actual_runtime':False,'actual_parser':False,'actual_web':False,'actual_restore_verified':False,'actual_phone':False,'private':True,'public':False,'default_continue_enabled':False,'explicit_private_continue_arg':'--r148-native-continue-private','base_source_receipt_sha256':h(B/'source-receipt.json'),'base_actual_import_receipt_sha256':h(B/'actual-import-receipt.json'),'base_actual_browser_persistence_receipt_sha256':h(r),'prior_r142_actual_same_origin_persistence_pass':True,'prior_r142_actual_saved_tick':59,'actual_r142_continue_disabled':True,'native_restore_helper_unchanged':True,'native_save_namespace_codec_session_model_unchanged':True,'private_slot_namespace':'valley-crown.realm.session.four-r118-private.v1.','current_native_armor_hud_stable_trace_unchanged':True,'changed_source':changes,'expected_source_count':len(expected),'expected_source_files_sha256':h(D/'expected-source-files.json'),'expected_import_count':788,'expected_import_files_sha256':h(B/'actual-import-files.json'),'no_new_uid_or_imports_expected':True,'no_raw_slot_id_digest_or_payload_in_readback':True,'continue_requires_verified_selected_row_and_explicit_click':True,'canonical_live_digest_equality_required':True,'restore_stays_paused_until_real_resume':True,'no_storage_write_on_continue':True})
print(h(D/'source-receipt.json'))
