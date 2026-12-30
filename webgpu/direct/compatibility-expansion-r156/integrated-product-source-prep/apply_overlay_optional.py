#!/usr/bin/env python3
"""Unrun R156 source overlay only; no project creation, engine, export, Git."""
import hashlib,json,os,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
R="f63f8c79df290c1b1ff1fde886415b3726e32f3aa22960b1305dca7daf677964"
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def require(ok,reason):
 if not ok:raise ValueError(reason)
def scan(p):
 out={}
 for f in p.rglob("*"):
  require(not f.is_symlink(),str(f)+" symlink")
  if f.is_file():out[f.relative_to(p).as_posix()]=sha(f)
 return out
def read(p,h):
 require(sha(p)==h,"ledger pin "+str(p))
 return json.loads(p.read_text())
def main():
 require(len(sys.argv)==2,"provide existing independent EXACT base clone, not new path")
 r=read(D/"receipt.json",R)
 b=Path(r["base"]).resolve()
 p=Path(sys.argv[1]).resolve()
 require(p.is_dir() and p.is_relative_to(D.parent) and p!=b and not p.is_relative_to(b) and not b.is_relative_to(p),"independent scratch project only")
 old=read(b.parent/"actual-full-files.json",r["base_full_files_sha256"])
 expected=read(D/"expected-pre-import-full-files.json",r["expected_pre_import_full_files_sha256"])
 require(scan(b)==old and scan(p)==old,"exact base/target prior full closure")
 changes=r["changed_source"]
 require(expected==old|{k:x["after"] for k,x in changes.items()},"additive expected closure")
 raw={x["path"]:x["sha256"] for x in r["new_raw_assets"]}
 for k,x in changes.items():
  require(old.get(k)==x["before"] and sha(D/"overlay"/k)==x["after"],"source pin "+k)
 # Only the three exact immutable original raw source bytes may share an
 # inode with the overlay. Every script/preset/text gets an atomic new file.
 for k,x in changes.items():
  f=D/"overlay"/k;t=p/k;t.parent.mkdir(parents=True,exist_ok=True)
  if k in raw:
   require(x["before"] is None and raw[k]==x["after"] and not t.exists(),"immutable new raw link pin "+k)
   os.link(f,t)
  else:
   fd,tmp=tempfile.mkstemp(prefix=".r156-",dir=t.parent)
   try:
    with os.fdopen(fd,"wb") as out:out.write(f.read_bytes())
    require(sha(Path(tmp))==x["after"],"replacement bytes "+k)
    os.replace(tmp,t)
   finally:
    if os.path.exists(tmp):os.unlink(tmp)
 require(scan(p)==expected and scan(b)==old,"exact target/base closure after overlay")
 print(json.dumps({"schema":"vc-r156-actual-source-overlay-application/1","source_only":True,"receipt_sha256":R,"target":str(p),"full_count":len(expected),"actual_import":False,"actual_runtime":False},sort_keys=True))
if __name__=="__main__":main()
