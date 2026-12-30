from pathlib import Path
import json,hashlib,shutil
HERE=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r60-prep/four-hd-progressive-stage/candidate')
OLD=Path('/tmp/vc-r69-prep/startup-transition')
R65=Path('/tmp/vc-r65-prep/native-lease-web')
R77=Path('/tmp/vc-r77-prep/startup-live-offer/web')
SOURCE=HERE/'web-source-receipt.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def compose():
 need(not SOURCE.exists() and not (HERE/'web-overlay').exists(),'fresh source graph')
 need(sha(OLD/'source-receipt.json')=='04febb209b5fb4d53d8190454dbaa9c5a32a61a6f8d81608ca88cdce312c2bde' and sha(R65/'source-overlay-receipt.json')=='7e5210dc411777cd2dc151f8ff9d37a5e00ef10841ae303061319e95178ecbbd','exact old R69 graph')
 prior=json.loads((OLD/'source-receipt.json').read_text());r65=json.loads((R65/'source-overlay-receipt.json').read_text())
 graph=prior['resulting_renderer_template_files'];old=prior['new_web_overlay'];retained=r65['changed_overlay_files']
 paths={};out=HERE/'web-overlay'
 for name,want in graph.items():
  p=(OLD/'web-overlay' if name in old else R65/'overlay' if name in retained else BASE)/name
  need(row(p)==want,'exact previous graph file '+name)
  paths[name]=p
 overrides={}
 expected={'r77-startup-admission.mjs':'fa649ca49275aa7e512c9be6e77c6483ff32956cca43650c5e8604853ab6e82b','r58-four-hd-integrate.mjs':'a9f7554e9cfd944747b7a6f0fb2a4eacde9cc7da99c0b46a402e8a4843fb1792','r58-four-hd-scene.mjs':'1e6c22eda685c1c50f730cb40bfc290fc349a0c6ff769389d95454dc9b181600','boot-verified-r77-startup.mjs':'cff13c927eaee7ccd3ddfb3ef6c5d0dba286b8cebabf3cb3f94a406bc8749683'}
 need(all(sha(R77/n)==h for n,h in expected.items()),'exact R77 new actual source lane')
 for n,p in paths.items():
  if n=='runtime/r69-startup-admission.mjs':continue
  if n in ('runtime/r58-four-hd-integrate.mjs','runtime/r58-four-hd-scene.mjs'):s=(R77/Path(n).name).read_text()
  elif n.endswith('.mjs') and 'r69-startup-admission.mjs' in p.read_text():s=p.read_text().replace('r69-startup-admission.mjs','r77-startup-admission.mjs')
  else:continue
  dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(s);overrides[n]=row(dst)
 n='runtime/r77-startup-admission.mjs';dst=out/n;shutil.copy2(R77/Path(n).name,dst);overrides[n]=row(dst)
 # Evidence-only addition preserves rejection native gate map and actual accepted gate map.
 boot=(R77/'boot-verified-r77-startup.mjs').read_text();needle='reason:p.reason,tick:p.snapshot?.tick';need(boot.count(needle)==1,'exact reply readback hook');boot=boot.replace(needle,'reason:p.reason,startup_eligibility:p.startup_eligibility??null,tick:p.snapshot?.tick')
 (HERE/'boot.template.mjs').write_text(boot)
 graph.pop('runtime/r69-startup-admission.mjs');graph.update(overrides)
 need(len(graph)==1033,'all exact active renderer graph files retained')
 r={'schema':'vc-r79-combined-r77-web-template/1','actual_native_runtime':False,'actual_export':False,'actual_gpu':False,'new_wire':'vc-r77-four-live-intent-transition/1','new_web_overlay':overrides,'resulting_renderer_template_files':graph,'boot_template':row(HERE/'boot.template.mjs'),'prior_r69_source_receipt_sha256':sha(OLD/'source-receipt.json'),'base_r65_renderer_template_sha256':sha(R65/'source-overlay-receipt.json'),'r77_source_pins':expected}
 with SOURCE.open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
 print('source_receipt',sha(SOURCE),'overlay',len(overrides),'graph',len(graph))
if __name__=='__main__':compose()
