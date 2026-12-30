from pathlib import Path
import hashlib,json,os,shutil,sys
D=Path(__file__).resolve().parent; W=D.parent.parent; B=W/'vc-r276-integrated-private-source'; P=B/'project'; T=D/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def scan(p):
 out={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():out[f.relative_to(p).as_posix()]=sha(f)
 return out
r=json.loads((B/'actual-import-receipt.json').read_text()); assert sha(B/'actual-import-receipt.json')=='d0d20b0481164890a7f1a91ac210a8dcdde55635eaf937e8b85ffc55eb46b953'
ledger=B/'actual-full-files.json'; assert sha(ledger)==r['full_files_sha256']; orig=json.loads(ledger.read_text()); assert scan(P)==orig
k='frontier_r78_native_detailed_keep.gd'; aft='0f9a80c37089c6f2646e050a2c121b89d91e3cd3db6efe59fedda3ce522c72c7'; assert orig[k]=='742d6a513bcea9cb2cdd08783cd62bcfd6860ac74646d5d5dc57793b484d7cd3'; cand=W/'vc-r278-real-fort-watchtower-pair-prep'/k; assert sha(cand)==aft
expected=orig|{k:aft}
source={x:h for x,h in expected.items() if not x.startswith('.godot/')}; imported={x:h for x,h in expected.items() if x.startswith('.godot/imported/')}
assert source==json.loads((D.parent/'expected-source-files.json').read_text()) and imported==json.loads((D.parent/'expected-import-files.json').read_text())
def link(k):
 p=Path(k)
 return k.startswith('.godot/imported/') or (p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'})
if sys.argv[1]=='prepare':
 assert not T.exists()
 copies=sum((P/x).stat().st_size for x in orig if not link(x)); free=shutil.disk_usage(D).free
 assert free>copies+65*1024*1024+5*1024*1024
 T.mkdir()
 for x,h in orig.items():
  dst=T/x;dst.parent.mkdir(parents=True,exist_ok=True)
  if link(x):os.link(P/x,dst)
  else:shutil.copy2(cand if x==k else P/x,dst);assert not os.path.samefile(P/x,dst)
 assert scan(T)==expected and scan(P)==orig
 assert shutil.disk_usage(D).free>=65*1024*1024
 print('STAGED',len(orig),'copy_bytes',copies,'free',shutil.disk_usage(D).free)
elif sys.argv[1]=='verify':
 assert scan(T)==expected and scan(P)==orig; print('ORIGINAL_AND_STAGE_FULL_BYTES_UNCHANGED',len(orig))
