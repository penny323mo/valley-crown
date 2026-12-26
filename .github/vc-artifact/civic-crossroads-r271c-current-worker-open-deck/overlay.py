from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent;T,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
m=J(T/'transfer-manifest.json');a=J(D/'source-delta.json');p=J(D/'actual-r268d-safe-admission-pin.json');assert H((T/'transfer-manifest.json').read_bytes())=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb' and m['actual_pck_sha256']==a['prior_safe_pck_sha256']==p['actual_candidate_pck_sha256'] and p['actual_real_new_webgpu_opening_verified'] and p['actual_real_gpu_device_loss_verified'] and not a['actual_paid_action_requested'] and not a['actual_native_save_requested']
changed={}
for dst,src,pin in [('runtime-paid/run-actual-combined.cjs','run-actual-open-deck.cjs','candidate_runner_sha256'),('runtime-paid/live-raw-input-proof.cjs','live-raw-input-proof.cjs','actual_immediate_current_DOM_helper_sha256')]:
 q=T/dst;old=q.read_bytes();new=(D/src).read_bytes();assert R(old)==m['files'][dst] and H(new)==a[pin];
 if src=='run-actual-open-deck.cjs':assert H(old)==a['prior_exact_runtime_paid_runner_sha256']
 q.write_bytes(new);changed[dst]={'prior':R(old),'actual_new':R(new)}
assert all(R((T/k).read_bytes())==(changed[k]['actual_new']if k in changed else v)for k,v in m['files'].items());O.write_bytes((json.dumps({'schema':'vc-r271c-exact-two-file-private-deck-discovery-overlay/1','actual_base_pck':m['actual_pck_sha256'],'changes_only':changed,'all_other_actual_transfer_bytes_exact':True,'public':False},sort_keys=True,indent=2)+'\n').encode())
