from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);mode=sys.argv[3];D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((T/'transfer-manifest.json').read_bytes());assert H(T/'transfer-manifest.json')=='98e2f883ecffc681dfde5c16efdefb9fced917ad38a222337d8f572c338f5dc8'
assert manifest['actual_pck_sha256']=='48c1acde3dfd6444925c66e0ce86e99e00169324789af866772645d10bd03026' and mode=='direct'
rows={'runtime/run-actual-combined.cjs': ('run-direct-current.cjs', '75d85ac0fd3f8dd9f06097b6fd64e277fdad764fc2b283a7b51f127d284b65e3', '454c0dc926fd0e78015d9ae4825e131106cd4749d3ef32813afb5e105fcf1061')}
for path,(src,old,new) in rows.items():
 assert H(T/path)==old==manifest['files'][path]['sha256'] and H(D/src)==new
 (T/path).write_bytes((D/src).read_bytes())
for n,r in manifest['files'].items():assert H(T/n)==(rows[n][2] if n in rows else r['sha256'])
proofFile=D/'actual-private-art-gates.json'
assert H(proofFile)=='989adb87027dde87e2fb3eb919d98fa5219defcdbe5c518261bdf600f1330597'
proof=json.loads(proofFile.read_bytes());assert proof['all_actual_private_pairs_verified'] and not proof['public'] and set(proof['pairs'])=={'terrain','woods','resources','fortress'}
candidate=proof['candidate_sha256']
assert len(candidate)==8
assert all(H(D/n)==h for n,h in candidate.items())
O.write_text(json.dumps({'schema':'vc-combined-current-art-exact-private-compare-overlay-v1','mode':mode,'baseline_overrides':{k:{'old_sha256':v[1],'new_sha256':v[2]} for k,v in rows.items()},'candidate_only':candidate,'exact_unchanged_files':len(manifest['files'])-len(rows),'pck_sha256':manifest['actual_pck_sha256'],'actual_prior_pair_proof_sha256':H(proofFile),'public':False},sort_keys=True,indent=2)+'\n')
