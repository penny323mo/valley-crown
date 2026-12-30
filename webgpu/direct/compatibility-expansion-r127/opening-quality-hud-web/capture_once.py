#!/usr/bin/env python3
"""Private R127 one native opening and one real compositor ore visual capture."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
CAPTURE_BACKING=(960,540)
RUN_CAP_SECONDS=300
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def identity(q):
 n=q['readback']['native'];return [n['session'],n['presentation_lease']['offer']['model_instance']]
def hud(q):return q['readback']['native']['hud']
def tick(q):return q['readback']['native']['tick']
def current_witness(q):return q['title']['native_paid_market_witness']
def value_js(obj):return json.dumps(obj,separators=(',',':'))
READ="()=>{const r=window.ValleyCrownR127NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false,actualWebGLContext:(()=>{try{const gl=window.__r116ActualWebGL;if(!gl||gl.canvas!==c)return {observed:false};return {observed:true,drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],defaultContextAntialias:gl.getContextAttributes()?.antialias??null,internalMSAARenderbufferObserved:false,configuredNoAAIsSourceSettingNotGPUMeasurement:true};}catch(_){return {observed:false};}})()}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,actualGLTargetWitness:window.__r127GLWitness??null,touches:window.__nativeOnlyTouches??[]};}"
PASSIVE=r"""{
const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__r116ActualWebGL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
window.__nativeOnlyTouches=[];window.__r116PassiveInput=[];
for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel'])addEventListener(type,e=>{
 const t=performance.now(),c=document.getElementById('canvas'),isPointer=type.startsWith('pointer'),p=window.ValleyCrownR90FourNativeAim??null;
 const points=isPointer?[{x:e.clientX,y:e.clientY,id:e.pointerId}]:Array.from(e.changedTouches??[],z=>({x:z.clientX,y:z.clientY,id:z.identifier}));
 // Record the DOM event first. Native snapshot callbacks are not needed to
 // observe transport delivery and cannot prevent that observation.
 const row={type,trusted:e.isTrusted,pointerType:isPointer?e.pointerType:'touch',x:points[0]?.x??null,y:points[0]?.y??null,target:e.target?.id||'',browserMs:t,points,actualDomHit:points.length>0&&points.every(z=>document.elementFromPoint(z.x,z.y)===c),actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:null};
 window.__r116PassiveInput.push(row);
 if(isPointer&&(type==='pointerdown'||type==='pointerup'))window.__nativeOnlyTouches.push(row);
 try{row.actualCurrentNativeScope=window.ValleyCrownR127NativeScope?.()??null;}catch(_){row.scopeError=true;}
},{capture:true,passive:true});
}"""
ART_JS="q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;const quality=n?.r126_native_render_quality;return n?.active&&n.tick>=40&&quality?.schema==='vc-r126-bounded-native-ssaa/1'&&quality.explicit_private_mode===true&&quality.actual_manual_override===false&&quality.actual_scale_property===1.25&&quality.auto_selected_scale===1.25&&quality.native_input_projection_changed===false&&quality.actual_canvas_backing?.[0]===960&&quality.actual_canvas_backing?.[1]===540&&quality.requested_internal_pixel_dimensions?.[0]===1200&&quality.requested_internal_pixel_dimensions?.[1]===675&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&n.native_hud?.actual_native_command_identity_retained===true&&n.native_hud?.actual_controls?.minimap?.name==='TacticalMap'&&n.native_hud?.actual_controls?.minimap?.rect?.[2]===184&&n.native_hud?.actual_controls?.minimap?.rect?.[3]===199&&n.native_hud?.actual_controls?.select_worker?.name==='R119SelectVisibleWorker'&&n.native_hud?.actual_controls?.select_worker?.rect?.[2]===54&&n.native_hud?.actual_controls?.select_worker?.rect?.[3]===54&&e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.ground_photo_response_profile==='vc-r125-original-photo-forward/1'&&e?.actual_normal_maps_bound&&n.native_hd?.native_ground_actual_bound&&n.native_hd?.ground_source_pixels?.[0]===2048&&n.native_hd?.ground_source_pixels?.[1]===2048&&n.native_hd?.ground_source_sha256?.[0]==='8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'&&n.native_hd?.ground_source_sha256?.[1]==='e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'&&e?.normal_source_sha256?.[0]==='df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'&&e?.normal_source_sha256?.[1]==='e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'&&e?.actual_leaf_mip_textures_bound&&e?.forest_tiny_mip_coverage_derivative?.actual_current_complete_derivative_groves_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.actual_top_source_alpha_preserved===true&&g.actual_tiny_mip_coverage_derivative_bound===true&&g.source_color_grade_alpha_preserved===false&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_materials_bound===true&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_rows?.length===3))&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;}"
PASSIVE=(D/'webgl-actual-target-witness.js').read_text()+PASSIVE
WITNESS_JS=(D/'fresh-witness-functions.js').read_text()
# Browser-only passive state and current exact points; no command injection.
GLUE_JS=r'''
function native(q){return q.readback.native}
function H(q){return native(q).hud}
function W(q){return q.title.native_paid_market_witness}
function same(q,ident){const n=native(q);return !ident||(n.session===ident[0]&&n.presentation_lease.offer.model_instance===ident[1]);}
function oreGate(q,requiredId=null){
 const o=q.title.native_original_ore_detail;
 if(o?.schema!=='vc-r122-native-ore-detail/1'||o.error||o.shared_map_count!==3||o.public_quality_admitted!==false)return false;
 const rows=o.actual_current_ore_rows?.filter(r=>(requiredId===null||r.id===requiredId)&&r.kind===2&&r.owner===0&&r.left>0&&r.same_actual_mesh&&r.actual_triangles===2040&&r.original_query_pose_retained&&r.original_fallback_retained&&r.actual_native_current_mask?.length>0&&r.source_glb_sha256==='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'&&r.actual_diffuse_pixels===2048&&r.actual_normal_pixels===1024&&r.actual_arm_pixels===1024&&r.source_pins?.diff?.sha==='90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3'&&r.source_pins?.normal?.sha==='0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa'&&r.source_pins?.arm?.sha==='c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87'&&r.actual_crop_witness?.projection_space==="native_logical_viewport_not_raster"&&r.actual_crop_witness?.actual_projected_visual_in_viewport===true&&r.actual_crop_witness?.actual_native_hud_observed===true&&r.actual_crop_witness?.actual_projected_visual_hud_clear===true&&Array.isArray(r.actual_crop_witness?.actual_projected_visual_rect)&&r.actual_crop_witness.actual_projected_visual_rect.length===4&&r.actual_crop_witness.actual_projected_visual_rect.every(Number.isFinite)&&r.actual_crop_witness.actual_projected_visual_rect[2]>0&&r.actual_crop_witness.actual_projected_visual_rect[3]>0&&native(q).stocks?.some(s=>s.id===r.id&&s.owner===0&&s.kind===2&&s.left>0));
 if(!rows?.length)return false;
 q.actualOre=rows.sort((a,b)=>a.id-b.id)[0];return true;
}
'''
class Session:
 def __init__(self,page,cdp,result,persist,deadline):
  self.page=page;self.cdp=cdp;self.r=result;self.persist=persist;self.deadline=deadline;self.ident=None;self.current=None;self.used=set()
 def remain(self,cap=90000):
  ms=min(cap,int((self.deadline-time.monotonic())*1000));need(ms>100,'absolute 5min session cap');return ms
 def checkpoint(self,label,**info):
  self.r['checkpoints'].append({'phase':label,'elapsed_ms':(time.monotonic()-self.r['_started'])*1000,**info});self.persist()
 def wait(self,label,predicate,cap=90000,args=None):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  # One strict native/art sample per completed phase, not a separate
  # race-prone page.evaluate after wait readiness. Predicate reads only q.
  ident=value_js(self.ident);arg=value_js(args)
  expr="()=>{"+WITNESS_JS+"\n"+GLUE_JS+";const gate=q=>same(q,"+ident+")&&("+predicate+")(q,"+arg+")===true;return captureOneAtomicCurrentNativeSample("+READ+",gate,{requireArtStamp:true,targetBacking:"+value_js(list(CAPTURE_BACKING))+"});}"
  try:
   h=self.page.wait_for_function(expr,timeout=self.remain(cap),polling=700);o=h.json_value()
   self.r['last_atomic_witness']=o;self.persist()
   need(o['actualWitness']['all'] and o['actualWitness']['artReady'] and o['actualWitness']['actualSameTaskReadAndGate'],'actual strict same-task native witness')
   q=o['q']
   need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error during '+label)
   if self.ident is not None:need(identity(q)==self.ident,'same exact real native model/session')
   self.current=q
   self.checkpoint(label,tick=tick(q),native_session=identity(q),witness=o['actualWitness'],hud=hud(q),market_witness=q['title'].get('native_paid_market_witness'))
   return q
  except Exception:
   try:self.r['last_failed_witness_diagnostic']=self.page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
   except Exception:pass
   try:self.r['last_failed_passive_input']=self.page.evaluate("()=>({pointer:window.__nativeOnlyTouches??[],all:window.__r116PassiveInput??[],nativeTrace:window.ValleyCrownSpacingReadback?.actual_native_direct_touch_trace??null})")
   except Exception:pass
   self.r['blocked_phase']=label;self.persist();raise
 def direct_touch(self,label,p,before,q=None):
  # One explicit CDP trusted touch pair, no Playwright synthetic DOM events.
  # Command acknowledgement alone is not proof of actual DOM delivery.
  transport={'point':p,'before_pointer_events':before,'attempted':True,'cdp_acks':[],'delivery_observed':False}
  self.r.setdefault('actual_transport_receipts',{})[label]=transport;self.persist()
  start=time.monotonic_ns();self.remain()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':float(p[0]),'y':float(p[1]),'id':0,'radiusX':1,'radiusY':1,'force':1}]})
  transport['cdp_acks'].append({'type':'touchStart','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  transport['cdp_acks'].append({'type':'touchEnd','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  # Observe DOM delivery independently of the heavyweight native semantic gate.
  # This read-only wait never sends another physical input or changes selection.
  try:
   h=self.page.wait_for_function("(before)=>{const p=window.__nativeOnlyTouches??[],all=window.__r116PassiveInput??[];return p.length>=before+2?{pointer:p.slice(before),all}:false;}",arg=before,timeout=self.remain(15000),polling=250)
   observed=h.json_value()
  except Exception as e:
   transport['delivery_wait_error']=repr(e)
   try:observed=self.page.evaluate("(before)=>({pointer:(window.__nativeOnlyTouches??[]).slice(before),all:window.__r116PassiveInput??[]})",before)
   except Exception as ee:transport['delivery_evidence_error']=repr(ee);observed=None
  transport['actual_observed_events']=observed;self.persist()
  events=(observed or {}).get('pointer',[])
  valid=(len(events)==2 and [z['type'] for z in events]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and z['actualDomHit'] and math.hypot(z['x']-p[0],z['y']-p[1])<=2 for z in events))
  transport['delivery_observed']=bool(valid);self.persist()
  need(valid,'actual trusted canvas transport unconfirmed: '+label)
  return before

def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--stage-sha',required=True);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(sha(rp)==a.stage_sha,'exact stage receipt');s=json.loads(rp.read_text())
 need(s['schema']=='vc-r127-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private R127 native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'actual closed stage file tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact actual stage file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native stage manifest')
 a.out.mkdir(exist_ok=False)
 started=time.monotonic();deadline=started+RUN_CAP_SECONDS
 result={'schema':'vc-r127-actual-native-opening-ore-visual-proof/1','actual_browser_run':True,'private':True,'public':False,'deployment':False,'phone_verified':False,'ore_public_quality_admitted':False,'explicit_requested_backing':list(CAPTURE_BACKING),'actual_native_capture':False,'native_opening_pass':False,'full_product_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'failure':None,'blocked_phase':None,'run_cap_seconds':RUN_CAP_SECONDS,'_started':started}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r116-paid-market-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAPTURE_BACKING[0],'height':CAPTURE_BACKING[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]))
   page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}))
   page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if t.lstrip().startswith('ERROR:') or "does not have any 'meta' values with the key" in t or any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console)
   cdp=ctx.new_cdp_session(page);run=Session(page,cdp,result,persist,deadline)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrownR127NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(c['rect']==[0,0,*CAPTURE_BACKING] and [c['width'],c['height']]==list(CAPTURE_BACKING) and c['reportedDevicePixelRatio']==1 and c['effectiveBackingDpr']==[1,1],'actual title real native CSS/backing960x540, DPR1 before any tap')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual genuine NewSpacingFour')
   xy=[c['rect'][0]+(x+w/2)*c['rect'][2]/vw,c['rect'][1]+(y+h/2)*c['rect'][3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title DOM canvas target')
   need(not result['source_errors'] and not result['page_errors'],'actual no source error before title')
   run.checkpoint('attempt_title',point=xy,actual_backing=c,actual_title_t=t.get('r122_native_title'));run.direct_touch('title',xy,0)
   op=run.wait('actual_native_opening_and_current_visible_ore',"(q)=>("+ART_JS+")(q)&&oreGate(q)",cap=150000)
   run.ident=identity(op)
   need(len(op['touches'])==2 and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' for z in op['touches']),'one actual trusted title touch pair')
   result['native_opening_pass']=True;result['opening_native_identity']=run.ident;result['opening_tick']=tick(op)
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'] and not result['source_errors'] and not result['page_errors'],'actual clean source pack current opening')
   ore=op['actualOre'];result['actual_ore_before_capture']=ore;result['pre_capture_q']=op
   result['cdp_capture_attempted']=True;persist()
   img=a.out/'actual-r127-native-opening-ore-960x540.png'
   start_ns=time.monotonic_ns();run.remain()
   captured=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})
   end_ns=time.monotonic_ns();raw=base64.b64decode(captured['data'],validate=True)
   need(raw.startswith(b'\x89PNG\r\n\x1a\n'),'actual CDP compositor PNG')
   img.write_bytes(raw)
   with Image.open(img) as im:need(im.format=='PNG' and im.size==CAPTURE_BACKING,'actual compositor960x540');im.verify()
   result['actual_native_capture']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'raster':list(CAPTURE_BACKING),'actual_browser_pixels':True,'qualified':False,'capture_method':'CDP Page.captureScreenshot fromSurface true','capture_duration_ms':(end_ns-start_ns)/1e6};persist()
   after=run.wait('post_capture_same_visible_ore',"(q,id)=>("+ART_JS+")(q)&&oreGate(q,id)",cap=35000,args=ore['id'])
   result['post_capture_q']=after;result['actual_ore_after_capture']=after['actualOre'];persist()
   na=after['readback']['native'];nb=op['readback']['native']
   need(identity(after)==run.ident and na['view']==nb['view'] and op['nativeCanvas']==after['nativeCanvas'] and ore['actual_crop_witness']['actual_projected_visual_rect']==after['actualOre']['actual_crop_witness']['actual_projected_visual_rect'] and not result['source_errors'] and not result['page_errors'],'same actual camera/model/current projected ore before and after raster')
   result['screenshot']['qualified']=True;result['screenshot']['scope']='actual native opening, actual 1.25 render scale property, current leaf materials/HUD/ore; no phone/public qualification';result['screenshot']['actual_native_tick_bracket']=[tick(op),tick(after)];result['screenshot']['exact_image_tick_not_observed']=True
   x,y,w,h=ore['actual_crop_witness']['actual_projected_visual_rect'];cv=op['nativeCanvas']['rect'];vp=op['title']['viewport']
   x=x*CAPTURE_BACKING[0]/vp[0];w=w*CAPTURE_BACKING[0]/vp[0];y=y*CAPTURE_BACKING[1]/vp[1];h=h*CAPTURE_BACKING[1]/vp[1]
   crop=(max(0,math.floor(x-5)),max(0,math.floor(y-5)),min(CAPTURE_BACKING[0],math.ceil(x+w+5)),min(CAPTURE_BACKING[1],math.ceil(y+h+5)))
   need(crop[2]>crop[0] and crop[3]>crop[1],'actual ore projected crop')
   detail=a.out/'actual-r127-current-ore-crop.png'
   with Image.open(img) as im:im.crop(crop).save(detail)
   result['actual_ore_crop']={'path':detail.name,'sha256':sha(detail),'crop_box':list(crop),'actual_dimensions':[crop[2]-crop[0],crop[3]-crop[1]],'actual_current_geometry_rect':ore['actual_crop_witness']['actual_projected_visual_rect'],'no_resize_or_enhancement':True,'actual_stock_id':ore['id']}
   prior=D.parent/'vc-r113-native-only-browser-proof/receipt.json';need(sha(prior)=='ada542f267f20c49fb3f8294cdea40704a90416cdcc280d6e14fd10797886dbb','actual prior R113 raster receipt')
   old=json.loads(prior.read_text());old_img=prior.parent/old['screenshot']['path'];need(old['pass'] and old['screenshot']['qualified'] and sha(old_img)==old['screenshot']['sha256'],'actual prior R113 genuine raster')
   old_native=old['screenshot_pre_q']['readback']['native']
   result['r113_comparison']={'prior_raster_sha256':sha(old_img),'prior_camera':old_native['view'],'current_camera':nb['view'],'same_camera_projection':old_native['view']==nb['view'],'same_actual_backing':old['screenshot']['raster']==list(CAPTURE_BACKING),'matched_ore_crop_available':False,'reason':'prior exact rendered ore geometry bounds were not witnessed; no matched crop fabricated, current actual crop only'}
   # Real immediately prior R125 ground/foliage/HUD baseline, not R124.
   p125=D.parent/'vc-r125-native-only-browser-proof/receipt.json';need(sha(p125)=='c57acf1f5bcaaef8d9be909c1377e9efd3b97b77aa7e5dbc708869a4b21519b1','actual prior R125 genuine raster receipt')
   prev=json.loads(p125.read_text());im125=p125.parent/prev['screenshot']['path'];need(prev['pass'] and prev['screenshot']['qualified'] and sha(im125)==prev['screenshot']['sha256'],'actual prior R125 exact raster')
   qold=prev['pre_capture_q'];qoldafter=prev['post_capture_q'];oldpre=qold['readback']['native'];oldpost=qoldafter['readback']['native']
   samecam=oldpre['view']==oldpost['view']==nb['view']==na['view']
   sameback=prev['screenshot']['raster']==list(CAPTURE_BACKING) and qold['nativeCanvas']['rect']==op['nativeCanvas']['rect'] and qoldafter['nativeCanvas']['rect']==after['nativeCanvas']['rect']
   result['r125_comparison']={'actual_prior_raster_sha256':sha(im125),'same_exact_camera_projection':samecam,'same_actual_backing':sameback,'prior_tick_bracket':[oldpre['tick'],oldpost['tick']],'current_tick_bracket':[nb['tick'],na['tick']],'exact_image_tick_not_observed':True,'same_simulation_tick_not_claimed':True,'actual_crops':{}}
   # Record actual GL target allocation/binding+draw observation separately
   # from scale property. If not observed, never claim internal render raster.
   before_gl=op.get('actualGLTargetWitness');after_gl=after.get('actualGLTargetWitness')
   result['quality_actual_witness']={'actual_native_before':op['title']['r126_native_render_quality'],'actual_native_after':after['title']['r126_native_render_quality'],'actual_gl_before':before_gl,'actual_gl_after':after_gl,'actual_target_draw_call_observed':bool(after_gl and after_gl.get('actualDrawTargetObserved')),'actual_gpu_allocation_verified':False,'actual_internal_render_resolution_claim':False,'actual_render_scale_property':1.25,'canvas_raster':[960,540],'not_phone_gpu_or_fps':True}
   # Exact same stock geometry ID/variant/AABB/height and stock world
   # coordinates across both runs; inspect old actual tree region once,
   # do not project unobserved precise bounds from assumption.
   def grove(q):
    return next((g for g in q['title']['native_environment']['actual_current_groves'] if g['id']==1),None)
   def stock(q):
    return next((x for x in q['readback']['native']['stocks'] if x['id']==1),None)
   gs=[grove(x) for x in [qold,qoldafter,op,after]];ss=[stock(x) for x in [qold,qoldafter,op,after]]
   keys=['id','actual_native_grove_aabb','actual_native_grove_variant_rotation_key','actual_native_projected_height_logical_px','triangles','surface_count','trees']
   samegrove=all(g is not None for g in gs) and all([g.get(k) for k in keys]==[gs[0].get(k) for k in keys] for g in gs) and all(x is not None for x in ss) and all(x['world']==ss[0]['world'] for x in ss)
   def intersects(a,b):return a[0]<b[2] and a[0]+a[2]>b[0] and a[1]<b[3] and a[1]+a[3]>b[1]
   treebox=(348,305,447,417)
   treeclear=all(not any(intersects(c['rect'],treebox) for c in q['title']['native_hud']['actual_controls'].values() if c.get('visible')) for q in [qold,qoldafter,op,after])
   topbox=(0,0,960,100)
   roles=['header','status','navigation','pause']
   def topfit(q):
    c=q['title']['native_hud']['actual_controls']
    return all(k in c and c[k]['visible'] and c[k]['rect'][0]>=topbox[0] and c[k]['rect'][1]>=topbox[1] and c[k]['rect'][0]+c[k]['rect'][2]<=topbox[2] and c[k]['rect'][1]+c[k]['rect'][3]<=topbox[3] for k in roles)
   samehudidentity=all(all(q['title']['native_hud']['actual_controls'][k]['name']==qold['title']['native_hud']['actual_controls'][k]['name'] for k in roles) for q in [qoldafter,op,after] if topfit(q)) and all(topfit(q) for q in [qold,qoldafter,op,after])
   def crop_pair(role,box):
    a0=a.out/('01-before-r125-'+role+'.png');a1=a.out/('02-after-r127-'+role+'.png')
    with Image.open(im125) as im0,Image.open(img) as im1:
     need(im0.size==im1.size==CAPTURE_BACKING,'actual identical source raster sizes');im0.crop(box).save(a0);im1.crop(box).save(a1)
    result['r125_comparison']['actual_crops'][role]={'actual_box':list(box),'actual_dimensions':[box[2]-box[0],box[3]-box[1]],'before_path':a0.name,'before_sha256':sha(a0),'after_path':a1.name,'after_sha256':sha(a1),'no_resize_or_enhancement':True}
   if samecam and sameback and samegrove and treeclear:crop_pair('tree',treebox)
   else:result['r125_comparison']['tree_hold']='actual camera, backing, grove geometry or HUD clearance mismatch'
   if samecam and sameback and samehudidentity:crop_pair('hud',topbox)
   else:result['r125_comparison']['hud_hold']='actual camera/backing or same native role identity/bounds mismatch'
   persist()
   ctx.close()
 except Exception as exc:
  result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-started
 result['pass']=bool(result['native_opening_pass'] and result['actual_native_capture'] and result.get('screenshot',{}).get('qualified') and result.get('actual_ore_crop') and not result['failure'] and not result['source_errors'] and not result['page_errors'] and result.get('actual_pack_transfer'))
 result['full_product_pass']=False;result.pop('_started',None);persist()
 print(json.dumps({k:result[k] for k in ['pass','actual_native_capture','native_opening_pass','actual_elapsed_seconds','blocked_phase','failure']},indent=2))
 return 0 if result['pass'] else 1

if __name__=='__main__':raise SystemExit(main())
