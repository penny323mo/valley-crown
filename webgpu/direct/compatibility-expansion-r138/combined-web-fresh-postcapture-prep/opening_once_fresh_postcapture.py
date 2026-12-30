"""R138 distinct same-canvas proof: bounded fresh post-capture witness; immutable R132 actual pack."""
import argparse,base64,hashlib,json,os,threading,time
from pathlib import Path
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from PIL import Image
from playwright.sync_api import sync_playwright
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
A=argparse.ArgumentParser();A.add_argument('stage',type=Path);A.add_argument('out',type=Path);A.add_argument('--stage-sha',required=True);A.add_argument('--chromium',default='/tmp/chromium');a=A.parse_args()
s=a.stage.resolve();out=a.out.resolve();check(not out.exists(),'existing run; no retry');check(sha(s/'stage-receipt.json')==a.stage_sha,'receipt pin')
check(a.stage_sha=='af94e42a18b16a44f945416921c2cb4395cee5361dc37a03d0dad11eeb19c811','exact prior actual stage')
prior=Path(__file__).resolve().parent.parent/'vc-r132-combined-private-web-browser'
check(sha(prior/'receipt.json')=='3743362e0bfdd42ab9dd33b184521b40c3659717d0e77caa0539db2907f568d1' and sha(prior/'actual-r132-2p-native-opening.png')=='693d49f1b425df534652123843b5797a0586028579e66033c3db30d2985706b9','prior actual HOLD/raw preserved')
st=json.loads((s/'stage-receipt.json').read_text());m=json.loads((s/'r132-native-manifest.json').read_text());check(st['actual_export'] and not st['actual_browser'] and st['private'] and not st['public'] and m['web_admitted']==[2,4,6] and m['pack']['sha256']==st['pack_sha256'],'scope')
for n,r in st['files'].items():check((s/n).stat().st_size==r['bytes'] and sha(s/n)==r['sha256'],'file '+n)
out.mkdir();result={'schema':'vc-r138-actual-private-combined-native-browser/1','prior_actual_hold_sha256':'3743362e0bfdd42ab9dd33b184521b40c3659717d0e77caa0539db2907f568d1','prior_actual_raw_png_sha256':'693d49f1b425df534652123843b5797a0586028579e66033c3db30d2985706b9','exact_same_existing_pack':True,'actual_route_opening_pass':False,'actual_screenshots_pass':False,'private':True,'public':False,'actual_browser_runs':0,'actual_export_pack_sha256':st['pack_sha256'],'stage_sha256':a.stage_sha,'physical_iphone':False,'opening_only':True,'touches':[],'screenshots':{},'routes':{},'errors':[],'verdict':'HOLD'}
def persist():save(out/'receipt.json',result)
persist()
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(s),**kw)
 def do_GET(self):
  if urlsplit(self.path).path[1:] not in st['files']:self.send_error(404);return
  super().do_GET()
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
 def log_message(self,*_):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
