#!/usr/bin/env python3
"""One-shot actual private R75 Godot export. Default audit only."""
import argparse,sys,os,re,subprocess,time,shutil,json
from prepare import *
RUN=ROOT/'vc-r75-six-semantic-export-run'
PREP_SHA='3397ed136926ca006f032b7ba7a7578daa22b1949325d0b62d6631adb814743a'
REQUIRED=['frontier_r46_parallel_fronts_ai.gd','frontier_r46_parallel_fronts_pause.gd','frontier_r46_parallel_fronts_private.gd','frontier_r46_parallel_fronts_scope.gd','frontier_r46_parallel_fronts_slot_fence.gd','frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_render_bridge.gd','frontier_r46_parallel_settlement_authority.gd','frontier_r46_parallel_stock_authority.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r75_six_semantic_context_bridge.gd']
def audit():
 p=HERE/'source-receipt.json';assert sha(p)==PREP_SHA
 r=json.loads(p.read_text());assert r['no_fixture_in_product_source'] and r['semanticInputProfile']==SEMANTIC
 proof_audit();source=rows(DEST/'project');imports=rows(DEST/'project','imports')
 assert source==json.loads((HERE/'source-files.json').read_text()) and imports==json.loads((HERE/'import-files.json').read_text())
 assert manifest(source)==r['source'] and manifest(imports)==r['imports']
 assert all(source[n]==h for n,h in r['production_script_pins'].items())
 assert FIXTURE not in source and OLD_BRIDGE not in source and all(n in source for n in REQUIRED)
 return r,source,imports
def inspect_output(path):
 # Only exact pinned official PCK directory reader, no extraction or execution.
 sys.dont_write_bytecode=True
 sys.path.insert(0,str(PCK_INSPECT.parent))
 from inspect_pck import inspect_parallel,Pack
 pack=path/(STEM+'.pck');packsha=sha(pack);assert packsha!=OLD_PACK_SHA
 result=inspect_parallel(pack,SCENE,LAYOUT_SHA,REQUIRED)
 p=Pack(pack)
 assert not any('frontier_r71_six_semantic_render_bridge' in k for k in p.entries),'retired R71 bridge present'
 assert not any(Path(k).name.startswith(('proof','r39_six_bridge_proof')) and Path(k).suffix in ('.gd','.uid','.gdc','.remap') for k in p.entries)
 # Compiled derived view must differ from actual previously exported R71.
 old_view='c11bd42ea9a11872e7b8c74e2493c20763d0f11d23775a47859013870c1178dd'
 assert result['compiled_scripts']['frontier_r46_parallel_fronts_view.gd']['sha256']!=old_view
 assert result['compiled_scripts']['frontier_r75_six_semantic_context_bridge.gd']['bytes']>0
 html=path/(STEM+'.html');text=html.read_text();configs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',text)
 assert len(configs)==1;cfg=json.loads(configs[0]);fs=cfg.get('fileSizes',{})
 assert cfg.get('executable')==STEM and cfg.get('mainPack',STEM+'.pck')==STEM+'.pck' and 'const GODOT_THREADS_ENABLED = false;' in text and cfg.get('experimentalVK') is False
 assert fs.get(STEM+'.pck')==pack.stat().st_size and fs.get(STEM+'.wasm')==(path/(STEM+'.wasm')).stat().st_size
 assert 'frontier-parallel-r46' not in text and 'frontier-parallel-r71' not in text
 result.update({'schema':'vc-r75-packed-semantic-context-resource-proof/1','pack_sha256':packsha,'semanticInputProfile':SEMANTIC,'new_compiled_semantic_bridge':True,'old_compiled_derived_view_rejected':True,'no_proof_scripts':True,'no_retired_r71_bridge':True,'generated_html':{'sha256':sha(html),'executable':STEM,'mainPack':cfg.get('mainPack',STEM+'.pck'),'fileSizes':fs,'threads':False}})
 return result
