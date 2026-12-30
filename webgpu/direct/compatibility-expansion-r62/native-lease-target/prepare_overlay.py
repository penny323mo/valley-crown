#!/usr/bin/env python3
"""Read-only audit by default. Explicit materialization is future operator's
choice. No Godot, subprocess, export, browser, network, push or deployment."""
from pathlib import Path
import argparse, hashlib, json, shutil, stat, sys
HERE=Path(__file__).resolve().parent
BASE_DIR=Path("/tmp/vc-r56-post-export-native")
BASE=BASE_DIR/"project"
LEASE=Path("/tmp/vc-r61-prep/native-presentation-lease/native")
POST_SOURCE=(1880,"1ab67c2b29ff0a9b4ee2e5e01871b415d040e0b94c9c1cb37d580b80da4a5a79")
POST_IMPORTS=(458,"3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e")
PACK="aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41"
PINS={
 "candidate-admission-receipt.json":"d9206d8513ab794d146a710cf7a274cea893d864afb6c7c8aed533d017eda106",
 "actual-post-export-native-route-proof.json":"dd061034f891ea5ab8220a6593234d644025feec0fdd4342fb2d03655e677a3a",
 "post-export-byte-audit.json":"19b81050a2e2d03f5da6a90e5f4c82eedd468a8be228272c0a8e5c5ffd0bfd6d",
 "project/project.godot":"ce91a45a402f4efd007c9c52d4344e4f10530063df312beb478acf23c5c8cb87",
 "project/export_presets.cfg":"2d57477434497e5c945f0528b2f709284a70a06e7d0e4b2e12335719214766e6",
 "project/.godot/global_script_class_cache.cfg":"f61aa7ad3097022d6a9d110ca3f73fa7bb348ec2cf9a6e7c9523574dc75f5a16",
 "project/.godot/uid_cache.bin":"4fe9bdf69b43da2f0a7988f549b32f9f8f6d9db4c4a597660da56a54b93ee538",
 "project/frontier_r50_timber_reserved_contacts_candidate.gd":"283786c20696e735df6ca15d0574ba99d0855b2d484f7294677b269e2f16b848",
 "project/frontier_r49_timber_native_traffic_candidate.gd":"5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50",
 "project/frontier_r51_spacing_view.gd":"c0f7da101e0eed4b0b6d13c7b1767ebbde207977a0f2dcdcbcc345695ddbf78a",
}
OVERLAY={
 "frontier_r51_spacing_view.gd":(LEASE/"frontier_r51_spacing_view.gd","0ae8fedb3d3b83ce3018b7f517982315f0ab396c3e3b3ed2cdcdc8d4c999ff4f"),
 "frontier_r61_native_presentation_bridge.gd":(LEASE/"frontier_r61_native_presentation_bridge.gd","0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa"),
 "proof_r62_native_lease.gd":(HERE/"proof_r62_native_lease.gd","d4d3275d94924ce0d795f0e3b06ff81bb0cd65fa58920a996c97d78feaa61e05"),
}
def need(ok,why):
 if not ok: raise ValueError(why)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
def pin(p,d):need(p.is_file() and not p.is_symlink() and sha(p)==d,f"exact pin: {p}")
def rows(root,imported=False):
 # Same canonical closure algorithm as genuine R56 admission.
 out={}
 for p in root.rglob("*"):
  need(not p.is_symlink(),f"unexpected symlink: {p}")
  if not p.is_file():continue
  rel=p.relative_to(root)
  if imported:
   if rel.parts[:2]!=(".godot","imported"):continue
  elif any(x.startswith(".") for x in rel.parts):continue
  out[str(rel)]=sha(p)
 return out
def manifest(d):
 return len(d),bsha("".join(f"{k}\0{v}\n" for k,v in sorted(d.items())).encode())
