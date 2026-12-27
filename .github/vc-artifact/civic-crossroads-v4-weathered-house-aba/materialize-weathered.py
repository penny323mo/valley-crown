from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,sys
Q,M,A=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();pin=lambda f:{"bytes":f.stat().st_size,"sha256":H(f.read_bytes())}
assert pin(A)=={"bytes":1239992,"sha256":"111cf344692e8a5a0fdf98d7602504fc4f9c6d5f6abf20e49bd689c0fb64d3bd"}
with ZipFile(A) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 a=json.loads(z.read("actual/independent-actual-pair.json"));r=json.loads(z.read("actual/new/receipt.json"))
 assert a["actual_private_pair_pass"] and a["actual_after_triangles"]==2014 and a["actual_same_tick"]==494 and a["actual_same_sequence"]==20 and a["actual_native_paid_house_current_cells"]==9 and not a["public"] and not a["live_gameplay"]
 assert H(z.read("actual/new/receipt.json"))=="064e6e44c478f342108c7d6b6c0c812a215ce08dfa8e565be9d7283b282f6a80" and r["actual_renderer_pass"] and not r["errors"]
 assert H(z.read("actual/new/actual-native-paid-house-new.png"))=="acd2da119de6eafd8a452aadfeab2fa4ba506af64aa04cf5e99a2c560aff938b"
 manifest=json.loads((M/"pair-runtime-manifest.json").read_bytes());assert manifest["new"]==r["runtime"]
base=M/"replay-new";orig=manifest["new"]
assert {f.name for f in base.glob("*.mjs")}==set(orig)
for k,v in orig.items():assert pin(base/k)==v,k
changes={"mature-house-frontage-geometry.mjs","mature-house-frontage.mjs","tevy-pilot.mjs"}
for arm in ("A0","B","A1"):
 d=M/("replay-"+arm);assert not d.exists();shutil.copytree(base,d)
 if arm=="B":
  for k in changes:shutil.copyfile(Q/("candidate-tevy-pilot.mjs" if k=="tevy-pilot.mjs" else k),d/k)
 manifest[arm]={p.name:pin(p) for p in sorted(d.glob("*.mjs"))}
assert manifest["A0"]==manifest["A1"]==orig and set(manifest["B"])==set(orig) and {k for k in orig if manifest["B"][k]!=orig[k]}==changes
(M/"pair-runtime-manifest.json").write_text(json.dumps({k:manifest[k] for k in ("A0","B","A1")},sort_keys=True,indent=2)+"\n")