def execute(r,source,imports):
 assert not RUN.exists(),'One-shot isolated export only. Existing run requires new distinct source/review, never delete or rerun.'
 frozen=rows(DEST/'project','all');prior_proof_files=rows(PROOF/'project','all');original=rows(FROZEN,'all')
 RUN.mkdir();project=RUN/'project';shutil.copytree(DEST/'project',project,copy_function=shutil.copy2)
 assert rows(project,'all')==frozen
 for k in frozen:
  a,b=(DEST/'project'/k).stat(),(project/k).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
 for n in ('config','cache','data','generated'):(RUN/n).mkdir()
 templates=RUN/'data/godot/export_templates/4.6.3.stable';templates.mkdir(parents=True)
 shutil.copy2(TEMPLATE,templates/'web_nothreads_release.zip');assert sha(templates/'web_nothreads_release.zip')==TEMPLATE_SHA
 env=dict(os.environ,XDG_CONFIG_HOME=str(RUN/'config'),XDG_DATA_HOME=str(RUN/'data'),XDG_CACHE_HOME=str(RUN/'cache'))
 log=RUN/'export.log';begin=time.monotonic()
 with log.open('x') as fh:
  proc=subprocess.run([str(ENGINE),'--headless','--path',str(project),'--export-release','Web',str(RUN/'generated'/(STEM+'.html'))],stdout=fh,stderr=subprocess.STDOUT,env=env,timeout=240)
 (RUN/'export.exit').write_text(str(proc.returncode)+'\n')
 text=log.read_text(errors='replace');assert proc.returncode==0 and not re.search(r'(?im)^(SCRIPT ERROR|ERROR):',text),'Actual export HOLD'
 post=rows(project);assert all(post.get(k)==v for k,v in source.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in source for k in set(post)-set(source))
 assert rows(project,'imports')==imports
 assert rows(DEST/'project','all')==frozen and rows(PROOF/'project','all')==prior_proof_files and rows(FROZEN,'all')==original
 packed=inspect_output(RUN/'generated');packsha=packed['pack_sha256']
 # Content address immutable produced package; stem retained inside Godot loader.
 content=RUN/('content-'+packsha);(RUN/'generated').rename(content)
 (RUN/'packed-resource-proof.json').write_text(json.dumps(packed,sort_keys=True,indent=2)+'\n')
 result={'schema':'vc-r75-private-parallel-native-export/1','actual_export':True,'private':True,'public':False,'export_runs':1,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'main_scene':SCENE,'save_mode':SAVE_MODE,'semanticInputProfile':SEMANTIC,'stem':STEM,'content_dir':content.name,'outputs':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(content.iterdir()) if p.is_file()},'pack_sha256':packsha,'packed_resource_proof_sha256':sha(RUN/'packed-resource-proof.json'),'target_native_proof_sha256':PROOF_SHA,'prior_native_proof_sha256':PRIOR_SHA,'source_audit_sha256':PREP_SHA,'source':manifest(source),'source_after_export':manifest(post),'imports':manifest(imports),'added_uid_pins':{k:post[k] for k in set(post)-set(source)},'source_sha256':{k:post[k] for k in REQUIRED},'tool_sha':ENGINE_SHA,'template_sha':TEMPLATE_SHA,'export_log_sha256':sha(log),'wall_seconds':round(time.monotonic()-begin,3),'frozen_ancestors_unchanged':True,'no_fixture_in_product_pack':True,'post_export_native_qualification_required':True,'browser':False,'push':False,'deploy':False}
 (RUN/'export-receipt.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,indent=2));print('EXPORT_RECEIPT_SHA',sha(RUN/'export-receipt.json'))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');args=ap.parse_args()
 r,s,i=audit()
 if args.execute:execute(r,s,i)
 else:print(json.dumps({'audit':'PASS','source':manifest(s),'imports':manifest(i),'actual_export':False,'expected_stem':STEM,'run_path':str(RUN),'semanticInputProfile':SEMANTIC},indent=2))
