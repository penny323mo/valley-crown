#!/usr/bin/env python3
"""Future ONE exact private export from verified R51 native proof-equivalent
source. No actual export performed by this recipe's preparation. No repo,
old pack, active site or deployment changes. Never reruns native proof."""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,tempfile
from pathlib import Path
from inspect_spacing_pck import inspect_spacing
HERE=Path(__file__).resolve().parent
PINS_SHA='84261b0b1509c106463a2c8802e114e01d99bbf7306031dfc990f39d038cad35'
STEM='frontier-spacing-r52'
SCENE='res://frontier_r51_spacing_view.tscn'
PROFILE='vc-r51-spacing-four/1'
GEOMETRY='v15_civic_crossroads_4p_geometry_v1'
MODEL='vc-r50-timber-reserved-contacts/1'
NATIVE_MODEL='v17_civic_crossroads_timber_model_4p_v1'
SAVE_MODE='fresh_only_codec_unqualified'
OLD_PACKS={'76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'}
EXCLUDED=['frontier_r48_timber_worker_spacing_candidate.gd','proof_r48_timber_worker_spacing.gd','proof_r49_timber_native_traffic.gd','proof_r50_timber_reserved_contacts.gd','proof_r51_spacing_native_route.gd','r39_six_bridge_proof.gd']
PACK_SCRIPTS=['frontier_r49_timber_native_traffic_candidate.gd','frontier_r50_timber_reserved_contacts_candidate.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_entry.gd','frontier_r51_spacing_pause.gd','frontier_r51_spacing_render_bridge.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_slot_fence.gd','frontier_r51_spacing_view.gd','frontier_v15_civic_crossroads_geometry.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_team_match.gd']
OUTPUT_NAMES={STEM+'.'+s for s in ['html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']}
R39_TRANSFORM=['frontier_v37_food_access_view.gd','frontier_r39_six_render_bridge.gd','frontier_r39_six_settlement_authority.gd','frontier_r39_six_stock_authority.gd']
R39_COPY=['frontier_r39_six_render_bridge.gd.uid','frontier_r39_six_settlement_authority.gd.uid','frontier_r39_six_stock_authority.gd.uid','r39_six_bridge_proof.gd','r39_six_bridge_proof.gd.uid']

def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def claim(p,d):
 if Path(p).is_symlink() or not Path(p).is_file() or sha(p)!=d:raise ValueError('exact SHA mismatch: '+str(p))
def pins():
 claim(HERE/'source-pins.json',PINS_SHA);return json.loads((HERE/'source-pins.json').read_text())
def rows(root,imported=False):
 d={}
 for p in root.rglob('*'):
  if p.is_symlink():raise ValueError('source symlink '+str(p))
  if not p.is_file():continue
  r=p.relative_to(root)
  if imported:
   if not str(r).startswith('.godot/imported/'):continue
  elif any(x.startswith('.') for x in r.parts):continue
  d[str(r)]=sha(p)
 return d
def manifest(d):return [len(d),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(d.items())).encode()).hexdigest()]
def validate_actual_route(q):
 if q.get('engine')!='Godot 4.6.3.stable.official.7d41c59c4' or q.get('process_exit')!=0 or q.get('pass') is not True or q.get('failures')!=[]:raise ValueError('actual R51 native qualification absent')
 m=q.get('mount',{});o=q.get('opening',{});paid=q.get('paid',{});move=q.get('move',{})
 for key in ('bound_controller','controller','entry','grand_controls','no_legacy_save_button','pause_mount','precinct','rebuild','storehouse','view_scope'):
  if m.get(key) is not True:raise ValueError('route mount '+key)
 if m.get('error')!='':raise ValueError('actual mount error')
 for key,val in {'actors':18,'keeps':2,'stocks':20,'map_violations':0,'camera':31.0,'tick':1,'wire_bytes':275621}.items():
  if o.get(key)!=val:raise ValueError('actual opening '+key)
 for key,val in {'before':[115,110,24],'after':[115,40,24],'builder':1,'site':3,'plot':[71,-9],'spawned':37,'owned_overlap_ticks':0,'end_tick':274,'train_before':[147,104,56]}.items():
  if paid.get(key)!=val:raise ValueError('actual paid '+key)
 if move!={'from':[71,-6],'goal':[66,-11],'actual':[66,-11],'owned_overlap_ticks':0}:raise ValueError('actual movement proof mismatch')
