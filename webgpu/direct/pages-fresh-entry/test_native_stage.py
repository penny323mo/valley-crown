#!/usr/bin/env python3
"""Focused CPU/filesystem regression on exact R33+ candidate and prior actual Pages receipt.
No hosted requests or browser/game actions. Does not mutate input/stage paths.
"""
from argparse import ArgumentParser
from pathlib import Path
import tempfile,json,hashlib,os,shutil
from native_identity import verify_native,digest,CONFIG_PREFIX,CONFIG_SUFFIX,DEPLOYMENT_FILE,DEPLOYMENT_SHA,DEPLOYMENT_PROOF,LEGACY_SHA,RECOVERY_SHA,RECOVERY_PROOF
from stage_latest import verify_prior_receipt,patch_entry
from fresh_entry import stage_fresh_entry,sha,launcher_html,CINEMATIC_SHEET,CINEMATIC_SHA,ROOT

a=ArgumentParser();a.add_argument("candidate",type=Path);a.add_argument("staged",type=Path);a.add_argument("prior",type=Path);a.add_argument("--result",type=Path);args=a.parse_args()
p=args.candidate/"package"; m=json.loads((args.candidate/"manifest.json").read_bytes()); files=m["files"]
staged=args.staged
r=json.loads((staged/"release-receipt.json").read_bytes());release=r["latest_pointer"]["release"]
prior=json.loads(args.prior.read_bytes())
entry_name=f"compatibility-expansion-{release}.html"; html=(p/entry_name).read_text()
cfg_name=f"vc-static-config-{release}.js"
checks=[]
def success(name,fn):
    fn();checks.append({"name":name,"pass":True})
def rejects(name,fn,msg):
    try: fn()
    except ValueError as e:
        assert msg in str(e),(name,str(e))
    else: raise AssertionError(name+" failed open")
    checks.append({"name":name,"pass":True,"rejected":msg})

def exact_source():
    q=verify_native(p,files,html,release)
    assert q["active"]["path"]==DEPLOYMENT_FILE and q["active"]["sha256"]==DEPLOYMENT_SHA
    assert q["legacy"]["sha256"]==LEGACY_SHA and q["active"]!=q["legacy"]
    assert set(q["qualified_proofs"])=={RECOVERY_PROOF,DEPLOYMENT_PROOF}
    assert q==r["native_boot_identity"]
success("actual source named pack/config/lineage",exact_source)
def exact_staged():
    q=verify_native(staged/"play",files,(staged/"play"/entry_name).read_text(),release)
    assert q==r["native_boot_identity"] and r["native_pck_sha256"]==DEPLOYMENT_SHA
    assert r["native_pck_path"]==DEPLOYMENT_FILE and r["legacy_compatibility_pck_sha256"]==LEGACY_SHA
    assert r["public_access"] is None and r["target_public_access"] is True and r["live_access_verified"] is False and r["staging_only"] is True
    assert r["staged_files"]["play/"+DEPLOYMENT_FILE]==digest(staged/"play"/DEPLOYMENT_FILE)
success("actual final named pack byte readback and stage access labels",exact_staged)
def exact_markup():
    text=(staged/"play"/entry_name).read_text()
    assert text==patch_entry(html,release), "cinematic release entry changed beyond metadata"
    assert "vc-launch-menu-skin" not in text and sha(staged/"play"/CINEMATIC_SHEET)==CINEMATIC_SHA
    expected=r["latest_pointer"]
    assert json.loads((staged/"latest.json").read_text())==expected
    assert expected["entry_sha256"]==sha(staged/"play"/entry_name)
    assert expected["source_manifest_sha256"]==sha(args.candidate/"manifest.json")
    assert r["staged_files"]["play/"+entry_name]["sha256"]==expected["entry_sha256"]
    assert (staged/"index.html").read_text()==launcher_html("./")
    assert (staged/"play/index.html").read_text()==launcher_html("../")
    for name in r["historical_aliases"]:
        assert (staged/name).read_text()==launcher_html("../" if name.startswith("play/") else "../../")
    for name,rec in prior["staged_files"].items():
        if (staged/name).is_file() and name not in r["historical_aliases"]+["index.html","play/index.html","play/credits.html","manifest.webmanifest","latest.json","release-receipt.json"]:
            assert r["staged_files"][name]["sha256"]==rec["sha256"]
success("exact cinematic entry, stable latest digest, historical aliases and immutable common URLs",exact_markup)
success("legacy published receipt shape accepted",lambda:verify_prior_receipt(prior))
rejects("staged receipt cannot impersonate live readback",lambda:verify_prior_receipt(r),"separate live receipt SHA")
rejects("wrong live receipt SHA",lambda:verify_prior_receipt(r,"0"*64),"separate live receipt SHA")
success("explicit separate pinned schema3 readback contract",lambda:verify_prior_receipt(r,sha(staged/"release-receipt.json")))
rejects("legacy fallback pack substituted",lambda:verify_native(p,files,html.replace('mainPack:"'+DEPLOYMENT_FILE+'"','mainPack:"index.pck"'),release),"qualified release profile")
rejects("mainPack omitted would silently choose legacy",lambda:verify_native(p,files,html.replace('mainPack:"'+DEPLOYMENT_FILE+'",',''),release),"qualified release profile")
rejects("duplicate mainPack rejected",lambda:verify_native(p,files,html.replace('mainPack:"'+DEPLOYMENT_FILE+'",','mainPack:"'+DEPLOYMENT_FILE+'", mainPack:"index.pck",'),release),"nonliteral or duplicate")
rejects("Engine fileSizes wrong active byte count",lambda:verify_native(p,files,html.replace('57983572','57983571'),release),"Engine fileSizes")
rejects("wrong versioned static config script",lambda:verify_native(p,files,html.replace(cfg_name,'vc-static-config-r29.js'),release),"wrong release static config")
bad={**files,DEPLOYMENT_FILE:{"bytes":57983572,"sha256":LEGACY_SHA}}
rejects("manifest active SHA cannot use legacy",lambda:verify_native(p,bad,html,release),"unexpected manifest pin")
def cfg_json(path):return json.loads(path.read_text().strip()[len(CONFIG_PREFIX):-len(CONFIG_SUFFIX)])
def write_cfg(path,cfg):
    path.unlink()
    path.write_text(CONFIG_PREFIX+json.dumps(cfg,separators=(",", ":"))+CONFIG_SUFFIX+"\n")
