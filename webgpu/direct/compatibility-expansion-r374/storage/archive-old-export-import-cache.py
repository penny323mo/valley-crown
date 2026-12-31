"""Reversible retirement of exact duplicated generated export-import cache files.
No source/user assets, packs, browser evidence or remote change. Retain exact actual
import and export receipts; restore separate copies and original permissions/time."""
from pathlib import Path
import hashlib,json,os,shutil,stat,sys
W=Path(__file__).resolve().parents[1]
PINS={
 "321":("6590bd570d7035d19090c46c8da34c9f8d23005cb42e3b471a6f5dba0325b504","9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20"),
 "366":("f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2","3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db"),
 "354":("f75ce1fac153d47bbc0ce0299f2a5c919e29ac004da7ec3d80d220f637f21d32","63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6"),
 "361":("8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655","176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1"),
 "329":("6bdd16da2bac9b4af16c46d3799bef3dab15d663bd728432f6cb70e467741b6a","37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00"),
 "336":("4cd881ea7d11fc4d0e9c3889bf2198b887a6eab1fd1dcbbe1748777d331ab0f2","09e4a17dd730d104710b75986bd609bfafa0d1ae3a67574a47ceb2b407a013d8"),
 "342":("d44b204206c33ec18ceeef23b6d0a2e57f16465e8b1bc93587b8043533b6ff87","0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0"),
 "346":("d3b1f9bf1211129a9f4fea45b7b403c327d2d6b0a4c542477fd2378309f4fbed","7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415")
}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
rev,mode=sys.argv[1:];assert rev in PINS and mode in ('archive','retire','restore')
E=W/f'vc-r{rev}-split-native-only-export';B=W/f'vc-r{rev}-integrated-private-source';D=W/f'vc-r279-next-main/archived-r{rev}-export-import-cache';T=E/'project';R=B/'project'
ep,ip=PINS[rev];er=E/'export-receipt.json';ir=B/'actual-import-receipt.json'
assert sha(er)==ep and sha(ir)==ip
e=read(er);i=read(ir);assert e['actual_export'] and e['native_only_private'] and not e['public'] and e['actual_import_receipt_sha256']==ip and i['actual_import_exit']==0
ledger=B/'actual-import-files.json';assert sha(ledger)==i['import_files_sha256']
ref=read(ledger);assert len(ref)==810 and all(k.startswith('.godot/imported/') for k in ref)
exact={k:v for k,v in e['source_after'].items() if k.startswith('.godot/imported/')}
assert exact==ref
def check_idle():
 hits=[]
 for p in Path('/proc').iterdir():
  if not p.name.isnumeric() or int(p.name)==os.getpid():continue
  try:
   if str(E).encode() in (p/'cmdline').read_bytes() or str(T).encode() in (p/'cwd').readlink().as_posix().encode():hits.append(p.name)
  except OSError:pass
  try:
   for fd in (p/'fd').iterdir():
    if str(T) in fd.readlink().as_posix():hits.append(p.name+'fd')
  except OSError:pass
 assert not hits,hits
def verify_original():
 rows={};check_idle();actual={str(f.relative_to(T)) for f in (T/'.godot/imported').iterdir() if f.is_file() and not f.is_symlink()}
 assert actual==set(ref)
 for k,h in sorted(ref.items()):
  a,b=T/k,R/k;assert a.is_file() and b.is_file() and not a.is_symlink() and not b.is_symlink()
  st=a.stat();sr=b.stat()
  assert st.st_ino!=sr.st_ino and st.st_nlink==1 and st.st_size==sr.st_size and sha(a)==sha(b)==h
  rows[k]={'sha256':h,'bytes':st.st_size,'mode':stat.S_IMODE(st.st_mode),'mtime_ns':st.st_mtime_ns}
 return rows
if mode=='archive':
 assert not D.exists();rows=verify_original();D.mkdir()
 write(D/'manifest.json',{'revision':rev,'source_ref':str(R),'target':str(T),'export_receipt_sha256':ep,'import_receipt_sha256':ip,'files':rows,'exact_independent_bytes':sum(x['bytes'] for x in rows.values())})
 print('archive',rev,len(rows),sha(D/'manifest.json'))
else:
 m=read(D/'manifest.json');assert m['export_receipt_sha256']==ep and m['import_receipt_sha256']==ip and m['source_ref']==str(R) and m['target']==str(T)
 if mode=='retire':
  assert not (D/'retirement-receipt.json').exists();rows=verify_original();assert rows==m['files'];before=shutil.disk_usage(W).free
  check_idle()
  for k in rows:(T/k).unlink()
  assert all(not (T/k).exists() and sha(R/k)==v['sha256'] for k,v in rows.items())
  write(D/'retirement-receipt.json',{'revision':rev,'manifest_sha256':sha(D/'manifest.json'),'exact_restorable_files':len(rows),'exact_restorable_bytes':m['exact_independent_bytes'],'workspace_freed_bytes':shutil.disk_usage(W).free-before,'all_original_import_reference_bytes_preserved':True,'all_raw_source_pack_and_evidence_preserved':True,'remote_changed':False})
  print('retired',rev,read(D/'retirement-receipt.json'))
 else:
  re=read(D/'retirement-receipt.json');assert sha(D/'manifest.json')==re['manifest_sha256'] and shutil.disk_usage(W).free>m['exact_independent_bytes']+16*1024**2
  check_idle()
  assert all(not (T/k).exists() and sha(R/k)==v['sha256'] for k,v in m['files'].items())
  for k,v in m['files'].items():
   a,b=T/k,R/k
   with b.open('rb') as f,a.open('xb') as o:shutil.copyfileobj(f,o)
   os.chmod(a,v['mode']);os.utime(a,ns=(v['mtime_ns'],v['mtime_ns']));assert sha(a)==v['sha256']
  print('restored',rev,len(m['files']))
