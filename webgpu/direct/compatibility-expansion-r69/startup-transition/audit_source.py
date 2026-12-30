#!/usr/bin/env python3
"""Source-only R69 mapping. No native run, export, browser or deploy."""
from pathlib import Path
import hashlib,json,re,sys
HERE=Path(__file__).resolve().parent
R67=Path('/workspace/scratch/539b1a9434de/vc-r67-four-native-product-source/project')
R67_RECEIPT=Path('/tmp/vc-r67-prep/four-product-integration/source-receipt.json')
R65=Path('/tmp/vc-r65-prep/native-lease-web')
BASE=Path('/tmp/vc-r60-prep/four-hd-progressive-stage/candidate')
HOLD=Path('/workspace/scratch/539b1a9434de/vc-r65-native-lease-browser-proof/receipt.json')
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
def manifest(rows):return [len(rows),hashlib.sha256(''.join(f'{k}\0{v}\n' for k,v in sorted(rows.items())).encode()).hexdigest()]
def main():
 need(sha(R67_RECEIPT)=='802600da86c0c817c8baa9277f442aff7301b75efd6715267e2460eedc934852','exact R67 source receipt')
 need(sha(HOLD)=='778db7f288b2ec4aaf19bb684af000eef083ee3671e32df743c0e1aab88b272c','actual R65 GPU hold receipt')
 old={}
 for p in R67.rglob('*'):
  need(not p.is_symlink(),'source symlink')
  if p.is_file() and not any(q.startswith('.') for q in p.relative_to(R67).parts):old[str(p.relative_to(R67))]=sha(p)
 need(manifest(old)==[1889,'34906cd9a7b836f21d781e6fde64bd86200a659346aebaa6fd4be87c89a8c4eb'],'actual exact R67 source')
 need(old['frontier_r61_native_presentation_bridge.gd']=='0f1ff13a8f2423399fe09383b9ab42f4ed09145fc4909fcd851796cfd4dbf4fa','same R61 lease authority')
 changed={n:sha(HERE/'native'/n) for n in ('frontier_r51_spacing_view.gd','frontier_r69_startup_transition_bridge.gd')}
 expected={**old,**changed}
 oldreceipt=R65/'source-overlay-receipt.json';need(sha(oldreceipt)=='7e5210dc411777cd2dc151f8ff9d37a5e00ef10841ae303061319e95178ecbbd','exact R65 source templates')
 q=json.loads(oldreceipt.read_text());orig=q['resulting_renderer_template_files'];rows=dict(orig);patches=q['changed_overlay_files']
 for n,r in orig.items():
  p=(R65/'overlay' if n in patches else BASE)/n;need(row(p)==r,'exact R65 renderer row '+n)
 # Reuse R65 immutable renderer graph except direct new protocol import.
 overlay=HERE/'web-overlay';need(not overlay.exists(),'fresh source overlay only');overlay.mkdir()
 rows.pop('runtime/r65-lease-admission.mjs')
 replaced={'runtime/r69-startup-admission.mjs':'r69-startup-admission.mjs','runtime/r58-four-hd-integrate.mjs':'r58-four-hd-integrate.mjs','runtime/r58-four-hd-scene.mjs':'r58-four-hd-scene.mjs'}
 new_changed={}
 for n in sorted(rows):
  if n in replaced or not n.endswith('.mjs'):continue
  p=(R65/'overlay' if n in patches else BASE)/n;s=p.read_text()
  if './r65-lease-admission.mjs' not in s:continue
  dst=overlay/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(s.replace('./r65-lease-admission.mjs','./r69-startup-admission.mjs'));rows[n]=row(dst);new_changed[n]=row(dst)
 for n,src in replaced.items():
  dst=overlay/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((HERE/'web'/src).read_bytes());rows[n]=row(dst);new_changed[n]=row(dst)
 for n in rows:
  if not n.endswith('.mjs'):continue
  p=overlay/n if n in new_changed else (R65/'overlay' if n in patches else BASE)/n
  need('./r65-lease-admission.mjs' not in p.read_text(),'old host module edge '+n)
 r={'schema':'vc-r69-startup-transition-source-only/1','base_r67_source':manifest(old),'expected_native_preimport_source':manifest(expected),'native_overlay':changed,'proof_fixture_not_exported':row(HERE/'native/proof_r69_startup_transition.gd'),'prior_actual_r65_gpu_hold_sha256':sha(HOLD),'base_r65_renderer_template_sha256':sha(oldreceipt),'new_web_overlay':new_changed,'resulting_renderer_template_files':rows,'boot_template':row(HERE/'web/boot-verified-r69-startup.mjs'),'new_wire':'vc-r69-four-startup-transition/1','actual_native_runtime':False,'actual_gpu':False,'actual_export':False,'browser':False,'deployment':False,'public':False}
 with (HERE/'source-receipt.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in r.items() if k not in ('new_web_overlay','resulting_renderer_template_files')},indent=2));print('changed web modules',len(new_changed))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
