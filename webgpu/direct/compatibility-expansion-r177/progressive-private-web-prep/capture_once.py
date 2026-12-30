#!/usr/bin/env python3
"""One actual private R177 matched opening visual, no repeated gameplay input."""
import argparse,base64,hashlib,importlib.util,json,math,os,pathlib,re,tempfile,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
PINS=__import__('json').loads((D/'frozen-pins.json').read_text()) if (D/'frozen-pins.json').is_file() else {};S=W/PINS.get('source_directory','missing-exact-current-source');OLD=W/'vc-r150-native-chainmail-ridge-browser-proof'
P=W/'vc-r150-chainmail-ridge-web-prep/capture_once.py';CAP=(960,540)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def get(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
need(sha(P)=='7fee58fc7a4f92d5108b93e07d956b156dbdb7c9cb54c48832fe6d892b5a7550','exact prior actual Web witness source')
spec=importlib.util.spec_from_file_location('r150_witness',P);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
h.RUN_CAP_SECONDS=360
h.READ=h.READ.replace('R150','R177').replace('r150','r177').replace('actualGLTargetWitness:window.__r127GLWitness??null,touches:', 'actualGLTargetWitness:window.__r127GLWitness??null,actualCanvasBudget:window.ValleyCrownR161CanvasBudget?.()??null,touches:')
h.PASSIVE=h.PASSIVE.replace('R150','R177').replace('r150','r177').replace((P.parent/'webgl-actual-target-witness.js').read_text(),(D/'webgl-actual-target-witness.js').read_text())
art=h.ART_JS.replace('&&currentStableTrace(q)&&privatePilotFlags(q)','&&currentStableTrace(q)&&privatePilotFlags(q)&&n.r148_continue?.actual_enabled===true')
quality=h.OPENING_QUALITY_JS.replace("quality?.schema==='vc-r126-bounded-native-ssaa/1'","quality?.schema==='vc-r161-native-adaptive-clarity/1'&&quality.actual_canvas_budget_admitted===true&&quality.actual_high_quality_requested===true").replace('quality.actual_scale_property===1.25&&quality.auto_selected_scale===1.25','[1,1.05,1.15,1.25,1.3,1.4].some(x=>Math.abs(quality.actual_scale_property-x)<.0001)&&Math.abs(quality.actual_scale_property-quality.auto_selected_scale)<.0001').replace('quality.requested_internal_pixel_dimensions?.[0]===1200&&quality.requested_internal_pixel_dimensions?.[1]===675','quality.requested_internal_pixel_dimensions?.[0]===Math.round(960*quality.auto_selected_scale)&&quality.requested_internal_pixel_dimensions?.[1]===Math.round(540*quality.auto_selected_scale)&&quality.requested_internal_pixels===quality.requested_internal_pixel_dimensions[0]*quality.requested_internal_pixel_dimensions[1]').replace('g.id===id&&g.actual_top_source_alpha_preserved','g.id===id&&g.actual_r149_mature_composition_bound===true&&g.actual_top_source_alpha_preserved').replace('&&n.native_private_civic?.actual_view_active',"&&e?.r149_woodland_composition?.schema==='vc-r149-native-authored-mature-crown-composition-private/1'&&e.r149_woodland_composition.actual_current_complete_groves>=2&&e.r149_woodland_composition.actual_added_triangles_per_grove===0&&e.r149_woodland_composition.new_texture_bytes===0&&n.native_private_civic?.actual_view_active")
h.GLUE_JS+=r'''
function actualProgressiveTarget(q){
 const n=q.title?.r126_native_render_quality,st=n?.r174_progressive_startup,g=q.actualGLTargetWitness,d=n?.requested_internal_pixel_dimensions;
 if(st?.schema!=='vc-r174-native-staged-quality/1'||st.actual_gpu_completion_verified!==false||st.physical_phone_verified!==false||String(st.actual_current_model_id)!==String(q.aim?.model_instance)||!Number.isFinite(st.actual_stage_cap)||!d||n.actual_scale_property>st.actual_stage_cap+.0001||!g?.actualDrawTargetObserved)return false;
 const draw=g.actualLatestByDimensions?.[d.join('x')];if(!draw||JSON.stringify(draw.dimensions)!==JSON.stringify(d)||!Number.isFinite(draw.drawBrowserMs)||performance.now()-draw.drawBrowserMs<0||performance.now()-draw.drawBrowserMs>1500)return false;
 if(draw.kind==='actual_default_framebuffer'){if(d[0]!==960||d[1]!==540)return false;}
 else if(!g.actualAllocations?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d))||!g.actualFramebufferAttachments?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d)))return false;
 q.actualProgressiveTarget={dimensions:d,actualDraw:draw,actualNativeStage:st,actualGpuCompletionMeasured:false};return true;
}
function currentR177Visual(q){
 const r=q.title?.native_lead_roof,o=q.title?.native_original_ore_detail,g=q.actualGLTargetWitness,c=q.actualCanvasBudget,n=q.title?.r126_native_render_quality,b=n?.actual_canvas_budget_readback;
 if(r?.schema!=='vc-r154-native-pitched-slate-roof-private/1'||!r.actual_bound||r.actual_surface_finish!=='cc0_roof_slates_02'||r.triangles!==94||JSON.stringify(r.actual_diffuse_normal_arm_dims)!=='[2048,1024,1024]'||r.source_photo_sha256!=='5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4'||!r.actual_exact_surface_positions_normals_colors_retained||!r.actual_original_query_retained||!r.actual_original_mesh_retained_for_restore||r.error)return false;
 const ore=o?.actual_current_ore_rows?.filter(x=>x.id===2&&x.kind===2&&x.owner===0&&x.left>0&&x.same_actual_mesh&&x.actual_triangles===2040&&x.original_query_pose_retained&&x.original_fallback_retained&&x.actual_native_current_mask?.length>0&&x.actual_diffuse_pixels===2048&&x.actual_normal_pixels===1024&&x.actual_arm_pixels===1024&&x.source_glb_sha256==='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'&&x.source_pins?.diff?.sha==='90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3'&&x.source_pins?.normal?.sha==='0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa'&&x.source_pins?.arm?.sha==='c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87'&&x.actual_r151_material_properties?.profile==='vc-r151-native-weathered-mineral-rock-private/1'&&x.actual_r151_material_properties.actually_bound&&x.actual_crop_witness?.actual_projected_visual_in_viewport&&x.actual_crop_witness?.actual_projected_visual_hud_clear&&native(q).stocks?.some(z=>z.id===2&&z.owner===0&&z.left>0&&z.kind===2))??[];
 if(ore.length!==1||o.error||o.public_quality_admitted!==false)return false;
 if(c?.schema!=='vc-r161-native-canvas-budget/1'||c.engineCanvasResizePolicy!==0||JSON.stringify(c.actualCanvas)!=='[960,540]'||JSON.stringify(c.actualCssRect)!=='[960,540]'||c.devicePixelRatio!==1||c.cap?.pixels!==1000000||c.cap?.width!==1440||c.cap?.height!==1440||c.cap?.maxDeviceRatio!==2||c.requested?.width!==960||c.requested?.height!==540||c.pendingResize!==false||b?.schema!==c.schema||b.engineCanvasResizePolicy!==0||JSON.stringify(b.actualCanvas)!=='[960,540]'||!actualProgressiveTarget(q)||!q.nativeCanvas?.actualWebGLContext?.observed||H(q).selected.length!==0||H(q).pending!=='')return false;
 if(q.title.native_armored_spear_private?.native_woven_semantic_source?.enabled!==true||q.title.native_archer_wool_private?.private_enabled!==true||q.title.native_armored_spear_private?.native_helmet_semantic_source?.enabled!==true)return false;
 q.actualCurrentOre=ore[0];return true;
}
'''
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args();st=a.stage.resolve()
 rp=st/'stage-receipt.json';r=get(rp);need(sha(rp)==PINS['actual_stage_sha256'] and r['schema']=='vc-r177-native-only-stage-receipt/1' and r['native_only_private'] and not r['public'],'exact actual private stage')
 ex=W/'vc-r177-native-only-export'/'export-receipt.json';e=get(ex)
 need(sha(ex)==r['actual_export_sha256']==PINS['actual_export_sha256'] and e['actual_export'] and e['source_receipt_sha256']==sha(S/PINS['source_receipt_name'])==PINS['source_receipt_sha256'] and e['actual_import_receipt_sha256']==sha(S/'actual-import-receipt.json')==PINS['import_receipt_sha256'],'exact actual corrected source/import/export')
 files=r['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for k,v in files.items():
  f=st/k;need(not f.is_symlink() and f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'actual exact staged '+k)
 mf=st/'native-only-manifest.json';m=get(mf);flags=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot']
 need(sha(mf)==r['manifest_sha256'] and m['schema']=='vc-r177-private-native-only-stage/1' and m['private_user_args']==flags and m['pack']['sha256']==r['pack_sha256']==e['pack_sha256']==PINS['actual_pack_sha256'] and m['native_art_proof_sha256']==PINS['actual_native_proof_sha256'],'exact pack/manifest/private flags/native route proof')
 boot=re.sub(r'\s+','',(st/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])'
 need(sha(st/'runtime/r161-canvas-budget.mjs')=='99d2f6d1af1efbf50d8b9b44ef03fbc3064f16e54a4e545aab963c001c3ba454' and guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]") and 'budget=mountNativeCanvasBudget(canvas);conste=newEngine({...cfg,canvasResizePolicy:0})' in boot,'exact actual official capped boot before Engine')
 prior=get(OLD/'receipt.json');oldimg=OLD/prior['screenshot']['path'];need(sha(OLD/'receipt.json')=='c49ff6fc66a40c6e773951d065df8a2f16207a294c1aa00041fc522cef0061b3' and prior['screenshot']['qualified'] and sha(oldimg)=='cf2ebc0008437d5b36b52ca5d431b178208f4c118510df31b58fd995192b2bac','prior actual R150 opening')
 prior_view=prior['opening_capture_pre']['readback']['native']['view'];need(prior_view==prior['opening_capture_post']['readback']['native']['view'],'prior exact matched camera')
 a.out.mkdir(exist_ok=False);start=time.monotonic();result={'schema':'vc-r177-actual-current-unified-visual-native-web-proof/1','actual_browser_run':True,'private':True,'public':False,'phone_verified':False,'actual_raster':False,'actual_visual_capture_pass':False,'native_opening_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':sha(rp),'pack_sha256':m['pack']['sha256'],'_started':start,'failure':None,'blocked_phase':None,'actual_prior_paid_and_scout_regression_not_repeated':True}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r177-visual-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':960,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda x:result['page_errors'].append(str(x)[:1000]));page.on('request',lambda x:result['requests'].append({'url':x.url,'method':x.method}));page.on('response',lambda x:result['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console);cdp=ctx.new_cdp_session(page);run=h.Session(page,cdp,result,persist,start+360)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(h.PASSIVE);page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrownR177NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(h.READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas'];modes=t.get('r158_title_modes') or {};result['actual_title_modes']=modes
   need(c['rect']==[0,0,960,540] and [c['width'],c['height']]==[960,540] and modes.get('actual_router_attached') and modes.get('actual_router_admitted_modes')==[4] and modes.get('actual_selected_count')==4 and modes.get('actual_default_four') and not modes.get('actual_layout_hold') and modes.get('actual_primary_name')=='NewSpacingFour' and not modes.get('public_admission_changed') and t.get('r148_continue',{}).get('actual_enabled') is True,'actual Web native title default four only and gated Continue')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native primary title target')
   x,y,w,z=b['rect'];vw,vh=t['viewport'];xy=[(x+w/2)*960/vw,(y+z/2)*540/vh];need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title canvas hit')
   run.checkpoint('attempt_title',point=xy,actual_backing=c);run.direct_touch('title',xy,0)
   pred='q=>('+art+')(q)&&('+quality+')(q)&&actualLightingGate(q)&&currentR177Visual(q)'
   pre=run.wait('actual_current_adaptive_opening_before_capture',pred,cap=200000);run.ident=h.identity(pre);run.check_events('title',pre,0)
   need(pre['readback']['native']['view']==prior_view and h.current_witness(pre)['model_instance']==run.ident[1],'exact prior R150 camera and current authoritative source');result['opening_capture_pre']=pre;result['native_opening_pass']=True
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses']);need(result['actual_pack_transfer'],'actual exact native pack transferred');persist()
   img=a.out/'actual-r177-unified-native-opening-960x540.png';result['cdp_capture_attempted']=True;persist();run.remain();data=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True);need(data.startswith(b'\x89PNG\r\n\x1a\n'),'actual compositor PNG');img.write_bytes(data)
   with Image.open(img) as im:need(im.format=='PNG' and im.size==CAP,'actual compositor dimensions');im.verify()
   result['actual_raster']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'raster':list(CAP),'actual_browser_pixels':True,'qualified':False};persist()
   post=run.wait('actual_current_adaptive_opening_after_capture',pred,cap=35000);result['opening_capture_post']=post;persist()
   need(h.identity(post)==run.ident and post['readback']['native']['view']==pre['readback']['native']['view']==prior_view and pre['nativeCanvas']==post['nativeCanvas'] and pre['actualCurrentOre']['id']==post['actualCurrentOre']['id']==2 and pre['actualCurrentOre']['actual_crop_witness']['actual_projected_visual_rect']==post['actualCurrentOre']['actual_crop_witness']['actual_projected_visual_rect'] and not result['source_errors'] and not result['page_errors'],'actual same current model/camera/backing/ore and prior R150 camera')
   result['actual_matched_prior_r150_camera']=True;result['actual_visual_capture_pass']=True;result['screenshot'].update({'qualified':True,'actual_native_tick_bracket':[h.tick(pre),h.tick(post)],'exact_image_tick_not_observed':True,'scope':'actual current native slate, mature grove and weathered ore source binding, observed genuine current progressive target draw calls; exact capture tier only if equal before/after; output960x540, no phone/public claim'})
   result['actual_current_optional_helmet_and_berry_bindings']={'helmet_before':pre['title']['native_armored_spear_private'].get('native_helmet_semantic_source'),'helmet_after':post['title']['native_armored_spear_private'].get('native_helmet_semantic_source'),'berry_before':pre['title'].get('native_current_satellite_berry'),'berry_after':post['title'].get('native_current_satellite_berry'),'claim_separate_helmet_or_berry_raster':False};result['actual_render_quality']={'native_before':pre['title']['r126_native_render_quality'],'native_after':post['title']['r126_native_render_quality'],'actual_gl_before':pre['actualGLTargetWitness'],'actual_gl_after':post['actualGLTargetWitness'],'actual_internal_target_before':pre['actualProgressiveTarget'],'actual_internal_target_after':post['actualProgressiveTarget'],'exact_captured_internal_target_if_same':pre['actualProgressiveTarget']['dimensions'] if pre['actualProgressiveTarget']['dimensions']==post['actualProgressiveTarget']['dimensions'] else None,'actual_1_4_target_observed_in_capture_bracket':any(x['actualProgressiveTarget']['dimensions']==[1344,756] for x in (pre,post)),'actual_compositor_resolution':[960,540],'actual_gpu_completion_or_fps_not_measured':True};persist()
   # Genuine identical camera region crops, no resizing or enhancement.
   oldore=next(x for x in prior['opening_capture_pre']['title']['native_original_ore_detail']['actual_current_ore_rows'] if x['id']==2);rs=[oldore['actual_crop_witness']['actual_projected_visual_rect'],pre['actualCurrentOre']['actual_crop_witness']['actual_projected_visual_rect']]
   box=[max(0,math.floor(min(z[0] for z in rs)-5)),max(0,math.floor(min(z[1] for z in rs)-5)),min(960,math.ceil(max(z[0]+z[2] for z in rs)+5)),min(540,math.ceil(max(z[1]+z[3] for z in rs)+5))]
   result['actual_matched_crops']={}
   for label,rect in [('castle_roof_region',[500,145,660,295]),('forest_region',[340,300,450,435]),('ore_id2',box)]:
    imgs=[]
    for ver,src in [('r150-before',oldimg),('r177-after',img)]:
     out=a.out/f'{ver}-{label}.png'
     with Image.open(src) as im:im.crop(tuple(rect)).save(out)
     imgs.append({'path':out.name,'sha256':sha(out),'source_sha256':sha(src)})
    result['actual_matched_crops'][label]={'crop_box':rect,'images':imgs,'same_camera_and_backing':True,'no_resize_or_enhancement':True,'scope':'same fixed screen region, not exact mesh-pixel segmentation' if label!='ore_id2' else 'actual prior/current projected native ore union'}
   persist();ctx.close()
 except Exception as exc:result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-start;result['pass']=bool(result['actual_visual_capture_pass'] and not result['failure'] and not result['source_errors'] and not result['page_errors']);result.pop('_started',None);persist();print(json.dumps({k:result.get(k) for k in ('pass','actual_visual_capture_pass','blocked_phase','failure')}));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
