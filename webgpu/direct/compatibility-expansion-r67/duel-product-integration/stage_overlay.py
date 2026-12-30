#!/usr/bin/env python3
"""Apply exact additive source-only R67 overlay to fresh copy of R38 (no build)."""
from pathlib import Path
import os,json,hashlib,argparse,shutil,errno
ROOT=Path(__file__).parent
BASE=Path('/tmp/vc-r38-work/native/project')
R47=Path('/tmp/vc-r47-prep/two-player-map')
R62=Path('/tmp/vc-r62-prep/duel-native-art')
R48=Path('/tmp/vc-r48-native-duel-export/export-receipt.json')
R48_SHA='f973c6d9042bbe769112b825fefd8ef8fb0cff55f710da083179900613be3f70'
R62_VIEW='f7c2f01ee8df1465e0c29ca847452a57ae65ecc589706dace81f1364c60ce58c'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def ck(ok,msg):
 if not ok:raise ValueError(msg)
def manifest(root,imported):
 rows={}
 for p in root.rglob('*'):
  ck(not p.is_symlink(),'no symlink '+str(p))
  if not p.is_file():continue
  name=p.relative_to(root)
  if imported:
   if not str(name).startswith('.godot/imported/'):continue
  elif any(q.startswith('.') for q in name.parts):continue
  rows[str(name)]=sha(p)
 raw=''.join(f'{n}\0{d}\n' for n,d in sorted(rows.items())).encode()
 return [len(rows),hashlib.sha256(raw).hexdigest()]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('destination',nargs='?',type=Path);ap.add_argument('--audit-only',action='store_true');args=ap.parse_args()
 ck(sha(R48)==R48_SHA,'exact prior actual export receipt')
 prior=json.loads(R48.read_text());r38_source=prior['r38_source_pin'];r38_import=prior['r38_import_pin']
 base=BASE if args.audit_only else args.destination.resolve()
 ck(args.audit_only or (base!=BASE and BASE not in base.parents and base not in BASE.parents),'explicit independent fresh copy')
 ck(manifest(base,False)==r38_source and manifest(base,True)==r38_import,'exact frozen R38 source and import identity')
 for f,h in prior['base_source_pins'].items():ck(sha(base/f)==h,'R48 prior source pin '+f)
 for f in ['frontier_r47_duel_private.gd','frontier_r47_duel_pause.gd','frontier_r47_duel_scope.gd','frontier_r47_duel_slot_fence.gd']:ck(sha(R47/f)==prior['source_pins'][f],'exact R47 dependency '+f)
 pinned62={line.split()[1]:line.split()[0] for line in (R62/'SHA256SUMS').read_text().splitlines()}
 r62files=['frontier_r62_duel_art_bridge.gd','frontier_r62_duel_art_scope.gd','frontier_r62_duel_art_view.tscn','frontier_r62_duel_current_terrain.gd','frontier_r62_duel_district_contact.gd','frontier_r62_duel_gate_forecourt.gd']
 for f in r62files+['frontier_r62_duel_art_view.gd','proof_r62_duel_native_art.gd']:ck(sha(R62/f)==pinned62[f],'exact R62 '+f)
 ck(sha(R62/'frontier_r62_duel_art_view.gd')==R62_VIEW,'exact R62 original view')
 deps={}
 for k,v in json.loads((R62/'input-pins.json').read_text()).items():
  if '/project/' not in k:continue
  f=Path(k).name;ck(row(base/f)==v,'R62 shared art dependency '+f);deps[f]=v
 assets=json.loads((ROOT/'asset-pins.json').read_text())
 files={f:R62/f for f in r62files}
 for f in ['frontier_r47_duel_private.gd','frontier_r47_duel_pause.gd','frontier_r47_duel_scope.gd','frontier_r47_duel_slot_fence.gd']:files[f]=R47/f
 for f in ['frontier_r62_duel_art_view.gd','frontier_r67_duel_product_materials.gd','proof_r67_duel_native_product.gd']:files[f]=ROOT/f
 for k,v in assets.items():
  p=Path(v['source']);ck(row(p)=={'bytes':v['bytes'],'sha256':v['sha256']},'source asset '+k)
  files['art/duel-r67-hd/'+v['local']]=p
 ck(all(not (base/f).exists() for f in files),'strict additive candidate only')
 rows={f:row(p) for f,p in files.items()}
 result={'schema':'vc-r67-duel-native-product-source-only/1','actual_r48_prior_export_receipt_sha256':R48_SHA,'actual_r48_prior_pack_sha256':prior['outputs']['frontier-duel-r48.pck']['sha256'],'actual_r48_prior_native_qualification_sha256':prior['target_native_qualification_sha256'],'r38_base_source_pin':r38_source,'r38_base_import_pin':r38_import,'r62_dependencies':deps,'r62_original_view_sha256':R62_VIEW,'source_overlay_rows':rows,'asset_pins':assets,'asset_total_bytes':sum(x['bytes'] for x in assets.values()),'exact_native_count':2,'native_map_width':197,'native_map_radius':98,'actual_native_verified':False,'actual_raster_verified':False,'public':False}
 if not args.audit_only:
  for f,p in files.items():
   dst=base/f;dst.parent.mkdir(parents=True,exist_ok=True)
   if f.startswith('art/duel-r67-hd/'):
    try:os.link(p,dst)
    except OSError as e:
     if e.errno!=errno.EXDEV:raise
     shutil.copyfile(p,dst) # separate filesystem, original bytes checked again
   else:shutil.copyfile(p,dst)
  dst=base/'art/duel-r67-hd/SOURCE-CREDITS.json';dst.write_text(json.dumps(assets,ensure_ascii=False,indent=2)+'\n')
  ck(all(row(base/f)==v for f,v in rows.items()),'exact staged source overlay')
  result['source_asset_credits']=row(dst);result['stage_path']=str(base)
  ck(manifest(BASE,False)==r38_source and manifest(BASE,True)==r38_import,'frozen original untouched')
  (base/'r67-duel-source-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
 else:
  (ROOT/'source-proof.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'audit_only':args.audit_only,'files':len(rows),'asset_bytes':result['asset_total_bytes'],'exact_old_r48':prior['source_pins']['frontier_r47_duel_view.gd'],'native_runtime':False,'public':False},indent=2))
if __name__=='__main__':main()
