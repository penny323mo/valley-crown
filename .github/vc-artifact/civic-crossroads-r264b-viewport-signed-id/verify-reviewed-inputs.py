from pathlib import Path
import json,hashlib,sys
D=Path(sys.argv[1]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda n:json.loads((D/n).read_bytes())
p=J('approved.json');assert p['schema']=='vc-r264b-viewport-signed-id-actual-private-v1' and p['private'] and not p['public'] and not p['publish'] and p['checksum_manifest_sha256']==H(D/'SHA256SUMS')
r=J('independent-actual-native-viewport-projection.json');assert H(D/'independent-actual-native-viewport-projection.json')=='adc5b1ffc2f3300943c61dee02fbe28c25a3e51f972eec2005b382f3f0838c2e' and r['actual_native_scope_pass'] and r['actual_checks']==40 and not r['actual_failed'] and not r['public']
m=J('actual-r264-transfer-manifest.json');assert H(D/'actual-r264-transfer-manifest.json')=='c6873d2373742c4215b188c18ba07c51bf31a338e7e9e7dd79fc7eaf980ff022' and m['actual_pck_sha256']==r['actual_pck_sha256']=='4a7960eabbb04687a8182b146770a03307105e7429866f0d1099b0c25103c4ef'
a=J('actual-r264-browser-hold.json');assert a['actual_browser_terminal_hold'] and a['actual_run_id']==51933495171 and a['actual_job_id']==160567830756 and a['actual_prior_signed_model_identity_gate_hold'] and not a['public']