def source_equivalence(base,proof_project,route_receipt,route_log,r50_log,r39):
 p=pins()
 claim(route_receipt,p['actual_r51_receipt_sha256']);claim(route_log,p['actual_r51_run_log_sha256']);claim(r50_log,p['actual_r50_receipt_log_sha256'])
 claim(r39/'build_private_web.py',p['r39_build_sha256']);claim(r39/'patch_bridge.py',p['r39_patch_sha256'])
 q=json.loads(route_receipt.read_text());validate_actual_route(q)
 raw=[ln.split('R51_SPACING_ROUTE_PROOF ',1)[1] for ln in route_log.read_text().splitlines() if 'R51_SPACING_ROUTE_PROOF ' in ln]
 if len(raw)!=1 or any(q.get(k)!=v for k,v in json.loads(raw[0]).items()):raise ValueError('actual R51 receipt/log mismatch')
 if q.get('run_log_sha256')!=p['actual_r51_run_log_sha256'] or q.get('model_source_sha256')!=p['added']['frontier_r50_timber_reserved_contacts_candidate.gd'] or q.get('source_sha256')!={k:v for k,v in p['added'].items() if k.startswith(('frontier_r51_spacing_','proof_r51_spacing_'))}:raise ValueError('actual proof exact source tuple mismatch')
 r50=json.loads(r50_log.read_text().splitlines()[-1])
 if r50.get('failures')!=[] or r50.get('candidate_owned_overlap_count')!=0 or not r50.get('baseline_overlap_tick13') or r50.get('candidate_overlap_tick13') or len(r50.get('throughput_hold_samples',[]))!=5 or len(r50.get('deposits',[]))!=4 or not all(x['baseline']==[168,208,104] and x['candidate']==[160,192,104] for x in r50['deposits']):raise ValueError('R50 actual model proof mismatch')
 a=rows(base);ai=rows(base,True)
 # Whole-tree actual R51 proof source/import equivalence was measured
 # independently at recipe preparation and pinned. If the original proof
 # clone survives, recheck it. Otherwise reconstruct its exact manifest
 # from original R38 and the bundled byte-identical added source closure.
 if manifest(a)!=p['r38_source'] or manifest(ai)!=p['r38_imports']:raise ValueError('original R38 source/import manifest mismatch')
 expected=a.copy()
 for k,v in p['changed'].items():
  if expected.get(k)!=v['before']:raise ValueError('base changed-source anchor mismatch')
  expected[k]=v['after']
 for k,v in p['added'].items():
  if k in expected:raise ValueError('unexpected original added source')
  expected[k]=v
  if k not in R39_TRANSFORM and k not in R39_COPY:claim(HERE/'exact-proof-added'/k,v)
 if p['removed'] or manifest(expected)!=p['actual_r51_source'] or manifest(ai)!=p['actual_r51_imports']:raise ValueError('pinned actual R51 source/import reconstruction mismatch')
 if proof_project is not None:
  if rows(proof_project)!=expected or rows(proof_project,True)!=ai:raise ValueError('actual R51 proof project no longer matches recorded exact manifest')
 return p,expected,q

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('exact source anchor mismatch '+a[:100])
 return s.replace(a,b,1)
def route_config(project,preset):
 project=once(project,'run/main_scene="res://frontier_v37_food_access_view.tscn"','run/main_scene="'+SCENE+'"')
 if 'variant/thread_support=false' not in preset or 'progressive_web_app/enabled=false' not in preset or 'script_export_mode=2' not in preset or 'export_filter="all_resources"' not in preset:raise ValueError('wrong original export preset')
 for n in EXCLUDED:
  if n in preset:raise ValueError('preset already modified')
 extra=','.join(n+suffix for n in EXCLUDED for suffix in ('','.uid'))
 preset,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',lambda m:'exclude_filter="'+m.group(1)+','+extra+'"',preset)
 if n!=1:raise ValueError('exclude_filter anchor')
 return project,preset

