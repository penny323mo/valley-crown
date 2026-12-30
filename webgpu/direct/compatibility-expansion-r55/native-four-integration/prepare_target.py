#!/usr/bin/env python3
"""Exact isolated R53/R50 native target overlay. Preparation only, no engine."""
from pathlib import Path
import argparse, hashlib, json, os, shutil
HERE=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r51-native-route-proof/project')
OUT=Path('/tmp/vc-r55-native-four-target')
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
BASE_ROWS=(1856,'f146927333cff555afcacd9d0b62d3293a9bc0f358139342ee473473bc2c26f3')
BASE_IMPORTS=(458,'87def4e2a3ed90ef48d2fadfd4b3df58627513842f8fecd497e7bab346b9ff4d')
R51_PROOF=Path('/tmp/vc-r51-prep/native-spacing-route/actual-native-route-proof.json')
R51_PROOF_SHA='824350b5923b8eb1e708bdf8108d54499c48b40fac75e6092252ab21346e3e13'
R51_LOG=Path('/tmp/vc-r51-native-route-proof/run.log')
R51_LOG_SHA='1c77343e10bab568ccf9bdc120673363ea4094b7f34f2492f1d635b9e19c98b2'
R53_PINNED={
 'frontier_r51_spacing_view.gd':'c0f7da101e0eed4b0b6d13c7b1767ebbde207977a0f2dcdcbcc345695ddbf78a',
 'frontier_r53_spacing_artist_bridge.gd':'846180787aa12245b2f06be1d02de8d1e4bdee30062a35fcb1082d2312a794de',
 'frontier_r53_spacing_current_terrain.gd':'f6efa600f7d705d2b1ffa58376b82bd59afb56c7eea0f5c06e64f01577c4dea9',
 'frontier_r53_spacing_district_contact.gd':'de86eccc600e1180f71e006a0917ac6e82a8e74484400d37507c10b1ff285190',
 'frontier_r53_spacing_gate_forecourt.gd':'051762f1ba07e934eece50489df5a242d724a5fb703ffac7b7165bbf6316c26e',
}
R53_SOURCE=Path('/tmp/vc-r53-prep/spacing-three/native')
PROOF='proof_r55_spacing_three_native.gd'
MODEL='frontier_r50_timber_reserved_contacts_candidate.gd'
MODEL_SHA='283786c20696e735df6ca15d0574ba99d0855b2d484f7294677b269e2f16b848'
R49='frontier_r49_timber_native_traffic_candidate.gd'
R49_SHA='5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50'
SCENE='res://frontier_r51_spacing_view.tscn'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def claim(p,d):
 need(Path(p).is_file() and not Path(p).is_symlink() and sha(p)==d,'exact SHA: '+str(p))
def rows(root,imported=False):
 d={}
 for p in Path(root).rglob('*'):
  need(not p.is_symlink(),'unexpected symlink: '+str(p))
  if not p.is_file():continue
  rel=p.relative_to(root)
  if imported:
   if rel.parts[:2]!=('.godot','imported'):continue
  elif any(x.startswith('.') for x in rel.parts):continue
  d[str(rel)]=sha(p)
 return d
def manifest(d):
 return len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()
def audit(base):
 claim(ENGINE,ENGINE_SHA);claim(TEMPLATE,TEMPLATE_SHA);claim(R51_PROOF,R51_PROOF_SHA);claim(R51_LOG,R51_LOG_SHA)
 prior=json.loads(R51_PROOF.read_text());need(prior.get('pass') is True and prior.get('process_exit')==0,'expected real prior qualification')
 original=rows(base);imports=rows(base,True)
 need(manifest(original)==BASE_ROWS and manifest(imports)==BASE_IMPORTS,'exact prior R51 entire source/import closure')
 need(original.get(MODEL)==MODEL_SHA and original.get(R49)==R49_SHA,'model/traffic source changed')
 need(original.get('frontier_r51_spacing_view.gd')=='4f2b69c999a00d361c1669bdb7264c3218bddb5c03d8bcfb27848419c345297d','exact old view')
 patch={}
 for n,h in R53_PINNED.items():
  claim(HERE/'overlay'/n,h);claim(R53_SOURCE/n,h);patch[n]=h
 proof=HERE/'overlay'/PROOF;need(proof.is_file() and not proof.is_symlink(),'proof source missing')
 patch[PROOF]=sha(proof)
 expected={**original,**patch}
 need(set(expected)-set(original)==set(patch)-{'frontier_r51_spacing_view.gd'},'unexpected added paths')
 return original,imports,patch,expected
def prepare(base,out):
 base=base.resolve();out=out.resolve();need(out!=base and out not in base.parents and base not in out.parents and not out.exists(),'isolated unused target')
 original,imports,patch,expected=audit(base)
 project=out/'project';project.mkdir(parents=True)
 linked=0;copied=0
 # Shared links only for immutable imported artifacts and binary art. All
 # mutable configs, GDScript/text and Godot metadata get private copies. 
 # No editor/import runner is permitted; future headless proof/export only.
 for p in base.rglob('*'):
  rel=p.relative_to(base);q=project/rel
  if p.is_dir():q.mkdir(exist_ok=True);continue
  if str(rel) in patch:continue
  if rel.parts[:2]==('.godot','editor') or rel.parts[:2]==('.godot','exported'):continue
  q.parent.mkdir(exist_ok=True,parents=True)
  if rel.parts[:2]==('.godot','imported') or rel.parts[0]=='art' and p.suffix.lower() in {'.png','.jpg','.jpeg','.glb','.ktx2','.webp','.ogg','.wav','.ttf','.otf','.bin'}:
   os.link(p,q);linked+=1
  else:
   shutil.copy2(p,q);copied+=1
 for n in patch:
  shutil.copyfile(HERE/'overlay'/n,project/n);copied+=1
 need(rows(project)==expected and rows(project,True)==imports,'staged source/import mismatch')
 need(rows(base)==original and rows(base,True)==imports,'source changed during staging')
 record={'schema':'vc-r55-native-spacing-three-overlay/1','actual_stage':True,'native_run':False,'browser':False,'export':False,'base':str(base),'project':str(project),
  'base_source':list(BASE_ROWS),'base_imports':list(BASE_IMPORTS),'target_source':list(manifest(expected)),'target_imports':list(manifest(imports)),
  'actual_prior_proof_sha256':R51_PROOF_SHA,'actual_prior_log_sha256':R51_LOG_SHA,'engine_sha256':ENGINE_SHA,'template_sha256':TEMPLATE_SHA,'patch':patch,
  'unchanged_model':MODEL_SHA,'unchanged_traffic':R49_SHA,'linked_immutable_binary_files':linked,'copied_small_source_or_metadata_files':copied,
  'target_scene':SCENE,'proof_script':'res://'+PROOF}
 (out/'target-receipt.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
 return record
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--base',type=Path,default=BASE);ap.add_argument('--out',type=Path,default=OUT);ap.add_argument('--audit-only',action='store_true');a=ap.parse_args()
 if a.audit_only:
  original,imports,patch,expected=audit(a.base)
  print(json.dumps({'scope':'read-only source preflight, no Godot','base':list(manifest(original)),'imports':list(manifest(imports)),'target':list(manifest(expected)),'patch':patch},indent=2))
 else:print(json.dumps(prepare(a.base,a.out),indent=2))
