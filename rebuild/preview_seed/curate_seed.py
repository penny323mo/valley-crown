"""Offline curated seed and a DRAFT optional pin from independently pinned CI bytes."""
import argparse
import io
import json
from pathlib import Path
import stat
import zipfile
from preview import (LIMIT_UNPACK, LIMIT_ZIP, FILES, RECEIPT, COMMIT, SHA, json_unique,
                     release_url, require, sha, validate_pin, verify_index, verify_smoke)

def curate(raw, commit, run_id, artifact_id, digest):
    require(COMMIT.fullmatch(commit) and SHA.fullmatch(digest) and len(raw)<=LIMIT_ZIP and sha(raw)==digest,
            "Exact connector-attested CI ZIP mismatch")
    expected = {"production/"+n for n in FILES} | {RECEIPT}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        selected = [x for x in z.infolist() if x.filename.startswith("production/") or x.filename==RECEIPT]
        require(len(selected)==len(expected) and {i.filename for i in selected}==expected,
                "Source production subtree or receipt violates allowlist")
        require(sum(i.file_size for i in selected)<=LIMIT_UNPACK, "Source production subtree too large")
        for i in selected:
            mode=stat.S_IFMT(i.external_attr >> 16)
            require(mode in (0,stat.S_IFREG) and i.orig_filename==i.filename and not i.is_dir()
                    and not (i.flag_bits & 1), "Source production files must be regular")
        files={i.filename:z.read(i) for i in selected}
    receipt=files[RECEIPT]
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as z:
        for n,v in sorted(files.items()):
            i=zipfile.ZipInfo(n)
            i.compress_type=zipfile.ZIP_STORED
            i.external_attr=0o100644<<16
            z.writestr(i,v)
    archive=stream.getvalue()
    config={"source_commit":commit,"workflow_run_id":run_id,"source_artifact_id":artifact_id,
            "source_artifact_sha256":digest,"archive_url":release_url(commit),"archive_sha256":sha(archive),
            "smoke_sha256":sha(receipt),"files_sha256":{n:sha(files["production/"+n]) for n in sorted(FILES)}}
    validate_pin(config)
    smoke=verify_smoke(receipt,config)
    require(all(len(files["production/"+n])==f["bytes"] for n,f in smoke["productionFiles"].items()),
            "Raw receipt byte counts do not match archive")
    verify_index(files["production/index.html"])
    return archive,config

if __name__=="__main__":
    a=argparse.ArgumentParser(__doc__)
    a.add_argument("--input",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True)
    for k in ("commit","digest"):
        a.add_argument("--"+k,required=True)
    for k in ("run-id","artifact-id"):
        a.add_argument("--"+k,type=int,required=True)
    x=a.parse_args()
    require(x.input.is_file() and not x.input.is_symlink() and x.input.stat().st_size<=LIMIT_ZIP,
            "Required regular source ZIP")
    data,pin=curate(x.input.read_bytes(),x.commit,x.run_id,x.artifact_id,x.digest)
    x.out.mkdir(exist_ok=False)
    (x.out/f"frontier-preview-{x.commit}.zip").write_bytes(data)
    (x.out/"preview-release.DRAFT.json").write_text(json.dumps(pin,indent=2)+"\n")
    print(json.dumps({"result":"CURATED_UNPUBLISHED","zip_bytes":len(data),"pins":pin}))
