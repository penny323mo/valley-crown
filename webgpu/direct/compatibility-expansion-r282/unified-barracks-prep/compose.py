from pathlib import Path
import hashlib,json,difflib,tempfile,subprocess,shutil
base=Path("vc-r276-integrated-private-source")
out=Path("vc-r282-unified-barracks-prep")
source=base/"project"
patches=[Path("vc-r280-paid-barracks-original-masonry-prep"),Path("vc-r280b-barracks-silhouette-prep")]
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(p.read_bytes())
def write_json(path,obj):path.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
ledger=json.loads((base/"actual-source-files.json").read_text())
full=json.loads((base/"actual-full-files.json").read_text())
imports=json.loads((base/"actual-import-files.json").read_text())
originals=ledger.copy(); original_full=full.copy()
changed={}
new_files={}
content=""
for folder in patches:
 for path,pin in json.loads((folder/"manifest.json").read_text()).items():
  assert path not in changed
  old=source/path; new=folder/"project"/path
  assert fsha(old)==pin["base_sha256"]==ledger[path]==full[path]
  assert fsha(new)==pin["candidate_sha256"]
  changed[path]=pin;ledger[path]=fsha(new);full[path]=fsha(new)
  new_files[path]=new
  content+="".join(difflib.unified_diff(old.read_text().splitlines(True),new.read_text().splitlines(True),fromfile="a/"+path,tofile="b/"+path))
# New attribution note only, no previous notices changed.
credit="art/R280b-BARRACKS-SILHOUETTE-CREDITS.md"
assert credit not in ledger and not (source/credit).exists()
new=patches[1]/"R280b-CREDITS.md";new_files[credit]=new
changed[credit]={"base_sha256":None,"candidate_sha256":fsha(new)}
ledger[credit]=full[credit]=fsha(new)
content+="".join(difflib.unified_diff([],new.read_text().splitlines(True),fromfile="/dev/null",tofile="b/"+credit))
patch=out/"R282.patch";patch.write_text(content)
def check_all(path_map,root):
 for path,d in path_map.items():
  if d is None: assert not (root/path).exists(),path
  else: assert fsha(root/path)==d,path
base_paths={p:d["base_sha256"] for p,d in changed.items()}
candidate_paths={p:d["candidate_sha256"] for p,d in changed.items()}
# Only four explicitly changed files copied to tiny temp patch-check workspace.
with tempfile.TemporaryDirectory(prefix="vc-r282-patch-check-") as temp:
 t=Path(temp)
 for p in base_paths:
  if base_paths[p] is None:continue
  (t/p).parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(source/p,t/p)
 (t/"art").mkdir(exist_ok=True)
 check_all(base_paths,t)
 for flags,expected in [([],candidate_paths),(["-R"],base_paths)]:
  r=subprocess.run(["patch","-p1","--batch",*flags],input=content.encode(),cwd=t,capture_output=True)
  assert r.returncode==0,(r.stdout,r.stderr)
  check_all(expected,t)
# verify exact resident baseline again; original ledger unchanged.
check_all(base_paths,source)
assert len(ledger)==len(originals)+1 and len(full)==len(original_full)+1
assert set(changed)=={p for p in ledger if ledger[p]!=originals.get(p)}
write_json(out/"candidate-source-files.json",ledger)
write_json(out/"candidate-full-files.json",full)
write_json(out/"manifest.json",changed)
receipt={"schema":"vc-r282-source-only-composition/1","base_actual_import_receipt_sha256":fsha(base/"actual-import-receipt.json"),"base_actual_source_ledger_sha256":fsha(base/"actual-source-files.json"),"base_actual_full_ledger_sha256":fsha(base/"actual-full-files.json"),"unchanged_import_entries":len(imports),"base_source_entries":len(originals),"candidate_source_entries":len(ledger),"base_full_entries":len(original_full),"candidate_full_entries":len(full),"changed_existing_paths":3,"added_notice_path":credit,"candidate_source_ledger_sha256":fsha(out/"candidate-source-files.json"),"candidate_full_ledger_sha256":fsha(out/"candidate-full-files.json"),"source_patch_sha256":fsha(patch),"forward_inverse_exact_changed_path_bytes":True,"resident_changed_base_paths_rechecked":True,"source_only":True,"actual_candidate_import":False,"actual_runtime":False,"actual_raster":False,"candidate_no_clone_export_push":True,"optional_independent_flags":["--r280-native-paid-barracks-masonry-private","--r280b-native-barracks-silhouette-private"],"masonry_additional_flags":["--r126-native-quality-private","--r263-original-fort-masonry-private"],"modified":changed}
write_json(out/"receipt.json",receipt)
print(json.dumps(receipt,indent=2))
