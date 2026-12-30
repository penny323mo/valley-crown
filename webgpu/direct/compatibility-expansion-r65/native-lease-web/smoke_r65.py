#!/usr/bin/env python3
"""One future real R65 private browser journey. No retries, no fake GPU /
native commands or evidence injection, no deployment. Chromium SwiftShader."""
import argparse,base64,hashlib,json,math,os,re,struct,tempfile,threading,time
from pathlib import Path
from functools import partial
from urllib.parse import urlsplit
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
STAGE='79ba012b3a16b17550ca06718c6b0a1316d08e2b7bd8d1de1e8a3253ad38f5c5'
MANIFEST='d56f9f75a1235aef1e1ea5f429c6927c6b617723f91867b09747610044e41005'
PACK='782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250'
ENTRY='frontier-four-r65-native-lease-private.html'
WIRE='vc-r61-four-presentation-lease/1'
HOST='ValleyCrownR61PresentationBridge'
VIEW=(960,540)
ROOT='main[data-actual-r53-spacing-three]'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_stage(root,pin):
 receipt=root/'stage-receipt.json';need(pin==STAGE and sha(receipt)==STAGE,'exact stage receipt')
 r=json.loads(receipt.read_text());need(r['private'] and not r['public'] and r['actual_new_export'] and r['actual_post_export_native_route_proof'] and r['actual_gpu_proof_pending'] and not r['browser'] and not r['deployment'] and r['pack']['sha256']==PACK,'honest stage status')
 files=r['stage_files'];need(len(files)==1045 and set(files)|{'stage-receipt.json'}=={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()},'exact stage closure')
 for n,q in files.items():
  p=root/n;need(p.is_file() and not p.is_symlink() and p.stat().st_size==q['bytes'] and sha(p)==q['sha256'],'exact stage file '+n)
 m=root/'r65-lease-manifest.json';need(sha(m)==MANIFEST,'exact manifest')
 m=json.loads(m.read_text());need(m['wire']==WIRE and m['pack']['sha256']==PACK and m['pack']['bytes']==58346032 and m['nativePresentationLease']=='vc-r61-native-3d-lease/1','exact new host and pack')
 return r,files,m
def handler(root,files):
 class H(SimpleHTTPRequestHandler):
  def allowed(self):
   raw=self.requestline.split()
   if len(raw)!=3 or raw[1]!=self.path:return False
   u=urlsplit(self.path);k=u.path.removeprefix('/')
   if u.scheme or u.netloc or u.fragment or k not in files or not self.path.startswith('/') or self.path.startswith('//'):return False
   if self.path not in ('/'+k,'/'+k+'?vc_asset_sha256='+files[k]['sha256']):return False
   self.path='/'+k;return True
  def do_GET(self):
   if not self.allowed():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.allowed():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 return partial(H,directory=root)
PASSIVE="""window.__r65ObservedTouches=[];for(const type of ['pointerdown','pointerup'])addEventListener(type,e=>{const el=e.target;window.__r65ObservedTouches.push({type,trusted:e.isTrusted,pointerType:e.pointerType,x:e.clientX,y:e.clientY,target:el?.id||el?.className||'',life:el?.closest?.('[data-actual-lifecycle-action]')?.dataset?.actualLifecycleAction??null,three:!!el?.closest?.('main[data-actual-r53-spacing-three]')});},{capture:true,passive:true});"""
READ="""()=>{const r=window.ValleyCrownR65PrivateReadback?.(),n=window.ValleyCrownSpacingReadback,h=window.ValleyCrownR61PresentationBridge;function rect(e){if(!e)return null;const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {rect:[b.x,b.y,b.width,b.height],opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:e.isConnected,width:e.width,height:e.height};}const root=document.querySelector('main[data-actual-r53-spacing-three]');return {readback:r?{state:r.state,reason:r.reason,booted:r.booted,nativeFresh:r.nativeFresh,actualFrameAdmitted:r.actualFrameAdmitted,native:r.native,displayed:r.displayed,events:r.events?.filter(e=>['r65-native-lease-armed','actual-r65-native-lease-first-frame','actual-r65-native-lease-renewed','r65-native-fallback','r53-native-command-observation'].includes(e.kind)),replies:r.replies}:null,title:n,host:h?{protocol:h.protocol,presentationLease:h.presentationLease,nativeCanvasRequired:h.nativeCanvasRequired}:null,oldHost:!!(window.ValleyCrownSpacingThreeBridge||window.ValleyCrownRenderBridge||window.ValleyCrownSpacingRenderBridge),nativeCanvas:rect(document.querySelector('#canvas')),overlay:rect(root),threeCanvas:rect(root?.querySelector('canvas.vc-world')),toggle:rect(document.querySelector('#r56-three-toggle')),touches:window.__r65ObservedTouches??[],serviceWorker:!!navigator.serviceWorker?.controller};}"""
def active(q):
 r=q.get('readback') or {};n=r.get('native') or {};l=n.get('presentation_lease') or {};d=r.get('displayed') or {};o=q.get('overlay') or {};c=q.get('threeCanvas') or {}
 return r.get('state')=='overlay-visible' and r.get('actualFrameAdmitted') is True and r.get('nativeFresh') is True and n.get('active') and n.get('schema')==WIRE and l.get('state')=='active' and l.get('actual_viewport_disable_3d') is True and l.get('native_changed_3d') is True and d.get('session')==n.get('session') and o.get('opacity')=='1' and o.get('pointerEvents')=='auto' and c.get('width',0)>0 and c.get('height',0)>0
