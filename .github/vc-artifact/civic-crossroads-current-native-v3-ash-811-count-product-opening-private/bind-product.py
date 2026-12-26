from pathlib import Path
import hashlib,json,sys,shutil
base,bm,src,out=map(Path,sys.argv[1:]); H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pin(f):return {'bytes':f.stat().st_size,'sha256':H(f)}
assert H(bm)=='74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873'
b=json.loads(bm.read_bytes()); mp=src/'manifest.json'
assert H(mp)=='2f8a69e8e9fcfcf6cd3b39bae538d3d0d5d4ad19511119e75c32a59c4fd08ae8'
m=json.loads(mp.read_bytes()); assert m['public'] is False and m['publish'] is False and m['base_manifest']==pin(bm) and len(b['files'])==811 and m['file_count']==832
assert {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}==set(b['files'])
for k,v in b['files'].items():assert pin(base/k)==v,k
assert set(m['changed'])=={'vc-launch.js','vc-static-config.js'} and len(m['added'])==21 and not set(m['added'])&set(b['files'])
assert {f.relative_to(src/'delta').as_posix() for f in (src/'delta').rglob('*') if f.is_file()}==set(m['changed'])|set(m['added'])
for k,v in m['changed'].items():assert v['before']==b['files'][k] and pin(src/'delta'/k)==v['after']
for k,v in m['added'].items():assert pin(src/'delta'/k)==v,k
assert not out.exists();out.mkdir(parents=True)
for k,v in m['files'].items():
 f=src/'delta'/k if k in m['changed'] or k in m['added'] else base/k
 q=out/'package'/k;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,q);assert pin(q)==v,k
shutil.copyfile(mp,out/'manifest.json')
print('Actual static source binder verified',m['file_count'],m['payload_bytes'],H(out/'manifest.json'))
