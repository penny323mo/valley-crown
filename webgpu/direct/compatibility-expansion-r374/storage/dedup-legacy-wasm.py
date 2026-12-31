"""Safe exact-byte local WASM dedup of specific independent obsolete groups.
Shared donor inode content/mode/mtime unchanged; link count increases by 97; immutable unprotected R302 donor only.
Restore creates independently grouped inodes from immutable donor, original mode/mtime."""
from pathlib import Path
import sys,json,os,stat,shutil,hashlib
D=Path(__file__).resolve().parent; W=D.parent
SHA='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'; SIZE=37700666
R=Path('/tmp/vc-r302-native-export-artifacts/output/frontier-r302-native-playable-private.wasm')
REVS={314:315,321:322,326:327}
PROTECTED=('r113','r243','r248','r273','r329','r336','r342','r346','r354','r361','r366')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):
 s=p.stat();return {'device':s.st_dev,'inode':s.st_ino,'mode':stat.S_IMODE(s.st_mode),'mtime_ns':s.st_mtime_ns,'atime_ns':s.st_atime_ns,'bytes':s.st_size,'links':s.st_nlink}
def key(x):return (x['device'],x['inode'])
def identity(x):return {k:v for k,v in x.items() if k not in ('atime_ns','links')}
def load(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def free():s=os.statvfs('/tmp');return s.f_bavail*s.f_frsize
def evidence(paths):
 ds={p.parent for p in paths}; out={}
 for d in ds:
  for p in d.iterdir():
   if p in paths or p.is_symlink() or not p.is_file() or p.suffix in ('.pck','.wasm'):continue
   out[str(p)]=sha(p)
 return out
def verify_receipt(rev):
 p=W/f'vc-r{rev}-split-native-only-export/export-receipt.json'
 d=load(p);assert d['actual_export'] and not d['public'] and d['files'][f'frontier-r{rev}-native-playable-private.wasm']=={'bytes':SIZE,'sha256':SHA}
 return str(p),sha(p)
def scan_groups():
 ks={}; paths={}
 for root,dirs,files in os.walk('/tmp'):
  dirs[:]=[d for d in dirs if not Path(root,d).is_symlink() and (root!='/tmp' or d.startswith('vc-') or d=='spacing-r52-dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00')]
  for f in files:
   if not f.endswith('.wasm'):continue
   p=Path(root,f)
   try:s=p.stat()
   except OSError:continue
   if p.is_symlink() or s.st_size!=SIZE:continue
   k=(s.st_dev,s.st_ino);ks.setdefault(k,[]).append(p)
 return {k:sorted(v) for k,v in ks.items()}
def equal(a,b):
 with a.open('rb') as x,b.open('rb') as y:
  while True:
   p=x.read(1024**2);q=y.read(1024**2)
   assert p==q
   if not p:return
def check_live(paths):
 keys={key(info(p)) for p in paths}; hits=[]
 for task in Path('/proc').iterdir():
  if not task.name.isdigit() or int(task.name)==os.getpid():continue
  try:
   args=(task/'cmdline').read_bytes().split(b'\0')
   if any(a==str(p).encode() or a.endswith(b'='+str(p).encode()) for a in args for p in paths):hits.append((task.name,'arg'))
  except OSError:pass
  try:
   for f in (task/'fd').iterdir():
    try:s=f.stat()
    except OSError:continue
    if (s.st_dev,s.st_ino) in keys:hits.append((task.name,'fd'))
  except OSError:pass
 assert not hits,hits
def paths_for(rev,adopt):
 name=f'frontier-r{rev}-native-playable-private.wasm'
 return [Path(f'/tmp/vc-r{rev}-native-export-artifacts/output')/name,Path(f'/tmp/vc-r{rev}-native-original-stage')/name,Path(f'/tmp/vc-r{adopt}-native-adoption-stage')/name]
import re
A=Path('/tmp/vc-r71-exact-six-stage/stage/frontier-parallel-r71-semantic.wasm')
PLAN=D/'wasm-legacy-dedup-plan.json'
LEGACY_RECEIPTS={'/tmp/vc-r39-work/native/delivery/export-receipt.json':'frontier-six-r39.wasm','/tmp/vc-r38-work/native/delivery/export_receipt.json':'frontier-six-r38.wasm','/tmp/vc-r32-candidate/manifest.json':'index.wasm'}
def allowed_old(p):
 d=p.parts[2]
 if d=='spacing-r52-dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00':return p.name=='frontier-spacing-r52.wasm'
 r=re.match(r'^vc-r(\d+)-',d);return r is not None and 32<=int(r.group(1))<=71
def freeze_old():
 assert sha(R)==sha(A)==SHA and R.stat().st_nlink==12 and A.stat().st_nlink==97 and key(info(R))!=key(info(A))
 gs=scan_groups();refs=gs[key(info(R))];paths=gs[key(info(A))]
 assert len(refs)==12 and len(paths)==97 and all(allowed_old(p) and not p.is_symlink() and sha(p)==SHA and identity(info(p))==identity(info(A)) for p in paths)
 assert all(not p.is_symlink() and sha(p)==SHA and identity(info(p))==identity(info(R)) and not any(p.parts[2].startswith('vc-'+x+'-') for x in PROTECTED) for p in refs)
 equal(A,R);assert info(A)['mode']==info(R)['mode']
 receipts=dict([verify_receipt(302)])
 for path,name in LEGACY_RECEIPTS.items():
  p=Path(path);d=load(p)
  assert d['private'] and not d.get('public',False) and (d.get('outputs') or d.get('files'))[name]=={'bytes':SIZE,'sha256':SHA}
  receipts[path]=sha(p)
 # Check all original adjacent non-pack evidence (especially manifests and logs).
 for directory in {p.parent for p in paths}:
  for p in directory.iterdir():
   if not p.is_file() or p.is_symlink() or p.suffix.lower() not in ('.json','.log','.png','.jpg','.jpeg','.webp','.md','.html','.js','.mjs','.txt'):continue
   receipts[str(p)]=sha(p)
 check_live(refs+paths)
 m={'schema':'vc-r375-legacy-wasm-group-local-dedup/1','source_paths':{str(p):info(p) for p in paths},'reference_paths':{str(p):info(p) for p in refs},'sha256':SHA,'bytes':SIZE,'preserved_evidence':receipts,'remote_changed':False,'protected_refs_changed':False,'old_mtime_recorded_for_exact_independent_restore':True}
 assert not PLAN.exists();write(PLAN,m);print(sha(PLAN),len(receipts),flush=True)
def evidence_old(m):assert all(sha(Path(k))==v for k,v in m['preserved_evidence'].items())
def refs_old(m,links):
 for s,v in m['reference_paths'].items():
  p=Path(s);assert identity(info(p))==identity(v) and info(p)['links']==links and sha(p)==SHA
def replace_old(p,source):
 temp=p.with_name(p.name+'.vc-r375-legacy-pending');assert not temp.exists()
 os.link(source,temp);assert key(info(temp))==key(info(source));os.replace(temp,p)
def perform_old(m,pin):
 paths=[Path(p) for p in m['source_paths']];assert len(paths)==97 and all(allowed_old(p) and identity(info(p))==identity(m['source_paths'][str(p)]) and info(p)['links']==97 and sha(p)==SHA for p in paths)
 refs_old(m,12);equal(A,R);evidence_old(m);check_live(paths+[R]);before=free()
 for p in paths:replace_old(p,R)
 assert all(key(info(p))==key(info(R)) and sha(p)==SHA for p in paths)
 refs_old(m,109);evidence_old(m)
 d={'schema':'vc-r375-legacy-wasm-dedup-receipt/1','plan_sha256':pin,'path_count':len(paths),'all_paths_present_and_sha_verified':True,'protected_refs_changed':False,'remote_changed':False,'original_mode_preserved':True,'original_independent_mtime_restorable':True,'donor_original_links':12,'donor_current_links':109,'freed_tmp_bytes':free()-before,'tmp_free_after':free()}
 write(D/'wasm-legacy-dedup-receipt.json',d);print(d)
def restore_old(m,pin):
 paths=[Path(p) for p in m['source_paths']];assert len(paths)==97 and all(key(info(p))==key(info(R)) and sha(p)==SHA for p in paths)
 assert free()>SIZE+8*1024**2;check_live(paths+[R]);evidence_old(m)
 prior=m['source_paths'][str(paths[0])];tmp=paths[0].with_name(paths[0].name+'.vc-r375-legacy-restore');assert not tmp.exists()
 shutil.copyfile(R,tmp);assert sha(tmp)==SHA;os.chmod(tmp,prior['mode']);os.utime(tmp,ns=(prior['atime_ns'],prior['mtime_ns']));os.replace(tmp,paths[0])
 for p in paths[1:]:replace_old(p,paths[0])
 for p in paths:
  now=info(p);old=m['source_paths'][str(p)];assert now['mtime_ns']==old['mtime_ns'] and now['mode']==old['mode'] and now['links']==97 and sha(p)==SHA
 assert key(info(paths[0]))!=key(info(R));evidence_old(m)
 write(D/'wasm-legacy-restore-receipt.json',{'plan_sha256':pin,'old_mode_mtime_sha_and_97_independent_link_group_restored':True,'remote_changed':False})
if sys.argv[1]=='freeze':freeze_old()
else:
 pin=sys.argv[2];assert sha(PLAN)==pin;m=load(PLAN)
 if sys.argv[1]=='dedup':perform_old(m,pin)
 elif sys.argv[1]=='restore':restore_old(m,pin)
 else:raise ValueError(sys.argv[1])
