#!/usr/bin/env python3
"""Future isolated private staging. Explicit receipt/pin verification first;
do not copy source if an actual exact new target-engine export is absent."""
import argparse,hashlib,importlib.util,json,math,os,re,shutil,sys
from pathlib import Path
from prepare import PINS as BASE_MODULES
HERE=Path(__file__).resolve().parent
BASE_STAGE='7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935'
SHELL='0c5a5b2e400902de8856bbaf833b179195622543729d2ff764d2a76eef6fcca0'
PROFILE='vc-r46-parallel-fronts-six/1'
STEM='frontier-parallel-r46'
OLD='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
OLD_4P='76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe'
PINS_SHA='7d984c0cdb0b4c3bcfe515d5e0206f0cd63372719d08c25380650123070cecc0'
INSPECTOR_SHA='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
PRIOR_MODEL='035d863c3d3a2e5d8cba66a8162c6857616ee4d408d9320023575ede958dea15'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pins():
 path=HERE/'native-pins.json'
 if sha(path)!=PINS_SHA:raise ValueError('native pin file mismatch')
 return json.loads(path.read_text())
def replace_exact(s,a,b):
 if s.count(a)!=1:raise ValueError('configuration anchor mismatch '+a)
 return s.replace(a,b,1)
def target_result(t,p):
 o=t.get('opening',{});m=t.get('mount',{})
 expected={'actors':27,'food_ore_rows':12,'geometry':p['geometry'],'keeps':3,'map_hidden_violations':0,'model':p['model'],'session':1,'settlements':3,'stocks':30,'wood_rows':18}
 return t.get('pass') is True and t.get('checks')==20 and t.get('failures')==[] and all(o.get(k)==v for k,v in expected.items()) and all(m.get(k) is True for k in ['bound_controller','controller','entry','grand_controls','no_legacy_save_button','pause_mount','precinct','rebuild','storehouse','view_scope']) and m.get('error')=='' and isinstance(o.get('tick'),int) and o['tick']>=0 and t.get('end_tick')==o['tick']+1 and isinstance(o.get('wire_bytes'),int) and 0<o['wire_bytes']<2*1024*1024 and o.get('camera_size')==31.0 and math.isclose(t.get('camera_after',0),27.9,abs_tol=.001)

REVIEWED_WEB_PINS_SHA='694575b3a8ad7793dd17f32744af451986090d4ee6b54bbbb876a9c0338445c7'
GODOT_PIN='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE_PIN='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
def issha(s):return isinstance(s,str) and len(s)==64 and all(x in '0123456789abcdef' for x in s)
def exact_file(f,row):
 if f.is_symlink() or not f.is_file() or not issha(row.get('sha256')) or f.stat().st_size!=row.get('bytes') or sha(f)!=row['sha256']:raise ValueError('exact file mismatch '+str(f))
