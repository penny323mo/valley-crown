from pathlib import Path
import hashlib,json,os
D=Path(__file__).resolve().parent.parent/'vc-r279-next-main/archived-r87-pck-exact-extents'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=json.loads((D/'manifest.json').read_text())
r=json.loads((D/'retirement-receipt.json').read_text())
assert sha(D/'manifest.json')==r['manifest_sha256'] and m['target_sha256']==r['target_sha256']
target=Path(m['target']);reference=Path(m['reference']);literals=D/'literals.bin'
assert not target.exists() and sha(reference)==m['reference_sha256'] and sha(literals)==m['literal_sha256']
space=os.statvfs(target.parent);assert space.f_bavail*space.f_frsize>m['target_row']['size']+16*1024**2
tmp=target.with_name(target.name+'.restore-tmp');assert not tmp.exists()
whole=hashlib.sha256();offset=0
with reference.open('rb') as R,literals.open('rb') as L,tmp.open('xb') as O:
 for kind,at,n,src,digest in m['extents']:
  assert at==offset and n>0 and kind in ('L','R');f=R if kind=='R' else L;f.seek(src);h=hashlib.sha256();rem=n
  while rem:
   b=f.read(min(rem,1024**2));assert b;O.write(b);h.update(b);whole.update(b);rem-=len(b)
  assert h.hexdigest()==digest;offset+=n
assert whole.hexdigest()==m['target_sha256']==sha(tmp) and offset==m['target_row']['size']
os.chmod(tmp,m['target_row']['mode']);os.utime(tmp,ns=(m['target_row']['mtime'],m['target_row']['mtime']))
os.link(tmp,target);tmp.unlink();assert sha(target)==m['target_sha256']
print('Restored exact local generated derivative',offset,m['target_sha256'])
