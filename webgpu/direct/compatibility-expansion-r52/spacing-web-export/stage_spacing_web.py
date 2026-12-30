#!/usr/bin/env python3
"""Future private isolated content-addressed native canvas stage.
Only accepts exact actual new export and prior native proof-equivalence.
No existing route updates or deployment; no engine/browser execution."""
import argparse,base64,hashlib,json,os,re,shutil
from pathlib import Path
from build_spacing_web import (HERE,STEM,SCENE,PROFILE,GEOMETRY,MODEL,NATIVE_MODEL,SAVE_MODE,OLD_PACKS,OUTPUT_NAMES,PINS_SHA,pins,sha,claim,validate_actual_route,verify_pack_and_html,once)
BOOT='boot-host-verified-spacing-r52.mjs'
ROUTE='frontier-spacing-r52.html'
MANIFEST='spacing-r52-manifest.json'
SHA=re.compile(r'^[a-f0-9]{64}$')
def bsha(b):return hashlib.sha256(b).hexdigest()
def exact_file(path,row):
 if not isinstance(row,dict) or not SHA.fullmatch(str(row.get('sha256',''))) or not isinstance(row.get('bytes'),int) or row['bytes']<1 or path.is_symlink() or not path.is_file() or path.stat().st_size!=row['bytes'] or sha(path)!=row['sha256']:raise ValueError('exact exported file mismatch '+str(path))
def verify_export(export):
 p=pins();r=json.loads((export/'export-receipt.json').read_text())
 expected={'schema':'vc-r52-private-spacing-native-export/1','private':True,'public':False,'actual_export':True,'browser':False,'stem':STEM,'main_scene':SCENE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'native_model':NATIVE_MODEL,'save_mode':SAVE_MODE,'source_pins_sha256':PINS_SHA,'r38_source':p['r38_source'],'r38_imports':p['r38_imports'],'qualified_r51_source':p['actual_r51_source'],'qualified_r51_imports':p['actual_r51_imports'],'source_equivalence_verified':True,'prior_native_proof_sha256':p['actual_r51_receipt_sha256'],'prior_native_log_sha256':p['actual_r51_run_log_sha256'],'prior_model_log_sha256':p['actual_r50_receipt_log_sha256'],'native_proof_runs':0,'export_runs':1,'tool_sha256':p['target_engine_sha256'],'template_sha256':p['target_web_template_sha256']}
 if any(r.get(k)!=v for k,v in expected.items()):raise ValueError('wrong actual native export receipt')
 claim(export/'prior-native-qualification.json',p['actual_r51_receipt_sha256']);validate_actual_route(json.loads((export/'prior-native-qualification.json').read_text()))
 claim(export/'export.log',r['export_log_sha256']);claim(export/'packed-resource-proof.json',r['packed_resource_proof_sha256'])
 if set(r['outputs'])!=OUTPUT_NAMES:raise ValueError('wrong actual closed export outputs')
 for n,f in r['outputs'].items():
  if Path(n).name!=n:raise ValueError('unexpected export output name')
  exact_file(export/n,f)
 if r['outputs'][STEM+'.pck']['sha256'] in OLD_PACKS:raise ValueError('old pack not allowed')
 actual=verify_pack_and_html(export)
 if actual!=json.loads((export/'packed-resource-proof.json').read_text()):raise ValueError('actual packed resource inspection differs')
 return p,r

def prepare_html(raw,cfg,engine_sri,boot_sri):
 # Retain exact generated Godot native canvas/status layout and original
 # icon/splash/engine paths. Only replace engine tag and boot config/script.
 raw=once(raw,'<script src="'+STEM+'.js"></script>','<script id="spacing-native-engine" src="'+STEM+'.js" integrity="'+engine_sri+'" crossorigin="anonymous"></script>')
 newcfg=json.dumps(cfg,separators=(',',':')).replace('<','\\u003c')
 replacement='<script type="application/json" id="spacing-native-config">'+newcfg+'</script>\n<script type="module" src="'+BOOT+'" integrity="'+boot_sri+'" crossorigin="anonymous"></script>'
 raw,n=re.subn(r'<script>\s*const GODOT_CONFIG = \{[^\n]+\};.*?</script>',lambda m:replacement,raw,count=1,flags=re.S)
 if n!=1 or 'engine.startGame(' in raw or 'ValleyCrownRenderBridge' in raw or 'engine.installServiceWorker(' in raw or raw.count('<canvas id="canvas">')!=1:raise ValueError('old generated auto-loader/canvas change mismatch')
 return raw

def sri(h):return 'sha256-'+base64.b64encode(bytes.fromhex(h)).decode('ascii')

