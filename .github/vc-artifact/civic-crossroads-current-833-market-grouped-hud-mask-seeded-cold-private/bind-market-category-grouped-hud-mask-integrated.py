#!/usr/bin/env python3
"""Exact private corrected833 paid-market+category+qualified grouped HUD+decoder convergence.
No profile instrumentation, no further visual/native rule change, no public or combined browser claim."""
from pathlib import Path
import hashlib,json,zipfile,io,sys,shutil
H=lambda b:hashlib.sha256(b).hexdigest()
PCK="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0"
MARKET="891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb"
CATEGORY="f1d708b080f56fb4ed3cd502c5201c3c1831ed1dfaf5573bc5f0c0f233645dba"
CATEGORY_PROOF="41f7415ad7548d1c0ca44dc046d6c09d15faaed9e0e84cfb603cdd17891685c8"
MARKET_RECEIPT="6bffd8181430ade0825fb0e124c9f5cc92c9f5b0229e3ddd7b3f9df294558c8a"
BASEUI="3b42c49e29dc7ec43f038dbbc5fa453d7b7c39233d80f3b314e7e5fb17f9bb25"
GROUPUI="a89380ce6903569f193c4b91525c85b1a2efc023f4f1db47f78654cacafc361f"
OPT="272635ee096afa03e600752035c30e3cfdb12191c75cfc43cb723c88e959427f"
BASE="integrated-727-source-art-single-windows/"
G=[
 {"arm":"baseline","width":568,"height":320,"job":160862006362,"artifact":17942233282,"bytes":1274556,"sha256":"27043e209388c8c9cb0528a6a439c9556b77b5556a633bf6e19fea51c4c6dec7","receipt_sha256":"9bb5ca0800ecfd4e6a222af4ca66b4434202fad96365bda19ecafbba25a9ac42"},
 {"arm":"candidate","width":568,"height":320,"job":160862006266,"artifact":17942996807,"bytes":2047574,"sha256":"b93b8a27bd42a1d3099945cf588013f5d663c263091994f9274b1d454f3168e2","receipt_sha256":"fa3758ddb36933f2742553cc501b154c868ab68733c6c36e45e399f826a821a4"},
 {"arm":"baseline","width":844,"height":390,"job":160862006329,"artifact":17943050942,"bytes":1737065,"sha256":"dbf90ffc14c9eec092d058caa342270057a8b64ccc7d5a97b55b12c251ca5428","receipt_sha256":"c3203c02038ea5518897fb1d99e095b6e62d4bc6301d8b6a7c77f6672c3e4560"},
 {"arm":"candidate","width":844,"height":390,"job":160862005848,"artifact":17942533449,"bytes":2973187,"sha256":"2c1f5633fb7952d3c3f459f86bd502b3642c7ce4d96d9b369ba9db99b2a93e2c","receipt_sha256":"63d1a77f481e8774cf5c8e11c55624749319fba57c614cfbe3a082d6e9c2e222"}
]
MARKET_ART={"run":52020992764,"job":160850220906,"artifact":17944365090,"bytes":4360754,"sha256":"03cad98a2574cac9c3299721aaf0b7eaa93c5e6224a5e7c44b1195cabd9a67c5","receipt_sha256":MARKET_RECEIPT}
MASK={"run":52027247632,"job":160865002427,"artifact":17942664192,"bytes":1515315,"sha256":"7f8b580f9ad388a84f15ac1b3287fb70b315b6fe2639e8e36dfb82242f3763aa","comparator_sha256":"55b14344d0f50875bbce93b4449b2e553d7c0aa2a8927fb25b3a0487b6422ce7","baseline_receipt_sha256":"e12e06045fa2341ab2096f33399c80dfadf99222f47d99e4411abe6321fc1bfa","candidate_receipt_sha256":"8dbbcc31ea5e0c5a127b487ac6fde1baa8a404c5331ce5f043819cf41d2eef1f"}
PRE={"runtime/battle-console-portraits.mjs":"8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756","runtime/premium-current-console.css":"859fe9bc20a78d47e74ebab473d3d6cd867aa3c1676482055642f45ea22a9bb3","vc-launch.js":"b851e4e107ada260e009d9888c136c317e70f00960e5d9dc18b5f01a6d99701e","runtime/current-terrain-pbr-r193.mjs":"477069791c0490ce49197bffac811c4d09d750e8a9fc0e09e31ee5ee20c7d588","runtime/current-terrain-tufts.mjs":"00fd056868ce1d081e62dfb0ca5b8b6f1f541167cfac19b3418d37af2a0025c7","runtime/current-native-ridge-live.mjs":"21d8569db07015b49f98baf7920698740baa6e644ee5b3cecc84782981a4b081"}
POST={"runtime/battle-console-portraits.mjs":"4261fe0c9f0e63249aad169077dfd045663575f80e580103a99e90af6835657c","runtime/premium-current-console.css":"4f66d4b9ebdaeda0bf833aad3adde238edc76f2c687d48c999d58ae35afaf5fe","runtime/current-terrain-pbr-r193.mjs":"ac333c94efe14f2895122d05a0bad84982d64b798aabfb026421fb58835478ca","runtime/current-terrain-tufts.mjs":"4dbe73a0a7fe56a3889384b91929b235159918a04eb05b28ba07dfae73814c4a","runtime/current-native-ridge-live.mjs":"3f227aaba60621b93b490cc9c2ea20bf5d1e42f428ab43cde1f768745cfe1eaa"}
def archive(b,pin):
 assert len(b)==pin["bytes"] and H(b)==pin["sha256"],pin
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 return z
def entry(z,n,sha):
 b=z.read(n);assert H(b)==sha,n;return b