def same(n,identity):
 return n.get('session')==identity[0] and (n.get('presentation_lease') or {}).get('offer',{}).get('model_instance')==identity[1]
def touch(page,point,selector):
 need(page.evaluate("([p,s])=>{const e=document.elementFromPoint(...p);return !!e?.closest(s)}",[point,selector]),'actual touch target occluded '+selector)
 page.touchscreen.tap(*point)
def centered(rect):return [rect[0]+rect[2]/2,rect[1]+rect[3]/2]
def project(view,world):
 x,y,w,h=view['logical_rect'];H=view['orthographic_size'] if view['keep_aspect']==1 else view['orthographic_size']*h/w;W=H*w/h
 delta=[a-b for a,b in zip(world,view['position'])];dot=lambda a:sum(x*y for x,y in zip(delta,a))
 if not view['near']<=-dot(view['basis'][2])<=view['far']:return None
 return [x+w/2+dot(view['basis'][0])*w/W,y+h/2-dot(view['basis'][1])*h/H]
def actor_point(q):
 r=q['readback'];n=r['native'];d=r['displayed'];v=n['view'];rect=q['threeCanvas']['rect'];x,y,w,h=v['logical_rect']
 for a in n['actors']:
  if a.get('seat')!=0 or a.get('has_cargo') or not any(b['id']==a['id'] and math.dist(b['world'],a['world'])<.06 for b in d['actors']):continue
  p=project(v,[a['world'][0],a['world'][1]+.52,a['world'][2]])
  if p is None or not x+28<p[0]<x+w-28 or not y+28<p[1]<y+h-28:continue
  if any(z[0]-12<=p[0]<=z[0]+z[2]+12 and z[1]-12<=p[1]<=z[1]+z[3]+12 for z in n['hud']['world_input_exclusions']):continue
  collision=False
  for kind in ('actors','sites','keeps','stocks','flags'):
   for b in n[kind]:
    if kind=='actors' and b['id']==a['id']:continue
    z=project(v,b['world'])
    if z and math.dist(z,p)<(24 if kind=='actors' else 40):collision=True
  if not collision:return a['id'],[rect[0]+(p[0]-x)*rect[2]/w,rect[1]+(p[1]-y)*rect[3]/h]
 return None
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('result',type=Path);p.add_argument('--stage-sha256',required=True);p.add_argument('--chromium',default='/tmp/chromium');p.add_argument('--preview-timeout',type=int,default=180,choices=range(30,241));a=p.parse_args()
 a.result.mkdir(exist_ok=False);stage=a.stage.resolve();r,files,m=exact_stage(stage,a.stage_sha256)
 result={'schema':'vc-r65-actual-native-lease-browser-proof/1','stage_sha256':STAGE,'pack_sha256':PACK,'actual_browser_run':True,'phone_performance_verified':False,'public':False,'deployment':False,'native_pass':False,'lease_pass':False,'renewal_pass':False,'trusted_input_pass':False,'restoration_pass':False,'pass':False,'screenshots':[],'requests':[],'responses':[],'page_errors':[],'failure':None}
 def persist():(a.result/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 server=ThreadingHTTPServer(('127.0.0.1',0),handler(stage,files));threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port);t=time.monotonic()
 def snap(page):return page.evaluate(READ)
 def capture(page,name,before,qualifier):
  # Never create or replace screenshots with fabricated art. Preserve actual
  # capture only, and label unqualified if state changed while acquiring it.
  q=before;need(qualifier(q),'screenshot precondition')
  dst=a.result/(name+'.png');page.screenshot(path=str(dst),timeout=12000)
  data=dst.read_bytes();need(data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==VIEW,'actual screenshot dimensions')
  post=snap(page);result['screenshots'].append({'path':dst.name,'sha256':sha(dst),'bytes':len(data),'actual_browser_pixels':True,'qualified':bool(qualifier(post)),'before_state':q['readback']['state'],'after_state':post['readback']['state']});persist();return post
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r65-private-') as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':VIEW[0],'height':VIEW[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]))
   page.on('request',lambda e:result['requests'].append({'url':e.url,'method':e.method}))
   page.on('response',lambda e:result['responses'].append({'url':e.url,'status':e.status,'bytes':e.header_value('content-length')}))
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+ENTRY,wait_until='domcontentloaded',timeout=60000)
   page.wait_for_function("()=>{const r=window.ValleyCrownR65PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&n.buttons?.length===1&&!n.transition}",timeout=100000,polling=400)
   q=snap(page);n=q['title'];b=n['buttons'][0];cv=q['nativeCanvas']['rect'];vw,vh=n['viewport'];x,y,w,h=b['rect']
   need(q['host']=={'protocol':WIRE,'presentationLease':'vc-r61-native-3d-lease/1','nativeCanvasRequired':True} and not q['oldHost'] and not q['serviceWorker'] and b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'],'actual new native title')
   touch(page,[cv[0]+(x+w/2)*cv[2]/vw,cv[1]+(y+h/2)*cv[3]/vh],'#canvas')
   page.wait_for_function("()=>{const r=window.ValleyCrownR65PrivateReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.actualFrameAdmitted&&r.nativeFresh&&r.native?.active&&n?.active&&n.seats===4&&n.model_bound&&n.tick>=1&&!n.transition}",timeout=100000,polling=400)
   q=snap(page);n=q['readback']['native'];lease=n['presentation_lease'];ident=(n['session'],lease['offer']['model_instance'])
   need(lease['state']=='native' and lease['actual_viewport_disable_3d'] is False,'actual native viewport before optional 3D')
   result['native_pass']=True;result['native_identity']=ident;result['native_opening_tick']=n['tick']
   # One real pre-lease native battle capture.
   q=capture(page,'actual-native-before',q,lambda q:same(q['readback']['native'],ident) and q['readback']['native']['presentation_lease']['state']=='native' and not q['readback']['native']['presentation_lease']['actual_viewport_disable_3d'])
   touch(page,centered(q['toggle']['rect']),'#r56-three-toggle')
   deadline=time.monotonic()+a.preview_timeout
   while time.monotonic()<deadline:
    q=snap(page);rd=q.get('readback') or {};events=rd.get('events') or []
    if active(q) and any(e['kind']=='actual-r65-native-lease-renewed' for e in events):break
    if rd.get('state') in ('native-three-hold','native-return','native-boot-hold'):raise ValueError('actual renderer HOLD: '+str(rd.get('reason')))
    page.wait_for_timeout(350)
   else:raise ValueError('bounded actual ARM/ACTIVATE/renewal timeout')
   rd=q['readback'];events=rd['events'];arm=next(e for e in events if e['kind']=='r65-native-lease-armed');first=next(e for e in events if e['kind']=='actual-r65-native-lease-first-frame');renew=next(e for e in events if e['kind']=='actual-r65-native-lease-renewed')
   need(same(rd['native'],ident) and arm['actualNative3DStillEnabled'] is True and arm['actualNativeStatus']['state']=='armed' and not arm['actualNativeStatus']['actual_viewport_disable_3d'] and first['actualNativeAck']['state']=='active' and first['actualNativeAck']['actual_viewport_disable_3d'] and first['actualGpuProof']['gpu_completion_observed'] and renew['actualGpuProof']['gpu_completion_observed'] and renew['sequence']>first['sequence']>arm['sequence'] and renew['tick']>=first['tick'] and all(e['session']==ident[0] for e in (arm,first,renew)),'actual GPU/native lease acknowledgement lineage')
   result['lease_pass']=True;result['renewal_pass']=True;result['arm']=arm;result['activate']={k:v for k,v in first.items() if k not in ('actualStartupStages','groundHD')};result['renew']=renew;persist()
   q=capture(page,'actual-three-leased',q,lambda q:active(q) and same(q['readback']['native'],ident))
   need(active(q),'lease no longer active after actual screenshot')
   aim=actor_point(q)
   if aim:
    prior=max([0]+[z.get('request_id',0) for z in q['readback']['replies']]);floor=len(q['touches']);touch(page,aim[1],ROOT+' canvas.vc-world')
    deadline=time.monotonic()+5
    while time.monotonic()<deadline:
     q=snap(page);r0=q['readback'];new=[z for z in r0['replies'] if z.get('request_id',0)>prior and z.get('accepted') and z.get('reason')=='routed_native_input' and aim[0] in (z.get('selected') or [])]
     touches=q['touches'][floor:];genuine=len(touches)>=2 and all(z['trusted'] and z['pointerType']=='touch' and z['three'] for z in touches[:2])
     if new and genuine and same(r0['native'],ident):result['trusted_input_pass']=True;result['actual_selection']={'aim':aim,'reply':new[-1],'touches':touches[:2]};break
     if not active(q):break
     page.wait_for_timeout(150)
   else:result['selection_hold']='no safe stable isolated visible actor; no guessed tap'
   # Real user pause command is also trusted native input, and the native
   # watchdog must restore its 3D property without replacing the model.
   q=snap(page);need(active(q),'lease inactive before actual restoration command')
   loc=page.locator(ROOT+' [data-actual-lifecycle-action="pause"]');need(loc.count()==1 and loc.is_visible() and loc.is_enabled(),'actual native pause button unavailable')
   b=loc.bounding_box();floor=len(q['touches']);prior=max([0]+[z.get('request_id',0) for z in q['readback']['replies']]);touch(page,[b['x']+b['width']/2,b['y']+b['height']/2],ROOT+' [data-actual-lifecycle-action="pause"]')
   deadline=time.monotonic()+8
   while time.monotonic()<deadline:
    q=snap(page);r0=q['readback'];n=r0['native'];l=n.get('presentation_lease') or {}
    if same(n,ident) and n['paused'] and l.get('state')=='native' and l.get('actual_viewport_disable_3d') is False and not l.get('native_changed_3d') and q.get('overlay') is None:
     touches=q['touches'][floor:];need(len(touches)>=2 and all(z['trusted'] and z['pointerType']=='touch' and z['life']=='pause' for z in touches[:2]),'actual trusted pause touch unconfirmed')
     result['restoration_pass']=True;result['trusted_input_pass']=True;result['actual_pause_restore']={'native':n,'touches':touches[:2],'fallback':[e for e in r0['events'] if e['kind']=='r65-native-fallback']};break
    page.wait_for_timeout(150)
   need(result['restoration_pass'],'actual native viewport restoration after pause not observed')
   capture(page,'actual-native-restored',q,lambda q:same(q['readback']['native'],ident) and q['readback']['native']['presentation_lease']['state']=='native' and not q['readback']['native']['presentation_lease']['actual_viewport_disable_3d'])
   ctx.close()
 except Exception as e:result['failure']=repr(e)
 finally:
  server.shutdown()
  pack_requests=[z for z in result['requests'] if '.pck' in z['url']];result['exact_pack_transfer']=pack_requests==[{'url':origin+'/'+m['pack']['path'],'method':'GET'}] and any(z['url']==origin+'/'+m['pack']['path'] and z['status']==200 and z['bytes']==str(m['pack']['bytes']) for z in result['responses'])
  result['pass']=all(result[k] for k in ('native_pass','lease_pass','renewal_pass','trusted_input_pass','restoration_pass','exact_pack_transfer')) and not result['failure'] and not result['page_errors'];result['elapsed_seconds']=round(time.monotonic()-t,2);persist()
 print(json.dumps({k:v for k,v in result.items() if k in ('pass','native_pass','lease_pass','renewal_pass','trusted_input_pass','restoration_pass','exact_pack_transfer','screenshots','failure','elapsed_seconds')},indent=2));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
