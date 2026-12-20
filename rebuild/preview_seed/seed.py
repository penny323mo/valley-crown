"""Prepare a reviewed Frontier archive, or seed that exact immutable GitHub Release."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

from curate_seed import curate
from curate_team_seed import curate as curate_team
from current_realm_gate import verify_current_realm
from preview import COMMIT, LIMIT_ZIP, SHA, json_unique, require, sha, validate_pin

REPO = "penny323mo/valley-crown"
REPO_ID = 1448921570
WORKFLOW_ID = 460269783  # Export and replay Frontier Web
ORDINARY_PIN = "rebuild/preview_seed/approved.json"
TEAM_PIN = "rebuild/preview_seed/approved-team.json"
PIN = os.environ.get("SEED_PIN", ORDINARY_PIN)
require(PIN in (ORDINARY_PIN, TEAM_PIN), "Unknown seed pin path")
IS_TEAM = PIN == TEAM_PIN
if IS_TEAM:
    WORKFLOW_ID = 460974780
API = "https://api.github.com"
ARTIFACT_NAMES = ({"frontier-team-clean-candidate-not-for-publishing"} if IS_TEAM else
                  {"frontier-web-replay-opening", "frontier-web-replay-match", "frontier-web-replay-realm-clean-current"})
FIELDS = {"source_commit", "workflow_run_id", "run_attempt", "source_artifact_id",
          "source_artifact_name", "source_artifact_sha256"}


def load_bytes(path, limit):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= limit,
            "Expected bounded regular file: " + path.name)
    return path.read_bytes()


def load_approved():
    pin = json_unique(load_bytes(Path(PIN), 4_000))
    require(type(pin) is dict and set(pin) == FIELDS, "Unrecognized enablement pin")
    require(type(pin["source_commit"]) is str and COMMIT.fullmatch(pin["source_commit"]),
            "Need exact source commit")
    require(type(pin["source_artifact_sha256"]) is str and SHA.fullmatch(pin["source_artifact_sha256"]),
            "Need exact source artifact digest")
    require(pin["source_artifact_name"] in ARTIFACT_NAMES, "Unrecognized winning artifact")
    require(all(type(pin[k]) is int and pin[k] > 0
                for k in ("workflow_run_id", "run_attempt", "source_artifact_id")),
            "Need exact run, run attempt and artifact IDs")
    return pin


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_open(path, binary=False):
    request = urllib.request.Request(API+"/repos/"+REPO+path, headers={
        "Authorization": "Bearer "+os.environ["GH_TOKEN"],
        "Accept": "application/octet-stream" if binary else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    return urllib.request.build_opener(NoRedirect).open(request, timeout=45)


def api_json(path, missing_ok=False):
    try:
        with api_open(path) as response:
            return json_unique(response.read(2_000_001))
    except urllib.error.HTTPError as e:
        if missing_ok and e.code == 404:
            return None
        raise ValueError("GitHub API returned HTTP "+str(e.code)) from None


def verify_enablement():
    require(os.environ.get("GITHUB_REPOSITORY") == REPO
            and os.environ.get("GITHUB_REF") == "refs/heads/main"
            and os.environ.get("GITHUB_EVENT_NAME") == "push", "Only a reviewed push to source main")
    event = json_unique(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    head, before = os.environ["GITHUB_SHA"], event["before"]
    require(COMMIT.fullmatch(head) and COMMIT.fullmatch(before) and event["after"] == head
            and event["forced"] is False and event["created"] is False and event["deleted"] is False,
            "Seed enablement must be an ordinary, existing main advance")
    commit = api_json("/commits/"+head)
    require(commit["sha"] == head and [p["sha"] for p in commit["parents"]] == [before]
            and [f["filename"] for f in commit["files"]] == [PIN]
            and commit["files"][0]["status"] in {"added", "modified"},
            "Seed enablement requires a separate single-parent, pin-only commit")


def verify_source(pin, run, art, repo):
    c, r, a = [pin[k] for k in ("source_commit", "workflow_run_id", "source_artifact_id")]
    require(repo.get("id") == REPO_ID and repo.get("full_name") == REPO
            and repo.get("private") is False and repo.get("visibility") == "public",
            "Source repository no longer matches the verified public repository")
    require(run.get("id") == r and run.get("workflow_id") == WORKFLOW_ID
            and run.get("run_attempt") == pin["run_attempt"]
            and run.get("head_sha") == c and run.get("event") == "push" and run.get("head_branch") == "main"
            and run.get("status") == "completed" and run.get("conclusion") == "success"
            and (run.get("repository") or {}).get("id") == REPO_ID
            and (run.get("head_repository") or {}).get("id") == REPO_ID,
            "Wrong workflow, head, attempt or successful source run")
    started, created, ended = run.get("run_started_at"), art.get("created_at"), run.get("updated_at")
    require(all(type(x) is str and len(x) == 20 and x.endswith("Z") for x in (started,created,ended))
            and started <= created <= ended, "Artifact timestamp outside reviewed run attempt")
    w = art.get("workflow_run") or {}
    require(art.get("id") == a and art.get("name") == pin["source_artifact_name"]
            and art.get("expired") is False and type(art.get("size_in_bytes")) is int
            and 0 < art["size_in_bytes"] <= LIMIT_ZIP
            and art.get("digest") == "sha256:"+pin["source_artifact_sha256"]
            and w.get("id") == r and w.get("head_sha") == c and w.get("head_branch") == "main"
            and w.get("repository_id") == REPO_ID and w.get("head_repository_id") == REPO_ID,
            "Wrong, expired or unattested source CI artifact")


class PublicHTTPS(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlsplit(newurl)
        require(u.scheme == "https" and u.username is None and u.password is None,
                "Insecure download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def public_bytes(url):
    # No authenticated headers, cookies or auth handlers; never log redirected/signed URLs.
    try:
        with urllib.request.build_opener(PublicHTTPS).open(url, timeout=120) as result:
            require(urllib.parse.urlsplit(result.geturl()).scheme == "https", "Insecure download redirect")
            data = result.read(LIMIT_ZIP+1)
            require(0 < len(data) <= LIMIT_ZIP, "Download outside payload bound")
            return data
    except (urllib.error.URLError, TimeoutError) as e:
        raise ValueError("Readback download not available") from None


def download_api(path, purpose):
    try:
        with api_open(path, binary=path.startswith("/releases/assets/")) as response:
            data = response.read(LIMIT_ZIP+1)
            require(0 < len(data) <= LIMIT_ZIP, "Artifact outside payload bound")
            return data
    except urllib.error.HTTPError as e:
        require(e.code in (302, 303, 307), "No "+purpose+" download available")
        url = e.headers.get("Location", "")
        u = urllib.parse.urlsplit(url)
        require(u.scheme == "https" and u.hostname and u.username is None and u.password is None,
                "Invalid signed artifact redirect")
    return public_bytes(url)


def labels(commit):
    tag = "frontier-preview-"+commit
    return tag, tag+".zip", "Frontier preview "+commit[:12]


def release_body(p):
    return ("Optional Frontier preview; no progression is saved. Not the stable Pages game.\n\n"
            +f"Source: `{p['source_commit']}`\n"
            +f"Verified source workflow run: `{p['workflow_run_id']}`\n"
            +f"Raw archive SHA-256: `{p['source_artifact_sha256']}`\n"
            +f"Curated attachment SHA-256: `{p['archive_sha256']}`")


def tag_commit(tag):
    ref = api_json("/git/ref/tags/"+tag, missing_ok=True)
    if ref is None:
        return None
    require(ref.get("ref") == "refs/tags/"+tag and ref.get("object", {}).get("type") == "commit",
            "Tag conflicts; an existing foreign/annotated tag will not be changed")
    return ref["object"]["sha"]


def gh(*args):
    # Never use --clobber; avoid accidental write to cwd's remote or Interactive GH auth.
    completed = subprocess.run(["gh",*args], capture_output=True, check=False, timeout=180)
    if completed.returncode != 0:
        # Print an HTTP status and the short first failure only. Keep signed URL
        # query parameters, command arguments and credentials out of logs.
        import re
        msg = completed.stderr.decode("utf-8", "replace")
        msg = re.sub(r"https?://[^\s]+", "[URL]", msg)
        token = os.environ.get("GH_TOKEN")
        if token:
            msg = msg.replace(token, "[REDACTED]")
        summary = next((x for x in msg.splitlines() if x.strip()), "no diagnostics")
        raise ValueError("GitHub CLI operation failed: "+args[0]+" "+args[1]+": "+summary[:360])
    return completed.stdout


def matching_release(tag):
    # Authenticated listing includes drafts; the by-tag API only promises published ones.
    pages = json_unique(gh("api", f"/repos/{REPO}/releases?per_page=100", "--paginate", "--slurp"))
    matches = [x for page in pages for x in page if x.get("tag_name") == tag]
    require(len(matches) <= 1, "Ambiguous existing releases; no changes made")
    return matches[0] if matches else None


def verify_release(release, p, filename, name, data):
    require(release is not None and release.get("name") == name and release.get("prerelease") is True
            and release.get("target_commitish") == p["source_commit"]
            and (release.get("body") or "").strip() == release_body(p), "Existing Release identity conflicts")
    assets = release.get("assets")
    require(type(assets) is list and len(assets) == 1, "Missing/extra assets; refusing repair or overwrite")
    asset = assets[0]
    require(asset.get("name") == filename and asset.get("size") == len(data)
            and asset.get("state") == "uploaded"
            and (release["draft"] is True or asset.get("browser_download_url") == p["archive_url"])
            and asset.get("digest") == "sha256:"+p["archive_sha256"],
            "Existing release asset is not the exact curated ZIP")


def verify_draft_bytes(asset_id, expected):
    require(type(asset_id) is int and asset_id > 0, "Missing exact draft asset ID")
    data = download_api(f"/releases/assets/{asset_id}", "draft Release asset")
    require(sha(data) == expected, "Draft asset readback differs")


def verify_public(p):
    for i in range(3):
        try:
            actual = sha(public_bytes(p["archive_url"]))
        except ValueError:
            if i == 2:
                raise
            time.sleep(3 * (i+1))
            continue
        require(actual == p["archive_sha256"], "Public unauthenticated ZIP readback differs")
        return


def prepare(approved, directory):
    run = api_json(f"/actions/runs/{approved['workflow_run_id']}")
    art = api_json(f"/actions/artifacts/{approved['source_artifact_id']}")
    verify_source(approved, run, art, api_json(""))
    raw = download_api(f"/actions/artifacts/{approved['source_artifact_id']}/zip", "source artifact")
    c = approved["source_commit"]
    if approved["source_artifact_name"] == "frontier-web-replay-realm-clean-current":
        ref = api_json("/commits/"+c)
        require(ref.get("sha")==c and (ref.get("commit",{}).get("message","").splitlines() or [""])[0].endswith(" [realm-clean-current]"),
                "Realm candidate is not a deliberate exact current-main cut")
        verify_current_realm(raw, c, approved["source_artifact_sha256"])
    data,p = (curate_team if IS_TEAM else curate)(raw, c, approved["workflow_run_id"],
                    approved["source_artifact_id"], approved["source_artifact_sha256"])
    _,filename,_ = labels(c)
    directory.mkdir(exist_ok=False)
    pin_bytes = (json.dumps(p, indent=2)+"\n").encode()
    (directory/filename).write_bytes(data)
    (directory/"preview-release.DRAFT.json").write_bytes(pin_bytes)
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("archive_sha256="+sha(data), "pin_sha256="+sha(pin_bytes), sep="\n", file=out)
    print("Verified exact CI artifact and raw browser receipt; curated privately:", sha(data))


def publish(approved, directory, *, frozen_realm_validator=None):
    c = approved["source_commit"]
    tag,filename,name = labels(c)
    require(directory.is_dir() and not directory.is_symlink()
            and {x.name for x in directory.iterdir()} == {filename, "preview-release.DRAFT.json"},
            "Transmitted seed contains unexpected files")
    pin_bytes = load_bytes(directory/"preview-release.DRAFT.json", 12_000)
    require(sha(pin_bytes) == os.environ["VERIFIED_PIN_SHA256"], "Transmitted config checksum differs")
    p = json_unique(pin_bytes)
    if frozen_realm_validator is None:
        validate_pin(p)
        require((p.get("kind") == "team") if IS_TEAM else "kind" not in p, "Unexpected preview kind")
    else:
        require(p.get("kind") == "realm-frozen", "Unexpected standalone frozen Realm kind")
        frozen_realm_validator(p)
    for key in ("source_commit","workflow_run_id","source_artifact_id","source_artifact_sha256"):
        require(p[key] == approved[key], "Curated config binding changed")
    data = load_bytes(directory/filename, LIMIT_ZIP)
    require(sha(data) == os.environ["VERIFIED_ARCHIVE_SHA256"] == p["archive_sha256"],
            "Transmitted ZIP checksum differs")
    require((api_json("") or {}).get("visibility") == "public", "Destination is no longer public")
    existing_tag = tag_commit(tag)
    require(existing_tag in (None,c), "Conflicting tag; won't alter any existing ref")
    release = matching_release(tag)
    if release is None:
        require(existing_tag is None, "Existing unowned tag; no Release created")
        gh("release","create",tag,str(directory/filename),"--repo",REPO,"--title",name,
           "--target",c,"--notes",release_body(p),"--draft","--prerelease","--latest=false")
        release = matching_release(tag)
    verify_release(release,p,filename,name,data)
    if release["draft"] is True:
        verify_draft_bytes(release["assets"][0]["id"],p["archive_sha256"])
        require(tag_commit(tag) in (None,c), "Tag changed before publication")
        gh("release","edit",tag,"--repo",REPO,"--draft=false","--latest=false")
        release = matching_release(tag)
        verify_release(release,p,filename,name,data)
    require(release["draft"] is False and tag_commit(tag)==c, "No exact public commit tag")
    verify_public(p)
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as out:
        print("Public release readback SHA-256 verified. Optional Pages pin (not enabled):\n\n```json",
              pin_bytes.decode().rstrip(),"```",sep="\n",file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("phase", choices=("prepare","publish"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    verify_enablement()
    approved = load_approved()
    (prepare if args.phase == "prepare" else publish)(approved, args.directory)
