"""Exact renderer-only R86 graph composed from prior R83 and three new files."""
from pathlib import Path
import hashlib,json,shutil
D=Path(__file__).parent
R83=Path('/tmp/vc-r83-prep/native-watchdog-pulse')
R86=Path('/tmp/vc-r86-prep/gpu-hidden-prewarm')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def need(x,msg):
 if not x:raise ValueError(msg)
a=R83/'web-source-receipt.json';b=R86/'source-receipt.json'
need(sha(a)=='dd64a56cdd001998b88fdaeb74a059a70d7e49ee39b3af01b08de020ed5571b5' and sha(b)=='00ed466a13f9218088119d9d8dd8b68585e7b4c5fd65daefe45ed1ceec0e5c50','exact prior/overlay receipt')
r=json.loads(a.read_text());q=json.loads(b.read_text());graph=r['resulting_renderer_template_files'];out=D/'web-overlay';need(not out.exists(),'fresh source overlay')
changed={}
for n,v in q['changed_modules'].items():
 need(graph[n]==v['prior'],'exact old renderer module '+n)
 p=R86/Path(n).name;need(row(p)==v['new'],'exact R86 module '+n)
 dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);changed[n]=row(dst)
graph.update(changed)
boot=R83/'web/boot.template.mjs';need(row(boot)==r['boot_template'],'exact unchanged R83 boot template')
shutil.copy2(boot,D/'boot.template.mjs')
receipt={'schema':'vc-r86-four-product-web-template/1','native_wire':'vc-r83-four-watchdog-pulse-transition/1','actual_runtime':False,'actual_export':False,'actual_gpu':False,'prior_r83_web_graph_sha256':sha(a),'renderer_delta_receipt_sha256':sha(b),'new_web_overlay':changed,'resulting_renderer_template_files':graph,'boot_template':row(D/'boot.template.mjs'),'shared_original_byte_reader_integrated':False,'unproven_pck_alias_integrated':False}
need(len(graph)==1033 and len(changed)==3,'exact native wire renderer graph')
with (D/'web-source-receipt.json').open('x') as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
print('R86 graph receipt',sha(D/'web-source-receipt.json'),len(graph),len(changed))
