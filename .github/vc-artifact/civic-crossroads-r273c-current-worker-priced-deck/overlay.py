from pathlib import Path
import json,hashlib,sys,zipfile,io
D=Path(__file__).resolve().parent;T,O,Z=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
m=J(T/'transfer-manifest.json');a=J(D/'source-delta.json');p=J(D/'actual-r268d-safe-admission-pin.json');q=J(D/'independent-actual-price-official-pin.json');meta=J(D/'outer-actual-artifact-0-meta.json')
assert H((T/'transfer-manifest.json').read_bytes())=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb' and m['actual_pck_sha256']==a['prior_safe_pck_sha256']==p['actual_candidate_pck_sha256']==q['prior_pack']['sha256'] and p['actual_real_new_webgpu_opening_verified'] and p['actual_real_gpu_device_loss_verified'] and not a['actual_paid_action_requested'] and not a['actual_native_save_requested']
assert H((D/'independent-actual-price-official-pin.json').read_bytes())==a['actual_price_official_pin_sha256'] and q['actual_independent_artifact_pass'] and q['actual_workflow_completed_success'] and q['actual_native_price_checks']==64 and q['actual_other_raw_entries_exact']==1756 and q['actual_only_changed_gdc']=='frontier_v21_crossroads_webgpu_bridge.gdc' and not q['public'] and not q['actual_browser_qualified']
raw=Z.read_bytes();assert R(raw)==q['actual_reference_outer']=={'bytes':meta['size_in_bytes'],'sha256':meta['digest'][7:]} and meta['id']==q['actual_reference_artifact']==17912915227
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and set(z.namelist())=={'cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'}
 ref=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(ref)==q['actual_reference_audit_sha256']==a['actual_price_reference_audit_sha256'] and R(inner)==q['actual_inner']
r=json.loads(ref);assert r['pack']==q['pack'] and q['pack']['sha256']==a['actual_price_candidate_pck_sha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60
 fs={k:z.read(k)for k in z.namelist()}
assert {k:R(v)for k,v in fs.items()}==r['files']
changed={}
for k,v in fs.items():
 dst='site/'+k;old=m['files'][dst];new=R(v);assert R((T/dst).read_bytes())==old
 if old!=new:
  assert k=='index.pck' or k.endswith('.html');(T/dst).write_bytes(v);changed[dst]={'prior':old,'actual_new':new}
assert len(changed)==15 and changed['site/index.pck']['actual_new']==q['pack']
for dst,src,pin in [('runtime-paid/run-actual-combined.cjs','run-actual-open-deck.cjs','candidate_runner_sha256'),('runtime-paid/live-raw-input-proof.cjs','live-raw-input-proof.cjs','actual_immediate_current_DOM_helper_sha256')]:
 b=(T/dst).read_bytes();new=(D/src).read_bytes();assert R(b)==m['files'][dst] and H(new)==a[pin]
 if src=='run-actual-open-deck.cjs':assert H(b)==a['prior_exact_runtime_paid_runner_sha256']
 (T/dst).write_bytes(new);changed[dst]={'prior':R(b),'actual_new':R(new)}
extra={}
for name,b in [('actual-price-reference-audit.json',ref),('independent-actual-price-official-pin.json',(D/'independent-actual-price-official-pin.json').read_bytes())]:
 dst='runtime-paid/'+name;assert dst not in m['files'] and not (T/dst).exists();(T/dst).write_bytes(b);extra[dst]=R(b)
assert all(R((T/k).read_bytes())==(changed[k]['actual_new']if k in changed else v)for k,v in m['files'].items())
O.write_bytes((json.dumps({'schema':'vc-r273c-exact-price-pack-and-capture-private-overlay/1','actual_base_pck':m['actual_pck_sha256'],'actual_new_pck':q['pack'],'changes_only':changed,'added_exact':extra,'all_other_actual_transfer_bytes_exact':True,'public':False},sort_keys=True,indent=2)+'\n').encode())
