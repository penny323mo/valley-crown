#!/usr/bin/env python3
"""Independent exact R88 6P native source, one later root Web export.
No stage/browser/push. --prepare is source-only; --execute explicit actual export."""
from pathlib import Path
import argparse,hashlib,json,shutil,os,re,subprocess,sys,time
ROOT=Path('/workspace/scratch/539b1a9434de')
HERE=Path(__file__).resolve().parent
BASE=ROOT/'vc-r84-six-paid-production-native-candidate-source'
PROOF=ROOT/'vc-r84-six-paid-production-native-proof'
DEST=ROOT/'vc-r88-six-integrated-native-export-source'
RUN=ROOT/'vc-r88-six-integrated-native-export-run'
CAM=Path('/tmp/vc-r86-prep/tactical-camera')
ENGINE=Path('/tmp/vc-r32-work/pack/godot')
TEMPLATE=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
INSPECT=Path('/tmp/vc-r46-prep/parallel-web-export/inspect_pck.py')
PROOF_SHA='e06c60cae50e628b92478601b483f870a8aceb70e27b88fa4aa983a94960b7a8'
OLD_PACK='2afcbb620ca628bd7c73783c1cdd545fa11bf5463a2ac036588ac20260aa1cce'
VIEW='frontier_r46_parallel_fronts_view.gd'
CAMERA='frontier_r86_tactical_camera.gd'
AUTHORITY='frontier_r46_parallel_settlement_authority.gd'
BRIDGE='frontier_r75_six_semantic_context_bridge.gd'
STEM='frontier-parallel-r88-integrated'
SCENE='res://frontier_r46_parallel_fronts_view.tscn'
PROFILE='vc-r46-parallel-fronts-six/1';GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';SEMANTIC='vc-r73-six-semantic-context/1';MODE='fresh_only_codec_unqualified'
PIN={BASE/'source-receipt.json':'59c78ed2914a981add6b863f5be22e7f70bb0f98ae9c3e6f2510af861279b6ab',PROOF/'actual-native-receipt.json':PROOF_SHA,PROOF/'native.log':'d175443896ab96b9f16dd32e28c31713c6914a420dac8389b7639e8f7fa2ada5',CAM/'source-receipt.json':'1506e7a2d3305d89c442b0fa8a85303e636fdc9c76930f8547544cfe6ab2392b',ENGINE:'f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3',TEMPLATE:'1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9',INSPECT:'e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'}
REQUIRED=['frontier_r46_parallel_fronts_ai.gd','frontier_r46_parallel_fronts_pause.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_scope.gd','frontier_r46_parallel_fronts_slot_fence.gd',VIEW,'frontier_r46_parallel_render_bridge.gd',AUTHORITY,'frontier_r46_parallel_stock_authority.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd',BRIDGE,CAMERA]
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def rows(root,mode='source'):
 d={}
 for p in root.rglob('*'):
  assert not p.is_symlink()
  if not p.is_file():continue
  r=p.relative_to(root)
  if mode=='imports' and r.parts[:2]!=('.godot','imported'):continue
  if mode=='source' and any(q.startswith('.') for q in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def ancestor():
 for p,h in PIN.items():assert sha(p)==h,p
 a=json.loads((PROOF/'actual-native-receipt.json').read_text());assert a['pass'] and a['actual_native_run'] and a['source_and_ancestor_unchanged'] and a['actual']['actual_both_paid_completed'] and not a['errors']
 source=rows(BASE/'project');imports=rows(BASE/'project','imports');assert source==json.loads((BASE/'source-files.json').read_text()) and imports==json.loads((BASE/'import-files.json').read_text())
 q=json.loads((CAM/'source-receipt.json').read_text());c=q['modes']['six'];assert sha(BASE/'project'/VIEW)==c['input_sha256'] and sha(CAM/'six'/VIEW)==c['output_sha256'] and sha(CAM/CAMERA)==q['helper_sha256']
 return source,imports,rows(BASE/'project','all')
def prepare():
 assert not DEST.exists()
 source,imports,allfiles=ancestor();DEST.mkdir();p=DEST/'project';shutil.copytree(BASE/'project',p,copy_function=shutil.copy2);assert rows(p,'all')==allfiles
 assert all((BASE/'project'/n).stat().st_ino!=(p/n).stat().st_ino for n in allfiles)
 shutil.copy2(CAM/'six'/VIEW,p/VIEW);shutil.copy2(CAM/CAMERA,p/CAMERA)
 cand=rows(p);assert set(cand)-set(source)=={CAMERA} and all(cand[k]==v for k,v in source.items() if k!=VIEW) and cand[VIEW]!=source[VIEW] and rows(p,'imports')==imports and rows(BASE/'project','all')==allfiles
 assert not any(k.startswith('proof') and k.endswith('.gd') for k in cand)
 write(DEST/'source-files.json',cand);write(DEST/'import-files.json',imports)
 r={'schema':'vc-r88-six-integrated-native-export-source/1','private':True,'public':False,'actual_export':False,'actual_native_r84_proof_sha256':PROOF_SHA,'actual_native_r83_proof_sha256':'02c5068cd39d32ee635e1f8e1f5f9da05395e1acf047980f60980f74744b68fa','source':manifest(cand),'imports':manifest(imports),'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'main_scene':SCENE,'semanticInputProfile':SEMANTIC,'save_mode':MODE,'stem':STEM,'native_production_profile':'vc-r84-six-paid-production-art/1','native_storehouse_profile':'vc-r83-six-paid-storehouse-art/1','camera_source_only_until_postproof':True,'source_pins':{k:cand[k] for k in REQUIRED},'no_fixture':True,'prior_r84_source_preserved':True}
 write(DEST/'source-receipt.json',r);print('R88 native source only',DEST,sha(DEST/'source-receipt.json'),r['source'])
def audit():
 ancestor();r=json.loads((DEST/'source-receipt.json').read_text());source=rows(DEST/'project');imports=rows(DEST/'project','imports')
 assert source==json.loads((DEST/'source-files.json').read_text()) and imports==json.loads((DEST/'import-files.json').read_text())
 assert manifest(source)==r['source'] and manifest(imports)==r['imports'] and r['actual_native_r84_proof_sha256']==PROOF_SHA and all(source[k]==h for k,h in r['source_pins'].items()) and r['no_fixture']
 return r,source,imports
def inspect_output(path):
 sys.dont_write_bytecode=True;sys.path.insert(0,str(INSPECT.parent))
 from inspect_pck import inspect_parallel,Pack
 pack=path/(STEM+'.pck');digest=sha(pack);assert digest!=OLD_PACK and pack.open('rb').read(4)==b'GDPC'
 result=inspect_parallel(pack,SCENE,'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557',REQUIRED)
 p=Pack(pack);assert not any(Path(k).name.startswith(('proof','r39_six_bridge_proof')) and Path(k).suffix in ('.gd','.uid','.gdc','.remap') for k in p.entries)
 prior=json.loads((ROOT/'vc-r75-six-semantic-export-run/packed-resource-proof.json').read_text())['compiled_scripts'];curr=result['compiled_scripts']
 assert all(curr[k]['sha256']!=prior[k]['sha256'] for k in (VIEW,AUTHORITY)) and CAMERA in curr and curr[CAMERA]['bytes']>0
 html=path/(STEM+'.html');text=html.read_text();cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',text)[0]);assert cfg['executable']==STEM and cfg.get('mainPack',STEM+'.pck')==STEM+'.pck' and cfg['fileSizes'][STEM+'.pck']==pack.stat().st_size and 'const GODOT_THREADS_ENABLED = false;' in text
 result.update({'schema':'vc-r88-six-integrated-packed-resource-proof/1','pack_sha256':digest,'semanticInputProfile':SEMANTIC,'new_native_production_authority':True,'new_compiled_tactical_camera':True,'no_proof_scripts':True,'generated_html':{'sha256':sha(html),'executable':STEM,'mainPack':STEM+'.pck','fileSizes':cfg['fileSizes'],'threads':False}})
 return result
def execute():
 r,source,imports=audit();assert not RUN.exists(),'only one new exact export'
 frozen=rows(DEST/'project','all');RUN.mkdir();p=RUN/'project';shutil.copytree(DEST/'project',p,copy_function=shutil.copy2);assert rows(p,'all')==frozen
 for n in ('config','cache','data','generated'):(RUN/n).mkdir()
 td=RUN/'data/godot/export_templates/4.6.3.stable';td.mkdir(parents=True);shutil.copy2(TEMPLATE,td/'web_nothreads_release.zip');assert sha(td/'web_nothreads_release.zip')==PIN[TEMPLATE]
 env=dict(os.environ,XDG_CONFIG_HOME=str(RUN/'config'),XDG_DATA_HOME=str(RUN/'data'),XDG_CACHE_HOME=str(RUN/'cache'))
 # Check-only exact combined native view before invoking export once.
 with (RUN/'check-only.log').open('x') as f:
  ch=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--check-only','--script','res://'+VIEW],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=60)
 (RUN/'check-only.exit').write_text(str(ch.returncode)+'\n');assert ch.returncode==0 and not re.search(r'(?im)^(SCRIPT ERROR|ERROR):',(RUN/'check-only.log').read_text(errors='replace'))
 start=time.monotonic()
 with (RUN/'export.log').open('x') as f:
  done=subprocess.run([str(ENGINE),'--headless','--path',str(p),'--export-release','Web',str(RUN/'generated'/(STEM+'.html'))],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=240)
 (RUN/'export.exit').write_text(str(done.returncode)+'\n');assert done.returncode==0 and not re.search(r'(?im)^(SCRIPT ERROR|ERROR):',(RUN/'export.log').read_text(errors='replace'))
 post=rows(p);assert all(post.get(k)==h for k,h in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(post)-set(source)) and rows(p,'imports')==imports and rows(DEST/'project','all')==frozen
 packed=inspect_output(RUN/'generated');digest=packed['pack_sha256'];content=RUN/('content-'+digest);(RUN/'generated').rename(content);write(RUN/'packed-resource-proof.json',packed)
 er={'schema':'vc-r88-private-parallel-integrated-export/1','actual_export':True,'private':True,'public':False,'export_runs':1,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'main_scene':SCENE,'save_mode':MODE,'semanticInputProfile':SEMANTIC,'stem':STEM,'content_dir':content.name,'outputs':{f.name:{'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(content.iterdir()) if f.is_file()},'pack_sha256':digest,'packed_resource_proof_sha256':sha(RUN/'packed-resource-proof.json'),'target_native_proof_sha256':PROOF_SHA,'prior_native_proof_sha256':r['actual_native_r83_proof_sha256'],'source_audit_sha256':sha(DEST/'source-receipt.json'),'source':manifest(source),'source_after_export':manifest(post),'imports':manifest(imports),'source_sha256':{k:post[k] for k in REQUIRED},'post_export_native_qualification_required':True,'wall_seconds':round(time.monotonic()-start,3),'browser':False,'push':False,'deploy':False}
 write(RUN/'export-receipt.json',er);print('ACTUAL R88 EXPORT',digest,'receipt',sha(RUN/'export-receipt.json'))
if __name__=='__main__':
 p=argparse.ArgumentParser();a=p.add_mutually_exclusive_group(required=True);a.add_argument('--prepare',action='store_true');a.add_argument('--execute',action='store_true');a.add_argument('--audit',action='store_true');q=p.parse_args()
 if q.prepare:prepare()
 elif q.execute:execute()
 else:print('AUDIT',audit()[0])
