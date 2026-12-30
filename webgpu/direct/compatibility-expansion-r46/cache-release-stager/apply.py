#!/usr/bin/env python3
"""Build isolated candidate stage helper; never call or stage the game here."""
import argparse,hashlib,json
from pathlib import Path
PIN={
 "stage_latest.py":"8e71c499e14c52faa936600301ad1da5ba7dd966f5b2d8a1f25a9e03f6ef9c6e",
 "fresh_entry.py":"eca8beb6f14beddd78c4d35920d9a56d0dd16c4d9d5d44537e0a4dc237948dac",
 "native_identity.py":"e936fe2b67588a3410fcb2069f6568152c2cf196c3d700dd8fd6fa528c28c9ce",
 "test_native_stage.py":"6249f64bd6231e7bc8a02a6e4a53da71e6e3dd52bbd7f2198991594d7ff61037",
 "test_fresh_entry.py":"2e22de566b7e5ba154af881b17d0b29d01e1c9cd383629d3a9b3090249e67e7c",
 "vc-splash-keyart-v1.b64":"ddb5c06de5f3091166f28559768662eba411eaebee67343d47d4f49a460ffec0",
 "menu_skin.css":"08a2e2032394d3c90549b016339a0581186673b216e00f4feffe56d865982c3d"}
def sha(b):return hashlib.sha256(b).hexdigest()
def replace(s,old,new):
    if s.count(old)!=1:raise ValueError("source anchor mismatch: "+old[:80])
    return s.replace(old,new,1)
def stage_patch(s):
    s=replace(s,"from native_identity import verify_native","from native_identity import verify_native\nfrom prior_release import verify_prior_receipt,restore_prior_dependencies,require_prior_closure")
    start=s.index("def verify_prior_receipt(");end=s.index("\ndef stage(",start)
    s=s[:start]+s[end:]
    s=replace(s,"    verify_prior_receipt(prior,prior_live_receipt_sha256)","    prior_rows=verify_prior_receipt(prior,prior_live_receipt_sha256)")
    s=replace(s,"    # Stable root and play alias; prior released game URL now links to current","    # Preserve all prior version-specific dependency URLs before aliases.\n    prior_deps=restore_prior_dependencies(p,files,game,prior_rows,patch_host)\n    excluded=[n for n in excluded if \"play/\"+n not in prior_deps]\n\n    # Stable root and play alias; prior released game URL now links to current")
    s=replace(s,'    ck(pointer["entry_sha256"]==staged["play/"+ENTRY]["sha256"],"pointer does not identify final entry markup")','    ck(pointer["entry_sha256"]==staged["play/"+ENTRY]["sha256"],"pointer does not identify final entry markup")\n    prior_closure=require_prior_closure(prior_rows,staged,aliases)')
    s=replace(s,'        "latest_pointer":pointer, "historical_aliases":aliases,','        "latest_pointer":pointer, "historical_aliases":aliases,\n        "prior_live_receipt_sha256":prior_live_receipt_sha256,\n        "prior_preserved_dependency_urls":prior_deps, "prior_url_closure":prior_closure,')
    s=replace(s,' ap.add_argument("--prior-live-receipt-sha",help="Schema 3+ only: independently obtained live Pages receipt SHA; not a local staging assertion")',' ap.add_argument("--prior-live-receipt-sha",required=True,help="Independently obtained actual live Pages receipt SHA (all schemas); not a local staging assertion")')
    s=replace(s,' if a.prior_live_receipt_sha: ck(H(raw_prior)==a.prior_live_receipt_sha,"prior live receipt bytes do not match supplied SHA")',' ck(H(raw_prior)==a.prior_live_receipt_sha,"prior live receipt bytes do not match supplied SHA")')
    return s
def test_patch(s):
    s=replace(s,"from stage_latest import verify_prior_receipt,patch_entry","from stage_latest import verify_prior_receipt,patch_entry\nfrom prior_release import require_prior_closure")
    s=replace(s,'    for name,rec in prior["staged_files"].items():\n        if (staged/name).is_file() and name not in r["historical_aliases"]+["index.html","play/index.html","play/credits.html","manifest.webmanifest","latest.json","release-receipt.json"]:\n            assert r["staged_files"][name]["sha256"]==rec["sha256"]','    assert require_prior_closure(prior["staged_files"],r["staged_files"],r["historical_aliases"])==r["prior_url_closure"]\n    assert r["prior_live_receipt_sha256"]==sha(args.prior)')
    s=replace(s,'success("legacy published receipt shape accepted",lambda:verify_prior_receipt(prior))','success("legacy published receipt exact pin accepted",lambda:verify_prior_receipt(prior,sha(args.prior)))\nrejects("legacy receipt missing live pin",lambda:verify_prior_receipt(prior),"separate live receipt SHA")')
    return s
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("base",type=Path);a.add_argument("output",type=Path);x=a.parse_args()
    if x.output.exists():raise ValueError("new isolated output directory required")
    raw={n:(x.base/n).read_bytes() for n in PIN}
    if any(sha(b)!=PIN[n] for n,b in raw.items()):raise ValueError("exact base helper source SHA mismatch")
    raw["stage_latest.py"]=stage_patch(raw["stage_latest.py"].decode()).encode()
    raw["test_native_stage.py"]=test_patch(raw["test_native_stage.py"].decode()).encode()
    raw["prior_release.py"]=(Path(__file__).parent/"prior_release.py").read_bytes()
    for n,b in raw.items():
        if n.endswith(".py"):compile(b,n,"exec")
    x.output.mkdir(parents=True)
    for n,b in raw.items():(x.output/n).write_bytes(b)
    print(json.dumps({"scope":"source-only candidate helper","base_sha256":PIN,"output_sha256":{n:sha(b) for n,b in raw.items()}},sort_keys=True,indent=2))
if __name__=="__main__":main()
