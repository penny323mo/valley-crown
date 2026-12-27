from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
m=(p/'transfer-manifest.json').read_bytes();assert H(m)=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb'
rows=json.loads(m)['files'];subset={'package.json','package-lock.json','actual-windows-webgpu-gate.json','runtime/npm-integrity-pins.json','runtime/run-actual-box-clock-canary.cjs'}
assert set(x.relative_to(p).as_posix() for x in p.rglob('*') if x.is_file())==subset|{'transfer-manifest.json'}
for n in subset:
 b=(p/n).read_bytes();assert {'bytes':len(b),'sha256':H(b)}==rows[n]
a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes())
for k,v in a.items():
 x=q['packages']['node_modules/'+k];assert x['version']==v['version'] and x['integrity']==v['integrity']
print('Exact transfer admission subset and dependencies verified',len(subset))
