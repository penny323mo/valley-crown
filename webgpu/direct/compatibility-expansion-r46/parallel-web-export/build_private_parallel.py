#!/usr/bin/env python3
"""Future one isolated target-native proof then one private Web export.
Exact R38 source/import cache + exact R39 native replay + exact qualified
R45/R46 typed source. No old routes, saves, deployment, CI or public changes.
This tool is prepared but has NOT executed Godot or exported in this lane.
"""
import argparse,hashlib,importlib.util,json,math,os,re,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from inspect_pck import inspect_parallel
STEM='frontier-parallel-r46'
SCENE='res://frontier_r46_parallel_fronts_view.tscn'
PROFILE='vc-r46-parallel-fronts-six/1'
GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1'
MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
SAVE_MODE='fresh_only_codec_unqualified'
PRIOR_ROUTE='08c1d5f6c578f40a7a69a2d513fb29f7b527e72cf03fc2eab828c4052b11f3ba'
PRIOR_MODEL='035d863c3d3a2e5d8cba66a8162c6857616ee4d408d9320023575ede958dea15'
R39_BUILD='3cb8ba9451e624d4037ebc8098cf423b717e50b201aab481822c0bcc1ad0f6c1'
R39_PATCH='f6a5bc41bae6ffb65b1ecfa6b946a344c0b10bccae644893f13518ecc8e24b99'
R39_TRANSFORM_PINS={
 'frontier_r39_six_render_bridge.gd':'55f17801928bf59f90c64f608647385baf2814e2d79afdbd9c3a56854b6cd9b7',
 'frontier_r39_six_settlement_authority.gd':'1f577cb18d5d217b84e57921018d63fd57e213b243689eff8eb83296211d0ddc',
 'frontier_r39_six_stock_authority.gd':'5c35fc17b183f36ec878ff46771f58b69028f6acfd21004c4c641a6e2f75f294',
 'frontier_v37_food_access_view.gd':'fc7e54b386a365da7862d1bfed83bcf89e722ac3ea28a57bcae1514716a680e0',
}
R39_COPY_PINS={
 'frontier_r39_six_render_bridge.gd.uid':'e7635e74afe94eb612b59dd94506f20215c4f9e0a8d5b743d6e10a00f3f941bc',
 'frontier_r39_six_settlement_authority.gd.uid':'9adc71d2ac15417ab1e72ea9cf9b23ebcd4409a39c26a00b1a856b106d0d3e1c',
 'frontier_r39_six_stock_authority.gd.uid':'e75f9d204ee6ba034af173ef8dadf8e0f760ec002de56d61a97ba0ceeebd77ea',
 'r39_six_bridge_proof.gd':'4d6b45790aec9c6ce29e71bef86599093c45f511388d19e2cd082b1e6aa50d02',
 'r39_six_bridge_proof.gd.uid':'0c29b225dad18c4a24287befe9ada4f1402eea7da11a448e7e36786316884f37',
}
OLD_6P_PACK='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
OLD_4P_PACK='76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe'
GODOT_PIN='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_PIN='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
R38_SOURCE=(1833,'93c9ab6f83ffc72e0b1b4b442c69249102da6aff1a85a5213764396dbb6182dd')
R38_IMPORT=(458,'87def4e2a3ed90ef48d2fadfd4b3df58627513842f8fecd497e7bab346b9ff4d')
PROJECT_PIN='6886bb9d3549bb35b5dfd72630a34c993daff4bbb1cd857989b6b95d5e8db0bb'
EXPORT_PRESET_PIN='89d211e102cbc2d5173cc96cc3b7656f7b450240ac7411d2247fd0d67633cb26'
BASE_PINS={
 'frontier_v15_civic_crossroads_product_preview_view.gd':'42e5db3d64f4b0a484cdb6edc4aea9488118a3091b26c701241431ef2d561815',
 'frontier_v36_civic_crossroads_food_access_ai.gd':'e5d55c504b481840c8bdf4ac7ba81d9ddf1e1b49089db2786a60e626371b0fe4',
 'frontier_v37_food_access_legacy_slot_fence.gd':'03d270e25503ed3f277d3416995fd062c14c8c021b2cd218d5feacece2522982',
 'frontier_v9_pocket_player_pause.gd':'14008eb732bccc3e43ad9631a987fa96cf81eb09d7ac14c356c3b88163ab26dd',
 'frontier_v9_roster_preview_view.gd':'d42dc0c4fac532244a1ff89a91c0f5a8142511d6bec5f5b432a180257edffdc2',
 'frontier_realm_pause.gd':'0cdbe2ea0b4cc456020de6b349da1cd64e109c7ed6fc04e1fbef3b6e43a36c0e',
 'frontier_realm_save_flow.gd':'d18b0685f1dd47576432a46726645a0b2ddaae36224894a1eea038fd6f16351d',
 'frontier_team_view.gd':'3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3',
 'frontier_v21_crossroads_webgpu_bridge.gd':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b',
 'frontier_r39_six_render_bridge.gd':'55f17801928bf59f90c64f608647385baf2814e2d79afdbd9c3a56854b6cd9b7',
 'frontier_r39_six_settlement_authority.gd':'1f577cb18d5d217b84e57921018d63fd57e213b243689eff8eb83296211d0ddc',
 'frontier_r39_six_stock_authority.gd':'5c35fc17b183f36ec878ff46771f58b69028f6acfd21004c4c641a6e2f75f294',
 'frontier_v23_nonwood_stock_art_authority.gd':'937b9a63abfa3dcdf6abf536623dfe2fb1d255ca321d9cc04d7e44b3bff72229',
 'frontier_v37_food_access_scope.gd':'cc8ec3d45e98afa66e864d8b7ceb3c7d98e09f9367d4cd653c9cb38c3e999e2a',
 'frontier_v36_civic_crossroads_food_access_match_checkpoint.gd':'5c30c5c9896ea1a4930a50e0a72f5e2347348fa8666aa6bc0c04860a69daf160',
}
MODEL_PINS={
 'frontier_v45_civic_parallel_fronts_geometry_candidate.gd':'6c2a275dc31bc134e3f5302d21468b56d285dbeb2a63adfb5175e5bfeb3fa80a',
 'frontier_v45_civic_parallel_fronts_match_candidate.gd':'18572f4dcf3b3efe8863e7cc7222e4db952cada2aaaa33f2f63d8da494bd138e',
 'candidate-layout.json':'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557',
}
ROUTE_PINS={
 'proof_parallel_route_native.gd':'6d540fab37029436388238c2731b7d4aa083b348cd62a308010fb1f16b546917',
 'frontier_r46_parallel_fronts_pause.gd':'b21dc52280575a3a598dd3dc3855aa072d8abb9a9f7e39cf65bb8e754db1733a',
 'frontier_r46_parallel_fronts_view.tscn':'dbc038f15beeac5cf139c8894a5035f877b14f55206778bf9c3688bc570f0a98',
 'frontier_r46_parallel_fronts_view.gd':'454573c1fbed1d1eba1640ca97fc716541c8e74e01cccc1ee5a5266ce7c20a07',
 'frontier_r46_parallel_render_bridge.gd':'bf949724fc90a54c31ee1338eb683cc4ca77c9f46c87d4087a28efa41da6f0c2',
 'frontier_r46_parallel_stock_authority.gd':'1f31fc981aedf10083bc1610de5b70f8849219a9a0cae74b561577fc7a720b94',
 'frontier_r46_parallel_settlement_authority.gd':'b4a1e2e9bae0f6df0c41c4eb4612f2d488bd88cd294b625e78cda38b6811017a',
 'frontier_r46_parallel_fronts_slot_fence.gd':'91d760d6eb21391040bf6fd6f859e6ed32b4d6d9b73a3355ad56ea9204fe1f10',
 'frontier_r46_parallel_fronts_private.gd':'863f4bf68457012371e11bdae9156d36991ad8234584c3724b506a2fa4e93fa8',
 'frontier_r46_parallel_fronts_scope.gd':'059df562465bda0eb664e5c8244c18c8eccc4f0b569eec52c62ca87874504709',
 'frontier_r46_parallel_fronts_ai.gd':'b38621824b443088bfee2f6dfca6ff3af0f4668840e7f6ba935f775c5525aee7',
}
SOURCE_PINS={**MODEL_PINS,**ROUTE_PINS}

