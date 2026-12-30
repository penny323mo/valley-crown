#!/usr/bin/env python3
"""Future ONE exact R53 target Godot Web export, only after actual R55 native qualification.
No host/stage/publish; no retries; native proof prerequisites fail closed."""
from pathlib import Path
import argparse,json,os,re,subprocess,shutil
from prepare_target import BASE,OUT,ENGINE,TEMPLATE,ENGINE_SHA,TEMPLATE_SHA,SCENE,MODEL_SHA,R49_SHA,R53_PINNED,PROOF,prepare,audit,rows,manifest,sha,claim,need
from qualify_once import verify_actual
from inspect_spacing_pck import inspect_spacing
STEM='frontier-spacing-three-r55'
OLD={'76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b','dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00'}
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd',PROOF]
REQUIRED=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_team_match.gd',*R53_PINNED]
OUTPUT={STEM+'.'+x for x in ['html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']}
def configure(project):
 f=project/'project.godot';s=f.read_text();old='run/main_scene="res://frontier_v37_food_access_view.tscn"';need(s.count(old)==1,'exact original main-scene config');f.write_text(s.replace(old,'run/main_scene="'+SCENE+'"'))
 f=project/'export_presets.cfg';s=f.read_text();need(all(x in s for x in ('variant/thread_support=false','progressive_web_app/enabled=false','script_export_mode=2','export_filter="all_resources"')),'exact nonthreaded original preset')
 need(not any(x in s for x in EXCLUDED),'already changed preset')
 extra=','.join(k+suffix for k in EXCLUDED for suffix in ('','.uid'))
 s,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',lambda m:'exclude_filter="'+m.group(1)+','+extra+'"',s)
 need(n==1,'exact exclude filter anchor');f.write_text(s)
 return {'project.godot':sha(project/'project.godot'),'export_presets.cfg':sha(f)}
def verify_qualification(base,target,expected,patch,imports):
 path=target/'native-qualification'/'actual-native-route-proof.json'
 q=json.loads(path.read_text());need(q.get('schema')=='vc-r55-actual-spacing-three-native-qualification/1' and q.get('pass') is True and q.get('native_run') is True and q.get('process_exit')==0 and q.get('engine_sha256')==ENGINE_SHA and q.get('model_source_sha256')==MODEL_SHA and q.get('traffic_source_sha256')==R49_SHA and q.get('source_patch')==patch and q.get('target_source')==list(manifest(expected)) and q.get('target_imports')==list(manifest(imports)),'exact actual new native qualification missing')
 claim(target/'target-receipt.json',q['target_receipt_sha256']);claim(target/'native-qualification'/'native.log',q['run_log_sha256'])
 verify_actual(q['route']);return path,q
def export(base,target,out,scratch):
 original,imports,patch,expected=audit(base);prior_path,prior=verify_qualification(base,target,expected,patch,imports)
 need(not out.exists() and not scratch.exists() and out.parent.is_dir() and scratch.parent.is_dir() and shutil.disk_usage(out.parent).free>=180*1024*1024 and shutil.disk_usage(scratch.parent).free>=300*1024*1024,'fresh path or insufficient disk')
 need(out.resolve()!=scratch.resolve() and out.resolve() not in scratch.resolve().parents and scratch.resolve() not in out.resolve().parents,'isolated export and scratch')
 prepare(base,scratch);project=scratch/'project';config=configure(project)
 before={**expected,**config}
 need(rows(project)==before and rows(project,True)==imports,'preexport exact transformed source')
 out.mkdir();data=scratch/'data';cache=scratch/'cache';cfg=scratch/'config';templates=data/'godot/export_templates/4.6.3.stable';templates.mkdir(parents=True);cache.mkdir();cfg.mkdir()
 # Read-only template exact link. No editor/import or system-wide template install.
 os.link(TEMPLATE,templates/'web_nothreads_release.zip')
 env=dict(os.environ,XDG_DATA_HOME=str(data),XDG_CACHE_HOME=str(cache),XDG_CONFIG_HOME=str(cfg))
 log=out/'export.log'
 with log.open('x') as f:subprocess.run([str(ENGINE),'--headless','--path',str(project),'--export-release','Web',str(out/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
 need(not re.search(r'(?m)^(SCRIPT ERROR|ERROR):',log.read_text()),'actual export error')
 after=rows(project);need(all(after.get(k)==v for k,v in before.items()) and all(k.endswith('.gd.uid') and k.removesuffix('.uid') in before for k in set(after)-set(before)) and rows(project,True)==imports,'export changed source/imports')
 need(rows(base)==original and rows(base,True)==imports,'original source/import modification')
 pack=out/(STEM+'.pck');need(sha(pack) not in OLD,'old native pack reused')
 packed=inspect_spacing(pack,SCENE,REQUIRED,EXCLUDED)
 packed['schema']='vc-r55-packed-native-spacing-three-resource-proof/1'
 h=(out/(STEM+'.html')).read_text();m=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',h);need(len(m)==1,'actual HTML config')
 c=json.loads(m[0]);sizes=c.get('fileSizes',{})
 need(c.get('executable')==STEM and c.get('mainPack',STEM+'.pck')==STEM+'.pck' and 'const GODOT_THREADS_ENABLED = false;' in h and c.get('experimentalVK') is False and not c.get('serviceWorker') and c.get('gdextensionLibs')==[] and sizes.get(STEM+'.pck')==pack.stat().st_size and sizes.get(STEM+'.wasm')==(out/(STEM+'.wasm')).stat().st_size,'actual exact no-threads boot config')
 js=(out/(STEM+'.js')).read_text()
 need(all(x in js for x in ('Engine.load = function (basePath, size)','loadPromise = preloader.loadPromise(`${loadPath}.wasm`, size, true);','promise.then(function (response)','const cloned = new Response(response.clone().body','initPromise = doInit(loadPromise);',"this.persistentPaths = parse('persistentPaths', this.persistentPaths);")),'actual retained-response Engine contract missing')
 files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in out.glob(STEM+'.*') if p.is_file()};need(set(files)==OUTPUT,'actual exact export closure')
 packed['generated_html']={'sha256':sha(out/(STEM+'.html')),'fileSizes':sizes,'retained_response_clone_verified':True}
 (out/'packed-resource-proof.json').write_text(json.dumps(packed,sort_keys=True,indent=2)+'\n')
 shutil.copyfile(prior_path,out/'actual-native-qualification.json')
 record={'schema':'vc-r55-private-native-spacing-three-export/1','actual_export':True,'browser':False,'public':False,'private':True,'export_runs':1,
  'actual_native_proof_sha256':sha(prior_path),'actual_native_log_sha256':prior['run_log_sha256'],'target_source':list(manifest(expected)),'target_imports':list(manifest(imports)),
  'model_source_sha256':MODEL_SHA,'source_patch':patch,'engine_sha256':ENGINE_SHA,'template_sha256':TEMPLATE_SHA,'main_scene':SCENE,'stem':STEM,'save_mode':'fresh_only_codec_unqualified',
  'transformed_config_pins':config,'outputs':files,'packed_resource_proof_sha256':sha(out/'packed-resource-proof.json'),'export_log_sha256':sha(log)}
 (out/'export-receipt.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print(json.dumps(record,indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--base',type=Path,default=BASE);ap.add_argument('--target',type=Path,default=OUT);ap.add_argument('--out',type=Path,default=Path('/tmp/vc-r55-native-four-export'));ap.add_argument('--scratch',type=Path,default=Path('/tmp/vc-r55-native-four-export-source'));q=ap.parse_args()
 export(q.base,q.target,q.out,q.scratch)