def exact_audit():
 for n,h in PINS.items():pin(BASE_DIR/n,h)
 receipt=json.loads((BASE_DIR/"candidate-admission-receipt.json").read_text())
 route=json.loads((BASE_DIR/"actual-post-export-native-route-proof.json").read_text())
 need(receipt["pass"] is True and route["pass"] is True and receipt["pack_sha256"]==PACK and route["actual_pack_sha256"]==PACK and route["native_run"] is True and route["new_export"] is False,"exact prior actual R56 native proof")
 source,imports=rows(BASE),rows(BASE,True)
 need(manifest(source)==POST_SOURCE and manifest(imports)==POST_IMPORTS,"actual post-export source/import closure")
 for n,(p,h) in OVERLAY.items():pin(p,h)
 config=(BASE/"export_presets.cfg").read_bytes()
 marker=b"proof_r55_spacing_three_native.gd.uid\""
 need(config.count(marker)==1,"exact export exclusion insertion")
 new_config=config.replace(marker,b"proof_r55_spacing_three_native.gd.uid,proof_r62_native_lease.gd,proof_r62_native_lease.gd.uid\"")
 expected={**source,**{n:h for n,(_,h) in OVERLAY.items()},"export_presets.cfg":bsha(new_config)}
 need(set(expected)-set(source)=={"frontier_r61_native_presentation_bridge.gd","proof_r62_native_lease.gd"},"exact new files only")
 return source,imports,expected,new_config
def materialize(target,source,imports,expected,new_config):
 target=target.absolute()
 need(not target.exists() and not target.is_symlink() and not target.parent.is_symlink(),"new absent target only")
 need(not target.resolve().is_relative_to(BASE_DIR.resolve()) and not BASE_DIR.resolve().is_relative_to(target.resolve()),"target isolated from prior R56 tree")
 need(target.parent.is_dir(),"target parent must exist")
 # copy2 makes independent file inodes, never hardlinks. Reserve enough
 # for this copy plus 160 MiB future import/export; do not duplicate now.
 total=sum(p.stat().st_size for p in BASE.rglob("*") if p.is_file())
 need(shutil.disk_usage(target.parent).free>=total+160*1024**2,"insufficient disk for independent copy + future reserve")
 target.mkdir()
 project=target/"project"
 shutil.copytree(BASE,project,copy_function=shutil.copy2,symlinks=False)
 for p in BASE.rglob("*"):
  if p.is_file():
   q=project/p.relative_to(BASE)
   ps,qs=p.stat(),q.stat()
   need((ps.st_dev,ps.st_ino)!=(qs.st_dev,qs.st_ino) and qs.st_nlink==1,f"independent inode: {q}")
 need(rows(project)==source and rows(project,True)==imports,"exact base copy before overlay")
 for n,(p,h) in OVERLAY.items():shutil.copy2(p,project/n);pin(project/n,h)
 (project/"export_presets.cfg").write_bytes(new_config)
 need(rows(project)==expected and rows(project,True)==imports,"exact overlay result, existing imports unchanged")
 need(rows(BASE)==source and rows(BASE,True)==imports,"base unchanged")
 result={"schema":"vc-r62-isolated-native-lease-target/1","source_only":True,"prior_pack_not_new_pack":PACK,"source_manifest":manifest(expected),"unchanged_import_manifest":manifest(imports),"actual_new_export":False,"native_run":False,"gpu":False,"project":str(project)}
 with (target/"target-receipt.json").open("x") as f:json.dump(result,f,indent=2);f.write("\n")
 return result
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--materialize",type=Path,help="future explicit absent isolated target path; otherwise read-only audit")
 a=p.parse_args()
 source,imports,expected,new_config=exact_audit()
 result={"schema":"vc-r62-native-lease-overlay-recipe/1","audit_pass":True,"base_source_manifest":manifest(source),"base_import_manifest":manifest(imports),"expected_overlay_preimport_source_manifest":manifest(expected),"changed_files":{n:h for n,h in expected.items() if source.get(n)!=h},"materialized":False,"native_run":False,"gpu":False,"export":False}
 if a.materialize is not None:result=materialize(a.materialize,source,imports,expected,new_config)
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":
 try:main()
 except Exception as e:sys.exit(str(e))
