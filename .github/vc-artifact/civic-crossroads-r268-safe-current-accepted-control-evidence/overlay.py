from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=json.loads((T/'transfer-manifest.json').read_bytes());assert m['actual_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4'
prior=json.loads((D/'actual-safe-transfer-audit.json').read_bytes());assert H(T/'transfer-manifest.json')==prior['actual_transfer_manifest_sha256']
k='runtime-paid/live-raw-input-proof.cjs';old=H(T/k);assert old==m['files'][k]['sha256']=='3f3f769033d81349035450282008ed33b438612e84ccfa1651780cd204088b14'
b=(D/'live-raw-input-proof.cjs').read_bytes();candidate=hashlib.sha256(b).hexdigest();assert candidate=='ffbf240814576a39986ed90565014621fd168a593bd978f178c18bd0fc57582d';(T/k).write_bytes(b)
assert all(H(T/n)==(candidate if n==k else r['sha256'])for n,r in m['files'].items())
O.write_text(json.dumps({'schema':'vc-r268-current-accepted-control-evidence-overlay-v1','actual_pck_sha256':m['actual_pck_sha256'],'changed_path':k,'prior_sha256':old,'candidate_sha256':candidate,'unchanged_rows':len(m['files'])-1,'public':False},sort_keys=True,indent=2)+'\n')
