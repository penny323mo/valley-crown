from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);mode=sys.argv[3];D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((T/'transfer-manifest.json').read_bytes());assert H(T/'transfer-manifest.json')=='98e2f883ecffc681dfde5c16efdefb9fced917ad38a222337d8f572c338f5dc8'
assert manifest['actual_pck_sha256']=='48c1acde3dfd6444925c66e0ce86e99e00169324789af866772645d10bd03026' and mode=='direct'
rows={
 'runtime/run-actual-combined.cjs':('run-direct-current.cjs','75d85ac0fd3f8dd9f06097b6fd64e277fdad764fc2b283a7b51f127d284b65e3','efee8cb86e5e3a4c8117a075d7545e4ba752356c81f82744a3ba7a38a96ac422'),
 'runtime/current-terrain-pbr-r193.mjs':('baseline-current-terrain-pbr-r193.mjs','011a6ff172050ee190c91a84c7111ac13d73467d8401ade3169559a1fb92f158','3432e3241cb39c3769c1a215eae0da22400599f34d640b879e775b6b214a1964'),
 'runtime/current-terrain-tufts.mjs':('baseline-current-terrain-tufts.mjs','ad29ea4618e1c494bda00291fcb08fefdfa942876c7b0c5dcfa54081a542ad31','00fd056868ce1d081e62dfb0ca5b8b6f1f541167cfac19b3418d37af2a0025c7'),
}
for path,(src,old,new) in rows.items():
 assert H(T/path)==old==manifest['files'][path]['sha256'] and H(D/src)==new
 (T/path).write_bytes((D/src).read_bytes())
for n,r in manifest['files'].items():assert H(T/n)==(rows[n][2] if n in rows else r['sha256'])
candidate=H(D/'current-terrain-pbr-r193.mjs');assert candidate=='ac418f06a334c9fa3fc917cd53b87e508024b7f0e46c74090368f694bfbe233b'
p= json.loads((D/'actual-r269-private-baseline-pin.json').read_bytes());assert p['actual_artifact']==17907672466 and p['actual_independent_audit_sha256']=='93a1372d24e05ebfc516245bde6c0ce6120672278c491ec58ed170d647b46c77' and p['actual_pair_verified'] and not p['public']
O.write_text(json.dumps({'schema':'vc-r269b-actual-private-soft-meadow-pair-fixture-overlay-v1','mode':mode,'baseline_overrides':{k:{'old_sha256':v[1],'new_sha256':v[2]} for k,v in rows.items()},'candidate_only':{'current-terrain-pbr-r193.mjs':candidate},'exact_unchanged_files':len(manifest['files'])-len(rows),'pck_sha256':manifest['actual_pck_sha256'],'actual_r269_prior_pair_receipt_sha256':p['actual_raw_receipt_sha256'],'public':False},sort_keys=True,indent=2)+'\n')
