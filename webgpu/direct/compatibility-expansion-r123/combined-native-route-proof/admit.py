from pathlib import Path
import json,hashlib,sys
S=Path('/workspace/scratch/539b1a9434de')
BASE=S/'vc-r120-four-fixed-worker-native-scope-private-source'
O=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((O/'materialization.json').read_text());base=json.loads((BASE/'actual-full-files.json').read_text())
base_unchanged=all(sha(BASE/'project'/n)==h for n,h in base.items())
source_unchanged=all(sha(O/'project'/n)==h for n,h in m['actual_source_files'].items() if not n.startswith('.godot/') or n in m['immutable_hardlinks'])
log=(O/'native.log').read_text()
lines=[l[len('R123_COMBINED_NATIVE_ROUTES '):] for l in log.splitlines() if l.startswith('R123_COMBINED_NATIVE_ROUTES ')]
actual=json.loads(lines[0]) if len(lines)==1 else {}
save_files=[str(p.relative_to(O/'data')) for p in (O/'data').rglob('*') if p.is_file() and ('realm-session' in p.name or 'realm-session' in str(p.parent))]
status=int((O/'native.exit').read_text())
result={'schema':'vc-r123-combined-native-actual-receipt/1','native_exit':status,'actual_runs':1,'actual_native_log_sha256':sha(O/'native.log'),'materialization_sha256':sha(O/'materialization.json'),'base_unchanged':base_unchanged,'source_unchanged':source_unchanged,'unexpected_save_files':save_files,'actual':actual,'verdict':'PASS' if status==0 and actual.get('pass') and base_unchanged and source_unchanged and not save_files and not any(x in log for x in ('SCRIPT ERROR','Parse Error')) else 'HOLD','public':False,'physical_touch':False,'export_allowed':False}
(O/'actual-native-receipt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(result['verdict'],sha(O/'actual-native-receipt.json'))
if result['verdict']!='PASS':sys.exit(1)
