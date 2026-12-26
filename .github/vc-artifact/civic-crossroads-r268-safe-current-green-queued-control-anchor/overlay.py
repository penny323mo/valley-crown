from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=json.loads((T/'transfer-manifest.json').read_bytes());assert m['actual_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4'
prior=json.loads((D/'actual-safe-transfer-audit.json').read_bytes());assert H(T/'transfer-manifest.json')==prior['actual_transfer_manifest_sha256']
rows={'runtime-paid/live-raw-input-proof.cjs':('3f3f769033d81349035450282008ed33b438612e84ccfa1651780cd204088b14','e4c28c471a6f0b6cfa6c2f5fac9df3ba56952c06bf6f36758294df07ba6824ef'), 'runtime-paid/paid-build-train-save.cjs':('8b7ed20aa28eb7060f8a91883d12d532bd8dd99f4145255440473b289f889e9d','18dd900e5da5ee83a941b84124cf0058d2bf2d4d0a6d607b0fc958445de7c332')}
for k,(old,new) in rows.items():
 assert H(T/k)==m['files'][k]['sha256']==old and H(D/Path(k).name)==new
 (T/k).write_bytes((D/Path(k).name).read_bytes())
assert all(H(T/n)==(rows[n][1] if n in rows else r['sha256'])for n,r in m['files'].items())
O.write_text(json.dumps({'schema':'vc-r268-current-green-queued-control-anchor-overlay-v1','actual_pck_sha256':m['actual_pck_sha256'],'changed_paths':{k:{'prior_sha256':v[0],'candidate_sha256':v[1]} for k,v in rows.items()},'unchanged_rows':len(m['files'])-len(rows),'public':False},sort_keys=True,indent=2)+'\n')
