#!/usr/bin/env python3
"""Prepare (small) source overlays only. No stage copy, no browser/export.
All retained R60 stage rows verified against actual immutable manifest."""
from pathlib import Path
import hashlib,json,re,sys
HERE=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r60-prep/four-hd-progressive-stage/candidate')
R64=Path('/tmp/vc-r64-prep/four-fence-handoff/r58-four-hd-integrate.mjs')
PINS={'r56-four-manifest.json':'34796e6de344e50dba98b495493de079186e6bc7e79fbb0ba6bac2c78d5ba8fd','stage-receipt.json':'0b94ea6abac3d1359447097d1b08c3fd70a79feb123b924e3df668f84ad935a0','frontier-four-r60-HD-progressive-private.html':'8e66e82cd71d1d6c1b6c771f90e8fcd4c843002c99c75822d136190c19041db7','runtime/boot-verified-r56-four.mjs':'fd700f04c35aa8558284c1ae595535b6cb4d02cc151184f7c28b704cd53cdc96'}
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def main():
 for p,h in PINS.items():need(sha(BASE/p)==h,'exact base source '+p)
 need(sha(R64)=='51d8edfd3f9dd40907131f78143df112fa02a27b4ef107717963e031d791093b','exact R64 source handoff')
 m=json.loads((BASE/'r56-four-manifest.json').read_text());old=m['finalRendererFiles']
 for path,r in old.items():need(row(BASE/path)==r,'exact retained renderer row '+path)
 overlay=HERE/'overlay';need(not overlay.exists(),'new absent source overlay only')
 overlay.mkdir()
 final=dict(old);changed={}
 dropped=['runtime/r53-spacing-integrate.mjs','runtime/r53-spacing-render-admission.mjs']
 for p in dropped:final.pop(p)
 replacements={'runtime/r58-four-hd-integrate.mjs':'r58-four-hd-integrate.mjs','runtime/r58-four-hd-scene.mjs':'r58-four-hd-scene.mjs','runtime/r65-lease-admission.mjs':'r65-lease-admission.mjs','runtime/r65-frame-attest.mjs':'r65-frame-attest.mjs'}
 for path in sorted(final):
  if not path.endswith('.mjs') or path in replacements:continue
  s=(BASE/path).read_text()
  if './r53-spacing-render-admission.mjs' in s:
   out=overlay/path;out.parent.mkdir(parents=True,exist_ok=True)
   out.write_text(s.replace('./r53-spacing-render-admission.mjs','./r65-lease-admission.mjs'))
   changed[path]=row(out);final[path]=changed[path]
 for path,source in replacements.items():
  out=overlay/path;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes((HERE/source).read_bytes());changed[path]=row(out);final[path]=changed[path]
 for path,r in final.items():
  if path.endswith('.mjs'):
   p=overlay/path if path in changed else BASE/path
   s=p.read_text();need('./r53-spacing-render-admission.mjs' not in s,'old module import retained '+path)
 html=(BASE/'frontier-four-r60-HD-progressive-private.html').read_text()
 html=html.replace('runtime/r53-spacing-render-admission.mjs','runtime/r65-lease-admission.mjs').replace('runtime/boot-verified-r56-four.mjs','runtime/boot-verified-r65-lease.mjs').replace('frontier-spacing-three-r55.js','frontier-r61-native-presentation-lease.js')
 # Fail-closed placeholders are deliberately invalid until actual later stage.
 html=re.sub(r'(<link id="r56-host-module"[^>]*integrity=")[^"]+',r'\1__EXACT_R65_HOST_SRI__',html)
 html=re.sub(r'(<script id="r56-native-engine"[^>]*integrity=")[^"]+',r'\1__EXACT_R65_ENGINE_SRI__',html)
 html=re.sub(r'(<script type="module"[^>]*integrity=")[^"]+',r'\1__EXACT_R65_BOOT_SRI__',html)
 html=re.sub(r'(<script type="application/json" id="r56-native-config">)[^<]+',r'\1__EXACT_R65_NATIVE_CONFIG_JSON__',html)
 (HERE/'entry.template.html').write_text(html)
 # Template graph is separately pinned from final filled admission and boot.
 # The final manifest must pin all actual filled files after new route proof.
 r={'schema':'vc-r65-native-lease-web-source-overlay/1','source_only':True,'base_manifest_sha256':PINS['r56-four-manifest.json'],'base_stage_receipt_sha256':PINS['stage-receipt.json'],'r64_fence_source_sha256':sha(R64),'old_modules_excluded':dropped,'changed_overlay_files':changed,'resulting_renderer_template_files':final,'boot_template':row(HERE/'boot-verified-r65-lease.mjs'),'entry_template':row(HERE/'entry.template.html'),'actual_new_pack':False,'activated':False,'browser':False,'deployment':False}
 out=HERE/'source-overlay-receipt.json'
 with out.open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in r.items() if k not in ('resulting_renderer_template_files','changed_overlay_files')},sort_keys=True,indent=2));print('changed files',len(changed),'retained',len(final)-len(changed))
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit(str(e))
