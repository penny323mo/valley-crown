#!/usr/bin/env python3
"""Unrun optional R153 isolated source preparation. No Godot/import/export/Git."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, tempfile
D=Path(__file__).resolve().parent
W=D.parent
RECEIPT="faec2347c67b8a5b517ce36b0dd7c33297b5722438c4c0e8c8bbac6703252f8b"
RAW_EXT={".glb",".gltf",".bin",".png",".jpg",".jpeg",".webp",".svg",".ogg",".wav",".ttf",".otf",".woff",".woff2"}
RAW_ROOT={"art","ui","audio","fonts"}
def check(ok,message):
    if not ok:raise ValueError(message)
def sha(path):
    with path.open("rb") as file:return hashlib.file_digest(file,"sha256").hexdigest()
def read(path):return json.loads(path.read_text())
def scan(root):
    out={}
    for f in root.rglob("*"):
        check(not f.is_symlink(),f"symlink not allowed: {f}")
        if f.is_file():out[f.relative_to(root).as_posix()]=sha(f)
    return out
def frozen_read(path,expected):
    check(sha(path)==expected,f"frozen ledger hash: {path}")
    return read(path)
def original_asset_link_allowed(rel):
    p=Path(rel)
    # Only original unchanged raw source art/media, already verified via
    # full frozen ledger. Never link .gd, .uid, .import, .godot or cache files.
    return p.parts[0] in RAW_ROOT and p.suffix.lower() in RAW_EXT
def atomic_overlay(target,rel,src,expected):
    t=target/rel
    # Atomic replacement rather than writing through any shared inode.
    fd,tmp=tempfile.mkstemp(prefix=".r153-overlay-",dir=t.parent)
    try:
        with os.fdopen(fd,"wb") as out,src.open("rb") as inp:shutil.copyfileobj(inp,out)
        check(sha(Path(tmp))==expected,f"overlay bytes: {rel}")
        os.replace(tmp,t)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("mode",choices=["materialize","apply-existing"])
    arg.add_argument("destination",type=Path,help="new independent project directory under cloud scratch")
    a=arg.parse_args()
    r=frozen_read(D/"receipt.json",RECEIPT)
    base=Path(r["base"]).resolve()
    dest=a.destination.resolve()
    check(dest.is_relative_to(W) and dest!=W and dest!=base and not dest.is_relative_to(base) and not base.is_relative_to(dest),"independent scratch target only")
    check(sha(base.parent/"source-receipt.json")==r["base_actual_source_receipt_sha256"],"base source receipt")
    check(sha(base.parent/"actual-import-receipt.json")==r["base_actual_import_receipt_sha256"],"base actual import receipt")
    old=frozen_read(base.parent/"actual-full-files.json",r["base_full_files_sha256"])
    old_source=frozen_read(base.parent/"actual-source-files.json",r["base_source_files_sha256"])
    old_import=frozen_read(base.parent/"actual-import-files.json",r["base_import_files_sha256"])
    source=frozen_read(D/"expected-source-files.json",r["expected_source_files_sha256"])
    imported=frozen_read(D/"expected-import-files.json",r["expected_import_files_sha256"])
    full=frozen_read(D/"expected-pre-import-full-files.json",r["expected_pre_import_full_files_sha256"])
    changes=r["changed_source"]
    check(old_source=={k:v for k,v in old.items() if not k.startswith(".godot/")} and old_import=={k:v for k,v in old.items() if k.startswith(".godot/imported/")}==imported,"base and unchanged imports")
    check(full==old|{k:x["after"] for k,x in changes.items()} and source=={k:v for k,v in full.items() if not k.startswith(".godot/")},"expected exact closure")
    for rel,x in changes.items():
        check(old.get(rel)==x["before"] and sha(D/"overlay"/rel)==x["after"],f"change pin: {rel}")
    # Verify actual original bytes BEFORE any creation. Stale mutable cache
    # means HOLD; caller can form a separately pinned base, not fake ledger.
    check(scan(base)==old,"base actual file inventory differs")
    if a.mode=="materialize":
        check(not dest.exists(),"destination exists; never overwrite")
        check(dest.parent.is_dir(),"destination parent must exist")
        check(base.stat().st_dev==dest.parent.stat().st_dev,"hardlinks must stay on same filesystem")
        copied_bytes=sum((base/k).stat().st_size for k in old if not original_asset_link_allowed(k))
        check(shutil.disk_usage(dest.parent).free>copied_bytes+32*1024*1024,"insufficient free disk for independent mutable/import/cache copies")
        dest.mkdir()
        for rel in old:
            src=base/rel;t=dest/rel;t.parent.mkdir(parents=True,exist_ok=True)
            if original_asset_link_allowed(rel):os.link(src,t)
            else:shutil.copy2(src,t)
    else:
        check(dest.is_dir(),"independent existing clone required")
        check(scan(dest)==old,"existing target not exact frozen base")
        for rel in old:
            if not original_asset_link_allowed(rel):
                check(not os.path.samefile(base/rel,dest/rel),f"mutable/cache/import source inode shared: {rel}")
    for rel,x in changes.items():atomic_overlay(dest,rel,D/"overlay"/rel,x["after"])
    check(scan(dest)==full,"target exact expected full closure")
    check(scan(base)==old,"base changed unexpectedly")
    print(json.dumps({"schema":"vc-r153-source-materialization/1","target":str(dest),"candidate_receipt_sha256":RECEIPT,"exact_target_preimport_full_sha256":r["expected_pre_import_full_files_sha256"],"exact_target_preimport_source_sha256":r["expected_source_files_sha256"],"actual_import":False,"actual_runtime":False,"original_raw_asset_links_only":True,"warning":"Original art/media are shared immutable by convention. Never modify their inodes; replace a file atomically in a new candidate before any art edits."},sort_keys=True))
if __name__=="__main__":main()