def receipt(z,arm=None,sha=None):
 n=BASE+((arm+"/") if arm else "")+"actual/receipt.json"
 return json.loads(entry(z,n,sha))
def verify_market(b):
 with archive(b,MARKET_ART) as z:
  a=receipt(z,sha=MARKET_RECEIPT);assert a["schema"]=="vc-current-exact-static-833-r285-corrected-market-paid-warm-actual-v1" and a["complete"] and not a["public"] and not a["errors"] and not a["actualUnexpectedSafeHoldMarkers"] and a["manifest_sha256"]==MARKET and a["pck_sha256"]==PCK and a["actual_new_game"] and a["actual_no_product_injection"]
  s=a["actualMarket"];site=s["actualPaid"]["site"];n=s["actualMature"]["native"];d=s["actualMature"]["displayed"];e=s["actualMature"]["evidence"];f=s["finalArchive"]["typed"]
  assert s["complete"] and s["actualAgeAccruedDebit"]==[80,60,30] and s["actualExactMarketAccruedDebit"]==[0,90,25] and s["totalAccruedDebitIncludingRealBarracksAndAge2"]==[80,220,55] and site["kind"]=="market" and not site["done"] and len(site["footprint"])==21 and site["owner"]==0 and n["site"]==d["site"] and n["site"]["id"]==site["id"] and n["site"]["done"] and n["current"] and n["sequence"]==d["sequence"]==e["sequence"] and e["backend"]=="webgpu" and not e["missing"] and not e["genericFallbackIds"] and e["market"]["triangles"]==5002 and e["market"]["actual_current_occupied_cells"]==21 and e["market"]["actual_full_triangle_sat"] and f["age"]==2 and len(f["ownSites"])==2 and any(y["index"]==site["id"] and y["kind"]=="market" and y["done"] and 0<=y["remaining"]<=0.00001 for y in f["ownSites"])
  assert s["finalArchive"]["sha256"]=="b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6"
  return s["finalArchive"]["sha256"]
