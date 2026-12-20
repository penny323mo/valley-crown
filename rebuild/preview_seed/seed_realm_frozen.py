"""Explicit, one-archive-only bridge to the existing release seeder."""
import argparse
import json
import os
from pathlib import Path

import preview
import realm_frozen_preview as frozen
import seed

APPROVAL_PATH = "rebuild/preview_seed/approved-realm-e4ed.json"
MARKER = "[seed-realm-e4ed]"
PIN_SHA = "764a601098f17507cc9d56ecb559a98748ffba3d090e2803b7fba0753bbdc71f"
ARCHIVE_SHA = "100defa22cb2afcd4fdee9dd1e5a7fed6f424196efeed31115145b50f2a66acf"
PROD = (frozen.PRODUCTION_RUN, 460269783, frozen.SOURCE, frozen.PRODUCTION_ID,
        "frontier-web-replay-realm-footprint", frozen.PRODUCTION_SHA, preview.LIMIT_ZIP)
TERM = (frozen.TERMINAL_RUN, 461621034, frozen.TERMINAL_HEAD, frozen.TERMINAL_ID,
        "realm-e4ed-clean-terminal-advisory", frozen.TERMINAL_SHA, 12_000_000)

def expected_approval():
    def source(ref):
        return dict(zip(("run_id","workflow_id","head","artifact_id","name","sha256"),ref))
    return {"production":source(PROD),"terminal":source(TERM),
            "expected_curated_archive_sha256":ARCHIVE_SHA,"expected_curated_pin_sha256":PIN_SHA}

def verify_event(event, commit, head):
    before = event.get("before")
    seed.require(type(before) is str and seed.COMMIT.fullmatch(before)
                 and seed.COMMIT.fullmatch(head) and head != before and event.get("after") == head
                 and all(event.get(k) is False for k in ("forced","created","deleted")),
                 "Realm seeding requires a normal source-main advance")
    files = commit.get("files") or []
    message = (commit.get("commit") or {}).get("message","")
    seed.require(commit.get("sha")==head and [x.get("sha") for x in commit.get("parents",[])]==[before]
                 and len(files)==1 and files[0].get("filename")==APPROVAL_PATH
                 and files[0].get("status")=="added"
                 and message.splitlines() and message.splitlines()[0].endswith(" "+MARKER),
                 "Only a separately reviewed pin addition with the exact Realm marker may activate")

def verify_enablement():
    seed.require(os.environ.get("GITHUB_REPOSITORY")==seed.REPO
                 and os.environ.get("GITHUB_REF")=="refs/heads/main"
                 and os.environ.get("GITHUB_EVENT_NAME")=="push", "Realm seeding permitted only on source main pushes")
    head = os.environ.get("GITHUB_SHA","")
    seed.require(seed.COMMIT.fullmatch(head),"Missing exact workflow head")
    event=seed.json_unique(seed.load_bytes(Path(os.environ["GITHUB_EVENT_PATH"]),2_000_000))
    verify_event(event,seed.api_json("/commits/"+head),head)
    approval=seed.json_unique(seed.load_bytes(Path(APPROVAL_PATH),8_000))
    seed.require(approval==expected_approval(),"Frozen Realm activation pin differs from reviewed exact inputs")

def verify_upstream(ref, run, art, repo):
    run_id, workflow_id, head, artifact_id, name, digest, cap = ref
    seed.require(repo.get("id")==seed.REPO_ID and repo.get("full_name")==seed.REPO
                 and repo.get("private") is False and repo.get("visibility")=="public",
                 "Source repository identity/visibility mismatch")
    seed.require(run.get("id")==run_id and run.get("workflow_id")==workflow_id
                 and run.get("head_sha")==head and run.get("event")=="push"
                 and run.get("head_branch")=="main" and run.get("status")=="completed"
                 and run.get("conclusion")=="success"
                 and (run.get("repository") or {}).get("id")==seed.REPO_ID
                 and (run.get("head_repository") or {}).get("id")==seed.REPO_ID,
                 "Source run identity/status mismatch")
    started,created,ended=run.get("run_started_at"),art.get("created_at"),run.get("updated_at")
    seed.require(all(type(x) is str and len(x)==20 and x.endswith("Z") for x in (started,created,ended))
                 and started<=created<=ended,"Raw artifact was not created in the successful run attempt")
    w=art.get("workflow_run") or {}
    seed.require(art.get("id")==artifact_id and art.get("name")==name and art.get("expired") is False
                 and type(art.get("size_in_bytes")) is int and 0<art["size_in_bytes"]<=cap
                 and art.get("digest")=="sha256:"+digest and w.get("id")==run_id
                 and w.get("head_sha")==head and w.get("head_branch")=="main"
                 and w.get("repository_id")==seed.REPO_ID and w.get("head_repository_id")==seed.REPO_ID,
                 "Raw artifact identity, freshness, digest or scope mismatch")

def validate_realm_handoff(p):
    seed.require(type(p) is dict and p.get("kind")=="realm-frozen","This workflow only hands off frozen Realm")
    ordinary={k:v for k,v in p.items() if k not in ("kind","terminal_evidence")}
    seed.validate_pin(ordinary)
    frozen.verify_identity(p,seed.require)
    seed.require(p["archive_sha256"]==ARCHIVE_SHA,"Curated archive must use independently recorded deterministic digest")

def prepare(directory):
    repo=seed.api_json("")
    # Both identities checked before downloading either. No first-page fuzzy search.
    for ref in (PROD,TERM):
        verify_upstream(ref,seed.api_json(f"/actions/runs/{ref[0]}"),
                        seed.api_json(f"/actions/artifacts/{ref[3]}"),repo)
    raw,terminal=(seed.download_api(f"/actions/artifacts/{ref[3]}/zip","pinned Realm artifact")
                  for ref in (PROD,TERM))
    data,pin=frozen.curate(raw,terminal,preview)
    validate_realm_handoff(pin)
    pin_bytes=(json.dumps(pin,indent=2)+"\n").encode()
    seed.require(seed.sha(data)==ARCHIVE_SHA and seed.sha(pin_bytes)==PIN_SHA,"Unexpected deterministic curation")
    _,name,_=seed.labels(frozen.SOURCE)
    directory.mkdir(exist_ok=False)
    (directory/name).write_bytes(data)
    (directory/"preview-release.DRAFT.json").write_bytes(pin_bytes)
    with open(os.environ["GITHUB_OUTPUT"],"a") as out:
        print("archive_sha256="+ARCHIVE_SHA,"pin_sha256="+PIN_SHA,sep="\n",file=out)
    print("Exact frozen Realm curation verified; raw inputs not retained or uploaded.")

def publish(directory):
    seed.require(os.environ.get("VERIFIED_ARCHIVE_SHA256")==ARCHIVE_SHA
                 and os.environ.get("VERIFIED_PIN_SHA256")==PIN_SHA,"Verified read-only job did not attest exact handoff")
    approved={"source_commit":frozen.SOURCE,"workflow_run_id":frozen.PRODUCTION_RUN,
              "source_artifact_id":frozen.PRODUCTION_ID,"source_artifact_sha256":frozen.PRODUCTION_SHA}
    seed.publish(approved,directory,frozen_realm_validator=validate_realm_handoff)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase",choices=("prepare","publish"))
    cli.add_argument("directory",type=Path)
    ns=cli.parse_args()
    verify_enablement()
    (prepare if ns.phase=="prepare" else publish)(ns.directory)
