#!/usr/bin/env python3
"""One actual R283 round tower witness; 1280×720 actual game frame plus optional current exact native masonry and safe ordinary pool qualification, no retry."""
import argparse,base64,hashlib,importlib.util,json,math,os,pathlib,re,tempfile,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
PINS=__import__('json').loads((D/'frozen-pins.json').read_text()) if (D/'frozen-pins.json').is_file() else {};S=W/PINS.get('source_directory','missing-exact-current-source');OLD=W/'vc-r150-native-chainmail-ridge-browser-proof'
P=W/'vc-r150-chainmail-ridge-web-prep/capture_once.py';CAP=(1280,720)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def get(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
need(sha(P)=='7fee58fc7a4f92d5108b93e07d956b156dbdb7c9cb54c48832fe6d892b5a7550','exact prior actual Web witness source')
spec=importlib.util.spec_from_file_location('r150_witness',P);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
h.RUN_CAP_SECONDS=420
VER=PINS.get('readback_version','R283');need(re.fullmatch(r'R[0-9]+',VER) is not None,'exact pinned current Web global version')
h.READ=h.READ.replace('R150',VER).replace('r150',VER.lower()).replace('observed:true,drawingBuffer:', 'observed:true,actualContextLost:gl.isContextLost(),drawingBuffer:').replace('actualGLTargetWitness:window.__r127GLWitness??null,touches:', 'actualGLTargetWitness:window.__r127GLWitness??null,actualCanvasBudget:window.ValleyCrownR161CanvasBudget?.()??null,touches:')
h.PASSIVE=h.PASSIVE.replace('R150',VER).replace('r150',VER.lower()).replace((P.parent/'webgl-actual-target-witness.js').read_text(),(D/'webgl-actual-target-witness.js').read_text())
h.READ=h.READ.replace('touches:window.__nativeOnlyTouches','route:window.ValleyCrownR222NativeRoute??null,touches:window.__nativeOnlyTouches')
# Revalidate same-task clone with exact current masonry gate, just as pre-read.
_anchor='if(!end.all){'
need(h.WITNESS_JS.count(_anchor)==1,'exact prior same-task clone anchor')
h.WITNESS_JS=h.WITNESS_JS.replace(_anchor,'''const currentRepairEnd=actualCurrentRepairDecision(immutableData,opts.repairArgs);
  if(!end.all||!currentRepairEnd){''')
h.WITNESS_JS=h.WITNESS_JS.replace("phase:'after_full_clone'","phase:'after_full_clone',actualRepairAfterClone:currentRepairEnd")
h.WITNESS_JS=h.WITNESS_JS.replace("actualSameTaskReadAndGate:true,actualPollCount:","actualSameTaskReadAndGate:true,actualRepairAfterClone:currentRepairEnd,actualPollCount:")
h.GLUE_JS+=r'''
function actualProgressiveTarget(q){
 const n=q.title?.r126_native_render_quality,st=n?.r174_progressive_startup,g=q.actualGLTargetWitness,d=n?.requested_internal_pixel_dimensions;
 if(JSON.stringify(n?.actual_canvas_backing)!=='[1280,720]'||!n?.actual_canvas_budget_admitted||![1,1.05].some(x=>Number.isFinite(n?.actual_scale_property)&&Math.abs(n.actual_scale_property-x)<.0001)||Math.abs(n.actual_scale_property-n.auto_selected_scale)>.0001||!Array.isArray(d)||JSON.stringify(d)!==JSON.stringify([Math.round(1280*n.auto_selected_scale),Math.round(720*n.auto_selected_scale)])||n.requested_internal_pixels!==d[0]*d[1]||d[0]*d[1]>1050000||d[0]>1440||d[1]>1440||st?.schema!=='vc-r174-native-staged-quality/1'||st.actual_gpu_completion_verified!==false||st.physical_phone_verified!==false||String(st.actual_current_model_id)!==String(native(q)?.presentation_lease?.offer?.model_instance)||!Number.isFinite(st.actual_stage_cap)||!d||n.actual_scale_property>st.actual_stage_cap+.0001||!g?.actualDrawTargetObserved)return false;
 const draw=g.actualLatestByDimensions?.[d.join('x')];if(!draw||JSON.stringify(draw.dimensions)!==JSON.stringify(d)||!Number.isFinite(draw.drawBrowserMs)||performance.now()-draw.drawBrowserMs<0||performance.now()-draw.drawBrowserMs>1500)return false;
 if(draw.kind==='actual_default_framebuffer'){if(d[0]!==1280||d[1]!==720)return false;}
 else if(!g.actualAllocations?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d))||!g.actualFramebufferAttachments?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d)))return false;
 q.actualProgressiveTarget={dimensions:d,actualDraw:draw,actualNativeStage:st,actualGpuCompletionMeasured:false};return true;
}
function exactWorldCameraAtActualAspect(view,prior){
 if(!view||!prior||Object.keys(view).length!==Object.keys(prior).length)return false;
 const r=view.logical_rect,p=prior.logical_rect;
 if(!Array.isArray(r)||r.length!==4||r[0]!==0||r[1]!==0||!Number.isFinite(r[2])||!Number.isFinite(r[3])||r[2]<=0||r[3]<=0||Math.abs(r[2]/r[3]-16/9)>.00001)return false;
 if(!Array.isArray(p)||p.length!==4||Math.abs(p[2]/p[3]-16/9)>.00001)return false;
 return Object.keys(prior).filter(k=>k!=='logical_rect').every(k=>JSON.stringify(view[k])===JSON.stringify(prior[k]));
}
function currentValidNativeCamera(view){
 if(!view||!Array.isArray(view.logical_rect)||view.logical_rect.length!==4||!view.logical_rect.every(Number.isFinite)||view.logical_rect[2]<=0||view.logical_rect[3]<=0)return false;
 return Number.isFinite(view.orthographic_size)&&view.orthographic_size>0&&Array.isArray(view.focus)&&view.focus.length===3&&view.focus.every(Number.isFinite)&&Array.isArray(view.position)&&view.position.length===3&&view.position.every(Number.isFinite)&&Array.isArray(view.basis)&&view.basis.length===3&&view.basis.every(r=>Array.isArray(r)&&r.length===3&&r.every(Number.isFinite));
}
function actualBaseOpening(q,args){
 const n=q.readback?.native,c=q.nativeCanvas,g=q.actualGLTargetWitness,a=q.readback?.actualPackAdoption,b=q.actualCanvasBudget,now=performance.now();
 const drawAge=Number.isFinite(g?.actualAnyLastDrawBrowserMs)?now-g.actualAnyLastDrawBrowserMs:null;
 // Exact fresh host/session/backing still checked by the separate strict
 // witness. Responsive world-camera match and optional target allocation
 // are observations, never a false blocker of a genuine current base image.
 const gates={
  nativeActive:n?.active===true,nativePositiveTick:Number.isSafeInteger(n?.tick)&&n.tick>=1,nativeModelIdentity:typeof n?.presentation_lease?.offer?.model_instance==='string'&&n.presentation_lease.offer.model_instance.length>0,
  actualPositiveLivingOwnActor:n?.actors?.some(x=>x.seat===0&&x.hp>0)===true,actualLivingOwnKeep:n?.keeps?.some(x=>x.id===0&&x.team===0&&x.alive===true)===true,nativeCameraFinite:currentValidNativeCamera(n?.view),
  canvasOpaque:c?.opacity==='1',actualWebGLContext:c?.actualWebGLContext?.observed===true,actualWebGLContextNotLost:c?.actualWebGLContext?.actualContextLost===false,
  drawingBufferExact:JSON.stringify(c?.actualWebGLContext?.drawingBuffer)==='[1280,720]',physicalCssAndBackExact:c?.width===1280&&c?.height===720&&JSON.stringify(c?.rect)==='[0,0,1280,720]',
  actualPositiveDrawObserved:Number.isSafeInteger(g?.actualAnyDrawCount)&&g.actualAnyDrawCount>0,actualPositiveDrawAge:drawAge!==null&&drawAge>=0&&drawAge<=1500,
  packAdoptedSchema:a?.schema==='vc-r179-exclusive-verified-mainpack/1',packExactAlias:a?.actualSameBackingBuffer===true,packExternalRefDropped:a?.actualExternalRefDropped===true,packNoPreloadQueue:a?.actualPackPreloadQueueUsed===false,packWasmVerifiedFirst:a?.actualWasmVerifiedBeforePack===true,packNoRSSClaim:a?.actualHeapOrRSSMeasured===false,packExactBytes:a?.actualBytes===args.packBytes,packExactPath:a?.actualPath===args.packPath
 };
 const optional={
  exactPriorWorldCamera:exactWorldCameraAtActualAspect(n?.view,args.view),
  actualLogicalAspect:Array.isArray(n?.view?.logical_rect)?n.view.logical_rect[2]/n.view.logical_rect[3]:null,
  budgetSchema:b?.schema==='vc-r161-native-canvas-budget/1',budgetResizePolicy:b?.engineCanvasResizePolicy===0,budgetActualBacking:JSON.stringify(b?.actualCanvas)==='[1280,720]',budgetActualCss:JSON.stringify(b?.actualCssRect)==='[1280,720]',budgetDpr:b?.devicePixelRatio===1,budgetPixelCap:b?.cap?.pixels===1000000,budgetAxisWidth:b?.cap?.width===1440,budgetAxisHeight:b?.cap?.height===1440,budgetMaxDeviceRatio:b?.cap?.maxDeviceRatio===2,budgetRequestExact:b?.requested?.width===1280&&b?.requested?.height===720,budgetNoPendingResize:b?.pendingResize===false,
  knownRenderTargetDraw:g?.actualDrawTargetObserved===true,knownRenderTargetAge:Number.isFinite(g?.actualLastTargetDrawBrowserMs)?now-g.actualLastTargetDrawBrowserMs:null,emptyNativeSelection:n?.hud?.selected?.length===0,noNativePending:n?.hud?.pending===''
 };
 const ok=Object.values(gates).every(x=>x===true),key=args.settle?.key??'initial_or_post';
 const old=window.__vcR197BasePredicateDiagnostic,prev=old?.phaseKey===key?old:null;
 const counts={...(prev?.failedGateCounts??{})};for(const k of Object.keys(gates))if(gates[k]!==true)counts[k]=(counts[k]??0)+1;
 const row={requiredGates:gates,optionalObservations:optional,allRequired:ok,actualNativeTick:n?.tick??null,actualNativeSession:n?.session??null,actualNativeModel:n?.presentation_lease?.offer?.model_instance??null,actualCurrentCamera:n?.view??null,actualCanvas:c??null,actualCanvasBudget:b??null,actualPositiveDrawCount:g?.actualAnyDrawCount??null,actualPositiveDrawAgeMs:drawAge,actualPositiveDrawMethod:g?.actualAnyLastDrawMethod??null,actualPositiveDrawFramebufferDefault:g?.actualAnyLastDrawFramebufferDefault??null,actualPositiveDrawKnownDimensions:g?.actualAnyLastDrawKnownDimensions??null,browserMs:now};
 window.__vcR197BasePredicateDiagnostic={phaseKey:key,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last:row};
 if(!ok)return false;
 q.actualBaseNativeFrame={actualPositiveDrawCount:g.actualAnyDrawCount,actualDraw:{method:g.actualAnyLastDrawMethod,framebufferDefault:g.actualAnyLastDrawFramebufferDefault,knownDimensions:g.actualAnyLastDrawKnownDimensions},actualLastDrawMs:g.actualAnyLastDrawBrowserMs,actualGpuCompletionMeasured:false,actualModel:n.presentation_lease.offer.model_instance,actualNativeTick:n.tick,actualBasePredicate:row};
 return true;
}


'''
h.GLUE_JS+=(D/'masonry-gate.js').read_text()+'\n'
def wait_base(run,label,args,cap):
 ident=h.value_js(run.ident);arg=h.value_js(args)
 expr="()=>{"+h.WITNESS_JS+"\n"+h.GLUE_JS+";const cfg="+arg+",expected="+ident+";const gate=q=>{const n=q.readback?.native;if(!n||(expected!==null&&(n.session!==expected[0]||n.presentation_lease?.offer?.model_instance!==expected[1])))return false;return actualCurrentRepairDecision(q,cfg);};return captureOneAtomicCurrentNativeSample("+h.READ+",gate,{requireArtStamp:false,repairArgs:cfg,targetBacking:[1280,720],phaseLabel:"+h.value_js(label)+"});}"
 try:
  obj=run.page.wait_for_function(expr,timeout=run.remain(cap),polling=700).json_value()
  need(obj['actualWitness']['all'] and obj['actualWitness']['actualSameTaskReadAndGate'],'strict current native-only base frame sample');need(obj['actualWitness'].get('actualRepairAfterClone') is True,'exact native base gate and independent optional tower/masonry/pool gates survive same-task clone');obj['actualWitness']['predicate_scope']='native_current_base_and_independent_repair_roles' if args.get('requireRepair') else 'native_base_opening_not_optional_materials'
  q=obj['q'];run.r['last_atomic_witness']=obj;run.persist()
  if run.ident is not None:need(h.identity(q)==run.ident,'same native current identity')
  run.checkpoint(label,tick=h.tick(q),native_session=h.identity(q),witness=obj['actualWitness'])
  return q
 except Exception:
  try:run.r['last_failed_witness_diagnostic']=run.page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
  except Exception:pass
  try:run.r['actual_base_predicate_diagnostic']=run.page.evaluate("()=>window.__vcR197BasePredicateDiagnostic??null")
  except Exception:pass
  try:run.r['actual_masonry_last_diagnostic']=run.page.evaluate("()=>window.__vcR270MasonryDiagnostic??null");run.r['actual_pool_last_diagnostic']=run.page.evaluate("()=>window.__vcR274PoolDiagnostic??null");run.r['actual_repair_last_diagnostic']=run.page.evaluate("()=>window.__vcR274RepairDiagnostic??null")
  except Exception:pass
  run.r['blocked_phase']=label;run.persist();raise
def world_camera_equal(a,b):
 try:return set(a)==set(b) and all(a[k]==b[k] for k in b if k!='logical_rect') and all(v['logical_rect'][:2]==[0,0] and abs(v['logical_rect'][2]/v['logical_rect'][3]-16/9)<.00001 for v in (a,b))
 except (KeyError,ZeroDivisionError,TypeError):return False
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args();st=a.stage.resolve()
 rp=st/'stage-receipt.json';r=get(rp);need(sha(rp)==PINS['actual_stage_sha256'] and r['schema']==PINS['stage_schema'] and r['native_only_private'] and not r['public'] and r.get('native_export_reused',False)==PINS['native_export_reused'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and r['actual_prior_stage_sha256']==PINS['prior_stage_sha256'] and r['transport_patch_sha256']==PINS['transport_patch_sha256']=='9156af9782c3eb0ecbfae46fa71c526bcf7ff650aaa07d45ba272ac20b51450f' and r['actual_prior_r180_adoption_proof_sha256']=='7a535564ef0fc95a796e88591debc6a297fd4786003558fe813afa15ac14ce2a' and r['actual_current_source_receipt_sha256']==PINS['source_receipt_sha256'] and r['actual_current_import_receipt_sha256']==PINS['import_receipt_sha256'] and r['actual_private_engine_glue_sha256']==PINS['adopted_engine_js_sha256'] and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven'],'exact distinct private adopted stage')
 need(sha(W/'vc-r269-integrated-private-source/actual-native-masonry-receipt.json')==PINS['actual_native_masonry_proof_sha256']=='6b59f1028e4cf487548ed155a0b57d7808a5e4714176ab9b68d4c26772e92295','exact prior R269 native material proof (not R273 native proof)')
 ex=W/PINS['actual_export_directory']/'export-receipt.json';e=get(ex)
 need(sha(ex)==r['actual_export_sha256']==PINS['actual_export_sha256'] and e['actual_export'] and e['source_receipt_sha256']==sha(S/PINS['source_receipt_name'])==PINS['source_receipt_sha256'] and e['actual_import_receipt_sha256']==sha(S/'actual-import-receipt.json')==PINS['import_receipt_sha256'],'exact actual corrected source/import/export')
 files=r['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for k,v in files.items():
  f=st/k;need(not f.is_symlink() and f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'actual exact staged '+k)
 mf=st/'native-only-manifest.json';m=get(mf);flags=PINS['private_user_args'];need(len(flags)==16 and flags[-2:]==['--r263-original-fort-masonry-private','--r278-native-fort-round-shoulders-private'] and all('ibl' not in x and 'msaa' not in x for x in flags),'exact explicit native masonry plus R278 round tower; no IBL/MSAA')
 need(sha(mf)==r['manifest_sha256'] and m['schema']==PINS['manifest_schema'] and m['private_user_args']==flags and m['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and m['engine_glue']['sha256']==PINS['adopted_engine_js_sha256'] and m['pack']['sha256']==r['pack_sha256']==e['pack_sha256']==PINS['actual_pack_sha256'] and m['native_art_proof_sha256']==PINS['actual_native_proof_sha256'],'exact pack/manifest/private flags/native route proof')
 boot=re.sub(r'\s+','',(st/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])'
 need(sha(st/'runtime/r161-canvas-budget.mjs')=='99d2f6d1af1efbf50d8b9b44ef03fbc3064f16e54a4e545aab963c001c3ba454' and guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]") and 'budget=mountNativeCanvasBudget(canvas);conste=newEngine({...cfg,canvasResizePolicy:0})' in boot and "constadopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256})" in boot and 'e.preloadFile(pack,p.path)' not in boot and 'pack=null;' in boot and 'actualExternalRefDropped:true' in boot and 'actualPackPreloadQueueUsed:false' in boot and sha(st/(m['stem']+'.js'))==PINS['adopted_engine_js_sha256'],'exact actual official capped boot before Engine')
 prior_receipt=W/'vc-r197-native-high-output-opening-browser-proof/receipt.json';prior=get(prior_receipt);prior_img=prior_receipt.parent/prior['screenshot']['path']
 need(sha(prior_receipt)=='0eeadcbc5f5032232fc3883a206994c9d1ee1fbd31ebfa83b00546efa28bd65d' and prior['pass'] and prior['screenshot']['qualified'] and sha(prior_img)=='d347056eaaf8f9cc584735be2a8bb2e38afc46b0e8b62fb659cf4ff859943716' and prior['screenshot']['raster']==[1280,720],'actual prior R197 1280×720 camera reference only')
 prior_view=prior['opening_capture_pre']['readback']['native']['view'];need(prior_view==prior['opening_capture_post']['readback']['native']['view'],'prior exact stable world camera')
 before_receipt=W/'vc-r274-native-web-safe-understory-browser-proof/receipt.json';before=get(before_receipt);before_img=before_receipt.parent/before['screenshot']['path']
 need(sha(before_receipt)=='624ae0839210c91c3ee81aa027d9c6da5bcd10a28004e6bfc10a2509360c4501' and before['pass'] and before['screenshot']['qualified'] and sha(before_img)=='822111b35f7767e0eebae69e0abcf64f40e59340119b867ff2f907502ff65c6f' and before['opening_capture_pre']['readback']['native']['view']==before['opening_capture_post']['readback']['native']['view']==prior_view,'actual R274 old shape same camera and backing')
 isolated=W/'vc-r279-integrated-horse-web-round-fort-prep/actual-isolated-observer/receipt.json';need(sha(isolated)=='0be32742d518b76dfab2a83a89195ef14f392db6cec16d48327955c01813c550' and get(isolated)['pass'],'prior R279 isolated native tower proof only')
 # Disk and cloud memory headroom only. No automatic fallback to a different
 # resolution, no repeated attempt. An unsafe guard is a truthful no-run.
 import shutil
 need(shutil.disk_usage(a.out.parent).free>=110*1024**2 and shutil.disk_usage('/tmp').free>=128*1024**2,'minimum fresh browser evidence disk headroom')
 kb=next(int(x.split()[1]) for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'));need(kb>=2400*1024,'minimum cloud available memory for one actual native 1280×720 browser')
 a.out.mkdir(exist_ok=False);start=time.monotonic();result={'schema':'vc-r283-native-round-tower-web-raster/1','actual_prior_R274_before_raw_sha256':sha(before_receipt),'actual_prior_R274_before_image_sha256':sha(before_img),'actual_prior_R279_isolated_tower_sha256':sha(isolated),'actual_tower_bracket_qualified':False,'actual_prior_r269_native_masonry_proof_sha256':PINS['actual_native_masonry_proof_sha256'],'actual_same_run_old1k_raster_qualified':False,'actual_same_run_before_after_claim':False,'actual_ibl_requested':False,'actual_art_scope':'round_towers_masonry_and_safe_ordinary_pool_independent_only','actual_native_base_frame_pass':False,'actual_masonry_bracket_qualified':False,'actual_regular_pool_bracket_qualified':False,'actual_manual_visual_quality_pending':True,'actual_browser_run':True,'private':True,'public':False,'phone_verified':False,'actual_raster':False,'actual_visual_capture_pass':False,'native_opening_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':sha(rp),'pack_sha256':m['pack']['sha256'],'_started':start,'failure':None,'blocked_phase':None,'actual_prior_paid_and_scout_regression_not_repeated':True}
 def persist():save(a.out/'receipt.json',result)
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def ok(self):
   u=urlsplit(self.path);return not u.query and not u.fragment and not u.netloc and u.path.startswith('/') and u.path[1:] in files
  def do_GET(self):
   if not self.ok():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.ok():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port)
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r197-visual-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':1280,'height':720},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda x:result['page_errors'].append(str(x)[:1000]));page.on('request',lambda x:result['requests'].append({'url':x.url,'method':x.method}));page.on('response',lambda x:result['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console);cdp=ctx.new_cdp_session(page);run=h.Session(page,cdp,result,persist,start+420)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(h.PASSIVE);page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrown"+VER+"NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.some(b=>b.name==='NewSpacingFour')}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(h.READ);ad=q['readback'].get('actualPackAdoption') or {};need(ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path'],'actual exclusive pack adoption before native title touch');result['actual_pack_adoption_before_title']=ad;persist();t=q['title'];b=next(z for z in t['buttons'] if z['name']=='NewSpacingFour');c=q['nativeCanvas'];modes=t.get('r158_title_modes') or {};result['actual_title_modes']=modes;route=q.get('route') or {};rt=route.get('title_observation') or {};rows=route.get('buttons') or [];need(route.get('schema')=='vc-r222-private-native-duel-route/1' and route.get('state')=='hub' and route.get('current_count')==4 and route.get('web_admission')==[2,4] and route.get('native_canvas_only') is True and route.get('native_duel_command_host') is False and rt.get('schema')=='vc-r222-live-concrete-native-title/1' and rt.get('actual_expected_script')==rt.get('actual_observed_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(rt.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and len(rows)==3 and {z.get('action') for z in rows}=={'mode_2','mode_4','start_selected'} and all(z.get('actual_exact_connected_callback') is True and z.get('pressed_connections')==1 for z in rows),'exact actual native title callbacks');result['actual_current_route_title']=route
   need(c['rect']==[0,0,1280,720] and [c['width'],c['height']]==[1280,720] and modes.get('actual_router_attached') and modes.get('actual_router_admitted_modes')==[2,4] and modes.get('actual_selected_count')==4 and modes.get('actual_default_four') and not modes.get('actual_layout_hold') and modes.get('actual_primary_name')=='NewSpacingFour' and not modes.get('public_admission_changed') and t.get('r148_continue',{}).get('actual_enabled') is True,'actual Web native title default four and admitted 2/4 plus gated Continue')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native primary title target')
   x,y,w,z=b['rect'];vw,vh=t['viewport'];xy=[(x+w/2)*1280/vw,(y+z/2)*720/vh];need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title canvas hit')
   run.checkpoint('attempt_title',point=xy,actual_backing=c);run.direct_touch('title',xy,0)
   args={'view':prior_view,'packBytes':m['pack']['bytes'],'packPath':m['pack']['path']}
   opening=wait_base(run,'actual_current_native_base_opening_initial',args,cap=200000);run.ident=h.identity(opening);run.check_events('title',opening,0)
   result['initial_opening_actual']=opening;result['native_opening_pass']=True;result['actual_initial_base_predicate_diagnostic']=page.evaluate('()=>window.__vcR197BasePredicateDiagnostic??null');persist()
   browser_now=page.evaluate('()=>performance.now()')
   settle_args={**args,'requireRepair':True,'openingCamera':opening['readback']['native']['view'],'deadlineBrowserMs':browser_now+80000}
   pre=wait_base(run,'actual_current_native_repair_or_base_before_capture',settle_args,cap=105000)
   result['actual_towers_pre']=pre.get('actualR278Towers')
   result['actual_masonry_pre']=pre.get('actualMasonry')
   result['actual_pool_pre']=pre.get('actualR272Pool')
   result['actual_repair_pre']=pre['actualRepairDecision']
   need(pre['touches']==opening['touches'] and len(pre['touches'])==2,'only actual one title touch; no battle input')
   result['opening_capture_pre']=pre;result['native_opening_pass']=True;result['actual_pack_adoption']=pre['readback']['actualPackAdoption']
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses']);need(result['actual_pack_transfer'],'actual exact native pack transferred');persist()
   img=a.out/'actual-r283-native-round-tower-opening-1280x720.png';result['cdp_capture_attempted']=True;persist();run.remain();data=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True);need(data.startswith(b'\x89PNG\r\n\x1a\n'),'actual compositor PNG');img.write_bytes(data)
   with Image.open(img) as im:need(im.format=='PNG' and im.size==CAP,'actual compositor dimensions');im.verify()
   # Observe actual captured pixels only; no resize, enhancement or fabricated
   # frame. Reject effectively uniform compositor output as gameplay proof.
   with Image.open(img) as im:
    rgb=im.convert('RGB');sample=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];lumas=[(77*r+150*g+29*b)/256 for r,g,b in sample];result['actual_compositor_nonuniformity']={'actual_sample_count':len(sample),'actual_sample_distinct_rgb':len(set(sample)),'actual_luma_range':[min(lumas),max(lumas)],'actual_raw_same_size':True}
   nonuniform=len(set(sample))>=32 and max(lumas)-min(lumas)>=16
   result['actual_raster']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'raster':list(CAP),'actual_browser_pixels':True,'qualified':False};persist();need(nonuniform,'actual compositor raster effectively uniform; preserve actual unqualified image')
   post_now=page.evaluate('()=>performance.now()')
   post_args={**settle_args,'afterDrawMs':pre['actualBaseNativeFrame']['actualLastDrawMs'],'deadlineBrowserMs':post_now+12000}
   post=wait_base(run,'actual_current_native_repair_or_base_after_capture',post_args,cap=35000)
   result['actual_towers_post']=post.get('actualR278Towers');result['opening_capture_post']=post;result['actual_masonry_post']=post.get('actualMasonry');result['actual_pool_post']=post.get('actualR272Pool');result['actual_repair_post']=post['actualRepairDecision'];persist()
   need(post['touches']==pre['touches']==opening['touches'] and len(post['touches'])==2,'one title touch throughout')
   need(pre['readback']['native']['view']==post['readback']['native']['view']==opening['readback']['native']['view']==prior_view,'actual same exact R274/R197 native world camera before/after')
   need(h.identity(post)==run.ident and all(pre['nativeCanvas'][k]==post['nativeCanvas'][k] for k in ('rect','width','height','reportedDevicePixelRatio','effectiveBackingDpr')) and pre['nativeCanvas']['actualWebGLContext']['drawingBuffer']==post['nativeCanvas']['actualWebGLContext']['drawingBuffer']==[1280,720] and pre['readback']['actualPackAdoption']==post['readback']['actualPackAdoption'] and not result['source_errors'] and not result['page_errors'],'actual same current native model/backing/adoption; responsive camera match separately reported')
   result['actual_prior_r197_world_camera_equal']=all(world_camera_equal(q['readback']['native']['view'],prior_view) for q in (pre,post))
   result['actual_same_current_camera_bracket']=True
   result['actual_current_camera_bracket']=[pre['readback']['native']['view'],post['readback']['native']['view']]
   result['actual_prior_r197_camera_scale_orientation_equal']=True
   result['actual_prior_r197_camera_reference_only']={'receipt_sha256':sha(prior_receipt),'image_sha256':sha(prior_img),'prior_camera':prior_view,'actual_same_world_camera':result['actual_prior_r197_world_camera_equal'],'actual_same_1280x720_output':True,'actual_same_run_before_after':False,'actual_baseline_delivered':False}
   result['actual_native_base_frame_pass']=True
   material_ok=all(q['actualRepairDecision']['masonryCurrentQualified'] is True for q in (pre,post)) and pre.get('actualMasonry',{}).get('material')==post.get('actualMasonry',{}).get('material')
   pool_ok=all(q['actualRepairDecision']['poolCurrentQualified'] is True for q in (pre,post))
   tower_ok=all(q['actualRepairDecision']['towersCurrentQualified'] is True for q in (pre,post)) and pre.get('actualR278Towers',{}).get('actualTowerReceipt')==post.get('actualR278Towers',{}).get('actualTowerReceipt')
   result['actual_tower_bracket_qualified']=tower_ok
   result['actual_tower_scope']={'actual_native_current_count':2 if tower_ok else None,'actual_native_total_triangles':9544 if tower_ok else None,'actual_original_role_pixels':[2048,2048,2048] if tower_ok else [],'actual_same_model_receipt_bracket_qualified':tower_ok,'actual_manual_visual_quality_pending':True}
   result['actual_masonry_bracket_qualified']=material_ok
   result['actual_regular_pool_bracket_qualified']=pool_ok
   result['actual_visual_capture_pass']=True
   result['screenshot'].update({'qualified':True,'actual_native_tick_bracket':[h.tick(pre),h.tick(post)],'exact_image_tick_not_observed':True,'actual_masonry_bracket_qualified':material_ok,'actual_regular_pool_bracket_qualified':pool_ok,'actual_tower_bracket_qualified':tower_ok,'scope':'actual current native 1280×720 raster with exact same current and prior world camera, positive real draw bracket; independent towers/masonry and ordinary pool qualification only as recorded, manual visual quality not checked here, no causal/per-pixel or phone/public claim'})
   result['actual_masonry_scope']={'current_role_triangles':9766 if material_ok else None,'new_normal_and_arm_top_pixels':[2048,2048] if material_ok else [],'existing_diffuse_reused':True if material_ok else None,'actual_raster_current_qualified':material_ok,'actual_same_run_old1k_raster_qualified':False,'actual_pixel_level_role_mask_or_causal_claim':False,'actual_gpu_completion_measured':False,'actual_phone_verified':False}
   result['actual_understory_scope']={'actual_pool_bracket_qualified':pool_ok,'pre_regular_count':(pre.get('actualR272Pool') or {}).get('actualPoolCount'),'post_regular_count':(post.get('actualR272Pool') or {}).get('actualPoolCount'),'actual_manual_raster_fix_claimed':False,'actual_offending_GPU_draw_or_causal_root_verified':False}
   result['actual_current_render_backing']={'actual_compositor_dimensions':[1280,720],'actual_canvas_and_drawing_buffer_dimensions':[1280,720],'actual_draw_before':pre['actualBaseNativeFrame'],'actual_draw_after':post['actualBaseNativeFrame'],'actual_higher_output_or_aa_claim':False}
   persist();ctx.close()
 except Exception as exc:result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-start;result['pass']=bool(result['actual_visual_capture_pass'] and not result['failure'] and not result['source_errors'] and not result['page_errors']);result.pop('_started',None);persist();print(json.dumps({k:result.get(k) for k in ('pass','actual_visual_capture_pass','blocked_phase','failure')}));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
