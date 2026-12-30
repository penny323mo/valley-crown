#!/usr/bin/env python3
"""Exact local archival of only old R314 historical PCK against permanently retained R273/R274.
Three explicit phases: archive (no deletion), retire (separate authority), restore.
Do not execute during live browser or before parent approval. No network.
"""
import argparse, hashlib, json, os, pathlib as P, shutil, stat, sys
D=P.Path(__file__).resolve().parent; W=D.parent; T=P.Path('/tmp')
HELP=T/'vc-r55-prep/native-four-integration/inspect_spacing_pck.py'
HELP_SHA='c3c7259faa0fb7b6ddfb46ee9c9a3b0041eab8bf9f1acda1d3e46b784d5280db'
REF='273'; MAX_LITERAL=8*1024**2; MAX_TOTAL=12*1024**2; CHUNK=1024**2
PINS={'273': {'pack': '6e990402bac52d058d8e584c67648578baf4f474589a05bdb2004ca683532423', 'size': 273405556, 'alloc': 273408000, 'inode': 370368, 'export': '93c64198ab12bf92bf4887a069588f2f191630015e14aae405fd788d6af2e266', 'source': '97785d7a887e10c1ba08cc8a61f942b2f1d9a325ce284eed3c7694ab9c040152', 'import': '309a9d1d54ee6b907a5f66b2bf49e009e32b9dd16d59c3229a113c99ff28eeba', 'stages': {'273-native-only-stage': '939b1fd845910dbe5995a9a86d66a21723c1f1dd1a1a65e7bd0001f3aae8bd3e', '274-native-adoption-stage': '3afaccb60674ba58a6c79991196711bcf21088c6f3fce461223534ccded2e768'}, 'proofs': {'vc-r274-native-web-safe-understory-browser-proof': ['274-native-adoption-stage', '624ae0839210c91c3ee81aa027d9c6da5bcd10a28004e6bfc10a2509360c4501']}}, '314': {'pack': 'dc57bd7368532c75c3e12e18615854cac8f7215b426753d8c2287e4c5820cf1c', 'size': 273958924, 'alloc': 273960960, 'inode': 391415, 'export': '16cee345efb64c44df20118d41e0575eb9f9bb904a54456d0c59e69690242e4a', 'source': 'cffc78a3b72d3d3075cc14d28d70bc096c0b241feafa801ad0624ca7f2557e29', 'import': '4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2', 'stages': {'314-native-original-stage': '38e5818b902240ba1863e5bd80932b303596588a88bf3389741a9c40d3a7835a', '315-native-adoption-stage': '27c8e4424f506812b58f48a6d38df3a176002f5bd497763346a09c2d53ee2cb9'}, 'proofs': {'vc-r315-six-title-paid-native-dispatch-browser-proof': ['315-native-adoption-stage', '6238ab1cedef58a5af39f66ec7d64b7f4ae5c83a2b69f5d996646dd1de89f85b']}}}
def need(v,msg):
 if not v:raise RuntimeError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,j):
 with p.open('x') as f:json.dump(j,f,sort_keys=True,separators=(',',':'));f.write('\n')
def stem(r):return f'frontier-r{r}-native-playable-private'
def full(r):return T/f'vc-r{r}-native-export-artifacts/output'/(stem(r)+'.pck')
def paths(r):return [full(r)]+[T/('vc-r'+s)/(stem(r)+'-'+PINS[r]['pack']+'.pck') for s in PINS[r]['stages']]
def archive_dir(r):
 need(r == '314','never archive R273/R274/R113/R124/R127/R142/R196/R248 reference/current artifacts')
 return D/f'archived-r{r}-pck-exact-extents'
def row(p,hash_bytes=True):
 s=p.stat();need(p.is_file() and not p.is_symlink() and stat.S_ISREG(s.st_mode),'regular exact path '+str(p))
 d={'bytes':s.st_size,'device':s.st_dev,'inode':s.st_ino,'links':s.st_nlink,'mode':s.st_mode&511,'allocated_bytes':s.st_blocks*512,'mtime_ns':s.st_mtime_ns}
 if hash_bytes:d['sha256']=sha(p)
 return d