def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def claim(p,d):
 if sha(p)!=d:raise ValueError('exact SHA mismatch: '+str(p))

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('ambiguous source anchor '+a[:100])
 return s.replace(a,b,1)

def route_config(project,preset):
 # Exact old main scene replacement in disposable project only. Keep the
 # entire old export preset/license include list and original engine flags.
 project=once(project,'run/main_scene="res://frontier_v37_food_access_view.tscn"','run/main_scene="'+SCENE+'"')
 if 'candidate-layout.json' in preset or 'proof_parallel_route_native.gd' in preset:raise ValueError('preset unexpectedly modified')
 if 'variant/thread_support=false' not in preset or 'progressive_web_app/enabled=false' not in preset or 'script_export_mode=2' not in preset:raise ValueError('wrong Web preset')
 preset,n=re.subn(r'(?m)^include_filter="([^"\n]+)"$',r'include_filter="\1,candidate-layout.json"',preset)
 if n!=1:raise ValueError('include_filter anchor')
 preset,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',r'exclude_filter="\1,proof_parallel_route_native.gd,proof_parallel_route_native.gd.uid"',preset)
 if n!=1:raise ValueError('exclude_filter anchor')
 return project,preset

def validate_route(q):
 # Semantic proof invariants, not equal platform timing/FPS/byte sizes.
 # One actual target-engine scene proof must reach the same real 20 checks.
 if q.get('pass') is not True or q.get('checks')!=20 or q.get('failures')!=[]:raise ValueError('target native route checks not passed')
 m=q.get('mount',{});o=q.get('opening',{})
 for key in ['bound_controller','controller','entry','grand_controls','no_legacy_save_button','pause_mount','precinct','rebuild','storehouse','view_scope']:
  if m.get(key) is not True:raise ValueError('target mount '+key)
 if m.get('error')!='':raise ValueError('target mount error')
 for k,v in {'actors':27,'food_ore_rows':12,'geometry':GEOMETRY,'keeps':3,'map_hidden_violations':0,'model':MODEL,'session':1,'settlements':3,'stocks':30,'wood_rows':18}.items():
  if o.get(k)!=v:raise ValueError('target opening differs '+k)
 if not isinstance(o.get('tick'),int) or o['tick']<0 or q.get('end_tick')!=o['tick']+1:raise ValueError('target native tick proof')
 if not isinstance(o.get('wire_bytes'),int) or not 0<o['wire_bytes']<2*1024*1024:raise ValueError('target native wire budget')
 if o.get('camera_size')!=31.0 or not math.isclose(q.get('camera_after',0),27.9,abs_tol=.001):raise ValueError('target native camera proof')
 return {'checks':20,'opening':o,'mount':m,'end_tick':q['end_tick'],'camera_after':q['camera_after'],'failures':[],'pass':True}

