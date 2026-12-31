"""Exact, reversible archive of three obsolete local R30/R32 staging pack hardlink groups only. No network."""
from pathlib import Path
import json,hashlib,os,stat,sys
W=Path(__file__).resolve().parent.parent; DROOT=Path(__file__).resolve().parent
R=Path('/tmp/vc-r273-native-export-artifacts/output/frontier-r273-native-playable-private.pck')
REF='6e990402bac52d058d8e584c67648578baf4f474589a05bdb2004ca683532423'
HELP=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
HELP_SHA='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'
C=Path('/tmp/vc-r32-candidate/manifest.json'); CS='8a761fb96c0a9e906a225ff7494e47b5c918d020b0f2700a210a90f4d54fc0dc'
PINS={
 'r32-base':('/tmp/vc-r32-candidate/package/index.pck','index.pck',57980276,'0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344',55),
 'r30-recovery':('/tmp/vc-r32-work/pack/r30/index.pck','recovery-r30-3f245f13a5e0fa75.pck',57983476,'3f245f13a5e0fa7530b8b5924828d136c39cde83421ad3d51607852c3395c14c',55),
 'r32-deployment-local':('/tmp/vc-r32-work/pack/r32/index.pck','deployment-r32-76da90a818d737ac.pck',57983572,'76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe',53)}
