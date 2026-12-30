#!/usr/bin/env python3
"""Detached small checks against actual R15 receipt and R45 candidate rows.
No browser/native runtime, large packs opened, public fetch or deployment."""
import argparse,copy,hashlib,json,sys,tempfile
from pathlib import Path
a=argparse.ArgumentParser(description=__doc__);a.add_argument("helper",type=Path);a.add_argument("prior",type=Path);a.add_argument("candidate",type=Path);a.add_argument("--result",type=Path,required=True);x=a.parse_args()
sys.path.insert(0,str(x.helper))
from prior_release import verify_prior_receipt,restore_prior_dependencies,require_prior_closure,canonical,digest
from stage_latest import patch_host,patch_entry
from native_identity import parse_entry,strict_config
from fresh_entry import CINEMATIC_SHEET,CINEMATIC_SHA
R15="d584975103066d4f25461af00eebbefded7784caee9bbab046dba80d4d0b020c"
R45="1ef84d0a65c2d6306f0fad5f8c5b649b90fd4221cf23b2282790314c9e19c20f"
raw=x.prior.read_bytes();p=json.loads(raw);assert digest(raw)["sha256"]==R15 and raw==canonical(p)
mb=(x.candidate/"manifest.json").read_bytes();assert digest(mb)["sha256"]==R45
m=json.loads(mb);f=m["files"];pkg=x.candidate/"package"
checks=[]
def yes(n,fn):
    r=fn();checks.append({"name":n,"pass":True});return r
def no(n,fn,substr):
    try:fn()
    except ValueError as exc:assert substr in str(exc),(n,str(exc))
    else:raise AssertionError(n+" failed open")
    checks.append({"name":n,"pass":True,"denied":substr})
def repin(q):return digest(canonical(q))["sha256"]
rows=yes("actual archived live R15 receipt exact independent pin",lambda:verify_prior_receipt(p,R15))
no("absent receipt SHA",lambda:verify_prior_receipt(p),"separate live receipt SHA")
no("wrong receipt SHA",lambda:verify_prior_receipt(p,"0"*64),"separate live receipt SHA")
changed=copy.deepcopy(p);changed["source_commit"]="0"*40
no("tampered prior with unchanged SHA",lambda:verify_prior_receipt(changed,R15),"separate live receipt SHA")
bad=copy.deepcopy(p);bad["host"]="https://other.example/";no("wrong host even repinned",lambda:verify_prior_receipt(bad,repin(bad)),"schema/host")
bad=copy.deepcopy(p);bad["staged_files"]["play/../bad"]={"bytes":1,"sha256":"0"*64}
no("unsafe prior row even repinned",lambda:verify_prior_receipt(bad,repin(bad)),"unsafe")
bad=copy.deepcopy(p);bad["staged_file_count_excluding_receipt"]+=1
no("wrong prior aggregate",lambda:verify_prior_receipt(bad,repin(bad)),"aggregate")
bad=copy.deepcopy(p);bad["save_namespace"]="new"
no("wrong save namespace",lambda:verify_prior_receipt(bad,repin(bad)),"namespace")
aliases=sorted(n for n in rows if n.startswith("builds/") and n.endswith("/index.html") or n=="play/compatibility-expansion-r15.html")
mock=dict(rows)
mock["index.html"]={"bytes":1,"sha256":"1"*64}
for n in aliases:mock[n]={"bytes":1,"sha256":"1"*64}
closure=yes("all 1094 actual prior paths kept and aliases intentionally mutable",lambda:require_prior_closure(rows,mock,aliases))
assert closure["prior_path_count"]==1094 and not closure["missing_prior_paths"] and not closure["changed_immutable_prior_paths"]
missing=dict(mock);missing.pop("play/vc-compatibility-r15-host.js")
no("old dependency omitted rejects even if alias valid",lambda:require_prior_closure(rows,missing,aliases),"historical URL missing")
tampered=dict(mock);tampered["play/vc-compat-expansion-r15-launch.js"]={"bytes":1,"sha256":"1"*64}
no("old dependency changed rejects",lambda:require_prior_closure(rows,tampered,aliases),"immutable URL changed")
tampered=dict(mock);tampered["manifest.webmanifest"]={"bytes":1,"sha256":"1"*64}
no("PWA identity document changed rejects",lambda:require_prior_closure(rows,tampered,aliases),"immutable URL changed")
no("arbitrary immutable URL as alias rejects",lambda:require_prior_closure(rows,mock,aliases+["manifest.webmanifest"]),"unknown historical alias")
with tempfile.TemporaryDirectory() as td:
    g=Path(td)/"game";g.mkdir()
    deps=yes("two actual R15 historical dependencies reconstructed from exact current source",lambda:restore_prior_dependencies(pkg,f,g,rows,patch_host))
    assert set(deps)=={"play/vc-compatibility-r15-host.js","play/vc-compat-expansion-r15-launch.js"}
    assert all(digest((g/n.removeprefix("play/")).read_bytes())==rows[n] for n in deps)
    yes("idempotent old dependency destination bytes accepted",lambda:restore_prior_dependencies(pkg,f,g,rows,patch_host))
    (g/"vc-compatibility-r15-host.js").write_text("wrong")
    no("destination collision rejects",lambda:restore_prior_dependencies(pkg,f,g,rows,patch_host),"destination collision")
    missing_f=dict(f);missing_f.pop("vc-compatibility-r15-host.js")
    no("untracked historical dependency source rejects",lambda:restore_prior_dependencies(pkg,missing_f,g,rows,patch_host),"missing historical dependency source")
    bad_f=dict(f);bad_f["vc-compat-expansion-r15-launch.js"]={"bytes":1,"sha256":"1"*64}
    (g/"vc-compatibility-r15-host.js").unlink()
    no("historical source bytes not exact rejects",lambda:restore_prior_dependencies(pkg,bad_f,g,rows,patch_host),"source bytes mismatch")
    bad_rows=dict(rows);bad_rows["play/vc-compatibility-r15-host.js"]={"bytes":1,"sha256":"1"*64}
    no("wrong old public host cannot be reconstructed",lambda:restore_prior_dependencies(pkg,f,g,bad_rows,patch_host),"cannot reconstruct")
# Current source boot markup only; no large binaries read.
def boot():
    h=(pkg/"compatibility-expansion-r45.html").read_text()
    cfg,active,sizes=parse_entry(h,"r45");q=strict_config(pkg/cfg)
    assert active=="deployment-r32-76da90a818d737ac.pck" and sizes=={active:57983572,"index.wasm":37700666}
    assert q["pck_sha256"]==f[active]["sha256"]=="76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe"
    assert len(q["assets"])==228 and all(f.get("assets/"+n)==v for n,v in q["assets"].items())
    assert f[CINEMATIC_SHEET]["sha256"]==CINEMATIC_SHA
    return {"active":active,"config":cfg,"asset_rows":len(q["assets"]),
            "current_public_host_patch":digest(patch_host((pkg/"vc-compatibility-r45-host.js").read_text(),"r45").encode()),
            "current_public_entry_patch":digest(patch_entry(h,"r45").encode())}
bootinfo=yes("exact R45 boot markup/current asset manifest rows retained",boot)
report={"scope":"detached source/receipt and actual small dependency bytes, no full stage, no large pack read, no hosted action","prior_receipt_sha256":R15,"r45_manifest_sha256":R45,"checks":checks,"pass_count":len(checks),"actual_old_public_dependency_rows":deps,"prior_closure_fixture":closure,"boot_markup":bootinfo}
x.result.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print("PASS",len(checks))
