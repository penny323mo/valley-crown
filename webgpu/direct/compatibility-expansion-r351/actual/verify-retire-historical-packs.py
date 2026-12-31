from pathlib import Path
import hashlib,json,os,sys,stat
W=Path(__file__).resolve().parent.parent/'vc-r279-next-main'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(rev,do_retire=False):
 d=W/f'archived-r{rev}-pck-exact-extents';m=json.loads((d/'manifest.json').read_text());r=json.loads((d/'archive-receipt.json').read_text())
 assert sha(d/'manifest.json')==r['manifest_sha256'];assert sha(d/'literals.bin')==m['literal_sha256']==r['literal_sha256']; ref=Path(m['reference_path']);assert (rev==321 or ref.stat().st_size==m['reference_bytes']) and sha(ref)==m['reference_sha256']; expected={96:'3d1f63045d141a95422fe84a6e7205176a80414b30875579470a4a47bf3c310a',321:'69b90c921ca6bf0f53a861e8c7028fe2ac8a483a678522046a92c85b6cd85c1d'}[rev]; assert expected==m['target_sha256']; paths=[Path(p) for p in m['target_paths']]; assert len(paths)==(1 if rev==96 else 3);assert all(p.suffix=='.pck' and f'r{rev}-' in str(p) and p!=ref and not p.is_symlink() for p in paths);inodes=set()
 for p in paths:
  s=p.stat();a=m['target_path_rows'][str(p)];obs=dict(allocated_bytes=s.st_blocks*512,bytes=s.st_size,device=s.st_dev,inode=s.st_ino,links=s.st_nlink,mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns);assert obs==a and s.st_nlink==len(paths) and sha(p)==expected;inodes.add((s.st_dev,s.st_ino))
 assert len(inodes)==1
 evidence=m['preserved_evidence_sha256'];re=evidence|m['reference_evidence_sha256'];assert not(set(m['target_paths'])&set(re));assert all(sha(p)==h for p,h in re.items())
 reconstructed=hashlib.sha256();offset=0;literal=0
 with ref.open('rb') as R,(d/'literals.bin').open('rb') as L,paths[0].open('rb') as O:
  for typ,dst,size,src,hash0 in m['extents']:
   assert typ in ('R','L') and dst==offset and size>0 and src>=0;f=R if typ=='R' else L;f.seek(src);h=hashlib.sha256();remaining=size
   if typ=='L':assert src==literal;literal+=size
   while remaining:
    n=min(remaining,1024*1024);b=f.read(n);orig=O.read(n);assert len(b)==n and orig==b;h.update(b);reconstructed.update(b);remaining-=n
   assert h.hexdigest()==hash0;offset+=size
  assert O.read(1)==b''
 assert offset==m['target_bytes'] and literal==m['literal_bytes'] and reconstructed.hexdigest()==expected and r['stream_reconstruction']['sha256']==expected
 # Check no user/application process references the exact local derivative via fd or cmdline. Restricted process access is not claimed exhaustive.
 hits=[];count=0;me=str(os.getpid()); needles=[str(p).encode() for p in paths]
 for p in Path('/proc').iterdir():
  if not p.name.isdigit() or p.name==me:continue
  try:
   args=(p/'cmdline').read_bytes();count+=1
   if any(n in args for n in needles):hits.append((p.name,'command'))
  except OSError:pass
  try:
   for f in (p/'fd').iterdir():
    try:
     s=f.stat()
     if (s.st_dev,s.st_ino) in inodes:hits.append((p.name,'file descriptor'))
    except OSError:pass
  except OSError:pass
 assert not hits,hits
 space=os.statvfs(paths[0].parent);free=space.f_bavail*space.f_frsize
 out={'revision':rev,'independent_verified':True,'target_sha256':expected,'target_bytes':offset,'literal_bytes':literal,'extents':len(m['extents']),'all_exact_evidence_count':len(re),'reference_preserved_sha256':m['reference_sha256'],'paths':m['target_paths'],'archive_receipt_sha256':sha(d/'archive-receipt.json'),'restore_script_sha256':sha(W/(f'old-r{rev}-workspace-pck-extent-archive.py' if rev==96 else f'old-r{rev}-tmp-pck-extent-archive.py')),'visible_processes_scanned':count,'visible_active_references':hits,'before_free_bytes':free,'remote_or_original_source_changed':False}
 if do_retire:
  for p in paths:assert p.is_file() and (p.stat().st_dev,p.stat().st_ino) in inodes
  for p in paths:p.unlink()
  assert all(not p.exists() for p in paths) and sha(ref)==m['reference_sha256'] and all(sha(p)==h for p,h in re.items());space=os.statvfs(paths[0].parent);out['after_free_bytes']=space.f_bavail*space.f_frsize;out['freed_bytes']=out['after_free_bytes']-free;out['retired_exact_local_generated_pack_only']=True;(d/'retirement-receipt.json').write_text(json.dumps(out,indent=2)+'\n')
 return out
for v in [96,321]:print(json.dumps(check(v,'--retire-verified' in sys.argv)),flush=True)
