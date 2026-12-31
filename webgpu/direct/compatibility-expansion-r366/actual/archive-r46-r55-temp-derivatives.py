from pathlib import Path
import json,hashlib,os,sys,stat
W=Path(__file__).resolve().parent.parent
R=Path('/tmp/vc-r273-native-export-artifacts/output/frontier-r273-native-playable-private.pck')
REF='6e990402bac52d058d8e584c67648578baf4f474589a05bdb2004ca683532423'
HELP=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
PIN={
'46':('/tmp/vc-r46-native-parallel-export','export-receipt.json','frontier-parallel-r46.pck','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b','58793548fb4569f61f2cf41948a10a93186a16c3a80148f057a53b3232fd1f59',10,58390640),
'55':('/tmp/vc-r55-native-four-export','export-held-evidence.json','frontier-spacing-three-r55.pck','aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41','6a1516d8be717b30ca06e842fb229a53f80dc3dfc089d2256b2cdbf855e35015',8,58338500),
}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def row(p):
 a=p.stat();return {'inode':a.st_ino,'device':a.st_dev,'links':a.st_nlink,'bytes':a.st_size,'mode':stat.S_IMODE(a.st_mode),'mtime':a.st_mtime_ns}
def safe_files(rev):
 ex0,rn,pn,ps,rs,links,sz=PIN[rev];ex=Path(ex0);target=ex/pn
 E=load(ex/rn);assert sha(ex/rn)==rs
 if rev=='46':
  assert E['actual_export'] and E['private'] and not E['public'];out=E['outputs']
 else:
  assert E['actual_export_process'] and not E['gated_export_pass'];out=E['actual_files_unqualified']
 assert out[pn]=={'bytes':sz,'sha256':ps}
 paths=[target];st=target.stat();assert st.st_nlink==links
 # Enumerate complete same-inode link group, limited to named temporary project derivatives.
 for root,dirs,files in os.walk('/tmp'):
  dirs[:]=[d for d in dirs if not Path(root,d).is_symlink() and (root!='/tmp' or d.startswith('vc-'))]
  if root=='/tmp':continue
  for name in files:
   if not name.endswith('.pck'):continue
   f=Path(root,name)
   if f.is_symlink() or f==target:continue
   try:a=f.stat()
   except OSError:continue
   if (a.st_dev,a.st_ino)==(st.st_dev,st.st_ino):
    assert ps in name and name.startswith('frontier-');paths.append(f)
 paths=[target]+sorted(paths[1:]);assert len(paths)==links
 e={}
 for name,r in out.items():
  if name==pn:continue
  f=ex/name;assert f.is_file() and f.stat().st_size==r['bytes'] and sha(f)==r['sha256'];e[str(f)]=r['sha256']
 # Hash all direct adjacent stage references and receipts, and retain all files untouched.
 for d in {f.parent for f in paths}:
  for f in d.iterdir():
   if f in paths or not f.is_file() or f.is_symlink():continue
   if f.suffix in ('.json','.log','.png','.jpg','.webp','.md','.html','.js','.mjs'):
    e[str(f)]=sha(f)
 return paths,e
def guard(paths,rev):
 p0=paths[0];rv=PIN[rev];rows={str(p):row(p) for p in paths}
 assert all(not p.is_symlink() and p.stat().st_nlink==rv[-2] and p.stat().st_size==rv[-1] and sha(p)==rv[3] for p in paths) and len({(p.stat().st_dev,p.stat().st_ino) for p in paths})==1
 o=row(p0);hits=[]
 for p in Path('/proc').iterdir():
  if not p.name.isdigit() or int(p.name)==os.getpid():continue
  try:
   if any(str(t).encode() in (p/'cmdline').read_bytes() for t in paths):hits.append((p.name,'cmd'))
  except OSError:pass
  try:
   for f in (p/'fd').iterdir():
    try:
     s=f.stat()
     if (s.st_dev,s.st_ino)==(o['device'],o['inode']):hits.append((p.name,'fd'))
    except OSError:pass
  except OSError:pass
 assert not hits,hits
 return rows
def run(rev,mode):
 D=W/f'vc-r279-next-main/archived-r{rev}-pck-exact-extents';paths,e=safe_files(rev);rows=guard(paths,rev);target=paths[0];target_sha=PIN[rev][3]
 assert sha(R)==REF and sha(HELP)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'
 if mode=='archive':
  assert not D.exists();D.mkdir();sys.path.insert(0,str(HELP.parent));from inspect_spacing_pck import Pack
  A=Pack(target);B=Pack(R);lk={(v['bytes'],v['md5']):v for v in B.entries.values()}
  at=lp=0;ext=[]
  with target.open('rb') as orig,R.open('rb') as ref,(D/'literals.bin').open('xb') as lit:
   def literal(n):
    nonlocal at,lp
    if n==0:return
    assert n>0 and lp+n<8*1024**2
    orig.seek(at);v=orig.read(n);assert len(v)==n;lit.write(v);ext.append(['L',at,n,lp,hashlib.sha256(v).hexdigest()]);at+=n;lp+=n
   for v in sorted(A.entries.values(),key=lambda v:v['offset']):
    n=v['bytes'];off=v['offset']
    if not n:continue
    literal(off-at);q=lk.get((n,v['md5']))
    if q:
     orig.seek(at);ref.seek(q['offset']);x=orig.read(n);y=ref.read(n)
     if x==y:ext.append(['R',at,n,q['offset'],hashlib.sha256(x).hexdigest()]);at+=n;continue
    literal(n)
   literal(target.stat().st_size-at)
  m={'target_paths':[str(p) for p in paths],'target_rows':rows,'target_sha256':target_sha,'reference':str(R),'reference_sha256':REF,'literal_sha256':sha(D/'literals.bin'),'literal_bytes':lp,'extents':ext,'evidence':e}
  (D/'manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n');print(rev,'archive',len(ext),lp,sha(D/'manifest.json'))
 else:
  m=load(D/'manifest.json');assert rows==m['target_rows'] and e==m['evidence'] and sha(D/'literals.bin')==m['literal_sha256']
  h=hashlib.sha256();at=lp=0
  with target.open('rb') as o,R.open('rb') as r,(D/'literals.bin').open('rb') as l:
   for typ,dst,n,src,digest in m['extents']:
    assert dst==at and n>0 and typ in ('L','R');f=r if typ=='R' else l;f.seek(src);rem=n;hh=hashlib.sha256()
    if typ=='L':assert src==lp;lp+=n
    while rem:
     k=min(rem,1024**2);v=f.read(k);assert len(v)==k and o.read(k)==v;hh.update(v);h.update(v);rem-=k
    assert hh.hexdigest()==digest;at+=n
   assert o.read(1)==b''
  assert at==target.stat().st_size and lp==m['literal_bytes'] and h.hexdigest()==target_sha
  print(rev,'exact verified',at,len(m['extents']),lp,len(e),flush=True)
  if mode=='retire':
   before=os.statvfs(target.parent);assert guard(paths,rev)==rows
   for p in paths:p.unlink()
   assert all(not p.exists() for p in paths) and sha(R)==REF and all(sha(Path(k))==v for k,v in e.items());after=os.statvfs(target.parent)
   d={'revision':rev,'source_or_remote_changed':False,'target_sha256':target_sha,'exact_reconstructed_bytes':at,'manifest_sha256':sha(D/'manifest.json'),'literal_bytes':lp,'evidence_count':len(e),'freed_bytes':(after.f_bavail-before.f_bavail)*after.f_frsize}
   (D/'retirement-receipt.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
run(sys.argv[1],sys.argv[2])
