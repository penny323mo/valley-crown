from pathlib import Path
import hashlib,json,zipfile,sys
Z,T=map(Path,sys.argv[1:3]);expected=sys.argv[3];transfer_sha=sys.argv[4];H=lambda b:hashlib.sha256(b).hexdigest()
assert H(Z.read_bytes())==expected and not T.exists()
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None;files=[x for x in z.infolist() if not x.is_dir()];assert len(files)==len({x.filename for x in files})
 m=z.read('transfer-manifest.json');assert H(m)==transfer_sha;q=json.loads(m);assert q['schema']=='vc-r265-signed-model-current-actual-private-direct-paid-transfer-v1' and q['actual_current_namespace_browser_pending'] and q['actual_before_camera_browser_pending'] and q['actual_current_native_parity_pending'] and q['actual_direct_paid_runtime_separate'] and q['actual_all_prior_asset_bytes_exact'] and not q['public'] and not q['gameplay']
 assert set(x.filename for x in files)==set(q['files'])|{'transfer-manifest.json'}
 T.mkdir()
 for f in files:
  n=f.filename;assert not n.startswith('/') and chr(92) not in n and ':' not in n and '..' not in n.split('/')
  b=z.read(n)
  if n!='transfer-manifest.json':assert len(b)==q['files'][n]['bytes'] and H(b)==q['files'][n]['sha256']
  p=T/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert H((T/'site/index.pck').read_bytes())==q['actual_pck_sha256'] and H((T/'runtime/actual-private-candidate-pin.json').read_bytes())==q['actual_candidate_pin_sha256'] and H((T/'runtime-paid/actual-private-candidate-pin.json').read_bytes())==q['actual_candidate_pin_sha256']
print('EXACT CURRENT PRIVATE TRANSFER VERIFIED',len(files))
