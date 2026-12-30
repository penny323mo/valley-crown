"""One real private combined browser: explicit title 2P, return, then 6P."""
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
st=json.loads((s/'stage-receipt.json').read_text());m=json.loads((s/'r132-native-manifest.json').read_text());check(st['actual_export'] and not st['actual_browser'] and st['private'] and not st['public'] and m['web_admitted']==[2,4,6] and m['pack']['sha256']==st['pack_sha256'],'scope')
for n,r in st['files'].items():check((s/n).stat().st_size==r['bytes'] and sha(s/n)==r['sha256'],'file '+n)
out.mkdir();result={'schema':'vc-r132-actual-private-combined-native-browser/1','private':True,'public':False,'actual_browser_runs':0,'actual_export_pack_sha256':st['pack_sha256'],'stage_sha256':a.stage_sha,'physical_iphone':False,'opening_only':True,'touches':[],'screenshots':{},'routes':{},'errors':[],'verdict':'HOLD'}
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
def fresh(q):return bool(q['boot'] and q['boot']['booted'] and q['route'] and q['age'] is not None and 0<=q['age']<=1500 and q['canvas'] and q['canvas']['visible'] and not q['sw'] and not q['externalHost'] and q['route']['schema']=='vc-r132-combined-native-web-observation/1' and not q['route']['pending'])
def qualified(q,count,epoch):
 if not fresh(q):return False
 r=q['route'];k=q['duel'] if count==2 else q['six'];other=q['six'] if count==2 else q['duel'];schema,geom,model,view,w,hex=spec[count]
 return bool(r['state']=='battle' and r['epoch']==epoch and r['current_count']==count and r['seats']==count and r['bot_count']==count-1 and r['human_seat']==0 and r['view_script']==view and r['geometry']==geom and r['native_identity']==model and r['width']==w and r['hex']==hex and r['keep_nodes']==count and r['fog_size']==w*w and 0<r['current_fog_nonzero']<=r['explored_fog_nonzero']<w*w and r['input_allowed'] and r['tick']>=0 and r['save_mode']=='fresh_only_codec_unqualified' and k and k['active'] and k['schema']==schema and k['epoch']==epoch and k['geometry']==geom and k['model']==model and k['width']==w and k['seats']==count and k['fog_size']==w*w and 0<=k['published']<=1500 and other is None and not q['priorFour'] and not q['oldParallel'])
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
  def tap(action,state,epoch):
   def candidate(q):
    if not fresh(q) or q['route']['epoch']!=epoch or q['route']['state']!=state:return False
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
   q=wait('actual '+str(count)+' player opening',lambda x:qualified(x,count,epoch),95);r=q['route'];result['routes'][str(count)]={'opening':q};persist()
   cdp=context.new_cdp_session(page);img=out/f'actual-r132-{count}p-native-opening.png'
   data=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False});img.write_bytes(base64.b64decode(data['data'],validate=True));post=read()
   result['screenshots'][str(count)]={'file':img.name,'sha256':sha(img),'before':r,'after':post['route'],'qualified':False};persist()
   with Image.open(img) as im:
    check(im.size==(1168,540),'real native screenshot size');check(any(a!=b for a,b in im.convert('RGB').getextrema()),'nonblank actual image')
   check(qualified(post,count,epoch) and post['route']['model_instance']==r['model_instance'] and post['route']['scene_instance']==r['scene_instance'] and post['route']['tick']>=r['tick'],'same native actual screenshot bracket')
   result['screenshots'][str(count)]['qualified']=True;result['routes'][str(count)]['after_capture']=post;persist();return r
  page.goto(origin+'/'+st['entry'],wait_until='domcontentloaded',timeout=60000)
  q=wait('common native title',lambda x:fresh(x) and x['route']['state']=='hub' and x['route']['epoch']==0,100)
  tap('choose_mode','hub',0);tap('mode_2','mode_selector',0);r2=capture(2,1)
  tap('pause','battle',1);tap('return_title','battle',1);tap('confirm_return','battle',1)
  q=wait('actual return and stale route removal',lambda x:fresh(x) and x['route']['state']=='hub' and x['route']['epoch']==2 and x['duel'] is None and x['six'] is None and x['route']['scene_instance']!=r2['scene_instance'],55);result['return_hub']=q;persist()
  tap('choose_mode','hub',2);tap('mode_6','mode_selector',2);r6=capture(6,3)
  check(r6['scene_instance']!=r2['scene_instance'] and r6['model_instance']!=r2['model_instance'] and not result['errors'],'distinct native model and route, no errors')
  result['verdict']='PASS';persist();browser.close()
except Exception as e:result['hold']=str(e);persist();raise
finally:srv.shutdown()
