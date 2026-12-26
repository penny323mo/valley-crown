"""Private source-only package materializer; no publishing, no browser claims."""
from pathlib import Path
import json,hashlib,sys,shutil
D=Path(__file__).resolve().parent;B=Path(sys.argv[1]);O=Path(sys.argv[2]);assert not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());R=lambda b:{'sha256':H(b),'bytes':len(b)}
p=J(D/'source-proposal.json');m=J(D/'actual-safe-baseline-materialization.json')
assert H((D/'actual-safe-baseline-materialization.json').read_bytes())==p['actual_safe_baseline_materialization_sha256']=='43d2e7412c0772ce059d433dce1b799822ef7166093eb09c78812872fef526ca'
assert H((D/'actual-prior-static-scope.json').read_bytes())=='a09449152375920c2ccd3e5fa1ea08df90a825741fa8916819056e2fb210fab0'
assert H((D/'actual-prior-recovery-scope.json').read_bytes())=='f1d3de1be97655bec6350f1f6c95b0b2aa4713e05077bc64c2bdb97b704cdea2'
assert H((D/'actual-prior-art-source-gates.json').read_bytes())==p['actual_art_independent_source_gate_sha256']
assert H((D/'actual-prior-selected-pair.json').read_bytes())==p['actual_ui_selected_visual_pair_sha256']
assert not any(p[k] for k in ['actual_new_combined_live_qualified','actual_new_combined_close_camera_qualified','actual_new_combined_deck_qualified','actual_new_combined_paid_cold_qualified','public','publish'])
assert p['namespace']=='vc-three-v1' and p['actual_safe_pck_sha256']==m['actual_candidate_pck_sha256']=='4b640fb6906ae729add63a7810a98f1c98f1e1125fedc46424d3dca71ef017c4'
assert set(x.relative_to(B).as_posix() for x in B.rglob('*') if x.is_file())==set(m['files'])
files={}
for n,old in m['files'].items():
 b=(B/n).read_bytes();assert R(b)==old,n
 files[n]=old
for n,q in p['overlay'].items():
 assert q['old_sha256']==files.get(n,{}).get('sha256')
 b=(D/'overlay'/n).read_bytes();assert R(b)=={'sha256':q['sha256'],'bytes':q['bytes']}
 files[n]=R(b)
assert len(files)==p['candidate_files']==683 and len(p['overlay'])==15 and len([q for q in p['overlay'].values() if q['old_sha256'] is None])==4
assert files['index.pck']==m['files']['index.pck']
assert all(files[n]==v for n,v in m['files'].items() if n not in p['overlay'])
assert not any('private-' in n or 'extended-roles' in n or 'warhorse' in n.lower() or n.endswith(('.zip','.gd','.cjs','.py')) or 'service-worker' in n.lower() for n in files)
O.mkdir(parents=True)
for n,v in files.items():
 q=O/n;q.parent.mkdir(parents=True,exist_ok=True);src=D/'overlay'/n if n in p['overlay'] else B/n;shutil.copyfile(src,q);assert R(q.read_bytes())==v
r={'schema':'vc-private-static-safe-combined-current-art-selected-source-materialization/1','source_proposal_sha256':H((D/'source-proposal.json').read_bytes()),'actual_prior_static_scope_sha256':H((D/'actual-prior-static-scope.json').read_bytes()),'actual_prior_safe_recovery_scope_sha256':H((D/'actual-prior-recovery-scope.json').read_bytes()),'actual_pck_sha256':p['actual_safe_pck_sha256'],'namespace':p['namespace'],'file_count':len(files),'payload_bytes':sum(v['bytes'] for v in files.values()),'unchanged_prior_files':len(m['files'])-11,'changed':sorted(n for n,q in p['overlay'].items() if q['old_sha256'] is not None),'new':sorted(n for n,q in p['overlay'].items() if q['old_sha256'] is None),'files':files,'actual_prior_art_and_selected_UI_scope_only':True,'actual_combined_browser_test_pending':True,'actual_final_public_admission':False,'public':False,'publish':False}
receipt=O.parent/(O.name+'-materialization.json');receipt.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode('utf-8'));print('prospective source materialization',H(receipt.read_bytes()),r['file_count'],r['payload_bytes'])
