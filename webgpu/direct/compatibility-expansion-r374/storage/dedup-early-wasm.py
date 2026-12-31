"""Safe exact-byte local WASM dedup of specific independent obsolete groups.
Shared donor inode content/mode/mtime unchanged; link count increases by 9.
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
  dirs[:]=[d for d in dirs if not Path(root,d).is_symlink() and (root!='/tmp' or d.startswith('vc-'))]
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
def freeze():
 assert sha(R)==SHA and R.stat().st_size==SIZE and not R.is_symlink()
 groups=scan_groups(); refs=groups[key(info(R))]; assert len(refs)==R.stat().st_nlink==3
 assert all(sha(p)==SHA and identity(info(p))==identity(info(R)) and not any(p.parts[2].startswith('vc-'+x+'-') for x in PROTECTED) for p in refs)
 receipts=dict([verify_receipt(302)]); records=[]
 for r,a in REVS.items():
  paths=paths_for(r,a)
  assert sorted(paths)==groups[key(info(paths[0]))] and len(paths)==paths[0].stat().st_nlink==3
  assert all(not p.is_symlink() and sha(p)==SHA and identity(info(p))==identity(info(paths[0])) and not any(p.parts[2].startswith('vc-'+x+'-') for x in PROTECTED) for p in paths)
  equal(paths[0],R);assert info(paths[0])['mode']==info(R)['mode']
  records.append({'revision':r,'old':{str(p):info(p) for p in paths},'old_sha256':SHA,'old_bytes':SIZE})
  receipts.update([verify_receipt(r)]);receipts.update(evidence(paths))
 check_live([R]+[Path(p) for rec in records for p in rec['old']])
 m={'schema':'vc-r375-local-obsolete-wasm-dedup/1','sha256':SHA,'bytes_each':SIZE,'reference':str(R),'reference_original':{str(p):info(p) for p in refs},'reference_protected_wasm_aliases':[str(p) for p in refs if any(p.parts[2].startswith('vc-'+x+'-') for x in PROTECTED)],'groups':records,'preserved_evidence':receipts,'remote_changed':False,'protected_pck_changed':False,'temporary_paths_remain':True,'temporary_historical_mtime_after_dedup':'matches immutable donor until explicit restore; original exact metadata recorded for reversible independent grouping','reference_metadata_change':'hardlink count only rises by 9; content/mode/mtime unchanged'}
 out=D/'wasm-dedup-plan.json';assert not out.exists();write(out,m);print('PLAN',sha(out),len(receipts),flush=True)
def verify_evidence(m):assert all(sha(Path(k))==v for k,v in m['preserved_evidence'].items())
def check_refs(m,links):
 for s,old in m['reference_original'].items():
  p=Path(s);assert identity(info(p))==identity(old) and info(p)['links']==links and sha(p)==SHA
def swap(p,source):
 tmp=p.with_name(p.name+'.vc-r375-pending');assert not tmp.exists()
 os.link(source,tmp);assert sha(tmp)==SHA;os.replace(tmp,p)
def perform(m,pin):
 assert sha(R)==SHA;check_refs(m,3);verify_evidence(m)
 oldkeys=set()
 for rec in m['groups']:
  pp=[Path(p) for p in rec['old']]
  for p in pp:assert identity(info(p))==identity(rec['old'][str(p)]) and info(p)['links']==3 and sha(p)==SHA
  equal(pp[0],R);oldkeys.add(key(info(pp[0])))
  check_live(pp)
 assert len(oldkeys)==3;check_live([R]);before=free()
 completed=[]
 for rec in m['groups']:
  pp=[Path(p) for p in rec['old']]
  check_live(pp)
  for p in pp:swap(p,R)
  assert all(p.is_file() and not p.is_symlink() and key(info(p))==key(info(R)) and sha(p)==SHA for p in pp)
  completed.append(rec['revision'])
  print('exact merged',rec['revision'],'free',free(),flush=True)
 check_refs(m,12);verify_evidence(m)
 d={'schema':'vc-r375-local-obsolete-wasm-dedup-receipt/1','plan_sha256':pin,'completed_revisions':completed,'all_original_paths_present':True,'all_old_source_bytes_exact':True,'original_mode_unchanged':True,'original_mtime_preserved_in_ledger_for_restore':True,'reference_paths_mode_mtime_sha_unchanged':True,'reference_original_link_count':3,'reference_current_link_count':12,'protected_pck_changed':False,'remote_changed':False,'freed_tmp_bytes':free()-before,'tmp_free_after':free()}
 write(D/'wasm-dedup-receipt.json',d);print(d)
def restore(m,pin,rev):
 rec=next(x for x in m['groups'] if x['revision']==rev)
 pp=[Path(p) for p in rec['old']];assert all(key(info(p))==key(info(R)) and sha(p)==SHA for p in pp)
 verify_evidence(m);check_live(pp+[R]);assert free()>SIZE+8*1024**2
 old=rec['old'][str(pp[0])];stage=pp[0].with_name(pp[0].name+'.vc-r375-restore-pending')
 assert not stage.exists();shutil.copyfile(R,stage);assert sha(stage)==SHA
 os.chmod(stage,old['mode']);os.utime(stage,ns=(old['atime_ns'],old['mtime_ns']));os.replace(stage,pp[0])
 for p in pp[1:]:swap(p,pp[0])
 for p in pp:
  now=info(p);prior=rec['old'][str(p)];assert now['mtime_ns']==prior['mtime_ns'] and now['mode']==prior['mode'] and now['bytes']==prior['bytes'] and now['links']==3 and sha(p)==SHA
 assert key(info(pp[0]))!=key(info(R));verify_evidence(m);assert sha(R)==SHA
 write(D/f'wasm-r{rev}-restore-receipt.json',{'plan_sha256':pin,'restored_revision':rev,'independent_three_link_group':True,'old_mode_mtime_sha_restored':True,'remote_changed':False})
if sys.argv[1]=='freeze':freeze()
else:
 path=D/'wasm-dedup-plan.json';pin=sys.argv[2];assert sha(path)==pin;m=load(path)
 if sys.argv[1]=='dedup':perform(m,pin)
 elif sys.argv[1]=='restore':restore(m,pin,int(sys.argv[3]))
 else:raise ValueError(sys.argv[1])
