#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r20.html');p.add_argument('--kind',choices=['housing','barracks'],default='housing');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def end_headers(self):
  if a.loopback:self.send_header('Cross-Origin-Opener-Policy','same-origin');self.send_header('Cross-Origin-Embedder-Policy','require-corp')
  self.send_header('Cache-Control','no-store');super().end_headers()
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0 if a.loopback else 18443),partial(H,directory=a.package))
cert_dir=tempfile.TemporaryDirectory(prefix='vc-r6-tls-')
if a.loopback:origin=f'http://127.0.0.1:{srv.server_port}'
else:
 origin='https://vc-host.test:18443'
 crt=Path(cert_dir.name)/'cert.pem';key=Path(cert_dir.name)/'key.pem'
 subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=vc-host.test','-addext','subjectAltName=DNS:vc-host.test','-keyout',str(key),'-out',str(crt)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(crt,key);srv.socket=tls.wrap_socket(srv.socket,server_side=True)
threading.Thread(target=srv.serve_forever,daemon=True).start()
data={'steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r20-actual-profile-')
try:
 with sync_playwright() as p:
  env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
  def start_browser():
   context=p.chromium.launch_persistent_context(profile.name,executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'],viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
   q=context.pages[0] if context.pages else context.new_page()
   q.on('pageerror',lambda e:data['errors'].append(str(e)))
   q.goto(f'{origin}/{a.entry}',wait_until='domcontentloaded',timeout=60000)
   return context,q
  b,page=start_browser()
  data['host']=page.evaluate('()=>({origin:location.origin,secure:isSecureContext,isolation:crossOriginIsolated,sharedArrayBuffer:typeof SharedArrayBuffer,crypto:!!crypto.subtle,qualification:window.ValleyCrownR6HostStatus})')
  assert data['host']['qualification']['admitted'],data['host']
  def step(domain,action,count=None,lineage=None):
   spec={'domain':domain,'action':action,'count':count,'lineage':lineage}
   q=page.wait_for_function("""({domain,action,count,lineage})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;return {token:rows[0].token,generation:s.generation}}""",arg=spec,timeout=60000).json_value()
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled();loc.tap(timeout=30000)
   ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();return q?.replies.find(r=>r.token===token&&r.generation===generation&&r.accepted===true)||false}""",arg={'domain':domain,**q},timeout=60000).json_value()
   data['steps'].append({'action':action,'reason':ack['reason']});print(action,ack['accepted'],flush=True)
  for act in ['open_maps','open_civic','open_crossroads']:step('entry',act)
  step('title','new',4,0);step('title','new_variant',4,3)
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualStartupStages:s.actualStartupStages,events:s.events.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  stamps={e['kind']:e['ms'] for e in result['events'] if 'ms' in e}
  if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
   t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
   data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
  print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR16Throughput:e.actualR16Throughput,actualR20Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R20")))}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  data['opening_pass']=True
  camera=data['camera_observation']={}
  cdp=b.new_cdp_session(page)
  def read():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence;const snap=z=>z&&({session:z.session,tick:z.tick,sequence:z.sequence,view:z.view,bank:z.hud.bank,selected:z.hud.selected,pending:z.hud.pending,age:z.hud.age,status:z.hud.status});return {native:snap(n),shown:snap(d),requests:s.requests,replies:s.replies,events:s.events.slice(-15),errors:s.errors,fatal:s.fatal,backend:e.actual_backend,missing:e.missing,draws:e.draws}}""")
  def aim():
   return page.wait_for_function("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,c=document.querySelector('canvas.vc-world');if(!n?.active||!n.input_allowed||s.fatal||s.errors.length||!c||JSON.stringify(n.view)!==JSON.stringify(d?.view))return false;const r=c.getBoundingClientRect(),[x,y,w,h]=n.view.logical_rect;const hit=(px,py)=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};for(const [cx,cy] of [[480,190],[455,200],[420,188],[480,220],[445,155]])if([cx-100,cx-38,cx+38,cx+100,cx-58,cx+62].every(px=>hit(px,cy))&&[cx-40,cx+40].every(px=>hit(px+35,cy+14)))return {center:[cx,cy],view:n.view,priorRequest:Math.max(0,...s.requests.map(z=>z.request_id??0),...s.replies.map(z=>z.request_id??0))};return false}""",timeout=12000).json_value()
  def send_pair(t,p1,p2):
   pts=[] if t=='touchEnd' else [{'x':p1[0],'y':p1[1],'id':1,'radiusX':4,'radiusY':4,'force':1},{'x':p2[0],'y':p2[1],'id':2,'radiusX':4,'radiusY':4,'force':1}]
   cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':pts})
  def gesture(center,half_start,half_end,dx=0,dy=0):
   cx,cy=center
   pair=lambda f:([cx+dx*f-(half_start+f*(half_end-half_start)),cy+dy*f],[cx+dx*f+(half_start+f*(half_end-half_start)),cy+dy*f])
   send_pair('touchStart',*pair(0))
   try:
    for f in [.33,.66,1.0]:
     send_pair('touchMove',*pair(f));page.wait_for_timeout(650)
   finally:send_pair('touchEnd',*pair(1))
  try:
   pa=aim();camera['before']=read()
   gesture(pa['center'],38,95)
   camera['spread']=page.wait_for_function("""({priorRequest,view})=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;if(s.fatal||s.errors.length)return {hold:true,errors:s.errors};const req=s.requests.filter(q=>q.request_id>priorRequest&&q.type==='pinch-pan'),replies=s.replies.filter(q=>req.some(r=>r.request_id===q.request_id)&&q.accepted&&q.session===n.session);if(!req.length||!replies.length||Math.abs(n.view.orthographic_size-view.orthographic_size)<1||JSON.stringify(n.view)!==JSON.stringify(d?.view))return false;return {request:req,reply:replies,view:n.view,displayed:d.view,tick:n.tick,selected:n.hud.selected,pending:n.hud.pending}}""",arg=pa,timeout=16000).json_value()
   camera['spread_observed']=read()
   assert not camera['spread'].get('hold'),camera['spread']
   before=camera['before']['native'];after=camera['spread']['view']
   camera['spread_pass']=after['orthographic_size']<before['view']['orthographic_size']-1 and camera['spread']['selected']==before['selected'] and camera['spread']['pending']==before['pending']
   print('PINCH',before['view']['orthographic_size'],after['orthographic_size'],flush=True)
   page.screenshot(path=str(a.out/'actual-native-closeup.png'),timeout=30000)
   # Second genuine two-finger gesture: constant separation, translation only.
   pb=aim();camera['pan_before']=read()
   gesture(pb['center'],40,40,dx=35,dy=14)
   camera['pan']=page.wait_for_function("""({priorRequest,view})=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;if(s.fatal||s.errors.length)return {hold:true,errors:s.errors};const req=s.requests.filter(q=>q.request_id>priorRequest&&q.type==='pinch-pan'),replies=s.replies.filter(q=>req.some(r=>r.request_id===q.request_id)&&q.accepted&&q.session===n.session);if(!req.length||!replies.length||Math.hypot(...n.view.focus.map((v,i)=>v-view.focus[i]))<.2||JSON.stringify(n.view)!==JSON.stringify(d?.view))return false;return {request:req,reply:replies,view:n.view,displayed:d.view,tick:n.tick,selected:n.hud.selected,pending:n.hud.pending}}""",arg=pb,timeout=16000).json_value()
   camera['pan_observed']=read()
   assert not camera['pan'].get('hold'),camera['pan']
   p0=camera['pan_before']['native'];p1=camera['pan']['view']
   drift=abs(p0['view']['orthographic_size']-p1['orthographic_size']);delta=sum((v-p0['view']['focus'][i])**2 for i,v in enumerate(p1['focus']))**.5
   camera['pan_zoom_drift']=drift;camera['pan_focus_delta_m']=delta
   camera['pan_pass']=drift<.02 and delta>.2 and camera['pan']['selected']==p0['selected'] and camera['pan']['pending']==p0['pending']
   all_new=[q for q in camera['pan_observed']['requests'] if (q.get('request_id') or 0)>pa['priorRequest']]
   camera['no_world_order']=not any(q['type'] in ['tap','box','command','placement-preview'] for q in all_new)
   print('PAN',drift,delta,'no_world_order',camera['no_world_order'],flush=True)
   page.screenshot(path=str(a.out/'actual-native-pan.png'),timeout=30000)
  except Exception as exc:
   camera['error']=repr(exc);print('CAMERA HOLD',repr(exc),flush=True)
   try:camera['last']=read();page.screenshot(path=str(a.out/'actual-camera-last.png'),timeout=20000)
   except Exception:pass
  (a.out/'camera-observation.json').write_text(json.dumps(camera,ensure_ascii=False,indent=2))
  # One additional read-only panel inspection via its true visible touch button,
  # no fake native price, resource, market, training or technology state.
  economy=data['economy_observation']={}
  try:
   q=page.evaluate("""()=>{const b=document.querySelector('.vc-economy-toggle');if(!b||b.disabled)return null;const r=b.getBoundingClientRect(),pt=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...pt);return r.width>=44&&r.height>=44&&(b===hit||b.contains(hit))?pt:null}""")
   assert q
   page.touchscreen.tap(*q)
   page.wait_for_function("()=>{const e=document.querySelector('.vc-economy-ledger');return e&&!e.hidden}",timeout=8000)
   economy['panel']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),e=document.querySelector('.vc-economy-ledger');return {text:e.innerText,age:s.native.hud.age,bank:s.native.hud.bank,visible:!e.hidden,rows:[...e.querySelectorAll('[class*=r20]')].filter(z=>!z.hidden&&z.getBoundingClientRect().height>0).map(z=>({class:z.className,text:z.innerText,dataset:{...z.dataset}})).slice(0,30)}}""")
   page.screenshot(path=str(a.out/'actual-economy.png'),timeout=20000)
   economy['pass']=bool(economy['panel']['visible'])
  except Exception as exc:economy['error']=repr(exc);print('ECONOMY HOLD',repr(exc),flush=True)
  data['pass']=bool(data.get('opening_pass') and camera.get('spread_pass') and camera.get('pan_pass') and camera.get('no_world_order') and economy.get('pass'))
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
