from pathlib import Path
import json,hashlib,sys,re
D=Path(__file__).resolve().parent;W=D.parent;O=Path(sys.argv[1]);P=O/'project';B=W/'vc-r160-four-integrated-slate-private-source/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def status(p):return int(p.read_text()) if p.exists() else None
R=read(O/'actual-import-receipt.json')
assert R['actual_import_exit']==0 and R['actual_R160_import_receipt_sha256']=='b39d6cb41ea86568fab4181e5464b6b4ebb512cb3ac8b396792b1b20ba40695b'
s=read(O/'actual-source-files.json');i=read(O/'actual-import-files.json');b=read(B.parent/'actual-full-files.json')
assert sha(O/'actual-source-files.json')==R['source_sha256'] and sha(O/'actual-import-files.json')==R['import_sha256']
actual={str(f.relative_to(P)):sha(f) for f in P.rglob('*') if f.is_file()}
ss={n:z for n,z in actual.items() if not n.startswith('.godot/')};ii={n:z for n,z in actual.items() if n.startswith('.godot/imported/')}
source_diff=sorted(n for n in set(ss)|set(s) if ss.get(n)!=s.get(n));import_diff=sorted(n for n in set(ii)|set(i) if ii.get(n)!=i.get(n))
base_diff=[n for n,z in b.items() if not (B/n).is_file() or sha(B/n)!=z]
log=O/'native.log';ck=O/'check.log';txt=log.read_text() if log.is_file() else ''
records=[json.loads(l[len('R162_ACTUAL '):]) for l in txt.splitlines() if l.startswith('R162_ACTUAL ')]
a=records[0] if len(records)==1 else None
e=status(O/'native.exit');c=status(O/'check.exit')
errors=bool(re.search(r'SCRIPT ERROR|SHADER ERROR|Parse Error|Shader compilation failed|Invalid call\. Nonexistent',txt+(ck.read_text() if ck.exists() else ''),re.I))
good=c==0 and e==0 and not source_diff and not import_diff and not base_diff and not errors and a and a.get('pass') is True
r={'schema':'vc-r164-corrected-actual-native-inline-route-receipt/1','verdict':'PASS' if good else 'HOLD','actual_import_receipt_sha256':sha(O/'actual-import-receipt.json'),'actual_source_sha256':R['source_sha256'],'actual_import_sha256':R['import_sha256'],'check_exit':c,'native_exit':e,'actual_native_runs':int(e is not None),'native_log_sha256':sha(log) if log.is_file() else None,'check_log_sha256':sha(ck) if ck.is_file() else None,'source_diff':source_diff,'import_diff':import_diff,'base_diff':base_diff,'source_errors':errors,'actual':a,'actual_browser':False,'actual_raster':False,'public':False,'physical_touch':False}
p=O/'actual-native-receipt.json';assert not p.exists();p.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(r['verdict'],sha(p));sys.exit(0 if good else 1)
