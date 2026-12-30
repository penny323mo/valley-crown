#!/usr/bin/env python3
"""Read-only R87 exact candidate/native proof admission; source already materialized."""
from pathlib import Path
import hashlib,json,argparse,shutil,re,os
HERE=Path(__file__).resolve().parent
ROOT=Path('/workspace/scratch/539b1a9434de')
SOURCE=ROOT/'vc-r91-duel-courtyard-light-aim-web-source'
SOURCE_RECEIPT=ROOT/'vc-r91-duel-courtyard-light-aim-web-source-receipt.json'
SOURCE_RECEIPT_SHA='ff7cebc46857cce5a328f39e2f765067d8761e244ea028f5e5838bf73aa6ad04'
NATIVE=ROOT/'vc-r87-duel-camera-native-proof'
ACTUAL=NATIVE/'actual-receipt.json'
LOG=NATIVE/'native.log'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r32-work/pack/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
INSPECTOR=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
INSPECTOR_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
ACTUAL_SHA='2eab5d0f18052579368e6b3355619ea222a184ba5564a6ddccd0b5679baad902'
LOG_SHA='3ff3c6c77fca73b94e2751e05e5ab659797fb350478e56e630e7b7bbc0c992a5'
STEM='frontier-duel-r91-native'
SCENE='res://frontier_r62_duel_art_view.tscn'
PROFILE='vc-r62-crossroads-duel-native-art/1'
GEOMETRY='v15_civic_crossroads_2p_geometry_v1'
MODEL='v17_civic_crossroads_timber_model_2p_v1'
MODE='fresh_only_codec_unqualified'
QUALITY='native-2k-diffuse-1k-material-data-keep-tactical'
READBACK='vc-r87-duel-native-web-readback/1'
VIEW='frontier_r62_duel_art_view.gd'
MATERIALS='frontier_r67_duel_product_materials.gd'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def ck(ok,msg):
 if not ok:raise ValueError(msg)
def once(s,a,b):
 ck(s.count(a)==1,'exact anchor '+a);return s.replace(a,b,1)
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def entries(root,imported=False):
 rows={}
 for p in root.rglob('*'):
  ck(not p.is_symlink(),'no symlink '+str(p))
  if not p.is_file():continue
  name=p.relative_to(root)
  if imported:
   if not str(name).startswith('.godot/imported/'):continue
  elif any(q.startswith('.') for q in name.parts):continue
  rows[str(name)]=sha(p)
 return rows
def manifest(root,imported=False):
 rows=entries(root,imported)
 raw=''.join(f'{n}\0{d}\n' for n,d in sorted(rows.items())).encode()
 return {'count':len(rows),'sha256':hashlib.sha256(raw).hexdigest()}
