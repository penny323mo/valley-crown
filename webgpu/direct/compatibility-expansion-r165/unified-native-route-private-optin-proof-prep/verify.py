"""Exact R164 already-imported source, distinct isolated R165 route invocation."""
from pathlib import Path
import hashlib,json,re,sys,shutil
D=Path(__file__).resolve().parent; W=D.parent
BASE=W/'vc-r164-unified-r163-native-actual';P=BASE/'project'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
FIX=D/'proof_r165_inline_native_routes_private_optin.gd'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def write(p,x):
 with p.open('x') as f:json.dump(x,f,sort_keys=True,indent=2);f.write('\n')
def demand(ok,msg):
 if not ok:raise SystemExit('HOLD '+msg)
def status(p):return int(p.read_text()) if p.is_file() else None
def actual_maps():
 a={}
 for f in P.rglob('*'):
  demand(not f.is_symlink(),'no symlink in frozen source: '+str(f))
  if f.is_file():a[str(f.relative_to(P))]=H(f)
 return a,{k:v for k,v in a.items() if not k.startswith('.godot/')},{k:v for k,v in a.items() if k.startswith('.godot/imported/')}
def exact_base():
 pins={'actual-import-receipt.json':'324eb90365614678b4177a807deefca0df411d12d81c5a9ce07fc711275ae59b','actual-native-receipt.json':'92304a3d150fd6901cd6ea1f789eb655242d9f9abe7d121e4effcd09e81f3b7d','actual-source-files.json':'33820ee682cfad6490d1df374b9a76ff36487d100cebbb6313da7613e7a5163f','actual-import-files.json':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b','actual-full-files.json':'ffd5c4408686e9ec0d0b1905187a2f57bdd72680c1cbaae44105fd515a214de5','proof_r162_inline_native_routes.gd':'b46332b5076d3021244b4c44174f9abfc8e096bb08ce540e348851c18e484fb1','native.log':'ddf0718ae72e9ee2556c7f8534e71e8291161a47c4bfaa58d55794647b07d9ae','check.log':'a9912b85473f126d3f4f63ec824170c828df3473a292f866dde86cafda5b66da'}
 demand(all(H(BASE/n)==z for n,z in pins.items()),'exact inherited R164 imported source/HOLD proof')
 r=J(BASE/'actual-native-receipt.json');i=J(BASE/'actual-import-receipt.json')
 demand(r['verdict']=='HOLD' and r['actual']['failures']==['current 4P verified Continue gate preserved'] and r['actual_native_runs']==1 and r['actual']['routes'][0]['actual_open']['width']==257 and r['check_exit']==0 and r['native_exit']==1 and not r['source_errors'] and not r['source_diff'] and not r['import_diff'],'actual prior flag gate HOLD evidence')
 demand(i['actual_import_exit']==0 and i['source_count']==2538 and i['import_count']==788 and i['full_count']==3413 and i['original_imports_unchanged'],'exact actual target import')
 demand(H(ENGINE)=='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3','exact Godot target engine')
 full,source,imports=actual_maps()
 diffs={}
 for name,a in [('full',full),('source',source),('import',imports)]:
  expected=J(BASE/('actual-'+name+'-files.json'))
  diffs[name]=sorted(k for k in set(a)|set(expected) if a.get(k)!=expected.get(k))
 return pins,diffs

def prepare(out):
 pins,diffs=exact_base();demand(not any(diffs.values()),'exact current imported R164 project unchanged, no full copy needed')
 demand(out.parent.is_dir() and out.resolve().is_relative_to(W) and not out.exists(),'fresh isolated output in existing cloud scratch')
 out.mkdir()
 for n in ['cache','config','data','home','tmp']:(out/n).mkdir()
 shutil.copy2(FIX,out/FIX.name);demand(H(out/FIX.name)==H(FIX),'exact distinct fixture copied')
 write(out/'preflight.json',{'schema':'vc-r165-native-private-optin-preflight/1','actual_base_import_sha256':pins['actual-import-receipt.json'],'prior_actual_r164_hold_sha256':pins['actual-native-receipt.json'],'actual_frozen_project_source_sha256':pins['actual-source-files.json'],'actual_frozen_project_import_sha256':pins['actual-import-files.json'],'actual_frozen_project_full_sha256':pins['actual-full-files.json'],'fixture_sha256':H(FIX),'required_exact_user_args':['--r148-native-continue-private'],'source_or_import_copy':False,'existing_project_source_mutated':False,'native_runtime_performed':False,'public':False,'actual_source_import_full_diffs':diffs})
 print(H(out/'preflight.json'))

def admit(out):
 pins,diffs=exact_base();pr=J(out/'preflight.json')
 demand(pr['actual_base_import_sha256']==pins['actual-import-receipt.json'] and pr['prior_actual_r164_hold_sha256']==pins['actual-native-receipt.json'] and pr['fixture_sha256']==H(out/FIX.name)==H(FIX),'exact new run preflight')
 ck=out/'check.log';log=out/'native.log';txt=log.read_text() if log.exists() else ''
 lines=[json.loads(line[len('R165_ACTUAL '):]) for line in txt.splitlines() if line.startswith('R165_ACTUAL ')]
 a=lines[0] if len(lines)==1 else None;c=status(out/'check.exit');e=status(out/'native.exit')
 errors=bool(re.search(r'(?m)^(SCRIPT ERROR|SHADER ERROR|ERROR):|Parse Error|Shader compilation failed|Invalid call\. Nonexistent',txt+(ck.read_text() if ck.exists() else ''),re.I))
 route_pass=False
 if a:
  rows=a.get('routes',[]);layout=a.get('layout_rows',[])
  route_pass=(a.get('schema')=='vc-r165-actual-inline-native-routes-private-optin/1' and a.get('pass') is True and a.get('actual_user_args')==['--r148-native-continue-private'] and a.get('actual_private_continue_arg') is True and a.get('actual_native_callbacks') is True and not a.get('actual_save_restore_exercised') and not a.get('physical_touch') and not a.get('synthetic_events') and not a.get('actual_browser') and not a.get('actual_raster') and not a.get('actual_paid_tests') and not a.get('public') and not a.get('failures') and [x.get('count') for x in rows]==[4,2,6] and len(layout)==4 and all(x.get('actual_controls_live') and x.get('actual_default_four') for x in layout) and all(x.get('returned') and x.get('actual_isolated_namespace_unchanged') for x in rows))
  if route_pass:
   gate=rows[0].get('actual_current_private_continue_gate',{})
   route_pass=(gate=={'enabled':True,'continue_busy':False,'save_busy':False,'explicit_flag_present':True} and len(set(x['actual_open']['model_instance'] for x in rows))==3 and all(x['actual_open']['width']==w and x['actual_open']['seats']==n and x['actual_open']['bots']==list(range(1,n)) and x['actual_open']['fog_cells']==w*w for x,n,w in zip(rows,[4,2,6],[257,197,337])))
 good=(c==0 and e==0 and not any(diffs.values()) and not errors and route_pass)
 result={'schema':'vc-r165-actual-private-optin-native-inline-route-receipt/1','verdict':'PASS' if good else 'HOLD','actual_import_receipt_sha256':pins['actual-import-receipt.json'],'prior_actual_r164_hold_sha256':pins['actual-native-receipt.json'],'actual_frozen_project_source_sha256':pins['actual-source-files.json'],'actual_frozen_project_import_sha256':pins['actual-import-files.json'],'actual_frozen_project_full_sha256':pins['actual-full-files.json'],'actual_fixture_sha256':H(FIX),'actual_preflight_sha256':H(out/'preflight.json'),'check_exit':c,'native_exit':e,'actual_native_runs':int(e is not None),'native_log_sha256':H(log) if log.exists() else None,'check_log_sha256':H(ck) if ck.exists() else None,'source_errors':errors,'actual_source_import_full_diffs':diffs,'actual':a,'actual_route_callback_proof_pass':bool(good),'actual_save_restore_exercised':False,'actual_browser':False,'actual_raster':False,'physical_touch':False,'public':False}
 write(out/'actual-native-receipt.json',result)
 print(result['verdict'],H(out/'actual-native-receipt.json'));sys.exit(0 if good else 1)
if __name__=='__main__':
 action,out=sys.argv[1:];out=Path(out).resolve()
 if action=='prepare':prepare(out)
 elif action=='admit':admit(out)
 else:raise SystemExit('prepare or admit required')
