from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
R81=Path('/tmp/vc-r81-prep/four-combined-web')
R69=Path('/tmp/vc-r69-prep/startup-transition')
R65=Path('/tmp/vc-r65-prep/native-lease-web')
BASE=Path('/tmp/vc-r60-prep/four-hd-progressive-stage/candidate')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main():
 src=R81/'web-source-receipt.json';need(sha(src)=='0568ea994ac2f599a592bf828449188974af9a719fdb08f90a761056d4773d61','exact prior R81 source graph')
 r=json.loads(src.read_text());g=r['resulting_renderer_template_files'];o=r['new_web_overlay'];r69=json.loads((R69/'source-receipt.json').read_text());r65=json.loads((R65/'source-overlay-receipt.json').read_text())
 out=D/'web-overlay';need(not out.exists(),'fresh new source graph')
 changed={}
 for n,w in g.items():
  p=(R81/'web-overlay' if n in o else R69/'web-overlay' if n in r69['new_web_overlay'] else R65/'overlay' if n in r65['changed_overlay_files'] else BASE)/n
  need(row(p)==w,'exact prior graph '+n)
  if n=='runtime/r77-startup-admission.mjs':continue
  if not n.endswith('.mjs'):continue
  if (D/'web'/Path(n).name).is_file():s=(D/'web'/Path(n).name).read_text()
  elif 'r77-startup-admission.mjs' in p.read_text():s=p.read_text().replace('r77-startup-admission.mjs','r83-startup-admission.mjs')
  else:continue
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s);changed[n]=row(q)
 n='runtime/r83-startup-admission.mjs';q=out/n;q.write_bytes((D/'web'/Path(n).name).read_bytes());changed[n]=row(q)
 g.pop('runtime/r77-startup-admission.mjs');g.update(changed)
 need(len(g)==1033,'exact active graph file count')
 result={'schema':'vc-r83-native-watchdog-pulse-web-source/1','new_wire':'vc-r83-four-watchdog-pulse-transition/1','actual_runtime':False,'actual_export':False,'actual_gpu':False,'prior_r81_graph_sha256':sha(src),'new_web_overlay':changed,'resulting_renderer_template_files':g,'boot_template':row(D/'web/boot.template.mjs'),'new_native_source_shader_sha256':'f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b'}
 with (D/'web-source-receipt.json').open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
 print('exact graph',len(g),'changed',len(changed),'sha',sha(D/'web-source-receipt.json'))
if __name__=='__main__':main()