def process_guard(rs):
 # Only visible process namespace; inspect old release directories without reporting commands.
 dirs=[str(p.parent) for r in rs for p in paths(r)]+[str(W/k) for r in rs for k in PINS[r]['proofs']];hits=[];seen=0;me=os.getpid();parent=os.getppid()
 for p in P.Path('/proc').iterdir():
  if not p.name.isdecimal() or int(p.name) in (me,parent):continue
  try:
   z=[os.readlink(p/'cwd'),(p/'cmdline').read_bytes().decode('utf-8','replace')]
   for f in (p/'fd').iterdir():
    try:z.append(os.readlink(f))
    except OSError:pass
   try:z.append((p/'maps').read_text(errors='replace'))
   except OSError:pass
   seen+=1
   if any(d in x for d in dirs for x in z):hits.append(int(p.name))
  except OSError:pass
 need(not hits,'visible process uses old PCK release '+str(hits));return seen
def evidence(r,require_full=True):
 pin=PINS[r];e=W/f'vc-r{r}-split-native-only-export/export-receipt.json';s=W/f'vc-r{r}-integrated-private-source';src=s/'source-receipt.json';imp=s/'actual-import-receipt.json';E=read(e);I=read(imp)
 need(sha(e)==pin['export'] and E['pack_sha256']==pin['pack'] and sha(src)==E['source_receipt_sha256']==pin['source'] and sha(imp)==E['actual_import_receipt_sha256']==pin['import'],'exact old source/import/export receipt chain '+r)
 f=[e,src,imp]
 for k,x in E['files'].items():
  z=full(r).parent/k
  if not k.endswith('.pck'):
   need(z.is_file() and not z.is_symlink() and z.stat().st_size==x['bytes'] and sha(z)==x['sha256'],'exact non-PCK export artifact '+str(z));f.append(z)
 for typ in ('source','import','full'):
  x=s/f'actual-{typ}-files.json';need(sha(x)==I[typ+'_files_sha256'],'exact source ledger '+r+typ);f.append(x)
 for name in ('export.exit','export.log','immutable-art-link-ledger.json','split-output-location.json'):
  x=e.parent/name
  if x.is_file():f.append(x)
 for k,h in pin['stages'].items():
  p=T/('vc-r'+k);sr=p/'stage-receipt.json';J=read(sr)
  need(sha(sr)==h and J['pack_sha256']==pin['pack'] and J['actual_export_sha256']==pin['export'],'exact old stage receipt '+k)
  m=p/'native-only-manifest.json';need(sha(m)==J['manifest_sha256'],'exact old stage manifest '+k);f.extend([sr,m])
  pk=stem(r)+'-'+pin['pack']+'.pck';need(J['files'][pk]=={'bytes':pin['size'],'sha256':pin['pack']},'old stage PCK ledger '+k)
  for n,x in J['files'].items():
   z=p/n
   if n!=pk:
    need(z.is_file() and not z.is_symlink() and z.stat().st_size==x['bytes'] and sha(z)==x['sha256'],'exact non-PCK stage artifact '+str(z));f.append(z)
 for n,(k,expected_browser_receipt) in pin['proofs'].items():
  p=W/n;rec=p/'receipt.json';J=read(rec)
  need(sha(rec)==expected_browser_receipt and J['pack_sha256']==pin['pack'] and J['stage_sha256']==pin['stages'][k],'exact old actual browser receipt linkage '+n)
  if J.get('screenshot'):
   v=J['screenshot'];need(sha(p/v['path'])==v['sha256'],'exact actual old screenshot '+n)
  f.extend(x for x in (p.rglob('*') if r=='314' else p.iterdir()) if x.is_file() and not x.is_symlink())
 if r=='314':
  for n in ('vc-r317-six-caps-active-scene-correction-prep/audit.py','vc-r321-split-private-six-web-prep/recipe.py','vc-r321-split-private-six-web-prep/source_only_audit.py'):
   z=W/n;need(z.is_file() and not z.is_symlink(),'preserved historical dependent script '+n);f.append(z)
 if require_full:
  x=full(r);q=row(x)
  need(q['bytes']==pin['size'] and q['sha256']==pin['pack'] and q['mode']==420 and q['links']==len(paths(r)) and q['allocated_bytes']==pin['alloc'],'exact full retained PCK '+r)
  need(all(os.path.samefile(x,p) and not p.is_symlink() for p in paths(r)),'all original PCK paths hardlink exact '+r)
 return {str(p):sha(p) for p in f}
def read_chunks(f,at,n):
 f.seek(at)
 while n:
  b=f.read(min(n,CHUNK));need(bool(b),'truncated extent');n-=len(b);yield b
def compare(a,b,ao,bo,n):
 a.seek(ao);b.seek(bo);h=hashlib.sha256();rem=n
 while rem:
  take=min(rem,CHUNK);x=a.read(take);y=b.read(take);need(len(x)==len(y)==take,'truncated compare')
  if x!=y:return None
  h.update(x);rem-=take
 return h.hexdigest()
