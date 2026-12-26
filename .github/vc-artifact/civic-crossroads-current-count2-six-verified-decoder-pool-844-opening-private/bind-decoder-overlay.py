from pathlib import Path
import hashlib,json,sys,shutil
D=Path(__file__).resolve().parent;root,manifest,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:dict(bytes=len(b),sha256=H(b))
a=manifest.read_bytes();assert H(a)=='83ceebe45089b9147b2cf98f746ffe0f8d0543f2c3195a384d2e8abadb94029e';m=json.loads(a);assert m['file_count']==843 and m['private'] and not m['public'] and not m['publish']
d=(D/'delta-manifest.json').read_bytes();assert H(d)=='5851d4f02294b6d8f15ba614a34ab760db26fc5570e8baf02eec6155665e741e';q=json.loads(d);assert q['source_only'] and q['actual_browser_tally_pending'] and q['actual_existing4_primary_unchanged'] and q['no_assets_or_model_changes']
f={k:root/k for k in m['files']};assert {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==set(f);assert all(pin(p.read_bytes())==m['files'][k] for k,p in f.items())
changes={};added={};assert len(q['changes'])==5
for name,row in q['changes'].items():
 k='runtime/'+name;p=D/'delta'/k;orig='runtime/'+row['prior_file'];assert H(f[orig].read_bytes())==row['before'] and pin(p.read_bytes())=={'bytes':row['bytes'],'sha256':row['sha256']}
 (added if row['added'] else changes)[k]=p
assert len(changes)==4 and len(added)==1 and not set(added)&set(f) and set(changes)<=set(f)
assert H(f['runtime/verified-decoder-byte-pool.mjs'].read_bytes())==q['existing_pool_unchanged'] and H(f['runtime/current-nonwood-stock-pilot.mjs'].read_bytes())==q['exact_original_shared_nonwood_unchanged']
assert not out.exists();out.mkdir(parents=True);rows={}
for k in sorted(set(f)|set(added)):
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(changes[k] if k in changes else added[k] if k in added else f[k],p);rows[k]=pin(p.read_bytes())
assert len(rows)==844
z=dict(schema='vc-count2-6-verified-decoder-pool-844-private/1',private=True,public=False,publish=False,base_manifest=pin(a),source_delta=pin(d),actual_browser_tally_pending=True,actual_paid_cold_pending=True,actual_iphone_unverified=True,actual_existing4_primary_unchanged=True,file_count=len(rows),pck=m['pck'],files=rows,changed={k:{'before':m['files'][k],'after':rows[k]}for k in changes},added={k:rows[k]for k in added},payload_bytes=sum(p['bytes']for p in rows.values()))
(out/'manifest.json').write_bytes((json.dumps(z,sort_keys=True,indent=2)+'\n').encode());print(H((out/'manifest.json').read_bytes()),len(rows))