def stage(export,out_parent,host_source):
 export=export.resolve();parent=out_parent.resolve()
 if not parent.is_dir() or parent==export or export in parent.parents:raise ValueError('isolated existing stage parent required')
 p,r=verify_export(export);claim(host_source,p['host_source_sha256'])
 pack=r['outputs'][STEM+'.pck'];ph=pack['sha256'];pp=STEM+'-'+ph+'.pck'
 out=parent/('spacing-r52-'+ph)
 if out.exists() or out==export or out in export.parents:raise ValueError('fresh content-addressed output only')
 wasm=r['outputs'][STEM+'.wasm'];js=r['outputs'][STEM+'.js'];proof=p['actual_r51_receipt_sha256']
 manifest={'schema':'vc-r52-private-spacing-canvas-stage-manifest/1','private':True,'public':False,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'nativeModel':NATIVE_MODEL,'mainScene':SCENE,'executable':STEM,'saveMode':SAVE_MODE,'nativeCanvasRequired':True,'priorNativeProofSha256':proof,'exportReceiptSha256':sha(export/'export-receipt.json'),'packedResourceProofSha256':r['packed_resource_proof_sha256'],'hostSourceSha256':p['host_source_sha256'],'pack':dict(pack,path=pp),'wasm':dict(wasm,path=STEM+'.wasm'),'engineJS':dict(js,path=STEM+'.js',sri=sri(js['sha256'])),'otherEngineAssets':{k:v for k,v in r['outputs'].items() if k not in [STEM+'.html',STEM+'.pck',STEM+'.wasm',STEM+'.js']}}
 mb=(json.dumps(manifest,separators=(',',':'),sort_keys=True)+'\n').encode();mh=bsha(mb)
 # One SRI module contains the independently verified exact host source,
 # with only two explicit empty qualification constants filled by real export
 # and prior native route proof. No Blob imports or legacy host.
 host=host_source.read_text()
 host=once(host,"export const QUALIFIED_PACK_SHA256='';","export const QUALIFIED_PACK_SHA256='"+ph+"';")
 host=once(host,"export const QUALIFIED_ROUTE_PROOF_SHA256='';","export const QUALIFIED_ROUTE_PROOF_SHA256='"+proof+"';")
 boot=(HERE/'boot-verified-spacing-r52.mjs.inc').read_text()
 for a,b in {'__MANIFEST_SHA__':mh,'__MANIFEST_BYTES__':str(len(mb)),'__PACK_SHA__':ph,'__WASM_SHA__':wasm['sha256'],'__JS_SHA__':js['sha256'],'__ROUTE_PROOF_SHA__':proof,'__HOST_SOURCE_SHA__':p['host_source_sha256']}.items():boot=once(boot,a,b)
 content=(host+'\n'+boot).encode();boot_hash=bsha(content)
 raw=(export/(STEM+'.html')).read_text()
 configs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',raw)
 if len(configs)!=1:raise ValueError('actual loader config')
 cfg=json.loads(configs[0]);sizes=cfg['fileSizes'].copy();sizes.pop(STEM+'.pck');sizes[pp]=pack['bytes'];cfg['fileSizes']=sizes;cfg['mainPack']=pp
 # Fresh-only native run: explicitly do not mount old Godot persistent paths.
 cfg['persistentPaths']=[];cfg['ensureCrossOriginIsolationHeaders']=False
 html=prepare_html(raw,cfg,sri(js['sha256']),sri(boot_hash)).encode()
 # Stage only independent native export, not a clone of the old product site.
 # Hardlink read-only by convention, not chmod (which would mutate input);
 # integrity readback detects any later byte drift. Same-FS avoids huge copies.
 if os.stat(export).st_dev!=os.stat(parent).st_dev:raise ValueError('HOLD stage parent must share export filesystem to avoid duplicate large pack')
 out.mkdir()
 files={}
 for n,row in r['outputs'].items():
  if n==STEM+'.html':continue
  name=pp if n==STEM+'.pck' else n
  os.link(export/n,out/name);exact_file(out/name,row);files[name]=row
 for n,data in {MANIFEST:mb,BOOT:content,ROUTE:html}.items():
  with (out/n).open('xb') as f:f.write(data)
  files[n]={'bytes':len(data),'sha256':bsha(data)}
 result={'schema':'vc-r52-private-spacing-native-canvas-stage/1','private':True,'public':False,'actual_export':True,'browser':False,'native_canvas_required':True,'host_protocol':'vc-r51-native-spacing-render/1','route':ROUTE,'stage_directory':out.name,'pack':manifest['pack'],'manifest_sha256':mh,'export_receipt_sha256':manifest['exportReceiptSha256'],'prior_native_proof_sha256':proof,'verified_at_stage':files,'hardlinks_no_copy':True}
 (out/'stage-receipt.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['export','out-parent']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--host-source',type=Path,default=HERE/'native-spacing-host-r51.mjs')
 a=p.parse_args();print(json.dumps(stage(a.export,a.out_parent,a.host_source),indent=2))
