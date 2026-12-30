#!/usr/bin/env python3
"""FUTURE opt-in private native export. Never run against active project or deploy.
Exact R38 source/import pin -> exact R39 native replay -> exact R44 additive
preview patch and one same-source housing native proof on target Godot 4.6.3.
Must explicitly invoke with fresh output; not executed during R44/R45 smoke.
"""
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile,time
from pathlib import Path
STEM='frontier-six-r45-housing'
PINS={
 'r39_build':'3cb8ba9451e624d4037ebc8098cf423b717e50b201aab481822c0bcc1ad0f6c1',
 'r39_patch':'f6a5bc41bae6ffb65b1ecfa6b946a344c0b10bccae644893f13518ecc8e24b99',
 'base_bridge':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b',
 'source_bridge':'e3809ffee7fd16e862079ab29cf2b66c1c74ce1fb8f3cc39524895178dbb6213',
 'source_module':'15424ff4fff75cda14dbb8dfc5dd0658a17205b2609a18f84e4751c79ada6bed',
 'source_qualification':'03f17f358322a200647671eddcf9be1551c961db0d1032d70c7647794fc27342',
 'qualify_script':'222872924e7744b4065104890cdd004e3251225e7c4addb7cbe6f0feac3cb3cc',
}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def claim(p,pin):
 if sha(p)!=pin:raise ValueError('hash mismatch '+str(p))
def build(a):
 r39=a.r39.resolve();r44=a.r44.resolve();base=a.base.resolve();out=a.out.resolve();engine=a.godot.resolve();template=a.template.resolve()
 if out.exists() and any(out.iterdir()) or out==base or base in out.parents or out in base.parents:raise ValueError('fresh output outside native source required')
 claim(r39/'build_private_web.py',PINS['r39_build']);claim(r39/'patch_bridge.py',PINS['r39_patch'])
 # Pin trusted source scripts before importing. They only run on disposable clone.
 sys.path.insert(0,str(r39));sys.dont_write_bytecode=True
 spec=importlib.util.spec_from_file_location('exact_r39_build',r39/'build_private_web.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 claim(engine,mod.GODOT_PIN);claim(template,mod.TEMPLATE_PIN)
 if mod.manifest(base)!=mod.SOURCE_PIN or mod.manifest(base,True)!=mod.IMPORT_PIN:raise ValueError('R38 source/import cache not exact')
 qualification=r44/'native-qualification-result.json';claim(qualification,PINS['source_qualification']);prior=json.loads(qualification.read_text())
 if prior.get('actual_headless_qualification') is not True or prior.get('asserted_paid_exact_footprint') is not True or prior.get('asserted_paid_exact_cost') is not True:raise ValueError('missing prior native qualification')
 module=r44/'frontier_r44_current_ground_preview.gd';bridge=r44/'candidate/frontier_v21_crossroads_webgpu_bridge.gd';script=r44/'qualify_native.gd'
 claim(module,PINS['source_module']);claim(bridge,PINS['source_bridge']);claim(script,PINS['qualify_script'])
 out.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='vc-private-r45-housing-native-') as temp:
  d=Path(temp);clone=d/'project';shutil.copytree(base,clone);claim(clone/'project.godot',mod.PROJECT_PIN)
  source=mod.patch(clone)
  for n in ['frontier_r39_six_render_bridge.gd.uid','frontier_r39_six_settlement_authority.gd.uid','frontier_r39_six_stock_authority.gd.uid','r39_six_bridge_proof.gd','r39_six_bridge_proof.gd.uid']:
   shutil.copyfile(r39/n,clone/n);source[n]=sha(clone/n)
  claim(clone/'frontier_v21_crossroads_webgpu_bridge.gd',PINS['base_bridge'])
  shutil.copyfile(bridge,clone/bridge.name);shutil.copyfile(module,clone/module.name);shutil.copyfile(script,clone/'r44_ground_preview_qualification.gd')
  for n in (bridge.name,module.name,'r44_ground_preview_qualification.gd'):source[n]=sha(clone/n)
  source['project.godot']=sha(clone/'project.godot')
  for n,pin in prior['source_pins'].items():
   claim(clone/n,pin)
  data=d/'data';templates=data/'godot/export_templates/4.6.3.stable';templates.mkdir(parents=True);shutil.copyfile(template,templates/'web_nothreads_release.zip')
  env=dict(os.environ,XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(d/'config'),XDG_CACHE_HOME=str(d/'cache'))
  (d/'config').mkdir();(d/'cache').mkdir()
  # Exact target-engine one-case proof of source/module/bridge compile and
  # model paid footprint; not a real bridge dispatch or rendered action.
  start=time.monotonic();log=out/'native-qualification.log'
  with log.open('w') as f:
   subprocess.run([str(engine),'--headless','--path',str(clone),'--script','res://r44_ground_preview_qualification.gd','--','--count=6','--kind=housing'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180)
  lines=[x.split('R44_GROUND_PREVIEW_NATIVE ',1)[1] for x in log.read_text().splitlines() if 'R44_GROUND_PREVIEW_NATIVE ' in x]
  if len(lines)!=1:raise ValueError('exact native proof marker missing')
  q=json.loads(lines[0]);expected=prior['native_result']
  for k in ('cell','count','kind','preview','partial','unsupported','reserved','paid','bank_before','bank_after','model_read_only','radial_steps','failures'):
   if q.get(k)!=expected.get(k):raise ValueError('target engine qualification mismatch '+k)
  native={'actual':True,'scope':'one isolated native exact source model; no browser or actual bridge dispatch','engine_sha':mod.GODOT_PIN,'source_pins':prior['source_pins'],'wall_seconds':round(time.monotonic()-start,3),'log_sha256':sha(log),'result':q}
  (out/'target-native-qualification.json').write_text(json.dumps(native,sort_keys=True,indent=2)+'\n')
  with (out/'export.log').open('w') as f:
   subprocess.run([str(engine),'--headless','--path',str(clone),'--export-release','Web',str(out/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=240)
  export=out/(STEM+'.pck')
  with export.open('rb') as f:
   if f.read(4)!=b'GDPC':raise ValueError('invalid export PCK')
  if '"executable":"'+STEM+'"' not in (out/(STEM+'.html')).read_text():raise ValueError('wrong generated native route')
  if mod.manifest(base)!=mod.SOURCE_PIN or mod.manifest(base,True)!=mod.IMPORT_PIN:raise ValueError('source changed')
  receipt={'schema':'r45-housing-exact-native-export/1','private':True,'public':False,'actual_export':True,'browser':False,'stem':STEM,'source_pins':source,'prior_r44_qualification_sha256':PINS['source_qualification'],'target_native_qualification_sha256':sha(out/'target-native-qualification.json'),'godot':mod.GODOT_PIN,'template':mod.TEMPLATE_PIN,'outputs':{p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.glob(STEM+'.*'))}}
  (out/'build-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('r39','r44','base','godot','template','out'):p.add_argument('--'+n,type=Path,required=True)
 print(json.dumps(build(p.parse_args()),indent=2))
