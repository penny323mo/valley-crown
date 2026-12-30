#!/usr/bin/env python3
"""Exact R80 native duel source closure, independent copy only, no export."""
from pathlib import Path
import argparse,hashlib,json,shutil,re,os
HERE=Path(__file__).resolve().parent
ROOT=Path('/workspace/scratch/539b1a9434de')
BASE=ROOT/'vc-r72-duel-web-export-source'
BASE_RECEIPT=ROOT/'vc-r72-duel-web-export-source-receipt.json'
BASE_RECEIPT_SHA='3cb1c1ce6fed709ee81e6e7e35a4b2ffae944af43130b046dc1edfe519bab9d7'
NATIVE=ROOT/'vc-r80-duel-native-context-proof'
ACTUAL=NATIVE/'actual-receipt.json'
LOG=NATIVE/'native.log'
R80_SOURCE=Path('/tmp/vc-r80-prep/duel-touch-context')
R80_SOURCE_SHA='4db78f43c7f9ae1ee66b7504bd4ad4c01e3df36fc18eb5770d50af5d5d673971'
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r32-work/pack/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
INSPECTOR=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
INSPECTOR_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
ACTUAL_SHA='4d4f538d4ab188f57a9d541fee58ff9280bd57163d741bb220d93948a4a6460a'
LOG_SHA='dadb1d221b477b6d54439fa27a4a4bf10930c931e0568364dafbdc377c067c2f'
STEM='frontier-duel-r80-native'
SCENE='res://frontier_r62_duel_art_view.tscn'
PROFILE='vc-r62-crossroads-duel-native-art/1'
GEOMETRY='v15_civic_crossroads_2p_geometry_v1'
MODEL='v17_civic_crossroads_timber_model_2p_v1'
MODE='fresh_only_codec_unqualified'
QUALITY='native-2k-diffuse-1k-material-data'
READBACK='vc-r80-duel-native-web-readback/1'
VIEW='frontier_r62_duel_art_view.gd'
MATERIALS='frontier_r67_duel_product_materials.gd'
PROOF='proof_r80_duel_touch_context.gd'
VIEW_SHA='3fa8a3094441990b2ec89788f92dd00430332b8d4920fb31450e1599406ddc5f'
PROOF_SHA='5b9427ce491a15d131fec05803f990c2687f3237aefcdc8e1af4546ef15ca68f'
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
 for p,h in [(ACTUAL,ACTUAL_SHA),(LOG,LOG_SHA),(ENGINE,ENGINE_SHA),(TEMPLATE,TEMPLATE_SHA),(INSPECTOR,INSPECTOR_SHA),(BASE_RECEIPT,BASE_RECEIPT_SHA),(R80_SOURCE/'source-receipt.json',R80_SOURCE_SHA),(R80_SOURCE/VIEW,VIEW_SHA),(NATIVE/'project'/VIEW,VIEW_SHA),(NATIVE/'project'/PROOF,PROOF_SHA)]:ck(sha(p)==h,'exact identity '+str(p))
 a=json.loads(ACTUAL.read_text());r=a['actual'];h=r['paid'];mat=r['complete']['material']
 ck(a['native_actual_attempts']==1 and a['native_runtime_pass'] and a['exit']==0 and a['view_check_exit']==0 and a['fixture_check_exit']==0 and r['pass'] and r['failures']==[] and r['synthetic_native_input'] and not r['physical_browser_input'],'actual R80 native exact pass, not browser')
 ck(r['selected']['worker']==1 and r['selected']['deck']=='build' and r['selected']['house']['visible_in_tree'] and not r['selected']['house']['disabled'] and r['closed']['visible_in_tree'] and r['closed']['name']=='CompactGridReopen','actual native contextual selection and manual close')
 ck(h['cell']==[53,-6] and h['bank_before']==[115,110,24] and h['bank_after']==[115,65,24] and r['complete']['cap']==15 and r['complete']['tick']==134 and len(mat['paid_houses'])==1 and mat['paid_houses'][0]['actual_footprint_cells']==9,'actual native exact paid house and completion')
 ck(mat['actual_ground_bound'] and mat['ground_sizes']==[2048,2048] and len(mat['paid_houses'][0]['roles'])==3 and all(x['diff_size']==2048 and x['normal_size']==1024 and x['arm_size']==1024 for x in mat['paid_houses'][0]['roles']),'actual native HD source bindings')
 old=json.loads(BASE_RECEIPT.read_text())
 ck(manifest(BASE)==old['candidate_source'] and manifest(BASE,True)==old['candidate_import'],'frozen exact R72 Web source/import')
 b=entries(BASE);n=entries(NATIVE/'project')
 expected=dict(b);expected[VIEW]=VIEW_SHA;expected[PROOF]=PROOF_SHA
 # Engine may generate a fixture UID. It is proof-only; nothing else can vary.
 if PROOF+'.uid' in n:expected[PROOF+'.uid']=n[PROOF+'.uid']
 ck(n==expected,'actual native proof source exactly R72 + R80 view + fixture')
 ck(manifest(NATIVE/'project',True)==old['candidate_import'],'actual native proof exact HD imports')
 return a,old
