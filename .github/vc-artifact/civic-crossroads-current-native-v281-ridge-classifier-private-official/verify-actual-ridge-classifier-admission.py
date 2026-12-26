from pathlib import Path
import hashlib,json,sys
D,R=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=(D/'actual-ridge-classifier-independent-audit.json').read_bytes();ad=json.loads((D/'actual-ridge-classifier-independent-admission.json').read_bytes())
assert H(a)==ad['actual_independent_evidence_sha256']['actual-ridge-classifier-independent-audit.json']=='d86b294bcd6bdd63873831080b37d6ce555a1d5a7930312a13c0bd12c9428cfb'
p=json.loads(a);assert p['schema']=='vc-v281-ridge-masked-native-classifier-independent-local-proof/1' and p['actual_native_headless'] and not p['public'] and not p['actual_webgpu'] and p['actual_official_artifact']==17931118182
assert H((D/'prior-independent-official-pin.json').read_bytes())=='f58e279a624d39ba68e187a996685434597b6d81f128b8a8cfb4b5106f62a4c9'
assert p['actual_official_pck']=={'bytes':57959460,'sha256':'6ef1c33d07996c6c1487b7a1b023b3fd3812a073799a86cc026c99274acda42d'}
for n,f in [('frontier_v21_crossroads_webgpu_bridge.gd','frontier_v21_crossroads_webgpu_bridge.gd'),('frontier_v26_current_outpost_stock_presentation.gd','frontier_v26_current_outpost_stock_presentation.gd'),('bootstrap.gd','bootstrap-ridge-classifier.gd'),('qa-r281-wire.gd','qa-r281-wire.gd'),('qa-native-current-ridge-scout.gd','qa-native-current-ridge-scout.gd')]:
 b=(D/f).read_bytes();assert {'bytes':len(b),'sha256':H(b)}==p['actual_source_files'][n]
for n,h in ad['actual_independent_evidence_sha256'].items():assert H((D/n).read_bytes())==h
for k,n in [('wire',120),('2',526),('4',533),('6',654)]:
 x=p['actual_native_arms'][k];assert x['checks']==n and x['actual_exit']==0 and x['actual_no_errors'] and x['actual_existing_v281_fields_guard']
assert p['actual_native_arms']['wire']['actual_prior_official_v281_wire_receipt_byte_exact'] and p['actual_native_arms']['wire']['receipt']['sha256']=='6a6223f96fe123a47f0ba5e1965518fe1cc072bfd8141ee129dd00c3359b61f9'
# Actual exact hosted source/compiled replay is still pending, enforced independently by build script.
(R/'actual-ridge-classifier-local-proof-pin.json').write_text(json.dumps({'actual_local_independent_audit_sha256':H(a),'actual_local_native_checks':1833,'actual_prior_wire_byte_exact':True,'actual_hosted_source_compiled_replays_pending':True,'public':False},sort_keys=True,indent=2)+'\n')
