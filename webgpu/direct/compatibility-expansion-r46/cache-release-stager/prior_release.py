"""Fail-closed prior Pages receipt and route closure (local candidate only)."""
import hashlib, json, re
from pathlib import Path,PurePosixPath
ROOT="https://penny323mo.github.io/valley-crown/"
HEX64=re.compile(r"[0-9a-f]{64}")
HEX40=re.compile(r"[0-9a-f]{40}")
ENTRY=re.compile(r"play/compatibility-expansion-r[1-9][0-9]*\.html")
BUILD=re.compile(r"builds/vc-[0-9a-f]+/index\.html")
HOST=re.compile(r"play/vc-compatibility-(r[1-9][0-9]*)-host\.js")
LAUNCH=re.compile(r"play/vc-compat-expansion-(r[1-9][0-9]*)-launch\.js")
MUTABLE={"index.html","play/index.html","play/credits.html","latest.json"}
REQUIRED={"index.html","play/index.html","manifest.webmanifest","apple-touch-icon.png","favicon.png"}

def ck(q,m):
    if not q: raise ValueError(m)
def digest(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def canonical(q):return (json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def is_path(n):
    return (isinstance(n,str) and bool(n) and not n.startswith("/")
            and not any(c in n for c in ("\\","?","#",":","%","\0"))
            and PurePosixPath(n).as_posix()==n
            and all(c not in (".","..","") for c in n.split("/")))
def valid_row(row):
    return (isinstance(row,dict) and set(row)=={"bytes","sha256"}
            and type(row["bytes"]) is int and row["bytes"]>=0
            and isinstance(row["sha256"],str) and HEX64.fullmatch(row["sha256"]) is not None)

def verify_prior_receipt(prior, prior_live_receipt_sha256=None):
    """Pin *independently obtained* actual Pages receipt, not just a local stage.
    The caller must obtain the pin separately from the live host. This function
    verifies byte identity and receipt structure; it cannot prove live origin.
    """
    ck(isinstance(prior_live_receipt_sha256,str) and HEX64.fullmatch(prior_live_receipt_sha256),
        "previous actual Pages receipt requires separate live receipt SHA")
    ck(isinstance(prior,dict) and hashlib.sha256(canonical(prior)).hexdigest()==prior_live_receipt_sha256,
        "previous actual Pages receipt does not match separate live receipt SHA")
    schema=prior.get("schema")
    legacy=(schema in ("valley-crown-r15-pages-playtest-stage/1","valley-crown-pages-playtest-stage/2")
            and prior.get("public_access") is True)
    current=(schema=="valley-crown-pages-playtest-stage/3"
             and prior.get("target_public_access") is True and prior.get("public_access") is None
             and prior.get("live_access_verified") is False and prior.get("staging_only") is True)
    ck(prior.get("host")==ROOT and (legacy or current),"previous actual Pages receipt schema/host mismatch")
    ck(prior.get("commercial_release") is False and prior.get("save_namespace")=="vc-three-v1",
       "previous actual Pages receipt scope/namespace mismatch")
    ck(isinstance(prior.get("source_commit"),str) and HEX40.fullmatch(prior["source_commit"])
       and isinstance(prior.get("source_manifest_sha256"),str) and HEX64.fullmatch(prior["source_manifest_sha256"]),
       "previous actual Pages receipt source identity mismatch")
    rows=prior.get("staged_files")
    ck(isinstance(rows,dict) and all(is_path(n) and valid_row(r) for n,r in rows.items()),
       "previous actual Pages receipt unsafe or malformed row")
    ck("release-receipt.json" not in rows and REQUIRED.issubset(rows),
       "previous actual Pages receipt does not enumerate required root files")
    ck(type(prior.get("staged_file_count_excluding_receipt")) is int
       and prior["staged_file_count_excluding_receipt"]==len(rows)
       and type(prior.get("staged_payload_bytes_excluding_receipt")) is int
       and prior["staged_payload_bytes_excluding_receipt"]==sum(r["bytes"] for r in rows.values()),
       "previous actual Pages receipt aggregate mismatch")
    uri=prior.get("entry")
    ck(isinstance(uri,str) and uri.startswith(ROOT) and ENTRY.fullmatch(uri[len(ROOT):])
       and uri[len(ROOT):] in rows,"previous actual Pages receipt entry mismatch")
    if current:
        ptr=prior.get("latest_pointer")
        ck(isinstance(ptr,dict) and ptr.get("entry")==uri[len(ROOT):]
           and ptr.get("source_manifest_sha256")==prior["source_manifest_sha256"]
           and ptr.get("entry_sha256")==rows[uri[len(ROOT):]]["sha256"],
           "previous actual Pages receipt pointer mismatch")
    return rows

def restore_prior_dependencies(package, candidate_files, game, prior_rows, patch_host):
    """Restore only skipped historical launch/host URLs from exact source rows.
    Prior host may be publicly adapted, so reconstruct same exact host patch and
    pin resulting bytes to old receipt. Never fetch or invent missing bytes."""
    package=Path(package);game=Path(game);kept={}
    for full, expected in sorted(prior_rows.items()):
        host=HOST.fullmatch(full);launch=LAUNCH.fullmatch(full)
        if not host and not launch:continue
        name=full.removeprefix("play/")
        src=package/name;dst=game/name
        ck(src.is_file() and not src.is_symlink() and name in candidate_files,
           "missing historical dependency source: "+full)
        data=src.read_bytes()
        ck(digest(data)==candidate_files[name],"historical dependency source bytes mismatch: "+full)
        if digest(data)!=expected:
            ck(host is not None,"historical launch not byte-identical: "+full)
            data=patch_host(data.decode("utf-8"),host.group(1)).encode("utf-8")
        ck(digest(data)==expected,"historical dependency cannot reconstruct exact old public bytes: "+full)
        if dst.exists():
            ck(dst.is_file() and not dst.is_symlink() and digest(dst.read_bytes())==expected,
               "historical dependency destination collision: "+full)
        else:
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(data)
        kept[full]=expected
    return kept

def require_prior_closure(prior_rows, staged_rows, aliases):
    """Every historical receipt path remains. Mutable shell aliases are
    explicitly scoped; manifest/icon/runtime/native/assets are immutable."""
    ck(isinstance(aliases,list) and len(set(aliases))==len(aliases),"invalid historical aliases")
    ck(all(n in prior_rows and (ENTRY.fullmatch(n) or BUILD.fullmatch(n)) for n in aliases),
       "unknown historical alias")
    mutable=MUTABLE.union(aliases)
    missing=sorted(set(prior_rows)-set(staged_rows))
    ck(not missing,"historical URL missing: "+", ".join(missing[:10]))
    changed=sorted(n for n,old in prior_rows.items() if n not in mutable and staged_rows[n]!=old)
    ck(not changed,"historical immutable URL changed: "+", ".join(changed[:10]))
    return {"prior_path_count":len(prior_rows),
            "immutable_prior_count":len(set(prior_rows)-mutable),
            "mutable_prior_paths":sorted(set(prior_rows)&mutable),
            "missing_prior_paths":missing,"changed_immutable_prior_paths":changed}
