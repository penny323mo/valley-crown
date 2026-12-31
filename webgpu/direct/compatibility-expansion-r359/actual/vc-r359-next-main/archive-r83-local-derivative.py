from pathlib import Path
import json,hashlib,os,sys,stat
W=Path(__file__).resolve().parent.parent
D=W/'vc-r279-next-main/archived-r83-pck-exact-extents'
ST=W/'vc-r83-four-watchdog-product-private-stage'
EX=W/'vc-r83-four-watchdog-product-export'
BR=W/'vc-r83-four-watchdog-product-browser-proof'
REF=W/'vc-r113-native-only-export/output/frontier-r113-native-playable-private.pck'
HELP=Path('/tmp/vc-r55-prep/native-four-integration/inspect_spacing_pck.py')
target_sha='a93723fc9b58881a209b0071e0e08d1a12671f88de279374bcc89293c79b5e40'
ref_sha='7fb677178d031b25d9232e37737d3506d45cc8f45a0ea163b5a5d7cfe1190c58'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
s=load(ST/'stage-receipt.json');b=load(BR/'receipt.json');e=load(EX/'export-receipt.json');dup=load(EX/'duplicate-output-reconstruction.json')
target=ST/s['pack']['path'];assert s['pack']['sha256']==b['pack_sha256']==e['pack_sha256']==target_sha and b['stage_sha256']==sha(ST/'stage-receipt.json') and s['export_receipt_sha256']==dup['export_receipt_sha256']==sha(EX/'export-receipt.json')
assert sha(HELP)=='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'
assert sha(REF)==ref_sha and REF.stat().st_size==185951464
def row(p):
 s=p.stat();return {'inode':s.st_ino,'device':s.st_dev,'mode':stat.S_IMODE(s.st_mode),'links':s.st_nlink,'size':s.st_size,'mtime':s.st_mtime_ns}
def evfiles():
 ev={}
 for name,r in s['stage_files'].items():
  p=ST/name
  if p==target:continue
  assert p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],str(p)
  ev[str(p)]=r['sha256']
 for r in b['screenshots']:
  p=BR/r['path'];assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256']
 for d in [BR,EX,W/'vc-r83-four-watchdog-product-post-proof',W/'vc-r83-four-watchdog-product-source',W/'vc-r83-four-watchdog-product-proof']:
  for p in d.iterdir():
   if p.is_file() and not p.is_symlink():ev[str(p)]=sha(p)
 ev[str(ST/'stage-receipt.json')]=sha(ST/'stage-receipt.json')
 return ev
def guard():
 r=row(target);assert r['links']==1 and not target.is_symlink() and r['size']==101688060 and sha(target)==target_sha
 hits=[]
 for p in Path('/proc').iterdir():
  if not p.name.isdigit() or int(p.name)==os.getpid():continue
  try:
   if str(target).encode() in (p/'cmdline').read_bytes():hits.append((p.name,'cmd'))
  except OSError:pass
  try:
   for f in (p/'fd').iterdir():
    try:
     q=f.stat()
     if (q.st_dev,q.st_ino)==(r['device'],r['inode']):hits.append((p.name,'fd'))
    except OSError:pass
  except OSError:pass
 assert not hits,hits
 return r
if sys.argv[1]=='archive':
 r=guard();ev=evfiles(); assert not D.exists();D.mkdir()
 sys.path.insert(0,str(HELP.parent));from inspect_spacing_pck import Pack
 A=Pack(target);B=Pack(REF);lookup={(v['bytes'],v['md5']):v for v in B.entries.values()}
 at=lp=0;ext=[]
 with target.open('rb') as orig,REF.open('rb') as ref,(D/'literals.bin').open('xb') as lit:
  def literal(n):
   global at,lp
   if n==0:return
   assert n>0 and lp+n<8*1024**2
   orig.seek(at);v=orig.read(n);assert len(v)==n;lit.write(v);ext.append(['L',at,n,lp,hashlib.sha256(v).hexdigest()]);at+=n;lp+=n
  for v in sorted(A.entries.values(),key=lambda v:v['offset']):
   n=v['bytes'];off=v['offset']
   if not n:continue
   literal(off-at)
   q=lookup.get((n,v['md5']))
   if q:
    orig.seek(at);ref.seek(q['offset']);x=orig.read(n);y=ref.read(n)
    if x==y:ext.append(['R',at,n,q['offset'],hashlib.sha256(x).hexdigest()]);at+=n;continue
   literal(n)
  literal(r['size']-at)
 m={'target':str(target),'target_sha256':target_sha,'target_row':r,'reference':str(REF),'reference_sha256':ref_sha,'literal_sha256':sha(D/'literals.bin'),'literal_bytes':lp,'extents':ext,'evidence':ev}
 (D/'manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n');print('ARCHIVE',len(ext),lp,sha(D/'manifest.json'))
else:
 m=load(D/'manifest.json'); assert guard()==m['target_row'] and evfiles()==m['evidence'] and sha(D/'literals.bin')==m['literal_sha256'] and sha(REF)==m['reference_sha256']
 h=hashlib.sha256();at=lp=0
 with target.open('rb') as o,REF.open('rb') as r,(D/'literals.bin').open('rb') as l:
  for typ,dst,n,src,digest in m['extents']:
   assert dst==at and n>0 and typ in ('L','R')
   f=r if typ=='R' else l;f.seek(src);rem=n;hh=hashlib.sha256()
   if typ=='L':assert src==lp;lp+=n
   while rem:
    k=min(rem,1024*1024);v=f.read(k);assert len(v)==k and o.read(k)==v;h.update(v);hh.update(v);rem-=k
   assert hh.hexdigest()==digest;at+=n
  assert o.read(1)==b''
 assert at==m['target_row']['size'] and lp==m['literal_bytes'] and h.hexdigest()==target_sha
 print('EXACT verified',at,len(m['extents']),lp,'evidence',len(m['evidence']),flush=True)
 if sys.argv[1]=='retire':
  before=os.statvfs(target.parent);assert guard()==m['target_row'];target.unlink()
  assert not target.exists() and sha(REF)==ref_sha and all(sha(Path(k))==v for k,v in m['evidence'].items())
  after=os.statvfs(target.parent)
  receipt={'source_or_remote_changed':False,'target_sha256':target_sha,'exact_reconstructed_bytes':at,'manifest_sha256':sha(D/'manifest.json'),'literal_bytes':lp,'evidence_count':len(m['evidence']),'freed_bytes':after.f_bavail*after.f_frsize-before.f_bavail*before.f_frsize}
  (D/'retirement-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
