"""Reconstruct exact dated stored archive from 31 committed content-addressed generated blobs."""
import hashlib,json,zipfile,stat,sys
from pathlib import Path
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
m=(D/'exact-scene-cache-manifest.json').read_bytes();assert H(m)=='e0be3f8ca92db7f42cb07642d860f159878cdff03822cea21567af92dd601f9f'
manifest=json.loads(m);assert len(manifest['rows'])==31
expected={r['sha256']+'.scn' for r in manifest['rows'].values()}
folder=D/'generated-scene-cache';assert {f.name for f in folder.iterdir()}==expected
with zipfile.ZipFile(out,'w',zipfile.ZIP_STORED) as z:
 for k,r in sorted(manifest['rows'].items()):
  path=Path(k);assert not path.is_absolute() and '..' not in path.parts and path.suffix=='.scn'
  f=folder/(r['sha256']+'.scn');assert f.is_file() and not f.is_symlink()
  b=f.read_bytes();assert row(b)=={x:r[x] for x in ('bytes','sha256')}
  assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==r['git_blob_oid']
  zi=zipfile.ZipInfo(k,date_time=(2026,12,24,0,0,0));zi.compress_type=zipfile.ZIP_STORED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,b)
assert row(out.read_bytes())==manifest['archive']
print('EXACT_PRIOR_31_GENERATED_SCENE_ARCHIVE',manifest['archive'])
