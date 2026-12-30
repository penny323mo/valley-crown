#!/usr/bin/env python3
"""Read-only one actual R238 stage admission, no browser or materialization."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
S=W/'vc-r236-integrated-private-source';E=W/'vc-r236-split-native-only-export';OLD=W/'vc-r229-integrated-private-source'
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p):return json.loads(p.read_text())
def need(x,m):
 if not x:raise ValueError(m)
def dump(p,x):
 need(not p.exists(),'no overwrite frozen stage pins')
 p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('stage',type=Path);p.add_argument('original_stage',type=Path);p.add_argument('out_pin',type=Path);a=p.parse_args()
 st=a.stage.resolve();orig=a.original_stage.resolve()
 need(st.parent==Path('/tmp') and st.name=='vc-r238-native-adoption-stage' and not st.is_symlink(),'exact R238 split artifact stage /tmp')
 need(orig!=st and orig.parent in (Path('/tmp'),W),'distinct original stage')
 sr=S/'source-receipt.json';im=S/'actual-import-receipt.json';sl=S/'actual-source-files.json';il=S/'actual-import-files.json';full=S/'actual-full-files.json';hp=OLD/'actual-native-paid-horse-receipt.json'
 need(h(sr)=='391dfcc26ca32cc83c458a726b2e9812792553be469eca9d0ec5938477a13352' and h(im)=='8c14a6afaeab5b4800aff1c400a301c456cea3d843e969360376bc982c1b128b' and h(hp)=='48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775','exact current import and prior lower-level native horse proof')
 j=get(im);need(j['actual_import_exit']==0 and not j['public'] and j['source_count']==2612 and j['import_count']==804 and j['full_count']==3505 and h(sl)==j['source_files_sha256'] and h(il)==j['import_files_sha256'] and h(full)==j['full_files_sha256'],'exact actual current source/import closure identities')
 rows=get(sl);rel=['frontier_r115_paid_market_witness.gd','frontier_r51_spacing_view.gd','frontier_r219_native_horse_detail.gd','art/native-r219-mounted/original-author-horse-lod1.glb']
 need(all(h(S/'project'/r)==rows[r] for r in rel),'exact actual current observer/horse source')
 need(rows[rel[2]]=='7229895ab98ab16600bc77b98b89c95c1860bce69025077c1abfff3379b8c35b' and rows[rel[3]]=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70','exact original R229 proven horse model source retained')
 ex=E/'export-receipt.json';x=get(ex);need(x['schema']=='vc-r236-private-native-only-actual-export/1' and x['actual_export'] and not x['public'] and x['source_receipt_sha256']==h(sr) and x['actual_import_receipt_sha256']==h(im) and x['split_output_location_sha256']==h(E/'split-output-location.json') and (E/'export.exit').read_text().strip()=='0' and x['raw_sha256']==h(E/'export.log'),'actual split export lineage')
 s0=get(orig/'stage-receipt.json');m0=get(orig/'native-only-manifest.json');s=get(st/'stage-receipt.json');m=get(st/'native-only-manifest.json')
 need(s0['schema']=='vc-r236-native-only-stage-receipt/1' and s0['actual_export_sha256']==h(ex) and s0['manifest_sha256']==h(orig/'native-only-manifest.json') and not s0['public'],'actual exact prior private raw stage')
 need(s['schema']=='vc-r238-native-only-stage-receipt/1' and s['actual_prior_stage_sha256']==h(orig/'stage-receipt.json') and s['actual_export_sha256']==h(ex) and s['actual_current_source_receipt_sha256']==h(sr) and s['actual_current_import_receipt_sha256']==h(im) and s['native_export_reused'] and not s['public'] and s['native_only_private'] and s['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not s['actual_pack_adoption_runtime_proven'],'actual R238 adopted stage exact lineage')
 flags=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r235-private-paid-horse-observer']
 need(h(st/'native-only-manifest.json')==s['manifest_sha256'] and m['schema']=='vc-r238-private-native-only-stage/1' and m['private_user_args']==m0['private_user_args']==flags and m['native_art_proof_sha256']==m0['native_art_proof_sha256']==h(hp) and m['pack']['sha256']==s['pack_sha256']==s0['pack_sha256']==x['pack_sha256'],'exact 13 flags and prior native source proof only')
 files=s['files'];need(set(files)=={y.relative_to(st).as_posix() for y in st.rglob('*') if y.is_file() and y.name!='stage-receipt.json'},'closed actual stage manifest')
 for k,r in files.items():
  y=st/k;need(not y.is_symlink() and y.stat().st_size==r['bytes'] and h(y)==r['sha256'],'exact stage '+k)
 need(m['engine_glue']['sha256']==s['actual_private_engine_glue_sha256']==h(st/(m['stem']+'.js')),'exact adopted engine')
 o={'schema':'vc-r239-actual-r238-stage-pin-freeze/1','actual_stage_path':str(st),'actual_stage_sha256':h(st/'stage-receipt.json'),'actual_original_stage_path':str(orig),'actual_original_stage_sha256':h(orig/'stage-receipt.json'),'actual_pack_sha256':s['pack_sha256'],'actual_native_art_proof_sha256':h(hp),'native_art_scope':'prior R229 actual paid horse native source only; not Web/current R236 proof','source_receipt_path':str(sr.relative_to(W)),'source_receipt_sha256':h(sr),'import_receipt_path':str(im.relative_to(W)),'import_receipt_sha256':h(im),'actual_export_receipt_path':str(ex.relative_to(W)),'actual_export_receipt_sha256':h(ex),'actual_source_files_sha256':h(sl),'actual_import_files_sha256':h(il),'actual_observer_source_pins':{r:rows[r] for r in rel},'private_user_args':flags,'readback_version':'R238','actual_browser':False,'public':False}
 dump(a.out_pin,o);print(h(a.out_pin))
if __name__=='__main__':main()
