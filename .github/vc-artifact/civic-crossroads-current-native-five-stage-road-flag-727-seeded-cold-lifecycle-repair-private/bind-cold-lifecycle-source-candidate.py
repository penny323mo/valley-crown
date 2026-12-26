"""Source-only exact one-file private lifecycle patch; never mutates original package."""
from pathlib import Path
import hashlib,json,shutil,sys
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796'
OLD='8351b00b4159b040879d46e72f4f2ed26f8aff32bfe3a79074c25dbd53c1b7db'
NEW='a2c9d8573d507465781e3019951431bb83f8a731c62133ffdc4577120439c1f2'
DIAG='875ff18a9fa5c0b23807425787a1951b3ac2d3ce626f7dab0eb58a78fb2e1623'
def derive(src,manifest,patch):
 mb=manifest.read_bytes();assert H(mb)==PARENT
 m=json.loads(mb);assert m['file_count']==len(m['files'])==727 and not m['public'] and not m['publish']
 old=(src/'vc-launch.js').read_bytes();assert H(old)==OLD and m['files']['vc-launch.js']=={'bytes':54265,'sha256':OLD}
 s=old.decode('utf-8');ops=json.loads(patch);assert len(ops)==8
 for before,after in ops:
  assert s.count(before)==1,before[:100]
  s=s.replace(before,after)
 new=s.encode('utf-8');assert len(new)==57438 and H(new)==NEW
 m['files']['vc-launch.js']={'bytes':len(new),'sha256':NEW};m['payload_bytes']+=len(new)-len(old)
 m['actual_cold_lifecycle_startup_source_only']=True;m['actual_cold_lifecycle_startup_pending_browser']=True
 m['actual_cold_lifecycle_prior_727_manifest_sha256']=PARENT;m['actual_cold_lifecycle_prior_launch_sha256']=OLD;m['actual_cold_lifecycle_candidate_launch_sha256']=NEW
 m['actual_cold_lifecycle_actual_seeded_hold_receipt_sha256']=DIAG
 mb=(json.dumps(m,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
 return m,mb,new
def main():
 src,manifest,patch,out=map(Path,sys.argv[1:])
 m,mb,new=derive(src,manifest,patch.read_bytes())
 assert not out.exists()
 target=out/'package';target.mkdir(parents=True)
 for name,row in m['files'].items():
  p=src/name;q=target/name;q.parent.mkdir(parents=True,exist_ok=True)
  actual=new if name=='vc-launch.js' else p.read_bytes()
  assert {'bytes':len(actual),'sha256':H(actual)}==row,name
  q.write_bytes(actual)
 (out/'actual-727-cold-lifecycle-source-candidate-manifest.json').write_bytes(mb)
 print(json.dumps({'schema':'vc-private-727-cold-lifecycle-source-materialization/1','manifest_sha256':H(mb),'actual_all_727_exact':True,'actual_original_726_unchanged':True,'actual_launch_sha256':H(new),'public':False,'actual_browser_pending':True}))
if __name__=='__main__':main()
