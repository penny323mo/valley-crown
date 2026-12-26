#!/usr/bin/env python3
import json, pathlib, sys, hashlib
root=pathlib.Path(sys.argv[1]);results=[]
for w in (568,844):
 rows=[]
 for arm in ("legacy","candidate"):
  p=root/str(w)/arm/"receipt.json";r=json.loads(p.read_bytes())
  assert r["schema"]=="vc-r242-actual-native-nonweb-title-parity-v1" and r["arm"]==arm and r["actual_nonweb"] is True and not r["failures"]
  assert (p.parent/"exit").read_text().strip()=="0"
  assert len(r["state"]["actual_title_rows"])==8 and len(r["state"]["rows"])==6
  rows.append((r,p))
 # All actual native action rows/callbacks/positions/enabled and exact typed save bytes.
 assert rows[0][0]["state"]==rows[1][0]["state"],"actual native title/slot opt-out mismatch"
 results.append({"width":w,"legacy_receipt_sha256":hashlib.sha256(rows[0][1].read_bytes()).hexdigest(),"candidate_receipt_sha256":hashlib.sha256(rows[1][1].read_bytes()).hexdigest(),"actual_native_title_optout_exact":True})
print(json.dumps({"schema":"vc-r242-actual-native-title-parity-audit/1","results":results,"public_admission":False},indent=2))
