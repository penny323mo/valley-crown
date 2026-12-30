from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).resolve().parent;W=D.parent;O=Path(sys.argv[1]);P=O/'project';B=W/'vc-r165-six-ordinary-paid-growth-actual/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def status(p):return int(p.read_text()) if p.exists() else None
R=read(D/'source-receipt.json');M=read(O/'materialization.json')
assert M['source_recipe_sha256']==sha(D/'source-receipt.json') and M['base_full_sha256']==sha(O/'base-full-files.json')
s=read(D/'r165_actual-R176-source-files.json');i=read(W/'vc-r157-all-map-native-prep/expected-import-files.json');b=read(O/'base-full-files.json')
assert sha(D/'r165_actual-R176-source-files.json')==M['source_sha256'] and sha(W/'vc-r157-all-map-native-prep/expected-import-files.json')==M['import_sha256']
actual={str(f.relative_to(P)):sha(f) for f in P.rglob('*') if f.is_file()}
ss={n:z for n,z in actual.items() if not n.startswith('.godot/')};ii={n:z for n,z in actual.items() if n.startswith('.godot/imported/')}
source_diff=sorted(n for n in set(ss)|set(s) if ss.get(n)!=s.get(n));import_diff=sorted(n for n in set(ii)|set(i) if ii.get(n)!=i.get(n))
base_diff=[n for n,z in b.items() if not (B/n).is_file() or sha(B/n)!=z]
log=O/'native.log';ck=O/'check.log';txt=log.read_text() if log.is_file() else ''
records=[json.loads(l[len('R176_ACTUAL '):]) for l in txt.splitlines() if l.startswith('R176_ACTUAL ')]
a=records[0] if len(records)==1 else None
e=status(O/'native.exit');c=status(O/'check.exit')
errors=bool(re.search(r'SCRIPT ERROR|SHADER ERROR|Parse Error|Shader compilation failed|Invalid call\. Nonexistent',txt+(ck.read_text() if ck.exists() else ''),re.I))
good=c==0 and e==0 and not source_diff and not import_diff and not base_diff and not errors and a and a.get('pass') is True and a.get('actual_continuity_pass') and a.get('actual_resumed_payment_and_deposit') and len(a.get('actual_planned_deposit_seats',[]))>=2
r={'schema':'vc-r176-actual-native-six-plan-continuity-receipt/1','verdict':'PASS' if good else 'HOLD','actual_source_sha256':M['source_sha256'],'actual_import_sha256':M['import_sha256'],'source_recipe_sha256':M['source_recipe_sha256'],'materialization_sha256':sha(O/'materialization.json'),'prior_actual_R165_native_pass_sha256':M['prior_actual_R165_native_pass_sha256'],'check_exit':c,'native_exit':e,'actual_native_runs':int(e is not None),'native_log_sha256':sha(log) if log.is_file() else None,'check_log_sha256':sha(ck) if ck.is_file() else None,'source_diff':source_diff,'import_diff':import_diff,'base_diff':base_diff,'source_errors':errors,'actual':a,'actual_browser':False,'actual_raster':False,'public':False,'physical_touch':False}
p=O/'actual-native-receipt.json';assert not p.exists();p.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(r['verdict'],sha(p));sys.exit(0 if good else 1)
