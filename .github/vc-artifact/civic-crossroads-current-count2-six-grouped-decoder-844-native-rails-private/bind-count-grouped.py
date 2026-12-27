from pathlib import Path
import hashlib,json,sys,shutil
D=Path(__file__).resolve().parent;root,manifest,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:dict(bytes=len(b),sha256=H(b))
a=manifest.read_bytes();assert H(a)=='b0804d858b5e6b8504937851ec33d467b0b07e15c4a9e7b93b83269afc88a447';m=json.loads(a);assert m['file_count']==844 and m['private'] and not m['public'] and not m['publish']
d=(D/'delta-manifest.json').read_bytes();assert H(d)=='760ef425af78347288b33653c8cff38c99d434249741b2da14474c34dd5db110';q=json.loads(d);assert q['source_only'] and q['actual_count_native_browser_pending'] and q['actual_decoder_scope_pending'] and q['actual4_primary_untouched'] and q['actual_count_native_action_callbacks_unchanged']
f={k:root/k for k in m['files']};assert {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==set(f);assert all(pin(p.read_bytes())==m['files'][k] for k,p in f.items());changes={}
for name,r in q['changed'].items():
 k='runtime/'+name;p=D/'delta'/k;assert H(f[k].read_bytes())==r['before'] and pin(p.read_bytes())==dict(bytes=r['bytes'],sha256=r['after']);changes[k]=p
assert set(changes)=={'runtime/battle-console-count-v2.mjs','runtime/count-console-v2.css'}
assert not out.exists();out.mkdir(parents=True);rows={}
for k in sorted(f):
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(changes.get(k,f[k]),p);rows[k]=pin(p.read_bytes())
z=dict(schema='vc-count2-6-decoder-grouped-native-rails-844-private/1',private=True,public=False,publish=False,base_manifest=pin(a),source_delta=pin(d),actual_browser_grouped_pending=True,actual_decoder_tally_pending=True,actual_paid_cold_pending=True,actual_iphone_unverified=True,actual_existing4_primary_unchanged=True,file_count=len(rows),pck=m['pck'],files=rows,changed={k:{'before':m['files'][k],'after':rows[k]}for k in changes},payload_bytes=sum(p['bytes']for p in rows.values()))
(out/'manifest.json').write_bytes((json.dumps(z,sort_keys=True,indent=2)+'\n').encode());print(H((out/'manifest.json').read_bytes()),len(rows))