def mutate_hardlink(path,text):
    path.unlink()
    path.write_text(text)
with tempfile.TemporaryDirectory() as folder:
    # Hardlink only file references into scratch; atomically unlink each changed
    # path before writing and verify the original candidate hash remains stable.
    q=Path(folder)/"copy"
    shutil.copytree(p,q,copy_function=os.link)
    source_config=digest(p/cfg_name); original_cfg=cfg_json(q/cfg_name)
    cfg=dict(original_cfg,pck_sha256=LEGACY_SHA)
    write_cfg(q/cfg_name,cfg)
    bad={**files,cfg_name:digest(q/cfg_name)}
    rejects("self-consistently repinned static config wrong active SHA",lambda:verify_native(q,bad,html,release),"static config active PCK SHA")
    cfg=dict(original_cfg,actual_native_recovery_pck_file="index.pck")
    write_cfg(q/cfg_name,cfg);bad={**files,cfg_name:digest(q/cfg_name)}
    rejects("static config wrong named pack",lambda:verify_native(q,bad,html,release),"named active PCK")
    assets=dict(original_cfg["assets"])
    k=next(k for k in assets if k not in (RECOVERY_PROOF,DEPLOYMENT_PROOF))
    assets[k]={"bytes":assets[k]["bytes"],"sha256":"0"*64}
    write_cfg(q/cfg_name,dict(original_cfg,assets=assets));bad={**files,cfg_name:digest(q/cfg_name)}
    rejects("static asset pin mismatch",lambda:verify_native(q,bad,html,release),"static config asset pin mismatch")
    # Even if modified proof bytes are made self-consistent in manifest and
    # config, exact previously qualified proof SHA remains immutable.
    proof_path=q/"assets"/DEPLOYMENT_PROOF
    proof=json.loads(proof_path.read_bytes());proof["previous_pack_sha_exact"]=False
    mutate_hardlink(proof_path,json.dumps(proof))
    assets=dict(original_cfg["assets"]);assets[DEPLOYMENT_PROOF]=digest(proof_path)
    write_cfg(q/cfg_name,dict(original_cfg,assets=assets,actual_native_deployment_pack_proof_sha256=assets[DEPLOYMENT_PROOF]["sha256"]))
    bad={**files,cfg_name:digest(q/cfg_name),"assets/"+DEPLOYMENT_PROOF:digest(proof_path)}
    rejects("repinned wrong occupancy qualification",lambda:verify_native(q,bad,html,release),"exact proof pin mismatch")
    # Active pack byte mismatch in a named output cannot be masked by legacy.
    mutate_hardlink(q/DEPLOYMENT_FILE,"wrong active pack")
    rejects("named active PCK readback mismatch",lambda:verify_native(q,bad,html,release),"named file bytes mismatch")
    assert digest(p/cfg_name)==source_config and digest(p/DEPLOYMENT_FILE)==files[DEPLOYMENT_FILE]
with tempfile.TemporaryDirectory() as folder:
    q=Path(folder)/"local"
    e=q/"play"/entry_name;e.parent.mkdir(parents=True)
    e.write_text(html.replace('<link rel="stylesheet" href="'+CINEMATIC_SHEET+'">',''))
    rejects("cinematic release missing qualified stylesheet",lambda:stage_fresh_entry(q,release,"a"*64,{"staged_files":{}}),"missing/duplicate exact R33")
    e.write_text(html); css=q/"play"/CINEMATIC_SHEET;css.parent.mkdir(parents=True);css.write_text("different")
    rejects("cinematic stylesheet changed",lambda:stage_fresh_entry(q,release,"a"*64,{"staged_files":{}}),"cinematic title sheet bytes mismatch")
    shutil.copyfile(p/CINEMATIC_SHEET,css)
    common=q/"play/common.js";common.write_text("wrong shared bytes")
    old={"staged_files":{"play/common.js":{"sha256":"0"*64}}}
    rejects("shared URL bytes changed",lambda:stage_fresh_entry(q,release,"a"*64,old),"shared resource URL changed bytes")
    legacy=q/"play/compatibility-expansion-r21.html";legacy.write_text("<html><head></head><body>legacy</body></html>")
    def legacy_skin():
        pointer=stage_fresh_entry(q,"r21","a"*64,{"staged_files":{}})
        assert "vc-launch-menu-skin" in legacy.read_text() and pointer["entry_sha256"]==sha(legacy)
    success("legacy R21 retains original menu skin",legacy_skin)
summary={"status":"PASS","scope":"actual source and staged bytes; CPU/file-only negative regression, no browser or hosted test","checks":checks,"passed":len(checks),
         "source_manifest_sha256":sha(args.candidate/"manifest.json"),"prior_actual_receipt_sha256":sha(args.prior),
         "stage":{k:r[k] for k in ("schema","source_commit","public_access","target_public_access","live_access_verified","staged_file_count_excluding_receipt","staged_payload_bytes_excluding_receipt","latest_pointer","native_boot_identity","historical_aliases")},
         "stage_receipt_sha256":sha(staged/"release-receipt.json")}
if args.result:args.result.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(summary))