def closure(m,literal,sink=None):
 ref=full(REF);need(sha(ref)==PINS[REF]['pack'] and ref.stat().st_size==PINS[REF]['size'],'retained R273 reference immutable')
 need(sha(literal)==m['literal_sha256'] and literal.stat().st_size==m['literal_bytes'],'exact archive literals')
 whole=hashlib.sha256();outpos=0;litpos=0
 with ref.open('rb') as a,literal.open('rb') as b:
  for kind,o,n,p,h in m['extents']:
   need(o==outpos and n>0 and kind in ('R','L'),'exact ordered extent coverage')
   if kind=='L':need(p==litpos and p+n<=m['literal_bytes'],'literal closure');litpos+=n
   else:need(0<=p and p+n<=PINS[REF]['size'],'reference extent in bounds')
   eh=hashlib.sha256()
   for block in read_chunks(a if kind=='R' else b,p,n):
    eh.update(block);whole.update(block)
    if sink:sink.write(block)
   need(eh.hexdigest()==h,'per extent reconstruction SHA')
   outpos+=n
 need(outpos==m['target_bytes'] and litpos==m['literal_bytes'] and whole.hexdigest()==m['target_sha256'],'whole reconstructed SHA and size')
 return {'sha256':whole.hexdigest(),'bytes':outpos,'literal_bytes':litpos,'extent_count':len(m['extents'])}
def archive(r):
 out=archive_dir(r);need(not out.exists(),'fresh archive path');need(shutil.disk_usage(W).free>=MAX_TOTAL+64*1024**2,'archive workspace cap headroom')
 # Preflight exact sources, complete old pack and all original stages/screenshots.
 pins=evidence(r);refpins=evidence(REF);count=process_guard([r,REF])
 need(sha(HELP)==HELP_SHA,'exact PCK reader');sys.path.insert(0,str(HELP.parent));from inspect_spacing_pck import Pack
 src=Pack(full(r));ref=Pack(full(REF));target=PINS[r]
 need(full(r).stat().st_ino==target['inode'],'exact expected pre-retirement target inode')
 # Reference all matching data entries only after byte comparison; preserve every header/gap/directory byte literally.
 out.mkdir();literal=out/'literals.bin';extent=[];outpos=0;litpos=0
 with full(r).open('rb') as a,full(REF).open('rb') as b,literal.open('xb') as lit:
  def add_literal(start,n):
   nonlocal outpos,litpos
   if not n:return
   need(start==outpos and litpos+n<=MAX_LITERAL,'literal budget/coverage')
   h=hashlib.sha256()
   for block in read_chunks(a,start,n):lit.write(block);h.update(block)
   extent.append(['L',start,n,litpos,h.hexdigest()]);litpos+=n;outpos+=n
  for name,v in sorted(src.entries.items(),key=lambda kv:(kv[1]['offset'],kv[0])):
   at,n=v['offset'],v['bytes'];need(at>=0 and at+n<=src.size,'PCK entry bounded')
   if not n:continue
   need(at>=outpos,'PCK nonoverlapping entries')
   add_literal(outpos,at-outpos)
   q=ref.entries.get(name)
   h=compare(a,b,at,q['offset'],n) if q and q['bytes']==n and q['md5']==v['md5'] else None
   if h:extent.append(['R',at,n,q['offset'],h]);outpos+=n
   else:add_literal(at,n)
  add_literal(outpos,src.size-outpos)
 need(litpos==literal.stat().st_size,'literal exact size')
 m={'schema':'vc-older-pck-reference-extent-archive/1','target_release':r,'target_sha256':target['pack'],'target_bytes':target['size'],'reference_release':REF,'reference_path':str(full(REF)),'reference_sha256':PINS[REF]['pack'],'literal_sha256':sha(literal),'literal_bytes':litpos,'extents':extent,'target_paths':[str(p) for p in paths(r)],'target_path_rows':{str(p):row(p,False) for p in paths(r)},'preserved_evidence_sha256':pins,'reference_evidence_sha256':refpins,'visible_processes_scanned':count,'source_or_remote_changed':False,'public':False}
 mf=out/'manifest.json';write(mf,m)
 need(mf.stat().st_size+literal.stat().st_size<=MAX_TOTAL,'archive total cap')
 actual=closure(m,literal);need(evidence(r)==pins and evidence(REF)==refpins,'all preserved evidence/references exact after archive')
 write(out/'archive-receipt.json',{'schema':'vc-older-pck-extent-archive-proof/1','manifest_sha256':sha(mf),'literal_sha256':sha(literal),'stream_reconstruction':actual,'full_original_retained':True,'retired':False,'public':False});print(r,sha(out/'archive-receipt.json'),actual)
