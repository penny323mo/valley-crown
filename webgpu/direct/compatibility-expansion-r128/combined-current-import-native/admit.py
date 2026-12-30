from pathlib import Path
import json,hashlib,sys
S=Path('/workspace/scratch/539b1a9434de');B=S/'vc-r127-four-native-quality-hud-private-source'
D=Path(__file__).parent;O=Path(sys.argv[1]).resolve();P=O/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R=json.loads((D/'source-receipt.json').read_text());M=json.loads((O/'materialization.json').read_text())
assert sha(D/'source-receipt.json')==M['source_recipe_sha256']== '2da1262b14d110c0f2f00fe8d6a3ee973efa896de4087c0133e7311863c489d6'
for n,h in R['actual_base_pins'].items():assert sha(B/n)==h,n
assert sha(O/'proof_r127_current_quality_native_routes.gd')==R['fixture_sha256']
full=json.loads((B/'actual-full-files.json').read_text());imports=json.loads((B/'actual-import-files.json').read_text())
exp=json.loads((D/'expected-private-native-source-files.json').read_text())
assert sha(D/'expected-private-native-source-files.json')==M['expected_private_source_sha256']
base_bad=[n for n,h in full.items() if not (B/'project'/n).is_file() or sha(B/'project'/n)!=h]
actual={str(p.relative_to(P)):sha(p) for p in P.rglob('*') if p.is_file() and not str(p.relative_to(P)).startswith('.godot/')}
source_bad=[n for n,h in exp.items() if actual.get(n)!=h];unexpected_source=sorted(set(actual)-set(exp))
import_bad=[n for n,h in imports.items() if not (P/n).is_file() or sha(P/n)!=h]
log=(O/'native.log').read_text()
prefix='R127_CURRENT_QUALITY_COMBINED_NATIVE_ROUTES '
lines=[l[len(prefix):] for l in log.splitlines() if l.startswith(prefix)]
obs=json.loads(lines[0]) if len(lines)==1 else {}
save_files=[str(p.relative_to(O/'data')) for p in (O/'data').rglob('*') if p.is_file() and ('realm-session' in p.name or 'realm-session' in str(p.parent))]
status=int((O/'native.exit').read_text())
success=status==0 and obs.get('pass') and not base_bad and not source_bad and not unexpected_source and not import_bad and not save_files and not any(x in log for x in ('SCRIPT ERROR','Parse Error'))
result={'schema':'vc-r128-current-R127-combined-native-actual-receipt/1','native_exit':status,'actual_runs':1,'actual_native_log_sha256':sha(O/'native.log'),'actual_materialization_sha256':sha(O/'materialization.json'),'actual_source_recipe_sha256':sha(D/'source-receipt.json'),'actual_current_R127_base_unchanged':not base_bad,'base_changed_paths':base_bad,'source_unchanged':not source_bad and not unexpected_source,'source_changed_paths':source_bad,'unexpected_source_paths':unexpected_source,'imports_unchanged':not import_bad,'import_changed_paths':import_bad,'unexpected_save_files':save_files,'actual':obs,'verdict':'PASS' if success else 'HOLD','native_admission_scope':'private_fixture_only','web_admitted':[4],'four_current_gameplay_retested':False,'physical_touch':False,'browser':False,'public':False,'export_allowed':False}
(O/'actual-native-receipt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(result['verdict'],sha(O/'actual-native-receipt.json'))
if not success:sys.exit(1)
