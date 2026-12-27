#!/usr/bin/env python3
"""Fetch exact already-successful actual proofs only, materialize corrected833 convergence.
No browser test or deployment; caller owns exact actual cold smoke."""
from pathlib import Path
import hashlib,json,subprocess,sys,zipfile,io,os
H=lambda b:hashlib.sha256(b).hexdigest()
BASE="integrated-727-source-art-single-windows/"
CORRECTED="891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb"
CATEGORY="f1d708b080f56fb4ed3cd502c5201c3c1831ed1dfaf5573bc5f0c0f233645dba"
FINAL="725e82eb669e1f0390ca1060a57ee4b25b959395eb8c2e0f48624aad5f8a447f"
RECEIPT="6bffd8181430ade0825fb0e124c9f5cc92c9f5b0229e3ddd7b3f9df294558c8a"
PROOFS=[
 ("market",52020992764,160850220906,17944365090,4360754,"03cad98a2574cac9c3299721aaf0b7eaa93c5e6224a5e7c44b1195cabd9a67c5","4f183d755769828786d78b51275b06bc6e757bf2"),
 ("before568",52026308936,160862006362,17942233282,1274556,"27043e209388c8c9cb0528a6a439c9556b77b5556a633bf6e19fea51c4c6dec7","120a35d5ecec2557fed10a65a9c2f090bc66a033"),
 ("after568",52026308936,160862006266,17942996807,2047574,"b93b8a27bd42a1d3099945cf588013f5d663c263091994f9274b1d454f3168e2","120a35d5ecec2557fed10a65a9c2f090bc66a033"),
 ("before844",52026308936,160862006329,17943050942,1737065,"dbf90ffc14c9eec092d058caa342270057a8b64ccc7d5a97b55b12c251ca5428","120a35d5ecec2557fed10a65a9c2f090bc66a033"),
 ("after844",52026308936,160862005848,17942533449,2973187,"2c1f5633fb7952d3c3f459f86bd502b3642c7ce4d96d9b369ba9db99b2a93e2c","120a35d5ecec2557fed10a65a9c2f090bc66a033"),
 ("maskPair",52027247632,160865002427,17942664192,1515315,"7f8b580f9ad388a84f15ac1b3287fb70b315b6fe2639e8e36dfb82242f3763aa","ff61b4a444e23bfa1e6cc3547ec59e6350583a59"),
 ("category",52020298685,160842853423,17940057631,2175404,"f1169995e23e0ada330743f1e87a9bf322954a64defd68df3100a26303463af1","a7bf1420a5052b76181a6dd3f94fd4a8292ffc5e")]
def sha(path,pin):
 b=path.read_bytes();assert H(b)==pin,(str(path),H(b),pin);return b
