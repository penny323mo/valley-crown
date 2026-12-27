#!/usr/bin/env python3
"""Dormant exact private 833 market + 4P costless category only; no release."""
import argparse,hashlib,json,pathlib,shutil
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
M="891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb"
OLD="02e200f66c9657adf6f680249c62261a68e611bacd48f3e0a49b04a3bd34d081"
NEW="8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756"
C="41f7415ad7548d1c0ca44dc046d6c09d15faaed9e0e84cfb603cdd17891685c8"
DEST="runtime/battle-console-portraits.mjs"
PCK="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0"
def pinned(path,sha):
 b=path.read_bytes();assert H(b)==sha,(str(path),H(b),sha);return b
def closure(root,files):
 current={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
 assert current==set(files),(sorted(current-set(files)),sorted(set(files)-current))
 for n,rec in files.items():
  b=(root/n).read_bytes();assert len(b)==rec["bytes"] and H(b)==rec["sha256"],n
def main():
 a=argparse.ArgumentParser()
 for n in ["manifest","package","module","category_proof","market_paid_receipt","out"]:a.add_argument(n,type=P)
 a.add_argument("--actual-market-paid-receipt-sha256",required=True)
 a.add_argument("--root-actual-market-paid-receipt-reviewed",action="store_true")
 x=a.parse_args()
 assert x.root_actual_market_paid_receipt_reviewed,"HOLD actual market paid artifact independent review not yet supplied"
 assert not x.out.exists()
 m=json.loads(pinned(x.manifest,M));p=json.loads(pinned(x.category_proof,C))
 r=json.loads(pinned(x.market_paid_receipt,x.actual_market_paid_receipt_sha256))
 assert p["run"]==52020298685 and p["job"]==160842853423 and p["artifact"]==17940057631 and p["module_sha"]==NEW and p["proof"]["flags"]["actualPhysicalAcceptedOnce"] and p["proof"]["flags"]["actualNoPaidNoStorageMutation"] and not p["proof"]["flags"]["actualCurrentFogChangedBetweenEndpoints"]
 # Deliberately strict: no completed-market inference from startup-only proof or historical paid package.
 assert r["schema"]=="vc-current-exact-static-833-r285-corrected-market-paid-warm-actual-v1" and r["manifest_sha256"]==M and r["pck_sha256"]==PCK
 assert r["complete"] and not r["public"] and r["actual_new_game"] and r["actual_no_product_injection"] and r["actual_practical_raw_selection"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"]
 s=r["actualMarket"];site=s["actualPaid"]["site"];n=s["actualMature"]["native"];d=s["actualMature"]["displayed"];e=s["actualMature"]["evidence"];f=s["finalArchive"]["typed"]
 assert s["complete"] and s["actualAgeAccruedDebit"]==[80,60,30] and s["actualExactMarketAccruedDebit"]==[0,90,25] and s["totalAccruedDebitIncludingRealBarracksAndAge2"]==[80,220,55]
 assert site["kind"]=="market" and not site["done"] and len(site["footprint"])==21 and site["owner"]==0
 assert n["site"]==d["site"] and n["site"]["id"]==site["id"] and n["site"]["done"] and n["current"] and n["sequence"]==d["sequence"]==e["sequence"] and e["backend"]=="webgpu" and not e["missing"] and not e["genericFallbackIds"]
 assert e["market"]["triangles"]==5002 and e["market"]["actual_current_occupied_cells"]==21 and e["market"]["actual_full_triangle_sat"]
 assert f["age"]==2 and len(f["ownSites"])==2 and any(y["index"]==site["id"] and y["kind"]=="market" and y["done"] and 0<=y["remaining"]<=0.00001 for y in f["ownSites"])
 # 838 count module is absent here and deliberately never added or altered. Terrain R6/R7 not included.
 assert m["file_count"]==833 and len(m["files"])==833 and m["files"][DEST]=={"bytes":25412,"sha256":OLD} and m["files"]["index.pck"]["sha256"]==PCK
 assert "runtime/battle-console-count-v2.mjs" not in m["files"] and not m["public"] and not m["publish"]
 b=pinned(x.module,NEW);assert len(b)==25742
 closure(x.package,m["files"])
 package=x.out/"package";shutil.copytree(x.package,package)
 (package/DEST).write_bytes(b)
 files=dict(m["files"]);files[DEST]={"bytes":len(b),"sha256":NEW}
 assert sum(v!=m["files"][k] for k,v in files.items())==1
 m.update(files=files,payload_bytes=sum(v["bytes"] for v in files.values()),schema="vc-private-r285-paid-market-plus-four-category-source-overlay/1",actual_prior_corrected_market_manifest_sha256=M,actual_exact_market_paid_prerequisite_receipt_sha256=x.actual_market_paid_receipt_sha256,actual_four_category_isolated_proof_sha256=C,actual_four_category_only_changed=DEST,actual_integrated_market_and_category_browser_pending=True,actual_live_pending=True,public=False,publish=False)
 closure(package,files)
 raw=(json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf-8")
 (x.out/"manifest.json").write_bytes(raw)
 print(json.dumps({"sha256":H(raw),"files":833,"bytes":m["payload_bytes"],"changed":DEST,"actual_integrated_browser_pending":True,"public":False},sort_keys=True))
if __name__=="__main__":main()