def verified(r):
 out=archive_dir(r);m=read(out/'manifest.json');a=read(out/'archive-receipt.json')
 need(m['schema']=='vc-older-pck-reference-extent-archive/1' and m['target_release']==r and m['target_sha256']==PINS[r]['pack'] and m['target_bytes']==PINS[r]['size'] and m['reference_release']==REF and m['reference_path']==str(full(REF)) and m['reference_sha256']==PINS[REF]['pack'] and m['target_paths']==[str(p) for p in paths(r)],'exact archive scope')
 need(sha(out/'manifest.json')==a['manifest_sha256'] and sha(out/'literals.bin')==a['literal_sha256'] and closure(m,out/'literals.bin')==a['stream_reconstruction'],'exact independently reconstructible archive')
 need(evidence(r,False)==m['preserved_evidence_sha256'] and evidence(REF)==m['reference_evidence_sha256'],'all original source/stage/screenshot receipts and reference exact')
 return out,m
def retire(r,approved_sha):
 out,m=verified(r);need(sha(out/'archive-receipt.json')==approved_sha,'exact separately approved archive receipt')
 need(not (out/'retirement-receipt.json').exists(),'one retirement only')
 need(evidence(r)==m['preserved_evidence_sha256'],'exact full original and evidence before retirement')
 p=paths(r);need(all(row(x,False)==m['target_path_rows'][str(x)] for x in p),'all original path inode/mode/bytes unchanged')
 count=process_guard([r,REF]);free0=shutil.disk_usage(T).free
 # Retire only explicit original obsolete pack link paths; all bytes recoverable independently.
 for x in p:
  need(x.stat().st_ino==m['target_path_rows'][str(x)]['inode'],'late inode fence');x.unlink()
 free1=shutil.disk_usage(T).free
 need(all(not x.exists() for x in p) and evidence(r,False)==m['preserved_evidence_sha256'] and evidence(REF)==m['reference_evidence_sha256'],'retire only target paths, preserve all old evidence and R273')
 write(out/'retirement-receipt.json',{'schema':'vc-older-pck-extent-retirement/1','archive_receipt_sha256':approved_sha,'retired_paths':[str(x) for x in p],'reference_retained':True,'actual_tmp_available_before':free0,'actual_tmp_available_after':free1,'actual_tmp_available_delta':free1-free0,'visible_processes_scanned':count,'public':False});print(r,sha(out/'retirement-receipt.json'))
def restore(r):
 out,m=verified(r);need((out/'retirement-receipt.json').is_file(),'explicit retirement evidence')
 p=paths(r);need(all(not x.exists() for x in p),'restore only absent exact original paths')
 need(shutil.disk_usage(T).free>=PINS[r]['alloc']+64*1024**2,'whole restored pack TMP guard')
 count=process_guard([r,REF]);tmp=p[0].with_name(p[0].name+'.exact-restore-tmp');need(not tmp.exists(),'fresh restore temp')
 with tmp.open('xb') as f:actual=closure(m,out/'literals.bin',f)
 need(sha(tmp)==m['target_sha256'] and tmp.stat().st_size==m['target_bytes'],'independent full restored PCK exact')
 q=m['target_path_rows'][str(p[0])];os.chmod(tmp,q['mode']);os.utime(tmp,ns=(q['mtime_ns'],q['mtime_ns']));os.replace(tmp,p[0])
 for x in p[1:]:os.link(p[0],x)
 need(all(os.path.samefile(p[0],x) and sha(x)==m['target_sha256'] for x in p),'all original hardlink paths restored and same bytes')
 need(evidence(r)==m['preserved_evidence_sha256'],'all stage/source/screenshot receipts intact after restore')
 write(out/'restore-receipt.json',{'schema':'vc-older-pck-extent-restore/1','stream_reconstruction':actual,'restored_paths':[str(x) for x in p],'new_inode':p[0].stat().st_ino,'samefile_all':True,'visible_processes_scanned':count,'public':False});print(r,sha(out/'restore-receipt.json'))
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('phase',choices=['archive','retire','restore']);a.add_argument('release',choices=['314']);a.add_argument('--approved-archive-sha');v=a.parse_args()
 if v.phase=='archive':archive(v.release)
 elif v.phase=='retire':retire(v.release,v.approved_archive_sha)
 else:restore(v.release)
