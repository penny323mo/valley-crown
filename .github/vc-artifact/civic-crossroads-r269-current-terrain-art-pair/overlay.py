from pathlib import Path
import sys,hashlib,json
T,O=map(Path,sys.argv[1:3]);mode=sys.argv[3];D=Path(__file__).parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((T/'transfer-manifest.json').read_bytes());assert H(T/'transfer-manifest.json')=='98e2f883ecffc681dfde5c16efdefb9fced917ad38a222337d8f572c338f5dc8'
assert manifest['actual_pck_sha256']=='48c1acde3dfd6444925c66e0ce86e99e00169324789af866772645d10bd03026'
assert mode=='direct'
rows={'direct':('runtime/run-actual-combined.cjs','run-direct-current.cjs','75d85ac0fd3f8dd9f06097b6fd64e277fdad764fc2b283a7b51f127d284b65e3')}
target,src,old=rows[mode];assert H(T/target)==old==manifest['files'][target]['sha256']
p=D/src;candidate=H(p);assert candidate=='f3d501c8d846eca49a12abe801413bbbb618e798cd5dcee7bee985f0e59486a2';(T/target).write_bytes(p.read_bytes())
for n,r in manifest['files'].items():assert H(T/n)==(candidate if n==target else r['sha256'])
O.write_text(json.dumps({'schema':'vc-r269-actual-private-art-pair-fixture-only-overlay-v1','mode':mode,'path':target,'old_sha256':old,'new_sha256':candidate,'exact_unchanged_files':len(manifest['files'])-1,'pck_sha256':manifest['actual_pck_sha256'],'public':False},sort_keys=True,indent=2)+'\n')