def inputs(route,geometry,model,r39):
 prior=route/'actual-native-route-qualification.json';old=model/'actual-native-qualification.json'
 claim(prior,PRIOR_ROUTE);claim(old,PRIOR_MODEL)
 q=json.loads(prior.read_text());v=json.loads(old.read_text());validate_route(q)
 if q.get('engine')!='Godot 4.8.stable.official.6b1d9928d' or q.get('process_exit')!=0 or q.get('source_sha256')!=ROUTE_PINS:raise ValueError('prior actual R46 route provenance')
 if v.get('pass') is not True or v.get('process_exit')!=0 or v['native_setup'].get('model')!=MODEL or v['native_setup'].get('map')!=GEOMETRY or v.get('housing',{}).get('completed') is not True or v['housing'].get('ticks')!=151:raise ValueError('prior actual V45 model provenance')
 for k,d in MODEL_PINS.items():
  if v['source_sha256'].get(k)!=d:raise ValueError('prior model source tuple differs '+k)
 sources={name:route/name for name in ROUTE_PINS}
 for n in MODEL_PINS:sources[n]=(model if n=='frontier_v45_civic_parallel_fronts_match_candidate.gd' else geometry)/n
 for n,p in sources.items():claim(p,SOURCE_PINS[n])
 claim(r39/'build_private_web.py',R39_BUILD);claim(r39/'patch_bridge.py',R39_PATCH);claim(r39/'frontier_r39_six_render_bridge.gd',BASE_PINS['frontier_r39_six_render_bridge.gd'])
 for n,d in R39_COPY_PINS.items():claim(r39/n,d)
 return sources

