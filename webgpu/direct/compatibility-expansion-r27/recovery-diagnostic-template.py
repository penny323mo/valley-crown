#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r28.html');p.add_argument('--kind',choices=['housing','barracks'],default='housing');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
profile=tempfile.TemporaryDirectory(prefix='vc-r19-actual-profile-')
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
   if domain=='entry' and action=='open_maps':page.screenshot(path=str(a.out/'actual-main-menu.png'),timeout=20000)
   attr='data-actual-entry-token' if domain=='entry' else 'data-actual-title-token'
   loc=page.locator(f'button[{attr}="{q["token"]}"]');assert loc.count()==1 and loc.is_enabled();loc.tap(timeout=30000)
   ack=page.wait_for_function("""({domain,token,generation})=>{const h=domain==='entry'?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus,q=h?.read();return q?.replies.find(r=>r.token===token&&r.generation===generation&&r.accepted===true)||false}""",arg={'domain':domain,**q},timeout=60000).json_value()
   data['steps'].append({'action':action,'reason':ack['reason']});print(action,ack['accepted'],flush=True)
  for act in ['open_maps','open_civic','open_crossroads']:step('entry',act)
  step('title','new',4,0);step('title','new_variant',4,3)
  try:page.screenshot(path=str(a.out/'actual-loading.png'),timeout=12000)
  except TimeoutError:pass
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualStartupStages:s.actualStartupStages,events:s.events.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  stamps={e['kind']:e['ms'] for e in result['events'] if 'ms' in e}
  if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
   t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
   data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
  print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  # Capture actual recovery reason before any screenshot/comparison; never mask native hold.
  def runtime_checkpoint():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native;return {started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,native:n&&{tick:n.tick,sequence:n.sequence,paused:n.paused,active:n.active,input_allowed:n.input_allowed,lifecycle:n.hud?.lifecycle_state,recovery:n.native_viewport_recovery},events:s.events.filter(e=>/fault|recovery|fallback|hold|lease|error/i.test(e.kind)).slice(-20),last:s.events.slice(-8).map(({kind,ms,session,tick,sequence,error,reason})=>({kind,ms,session,tick,sequence,error,reason}))}}""")
  data['runtime_pre_capture']=runtime_checkpoint()
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR16Throughput:e.actualR16Throughput,actualR28Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R28")))}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  data['runtime_post_capture']=runtime_checkpoint()
  assert not data['runtime_post_capture']['native'].get('paused') and data['runtime_post_capture']['native'].get('input_allowed'),data['runtime_post_capture']
  data['opening_pass']=True
  def status():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;return {native:{tick:n.tick,sequence:n.sequence,bank:n.hud.bank,selected:n.hud.selected,facility:n.hud.facility,status:n.hud.status,pending:n.hud.pending,commands:n.hud.commands,sites:n.sites.filter(q=>q.owner===n.seat),actors:n.actors.filter(q=>q.seat===n.seat)},shown:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected},request:s.latestRequest,passive:s.passive.slice(-2),replies:s.replies.slice(-12),errors:s.errors}}""")
  # Real user-like group rectangle, based only on current displayed native
  # view and friendly units. CDP delivers trusted physical-style touches.
  group=data['group_observation']={}
  try:
   aim=page.wait_for_function("""()=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');
    if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2')return false;
    const v=s.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const hit=pt=>{const [px,py]=pt,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
    const own=s.actors.filter(q=>q.seat===s.seat&&q.hp>0).map(q=>({...q,point:project([q.world[0],q.world[1]+.52,q.world[2]])}));
    const army=own.filter(q=>['spear','bow'].includes(q.kind)&&q.mode==='idle'&&n.actors.some(a=>a.id===q.id&&a.mode==='idle'&&a.world.every((v,i)=>Math.abs(v-q.world[i])<.02)));
    if(army.length<2)return false;
    const minX=Math.min(...army.map(a=>a.point[0])),maxX=Math.max(...army.map(a=>a.point[0])),minY=Math.min(...army.map(a=>a.point[1])),maxY=Math.max(...army.map(a=>a.point[1]));
    const candidates=[];
    for(const margin of [10,15,20,25])for(const dir of [1,2]){
     const a=[minX-margin,minY-margin],b=[maxX+margin,maxY+margin],c=[a[0],b[1]],d=[b[0],a[1]];
     const start=dir===1?a:c,end=dir===1?b:d;
     if(!hit(start)||!hit(end))continue;
     const candidate=own.filter(z=>z.point[0]>=a[0]&&z.point[0]<b[0]&&z.point[1]>=a[1]&&z.point[1]<b[1]);if(!candidate.some(z=>z.kind==='worker'&&!z.has_cargo&&z.mode!=='build'))continue;
     candidates.push({start,end,expected:candidate.map(z=>({id:z.id,kind:z.kind,point:z.point})),army:army.map(z=>z.id),margin,session:n.session,tick:s.tick,priorRequest:Math.max(0,...st.requests.map(z=>z.request_id??0),...st.replies.map(z=>z.request_id??0))});
    }
    return candidates.sort((a,b)=>a.expected.length-b.expected.length||a.margin-b.margin)[0]||false;
   }""",timeout=16000).json_value()
   group['aim']=aim;cdp=b.new_cdp_session(page)
   def point(v):return {'x':v[0],'y':v[1],'id':1,'radiusX':3,'radiusY':3,'force':1}
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(aim['start'])]})
   for f in [.25,.5,.8,1.0]:
    v=[a+(z-a)*f for a,z in zip(aim['start'],aim['end'])]
    cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[point(v)]})
   try:
    group['drag_preview']=page.evaluate("""()=>{const el=document.querySelector('.vc-box');return {visible:!!el&&!el.hidden,text:el?.innerText??'',candidateCount:el?.dataset?.r17CandidateCount??null,preview:el?.dataset?.r17Preview??null,rect:el?.getBoundingClientRect().toJSON(),nativeSelected:ValleyCrownRenderStatus.read().native?.hud?.selected??[]}}""")
    page.screenshot(path=str(a.out/'actual-group-drag.png'),timeout=20000)
   finally:cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
   q=page.wait_for_function("""({prior,session})=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>prior&&q.type==='box');if(!r)return false;const p=s.replies.find(q=>q.request_id===r.request_id&&q.session===session);return p?{request:r,reply:p}:false}""",arg={'prior':aim['priorRequest'],'session':aim['session']},timeout=14000).json_value()
   group['routed']=q;print('GROUP',q['reply'].get('accepted'),q['reply'].get('selected'),flush=True)
   selected=q['reply'].get('selected',[])
   assert q['reply']['accepted'] and all(i in selected for i in aim['army']) and len(selected)>=3,q
   page.wait_for_function("""ids=>{const st=ValleyCrownRenderStatus.read();return st.native?.hud.selected.length===ids.length&&ids.every(id=>st.native.hud.selected.includes(id)&&st.displayed?.hud.selected.includes(id))&&!st.fatal}""",arg=selected,timeout=12000)
   group['observed']=status();group['squad_ui']=page.evaluate("()=>{const e=document.querySelector('.vc-squad-register');return {text:e?.innerText??null,count:e?.dataset.nativeSelectedTotal??null,visible:!!e&&!e.hidden}}")
   group['actual_selected_instrument']=page.evaluate("""()=>{const e=document.querySelector('.vc-inspector'),s=ValleyCrownRenderStatus.read();return {visible:!!e&&!e.hidden,text:e?.innerText??'',dataset:e?{...e.dataset}:{},nativeSelected:s.native?.hud?.selected,displayedSelected:s.displayed?.hud?.selected}}""")
   group['selection_pass']=True
   page.screenshot(path=str(a.out/'actual-selected-group.png'),timeout=20000)
  except Exception as exc:group['error']=repr(exc);group['runtime_stop']=runtime_checkpoint();print('GROUP HOLD',repr(exc),flush=True)
  (a.out/'group-observation.json').write_text(json.dumps(group,ensure_ascii=False,indent=2))

  # This run verifies the new atlas and selected HUD only, not another march.
  atlas=data['atlas_observation']={}
  try:
   assert group.get('selection_pass'),'native group selection was not confirmed'
   atlas['role_layout']=page.evaluate("""()=>{const e=document.querySelector('.vc-inspector'),h=e?.getBoundingClientRect(),scroll=e?.querySelector('.vc-inspect-text'),cl=scroll?.getBoundingClientRect();return {rect:h?.toJSON(),clip:cl?.toJSON(),scrollHeight:scroll?.scrollHeight,clientHeight:scroll?.clientHeight,roles:[...document.querySelectorAll('.vc-squad-chip[data-r26-regiment]')].map(c=>{const r=c.getBoundingClientRect();return {role:c.dataset.r26Regiment,rect:r.toJSON(),whollyInPanel:!!h&&r.top>=h.top&&r.bottom<=h.bottom&&r.left>=h.left&&r.right<=h.right,whollyInScroll:!!cl&&r.top>=cl.top&&r.bottom<=cl.bottom&&r.left>=cl.left&&r.right<=cl.right,text:c.innerText}})}}""")
   btn=page.locator('.vc-atlas-launch');assert btn.count()==1 and btn.is_enabled(), 'atlas unavailable'
   btn.tap(timeout=12000)
   page.wait_for_function("()=>{const e=document.querySelector('.vc-strategic-atlas');return e&&!e.hidden}",timeout=10000)
   page.screenshot(path=str(a.out/'actual-atlas.png'),timeout=20000)
   # A single explicit user-like button activation, no forced or direct bridge calls.
   tab=page.locator('.vc-strategic-atlas button[data-atlas-filter=field]');assert tab.count()==1 and tab.is_enabled(),'native intel tab unavailable'
   tab.tap(timeout=12000)
   page.wait_for_function("()=>{const b=document.querySelector('.vc-strategic-atlas button[data-atlas-filter=field]');return b?.getAttribute('aria-pressed')==='true'}",timeout=10000)
   atlas['actual']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=document.querySelector('.vc-strategic-atlas');const disclosed=z=>{const t=z.terrain,team=z.actors.find(a=>a.seat===z.seat)?.team;return z.actors.filter(q=>q.hp>0&&q.team!==team&&q.seat!==z.seat&&t.current[(q.cell[1]+t.radius)*t.width+q.cell[0]+t.radius]&&t.explored[(q.cell[1]+t.radius)*t.width+q.cell[0]+t.radius]).map(q=>q.id)};return {actualDisclosedHostileNative:disclosed(n),actualDisclosedHostileDisplayed:disclosed(d),text:e?.innerText??null,summary:e?.querySelector('[data-atlas-summary="current"]')?.innerText,contactRows:[...e.querySelectorAll('.vc-r16-survey-row:not([hidden])')].map(q=>q.innerText),empty:e?.querySelector('.vc-r16-survey-empty')?.innerText,selectedNative:n.hud.selected,selectedDisplayed:d.hud.selected,currentVisibleRows:n.actors.filter(q=>q.seat!==n.seat).map(q=>({id:q.id,team:q.team,seat:q.seat,kind:q.kind,cell:q.cell,hp:q.hp})),ownTeam:n.actors.find(q=>q.seat===n.seat)?.team,requests:s.requests.slice(-10),errors:s.errors}}""")
   x=atlas['actual'];atlas['pass']=x['selectedNative']==group['routed']['reply']['selected'] and not x['errors'] and bool(x.get('summary')) and ('敵 '+str(len(x['actualDisclosedHostileDisplayed']))) in x['summary']
   page.screenshot(path=str(a.out/'actual-intel.png'),timeout=20000)
  except Exception as exc:atlas['error']=repr(exc);atlas['runtime_stop']=runtime_checkpoint();print('ATLAS HOLD',repr(exc),flush=True)
  (a.out/'atlas-observation.json').write_text(json.dumps(atlas,ensure_ascii=False,indent=2))
  data['pass']=bool(data.get('opening_pass') and group.get('selection_pass') and atlas.get('pass'))
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
