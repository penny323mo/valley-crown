from pathlib import Path
import sys,json,hashlib
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
q=json.loads((d/'actual-local-admission.json').read_bytes());m=json.loads((d/'approved.json').read_bytes())
assert H((d/'actual-local-admission.json').read_bytes())==m['actual_local_admission_sha256'] and q['actual_web_browser_repair_pending'] and q['actual_raw_rejected_attached_false'] and q['private'] and not q['public'] and not q['publish']
for n,r in q['actual_source_changed_rows'].items():
 b=(d/n).read_bytes();assert {'bytes':len(b),'sha256':H(b)}==r['after']
for n,h in q['actual_local_receipts'].items():
 assert H((d/n).read_bytes())==h
 x=json.loads((d/n).read_bytes())
 if n=='actual-local-old4-parity.json':assert x['actual_old4_canonical_packet_exact'] and x['actual_idle_phase_delta']<.01
 else:
  assert not x['failures'] and x['native_only'] and not x['webgpu_rendered'] and x['actual_private_native_latch_id']==0 and x['actual_first_ridge_eligible'] and x['actual_second_ridge_eligible']
  if n=='actual-local-cold2-receipt.json':assert x['checks']==30 and x['actual_pure_ready_before_mount'] is False and x['actual_pure_ready_at_mount'] is False and x['actual_pure_publish_ready_after_mount'] is True and x['actual_seed_sha256']==q['actual_earned_qa_seed_sha256']
  else:assert x['actual_pure_publish_ready_after_mount'] is False
assert H((d/'actual-earned-2p.transport.json').read_bytes())==q['actual_earned_qa_seed_sha256']
print('Actual all local source/native readiness and old4 parity exact')
