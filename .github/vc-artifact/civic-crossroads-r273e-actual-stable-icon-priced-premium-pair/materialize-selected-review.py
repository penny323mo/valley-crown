from pathlib import Path
import hashlib,json,sys,zipfile,shutil
D=Path(__file__).resolve().parent;T=Path(sys.argv[1]);P=Path(sys.argv[2]);O=Path(sys.argv[3]);assert not O.exists();H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'bytes':len(b),'sha256':H(b)}
m=J(T/'transfer-manifest.json');a=J(D/'actual-r268d-safe-admission-pin.json');assert m['actual_pck_sha256']==a['actual_candidate_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4' and H((T/'transfer-manifest.json').read_bytes())=='18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb'
proof=J(P/'actual-proof.json');b=(P/'actual-packet.json').read_bytes();s=json.loads(b);assert R(b)=={'bytes':proof['packet_bytes'],'sha256':proof['packet_sha256']} and proof['scope']=='actual-opened-worker-deck' and proof['actual_raw_deck_open'] and proof['actual_no_paid_or_save'] and proof['actual_live_browser'] and proof['actual_raw_worker_selected'] and proof['actual_same_displayed_packet'] and proof['actual_safe_viewport'] and proof['actual_no_fallback'] and not proof['public'] and s['hud']['selected']==[proof['worker_id']] and s['sequence']==proof['sequence'] and s['tick']==proof['tick']
O.mkdir();runtime=O/'runtime';runtime.mkdir();src=T/'runtime-paid';rows={}
for f in src.iterdir():
 if f.is_file() and f.suffix in ('.mjs','.css','.json','.js'):
  bb=f.read_bytes();assert R(bb)==m['files']['runtime-paid/'+f.name];(runtime/f.name).write_bytes(bb);rows[f.name]=R(bb)
base=runtime/'baseline';base.mkdir()
assert rows['battle-console-portraits.mjs']['sha256']=='05e7dcc92d78771ec8c33a8713a1aeeb9377e8523a41bcb648efd556aae6fd3f' and rows['bridge-client.mjs']['sha256']=='f4bb17927499be334d68276024feb72423b2a5181ed8943cdd2e2ee1236df07c' and rows['dynamic-battle-scene.mjs']['sha256']=='1e5e8534bb472153e8e2b4d831d82e46f05bb4240636ffdd003539bf94f00e44'
# Shared exact current placement-preview source imported by premium; inactive opening does not use it.
pp=(T/'runtime-paid/authoritative-placement-preview.mjs').read_bytes();assert R(pp)==m['files']['runtime-paid/authoritative-placement-preview.mjs'];(runtime/'authoritative-placement-preview.mjs').write_bytes(pp);rows['authoritative-placement-preview.mjs']=R(pp)
for n in ['battle-console-portraits.mjs','verified-command-portraits.mjs','console-contract.mjs','authoritative-placement-preview.mjs','bridge-client.mjs']:
 bb=(runtime/n).read_bytes();(base/n).write_bytes(bb);rows['baseline/'+n]=R(bb)
for n in ['battle-console-portraits.mjs','verified-command-portraits.mjs','premium-console-presentation.mjs','premium-current-console.css','review-current-pair.mjs']:
 bb=(D/n).read_bytes();(runtime/n).write_bytes(bb);rows[n]=R(bb)
(O/'actual-packet.json').write_bytes(b);(O/'actual-proof.json').write_bytes((P/'actual-proof.json').read_bytes());(O/'review-materialization.json').write_text(json.dumps({'schema':'vc-r271-private-actual-selected-worker-review-materialization/1','actual_original_runtime_base_exact':True,'actual_original_scene_source':rows['dynamic-battle-scene.mjs'],'actual_source_packet':R(b),'actual_scope':'actual-opened-worker-deck','actual_paid_rows':proof['actual_raw_paid_deck_open'],'runtime_rows':rows,'private':True,'public':False},sort_keys=True,indent=2)+'\n');print('exact actual selected-worker review source',len(rows),H((O/'review-materialization.json').read_bytes()))
