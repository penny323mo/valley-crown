#!/usr/bin/env python3
"""R75 frozen production copy, no runtime/export."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('/workspace/scratch/539b1a9434de')
PROOF=ROOT/'vc-r75-six-semantic-context-native-proof'
FROZEN=ROOT/'vc-r71-six-semantic-native-export-source/project'
DEST=ROOT/'vc-r75-six-semantic-native-export-source'
HERE=Path(__file__).resolve().parent
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
PCK_INSPECT=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
PRIOR=ROOT/'vc-r71-six-semantic-native-proof/actual-native-receipt.json'
SOURCE_PROOF=PROOF/'actual-native-receipt.json'
R71_EXPORT=ROOT/'vc-r71-six-semantic-export-run/export-receipt.json'
R71_PACKED=ROOT/'vc-r71-six-semantic-export-run/packed-resource-proof.json'
FAILED=ROOT/'vc-r73-six-semantic-context-native-proof/actual-native-receipt.json'
PROFILE='vc-r46-parallel-fronts-six/1'
GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'
MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
SCENE='res://frontier_r46_parallel_fronts_view.tscn'
SEMANTIC='vc-r73-six-semantic-context/1'
STEM='frontier-parallel-r75-semantic-context'
SAVE_MODE='fresh_only_codec_unqualified'
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
INSPECT_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
PROOF_SHA='706f85fb85af1a16df1f53c5a1594c10cf17511d7fcf7b71d01b8b3944a499c5'
PRIOR_SHA='a84db562105bf4392c88a97a72754c187ca51d4dd966246847de326b3e8f4a52'
FAILED_SHA='6510bae6296bca72638b80672a6818a00017c1fea08e8c4501c0f8218257f079'
FIXTURE='proof_r75_six_semantic_context.gd'
FIXTURE_SHA='e4eb6d0dbfa4846fe73b3c6729a2b519dc72f8767a7e23e4362b5e752d9531a0'
LAYOUT_SHA='f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557'
OLD_PACK_SHA='19bd461f2c720e77b9e8fce182fbee30ad96b0ed1acaf8a0d26a318e77c9c4ad'
OLD_BRIDGE='frontier_r71_six_semantic_render_bridge.gd'
NEW_BRIDGE='frontier_r75_six_semantic_context_bridge.gd'
VIEW='frontier_r46_parallel_fronts_view.gd'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),p
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(q.startswith('.') for q in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def semantics_exact(a):
 return (a.get('pass') is True and not a.get('failures') and a.get('native_target_hp_unchanged_before_tick') is True
 and a.get('multi_box',{}).get('actual_selected')==[1,2,4,6]
 and a.get('box',{}).get('actual_selected')==[1]
 and a.get('gather',{}).get('actual_ordered')==[1] and a.get('gather',{}).get('cell')==[39,-112]
 and a.get('gather',{}).get('actual_orders')==[{'actor_id':1,'mode':'gather','target_id':1,'target_kind':'stock','material':1}]
 and a.get('attack',{}).get('actual_ordered')==[55] and a.get('attack',{}).get('cell')==[47,-129]
 and a.get('attack',{}).get('actual_orders')==[{'actor_id':55,'mode':'attack','target_id':56,'target_kind':'unit'}]
 and all(a.get(k,{}).get('schema')==SEMANTIC and a.get(k,{}).get('type')==v for k,v in [('multi_box','box_select'),('box','box_select'),('gather','gather_stock'),('attack','attack_actor')]))
def proof_audit():
 for p,h in [(ENGINE,ENGINE_SHA),(TEMPLATE,TEMPLATE_SHA),(PCK_INSPECT,INSPECT_SHA),(SOURCE_PROOF,PROOF_SHA),(PRIOR,PRIOR_SHA),(FAILED,FAILED_SHA),(PROOF/'project'/FIXTURE,FIXTURE_SHA),(R71_EXPORT,'b60be560a9152660a05b678e762ad3b8174a841f3c2754d09b741c29b4b05abf'),(R71_PACKED,'995f8852cce6b29fd1a8140f9663f8fab90686b8fa998346ca70995c97640c0d'),(PROOF/'source-before.json','8728833e36df8ed5622ad567aa695d29566ae63489be35acbadf5fde19bebbf5')]:assert sha(p)==h,p
 prior=json.loads(PRIOR.read_text());r=json.loads(SOURCE_PROOF.read_text());parent=json.loads((PROOF/'source-before.json').read_text());old=json.loads(R71_EXPORT.read_text())
 assert prior['pass'] and prior['actual']['arrived'] and prior['actual']['actual_selected']==[1] and prior['actual']['actual_ordered']==[1]
 assert r['pass'] and r['actual_native_run'] and r['exit']==0 and not r['errors'] and semantics_exact(r['actual']) and r['source_before_sha256']==sha(PROOF/'source-before.json')
 assert sha(PROOF/'native.log')==r['log_sha256'] and sha(PROOF/'native.log')=='c23ec4f3a279aebd77523001d8b3387be4d9e4ce6da0af4a9fe6072c9b642b5f'
 assert manifest(rows(PROOF/'project'))==r['candidate_source'] and manifest(rows(PROOF/'project','imports'))==r['candidate_imports']
 assert manifest(rows(FROZEN,'all'))==parent['parent_all']
 assert old['pack_sha256']==OLD_PACK_SHA and sha(R71_EXPORT.parent/old['content_dir']/(old['stem']+'.pck'))==OLD_PACK_SHA
 return r
def ensure():
 assert not DEST.exists()
 r=proof_audit();source=rows(PROOF/'project');imports=rows(PROOF/'project','imports');allfiles=rows(PROOF/'project','all');frozen_all=rows(FROZEN,'all')
 DEST.mkdir();project=DEST/'project';shutil.copytree(PROOF/'project',project,copy_function=shutil.copy2)
 assert rows(project,'all')==allfiles
 for k in allfiles:
  a,b=(PROOF/'project'/k).stat(),(project/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
 # No fixture in production. Retired R71 bridge absent too (new view references R75 only).
 removed=[FIXTURE,OLD_BRIDGE]
 for n in tuple(removed):
  if (project/(n+'.uid')).exists():removed.append(n+'.uid')
 for n in removed:(project/n).unlink()
 assert all(OLD_BRIDGE not in p.read_text(errors='replace') for p in project.glob('*.gd'))
 candidate=rows(project)
 assert set(source)-set(candidate)==set(removed) and all(source[k]==h for k,h in candidate.items())
 assert rows(project,'imports')==imports and sha(project/'candidate-layout.json')==LAYOUT_SHA
 assert 'proof*.gd' in (project/'export_presets.cfg').read_text() and 'proof*.gd.uid' in (project/'export_presets.cfg').read_text()
 assert 'run/main_scene="'+SCENE+'"' in (project/'project.godot').read_text()
 assert not any(k.startswith('proof') and k.endswith('.gd') for k in candidate) and OLD_BRIDGE not in candidate
 assert rows(PROOF/'project','all')==allfiles and rows(FROZEN,'all')==frozen_all
 receipt={'schema':'vc-r75-six-native-export-source-audit/1','prior_actual_native_proof_sha256':PROOF_SHA,'prior_r71_actual_native_sha256':PRIOR_SHA,'failed_r73_receipt_sha256':FAILED_SHA,'prior_r71_pack_sha256':OLD_PACK_SHA,'private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'main_scene':SCENE,'save_mode':SAVE_MODE,'semanticInputProfile':SEMANTIC,'stem':STEM,'source':manifest(candidate),'imports':manifest(imports),'source_delta_from_actual_r75_proof':{k:{'before':source[k],'after':None} for k in removed},'removed_only_from_independent_product_copy':sorted(removed),'production_script_pins':{k:candidate[k] for k in (VIEW,NEW_BRIDGE)},'engine_sha':ENGINE_SHA,'template_sha':TEMPLATE_SHA,'pck_inspect_sha':INSPECT_SHA,'original_r71_r75_unchanged':True,'no_fixture_in_product_source':True,'no_retired_r71_bridge':True,'actual_export':False,'browser':False,'push':False,'deploy':False}
 write(HERE/'source-files.json',candidate);write(HERE/'import-files.json',imports);write(HERE/'source-receipt.json',receipt)
 print(json.dumps(receipt,indent=2));print('SOURCE_RECEIPT_SHA',sha(HERE/'source-receipt.json'))
if __name__=='__main__':ensure()