def verify_pack_and_html(out):
 pack=out/(STEM+'.pck');ph=sha(pack)
 if ph in OLD_PACKS:raise ValueError('old native pack reused')
 proof=inspect_spacing(pack,SCENE,PACK_SCRIPTS,EXCLUDED)
 html=(out/(STEM+'.html')).read_text()
 cfgs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html)
 if len(cfgs)!=1:raise ValueError('actual HTML config unavailable')
 cfg=json.loads(cfgs[0]);sizes=cfg.get('fileSizes',{})
 if cfg.get('executable')!=STEM or cfg.get('mainPack',STEM+'.pck')!=STEM+'.pck' or 'const GODOT_THREADS_ENABLED = false;' not in html or cfg.get('experimentalVK') is not False or cfg.get('serviceWorker') or cfg.get('gdextensionLibs')!=[] or sizes.get(STEM+'.pck')!=pack.stat().st_size or sizes.get(STEM+'.wasm')!=(out/(STEM+'.wasm')).stat().st_size:raise ValueError('wrong actual nonthreaded loader config')
 if 'frontier-six-r39' in html or 'frontier-parallel-r46' in html or 'ValleyCrownRenderBridge' in html:raise ValueError('old route leakage')
 js=(out/(STEM+'.js')).read_text()
 for anchor in ['Engine.load = function (basePath, size)','loadPromise = preloader.loadPromise(`${loadPath}.wasm`, size, true);','promise.then(function (response)','const cloned = new Response(response.clone().body','initPromise = doInit(loadPromise);','this.persistentPaths = parse(\'persistentPaths\', this.persistentPaths);']:
  if anchor not in js:raise ValueError('exact Engine verified-response contract absent '+anchor)
 proof['generated_html']={'sha256':sha(out/(STEM+'.html')),'executable':STEM,'mainPack':cfg.get('mainPack',STEM+'.pck'),'fileSizes':sizes,'threads':False,'same_engine_load_response_clone_contract':True}
 return proof

