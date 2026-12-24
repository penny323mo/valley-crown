"""Materialize exact 32 previously-qualified cache bytes from immutable repository blobs."""
import hashlib,json,zipfile,stat,sys
from pathlib import Path
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert not out.exists()
P=json.loads((D/'pins.json').read_text());rows=P['scene_cache_rows'];assert len(rows)==32
root=D.parents[2]
def row(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
with zipfile.ZipFile(out,'w',zipfile.ZIP_STORED) as z:
 for k,r in sorted(rows.items()):
  path=Path(k);assert not path.is_absolute() and '..' not in path.parts and path.suffix=='.scn'
  f=root/r['repo_path'];assert f.is_file() and not f.is_symlink()
  b=f.read_bytes();assert row(b)=={x:r[x] for x in ('bytes','sha256')}
  assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==r['git_blob_oid']
  zi=zipfile.ZipInfo(k,date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_STORED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,b)
assert row(out.read_bytes())==P['local_cache_archive']
print('EXACT_GUARDED_32_GENERATED_CACHE',P['local_cache_archive'])