def prepare(dest):
 ck(ROOT in dest.parents and not dest.exists() and not dest.is_relative_to(BASE) and not BASE.is_relative_to(dest),'new isolated destination')
 a,old=actual_gate();before=manifest(BASE);before_import=manifest(BASE,True)
 shutil.copytree(BASE,dest)
 ck(manifest(dest)==before and manifest(dest,True)==before_import,'exact clone')
 shutil.copyfile(R80_SOURCE/VIEW,dest/VIEW)
 preset=dest/'export_presets.cfg';s=preset.read_text()
 s=once(s,'proof_r72_duel_native_house_placement*,','proof_r72_duel_native_house_placement*,proof_r79_duel_touch_context*,proof_r80_duel_touch_context*,')
 preset.write_text(s)
 ck(all(row(dest/k)=={j:v[j] for j in ['bytes','sha256']} for k,v in old['raw_map_transport'].items()),'exact raw map bytes')
 ck(row(dest/'art/duel-r67-hd/SOURCE-CREDITS.json')==old['raw_source_credits'],'exact asset provenance')
 ck(all(sha(dest/k)==v for k,v in old['authoritative_model_pins'].items()),'native authoritative model unchanged')
 ck(manifest(BASE)==before and manifest(BASE,True)==before_import,'frozen original untouched')
 cd=entries(dest);bd=entries(BASE)
 ck(set(cd)==set(bd) and {k for k in cd if cd[k]!=bd[k]}=={VIEW,'export_presets.cfg'},'only exact changed view and proof exclusion')
 source={'schema':'vc-r80-native-duel-web-candidate-source/1','actual_native_receipt_sha256':ACTUAL_SHA,'actual_native_log_sha256':LOG_SHA,'actual_native_source_recipe_sha256':R80_SOURCE_SHA,'r72_exact_web_source_receipt_sha256':BASE_RECEIPT_SHA,'old_project_source':before,'old_project_import':before_import,'candidate_source':manifest(dest),'candidate_import':manifest(dest,True),'source_path':str(dest),'main_scene':SCENE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'save_mode':MODE,'native_only':True,'quality':QUALITY,'native_readback_schema':READBACK,'raw_map_transport':old['raw_map_transport'],'raw_source_credits':old['raw_source_credits'],'authoritative_model_pins':old['authoritative_model_pins'],'web_only_source_transforms':{k:row(dest/k) for k in [VIEW,MATERIALS,'project.godot','export_presets.cfg']},'native_actual_proof_exact_web_source_except_proof_exclusion':True,'actual_export':False,'browser':False,'public':False}
 out=dest.parent/(dest.name+'-receipt.json');ck(not out.exists(),'new source receipt');out.write_bytes(canonical(source));print(out,sha(out))
 return out
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);a=ap.parse_args();prepare(a.destination.resolve())
