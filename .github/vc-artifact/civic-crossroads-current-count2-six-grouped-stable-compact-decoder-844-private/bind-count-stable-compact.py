from pathlib import Path
import hashlib,json,sys,shutil
D=Path(__file__).resolve().parent;root,manifest,out=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda b:dict(bytes=len(b),sha256=H(b))
a=manifest.read_bytes();assert H(a)=='6640da68b83a78b140c4943122016d1de20d5947f82f7ac65a24c9eebe820da9';m=json.loads(a);assert m['file_count']==844 and m['private'] and not m['public'] and not m['publish']
d=(D/'delta-manifest.json').read_bytes();assert H(d)=='0f5f411aa5f800a0c9ddd3bd5d55916990499c03550a8f3eb4442cb228bf4ae5';q=json.loads(d);assert q['source_only'] and q['actual_grouped_stable_browser_pending'] and q['existing_actual_principal4_import_exact'] and q['native_price_touch_scope_unchanged'] and q['actual_offscreen_source_not_gameplay_screenshot']
f={k:root/k for k in m['files']};assert {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==set(f);assert all(pin(p.read_bytes())==m['files'][k] for k,p in f.items());changes={}
for name,r in q['changed'].items():
 k='runtime/'+name;p=D/'delta'/k;assert H(f[k].read_bytes())==r['before'] and pin(p.read_bytes())==dict(bytes=r['bytes'],sha256=r['after']);changes[k]=p
assert set(changes)=={'runtime/hosted-integrate-count2-paid-v3.mjs','runtime/hosted-integrate-count6-paid-v3.mjs','runtime/battle-console-count-v2.mjs','runtime/count-console-v2.css'} and all(H(f[k].read_bytes())==v for k,v in q['existing_assets_exact'].items())
assert not out.exists();out.mkdir(parents=True);rows={}
for k in sorted(f):
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(changes.get(k,f[k]),p);rows[k]=pin(p.read_bytes())
z=dict(schema='vc-count2-6-decoder-grouped-native-rails-stable-compact-844-private/1',private=True,public=False,publish=False,base_manifest=pin(a),source_delta=pin(d),actual_browser_grouped_stable_pending=True,actual_decoder_tally_pending=True,actual_paid_cold_pending=True,actual_iphone_unverified=True,actual_existing4_primary_unchanged=True,file_count=len(rows),pck=m['pck'],files=rows,changed={k:{'before':m['files'][k],'after':rows[k]}for k in changes},payload_bytes=sum(p['bytes']for p in rows.values()))
(out/'manifest.json').write_bytes((json.dumps(z,sort_keys=True,indent=2)+'\n').encode());print(H((out/'manifest.json').read_bytes()),len(rows))