PROTECTED=('r113','r243','r248','r273','r329','r336','r342','r346','r354','r361','r366')
H=lambda b:hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def row(p):
 s=p.stat();return {'inode':s.st_ino,'device':s.st_dev,'links':s.st_nlink,'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode),'mtime_ns':s.st_mtime_ns}
def free():s=os.statvfs('/tmp');return s.f_bavail*s.f_frsize
def guard_source(rev):
 path,name,n,digest,count=PINS[rev];primary=Path(path)
 assert not primary.is_symlink() and primary.is_file() and row(primary)['bytes']==n and row(primary)['links']==count and sha(primary)==digest
 assert sha(C)==CS and load(C)['files'][name]=={'bytes':n,'sha256':digest},load(C)['files'][name]
 key=(primary.stat().st_dev,primary.stat().st_ino); files=[]
 for root,dirs,names in os.walk('/tmp'):
  dirs[:]=[d for d in dirs if not Path(root,d).is_symlink() and (root!='/tmp' or d.startswith('vc-'))]
  if root=='/tmp':continue
  for f in names:
   if not f.endswith('.pck'):continue
   p=Path(root,f)
   if p.is_symlink():continue
   try:s=p.stat()
   except OSError:continue
   if (s.st_dev,s.st_ino)!=key:continue
   assert p.name==name or p==primary, p
   assert not any(p.parts[2].startswith('vc-'+r+'-') for r in PROTECTED),p
   files.append(p)
 files=[primary]+sorted(p for p in files if p!=primary)
 assert len(files)==count and all(row(p)==row(primary) for p in files)
 assert not any(p in [R] for p in files)
 live=[]
 for task in Path('/proc').iterdir():
  if not task.name.isdigit() or int(task.name)==os.getpid():continue
  try:
   cmd=(task/'cmdline').read_bytes()
   args=cmd.split(b'\0')
   if any(a==str(p).encode() or a.endswith(b'='+str(p).encode()) for a in args for p in files):live.append((task.name,'cmdline'))
  except OSError:pass
  try:
   for f in (task/'fd').iterdir():
    try:s=f.stat()
    except OSError:continue
    if (s.st_dev,s.st_ino)==key:live.append((task.name,'fd'))
  except OSError:pass
 assert not live,live
 return files
def evidence(paths):
 exact={C:CS}
 for f in ('r30-reconstruction.json','qualification-r32.json','r30-source-manifest.json','exact-base-manifest.json','r30-export.log','r32-export.log','cache-rehydration.json','fresh-export.log'):
  p=Path('/tmp/vc-r32-work/pack')/f;assert p.is_file();exact[p]=sha(p)
 for directory in {p.parent for p in paths}:
  for p in directory.iterdir():
   if p in paths or not p.is_file() or p.is_symlink():continue
   if p.suffix.lower() in ('.json','.log','.png','.jpg','.jpeg','.webp','.md','.txt','.html','.js','.mjs'):
    exact[p]=sha(p)
 return {str(k):v for k,v in sorted(exact.items())}
def check_evidence(m):assert all(sha(Path(k))==v for k,v in m['evidence'].items())
def build(rev,D):
 paths=guard_source(rev);target=paths[0];assert not D.exists();assert sha(R)==REF and sha(HELP)==HELP_SHA
 D.mkdir();sys.path.insert(0,str(HELP.parent));from inspect_spacing_pck import Pack
 A=Pack(target);B=Pack(R);lk={(v['bytes'],v['md5']):v for v in B.entries.values()}
 at=lp=0;ext=[]
 with target.open('rb') as o,R.open('rb') as r,(D/'literals.bin').open('xb') as lit:
  def literal(n):
   nonlocal at,lp
   if n==0:return
   assert n>0 and lp+n<12*1024**2,(rev,lp,n)
   o.seek(at);b=o.read(n);assert len(b)==n;lit.write(b);ext.append(['L',at,n,lp,H(b)]);at+=n;lp+=n
  for e in sorted(A.entries.values(),key=lambda v:v['offset']):
   n=e['bytes'];off=e['offset']
   if not n:continue
   literal(off-at);q=lk.get((n,e['md5']))
   if q:
    o.seek(at);r.seek(q['offset']);b=o.read(n);c=r.read(n)
    if b==c:ext.append(['R',at,n,q['offset'],H(b)]);at+=n;continue
   literal(n)
  literal(target.stat().st_size-at)
 m={'schema':'vc-r375-early-local-pack-archive/1','revision':rev,'target_paths':[str(p) for p in paths],'target_rows':{str(p):row(p) for p in paths},'target_sha256':PINS[rev][3],'target_bytes':PINS[rev][2],'reference':str(R),'reference_sha256':REF,'literal_sha256':sha(D/'literals.bin'),'literal_bytes':lp,'extents':ext,'evidence':evidence(paths),'remote_changed':False}
 write(D/'manifest.json',m);print('built',rev,len(ext),lp,sha(D/'manifest.json'),flush=True)
def verify_stream(D,m,target=None,dest=None):
 assert sha(R)==REF and sha(D/'literals.bin')==m['literal_sha256'];h=hashlib.sha256();at=lp=0
 with R.open('rb') as r,(D/'literals.bin').open('rb') as l:
  for typ,dst,n,src,di in m['extents']:
   assert dst==at and typ in ('R','L') and n>0
   f=r if typ=='R' else l;f.seek(src)
   if typ=='L':assert src==lp;lp+=n
   hh=hashlib.sha256();rem=n
   while rem:
    b=f.read(min(rem,1024**2));assert len(b)>0
    if target is not None:assert target.read(len(b))==b
    if dest is not None:dest.write(b)
    hh.update(b);h.update(b);rem-=len(b)
   assert hh.hexdigest()==di;at+=n
 if target is not None:assert target.read(1)==b''
 assert at==m['target_bytes'] and lp==m['literal_bytes'] and h.hexdigest()==m['target_sha256'];return at
def retire(rev,D):
 m=load(D/'manifest.json');paths=guard_source(rev)
 assert m['target_paths']==[str(p) for p in paths] and m['target_rows']=={str(p):row(p) for p in paths}
 check_evidence(m)
 with paths[0].open('rb') as o:verify_stream(D,m,target=o)
 # Last minute exact reference/process/path guard before retiring a single local derivative inode.
 assert guard_source(rev)==paths and sha(D/'manifest.json')==manifest_pin
 before=free()
 for p in paths:p.unlink()
 assert all(not p.exists() for p in paths);check_evidence(m);assert sha(R)==REF
 # All exact bytes remain reconstructible without network.
 verify_stream(D,m)
 d={'schema':'vc-r375-early-local-pack-retire/1','revision':rev,'restorable':True,'remote_changed':False,'source_or_screenshot_removed':False,'target_bytes':m['target_bytes'],'target_sha256':m['target_sha256'],'target_links':len(paths),'literal_bytes':m['literal_bytes'],'manifest_sha256':manifest_pin,'evidence_count':len(m['evidence']),'freed_tmp_bytes':free()-before,'tmp_free_after':free()}
 write(D/'retirement-receipt.json',d);print(d,flush=True)
def restore(rev,D):
 m=load(D/'manifest.json');assert sha(D/'manifest.json')==manifest_pin
 check_evidence(m);paths=[Path(p) for p in m['target_paths']]
 assert all(not p.exists() and p.parent.is_dir() for p in paths)
 if free()<m['target_bytes']+8*1024**2:raise RuntimeError('insufficient free temp space before restoring')
 stage=paths[0].with_name(paths[0].name+'.exact-restore-pending')
 assert not stage.exists()
 with stage.open('xb') as f:verify_stream(D,m,dest=f)
 assert sha(stage)==m['target_sha256']
 old=m['target_rows'][str(paths[0])];os.chmod(stage,old['mode']);os.utime(stage,ns=(old['mtime_ns'],old['mtime_ns']));os.replace(stage,paths[0])
 for p in paths[1:]:os.link(paths[0],p)
 assert len(paths)==paths[0].stat().st_nlink and all(sha(p)==m['target_sha256'] for p in paths)
 check_evidence(m);write(D/'restore-receipt.json',{'restored_links':len(paths),'target_sha256':m['target_sha256'],'remote_changed':False})
rev,mode=sys.argv[1:3];D=DROOT/rev
if mode=='archive':build(rev,D)
else:
 manifest_pin=sys.argv[3];assert sha(D/'manifest.json')==manifest_pin
 if mode=='retire':retire(rev,D)
 elif mode=='restore':restore(rev,D)
 else:raise ValueError(mode)