def main():
 corrected,mf,tools,out=map(Path,sys.argv[1:]);assert not out.exists();sha(mf,CORRECTED)
 categoryBinder=tools/"bind-corrected-market-plus-qualified-four-category-actual-schema.py";sha(categoryBinder,"2f5f69c2e1718c712d19d3d2ce5e8cb69a750af0541c64dbe4dd519b375782a4")
 integratedBinder=tools/"bind-market-category-grouped-hud-mask-integrated.py";sha(integratedBinder,"546b5a3632c0e1de27cfcac8c7a3361152b24dcef1e65fccc211a304a34b47f2")
 categoryProof=tools/"independent-actual-four-costless-category-pass.json";sha(categoryProof,"41f7415ad7548d1c0ca44dc046d6c09d15faaed9e0e84cfb603cdd17891685c8")
 assert os.environ["GITHUB_REPOSITORY"]=="penny323mo/valley-crown" and os.environ.get("GH_TOKEN"),"authorized Actions read token only"
 proof=out/"proofs";proof.mkdir(parents=True);repo=os.environ["GITHUB_REPOSITORY"];pins=[]
 def gh(ep):return subprocess.run(["gh","api","repos/"+repo+"/"+ep],check=True,capture_output=True).stdout
 for name,run,job,aid,size,digest,commit in PROOFS:
  meta=gh("actions/artifacts/"+str(aid));jraw=gh("actions/jobs/"+str(job));m=json.loads(meta);j=json.loads(jraw)
  assert m["id"]==aid and not m["expired"] and m["digest"]=="sha256:"+digest and m["size_in_bytes"]==size and m["workflow_run"]["id"]==run and m["workflow_run"]["head_sha"]==commit and j["id"]==job and j["run_id"]==run and j["status"]=="completed" and j["conclusion"]=="success",name
  (proof/(name+"-artifact-meta.json")).write_bytes(meta);(proof/(name+"-job-meta.json")).write_bytes(jraw)
  path=proof/(name+".zip")
  with path.open("wb") as f:subprocess.run(["gh","api","repos/"+repo+"/actions/artifacts/"+str(aid)+"/zip"],stdout=f,check=True)
  b=sha(path,digest);assert len(b)==size
  with zipfile.ZipFile(io.BytesIO(b)) as z:assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  pins.append({"role":name,"run":run,"job":job,"artifact":aid,"bytes":size,"sha256":digest,"activation_commit":commit})
  print("Actual prior artifact exact",name,aid,digest,flush=True)
 with zipfile.ZipFile(proof/"market.zip") as z:
  r=z.read(BASE+"actual/receipt.json");assert len(r)==41035578 and H(r)==RECEIPT;(proof/"actual-market-paid-warm-receipt.json").write_bytes(r)
 with zipfile.ZipFile(proof/"category.zip") as z:
  r=z.read(BASE+"actual/receipt.json");assert H(r)=="3b09a7b6f98c4f31d523e7b1b2c39a1589656d99d56c94642f0448da54146aa6"
  x=json.loads(r);assert x["complete"] and not x["errors"] and x["actualCostlessCategory"]["actualPhysicalAcceptedOnce"] and x["actualCostlessCategory"]["actualNoPaidNoStorageMutation"]
  module=z.read(BASE+"actual-final-829-costless-category-only/package/runtime/battle-console-portraits.mjs");assert len(module)==25742 and H(module)=="8b1494357a6acb3040da1864078e30f48d5445ec15241959d4c80934ccd48756";(proof/"battle-console-portraits-four-port.mjs").write_bytes(module)
 cat=out/"category";subprocess.run([sys.executable,str(categoryBinder),str(mf),str(corrected),str(proof/"battle-console-portraits-four-port.mjs"),str(categoryProof),str(proof/"actual-market-paid-warm-receipt.json"),str(cat),"--actual-market-paid-receipt-sha256",RECEIPT,"--root-actual-market-paid-receipt-reviewed"],check=True)
 sha(cat/"manifest.json",CATEGORY)
 candidate=out/"integrated";subprocess.run([sys.executable,str(integratedBinder),str(cat/"package"),str(cat/"manifest.json"),str(proof/"market.zip"),str(categoryProof),str(proof/"before568.zip"),str(proof/"after568.zip"),str(proof/"before844.zip"),str(proof/"after844.zip"),str(proof/"maskPair.zip"),str(candidate)],check=True)
 raw=sha(candidate/"manifest.json",FINAL);m=json.loads(raw);assert m["file_count"]==833 and m["payload_bytes"]==160772497 and m["actual_cold_import_smoke_pending"] and not m["public"] and not m["publish"]
 q={"schema":"vc-exact-prior-actual-proofs-current-private-convergence-materialization/1","actual_prior_artifacts":pins,"corrected_market_manifest_sha256":CORRECTED,"category_base_manifest_sha256":CATEGORY,"integrated_manifest_sha256":FINAL,"file_count":833,"payload_bytes":160772497,"actual_market_paid_warm_receipt_sha256":RECEIPT,"actual_market_warm_typed_slot_sha256":m["actual_prior_market_warm_typed_slot_sha256"],"source_package_materialized":True,"actual_integrated_live_browser_pending":True,"public":False}
 (out/"materialization.json").write_bytes((json.dumps(q,sort_keys=True,indent=2)+"\n").encode("utf-8"));print(json.dumps(q,sort_keys=True))
if __name__=="__main__":main()