def verify_export(export,export_tools):
 p=pins();receipt=export/'export-receipt.json';target=export/'target-native-qualification.json';packed=export/'packed-resource-proof.json';b=json.loads(receipt.read_text());t=json.loads(target.read_text());pp=json.loads(packed.read_text())
 if b.get('schema')!='vc-r46-private-parallel-native-export/1' or b.get('actual_export') is not True or b.get('private') is not True or b.get('public') is not False or b.get('browser') is not False or b.get('stem')!=STEM or b.get('main_scene')!=p['scene'] or b.get('profile')!=PROFILE or b.get('geometry')!=p['geometry'] or b.get('model')!=p['model'] or b.get('save_mode')!='fresh_only_codec_unqualified' or b.get('prior_route_qualification_sha256')!=p['priorRouteProofSha256'] or b.get('prior_model_qualification_sha256')!=PRIOR_MODEL or b.get('target_native_qualification_sha256')!=sha(target) or b.get('packed_resource_proof_sha256')!=sha(packed) or b.get('source_pins')!=p['sourcePins'] or b.get('tool_sha')!=GODOT_PIN or b.get('template_sha')!=TEMPLATE_PIN or b.get('export_log_sha256')!=sha(export/'export.log') or b.get('native_proof_runs')!=1 or b.get('export_runs')!=1 or b.get('no_housing_override') is not True:raise ValueError('wrong actual export receipt')
 if t.get('schema')!='vc-r46-target-native-route-qualification/1' or t.get('actual_native') is not True or t.get('process_exit')!=0 or t.get('engine_sha')!=GODOT_PIN or t.get('source_sha256')!=p['sourcePins'] or t.get('prior_route_qualification_sha256')!=p['priorRouteProofSha256'] or t.get('prior_model_qualification_sha256')!=PRIOR_MODEL or t.get('run_log_sha256')!=sha(export/'target-native-route.log') or not target_result(t,p):raise ValueError('wrong target native proof')
 expected=[STEM+'.'+s for s in ('html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png')]
 if sorted(b['outputs'])!=sorted(expected):raise ValueError('export output closure')
 for name,row in b['outputs'].items():
  if Path(name).name!=name or not name.startswith(STEM+'.'):raise ValueError('unexpected output name')
  exact_file(export/name,row)
 pack=b['outputs'][STEM+'.pck']
 if pack['sha256'] in (OLD,OLD_4P):raise ValueError('old native pack')
 # Independent exact PCK directory re-inspection via sibling's pinned
 # inspector only. No engine execution, no old provider path fallback.
 inspector=export_tools/'inspect_pck.py'
 if sha(inspector)!=INSPECTOR_SHA:raise ValueError('wrong packed resource inspector')
 sys.dont_write_bytecode=True
 spec=importlib.util.spec_from_file_location('exact_parallel_inspector',inspector);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 script_names=[n for n in p['sourcePins'] if n.endswith('.gd') and n!='proof_parallel_route_native.gd']
 recomputed=module.inspect_parallel(export/(STEM+'.pck'),p['scene'],p['sourcePins']['candidate-layout.json'],script_names)
 prior=pp.copy();generated=prior.pop('generated_html',None)
 if recomputed!=prior or not generated or generated.get('sha256')!=sha(export/(STEM+'.html')) or generated.get('executable')!=STEM or generated.get('mainPack')!=STEM+'.pck' or generated.get('threads') is not False:raise ValueError('actual packed scene/script/manifest proof mismatch')
 return p,b,pack,sha(receipt),sha(target),sha(packed)