def verify_grouped(bs):
 out=None
 for b,p in zip(bs,G):
  with archive(b,p) as z:
   r=receipt(z,sha=p["receipt_sha256"]);candidate=p["arm"]=="candidate"
   assert r["schema"]=="vc-current-exact-static-829-four-field-console-native-rails-raw-v1" and r["actualSourceArm"]==p["arm"] and r["viewport"]==[p["width"],p["height"]] and r["complete"] and not r["public"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"] and r["manifest_sha256"]==(GROUPUI if candidate else BASEUI) and r["pck_sha256"]==PCK and r["actual_practical_raw_selection"] and r["actualNativeDeckLayoutMeasured"] and r["actualNoPlacementNoPaymentNoStorageMutation"]
   controls=r["actualIntegratedNativeControls"]["controls"];actions=["deck_open","build","deck_next","deck_prev","deck_close","deck_open","barracks"] if candidate else ["deck_open"]
   assert [q["action"] for q in controls]==actions and all(len(q["actual"]["replies"])==1 and q["actual"]["replies"][0]["accepted"] for q in controls)
   if candidate:
    assert r["actualNativePaidCardIntentOnly"] and all(not q["missingNativeTokens"] and not q["hitGeometryFailures"] and not q["overlap"] for q in r["actualDeckInventory"])
    m=entry(z,BASE+"actual-field-native-rails/manifest.json",GROUPUI);m=json.loads(m)
    pair={n:entry(z,BASE+"actual-field-native-rails/package/"+n,POST[n]) for n in ["runtime/battle-console-portraits.mjs","runtime/premium-current-console.css"]}
    assert all(m["files"][n]=={"bytes":len(v),"sha256":H(v)} for n,v in pair.items())
    if out is None:out=pair
    else:assert out==pair
 assert out is not None
 return out
def verify_mask(b):
 with archive(b,MASK) as z:
  c=json.loads(entry(z,BASE+"actual-paired-mask-performance.json",MASK["comparator_sha256"]));assert c["actual_same_input_motion_setup"] and c["actual_final_wire_digests_same"] and c["actual_byte_parity_both_arms"] and c["actual_raw_movement_and_arrival_both"] and not c["public"]
  for arm in ["baseline","candidate"]:
   r=receipt(z,"performance-"+arm,MASK[arm+"_receipt_sha256"]);p=r["actualPerformance"]
   assert r["complete"] and not r["public"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"] and p["complete"] and p["actualNoStorageMutation"] and p["actualOneNativeMove"]["actualTrustedNativeTapOnce"] and p["actualArrival"] and p["actualByteParity"]["allExact"] and len(p["actualByteParity"]["fields"])==8 and all(y["byteIdentical"] for y in p["actualByteParity"]["fields"]) and all(y["same"] for y in p["actualByteParity"]["outcomes"])
  m=json.loads(entry(z,BASE+"actual-final-829-mask-decode-optimized/manifest.json",OPT))
  names=["runtime/current-terrain-pbr-r193.mjs","runtime/current-terrain-tufts.mjs","runtime/current-native-ridge-live.mjs"]
  d={n:entry(z,BASE+"actual-final-829-mask-decode-optimized/package/"+n,POST[n]) for n in names}
  assert all(m["files"][n]=={"bytes":len(v),"sha256":H(v)} for n,v in d.items())
  return d
def launch_rebase(b):
 assert H(b)==PRE["vc-launch.js"];s=b.decode("utf-8")
 a="s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))";x="s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;}"
 c="const b=Uint8Array.from(atob(r.data_b64),x=>x.charCodeAt(0));";d="const b=decode(r.data_b64);"
 assert s.count(a)==s.count(c)==1
 q=s.replace(a,x,1).replace(c,d,1);assert q.replace(x,a,1).replace(d,c,1)==s
 return q.encode("utf-8")
def planned(m,delta,savepin):
 assert m["file_count"]==833 and len(m["files"])==833 and not m["public"] and not m["publish"] and m["actual_prior_corrected_market_manifest_sha256"]==MARKET and m["actual_exact_market_paid_prerequisite_receipt_sha256"]==MARKET_RECEIPT and m["actual_four_category_isolated_proof_sha256"]==CATEGORY_PROOF and m["files"]["index.pck"]["sha256"]==PCK
 assert "runtime/battle-console-count-v2.mjs" not in m["files"] and all(m["files"][n]["sha256"]==v for n,v in PRE.items()) and set(delta)==set(PRE)
 files=dict(m["files"]);files.update({n:{"bytes":len(v),"sha256":H(v)} for n,v in delta.items()});assert sum(files[n]!=m["files"][n] for n in files)==6 and set(files)==set(m["files"])
 result=dict(m);result.update(files=files,payload_bytes=sum(v["bytes"] for v in files.values()),schema="vc-private-current-833-market-category-grouped-hud-mask-decode-integrated-source/1",actual_prior_market_category_manifest_sha256=CATEGORY,actual_prior_market_paid_warm_artifact=MARKET_ART,actual_prior_market_warm_typed_slot_sha256=savepin,actual_grouped_hud_readback={"run":52026308936,"commit":"120a35d5ecec2557fed10a65a9c2f090bc66a033","arms":G,"actual_candidate_manifest_sha256":GROUPUI},actual_mask_decode_pair_artifact=MASK,actual_integrated_source_delta={n:{"before":m["files"][n],"after":files[n]} for n in sorted(delta)},actual_integrated_browser_pending=True,actual_cold_import_smoke_pending=True,actual_live_pending=True,actual_no_compact_hud_no_armour_no_flag_no_profile_instrumentation=True,public=False,publish=False)
 return result
def main():
 root,mf,ma,catProof,g0,g1,g2,g3,mask,out=map(Path,sys.argv[1:]);assert not out.exists()
 raw=mf.read_bytes();assert H(raw)==CATEGORY;m=json.loads(raw)
 cp=catProof.read_bytes();assert H(cp)==CATEGORY_PROOF;cp=json.loads(cp);assert cp["proof"]["flags"]["actualPhysicalAcceptedOnce"] and cp["proof"]["flags"]["actualNoPaidNoStorageMutation"] and cp["module_sha"]==PRE["runtime/battle-console-portraits.mjs"]
 savepin=verify_market(ma.read_bytes());delta=verify_grouped([p.read_bytes() for p in [g0,g1,g2,g3]]);delta.update(verify_mask(mask.read_bytes()));delta["vc-launch.js"]=launch_rebase((root/"vc-launch.js").read_bytes())
 assert delta["runtime/premium-current-console.css"].startswith((root/"runtime/premium-current-console.css").read_bytes())
 for n,p in POST.items():assert H(delta[n])==p,n
 current={f.relative_to(root).as_posix():{"bytes":f.stat().st_size,"sha256":H(f.read_bytes())} for f in root.rglob("*") if f.is_file()};assert current==m["files"]
 result=planned(m,delta,savepin)
 shutil.copytree(root,out/"package")
 for n,b in delta.items():(out/"package"/n).write_bytes(b)
 final={f.relative_to(out/"package").as_posix():{"bytes":f.stat().st_size,"sha256":H(f.read_bytes())} for f in (out/"package").rglob("*") if f.is_file()};assert final==result["files"]
 raw=(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf8");(out/"manifest.json").write_bytes(raw);print(json.dumps({"manifest_sha256":H(raw),"file_count":833,"payload_bytes":result["payload_bytes"],"delta":result["actual_integrated_source_delta"],"actual_integrated_browser_pending":True,"actual_cold_import_smoke_pending":True,"public":False},sort_keys=True))
if __name__=="__main__":main()
