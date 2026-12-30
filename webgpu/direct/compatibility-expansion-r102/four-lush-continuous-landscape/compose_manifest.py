#!/usr/bin/env python3
"""Exact source-only R102 combined private woodland + continuous ground."""
from pathlib import Path
import argparse,hashlib,json,shutil
B=Path('/workspace/scratch/539b1a9434de/vc-r100-four-visual-forward-fix-source')
F=Path('/tmp/vc-r101-prep/four-lush-woodland')
L=Path('/workspace/scratch/539b1a9434de/vc-r101-landscape-boundary-blend-prep')
D=Path(__file__).resolve().parent
E='frontier_r82_native_environment.gd'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,x):assert sha(p)==x,(str(p),sha(p),x)
def dump(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def stable(p,x):
 if p.exists():assert p.read_bytes()==x
 else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(x)
def ledger(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
def exact(root,expected):
 got=ledger(root);assert got==expected,{'missing':sorted(expected.keys()-got.keys()),'extra':sorted(got.keys()-expected.keys()),'changed':sorted(k for k in got.keys()&expected.keys() if got[k]!=expected[k])}
def replace(s,a,b):assert s.count(a)==1,a;return s.replace(a,b,1)
def line(s,k):
 v=[x for x in s.splitlines() if x.startswith(k)];assert len(v)==1,k;return v[0]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--materialize',type=Path,help='New independent source only; no actual import/runtime');a=ap.parse_args()
 inputs={B/'source-receipt.json':'25f1855885987f7251c3f5f4e2c8589262cb7c9f7b862a22361ae0258c0dd43c',F/'source-receipt.json':'2626ae813e2d19adca8bc1a7d0d1cfa2a1fbb41ef9cf0caab0b3b948a83ea214',F/'SHA256SUMS':'9abd09a1d48cc054636eb925df2f85dcc8d1eae473a6f2ce25263ee040bda3aa',L/'source-receipt.json':'f0514c83507adc9473b228ae2e7734796dfbc8bbc4bc5d672436cc2b945b98a4'}
 for p,x in inputs.items():pin(p,x)
 b,f,l=[json.loads((x/'source-receipt.json').read_text()) for x in (B,F,L)]
 base={}
 for k in ['full','source','import']:
  q=B/(k+'-files.json');pin(q,b[k][1]);base[k]=json.loads(q.read_text());assert len(base[k])==b[k][0]
 exact(B/'project',base['full'])
 assert base['source']=={k:v for k,v in base['full'].items() if not k.startswith('.godot/')}
 assert base['import']=={k:v for k,v in base['full'].items() if k.startswith('.godot/imported/')}
 fl={x[66:].removeprefix('./'):x[:64] for x in (F/'SHA256SUMS').read_text().splitlines()}
 for k,v in fl.items():pin(F/k,v)
 assert not f['public_quality_admitted'] and f['actual_prior_raster_receipt_sha256']=='8cdf0a524b229670fba369c5ceb0b5d1488180bba558acc43d835aedadfacffd'
 changes={}
 def add(k,src,before,after,lane):
  assert k not in changes
  assert base['full'].get(k)==before
  pin(src,after)
  changes[k]={'before':before,'after':after,'source':str(src),'bytes':src.stat().st_size,'lane':lane}
 for k,v in f['changes'].items():
  pin(F/k,v['after']);assert (F/k).stat().st_size==v['bytes'] and base['full'].get(k)==v['before']
  if k!=E:add(k,F/k,v['before'],v['after'],'R101 lush woodland color grade')
 for k,v in l['input_pins'].items():assert base['full'][k]==v;pin(B/'project'/k,v)
 for k,v in l['output_pins'].items():
  pin(L/k,v)
  if k!=E:add(k,L/k,l['input_pins'][k],v,'R101 continuous broad/strict legal decor')
 orig=(B/'project'/E).read_text();forest=(F/E).read_text();land=(L/E).read_text()
 old_pin=line(orig,'const GROUND_SHAS=');new_pin=line(land,'const GROUND_SHAS=')
 boundary='"ground_boundary_profile":"vc-r101-continuous-broad-legal-decor/1" if current_ground and material.get_shader_parameter("r98_natural_landscape")==true else "",'
 # Ground boundary overlay changes ONLY these two exact places.
 assert replace(replace(land,new_pin,old_pin),boundary,'')==orig
 merged=replace(replace(forest,old_pin,new_pin),'"normal_source_pixels":[2048,2048]',boundary+'"normal_source_pixels":[2048,2048]')
 assert replace(replace(merged,new_pin,old_pin),boundary,'')==forest
 assert 'const NATIVE_AUTHORED_FOREST_ADMITTED=false' in merged and 'const NATIVE_AUTHORED_FOREST_PILOT_ENABLED=true' in merged
 assert 'const GROVE_TRIANGLES=37114' in merged and 'const GROVE_SURFACES=6' in merged
 assert 'vc-r95-original-photo-relief-2k/1' in merged and 'normal_source_pixels":[2048,2048]' in merged
 ep=D/'merged'/E;stable(ep,merged.encode());add(E,ep,base['full'][E],sha(ep),'R101 lush woodland + exact continuous boundary two edits')
 assert len(changes)==9 and sum(r['before'] is None for r in changes.values())==1
 assert all(k not in changes for k in ['frontier_team_view.gd','frontier_r51_spacing_view.gd','frontier_r66_command_art_hud.gd','frontier_r70_native_battle_hud_layout.gd','export_presets.cfg'])
 for k in ['art/native-r96-forest/beech-leaf-rgba8-full-mips.bin','art/native-r96-forest/spruce-leaf-rgba8-full-mips.bin']:
  assert changes[k]['bytes']==(B/'project'/k).stat().st_size
 # Validate original source photo/normal bytes remain exactly unchanged.
 unchanged=[]
 for k in ['art/native-r70-hd/leafy_grass_diff_2k.jpg.bin','art/native-r70-hd/grass_path_2_diff_2k.jpg.bin','art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin','art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin']:
  assert k not in changes;pin(B/'project'/k,base['full'][k]);unchanged.append({'path':k,'sha256':base['full'][k]})
 candidate={**base['full'],**{k:v['after'] for k,v in changes.items()}}
 pred={'full':candidate,'source':{k:v for k,v in candidate.items() if not k.startswith('.godot/')},'import':{k:v for k,v in candidate.items() if k.startswith('.godot/imported/')}}
 assert pred['import']==base['import']
 out={}
 for k,v in pred.items():
  q=D/('predicted-pre-import-'+k+'-files.json');stable(q,dump(v));out[k]=[len(v),sha(q)]
 r={'schema':'vc-r102-four-private-lush-continuous-landscape-source/1','input_receipts_and_ledgers':{str(p):v for p,v in inputs.items()},'base':{k:b[k] for k in base},'predicted_pre_import':out,'exact_changes':changes,'actual_frozen_base_files_verified':True,'one_intended_overlap_inverse_asserted':E,'original_2k_photo_and_normal_assets_unchanged':unchanged,'new_binary_paths':0,'new_provenance_json_paths':1,'hud_touch_model_unchanged':True,'private':True,'public':False,'forest_quality_admitted':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'actual_export':False,'actual_raster':False}
 rp=D/'source-receipt.json';stable(rp,dump(r))
 if a.materialize:
  dest=a.materialize.resolve();assert not dest.exists() and all(x not in dest.parents for x in (B,F,L,D))
  assert shutil.disk_usage(dest.parent).free>sum(p.stat().st_size for p in (B/'project').rglob('*') if p.is_file())+50*1024*1024,'insufficient independent copy headroom'
  dest.mkdir();project=dest/'project';shutil.copytree(B/'project',project)
  for k,v in changes.items():
   q=project/k;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(v['source'],q)
  exact(project,pred['full']);shutil.copy2(rp,dest/'source-receipt.json')
  for k in pred:shutil.copy2(D/('predicted-pre-import-'+k+'-files.json'),dest/('pre-import-'+k+'-files.json'))
 print(json.dumps({'receipt_sha256':sha(rp),'changes':len(changes),'predicted':out,'merged_environment':sha(ep),'materialized':bool(a.materialize)},indent=2))
if __name__=='__main__':main()
