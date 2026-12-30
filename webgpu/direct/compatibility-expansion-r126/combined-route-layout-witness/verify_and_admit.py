from pathlib import Path
import hashlib,json,sys,shutil
assert len(sys.argv)==5
action=sys.argv[1];P=Path(sys.argv[2]).resolve();B=Path(sys.argv[3]).resolve();O=Path(sys.argv[4]).resolve();D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de')
assert P.is_relative_to(S) and B.is_relative_to(S) and O.is_relative_to(S) and O!=P and O!=B and not O.is_relative_to(P) and not O.is_relative_to(B)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'actual-native-receipt.json')=='62ea94a747d146b02b30401624a0e1447883feba380cf2e96b9e1543c060c764'
assert sha(P/'materialization.json')=='0ec1edfcb92522599764be1685e8058308bef08f449a590891b843ea21918228'
assert sha(B/'actual-full-files.json')=='5c4c46c66a186b623577979758796d3e560612364a545cd6603877445f3075f9'
M=json.loads((P/'materialization.json').read_text());base=json.loads((B/'actual-full-files.json').read_text())
def source_check():
 base_bad=[n for n,h in base.items() if not (B/'project'/n).exists() or sha(B/'project'/n)!=h]
 candidate_bad=[n for n,h in M['actual_source_files'].items() if (not n.startswith('.godot/') or n in M['immutable_hardlinks']) and (not (P/'project'/n).exists() or sha(P/'project'/n)!=h)]
 return base_bad,candidate_bad
base_bad,candidate_bad=source_check()
fixture=D/'proof_r126_combined_native_layout_routes.gd'
assert sha(fixture)=='ae52ad039df41579ccd3581e27744c4779caf755f7d450c37fef627520dbea7e'
if action=='prepare':
 assert not O.exists()
 assert not base_bad and not candidate_bad,(base_bad,candidate_bad)
 O.mkdir()
 for d in ['cache','config','data','tmp']:(O/d).mkdir()
 shutil.copyfile(fixture,O/fixture.name)
 pins={'schema':'vc-r126-layout-witness-materialization/1','prior_actual_receipt':sha(P/'actual-native-receipt.json'),'prior_materialization':sha(P/'materialization.json'),'actual_project_source_unchanged':True,'actual_project_reused_no_copy':True,'new_fixture_sha256':sha(O/fixture.name),'prior_fixture_sha256':sha(P/'proof_r123_combined_native_routes.gd'),'base_hash_count':len(base),'actual_source_checked_count':sum(1 for n in M['actual_source_files'] if not n.startswith('.godot/') or n in M['immutable_hardlinks']),'private_admission_only':True,'actual_native_run':False,'public':False}
 (O/'materialization.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
 print('Distinct fixture staged; exact prior isolated project reused without modification.')
elif action=='admit':
 log=(O/'native.log').read_text()
 lines=[l[len('R126_COMBINED_NATIVE_LAYOUT_ROUTES '):] for l in log.splitlines() if l.startswith('R126_COMBINED_NATIVE_LAYOUT_ROUTES ')]
 actual=json.loads(lines[0]) if len(lines)==1 else {}
 save_files=[str(p.relative_to(O/'data')) for p in (O/'data').rglob('*') if p.is_file() and ('realm-session' in p.name or 'realm-session' in str(p.parent))]
 status=int((O/'native.exit').read_text())
 result={'schema':'vc-r126-combined-native-layout-actual-receipt/1','prior_title_hold_receipt':sha(P/'actual-native-receipt.json'),'native_exit':status,'actual_runs':1,'actual_native_log_sha256':sha(O/'native.log'),'materialization_sha256':sha(O/'materialization.json'),'base_unchanged':not base_bad,'base_changed_paths':base_bad,'source_unchanged':not candidate_bad,'candidate_changed_paths':candidate_bad,'unexpected_save_files':save_files,'actual':actual,'verdict':'PASS' if status==0 and actual.get('pass') and not base_bad and not candidate_bad and not save_files and not any(x in log for x in ('SCRIPT ERROR','Parse Error')) else 'HOLD','public':False,'physical_touch':False,'export_allowed':False}
 (O/'actual-native-receipt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(result['verdict'],sha(O/'actual-native-receipt.json'))
 if result['verdict']!='PASS':sys.exit(1)
else:raise ValueError(action)
