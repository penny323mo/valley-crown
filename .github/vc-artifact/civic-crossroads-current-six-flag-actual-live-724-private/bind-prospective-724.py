from pathlib import Path
import sys,json,hashlib,shutil
base,manifest,overlay,overlayreceipt,out=map(Path,sys.argv[1:]);assert not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'sha256':H(b),'bytes':len(b)};dump=lambda q:(json.dumps(q,sort_keys=True,indent=2)+'\n').encode()
raw=manifest.read_bytes();assert H(raw)=='40677241fbfeac19b79980784aa3b8bdba04ce7d5c39c43e1de5f849e2de89ae'
m=json.loads(raw);assert m['file_count']==717 and not m['public'] and not m['publish']
receipt=json.loads(overlayreceipt.read_bytes());assert receipt['source_only'] and receipt['actual_native_claim_pending'] and not receipt['public']
old=m['files'];add=receipt['files'];changed=set(old)&set(add);new=set(add)-set(old);assert changed=={'runtime/dynamic-battle-scene.mjs','assets/assembled-catalog.json','assets/verified-assets.json','vc-static-config.js'} and len(new)==7
paths=lambda d:{p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}
assert paths(base)==set(old) and paths(overlay)==set(add)
for k,v in old.items():assert R((base/k).read_bytes())==v,k
for k,v in add.items():assert R((overlay/k).read_bytes())==v,k
files=dict(old);files.update(add);assert len(files)==724
c=dict(m);c.update(schema='vc-private-actual-current-native-stage-six-flag-724-source/1',file_count=724,payload_bytes=sum(x['bytes'] for x in files.values()),files=files,actual_flag_factory_source_verified=True,actual_flag_factory_native_claim_pending=True,actual_flag_family_browser_pending=True,actual_flag_changed=sorted(changed),actual_flag_new=sorted(new),actual_prior_717_manifest_sha256=H(raw),public=False,publish=False)
out.mkdir();(out/'package').mkdir()
for k,v in files.items():
 p=out/'package'/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile((overlay if k in add else base)/k,p);assert R(p.read_bytes())==v,k
assert paths(out/'package')==set(files)
b=dump(c);(out/'prospective-724-manifest.json').write_bytes(b)
print(json.dumps({'exact_724_source_only':True,'actual_native_claim_pending':True,'prior_713_unchanged':len(set(old)-changed)==713,'manifest_sha256':H(b),'payload_bytes':c['payload_bytes'],'public':False},sort_keys=True))
