from pathlib import Path
import hashlib,json,struct,subprocess,tempfile,shutil
import zstandard as zstd
from PIL import Image
B=Path('vc-r287-integrated-private-source');P=B/'project';O=Path('vc-r293-six-authored-woodland-prep')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
F=P/'art/native-r96-forest'
pins=[
('beech-leaf-rgba8-full-mips.bin','e3fbf3b5880c1029de3518ad7d412f3a8ee096f7b1f1d3f0462eebcb936278d4','293363f686fec3b36a948723cd9dbede098cfd79f3582c1fbfc15bd58e6cec66',2048,2048,11),
('beech-bark-high-source-mips.bin','f2ac7d7c8bf88037e5fc9d4a83cba48cba9a13abb52a854d7b3e00b5af9e90f6','54d6ffabadfff82bc6bb0dc4834b07f9ac5931b2ddc5ab2e305bd75eee6e799a',1024,2048,11),
('beech-bark-normal-original-mips.bin','11963f45e633f98dbbe413ef0e8c5ccf61d76bb32b96a7e4105fb6c82c8b723c','4a9dfa92db0cfeb1b60b3f7a923a27384e0cfd0e740b1b57da66b6238baff8ac',512,1024,10)]
assets=[]
for fn,ch,rawsha,w,h_,mips in pins:
 p=F/fn;assert sha(p)==ch
 widths=[(max(1,w>>i),max(1,h_>>i)) for i in range(mips+1)]
 raw=zstd.ZstdDecompressor().decompress(p.read_bytes(),max_output_size=sum(x*y*4 for x,y in widths))
 assert h(raw)==rawsha and len(raw)==sum(x*y*4 for x,y in widths)
 im=Image.frombytes('RGBA',(w,h_),raw[:w*h_*4]);assert im.size==(w,h_)
 rec={"path":str(p.relative_to(P)),"asset_sha256":ch,"actual_decoded_raw_sha256":rawsha,"actual_dimensions":[w,h_],"mip_levels_including_top":len(widths),"actual_raw_full_mips_bytes":len(raw),"actual_mip_chain_dimensions":widths}
 if fn.startswith("beech-leaf"):
  out=bytearray(raw)
  for i,a,b in [[22369511,89,92],[22369435,83,92],[22369571,81,92],[22369539,61,92]]:
   assert out[i]==a and i%4==3 and i>=w*h_*4;out[i]=b
  assert h(out)=="4045c0d2f2643c57520f412a2826bfe38a2a0fca28b054f6ffcb0ad4178b35e6" and out[:w*h_*4]==raw[:w*h_*4]
  rec.update({"alpha_bytes_adjusted_only_below_top_mip":4,"candidate_top_mip_sha256":h(raw[:w*h_*4]),"candidate_derived_mip_sha256":h(out)})
 assets.append(rec)
p=F/'tevy-european-beech-lod2-standard_beech_leaves_normal.png';im=Image.open(p);im.load()
assert im.size==(512,512)
assets.append({"path":str(p.relative_to(P)),"asset_sha256":sha(p),"actual_dimensions":im.size,"original_leaf_normal_not_2k":True})
p=F/'tevy-european-beech-lod2-standard.glb';assert sha(p)=="3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f"
buf=p.read_bytes();n,_=struct.unpack_from('<II',buf,12);d=json.loads(buf[20:20+n]);rows=[]
for node in d['nodes']:
 m=d['meshes'][node['mesh']]
 for primitive in m['primitives']:
  rows.append({"node":node["name"],"role":d["materials"][primitive["material"]]["name"],"actual_triangles":d["accessors"][primitive["indices"]]["count"]//3})
assert sum(r["actual_triangles"] for r in rows)==5708 and len(rows)==3
assets.append({"path":str(p.relative_to(P)),"asset_sha256":sha(p),"actual_glb_roles":rows,"license":"CC0 original Tevy European beech"})
ledger=json.loads((B/'actual-source-files.json').read_text());full=json.loads((B/'actual-full-files.json').read_text());manifest=json.loads((O/'manifest.json').read_text());before=len(ledger)
with tempfile.TemporaryDirectory(prefix='r293-forward-inverse-') as tmp:
 t=Path(tmp)
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:
   assert sha(P/name)==ledger[name]==full[name]==pin['base_sha256'];shutil.copyfile(P/name,t/name)
  else:assert not (P/name).exists()
  ledger[name]=full[name]=pin['candidate_sha256']
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  r=subprocess.run(['patch','-p1','--batch',*flags],input=(O/'r293.patch').read_bytes(),cwd=t,capture_output=True);assert r.returncode==0,r.stdout
  for name,pin in manifest.items():
   if pin[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==pin[key]
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:assert sha(P/name)==pin['base_sha256']
(O/'candidate-source-files.json').write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n')
(O/'candidate-full-files.json').write_text(json.dumps(full,indent=2,sort_keys=True)+'\n')
receipt={"schema":"vc-r293-six-authored-woodland-source-only/1","base_actual_r287_import_receipt_sha256":sha(B/'actual-import-receipt.json'),"actual_source_asset_decodes":assets,"source_files":manifest,"source_entries_before":before,"source_entries_candidate":len(ledger),"unchanged_import_entries":len(json.loads((B/'actual-import-files.json').read_text())),"candidate_source_ledger_sha256":sha(O/'candidate-source-files.json'),"candidate_full_ledger_sha256":sha(O/'candidate-full-files.json'),"source_patch_sha256":sha(O/'r293.patch'),"exact_forward_inverse":True,"native_prior_fog_mesh_retained":True,"candidate_uniform_donor_fit_capped_by_old_grove_height":True,"candidate_max_groves":2,"candidate_triangles_per_three_tree_grove":17124,"candidate_max_authored_triangles":34248,"candidate_new_mip_gpu_raw_bytes":sum(a.get("actual_raw_full_mips_bytes",0) for a in assets),"leaf_normal_actual_pixels":[512,512],"source_geometry_or_query_changed":False,"actual_runtime":False,"actual_raster":False,"actual_import":False,"actual_web_export":False}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)); print(json.dumps(receipt,indent=2))
