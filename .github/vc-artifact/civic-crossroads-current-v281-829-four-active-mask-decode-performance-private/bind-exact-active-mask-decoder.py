#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,shutil
H=lambda b:hashlib.sha256(b).hexdigest()
base=Path("recovery-current-v281-829-LIVE-RIDGE-SOURCE/actual-829-private-candidate/package")
M="3b42c49e29dc7ec43f038dbbc5fa453d7b7c39233d80f3b314e7e5fb17f9bb25"
PCK="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0"
PRE={
 "vc-launch.js":"3fda488958edf958f6e65bcc249ab443b378200513901c5241d1625c8bce891c",
 "runtime/current-terrain-pbr-r193.mjs":"477069791c0490ce49197bffac811c4d09d750e8a9fc0e09e31ee5ee20c7d588",
 "runtime/current-terrain-tufts.mjs":"00fd056868ce1d081e62dfb0ca5b8b6f1f541167cfac19b3418d37af2a0025c7",
 "runtime/current-native-ridge-live.mjs":"21d8569db07015b49f98baf7920698740baa6e644ee5b3cecc84782981a4b081"
}
FAST="s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;}"
OLD="s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))"
def replace(s,a,b,count=1):
 assert s.count(a)==count,(a,s.count(a));return s.replace(a,b)
def transform(name,b):
 assert H(b)==PRE[name],name
 s=b.decode("utf-8")
 if name=="vc-launch.js":
  s=replace(s,OLD,FAST);s=replace(s,"Uint8Array.from(atob(r.data_b64),x=>x.charCodeAt(0))","decode(r.data_b64)")
 elif name.endswith("current-native-ridge-live.mjs"):
  needle="const check=(x,m)=>"
  s=replace(s,needle,"const decode="+FAST+";\n"+needle)
  for f in ["r.data_b64","t.current_b64","t.explored_b64","t.known_terrain_b64"]:
   s=replace(s,"Uint8Array.from(atob("+f+"),x=>x.charCodeAt(0))","decode("+f+")")
 else:s=replace(s,OLD,FAST)
 return s.encode("utf-8")
def closure(root,files):
 assert {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}==set(files)
 for n,r in files.items():
  b=(root/n).read_bytes();assert len(b)==r["bytes"] and H(b)==r["sha256"],n
def pins(root):
 return {n:{"preimage":PRE[n],"bytes":len(v),"sha256":H(v)} for n in PRE for v in [transform(n,(root/n).read_bytes())]}
if len(sys.argv)==1:print(json.dumps(pins(base),sort_keys=True));sys.exit(0)
root,mf,out=map(Path,sys.argv[1:]);raw=mf.read_bytes();assert H(raw)==M
m=json.loads(raw);assert m["file_count"]==829 and len(m["files"])==829 and m["files"]["index.pck"]["sha256"]==PCK and not m["public"] and not m["publish"]
assert m["files"]["runtime/battle-console-portraits.mjs"]["sha256"]=="8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756"
closure(root,m["files"]);assert not out.exists()
shutil.copytree(root,out/"package")
files=dict(m["files"]);changes=pins(root)
for n in PRE:
 b=transform(n,(root/n).read_bytes());(out/"package"/n).write_bytes(b);files[n]={"bytes":len(b),"sha256":H(b)}
assert set(files)==set(m["files"]) and sum(files[k]!=m["files"][k] for k in files)==4
m.update(files=files,payload_bytes=sum(v["bytes"] for v in files.values()),schema="vc-private-829-exact-active-mask-decode-performance-overlay/1",actual_prior_829_category_manifest_sha256=M,actual_mask_decode_changed=changes,actual_mask_decode_integrated_browser_pending=True,actual_mask_decode_semantics_unchanged=True,public=False,publish=False)
closure(out/"package",files);raw=(json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf-8");(out/"manifest.json").write_bytes(raw)
print(json.dumps({"manifest_sha256":H(raw),"file_count":829,"payload_bytes":m["payload_bytes"],"changes":changes},sort_keys=True))
