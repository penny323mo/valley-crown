from pathlib import Path
import hashlib,json,zipfile,sys
Q,Z,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
p=Q/'independent-actual-resource-draw-hold.json';assert H(p.read_bytes())=='a71c5a01d5b2f84a6e85b2ea5c8422544e7787c07da19e424532aff9949d040e';a=json.loads(p.read_bytes());b=Z.read_bytes();assert len(b)==1279301 and H(b)==a['outer_sha256']
z=zipfile.ZipFile(Z);assert z.testzip() is None
for n,h,o in [('resource-cluster-pair/new/actual-three-frozen-native-count.png',a['originals']['new'],'prior-cluster-new-original.png'),('resource-cluster-pair/new/receipt.json',a['receipts']['new'],'prior-cluster-new-receipt.json')]:
 b=z.read(n);assert H(b)==h;(O/o).write_bytes(b)
print(json.dumps({'prior_actual_hold_sha256':H(p.read_bytes()),'actual_prior_gpu_png':a['originals']['new'],'draws':a['actual_draws'],'preserved_max_draws':a['preserved_max_draws'],'public':False}))