def build(a):
 base=a.base.resolve();proof_project=a.proof_project.resolve() if a.proof_project is not None else None;r39=a.r39.resolve();out=a.out.resolve();scratch=a.scratch.resolve()
 for p in (base,proof_project,r39):
  if p is None:continue
  if out==p or out in p.parents or p in out.parents or scratch==p or p in scratch.parents:raise ValueError('require isolated output/scratch')
 if out.exists() or not scratch.is_dir() or not out.parent.is_dir():raise ValueError('new isolated output path')
 engine=a.godot.resolve();template=a.template.resolve()
 p,expected,prior=source_equivalence(base,proof_project,a.route_receipt,a.route_log,a.r50_log,r39)
 claim(engine,p['target_engine_sha256']);claim(template,p['target_web_template_sha256'])
 # Disk guard (nothing copied on insufficient space).
 if shutil.disk_usage(scratch).free<350*1024*1024 or shutil.disk_usage(out.parent).free<150*1024*1024:raise ValueError('HOLD insufficient scratch/output capacity')
 out.mkdir()
 with tempfile.TemporaryDirectory(prefix='vc-r52-spacing-web-',dir=scratch) as td:
  temp=Path(td);clone=temp/'project';shutil.copytree(base,clone)
  # Exact R39 reviewed replay is part of actual R51 source proof clone.
  sys.dont_write_bytecode=True
  spec=importlib.util.spec_from_file_location('r52_exact_r39_patch',r39/'patch_bridge.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  transformed_r39=mod.patch(clone)
  expected_r39={k:(p['changed'][k]['after'] if k in p['changed'] else p['added'][k]) for k in R39_TRANSFORM}
  if transformed_r39!=expected_r39:raise ValueError('R39 transformed source differs')
  for name in R39_COPY:
   claim(r39/name,p['added'][name])
   with (r39/name).open('rb') as src,(clone/name).open('xb') as dst:shutil.copyfileobj(src,dst)
  for name,h in p['added'].items():
   if name in R39_TRANSFORM or name in R39_COPY:continue
   source=HERE/'exact-proof-added'/name
   claim(source,h)
   with source.open('rb') as src,(clone/name).open('xb') as dst:shutil.copyfileobj(src,dst)
  if rows(clone)!=expected or manifest(rows(clone,True))!=p['actual_r51_imports']:raise ValueError('HOLD reconstructed source not exact actual qualified R51')
  # Actual proof reused, no new native proof. Only Web entry/export config changes.
  project=clone/'project.godot';preset=clone/'export_presets.cfg'
  claim(project,p['project_sha256']);claim(preset,p['export_preset_sha256'])
  x,y=route_config(project.read_text(),preset.read_text());project.write_text(x);preset.write_text(y)
  config_pins={'project.godot':sha(project),'export_presets.cfg':sha(preset)}
  before={**expected,**config_pins}
  if rows(clone)!=before:raise ValueError('unexpected preexport changes')
  data=temp/'data';cache=temp/'cache';config=temp/'config';templates=data/'godot/export_templates/4.6.3.stable';templates.mkdir(parents=True);cache.mkdir();config.mkdir()
  shutil.copyfile(template,templates/'web_nothreads_release.zip')
  env=dict(os.environ,XDG_DATA_HOME=str(data),XDG_CACHE_HOME=str(cache),XDG_CONFIG_HOME=str(config))
  # One target engine export invocation only. No CI, tests or browser.
  with (out/'export.log').open('x') as f:subprocess.run([str(engine),'--headless','--path',str(clone),'--export-release','Web',str(out/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
  if re.search(r'(?m)^(SCRIPT ERROR|ERROR):', (out/'export.log').read_text()):raise ValueError('actual export reported errors')
  after=rows(clone)
  if any(after.get(k)!=v for k,v in before.items()):raise ValueError('source modified by export')
  generated={k:v for k,v in after.items() if k not in before}
  if any(not k.endswith('.gd.uid') or k.removesuffix('.uid') not in before for k in generated):raise ValueError('unexpected generated non-cache source')
  packed=verify_pack_and_html(out)
  (out/'packed-resource-proof.json').write_text(json.dumps(packed,indent=2,sort_keys=True)+'\n')
  outputs={f.name:{'bytes':f.stat().st_size,'sha256':sha(f)} for f in out.glob(STEM+'.*') if f.is_file()}
  if set(outputs)!=OUTPUT_NAMES:raise ValueError('unexpected actual export closure')
  # Immutable native proof evidence sidecar, no synthetic new run.
  shutil.copyfile(a.route_receipt,out/'prior-native-qualification.json');claim(out/'prior-native-qualification.json',p['actual_r51_receipt_sha256'])
  if manifest(rows(base))!=p['r38_source'] or manifest(rows(base,True))!=p['r38_imports'] or (proof_project is not None and (rows(proof_project)!=expected or manifest(rows(proof_project,True))!=p['actual_r51_imports'])):raise ValueError('input project unexpectedly changed')
  receipt={'schema':'vc-r52-private-spacing-native-export/1','private':True,'public':False,'actual_export':True,'browser':False,'stem':STEM,'main_scene':SCENE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'native_model':NATIVE_MODEL,'save_mode':SAVE_MODE,'source_pins_sha256':PINS_SHA,'r38_source':p['r38_source'],'r38_imports':p['r38_imports'],'qualified_r51_source':p['actual_r51_source'],'qualified_r51_imports':p['actual_r51_imports'],'source_equivalence_verified':True,'actual_proof_project_rechecked':proof_project is not None,'prior_native_proof_sha256':p['actual_r51_receipt_sha256'],'prior_native_log_sha256':p['actual_r51_run_log_sha256'],'prior_model_log_sha256':p['actual_r50_receipt_log_sha256'],'native_proof_runs':0,'export_runs':1,'transformed_project_pins':config_pins,'generated_uid_files':generated,'tool_sha256':p['target_engine_sha256'],'template_sha256':p['target_web_template_sha256'],'export_log_sha256':sha(out/'export.log'),'packed_resource_proof_sha256':sha(out/'packed-resource-proof.json'),'outputs':outputs}
  (out/'export-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
  return receipt

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 for k in ['base','godot','template','scratch','out']:parser.add_argument('--'+k,type=Path,required=True)
 parser.add_argument('--proof-project',type=Path,help='Optional surviving actual R51 project to recheck against pinned full source/import manifest')
 parser.add_argument('--route-receipt',type=Path,default=HERE/'evidence/actual-r51-native-route-proof.json')
 parser.add_argument('--route-log',type=Path,default=HERE/'evidence/actual-r51-native-route.log')
 parser.add_argument('--r50-log',type=Path,default=HERE/'evidence/actual-r50-native-model.log')
 parser.add_argument('--r39',type=Path,default=HERE/'exact-r39-replay')
 print(json.dumps(build(parser.parse_args()),indent=2))