# Passive event observations only; no native host, no event dispatch.
INIT="""()=>{}"""
OBS="""()=>{const r=window.ValleyCrownR132NativeRouteObservation,b=window.ValleyCrownR132BootReadback?.(),c=document.querySelector('#canvas');const x=c?.getBoundingClientRect(),z=c&&getComputedStyle(c);return {route:r??null,boot:b??null,age:r?performance.now()-r.published_browser_ms:null,canvas:c?{rect:[x.x,x.y,x.width,x.height],backing:[c.width,c.height],visible:z.visibility==='visible'&&z.display!=='none'&&Number(z.opacity)>0}:null,duel:window.ValleyCrownR87NativeReadback?{schema:window.ValleyCrownR87NativeReadback.schema,active:window.ValleyCrownR87NativeReadback.active,epoch:window.ValleyCrownR87NativeReadback.route_epoch,profile:window.ValleyCrownR87NativeReadback.profile,geometry:window.ValleyCrownR87NativeReadback.geometry,model:window.ValleyCrownR87NativeReadback.model,tick:window.ValleyCrownR87NativeReadback.tick,seats:window.ValleyCrownR87NativeReadback.seats,width:window.ValleyCrownR87NativeReadback.width,fog_size:window.ValleyCrownR87NativeReadback.fog_size,published:performance.now()-window.ValleyCrownR87NativeReadback.published_browser_ms}:null,six:window.ValleyCrownR122SixNativeReadback?{schema:window.ValleyCrownR122SixNativeReadback.schema,active:window.ValleyCrownR122SixNativeReadback.active,epoch:window.ValleyCrownR122SixNativeReadback.route_epoch,profile:window.ValleyCrownR122SixNativeReadback.profile,geometry:window.ValleyCrownR122SixNativeReadback.geometry,model:window.ValleyCrownR122SixNativeReadback.model,tick:window.ValleyCrownR122SixNativeReadback.tick,seats:window.ValleyCrownR122SixNativeReadback.seats,width:window.ValleyCrownR122SixNativeReadback.width,fog_size:window.ValleyCrownR122SixNativeReadback.fog_size,published:performance.now()-window.ValleyCrownR122SixNativeReadback.published_browser_ms}:null,priorFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,externalHost:!!window.ValleyCrownRenderBridge||!!window.ValleyCrownR83StartupLeaseBridge,sw:!!navigator.serviceWorker?.controller,events:window.__r132Physical??[]};}"""
TAPJS="""window.__r132Physical=[];for(const n of ['pointerdown','pointerup'])document.addEventListener(n,e=>{window.__r132Physical.push({type:n,trusted:e.isTrusted,pointerType:e.pointerType,target:e.target?.id,x:e.clientX,y:e.clientY});},{capture:true,passive:true});"""
deadline=time.monotonic()+330
spec={2:('vc-r87-duel-native-web-readback/1','v15_civic_crossroads_2p_geometry_v1','v17_civic_crossroads_timber_model_2p_v1','res://frontier_r62_duel_art_view.gd',197,False),6:('vc-r122-six-native-readback/1','v102_parallel_fronts_equal_neutral_geometry_v1','v102_parallel_fronts_equal_neutral_model_v1','res://frontier_r46_parallel_fronts_view.gd',337,True)}
FRESH_MS=1500
POST_BOUND_SECONDS=14
def fresh_gates(q):
 r=q.get('route') or {};b=q.get('boot') or {};c=q.get('canvas') or {};age=q.get('age')
 return {'booted':bool(b.get('booted')),'route_exists':bool(r),'route_fresh_1500ms':isinstance(age,(int,float)) and 0<=age<=FRESH_MS,'native_canvas_visible':bool(c.get('visible')),'no_service_worker':not q.get('sw'),'no_external_host':not q.get('externalHost'),'exact_router_schema':r.get('schema')=='vc-r132-combined-native-web-observation/1','not_pending':bool(r) and not r.get('pending')}
def fresh(q):return all(fresh_gates(q).values())
def qualified_gates(q,count,epoch):
 r=q.get('route') or {};k=(q.get('duel') if count==2 else q.get('six')) or {};other=q.get('six') if count==2 else q.get('duel');schema,geom,model,view,w,hex=spec[count]
 pub=k.get('published');fog=r.get('current_fog_nonzero');explored=r.get('explored_fog_nonzero')
 gates=fresh_gates(q)
 gates.update({
 'native_battle':r.get('state')=='battle','expected_epoch':r.get('epoch')==epoch,'route_count':r.get('current_count')==count,'native_seats':r.get('seats')==count,'actual_bot_count':r.get('bot_count')==count-1,'native_human_seat':r.get('human_seat')==0,
 'native_view':r.get('view_script')==view,'native_geometry':r.get('geometry')==geom,'native_identity':r.get('native_identity')==model,'native_map_width':r.get('width')==w,'native_map_hex':r.get('hex')==hex,'native_keep_nodes':r.get('keep_nodes')==count,'native_fog_size':r.get('fog_size')==w*w,
 'actual_current_explored_fog':isinstance(fog,int) and isinstance(explored,int) and 0<fog<=explored<w*w,'native_input_allowed':bool(r.get('input_allowed')),'native_tick':isinstance(r.get('tick'),int) and r['tick']>=0,'fresh_only_save_scope':r.get('save_mode')=='fresh_only_codec_unqualified',
 'mode_packet_exists':bool(k),'mode_packet_active':bool(k.get('active')),'mode_packet_schema':k.get('schema')==schema,'mode_packet_epoch':k.get('epoch')==epoch,'mode_packet_geometry':k.get('geometry')==geom,'mode_packet_model':k.get('model')==model,'mode_packet_width':k.get('width')==w,'mode_packet_seats':k.get('seats')==count,'mode_packet_fog_size':k.get('fog_size')==w*w,
 'mode_packet_fresh_1500ms':isinstance(pub,(int,float)) and 0<=pub<=FRESH_MS,'other_mode_packet_absent':other is None,'old_four_packet_absent':not q.get('priorFour'),'old_parallel_packet_absent':not q.get('oldParallel')})
 return gates
