"""Actual private static latest telemetry package; exactly one product JS change."""
from pathlib import Path
import sys,json,hashlib
D=Path(__file__).resolve().parent;B=Path(sys.argv[1]);oldp=Path(sys.argv[2]);out=Path(sys.argv[3])
H=lambda b:hashlib.sha256(b).hexdigest()
R=lambda b:{"bytes":len(b),"sha256":H(b)}
raw=oldp.read_bytes();assert H(raw)=="6c98311df70cae8c6713baf716edf822deb8b81c2ec46c1cb3a000ac421c2a39"
old=json.loads(raw);mraw=(D/"prospective-touch-static-manifest.json").read_bytes();assert H(mraw)=="ecab659e3ac4ef48c3a54b5af6c236337f0d8a1209f0d6a4ca9527efe75e62db"
new=json.loads(mraw);k="runtime/battle-console-portraits.mjs";q=(D/"battle-console-portraits.mjs").read_bytes()
assert old["file_count"]==new["file_count"]==684 and set(old["files"])==set(new["files"]) and not old["public"] and not new["public"] and old["actual_native_telemetry_pck_sha256"]==new["actual_native_telemetry_pck_sha256"]=="b902f84a94ca1f6993ca6db53955fad9351784a388a986720e670b9948661286"
assert [x for x in old["files"] if old["files"][x]!=new["files"][x]]==[k]
assert old["files"][k]=={"bytes":21556,"sha256":"9afd2f3a457616d89825d9fe37d1545ca8db9582c00113ca2f98efc68b949d15"} and R(q)==new["files"][k]=={"bytes":25293,"sha256":"fc467561e49f2770cfd5662d3739c08c0ceb307a06b0f992964b2c6739efc25a"}
assert set(x.relative_to(B).as_posix() for x in B.rglob("*") if x.is_file())==set(old["files"])
assert all(R((B/x).read_bytes())==r for x,r in old["files"].items())
assert sum(x["bytes"] for x in new["files"].values())==new["payload_bytes"]==135468440
(B/k).write_bytes(q)
assert all(R((B/x).read_bytes())==r for x,r in new["files"].items())
receipt={"schema":"vc-actual-private-native-touch-up-materialization/1","actual_old_manifest_sha256":H(raw),"actual_new_manifest_sha256":H(mraw),"actual_old_file_count":684,"actual_new_file_count":684,"actual_changed_only":k,"actual_new_module":R(q),"actual_other_683_exact":True,"actual_pck_sha256":new["actual_native_telemetry_pck_sha256"],"actual_payload_bytes":new["payload_bytes"],"browser_pending":True,"public":False}
out.write_bytes((json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode());print(receipt)