def imported_r39(r39):
 # Exact reviewed source scripts only; avoid writing bytecode to input checkout.
 sys.path.insert(0,str(r39));sys.dont_write_bytecode=True
 if 'patch_bridge' in sys.modules:raise ValueError('ambiguous preloaded patch_bridge')
 spec=importlib.util.spec_from_file_location('exact_r39_build',r39/'build_private_web.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 if mod.SOURCE_PIN!=R38_SOURCE or mod.IMPORT_PIN!=R38_IMPORT or mod.GODOT_PIN!=GODOT_PIN or mod.TEMPLATE_PIN!=TEMPLATE_PIN or mod.PROJECT_PIN!=PROJECT_PIN:raise ValueError('R39 replay constants')
 return mod

def verify_pack_and_html(out):
 pack=out/(STEM+'.pck');pck_sha=sha(pack)
 if pck_sha in (OLD_4P_PACK,OLD_6P_PACK):raise ValueError('old pack unexpectedly reused')
 script_names=[n for n in SOURCE_PINS if n.endswith('.gd') and n!='proof_parallel_route_native.gd']
 proof=inspect_parallel(pack,SCENE,MODEL_PINS['candidate-layout.json'],script_names)
 html=(out/(STEM+'.html')).read_text()
 configs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html)
 if len(configs)!=1:raise ValueError('export HTML config absent')
 cfg=json.loads(configs[0]);fs=cfg.get('fileSizes',{})
 if cfg.get('executable')!=STEM or cfg.get('mainPack',STEM+'.pck')!=STEM+'.pck' or 'const GODOT_THREADS_ENABLED = false;' not in html or cfg.get('experimentalVK') is not False or fs.get(STEM+'.pck')!=pack.stat().st_size or fs.get(STEM+'.wasm')!=(out/(STEM+'.wasm')).stat().st_size:raise ValueError('export loader does not point to exact new standalone nonthreaded package')
 if 'frontier-six-r39' in html:raise ValueError('old pack stem in new generated HTML')
 proof['generated_html']={'sha256':sha(out/(STEM+'.html')),'executable':STEM,'mainPack':cfg.get('mainPack',STEM+'.pck'),'fileSizes':fs,'threads':False}
 return proof

