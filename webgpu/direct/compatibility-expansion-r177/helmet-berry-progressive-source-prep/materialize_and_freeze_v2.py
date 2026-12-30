#!/usr/bin/env python3
"""Optional R177 source preparation/freeze, unrun. Does not invoke Godot."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,tempfile
D=Path(__file__).resolve().parent
W=D.parent
R="e1dafeab182f33259557db2d19db6ff235c019e257400114c927271c26426e93"
ENGINE="4.6.3.stable.official.7d41c59c4"
RAW_ROOT={"art","ui","audio","fonts"}
RAW_EXT={".glb",".bin",".png",".jpg",".jpeg",".webp",".ogg",".wav",".ttf",".otf",".woff",".woff2"}
def require(ok,why):
    if not ok:raise ValueError("HOLD "+why)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
def read(p,h=None):
    if h is not None:require(sha(p)==h,"receipt/ledger pin "+str(p))
    return json.loads(p.read_text())
def scan(root):
    require(root.is_dir(),"project missing "+str(root))
    out={}
    for f in root.rglob("*"):
        require(not f.is_symlink(),"symlink not authorized "+str(f))
        if f.is_file():out[f.relative_to(root).as_posix()]=sha(f)
    return out
def split(full):
    return ({k:v for k,v in full.items() if not k.startswith(".godot/")},
            {k:v for k,v in full.items() if k.startswith(".godot/imported/")})
def raw_original(rel):
    p=Path(rel)
    # Only verified immutable binary source assets, not SVG/text, scripts,
    # UID/import sidecars, .godot/imported, mutable cache or configuration.
    return p.parts[0] in RAW_ROOT and p.suffix.lower() in RAW_EXT
def atomic_replace(dest,src,hs):
    fd,tmp=tempfile.mkstemp(prefix=".r177-source-",dir=dest.parent)
    try:
        with os.fdopen(fd,"wb") as out,src.open("rb") as inp:shutil.copyfileobj(inp,out)
        require(sha(Path(tmp))==hs,"atomic replacement byte pin "+str(dest))
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def main():
    require(len(sys.argv)==3 and sys.argv[1] in {"prepare","post-import"},
            "usage: materialize_and_freeze.py prepare|post-import <independent-candidate-root>")
    mode=sys.argv[1]
    r=read(D/"receipt.json",R)
    base=Path(r["base"]).resolve()
    dest=Path(sys.argv[2]).resolve()
    p=dest/"project"
    require(dest.is_relative_to(W) and dest!=W and dest!=base.parent and not dest.is_relative_to(base.parent) and not base.is_relative_to(dest),
            "new independent cloud scratch candidate root only")
    require(sha(base.parent/"source-receipt.json")==r["base_actual_source_receipt_sha256"],"base actual source receipt")
    require(sha(base.parent/"actual-import-receipt.json")==r["base_actual_import_receipt_sha256"],"base actual import receipt")
    old=read(base.parent/"actual-full-files.json",r["base_actual_full_files_sha256"])
    old_source=read(base.parent/"actual-source-files.json",r["base_actual_source_files_sha256"])
    old_import=read(base.parent/"actual-import-files.json",r["base_actual_import_files_sha256"])
    target_source=read(D/"expected-source-files.json",r["expected_source_files_sha256"])
    target_import=read(D/"expected-import-files.json",r["expected_import_files_sha256"])
    target_full=read(D/"expected-pre-import-full-files.json",r["expected_pre_import_full_files_sha256"])
    changes=r["changed_source"]
    raw={k:{"sha256":x["after"],"bytes":(D/"overlay"/k).stat().st_size} for k,x in changes.items() if x["before"] is None and raw_original(k)}
    require(len(raw)==5 and set(raw)=={"art/native-r170-helmet/Metal053A_2K-JPG_Color.jpg.bin","art/native-r170-helmet/Metal053A_2K-JPG_Metalness.jpg.bin","art/native-r170-helmet/Metal053A_2K-JPG_NormalGL.jpg.bin","art/native-r170-helmet/Metal053A_2K-JPG_Roughness.jpg.bin","art/native-r170-helmet/helmet-role-uv2-tangent.bin"},"exact five new original/derived geometry raw assets")
    require(len(changes)==14 and split(old)==(old_source,old_import) and split(target_full)==(target_source,target_import) and old_import==target_import and len(target_import)==788,
            "expected source/import/full closure")
    require(target_full==old|{k:x["after"] for k,x in changes.items()},"exact 14-path overlay closure")
    for k,x in changes.items():
        require(old.get(k)==x["before"] and sha(D/"overlay"/k)==x["after"],"source pin "+k)
    for k,x in raw.items():
        require(raw_original(k) and changes[k]["before"] is None and x["sha256"]==changes[k]["after"] and (D/"overlay"/k).stat().st_size==x["bytes"],"new original raw pin "+k)
    # Original frozen source and all cache/import bytes checked before any
    # project action. A stale source/cache snapshot is not silently rebased.
    require(scan(base)==old,"frozen original actual bytes differ")
    if mode=="prepare":
        require(not dest.exists() and dest.parent.is_dir(),"candidate exists or parent missing")
        require(base.stat().st_dev==dest.parent.stat().st_dev==D.stat().st_dev,"original raw hardlinks must remain on same filesystem")
        mutable_copy_bytes=sum((base/k).stat().st_size for k in old if not raw_original(k))
        additional_code_bytes=sum((D/"overlay"/k).stat().st_size for k in changes if k not in raw)
        require(shutil.disk_usage(dest.parent).free>mutable_copy_bytes+additional_code_bytes+64*1024*1024,
                "insufficient disk for independent imported/mutable/cache copies plus headroom")
        dest.mkdir()
        p.mkdir()
        linked_assets=[]
        independent_copies=[]
        for k,hs in old.items():
            src=base/k;t=p/k;t.parent.mkdir(parents=True,exist_ok=True)
            if raw_original(k):
                require(k not in changes,"cannot link a changed original source asset "+k)
                os.link(src,t)
                linked_assets.append({"path":k,"sha256":hs,"bytes":src.stat().st_size,"original_base":True})
            else:
                shutil.copy2(src,t)
                require(not os.path.samefile(src,t),"mutable or imported inode shared "+k)
                independent_copies.append({"path":k,"sha256":hs,"bytes":src.stat().st_size})
        # Independently copy all .godot/imported, including .md5 and .ctex.
        require(len([x for x in independent_copies if x["path"].startswith(".godot/imported/")])==788,
                "all original imported artifacts independently copied")
        for k,x in changes.items():
            f=D/"overlay"/k;t=p/k;t.parent.mkdir(parents=True,exist_ok=True)
            if k in raw:
                require(not t.exists(),"new immutable source unexpectedly exists "+k)
                os.link(f,t)
                linked_assets.append({"path":k,"sha256":x["after"],"bytes":f.stat().st_size,"original_base":False})
            else:atomic_replace(t,f,x["after"])
        current=scan(p)
        require(current==target_full and scan(base)==old,"target or original full closure changed")
        for k in old:
            if not raw_original(k):require(not os.path.samefile(base/k,p/k),"copy independence lost "+k)
        for x in linked_assets:
            k=x["path"];src=base/k if x["original_base"] else D/"overlay"/k
            require(os.path.samefile(src,p/k) and sha(p/k)==x["sha256"],"raw link bytes/identity "+k)
        dump(dest/"pre-import-full-files.json",current)
        dump(dest/"pre-import-source-files.json",split(current)[0])
        dump(dest/"pre-import-import-files.json",split(current)[1])
        require(sha(dest/"pre-import-full-files.json")==r["expected_pre_import_full_files_sha256"] and sha(dest/"pre-import-source-files.json")==r["expected_source_files_sha256"] and sha(dest/"pre-import-import-files.json")==r["expected_import_files_sha256"],"target expected ledger bytes")
        dump(dest/"immutable-raw-link-and-copy-receipt.json",{"schema":"vc-r177-immutable-raw-links-independent-copy/1","all_imports_independently_copied":True,"original_import_count":788,"linked_asset_count":len(linked_assets),"linked_asset_bytes":sum(x["bytes"] for x in linked_assets),"independent_copy_count":len(independent_copies),"independent_copy_bytes":sum(x["bytes"] for x in independent_copies),"linked_original_binary_assets":linked_assets,"independent_copies":independent_copies,"shared_mutable_inode_count":0,"warning":"Raw art inodes shared immutable; never alter them in place; atomically replace a target asset if a later distinct candidate changes it."})
        dump(dest/"source-receipt.json",{"schema":"vc-r177-integrated-product-private-source/1","candidate_overlay_receipt_sha256":R,"base_actual_import_receipt_sha256":r["base_actual_import_receipt_sha256"],"actual_pre_import_materialization":True,"actual_import":False,"actual_native":False,"actual_raster":False,"public":False,"source_count":len(target_source),"import_count":len(target_import),"full_count":len(target_full),"source_files_sha256":sha(dest/"pre-import-source-files.json"),"import_files_sha256":sha(dest/"pre-import-import-files.json"),"full_files_sha256":sha(dest/"pre-import-full-files.json"),"immutable_raw_links_independent_copies_sha256":sha(dest/"immutable-raw-link-and-copy-receipt.json"),"changed_source":changes})
        print("R177_SOURCE_MATERIALIZED "+sha(dest/"source-receipt.json"))
        return
    # No engine invocation here. Verify actual separately produced logs
    # and freeze result. Never manufacture successful import receipts.
    require(dest.is_dir() and p.is_dir(),"prepared candidate missing")
    sr=read(dest/"source-receipt.json")
    require(sr["candidate_overlay_receipt_sha256"]==R and sr["actual_pre_import_materialization"] is True and sr["actual_import"] is False,
            "wrong candidate source receipt")
    read(dest/"pre-import-full-files.json",r["expected_pre_import_full_files_sha256"])
    read(dest/"pre-import-source-files.json",r["expected_source_files_sha256"])
    read(dest/"pre-import-import-files.json",r["expected_import_files_sha256"])
    links=read(dest/"immutable-raw-link-and-copy-receipt.json",sr["immutable_raw_links_independent_copies_sha256"])
    log_path=dest/"actual-import.log";exit_path=dest/"actual-import.exit"
    log=log_path.read_text()
    require(exit_path.read_text().strip()=="0" and ("Godot Engine v"+ENGINE) in log and not re.search(r"(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):",log),
            "actual clean Godot4.6.3 import not established")
    final=scan(p);ns,ni=split(final)
    require(all(ns.get(k)==h for k,h in target_source.items()) and ni==target_import,"original source or imported artifact changed")
    side={k:v for k,v in ns.items() if k not in target_source}
    allowed=set(r["allowed_new_uid_after_actual_import"])
    require(len(allowed)==3 and set(side)==allowed,"actual new source UID sidecar not exact three: "+str(sorted(side)))
    for k in side:require(re.fullmatch(r"uid://[a-z0-9]+\s*", (p/k).read_text()) is not None,"unexpected new UID bytes "+k)
    for k in old:
        if not raw_original(k) and (p/k).exists():require(not os.path.samefile(base/k,p/k),"shared mutable inode after import "+k)
    for x in links["linked_original_binary_assets"]:
        k=x["path"];src=base/k if x["original_base"] else D/"overlay"/k
        require(os.path.samefile(src,p/k) and sha(p/k)==x["sha256"],"original linked raw asset changed "+k)
    require(scan(base)==old,"frozen source changed during import")
    require(len(ns)==2553 and len(ni)==788,"actual post-import counts")
    dump(dest/"actual-full-files.json",final)
    dump(dest/"actual-source-files.json",ns)
    dump(dest/"actual-import-files.json",ni)
    changed_imports={k:{"before":target_import.get(k),"after":ni.get(k)} for k in set(target_import)|set(ni) if target_import.get(k)!=ni.get(k)}
    require(not changed_imports and sha(dest/"actual-import-files.json")==r["expected_import_files_sha256"],"original 788 imported bytes")
    dump(dest/"actual-import-receipt.json",{"schema":"vc-r177-integrated-product-actual-import/1","source_receipt_sha256":sha(dest/"source-receipt.json"),"candidate_overlay_receipt_sha256":R,"actual_import_exit":0,"godot_version":ENGINE,"actual_import_log_sha256":sha(log_path),"actual_import_exit_sha256":sha(exit_path),"source_count":len(ns),"import_count":len(ni),"full_count":len(final),"source_files_sha256":sha(dest/"actual-source-files.json"),"import_files_sha256":sha(dest/"actual-import-files.json"),"full_files_sha256":sha(dest/"actual-full-files.json"),"new_source_sidecars":side,"changed_imports":changed_imports,"shared_mutable_inode_count":0,"actual_native":False,"actual_raster":False,"public":False})
    print("R177_ACTUAL_IMPORT_FROZEN "+sha(dest/"actual-import-receipt.json"))
if __name__=="__main__":main()