def stage(base,base_receipt,export,out,export_tools):
 base=base.resolve();export=export.resolve();out=out.resolve()
 if out.exists() or any(out==x or out in x.parents or x in out.parents for x in (base,export)):raise ValueError('fresh isolated output required')
 if sha(base_receipt)!=BASE_STAGE or sha(base/'frontier-six-r45.html')!=SHELL:raise ValueError('wrong prior private route')
 br=json.loads(base_receipt.read_text())
 if br.get('private') is not True or br.get('public') is not False or br.get('new_entry')!='frontier-six-r45.html':raise ValueError('wrong prior route scope')
 for n,row in br['added'].items():exact_file(base/n,row)
 for n,h in BASE_MODULES.items():
  if sha(base/'runtime'/n)!=h:raise ValueError('old source mismatch '+n)
 if sha(base/'frontier-six-r39.pck')!=OLD:raise ValueError('wrong old pack pin')
 p,b,pack,bs,ts,ps=verify_export(export,export_tools)
 # New prepared files have reviewed SHA pins, not regenerated during stage.
 prepared=HERE/'prepared';sr=json.loads((prepared/'source-receipt.json').read_text())
 for n,h in sr['outputs'].items():
  if sha(prepared/n)!=h:raise ValueError('new source mismatch '+n)
 if sha(HERE/'reviewed-web-pins.json')!=REVIEWED_WEB_PINS_SHA:raise ValueError('reviewed web pin file changed')
 pins_review=json.loads((HERE/'reviewed-web-pins.json').read_text())
 for name,h in pins_review.items():
  if sha(HERE/name)!=h:raise ValueError('reviewed source mismatch '+name)
 # Prior sources remain hardlinked read-only; all new files exclusive.
 ph=pack['sha256'];pp='frontier-six-r46-parallel-'+ph+'.pck'
 manifest={'schema':'r46-private-parallel-fronts-six-web-pilot/1','private':True,'public':False,'profile':PROFILE,'geometry':p['geometry'],'model':p['model'],'saveMode':'fresh_only_codec_unqualified','mainScene':p['scene'],'executable':STEM,'pack':dict(pack,path=pp),'priorNativeProofSha256':p['priorRouteProofSha256'],'targetNativeProofSha256':ts,'buildReceiptSha256':bs,'packedResourceProofSha256':ps}
 mbytes=(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n').encode();mh=hashlib.sha256(mbytes).hexdigest()
 additions={f'runtime/{n}':(prepared/n).read_bytes() for n in sr['outputs']}
 for n in ('parallel-ground-r46.mjs','boot_verified_parallel_r46.mjs'):additions['runtime/'+n]=(HERE/n).read_bytes()
 admission=replace_exact((HERE/'parallel-pack-admission-r46.mjs').read_text(),'__PARALLEL_PACK_SHA__',ph)
 admission=replace_exact(admission,'__PARALLEL_MANIFEST_SHA__',mh)
 additions['runtime/parallel-pack-admission-r46.mjs']=admission.encode();additions['parallel-pilot-manifest-r46.json']=mbytes
 html=(base/'frontier-six-r45.html').read_text()
 html=replace_exact(html,'<script type="module">import {installSixHost} from \'./runtime/compatibility-six-host-r45.mjs\';installSixHost();</script>','<!-- Dedicated verified parallel native pack boot -->')
 html=replace_exact(html,'engine.startGame({',"import('./runtime/boot_verified_parallel_r46.mjs').then(({bootVerifiedParallel})=>bootVerifiedParallel(engine,{")
 html=replace_exact(html,'\t\t}).then(() => {','\t\t})).then(() => {')
 # Use the newly exported exact engine assets by name. Require the actual
 # generated loader config and bind only its mainPack/fileSizes to verified
 # content-addressed bytes; do not carry old R39 runtime config.
 generated=(export/(STEM+'.html')).read_text()
 cfgs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',generated)
 oldcfgs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html)
 if len(cfgs)!=1 or len(oldcfgs)!=1 or 'const GODOT_THREADS_ENABLED = false;' not in generated:raise ValueError('native loader config')
 cfg=json.loads(cfgs[0]);sizes=cfg.get('fileSizes',{}).copy()
 if cfg.get('executable')!=STEM or sizes.get(STEM+'.pck')!=pack['bytes'] or sizes.get(STEM+'.wasm')!=b['outputs'][STEM+'.wasm']['bytes'] or cfg.get('serviceWorker') or cfg.get('experimentalVK') is not False:raise ValueError('unexpected actual loader config')
 sizes.pop(STEM+'.pck');sizes[pp]=pack['bytes'];cfg['fileSizes']=sizes;cfg['mainPack']=pp
 html=replace_exact(html,'const GODOT_CONFIG = '+oldcfgs[0]+';','const GODOT_CONFIG = '+json.dumps(cfg,separators=(',',':'))+';')
 for ext in ('icon.png','apple-touch-icon.png','png','js'):
  html=replace_exact(html,'frontier-six-r39.'+ext,STEM+'.'+ext)
 if 'frontier-six-r39' in html or 'engine.startGame(' in html:raise ValueError('old shell leakage')
 additions['frontier-six-r46-parallel-pilot.html']=html.encode()
 engine_files=[n for n in b['outputs'] if not n.endswith(('.pck','.html'))]
 if any((base/n).exists() for n in [*additions,pp,*engine_files]):raise ValueError('cannot overwrite inherited route')
 shutil.copytree(base,out,copy_function=os.link)
 with (export/(STEM+'.pck')).open('rb') as src,(out/pp).open('xb') as dst:shutil.copyfileobj(src,dst)
 for n in engine_files:
  with (export/n).open('rb') as src,(out/n).open('xb') as dst:shutil.copyfileobj(src,dst)
  exact_file(out/n,b['outputs'][n])
 for n,data in additions.items():
  with (out/n).open('xb') as f:f.write(data)
 receipt={'schema':'r46-private-parallel-pilot-stage/1','actual_export':True,'private':True,'public':False,'browser':False,'manifest_sha256':mh,'route':'frontier-six-r46-parallel-pilot.html','pack':manifest['pack'],'added':{n:{'bytes':(out/n).stat().st_size,'sha256':sha(out/n)} for n in [*additions,pp,*engine_files]}}
 with (out/'parallel-pilot-stage-receipt.json').open('x') as f:f.write(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('base_receipt',type=Path);p.add_argument('export',type=Path);p.add_argument('out',type=Path);p.add_argument('--export-tools',type=Path,default=HERE.parent/'parallel-web-export');a=p.parse_args();print(json.dumps(stage(a.base,a.base_receipt,a.export,a.out,a.export_tools),indent=2))
