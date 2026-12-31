from pathlib import Path
import json,hashlib,os,sys,stat
W=Path(__file__).resolve().parent.parent
R=Path('/tmp/vc-r273-native-export-artifacts/output/frontier-r273-native-playable-private.pck')
REF='6e990402bac52d058d8e584c67648578baf4f474589a05bdb2004ca683532423'
HELP=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
PIN={
'52':('/tmp/vc-r52-native-spacing-export','/tmp/spacing-r52-dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','stage-receipt.json','spacing-r52-manifest.json','frontier-spacing-r52.pck','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00','09277268baa7ebe18bd19411647fde7189701be72eacfd9f415053eba8b70412','89cc33f466cc3c12e129d01df257ad74b996de374980cd36777084c21a6bb0e7',58297416,['/tmp/vc-r52-spacing-native-smoke']),
'48':('/tmp/vc-r48-native-duel-export','/tmp/vc-r48-duel-private','duel-stage-receipt-r48.json','duel-pilot-manifest-r48.json','frontier-duel-r48.pck','7ff3dd7c7700c6b46437df9caa151c28500b78f11cf2275f8e502278a2eb4c93','f973c6d9042bbe769112b825fefd8ef8fb0cff55f710da083179900613be3f70','',58267224,['/tmp/vc-r48-native-restore-proof','/tmp/vc-r48-movement-native-proof','/tmp/vc-r48-work'])}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def row(p):
 a=p.stat();return {'inode':a.st_ino,'device':a.st_dev,'links':a.st_nlink,'bytes':a.st_size,'mode':stat.S_IMODE(a.st_mode),'mtime':a.st_mtime_ns}
def safe_files(rev):
 ex0,st0,sn,mn,pn,ps,es,ss,sz,ad=PIN[rev];ex=Path(ex0);st=Path(st0)
 E=load(ex/'export-receipt.json');S=load(st/sn);M=load(st/mn)
 assert sha(ex/'export-receipt.json')==es==S['export_receipt_sha256'] and (not ss or sha(st/sn)==ss)
 assert S['manifest_sha256']==sha(st/mn) and E['actual_export'] and not E['public'] and S['private'] and not S['public']
 assert E['outputs'][pn]=={'bytes':sz,'sha256':ps} and S['pack']['bytes']==sz and S['pack']['sha256']==ps
 paths=[ex/pn,st/S['pack']['path']];e={}
 def checked(p,r):
  if p in paths:return
  assert p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],str(p);e[str(p)]=r['sha256']
 for n,r in E['outputs'].items():checked(ex/n,r)
 if rev=='48':
  for n,r in S['files'].items():checked(st/n,r)
 else:
  for k in ['engineJS','wasm']:checked(st/M[k]['path'],M[k])
  for n,r in M['otherEngineAssets'].items():checked(st/n,r)
 for d in [ex,st]+[Path(x) for x in ad]:
  for p in d.iterdir():
   if p not in paths and p.is_file() and not p.is_symlink():e[str(p)]=sha(p)
 if rev=='52':
  B=load(Path(ad[0])/'receipt.json');x=B['diagnostic_unqualified_screenshot'];checked(Path(ad[0])/x['path'],x)
 return paths,e
def guard(paths,rev):
 p0=paths[0];rv=PIN[rev];rows={str(p):row(p) for p in paths}
 assert all(not p.is_symlink() and p.stat().st_nlink==2 and p.stat().st_size==rv[-2] and sha(p)==rv[5] for p in paths) and len({(p.stat().st_dev,p.stat().st_ino) for p in paths})==1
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
 D=W/f'vc-r279-next-main/archived-r{rev}-pck-exact-extents';paths,e=safe_files(rev);rows=guard(paths,rev);target=paths[0];target_sha=PIN[rev][5]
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