def build(a):
 base=a.base.resolve();out=a.out.resolve();engine=a.godot.resolve();template=a.template.resolve();r39=a.r39.resolve();route=a.route.resolve();geometry=a.geometry.resolve();model=a.model.resolve()
 if out.exists() or any(out==p or p in out.parents or out in p.parents for p in [base,r39,route,geometry,model]):raise ValueError('new isolated output required; never reuse or modify existing project')
 sources=inputs(route,geometry,model,r39)
 claim(engine,GODOT_PIN);claim(template,TEMPLATE_PIN)
 mod=imported_r39(r39)
 if mod.manifest(base)!=R38_SOURCE or mod.manifest(base,True)!=R38_IMPORT:raise ValueError('exact original R38 source/import cache not admitted')
 out.mkdir(parents=True)
 with tempfile.TemporaryDirectory(prefix='vc-r46-private-native-web-') as temp:
  tmp=Path(temp);clone=tmp/'project';shutil.copytree(base,clone)
  claim(clone/'project.godot',PROJECT_PIN);claim(clone/'export_presets.cfg',EXPORT_PRESET_PIN)
  r39_pins=mod.patch(clone)
  if r39_pins!=R39_TRANSFORM_PINS:raise ValueError('exact R39 transformed source replay differs')
  for name,pin in R39_COPY_PINS.items():
   with (r39/name).open('rb') as src,(clone/name).open('xb') as dst:shutil.copyfileobj(src,dst)
   claim(clone/name,pin);r39_pins[name]=pin
  for n,d in BASE_PINS.items():claim(clone/n,d)
  for name,p in sources.items():
   with p.open('rb') as src,(clone/name).open('xb') as dst:shutil.copyfileobj(src,dst)
   claim(clone/name,SOURCE_PINS[name])
  p=clone/'project.godot';e=clone/'export_presets.cfg';old_p=sha(p);old_e=sha(e);project,preset=route_config(p.read_text(),e.read_text());p.write_text(project);e.write_text(preset)
  transformed={'project.godot':sha(p),'export_presets.cfg':sha(e)}
  data=tmp/'data';templates=data/'godot/export_templates/4.6.3.stable';templates.mkdir(parents=True);shutil.copyfile(template,templates/'web_nothreads_release.zip')
  cache=tmp/'cache';config=tmp/'config';cache.mkdir();config.mkdir()
  env=dict(os.environ,XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(config),XDG_CACHE_HOME=str(cache))
  # Single target-engine proof (no `--check-only` extra run). It exercises
  # real title callback, scene, actual bridge projection, native camera/pause.
  before=time.monotonic();log=out/'target-native-route.log'
  with log.open('x') as f:subprocess.run([str(engine),'--headless','--path',str(clone),'--script','res://proof_parallel_route_native.gd'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  lines=[line.split('R46_PARALLEL_ROUTE_PROOF ',1)[1] for line in log.read_text().splitlines() if 'R46_PARALLEL_ROUTE_PROOF ' in line]
  if len(lines)!=1:raise ValueError('exact route proof marker missing')
  raw=json.loads(lines[0]);proof=validate_route(raw)
  target={'schema':'vc-r46-target-native-route-qualification/1','actual_native':True,'engine_sha':GODOT_PIN,'process_exit':0,'scope':'actual isolated Godot4.6.3 native route/controls; no browser/export','prior_route_qualification_sha256':PRIOR_ROUTE,'prior_model_qualification_sha256':PRIOR_MODEL,'source_sha256':SOURCE_PINS,'base_source_sha256':BASE_PINS,'wall_seconds':round(time.monotonic()-before,3),'run_log_sha256':sha(log),**proof}
  qp=out/'target-native-qualification.json';qp.write_text(json.dumps(target,sort_keys=True,indent=2)+'\n')
  # The proof cannot mutate production source; also reject source drift in
  # isolated project prior to exporting exact same route (no second run).
  for n,d in {**SOURCE_PINS,**BASE_PINS,**transformed}.items():claim(clone/n,d)
  for n,d in r39_pins.items():claim(clone/n,d)
  with (out/'export.log').open('x') as f:subprocess.run([str(engine),'--headless','--path',str(clone),'--export-release','Web',str(out/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
  packed=verify_pack_and_html(out);pp=out/'packed-resource-proof.json';pp.write_text(json.dumps(packed,sort_keys=True,indent=2)+'\n')
  for n,d in {**SOURCE_PINS,**BASE_PINS,**transformed}.items():claim(clone/n,d)
  if mod.manifest(base)!=R38_SOURCE or mod.manifest(base,True)!=R38_IMPORT:raise ValueError('original source/import changed')
  outputs={f.name:{'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(out.glob(STEM+'.*')) if f.is_file()}
  required=[STEM+'.'+s for s in ['html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']]
  if sorted(outputs)!=sorted(required):raise ValueError('unexpected or missing Web export files')
  receipt={'schema':'vc-r46-private-parallel-native-export/1','stem':STEM,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'save_mode':SAVE_MODE,'private':True,'public':False,'actual_export':True,'browser':False,'main_scene':SCENE,'source_pins':SOURCE_PINS,'inherited_source_pins':BASE_PINS,'r39_transformed_source_pins':r39_pins,'transformed_project_pins':transformed,'prior_route_qualification_sha256':PRIOR_ROUTE,'prior_model_qualification_sha256':PRIOR_MODEL,'target_native_qualification_sha256':sha(qp),'packed_resource_proof_sha256':sha(pp),'r38_source_pin':R38_SOURCE,'r38_import_pin':R38_IMPORT,'r39_replay_script_sha256':R39_BUILD,'r39_patch_sha256':R39_PATCH,'tool_sha':GODOT_PIN,'template_sha':TEMPLATE_PIN,'native_proof_runs':1,'export_runs':1,'export_log_sha256':sha(out/'export.log'),'no_housing_override':True,'outputs':outputs}
  (out/'export-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');return receipt

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['base','r39','geometry','model','route','godot','template','out']:p.add_argument('--'+n,type=Path,required=True)
 print(json.dumps(build(p.parse_args()),indent=2))