def actual_gate():
 for p,h in [(ENGINE,ENGINE_SHA),(TEMPLATE,TEMPLATE_SHA),(INSPECTOR,INSPECTOR_SHA),(ACTUAL,ACTUAL_SHA),(LOG,LOG_SHA),(SOURCE_RECEIPT,SOURCE_RECEIPT_SHA)]:ck(sha(p)==h,'exact identity '+str(p))
 r=json.loads(ACTUAL.read_text());a=r['actual'];c=a['camera'];k=a['keep'];t=a['native_touch_trace'];p=a['paid']
 ck(r['native_runtime_pass'] and r['actual_attempts']==1 and r['exit']==0 and all(x['exit']==0 for x in r['checks'].values()) and a['pass'] and a['failures']==[] and a['native_synthetic_input'] and not a['browser'],'actual native camera/gesture proof pass')
 ck(c['old_size']==31 and c['new_size']==19.5 and c['basis_unchanged'] and c['actual_visual_is_donor'] and c['new_castle_body'][2]>c['old_castle_body'][2]*1.5 and c['visible_actor_ids']==[1,2,3,4,5,6,7,8,9] and set(c['stock_types'])=={0,1,2},'actual native camera visible projection')
 ck(a['actual_query_ray_samples']==81 and k['source_triangles']==15600 and k['old_query_triangles']==8570 and k['original_query_retained'] and k['actual_visible_detail'] and len(k['actual_materials'])==4 and all(x['diffuse_pixels']==2048 and x['normal_pixels']==1024 and x['arm_pixels']==1024 for x in k['actual_materials']),'actual HD keep and unchanged native query')
 ck(t[-2]['down'] and t[-2]['own_direct_candidate']['actor']==1 and t[-2]['owned_intent_after']==1 and not t[-1]['down'] and t[-1]['picked_after']==[1] and p['cell']==[53,-6] and p['worker']==1 and p['bank_before']==[115,110,24] and p['bank_after']==[115,65,24] and a['complete']['capacity']==15 and a['complete']['tick']==134,'actual native input observer and paid completion')
 src=json.loads(SOURCE_RECEIPT.read_text())
 ck(src['actual_native_receipt_sha256']==ACTUAL_SHA and src['native_readback_schema']==READBACK and manifest(SOURCE)==src['candidate_source'] and manifest(SOURCE,True)==src['candidate_import'],'actual candidate source/import')
 for name,h in r['source_pins'].items():ck(sha(NATIVE/'project'/name)==h,'exact native proof file '+name)
 for name,h in src['source_overlay_pins'].items():ck(sha(SOURCE/name)==h,'exact new source '+name)
 for name,rec in src['new_asset_rows'].items():ck(row(SOURCE/name)==rec,'exact new asset '+name)
 for name,rec in src['raw_map_transport'].items():ck(row(SOURCE/name)=={k:rec[k] for k in ('bytes','sha256')},'exact old raw HD '+name)
 ck(row(SOURCE/'art/duel-r67-hd/SOURCE-CREDITS.json')==src['raw_source_credits'],'original licensed credits')
 # Exact R91 delta is R56 courtyard only on R90 genuine compact observer.
 old_source=ROOT/'vc-r90-duel-lightweight-web-source'
 old_receipt=ROOT/'vc-r90-duel-lightweight-web-source-receipt.json'
 ck(sha(old_receipt)=="2893f012cc1ea0468de45d7e40f6d771b307c672b49995aae697813861e54491",'exact prior R90 source receipt')
 old=json.loads(old_receipt.read_text())
 ck(manifest(old_source)==old['candidate_source'] and manifest(old_source,True)==old['candidate_import'],'exact frozen R90 source/import')
 inputs=entries(old_source);outputs=entries(SOURCE)
 contact='frontier_r62_duel_district_contact.gd';helper='frontier_r89_native_courtyard.gd'
 ck(set(outputs)-set(inputs)=={helper} and not set(inputs)-set(outputs) and {k for k in inputs if inputs[k]!=outputs[k]}=={VIEW,contact} and entries(old_source,True)==entries(SOURCE,True),'exact additive courtyard-only source delta')
 ck(src['native_model_camera_ai_input_unchanged'] and src['courtyard_sync_before_compact_observation'],'no gameplay/input/AI rewrite')
 ck(all(src['courtyard_additive_delta'][k]=={'before':inputs.get(k),'after':outputs[k]} for k in (VIEW,contact,helper)),'exact changed source pins')
 observer=Path('/tmp/vc-r89-prep/duel-lightweight-touch-observation/source-receipt.json')
 ck(sha(observer)==src['r89_observer_source_receipt_sha256']=="69ccc2f5daf10211738ce753492f91eb93318313575e797bb0690ef83a468814",'exact observer source receipt')
 ck(sha(HERE/'wait-current-duel-aim-r89.mjs')==src['r89_readonly_helper_sha256']=="3cd7834697d02d2370505a9a94b0ae3e1b71334f65a0cf3daf100e70dc7b5c11",'exact read-only browser witness')
 native_court=ROOT/'vc-r91-duel-courtyard-native-proof'
 ck(sha(native_court/'actual-native-receipt.json')==src['courtyard_native_actual_receipt_sha256']=="3fd213535cd6958f90d82f7907db9e8107495cba69bd19aaee203f2aca0c8572",'actual native courtyard receipt pin')
 nc=json.loads((native_court/'actual-native-receipt.json').read_text())
 ck(nc['actual_native_pass'] and nc['actual_attempts']==1 and not nc['actual_raster'] and nc['source_view_sha256']==outputs[VIEW] and sha(native_court/'native.log')==nc['native_log_sha256'] and (native_court/'native.exit').read_text().strip()=='0','actual exact courtyard binding proof')
 for f,h in nc['check_only'].items():ck(sha(native_court/(f+'.check.log'))==h and (native_court/(f+'.check.exit')).read_text().strip()=='0','actual Godot check-only '+f)
 rows=nc['actual']['actual']['actual_current_retired_paving'];ck(len(rows)==1 and rows[0]['seat']==0 and rows[0]['actual_legacy_square_hidden'] and rows[0]['actual_occupied_cells']==81 and rows[0]['actual_ground_source_pixels']==[2048,2048] and rows[0]['actual_earth_atlas_samples']==309 and rows[0]['actual_stone_atlas_samples']==35 and rows[0]['actual_original_query_body_retained'] and nc['actual']['old_restored_on_explicit_scope_loss'],'actual square retirement and current atlas, no raster claim')
 return src
if __name__=='__main__':
 print(json.dumps(actual_gate()['candidate_source'],indent=2))
