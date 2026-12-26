from pathlib import Path
import hashlib,json,sys,shutil
base,bm,src,out=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def pin(f):return {'bytes':f.stat().st_size,'sha256':H(f)}
assert H(bm)=='2f8a69e8e9fcfcf6cd3b39bae538d3d0d5d4ad19511119e75c32a59c4fd08ae8'
b=json.loads(bm.read_bytes());mp=src/'manifest.json'
assert H(mp)=='f136c14d9ffba5740f273501f5437d7293aeb412fba0a2c99a13976b0698c38c'
m=json.loads(mp.read_bytes())
assert m['schema']=='vc-838-private-count-warden-source-overlay/1' and m['public'] is False and m['publish'] is False and m['base_manifest']==pin(bm) and len(b['files'])==832 and m['file_count']==838 and len(m['files'])==838
assert m['actual_2_6_continue_disabled'] and m['actual_2_6_paid_build_train_cold_unqualified'] and m['actual_count_warden_default_off'] and m['actual_candidate_explicit_count_warden'] and m['actual_count_warden_static_811_pending']
assert {p.relative_to(base).as_posix()for p in base.rglob('*')if p.is_file()}==set(b['files'])
for k,v in b['files'].items():assert pin(base/k)==v,k
assert set(m['changed'])=={'vc-launch.js','vc-static-config.js'} and len(m['added'])==6 and not set(m['added'])&set(b['files'])
assert {f.relative_to(src/'delta').as_posix() for f in (src/'delta').rglob('*') if f.is_file()}==set(m['changed'])|set(m['added'])
for k,v in m['changed'].items():assert v['before']==b['files'][k] and pin(src/'delta'/k)==v['after']
for k,v in m['added'].items():assert pin(src/'delta'/k)==v,k
assert {k for k in b['files'] if b['files'][k]!=m['files'][k]}==set(m['changed']) and set(m['files'])-set(b['files'])==set(m['added'])
assert m['files']['index.pck']==b['files']['index.pck']=={'bytes':57954456,'sha256':'0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'}
assert not out.exists();out.mkdir(parents=True)
for k,v in m['files'].items():
 f=src/'delta'/k if k in m['changed'] or k in m['added'] else base/k
 q=out/'package'/k;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,q);assert pin(q)==v,k
assert {p.relative_to(out/'package').as_posix() for p in (out/'package').rglob('*') if p.is_file()}==set(m['files'])
shutil.copyfile(mp,out/'manifest.json')
print('Actual static Warden 838 source binder exact',m['file_count'],m['payload_bytes'],H(out/'manifest.json'))
