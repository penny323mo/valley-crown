#!/usr/bin/env python3
"""Exact source-reviewed private Four stage from actual post-export R56 admission.
No browser, engine, export or public promotion. One fresh stage only."""
from pathlib import Path
import argparse,base64,hashlib,json,os,re,shutil,subprocess,sys
from qualify_post_export_once import (audit_candidate,sha,bsha,ck,clean_json,write_new,exact_file,verify_actual,HELD,STEM,SCENE,PACK_SHA,HOLD_SHA,POST_SOURCE,POST_IMPORTS,PRIOR_SHA,ENGINE_SHA,TEMPLATE_SHA,MODEL_SHA,R49_SHA,OUTPUT)
HERE=Path(__file__).resolve().parent
R53=Path('/tmp/vc-r53-prep/spacing-three');R48=Path('/tmp/vc-r48-qualified/package');ADMIT=Path('/tmp/vc-r56-post-export-native')
R48_MANIFEST='c3b04bf235113829206d5ff305430ff7de5a538d87f3229bd5f0c22adf2198d1'
R53_PINS='4236c3519816b8d737dbfd64aeda47def28bfad3a6d2489f06c591d418ec9528'
R53_LAYOUT='20d20a9903908be30c9757147bd1e69964085ba4d467c8c4271aaaad4e097040'
R53_CHECKSUMS='4aa8cf13cd8fb9068c66e71d7cd360e14153648af33b923e49c1ba518fd107d3'
ADMISSION_SHA='d9206d8513ab794d146a710cf7a274cea893d864afb6c7c8aed533d017eda106'
ACTUAL_PROOF='dd061034f891ea5ab8220a6593234d644025feec0fdd4342fb2d03655e677a3a'
ROUTE='frontier-four-r56-spacing-three-pilot.html'
BOOT='runtime/boot-verified-r56-four.mjs';HOST='runtime/r53-spacing-render-admission.mjs'
MANIFEST='r56-four-manifest.json'
OUT=Path('/tmp/vc-r56-four-private-'+PACK_SHA[:16])
def canonical(v):return (json.dumps(v,separators=(',',':'),sort_keys=True)+'\n').encode()
def row(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def frombytes(b):return {'bytes':len(b),'sha256':bsha(b)}
def checked(p,r):
 ck(p.is_file() and not p.is_symlink() and row(p)==r,'exact source or stage artifact '+str(p))
def once(s,a,b):
 ck(s.count(a)==1,'exact one source anchor '+a[:80]);return s.replace(a,b)
def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode('ascii')
def safe(k):
 ck(isinstance(k,str) and not k.startswith('/') and not any(x in ('.','..','') for x in k.split('/')) and ':' not in k and chr(92) not in k,'unsafe path');return k
def verify_admission(pin):
 ck(pin==ADMISSION_SHA,'exact independent root confirmed admission pin required')
 a=ADMIT/'candidate-admission-receipt.json';exact_file(a,pin);r=json.loads(a.read_text())
 expected={'schema':'vc-r56-private-post-export-candidate-admission/1','pass':True,'private':True,'public':False,'actual_original_export_process':True,'old_original_export_gate_remains_held':True,'no_new_export':True,'browser':False,'stem':STEM,'main_scene':SCENE,'engine_sha256':ENGINE_SHA,'template_sha256':TEMPLATE_SHA,'original_hold_sha256':HOLD_SHA,'prior_native_proof_sha256':PRIOR_SHA,'actual_post_export_native_proof_sha256':ACTUAL_PROOF,'actual_post_export_source':POST_SOURCE,'actual_post_export_imports':POST_IMPORTS,'model_source_sha256':MODEL_SHA,'traffic_source_sha256':R49_SHA,'pack_sha256':PACK_SHA,'renderer_source_activation_pending':True}
 ck(all(r.get(k)==v for k,v in expected.items()),'exact independent admission receipt')
 p=ADMIT/'actual-post-export-native-route-proof.json';exact_file(p,ACTUAL_PROOF);q=json.loads(p.read_text())
 ck(q['pass'] is True and q['native_run'] is True and q['new_export'] is False and q['process_exit']==0 and q['old_export_remains_held'] is True and q['actual_post_export_imports']==POST_IMPORTS and q['actual_post_export_source']==POST_SOURCE and q['actual_pack_sha256']==PACK_SHA,'actual independent native proof')
 verify_actual(q['route']);exact_file(ADMIT/'native.log',r['actual_post_export_native_log_sha256'])
 exact_file(ADMIT/'post-export-byte-audit.json',r['post_export_byte_audit_sha256'])
 audit= json.loads((ADMIT/'post-export-byte-audit.json').read_text())
 current,*_=audit_candidate()
 ck(audit==current and audit['packed_resource_proof']==r['packed_resource_proof'] and audit['actual_unqualified_outputs']==r['actual_outputs'],'actual current all packaged imported hash audit')
 return r

def source_plan():
 exact_file(R48.parent/'manifest.json',R48_MANIFEST);base=json.loads((R48.parent/'manifest.json').read_text())['files']
 exact_file(R53/'source-pins.json',R53_PINS);pins=json.loads((R53/'source-pins.json').read_text())
 exact_file(R53/'runtime-layout.json',R53_LAYOUT);layout=json.loads((R53/'runtime-layout.json').read_text())
 exact_file(R53/'SHA256SUMS',R53_CHECKSUMS)
 for line in (R53/'SHA256SUMS').read_text().splitlines():
  h,k=line.split(maxsplit=1);exact_file(R53/safe(k),h)
 ck(layout['original_r48_package_manifest_sha256']==R48_MANIFEST and layout['no_old_launcher_or_static_config'] is True,'exact layout provenance')
 exact_file(R48/'compatibility-expansion-r48.html',layout['original_html_sha256'])
 prior={k:v for k,v in pins['inputs'].items() if k.startswith('runtime/')}
 ck(len(prior)==pins['closure_size']==206,'206 reviewed source closure')
 for k,h in prior.items():exact_file(R48/safe(k),h);ck(base[k]['sha256']==h,'source pin matches actual package '+k)
 for k,r in layout['files'].items():checked(R48/safe(k),r);ck(base[k]==r,'exact layout package row '+k)
 overlay={'runtime/'+p.name:p for p in (R53/'web').glob('*.mjs')}
 ck(len(overlay)==27 and set(pins['current_geometry_ports'])=={k.removeprefix('runtime/') for k in overlay if k in prior},'25 source ports and two new files')
 # R53 static scene+console review; explicitly include the seven additional
 # literal dynamic-market and verified portrait loader dependencies.
 todo=set(prior)|set(overlay);closure=set()
 while todo:
  k=todo.pop()
  if k in closure:continue
  closure.add(k);p=overlay.get(k,R48/k);ck(p.is_file(),'actual exact module '+k)
  for s in re.findall(r"""['"](\./[^'"\s]+\.mjs)['"]""",p.read_text()):
   y='runtime/'+s[2:];safe(y)
   if y not in closure:todo.add(y)
 extra=closure-set(prior)-set(overlay)
 ck(extra=={'runtime/'+n for n in ['compatibility-r22-market-exchange.mjs','r285-market-exchange-clerestory.mjs','r285-market-exchange.mjs','r285-market-geometry-clerestory.mjs','r285-market-geometry.mjs','verified-command-portraits-r10.mjs','verified-command-portraits-stable-r10.mjs']} and len(closure)==215,'exact explicit 7 reviewed literal dependencies')
 for f in pins['scope_fences_left_untouched']:
  k='runtime/'+f['file'];ck(k in closure and k not in overlay and sha(R48/k)==f['sha256'],'old feature-specific fence retained')
 files={k:overlay.get(k,R48/k) for k in closure}
 files.update({k:R48/k for k in layout['files']})
 files.update({k:R48/k for k in base if k.startswith(('assets/','licenses/'))})
 for k in ['runtime/vc-loading-keyart-5749d0bb507d.webp','vc-r3-icon-180.png','.nojekyll']:files[k]=R48/k
 entries={}
 for k,p in sorted(files.items()):
  safe(k);r=row(p);entries[k]=r
  if k not in overlay:ck(base.get(k)==r,'exact inherited package bytes '+k)
  if k.startswith('runtime/'):ck(not re.search(r'(?:^|/)(?:vc-static-config|vc-compatibility|vc-compat-expansion|compatibility-expansion-r48-integrate)',k),'no old launcher/static config')
 ck(HOST in overlay and (R53/'web/r53-spacing-render-admission.mjs').read_text().count("export const QUALIFIED_PACK_SHA256='';")==1,'host template unactivated')
 source={'schema':'vc-r56-exact-render-source-closure/1','base_manifest_sha256':R48_MANIFEST,'source_pins_sha256':R53_PINS,'layout_sha256':R53_LAYOUT,'exact_template_rows':entries,'boot_template_sha256':sha(HERE/'boot-verified-r56-four.mjs.inc'),'runtime_closure_modules':sorted(closure),'explicit_extra_modules':sorted(extra),'native_host_no_lease':True,'old_specialized_fences_preserved':pins['scope_fences_left_untouched']}
 return files,entries,source,bsha(canonical(source)),layout
def html(raw,cfg,engine_sri,host_sri,boot_sri,layout):
 style="""<style>
#r56-three-toggle,#r56-three-note{position:fixed;z-index:2147483500;right:max(8px,env(safe-area-inset-right));font:600 13px/1.25 system-ui;color:#eee3bf;background:#23332c;border:1px solid #b69b62;border-radius:5px;padding:8px 10px}
#r56-three-toggle{top:max(64px,calc(env(safe-area-inset-top) + 52px));min-width:44px;min-height:44px;touch-action:manipulation}
#r56-three-note{bottom:max(64px,calc(env(safe-area-inset-bottom) + 52px));pointer-events:none}
#r56-three-toggle[hidden],#r56-three-note[hidden]{display:none!important}
</style>"""
 head='\n'+'\n'.join('<link rel="stylesheet" href="'+k+'">' for k in layout['css_order'])+'\n<script type="importmap">'+json.dumps(layout['importmap'],separators=(',',':'))+'</script>\n<link id="r56-host-module" rel="modulepreload" href="'+HOST+'" integrity="'+host_sri+'" crossorigin="anonymous">\n'+style+'\n'
 raw=once(raw,'</head>',head+'</head>')
 raw=once(raw,'</canvas>','</canvas>\n<button id="r56-three-toggle" type="button" hidden disabled>試用 3D 戰場</button>\n<div id="r56-three-note" role="status" aria-live="polite" hidden></div>')
 raw=once(raw,'<script src="'+STEM+'.js"></script>','<script id="r56-native-engine" src="'+STEM+'.js" integrity="'+engine_sri+'" crossorigin="anonymous"></script>')
 cfgstr=json.dumps(cfg,separators=(',',':')).replace('<','\\u003c')
 new='<script type="application/json" id="r56-native-config">'+cfgstr+'</script>\n<script type="module" src="'+BOOT+'" integrity="'+boot_sri+'" crossorigin="anonymous"></script>'
 raw,n=re.subn(r'<script>\s*const GODOT_CONFIG = \{[^\n]+\};.*?</script>',lambda m:new,raw,count=1,flags=re.S)
 ck(n==1 and '<canvas id="canvas">' in raw and 'engine.startGame(' not in raw and 'engine.installServiceWorker(' not in raw and 'vc-static-config' not in raw and 'ValleyCrownRenderBridge' not in raw,'exact fresh native HTML')
 return raw.encode()
def stage(out,pin):
 r=verify_admission(pin);files,entries,template,source_hash,layout=source_plan()
 ck(not out.exists() and out.parent.is_dir() and all(os.stat(p).st_dev==os.stat(out.parent).st_dev for p in [HELD,R48]),'fresh same-filesystem private stage')
 outputs=r['actual_outputs'];pack=outputs[STEM+'.pck'];pp=STEM+'-'+PACK_SHA+'.pck'
 wasm={**outputs[STEM+'.wasm'],'path':STEM+'.wasm'};engine={**outputs[STEM+'.js'],'path':STEM+'.js','sri':sri(outputs[STEM+'.js']['sha256'])}
 host=files[HOST].read_text()
 for k,v in [('QUALIFIED_PACK_SHA256',PACK_SHA),('QUALIFIED_ROUTE_PROOF_SHA256',ACTUAL_PROOF),('QUALIFIED_RENDER_SOURCE_SHA256',source_hash)]:host=once(host,"export const "+k+"='';","export const "+k+"='"+v+"';")
 hb=host.encode();final={**entries,HOST:frombytes(hb)}
 m={'schema':'vc-r56-private-spacing-three-stage-manifest/1','private':True,'public':False,'wire':'vc-r53-spacing-three-render/1','profile':'vc-r51-spacing-four/1','model':'vc-r50-timber-reserved-contacts/1','geometry':'v15_civic_crossroads_4p_geometry_v1','mainScene':SCENE,'stem':STEM,'saveMode':'fresh_only_codec_unqualified','nativeCanvasRequired':True,'nativeDrawLease':False,'originalExportGateHeld':True,'noNewExport':True,'originalHoldSha256':HOLD_SHA,'admissionReceiptSha256':pin,'actualPostExportNativeProofSha256':ACTUAL_PROOF,'renderSourceSha256':source_hash,'hostModuleSRI':sri(final[HOST]['sha256']),'pack':{**pack,'path':pp},'wasm':wasm,'engineJS':engine,'finalRendererFiles':final}
 mb=canonical(m);mk=frombytes(mb);boot=(HERE/'boot-verified-r56-four.mjs.inc').read_text()
 for k,v in {'__MANIFEST_SHA__':mk['sha256'],'__MANIFEST_BYTES__':str(mk['bytes']),'__ADMISSION_SHA__':pin,'__PACK_SHA__':PACK_SHA,'__PROOF_SHA__':ACTUAL_PROOF,'__RENDER_SOURCE_SHA__':source_hash}.items():boot=once(boot,k,v)
 bb=boot.encode();raw=(HELD/(STEM+'.html')).read_text()
 cfg=json.loads(re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',raw)[0]);sizes=cfg['fileSizes'].copy();sizes.pop(STEM+'.pck');sizes[pp]=pack['bytes'];cfg['fileSizes']=sizes;cfg['mainPack']=pp;cfg['persistentPaths']=[];cfg['ensureCrossOriginIsolationHeaders']=False
 xb=html(raw,cfg,engine['sri'],m['hostModuleSRI'],sri(bsha(bb)),layout)
 out.mkdir();verified={}
 for k,p in files.items():
  if k==HOST:continue
  dst=out/k;dst.parent.mkdir(parents=True,exist_ok=True)
  # actual pinned inputs hardlinked; generated/modified output independent
  os.link(p,dst);checked(dst,entries[k]);verified[k]=entries[k]
 for k in OUTPUT-{STEM+'.html'}:
  name=pp if k==STEM+'.pck' else k;src=HELD/k;dst=out/name
  ck(name not in verified,'no duplicate output');os.link(src,dst);checked(dst,outputs[k]);verified[name]=outputs[k]
 for name,b in {HOST:hb,BOOT:bb,MANIFEST:mb,ROUTE:xb,'r56-render-source-closure.json':canonical(template)}.items():
  dst=out/name;dst.parent.mkdir(parents=True,exist_ok=True);ck(name not in verified,'no overwrite')
  with dst.open('xb') as f:f.write(b)
  verified[name]=frombytes(b);checked(dst,verified[name])
 for k in [HOST,BOOT]+[k for k in files if k.startswith('runtime/') and k.endswith('.mjs')]:
  p=subprocess.run(['node','--check',str(out/k)],capture_output=True,text=True)
  ck(p.returncode==0,'actual staged JS syntax '+k+' '+p.stderr[:200])
 ck({str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()}==set(verified),'exact closed stage inventory')
 ck(all(row(out/k)==v for k,v in verified.items()),'final stage byte readback')
 result={'schema':'vc-r56-private-native-spacing-three-stage/1','private':True,'public':False,'browser':False,'actual_native_post_export_qualification':True,'original_held_export_preserved':True,'native_canvas_required':True,'native_draw_lease':False,'new_export':False,'host_protocol':m['wire'],'route':ROUTE,'stage_path':str(out),'pack':m['pack'],'manifest_sha256':mk['sha256'],'original_hold_sha256':HOLD_SHA,'candidate_admission_receipt_sha256':pin,'actual_post_export_native_proof_sha256':ACTUAL_PROOF,'render_source_sha256':source_hash,'source_closure_modules':len(template['runtime_closure_modules']),'final_host_sha256':final[HOST]['sha256'],'actual_boot_sha256':bsha(bb),'old_specialized_fences_untouched':len(template['old_specialized_fences_preserved']),'verified_at_stage':verified,'old_launchers_or_legacy_pack_staged':False,'hardlinks_no_copy':True,'actual_browser_qualification_pending':True}
 write_new(out/'stage-receipt.json',result)
 return {'stage':str(out),'route':ROUTE,'stage_receipt_sha256':sha(out/'stage-receipt.json'),'manifest_sha256':mk['sha256'],'pack':result['pack'],'render_source_sha256':source_hash,'source_closure_modules':result['source_closure_modules'],'file_count':len(verified),'browser':False}
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-audit',action='store_true');ap.add_argument('--admission-sha256');ap.add_argument('--out',type=Path,default=OUT);a=ap.parse_args()
 if a.source_audit:
  f,e,t,h,l=source_plan();print(clean_json({'source_audit':True,'source_closure_modules':len(t['runtime_closure_modules']),'files':len(e),'render_source_sha256':h,'browser':False,'stage':False}))
 else:print(clean_json(stage(a.out.resolve(),a.admission_sha256)))
