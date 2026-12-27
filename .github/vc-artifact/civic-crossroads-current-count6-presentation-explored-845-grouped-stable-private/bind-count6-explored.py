from pathlib import Path
import hashlib,json,sys,shutil
D=Path(__file__).resolve().parent;root,manifest,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:dict(bytes=len(b),sha256=H(b))
a=manifest.read_bytes();assert H(a)=='37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1';m=json.loads(a);assert m['file_count']==844 and m['private'] and not m['public'] and not m['publish']
d=(D/'delta-manifest.json').read_bytes();assert H(d)=='c68176191edbad087605e19685fb93bd8190e1b5104eb32efe2d0f0065727b80';q=json.loads(d);assert q['source_only'] and q['actual_signed_browser_pending'] and q['actual_grouped_2p_primary_unchanged'] and q['actual_product_world_paid_lifecycle_guard_unchanged'] and q['actual_native_authority_and_assets_unchanged']
f={k:root/k for k in m['files']};assert {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==set(f);assert all(pin(p.read_bytes())==m['files'][k] for k,p in f.items());changes={};added={}
for name,r in q['changes'].items():
 k='runtime/'+name;p=D/'delta'/k;assert H(f['runtime/'+r['prior_file']].read_bytes())==r['before'] and pin(p.read_bytes())==dict(bytes=r['bytes'],sha256=r['after']);(added if r['added'] else changes)[k]=p
assert set(changes)=={'runtime/hosted-integrate-count6-paid-v3.mjs'} and set(added)=={'runtime/battle-console-count6-presentation-explored.mjs'} and not set(added)&set(f)
assert not out.exists();out.mkdir(parents=True);rows={}
for k in sorted(set(f)|set(added)):
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(changes[k] if k in changes else added[k] if k in added else f[k],p);rows[k]=pin(p.read_bytes())
z=dict(schema='vc-count6-physical-explored-grouped-stable-compact-decoder-845-private/1',private=True,public=False,publish=False,base_manifest=pin(a),source_delta=pin(d),actual_browser_grouped_stable_pending=True,actual_count6_physical_explored_pending=True,actual_paid_cold_pending=True,actual_iphone_unverified=True,actual_existing4_primary_unchanged=True,actual_existing2_primary_unchanged=True,file_count=len(rows),pck=m['pck'],files=rows,changed={k:{'before':m['files'][k],'after':rows[k]}for k in changes},added={k:rows[k]for k in added},payload_bytes=sum(p['bytes']for p in rows.values()))
(out/'manifest.json').write_bytes((json.dumps(z,sort_keys=True,indent=2)+'\n').encode());print(H((out/'manifest.json').read_bytes()),len(rows))
