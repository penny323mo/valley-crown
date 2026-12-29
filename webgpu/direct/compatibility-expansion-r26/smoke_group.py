#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r26.html');p.add_argument('--kind',choices=['housing','barracks'],default='housing');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR16Throughput:e.actualR16Throughput,actualR26Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R26")))}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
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
  except Exception as exc:group['error']=repr(exc);print('GROUP HOLD',repr(exc),flush=True)
  (a.out/'group-observation.json').write_text(json.dumps(group,ensure_ascii=False,indent=2))
  # One ordinary ground tap with the actual selected mixed group.
  # No additional native calls, fabricated path, target, or clock.
  march=data['march_observation']={}
  try:
   assert group.get('selection_pass'),group.get('error')
   pos=page.wait_for_function("""()=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');
    if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2'||n.hud.pending||s.hud.pending)return false;
    const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const hit=pt=>{const [px,py]=pt,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
    const sel=n.actors.filter(a=>a.seat===n.seat&&a.hp>0&&n.hud.selected.includes(a.id));
    if(sel.length<3||!sel.some(a=>a.kind==='worker'&&!a.has_cargo&&a.mode!=='build')||!s.hud.selected.every(id=>n.hud.selected.includes(id)))return false;
    const eligible=sel.filter(a=>!a.has_cargo&&a.mode!=='build');
    const actors=s.actors.map(q=>({...q,point:project([q.world[0],q.world[1]+.52,q.world[2]])}));
    const taken=[...s.stocks,...s.keeps,...s.sites,...s.flags].flatMap(q=>[q.cell,...(q.footprint??[]),...(q.cells??[])]).filter(a=>Array.isArray(a)&&a.length===2);
    const worldTaken=[...s.stocks,...s.keeps,...s.sites,...s.flags].filter(q=>q.world?.length===3).map(q=>project(q.world));
    const minDist=(cell,rows)=>Math.min(...rows.map(q=>Math.hypot(q[0]-cell[0],q[1]-cell[1])));
    const candidates=[];
    for(let x=65;x<=79;x++)for(let z=-22;z<=-10;z++){
      const cell=[x,z],pt=project([x*t.cell_m,0,z*t.cell_m]);if(t.known[(z+t.radius)*t.width+x+t.radius]!==1||!hit(pt)||minDist(cell,taken)<5||minDist(pt,worldTaken)<35||minDist(pt,actors.map(a=>a.point))<24||minDist(cell,eligible.map(a=>a.cell))<6)continue;
      let valid=true;for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){let i=(z+dy+t.radius)*t.width+x+dx+t.radius;if(!t.current[i]||!t.explored[i]||![1,2,3].includes(t.known[i]))valid=false;}if(!valid)continue;
      const maxDist=Math.max(...eligible.map(a=>Math.hypot(x-a.cell[0],z-a.cell[1])));candidates.push({cell,point:pt,score:maxDist+Math.hypot(x-71,z+17)*.5});
    }
    const q=candidates.sort((a,b)=>a.score-b.score)[0];return q?{...q,selected:sel,eligible,session:n.session,tick:n.tick,displayed_tick:s.tick,priorRequest:Math.max(0,...st.requests.map(z=>z.request_id??0),...st.replies.map(z=>z.request_id??0))}:false;
   }""",timeout=18000).json_value()
   march['aim']=pos
   page.touchscreen.tap(*pos['point'])
   reply=page.wait_for_function("""({priorRequest,session})=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>priorRequest&&q.type==='tap');if(!r)return false;const p=s.replies.find(q=>q.request_id===r.request_id&&q.session===session);return p?{request:r,reply:p}:false}""",arg=pos,timeout=15000).json_value()
   march['routed']=reply;print('MARCH TAP',reply['reply'].get('accepted'),reply['reply'].get('selected'),pos['cell'],flush=True)
   assert reply['reply']['accepted'],reply
   ids=[a['id'] for a in pos['eligible']]
   march['samples']=[]
   start=time.monotonic();last_seq=None;last_change=start
   def observe():
    v=page.evaluate("""ids=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence;const choose=x=>x&&{tick:x.tick,sequence:x.sequence,status:x.hud.status,selected:x.hud.selected,actors:x.actors.filter(a=>ids.includes(a.id)).map(a=>({id:a.id,kind:a.kind,cell:a.cell,world:a.world,mode:a.mode,has_cargo:a.has_cargo,clip:a.visual?.clip}))};const panel=[...document.querySelectorAll('[data-r19-march]')].filter(e=>!e.hidden&&e.getBoundingClientRect().height>0);return {native:choose(n),shown:choose(d),fatal:s.fatal,errors:s.errors,evidence:e&&{backend:e.actual_backend,missing:e.missing,draws:e.draws,r19:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes('R19')))},feedback:panel.map(e=>({class:e.className,text:e.innerText,dataset:{...e.dataset}})),muster:[...document.querySelectorAll('[data-actual-muster-role]')].filter(e=>!e.hidden&&e.getBoundingClientRect().height>0).map(e=>({text:e.innerText,role:e.dataset.actualMusterRole,activity:e.dataset.actualRoleModeCounts}))}}""",ids)
    return v
   first_motion=False;done=False
   while time.monotonic()-start<130:
    v=observe();n=v['native'];v['seconds']=round(time.monotonic()-start,2)
    if v['fatal'] or v['errors']:
     march['runtime_stop']={'fatal':v['fatal'],'errors':v['errors'],'native':n,'shown':v['shown'],'feedback':v['feedback']};print('MARCH RUNTIME STOP',json.dumps(march['runtime_stop'],ensure_ascii=False),flush=True);break
    if n['sequence']!=last_seq:
     last_seq=n['sequence'];last_change=time.monotonic();march['samples'].append(v)
     print('MARCH',n['tick'],[(a['id'],a['mode'],a['cell']) for a in n['actors']],flush=True)
     (a.out/'march-observation.json').write_text(json.dumps(march,ensure_ascii=False,indent=2))
    elif time.monotonic()-last_change>24:break
    actors={a['id']:a for a in n['actors']}
    if not first_motion and sum(a['mode']=='move' for a in actors.values())>=2:
     first_motion=True;page.screenshot(path=str(a.out/'actual-march-enroute.png'),timeout=20000)
    if len(actors)==len(ids) and all(a['mode']=='idle' and a['cell']!=next(q['cell'] for q in pos['eligible'] if q['id']==a['id']) and sum((a['cell'][i]-pos['cell'][i])**2 for i in range(2))<=25 for a in actors.values()):
     done=True;break
    page.wait_for_timeout(2500)
   march['observed_native_idle_near_anchor']=done
   base={a['id']:a for a in pos['eligible']};observed=march['samples']
   final=(observed[-1]['native']['actors'] if observed else [])
   march['actors']=[{'id':i,'kind':base[i]['kind'],'from_cell':base[i]['cell'],'observed_move':any(next((a['mode']=='move' and a['cell']!=base[i]['cell'] for a in s['native']['actors'] if a['id']==i),False) for s in observed),'last':next((a for a in final if a['id']==i),None)} for i in ids]
   march['pass']=done and all(a['observed_move'] for a in march['actors']) and len({tuple(a['last']['cell']) for a in march['actors'] if a['last']})==len(ids)
   march['final_sample']=observed[-1] if observed else None
   if done:page.screenshot(path=str(a.out/'actual-march-arrived.png'),timeout=20000)
   else:page.screenshot(path=str(a.out/'actual-march-last.png'),timeout=20000)
  except Exception as exc:march['error']=repr(exc);print('MARCH HOLD',repr(exc),flush=True)
  (a.out/'march-observation.json').write_text(json.dumps(march,ensure_ascii=False,indent=2))
  data['pass']=bool(data.get('opening_pass') and group.get('selection_pass') and march.get('pass'))
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
