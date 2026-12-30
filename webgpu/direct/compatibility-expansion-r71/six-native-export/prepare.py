#!/usr/bin/env python3
"""Create frozen independent product export source, no Godot execution."""
from pathlib import Path
import hashlib,json,shutil,re
ROOT=Path('/workspace/scratch/539b1a9434de')
PROOF=ROOT/'vc-r71-six-semantic-native-proof'
FROZEN=Path('/tmp/vc-r46-native-route-proof/project')
DEST=ROOT/'vc-r71-six-semantic-native-export-source'
HERE=Path(__file__).resolve().parent
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
PCK_INSPECT=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
PRIOR=Path('/tmp/vc-r46-native-parallel-export/target-native-qualification.json')
SOURCE_PROOF=PROOF/'actual-native-receipt.json'
PROFILE='vc-r46-parallel-fronts-six/1'
GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'
MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
SCENE='res://frontier_r46_parallel_fronts_view.tscn'
SEMANTIC='vc-r71-six-semantic-input/1'
STEM='frontier-parallel-r71-semantic'
SAVE_MODE='fresh_only_codec_unqualified'
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
INSPECT_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
PROOF_SHA='a84db562105bf4392c88a97a72754c187ca51d4dd966246847de326b3e8f4a52'
PRIOR_SHA='c34df2b4d426beef6891296dcde611f25e5336ab09fefd0768b8d29797328f5a'
FIXTURE='proof_r71_six_semantic_input.gd'
FIXTURE_SHA='b1c4e41f7c1ea7327784f2128f18c7e15f1a9aca7f2819bd00ace022e82446ff'
LAYOUT_SHA='f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557'
OLD_PACK_SHA='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),f'unexpected symlink {p}'
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(q.startswith('.') for q in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def proof_audit():
 for p,h in [(ENGINE,ENGINE_SHA),(TEMPLATE,TEMPLATE_SHA),(PCK_INSPECT,INSPECT_SHA),(SOURCE_PROOF,PROOF_SHA),(PRIOR,PRIOR_SHA),(PROOF/'project'/FIXTURE,FIXTURE_SHA)]:assert sha(p)==h,p
 r=json.loads(SOURCE_PROOF.read_text());q=json.loads(PRIOR.read_text());a=r['actual']
 assert q['actual_native'] and q['pass'] and q['engine_sha']==ENGINE_SHA
 assert r['pass'] and r['actual_native_run'] and r['exit']==0 and not r['errors'] and a['arrived'] and a['actual_selected']==[1] and a['actual_ordered']==[1] and a['ground']==[47,-129] and a['arrival_tick']==20
 assert sha(PROOF/'native.log')==r['log_sha256']
 assert manifest(rows(PROOF/'project'))==r['candidate'] and manifest(rows(PROOF/'project','imports'))==r['imports'] and manifest(rows(FROZEN))==r['base']
 return r
def ensure():
 assert not DEST.exists()
 r=proof_audit();source=rows(PROOF/'project');imports=rows(PROOF/'project','imports');allfiles=rows(PROOF/'project','all');frozen_all=rows(FROZEN,'all')
 DEST.mkdir();project=DEST/'project'
 shutil.copytree(PROOF/'project',project,copy_function=shutil.copy2)
 assert rows(project,'all')==allfiles
 for k in allfiles:
  a,b=(PROOF/'project'/k).stat(),(project/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
 # Remove ONLY copied test scripts, never original proof. Also exclude names
 # explicitly so stale import/cache paths cannot enter the production PCK.
 removed=[]
 for p in project.iterdir():
  if p.is_file() and (p.name.startswith('proof') or p.name.startswith('r39_six_bridge_proof')) and (p.name.endswith('.gd') or p.name.endswith('.gd.uid')):
   removed.append(p.name);p.unlink()
 assert FIXTURE in removed
 a=project/'project.godot';e=project/'export_presets.cfg'
 assert sha(a)=='6886bb9d3549bb35b5dfd72630a34c993daff4bbb1cd857989b6b95d5e8db0bb'
 assert sha(e)=='89d211e102cbc2d5173cc96cc3b7656f7b450240ac7411d2247fd0d67633cb26'
 old=a.read_text();marker='run/main_scene="res://frontier_v37_food_access_view.tscn"'
 assert old.count(marker)==1;a.write_text(old.replace(marker,'run/main_scene="'+SCENE+'"'))
 cfg=e.read_text();assert 'variant/thread_support=false' in cfg and 'progressive_web_app/enabled=false' in cfg and 'script_export_mode=2' in cfg
 cfg,n=re.subn(r'(?m)^include_filter="([^"\n]+)"$',r'include_filter="\1,candidate-layout.json"',cfg);assert n==1
 cfg,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',r'exclude_filter="\1,proof*.gd,proof*.gd.uid,r39_six_bridge_proof.gd,r39_six_bridge_proof.gd.uid"',cfg);assert n==1;e.write_text(cfg)
 candidate=rows(project);delta={k:{'before':source.get(k),'after':candidate.get(k)} for k in source.keys()|candidate.keys() if candidate.get(k)!=source.get(k)}
 assert set(delta)==set(removed)|{'project.godot','export_presets.cfg'} and rows(project,'imports')==imports
 assert sha(project/'candidate-layout.json')==LAYOUT_SHA
 assert not any(k.startswith('proof') and k.endswith('.gd') for k in candidate)
 assert rows(PROOF/'project','all')==allfiles and rows(FROZEN,'all')==frozen_all
 receipt={'schema':'vc-r71-six-native-export-source-audit/1','prior_actual_native_proof_sha256':PROOF_SHA,'prior_r46_actual_native_sha256':PRIOR_SHA,'private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'main_scene':SCENE,'save_mode':SAVE_MODE,'semanticInputProfile':SEMANTIC,'stem':STEM,'source':manifest(candidate),'imports':manifest(imports),'source_delta_from_actual_r71_proof':delta,'removed_only_from_independent_product_copy':sorted(removed),'production_script_pins':{k:source[k] for k in r['source_delta'] if k!=FIXTURE},'engine_sha':ENGINE_SHA,'template_sha':TEMPLATE_SHA,'pck_inspect_sha':INSPECT_SHA,'original_r46_and_r71_proof_unchanged':True,'no_fixture_in_product_source':True,'actual_export':False,'browser':False,'push':False,'deploy':False}
 (HERE/'source-files.json').write_text(json.dumps(candidate,sort_keys=True,indent=2)+'\n');(HERE/'import-files.json').write_text(json.dumps(imports,sort_keys=True,indent=2)+'\n')
 (HERE/'source-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print(json.dumps(receipt,indent=2));print('SOURCE_RECEIPT_SHA',sha(HERE/'source-receipt.json'))
if __name__=='__main__':ensure()