def qualified(q,count,epoch):return all(qualified_gates(q,count,epoch).values())
def same_current(r,prior):
 return bool(r and r.get('model_instance')==prior.get('model_instance') and r.get('scene_instance')==prior.get('scene_instance') and r.get('epoch')==prior.get('epoch') and r.get('current_count')==prior.get('current_count'))
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=a.chromium,headless=True,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')})
  context=browser.new_context(viewport={'width':1168,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block');page=context.new_page();result['actual_browser_runs']=1;persist()
  page.add_init_script(TAPJS);page.route('http**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  page.on('pageerror',lambda e:result['errors'].append(str(e)))
  page.on('console',lambda v:result['errors'].append(v.text[:1500]) if v.type=='error' or any(x in v.text.lower() for x in ('script error','parse error','shader compilation failed')) else None)
  def read():return page.evaluate(OBS)
  def wait(label,predicate,cap=70):
   end=min(deadline,time.monotonic()+cap);last=None
   while time.monotonic()<end:
    check(not result['errors'],'source or page error');last=read()
    if predicate(last):return last
    page.wait_for_timeout(400)
   result['last_observation']=last;raise RuntimeError('HOLD '+label)
  def tap(action,state,epoch,identity=None):
   def candidate(q):
    if not fresh(q) or q['route']['epoch']!=epoch or q['route']['state']!=state:return False
    if identity is not None and not same_current(q['route'],identity):return False
    r=q['route'];v=r['viewport'];c=q['canvas']['rect']
    for b in r['buttons']:
     x,y,w,h=b['clip']
     if b['action']==action and b['pressed_connections']==1 and w*c[2]/v[2]>=44 and h*c[3]/v[3]>=44:return True
    return False
   q=wait(action,candidate,45);b=next(b for b in q['route']['buttons'] if b['action']==action);v=q['route']['viewport'];c=q['canvas']['rect'];x,y,w,h=b['clip'];point=[c[0]+(x+w/2-v[0])*c[2]/v[2],c[1]+(y+h/2-v[1])*c[3]/v[3]]
   check(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",point),'native canvas physical target')
   n=len(q['events']);page.touchscreen.tap(*point);result['touches'].append({'action':action,'point':point,'epoch':epoch,'before_sequence':q['route']['sequence']});persist()
   event=wait('trusted '+action,lambda z:len(z['events'])>=n+2,8)['events'][n:]
   check(len(event)==2 and [e['type'] for e in event]==['pointerdown','pointerup'] and all(e['trusted'] and e['pointerType']=='touch' and e['target']=='canvas' for e in event),'real trusted touch');result['touches'][-1]['event']=event;persist()
  def capture(count,epoch):
   q=wait('actual '+str(count)+' player opening',lambda x:qualified(x,count,epoch),95);r=q['route'];result['routes'][str(count)]={'opening':q,'opening_gates':qualified_gates(q,count,epoch)};persist()
   cdp=context.new_cdp_session(page);img=out/f'actual-r138-{count}p-native-opening.png'
   snap_start=time.monotonic();data=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False});snap_end=time.monotonic()
   img.write_bytes(base64.b64decode(data['data'],validate=True))
   evidence={'file':img.name,'sha256':sha(img),'before':r,'full_before_observation':q,'capture_wall_seconds':snap_end-snap_start,'post_bound_seconds':POST_BOUND_SECONDS,'freshness_threshold_ms':FRESH_MS,'post_samples':[],'qualified':False,'same_frame_or_tick_claim':False}
   result['screenshots'][str(count)]=evidence;persist()
   with Image.open(img) as im:
    check(im.size==(1168,540),'real native screenshot size');check(any(a!=b for a,b in im.convert('RGB').getextrema()),'nonblank actual image')
   end=min(deadline,snap_end+POST_BOUND_SECONDS)
   # Observe immediate post-read, then one bounded wait for a current fresh
   # pair. This does not reconstruct a missing frame nor extend freshness.
   while True:
    post=read();now=time.monotonic();p=post.get('route') or {};gates=qualified_gates(post,count,epoch)
    gates.update({'same_actual_model_scene_epoch_count':same_current(p,r),'native_tick_monotonic':isinstance(p.get('tick'),int) and p['tick']>=r['tick'],'native_sequence_monotonic':isinstance(p.get('sequence'),int) and p['sequence']>=r['sequence'],'bounded_wall_time':now<=end,'no_source_error':not result['errors']})
    record={'wall_seconds_after_capture':now-snap_end,'full_observation':post,'gates':gates,'failed_gates':[k for k,v in gates.items() if not v]}
    evidence['post_samples'].append(record);evidence['last_post_observation']=post;evidence['last_post_failed_gates']=record['failed_gates'];persist()
    if all(gates.values()):
     evidence['qualified']=True;evidence['after']=p;result['routes'][str(count)]['after_capture']=post;persist();break
    # Transition or model mismatch is terminal; it cannot be healed by a
    # later screenshot or a new scene using the same numeric mode.
    if p and (p.get('epoch')!=epoch or p.get('current_count')!=count or p.get('state')!='battle' or not same_current(p,r)):
     raise RuntimeError('HOLD actual capture route identity changed: '+str(record['failed_gates']))
    if result['errors']:raise RuntimeError('HOLD source error after actual raster')
    if now>=end:
     evidence['hold']='bounded current-route post observation did not satisfy exact 1500ms gates';persist();break
    page.wait_for_timeout(250)
   # Opening/physical route evidence is independent of the optional raster
   # bracket. If raster held, last raw PNG is retained with qualified false.
   # Only a fresh same-identity actual control can permit a return touch.
   return r
  page.goto(origin+'/'+st['entry'],wait_until='domcontentloaded',timeout=60000)
  q=wait('common native title',lambda x:fresh(x) and x['route']['state']=='hub' and x['route']['epoch']==0,100)
  tap('choose_mode','hub',0);tap('mode_2','mode_selector',0);r2=capture(2,1)
  tap('pause','battle',1,r2);tap('return_title','battle',1,r2);tap('confirm_return','battle',1,r2)
  q=wait('actual return and stale route removal',lambda x:fresh(x) and x['route']['state']=='hub' and x['route']['epoch']==2 and x['duel'] is None and x['six'] is None and x['route']['scene_instance']!=r2['scene_instance'],55);result['return_hub']=q;persist()
  tap('choose_mode','hub',2);tap('mode_6','mode_selector',2);r6=capture(6,3)
  check(r6['scene_instance']!=r2['scene_instance'] and r6['model_instance']!=r2['model_instance'] and not result['errors'],'distinct native model and route, no errors')
  result['actual_route_opening_pass']=True;result['actual_screenshots_pass']=all(result['screenshots'][str(i)]['qualified'] for i in [2,6]);result['verdict']='PASS' if result['actual_screenshots_pass'] else 'HOLD';persist();browser.close()
except Exception as e:result['hold']=str(e);persist();raise
finally:srv.shutdown()
