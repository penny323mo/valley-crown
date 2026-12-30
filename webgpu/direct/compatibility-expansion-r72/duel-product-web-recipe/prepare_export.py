#!/usr/bin/env python3
"""Freeze separate R72 2P native Web source candidate. No export/run."""
from pathlib import Path
import argparse,hashlib,json,shutil,re,os
HERE=Path(__file__).parent
BASE=Path('/workspace/scratch/539b1a9434de/vc-r72-duel-placement-source')
ACTUAL=BASE.parent/'vc-r72-duel-placement-proof-run/actual-receipt.json'
LOG=ACTUAL.parent/'run.log'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r32-work/pack/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
INSPECTOR=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
INSPECTOR_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
ACTUAL_SHA='f5febeacbfadaa068fcd9395c73d241c4186891e056d382e277050951c128c20'
LOG_SHA='75c76426538cc7d779e4bbf5b83ed74f65733c4c35ace2e7c39203658dd5d0a4'
STAGE_SHA='abba7d6389fb591c7f48fdafb01ac5592857561007437b9016f6d0a74c81b0a3'
R67_SHA='dcceabd909bff4b69a41c5fc6bcc5737837de98edecea29d149310b511bc7cda'
STEM='frontier-duel-r72-native'
SCENE='res://frontier_r62_duel_art_view.tscn'
PROFILE='vc-r62-crossroads-duel-native-art/1'
GEOMETRY='v15_civic_crossroads_2p_geometry_v1'
MODEL='v17_civic_crossroads_timber_model_2p_v1'
MODE='fresh_only_codec_unqualified'
QUALITY='native-2k-diffuse-1k-material-data'
VIEW='frontier_r62_duel_art_view.gd'
MATERIALS='frontier_r67_duel_product_materials.gd'
PROOF_ONLY=['proof_r67_duel_native_product.gd','proof_r72_duel_native_house_placement.gd','r67-duel-source-receipt.json','r72-duel-placement-source-receipt.json']
BASE_PINS={VIEW:'2058953f0ad5581498ee443e5756a2f3665ad834b27ee007d25bf134a2ca2f07',MATERIALS:'2424a21c6d00bd21d41ca61f3ac718faa3ebf9ed512dc5ae3a0b296c15d24e7f'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def ck(ok,msg):
 if not ok:raise ValueError(msg)
def once(s,a,b):
 ck(s.count(a)==1,'exact anchor '+a);return s.replace(a,b,1)
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def manifest(root,imported=False):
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
 return {'count':len(rows),'sha256':hashlib.sha256(raw).hexdigest()}
def actual_gate():
 for p,h in [(ACTUAL,ACTUAL_SHA),(LOG,LOG_SHA),(ENGINE,ENGINE_SHA),(TEMPLATE,TEMPLATE_SHA),(INSPECTOR,INSPECTOR_SHA),(BASE/'r72-duel-placement-source-receipt.json',STAGE_SHA),(BASE/'r67-duel-source-receipt.json',R67_SHA)]:ck(sha(p)==h,'exact identity '+str(p))
 a=json.loads(ACTUAL.read_text());r=a['actual_native_proof'];h=r['paid_house'];mat=r['native_materials']
 ck(a['pass'] and a['exit_code']==0 and a['actual_runtime_runs']==1 and a['actual_native_model_build_calls']==1 and r['failures']==[],'actual R72 native exact pass')
 ck(h['complete'] and h['footprint']==9 and h['wood_debit']==45 and h['native_stage_phases']==[0,1,2,3] and r['opening']['actual_map_width']==197 and r['layout_resource_totals']==[[660,840,240],[660,840,240]],'actual paid and balanced map')
 ck(mat['actual_ground_bound'] and mat['ground_sizes']==[2048,2048] and len(mat['paid_houses'])==1 and len(mat['paid_houses'][0]['roles'])==3,'actual native HD source bindings')
 ck(all(x['diff_size']==2048 and x['normal_size']==1024 and x['arm_size']==1024 for x in mat['paid_houses'][0]['roles']),'actual material quality tier')
 ck(all(sha(BASE/k)==v for k,v in {**a['unchanged_authoritative_model'],**BASE_PINS}.items()),'actual native exact source pins')
 stage=json.loads((BASE/'r72-duel-placement-source-receipt.json').read_text());ck(all(row(BASE/k)==v for k,v in stage['new_source_rows'].items()),'actual R72 proof source files')
 r67=json.loads((BASE/'r67-duel-source-receipt.json').read_text())
 ck(all(row(BASE/k)==v for k,v in r67['source_overlay_rows'].items() if k!=VIEW),'all unchanged R67 overlay files')
 return a,r67
def prepare(dest):
 ck(not dest.exists() and not dest.is_relative_to(BASE) and not BASE.is_relative_to(dest),'new isolated destination')
 a,r67=actual_gate()
 old_before=manifest(BASE);old_import=manifest(BASE,True)
 shutil.copytree(BASE,dest)
 ck(manifest(dest)==old_before and manifest(dest,True)==old_import,'exact clone')
 for k in [VIEW,MATERIALS]:
  (dest/k).unlink();shutil.copyfile(HERE/k,dest/k)
 asset_rows={}
 for k,v in r67['asset_pins'].items():
  old='art/duel-r67-hd/'+v['local'];new=old+'.bin'
  ck(row(dest/old)=={'bytes':v['bytes'],'sha256':v['sha256']},'exact native raw material '+k)
  # New export transport is raw non-resource .bin with identical bytes.
  (dest/old).rename(dest/new);asset_rows[new]={'bytes':v['bytes'],'sha256':v['sha256'],'role':k,'width':v['width'],'height':v['height']}
 for n in PROOF_ONLY:
  for f in [dest/n,dest/(n+'.uid')]:
   if f.exists():f.unlink()
 project=dest/'project.godot';s=project.read_text()
 s=once(s,'run/main_scene="res://frontier_v37_food_access_view.tscn"','run/main_scene="'+SCENE+'"')
 project.write_text(s)
 preset=dest/'export_presets.cfg';s=preset.read_text()
 ck('variant/thread_support=false' in s and 'progressive_web_app/enabled=false' in s and 'script_export_mode=2' in s,'original no-thread web flags')
 s=once(s,'custom_template/release=""','custom_template/release="'+str(TEMPLATE)+'"')
 s,n=re.subn(r'(?m)^include_filter="([^"\n]+)"$',r'include_filter="\1,art/duel-r67-hd/*.bin,art/duel-r67-hd/SOURCE-CREDITS.json"',s);ck(n==1,'explicit raw map include filter')
 s,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',r'exclude_filter="\1,proof_r67_duel_native_product*,proof_r72_duel_native_house_placement*,r67-duel-source-receipt.json,r72-duel-placement-source-receipt.json"',s);ck(n==1,'exclude proof-only artifacts')
 preset.write_text(s)
 ck(all(row(dest/k)=={j:v[j] for j in ['bytes','sha256']} for k,v in asset_rows.items()),'exact staged source map bytes')
 ck(all(sha(dest/k)==v for k,v in a['unchanged_authoritative_model'].items()),'native model/view authoritative sources unchanged')
 ck(manifest(BASE)==old_before and manifest(BASE,True)==old_import,'original actual native project untouched')
 source={'schema':'vc-r72-native-duel-web-candidate-source/1','actual_native_receipt_sha256':ACTUAL_SHA,'actual_native_log_sha256':LOG_SHA,'actual_native_stage_source_sha256':STAGE_SHA,'old_project_source':old_before,'old_project_import':old_import,'candidate_source':manifest(dest),'candidate_import':manifest(dest,True),'source_path':str(dest),'main_scene':SCENE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'save_mode':MODE,'native_only':True,'quality':QUALITY,'raw_map_transport':asset_rows,'raw_source_credits':row(dest/'art/duel-r67-hd/SOURCE-CREDITS.json'),'authoritative_model_pins':a['unchanged_authoritative_model'],'web_only_source_transforms':{k:row(dest/k) for k in [VIEW,MATERIALS,'project.godot','export_presets.cfg']},'native_actual_proof_applies_to_base_not_web_transport':True,'actual_export':False,'browser':False,'public':False}
 out=dest.parent/(dest.name+'-receipt.json');ck(not out.exists(),'new candidate receipt');out.write_bytes(canonical(source));print(out,sha(out))
 return out
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);a=ap.parse_args();prepare(a.destination.resolve())
