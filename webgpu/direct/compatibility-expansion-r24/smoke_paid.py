#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r24.html');p.add_argument('--kind',choices=['housing','barracks'],default='barracks');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
try:
 with sync_playwright() as p:
  env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
  b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'])
  page=b.new_page(viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
  page.on('pageerror',lambda e:data['errors'].append(str(e)))
  page.goto(f'{origin}/{a.entry}',wait_until='domcontentloaded',timeout=60000)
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
  try:
   page.wait_for_function("()=>{const e=document.querySelector('.vc-r23-load-line');return e&&!e.hidden&&e.getBoundingClientRect().height>0}",timeout=12000)
   page.screenshot(path=str(a.out/'actual-loading.png'),timeout=12000)
  except TimeoutError:pass
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualStartupStages:s.actualStartupStages,events:s.events.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  stamps={e['kind']:e['ms'] for e in result['events'] if 'ms' in e}
  if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
   t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
   data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
  print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR24Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R24")))}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  data['opening_pass']=True
  # R22 already proved planning panel; avoid delaying early stationary worker selection.
  def status():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;return {native:{tick:n.tick,sequence:n.sequence,bank:n.hud.bank,age:n.hud.age,selected:n.hud.selected,facility:n.hud.facility,status:n.hud.status,pending:n.hud.pending,commands:n.hud.commands,sites:n.sites.filter(q=>q.owner===n.seat),actors:n.actors.filter(q=>q.seat===n.seat)},shown:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected},request:s.latestRequest,passive:s.passive.slice(-2),replies:s.replies.slice(-12),errors:s.errors}}""")
  # Positions are read only from *actual displayed* native snapshot.
  # No synthetic model state or direct bridge calls.
  def pick(typ,worker=None,kind=None,exclude=None):
   expression="""async ({typ,worker,kind,exclude})=>{
    const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');
    if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2')return false;
    const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const hit=pt=>{const [px,py]=pt,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
    const rows=s.actors.map(q=>({...q,point:project([q.world[0],q.world[1]+.52,q.world[2]])})),near=(pt,skip)=>Math.min(...rows.filter(q=>q.id!==skip).map(q=>Math.hypot(q.point[0]-pt[0],q.point[1]-pt[1])));
    const common={tick:s.tick,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session};
    const advice=await import('./runtime/current-market-placement-advice-r21.mjs');
    if(typ==='keep'){
      const k=s.keeps.find(q=>q.id===s.seat&&q.alive===true),native=n.keeps.find(q=>q.id===n.seat&&q.alive===true);if(!k||!native||String(k.cell)!==String(native.cell))return false;
      const points=[];for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){if(Math.hypot(i,j)>2)continue;const c=[k.cell[0]+i,k.cell[1]+j],q=project([c[0]*t.cell_m,0,c[1]*t.cell_m]);if(hit(q)&&near(q)>18)points.push({cell:c,point:q,d:Math.hypot(i,j)});}
      points.sort((a,b)=>a.d-b.d);return points.length?{...common,id:k.id,...points[0],type:'tap'}:false;
    }
    if(typ==='worker'){
      const lead=advice.priorHomeLead(s),dist=q=>lead?Math.hypot(q.cell[0]-lead[0],q.cell[1]-lead[1]):0;
      const cand=rows.filter(q=>q.kind==='worker'&&q.seat===s.seat&&!q.has_cargo&&q.cargo_amount===0&&q.mode==='idle'&&typeof q.visual?.clip==='string'&&!/walk|run|carry/i.test(q.visual.clip)&&hit(q.point)&&n.actors.some(a=>a.id===q.id&&a.mode==='idle'&&!a.has_cargo&&typeof a.visual?.clip==='string'&&!/walk|run|carry/i.test(a.visual.clip)&&a.world.every((v,i)=>Math.abs(v-q.world[i])<.02))).map(q=>({...q,spacing:near(q.point,q.id)})).filter(q=>q.spacing>15).sort((a,b)=>(lead?dist(a)-dist(b):0)||(b.mode==='idle')-(a.mode==='idle')||((b.id===5)-(a.id===5))||((b.id===4)-(a.id===4))||b.spacing-a.spacing);
      return cand.length?{...common,id:cand[0].id,point:cand[0].point,mode:cand[0].mode,clip:cand[0].visual?.clip,world:cand[0].world}:false;
    }
    if(!n.hud.selected.includes(worker)||!s.hud.selected.includes(worker))return false;
    const row=rows.find(q=>q.id===worker);
    if(!row)return false;
    if(typ==='resource'){
      const stocks=s.stocks.filter(q=>q.left>0).map(q=>({...q,point:project(q.world)})).filter(q=>hit(q.point)&&near(q.point)>18).sort((a,b)=>Math.hypot(a.world[0]-row.world[0],a.world[2]-row.world[2])-Math.hypot(b.world[0]-row.world[0],b.world[2]-row.world[2]));
      return stocks.length?{...common,id:stocks[0].id,kind:stocks[0].kind,cell:stocks[0].cell,point:stocks[0].point}:false;
    }
    if(typ==='build'&&['barracks','housing','market'].includes(kind)){
      const ranked=advice.rankHomeCandidates(s,n,{kind,excluded:exclude??[],pointOf:c=>project([c[0]*t.cell_m,0,c[1]*t.cell_m]),hit,near});
      const preferred=(kind==='barracks'?ranked.find(q=>String(q.cell)==='62,-10'):null)??ranked[0];return ranked.length?{...common,...preferred,from:row.world,rankedPreviewCandidates:ranked.map(({cell,basis,score,rankEvidence})=>({cell,basis,score,rankEvidence}))}:false;
    }
    const taken=[...s.actors,...s.stocks,...s.keeps,...s.sites,...s.flags].flatMap(q=>[q.cell,...(q.footprint??[]),...(q.cells??[])]).filter(a=>Array.isArray(a)&&a.length===2);
    const rad=typ==='ground'?0:kind==='housing'?1:2;
    for(let dist=4;dist<=14;dist++)for(const [dx,dz] of [[dist,0],[0,dist],[-dist,0],[0,-dist],[dist,dist],[-dist,dist],[dist,-dist],[-dist,-dist]]){
      const cell=[row.cell[0]+dx,row.cell[1]+dz];
      if(exclude?.some(q=>String(q)===String(cell)))continue;
      const pts=[];for(let y=-rad;y<=rad;y++)for(let x=-rad;x<=rad;x++)if(kind==='market'||rad!==2||Math.abs(x)+Math.abs(y)<=3)pts.push([cell[0]+x,cell[1]+y]);
      if(pts.some(q=>{const i=(q[1]+t.radius)*t.width+q[0]+t.radius;return !t.current[i]||!t.explored[i]||![1,2,3].includes(t.known[i])||taken.some(a=>Math.hypot(a[0]-q[0],a[1]-q[1])<2)}))continue;
      const point=project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]);if(!hit(point)||near(point)<18)continue;
      return {...common,cell,point,from:row.world};
    }return false;
   }"""
   limit=time.monotonic()+15
   while time.monotonic()<limit:
    v=page.evaluate(expression,{"typ":typ,"worker":worker,"kind":kind,"exclude":exclude or []})
    if isinstance(v,dict):return v
    page.wait_for_timeout(160)
   raise AssertionError({"actual_target_unavailable":typ,"kind":kind,"observed":status()})
  def wait_reply(prior,typ='tap'):
   return page.wait_for_function("""({prior,typ})=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>prior&&q.type===typ);if(!r)return false;return s.replies.find(q=>q.request_id===r.request_id&&q.session===s.native.session)||false}""",arg={"prior":prior,"typ":typ},timeout=12000).json_value()
  def tap(p):
   page.touchscreen.tap(*p['point'])
   q=wait_reply(p['priorRequest'],p.get('type','tap'))
   data['steps'].append({'target':p,'reply':q,'observed':status()});print('TOUCH',p.get('row',{}).get('action',p.get('cell',p.get('id'))),q.get('accepted'),flush=True)
   assert q['accepted'],q
   return q
  # Actual R24 roster selection: physical tap of existing field desk and
  # explicit button, not injected model state or a fabricated command.
  launch=page.locator('.vc-r9-field-launch')
  launch.wait_for(state='visible',timeout=12000)
  launch.tap(timeout=12000)
  roster=page.wait_for_function("""()=>{const e=document.querySelector('[data-vc-r24-worker-pick]');if(!e||e.hidden||e.disabled||!e.dataset.actualActorId)return false;const r=e.getBoundingClientRect(),xy=[r.x+r.width/2,r.y+r.height/2];if(r.width<44||r.height<44||!e.contains(document.elementFromPoint(...xy)))return false;const s=ValleyCrownRenderStatus.read();return {id:Number(e.dataset.actualActorId),point:xy,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),type:'tap',label:e.textContent,session:s.native.session}}""",timeout=15000).json_value()
  data['actual_roster_target']=roster
  page.screenshot(path=str(a.out/'actual-worker-roster.png'),timeout=20000)
  # Fresh target after screenshot, no stale sampled point/ID.
  roster=page.evaluate("""()=>{const e=document.querySelector('[data-vc-r24-worker-pick]'),s=ValleyCrownRenderStatus.read();if(!e||e.hidden||e.disabled||!e.dataset.actualActorId)return null;const r=e.getBoundingClientRect();return {id:Number(e.dataset.actualActorId),point:[r.x+r.width/2,r.y+r.height/2],priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),type:'tap',label:e.textContent,session:s.native.session}}""")
  assert roster, "visible actual roster became unavailable"
  start=tap(roster)
  # Native selected ID comes from the actual accepted single request. User
  # may see a different current actor if roster priority changed as tapped.
  picked=page.evaluate("""rid=>ValleyCrownRenderStatus.read().events.find(e=>e.kind==='ui-routed-request'&&e.type==='r24-visible-worker-pick'&&e.request_id===rid)||null""",start['request_id'])
  data['actual_roster_gesture']=picked
  assert picked and picked['native_world_tap_only'] and picked['actor_id'] in start['selected'],{'roster_gesture':picked,'reply':start}
  worker=picked['actor_id']
  page.wait_for_function("id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)",arg=worker,timeout=8000)
  data['selection_pass']=True
  page.screenshot(path=str(a.out/'actual-selected.png'),timeout=30000)
  # Native command deck is the sole authority for a button and its cost.
  # Navigation is bounded; never click a hidden/unbound command.
  actions=['grand_house','housing'] if a.kind=='housing' else ['barracks','grand_barracks']
  def cmd(actions):
   return page.evaluate("""actions=>{const s=ValleyCrownRenderStatus.read(),rows=s.native.hud.commands;for(const a of actions){for(const b of document.querySelectorAll('button[data-actual-action]')){const r=b.getBoundingClientRect();if(b.dataset.actualAction===a&&!b.disabled&&r.width>=44&&r.height>=44&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===b){const row=rows.find(q=>q.token===b.dataset.actualToken&&q.action===a&&s.displayed?.hud?.commands?.some(z=>z.token===q.token&&z.action===q.action));if(row)return {row,point:[r.x+r.width/2,r.y+r.height/2],priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),type:'command'}}}}return null}""",actions)
  target=None
  visited=set()
  for _ in range(5):
   target=cmd(actions)
   if target:break
   opts=[q for q in ['deck_open','build','deck_next','deck_prev'] if q not in visited]
   nav=cmd(opts)
   if not nav:
    data['button_diagnostic']=page.evaluate("()=>Array.from(document.querySelectorAll('button[data-actual-action]')).map(b=>{const r=b.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {action:b.dataset.actualAction,disabled:b.disabled,hidden:b.hidden,rect:r.toJSON(),hit:p?.closest('button')?.dataset.actualAction??p?.className}})");break
   visited.add(nav['row']['action']);tap(nav);data['deck_pass']=True
   page.wait_for_timeout(250)
  assert target,{'missing_command':actions,'visible_native_commands':status()['native']['commands']}
  data['arm_command']=target
  data['actual_deck_layout']=page.evaluate("""()=>{const b=[...document.querySelectorAll('button[data-actual-action]')].filter(b=>!b.hidden&&!b.disabled&&b.getBoundingClientRect().width>0),rect=e=>e.getBoundingClientRect().toJSON();return {viewport:[innerWidth,innerHeight],buttons:b.map(e=>({action:e.dataset.actualAction,rect:rect(e),hit:e.contains(document.elementFromPoint(e.getBoundingClientRect().x+e.getBoundingClientRect().width/2,e.getBoundingClientRect().y+e.getBoundingClientRect().height/2))}))}}""")
  page.screenshot(path=str(a.out/'actual-native-deck.png'),timeout=20000)
  data['native_deck_text']=page.evaluate("()=>[...document.querySelectorAll('button[data-actual-action]')].filter(e=>!e.disabled&&!e.hidden).map(e=>({action:e.dataset.actualAction,text:e.innerText}))")
  reply=tap(target)
  page.wait_for_function("kind=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.pending===kind&&s.displayed?.hud.pending===kind}",arg=a.kind,timeout=8000)
  data['site_survey']=page.evaluate("()=>{const e=document.querySelector('.vc-r18-site-survey');return e?{text:e.innerText,hidden:e.hidden,dataset:{...e.dataset}}:null}")
  page.screenshot(path=str(a.out/'actual-site-survey.png'),timeout=20000)
  point=pick('build',worker,a.kind)
  before=status();data['before_placement']=before
  if a.kind=='barracks':
   rejected=[]
   for attempt in range(3):
    point['type']='placement-preview';preview=tap(point);v=preview['currentBuildEvidence']['currentPlacementPreview']
    assert v and v['cell']==point['cell'] and v['worker']==worker and v['session']==point['session'] and not v['payment'] and not v['model_mutated'],preview
    if v['legal']:break
    rejected.append(point['cell'])
    if attempt<2:point=pick('build',worker,a.kind,rejected)
   else:raise AssertionError('No legal native preview in three distinct stable home-side candidates')
   # Repeat trusted same-cell tap, then read actual subsequent native commit receipt.
   data['preview_pass']=True;page.screenshot(path=str(a.out/'actual-legal-preview.png'),timeout=20000)
   point['priorRequest']=preview['request_id'];page.touchscreen.tap(*point['point'])
   confirmation=page.wait_for_function("""prior=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>prior&&q.type==='placement-preview'&&q.confirmIntent===true);if(!r)return false;const fresh=s.replies.find(q=>q.request_id===r.request_id&&q.session===s.native.session&&q.accepted&&q.currentBuildEvidence?.currentPlacementPreview?.legal===true);if(!fresh)return false;const a=s.requests.find(q=>q.request_id>r.request_id&&q.type==='tap'&&q.actualPreviewConfirmation?.request_id===r.request_id);const ack=a&&s.replies.find(q=>q.request_id===a.request_id&&q.session===fresh.session&&q.accepted&&q.currentBuildEvidence?.ownVisibleSites?.some(v=>v.kind==='barracks'));return ack?{fresh,ack}:false}""",arg=preview['request_id'],timeout=12000).json_value()
   data['fresh_confirmation_preview']=confirmation['fresh']
   ack=confirmation['ack'];cost_before=confirmation['fresh']['currentBuildEvidence']['bank']
  else:
   ack=tap(point);cost_before=before['native']['bank']
  data['placement_reply']=ack;page.screenshot(path=str(a.out/'actual-paid-site.png'),timeout=20000)
  fresh=ack['currentBuildEvidence'];existing={q['id'] for q in before['native']['sites']}
  sites=[q for q in fresh['ownVisibleSites'] if q['kind']==a.kind and q['id'] not in existing]
  assert len(sites)==1,{'site_receipt':fresh,'existing':sorted(existing)}
  expected=70 if a.kind=='barracks' else 45
  delta=cost_before[1]-fresh['bank'][1]
  data['payment']={'before':cost_before,'after':fresh['bank'],'expected_wood':expected,'observed_wood_delta':delta,'site':sites[0]}
  data['construction_site_pass']=True
  data['exact_debit_pass']=delta==expected
  data['paid_pass']=data['exact_debit_pass']
  site_id=sites[0]['id']
  # A passive bounded observation in the already-running browser; no native inputs,
  # artificial ticks or mutations. Keep receipts even if screenshot/browser teardown fails.
  # R10 actual native tick rate 140 / 95.893s. Current source barracks
  # specification = 19.0s, DT=.1s, after delivery and approach (190 work ticks).
  # This is a budget marker, not a new simulation rule, an ETA, or proof
  # of work accrued. Never alter native speed or inject work.
  work_ticks=190 if a.kind=='barracks' else 120
  paid_tick=ack.get('tick')
  wall_budget=205 if a.kind=='barracks' else 170
  data['construction_observation']={'budget_seconds':wall_budget,'site_id':site_id,'builder_id':worker,'samples':[],
   'budget_basis':{'paid_tick':paid_tick,'reference_r10_ticks_per_wall_second':140/95.893,
    'source_work_ticks_after_approach':work_ticks,'source_team_match_blob':'40a887ad9ab22a8c8d07cb3d4196792787a307f6',
    'first_observed_build_clip_tick_not_exact_work_start':None,'conservative_observation_target_tick':None,
    'no_native_speed_or_rules_mutated':True}}
  observation=data['construction_observation']; observation_start=time.monotonic()
  def checkpoint():
   v=page.evaluate("""({site_id,worker})=>{const s=window.ValleyCrownRenderStatus?.read(),n=s?.native,d=s?.displayed,e=s?.evidence;const sample=z=>z&&{session:z.session,tick:z.tick,sequence:z.sequence,active:z.active,input_allowed:z.input_allowed,lifecycle:z.hud?.lifecycle_state,bank:z.hud?.bank,site:z.sites?.find(q=>q.id===site_id)??null,builder:z.actors?.find(q=>q.id===worker)??null};return {native:sample(n),displayed:sample(d),fatal:s?.fatal,errors:s?.errors,render:e&&{status:e.status,backend:e.actual_backend,sequence:e.sequence,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR24Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R24"))),construction:e.actualNativeConstructionSourceArt??e.actualNativeConstructionProgressArt??null,barracks:e.actualCurrentBarracks??null,stageRows:e.staticRows?.filter?.(r=>r.id==='site:'+site_id||r.id===site_id||r.site_id===site_id)??null},recentEvents:s?.events?.slice(-5)}}""",{'site_id':site_id,'worker':worker})
   v['elapsed_seconds']=round(time.monotonic()-observation_start,3)
   observation['samples'].append(v)
   (a.out/'construction-observation.json').write_text(json.dumps(observation,indent=2,ensure_ascii=False))
   print('CONSTRUCTION',json.dumps({'elapsed_seconds':v['elapsed_seconds'],'tick':(v.get('native') or {}).get('tick'),'site':(v.get('native') or {}).get('site'),'builder':(v.get('native') or {}).get('builder')},ensure_ascii=False),flush=True)
   return v
  try:
   v=checkpoint()
   last_tick=(v.get('native') or {}).get('tick');last_advance=time.monotonic()
   def update_budget_sample(v):
    native=v.get('native') or {};builder=native.get('builder') or {};site=native.get('site') or {}
    b=observation['budget_basis'];tick=native.get('tick')
    # The first sampled build animation is a conservative marker after approach.
    # The contact can have been reached earlier; actual done remains sole proof.
    if work_ticks and tick is not None and builder.get('mode')=='build' and not builder.get('has_cargo') and (builder.get('visual') or {}).get('clip')=='build' and site.get('id')==site_id and not (site.get('construction_art_pose') or {}).get('native_halted'):
     if b['first_observed_build_clip_tick_not_exact_work_start'] is None:
      b['first_observed_build_clip_tick_not_exact_work_start']=tick
      b['conservative_observation_target_tick']=tick+work_ticks
    return native,site
   n,site=update_budget_sample(v)
   while not ((v.get('native') or {}).get('site') or {}).get('done') and not v.get('fatal'):
    remaining=wall_budget-(time.monotonic()-observation_start)
    if remaining<=0:observation['bounded_stop_reason']='wall budget';break
    if time.monotonic()-last_advance>=35:observation['bounded_stop_reason']='native tick unchanged for 35 wall seconds';break
    if (site.get('construction_art_pose') or {}).get('native_halted'):
     observation['bounded_stop_reason']='actual site reported halted';break
    target=observation['budget_basis']['conservative_observation_target_tick']
    if target is not None and (n.get('tick') or 0)>=target+20:
     observation['bounded_stop_reason']='conservative work-tick target plus 20 observed ticks exceeded without native done';break
    try:
     page.wait_for_function("""id=>{const s=ValleyCrownRenderStatus.read(),q=s.native?.sites?.find(x=>x.id===id);return q?.done===true||!!s.fatal}""",arg=site_id,timeout=max(1,int(min(10,remaining)*1000)),polling=1000)
    except TimeoutError:pass
    v=checkpoint();n,site=update_budget_sample(v)
    if n.get('tick')!=last_tick:
     last_tick=n.get('tick');last_advance=time.monotonic()
   native=v.get('native') or {}
   if (native.get('site') or {}).get('done'):
    data['completed']={'site':native['site'],'tick':native['tick'],'bank':native['bank']}
    data['native_completed_pass']=True
    page.wait_for_function('id=>ValleyCrownRenderStatus.read().displayed?.sites?.some(q=>q.id===id&&q.done===true)',arg=site_id,timeout=10000)
    v=checkpoint()
    data['final']=status();data['displayed_completed_pass']=True
    data['completed_render_evidence']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),e=s.evidence;return {tick:s.displayed.tick,camera:s.displayed.view,status:e.status,missing:e.missing,draws:e.draws,staticRows:e.staticRows,barracks:e.actualCurrentBarracks,settlement:e.tevy}}""")
    if a.kind=='barracks':
     e=data['completed_render_evidence'];row=next((r for r in (e.get('barracks') or {}).get('rendered',[]) if r.get('id') in [site_id,'site:'+str(site_id)]),None)
     static=next((r for r in e.get('staticRows',[]) if r.get('id')=='site:'+str(site_id)),None)
     data['completed_same_site_mesh']={'rendered_row':row,'static_row':static,'exact_native_footprint_count':len(native['site']['footprint'])}
     data['completed_mesh_pass']=bool(row and static and static.get('kind')=='actual-r196:barracks' and row.get('actual_full_triangle_sat') is True and row.get('triangles',0)>0 and row.get('actual_current_occupied_cells')==len(native['site']['footprint']) and not e.get('missing'))
    else:
     e=data['completed_render_evidence'];row=next((r for r in (e.get('settlement') or {}).get('rendered',[]) if r.get('id')=='site:'+str(site_id) and r.get('kind')=='housing'),None)
     static=next((r for r in e.get('staticRows',[]) if r.get('id')=='site:'+str(site_id)),None)
     data['completed_same_site_mesh']={'rendered_row':row,'static_row':static,'exact_native_footprint_count':len(native['site']['footprint'])}
     data['completed_mesh_pass']=bool(row and static and row.get('actual_full_triangle_sat') is True and row.get('triangles',0)>0 and row.get('actual_current_occupied_cells')==len(native['site']['footprint']) and not e.get('missing'))
    page.screenshot(path=str(a.out/'actual-completed.png'),timeout=30000)
    data['completed_pass']=bool(data['completed_mesh_pass']);observation['outcome']='native, displayed and same-site mesh completion observed' if data['completed_pass'] else 'native and displayed done, final mesh authority not confirmed'
   else:
    observation['outcome']='native completion not observed within bound'
  except Exception as exc:
   observation['outcome']='observation or displayed completion failed'
   observation['error']=repr(exc)
  finally:
   if not data.get('completed_pass'):
    try:checkpoint()
    except Exception as exc:observation['final_checkpoint_error']=repr(exc)
    try:page.screenshot(path=str(a.out/'actual-construction-last-observed.png'),timeout=20000)
    except Exception as exc:observation['screenshot_error']=repr(exc)
   (a.out/'construction-observation.json').write_text(json.dumps(observation,indent=2,ensure_ascii=False))
  if data.get('completed_pass') and a.kind=='barracks':
   economy=data['economic_progression']={'samples':[]}
   def checkpoint_economy(label):
    v=status()['native']
    q={k:v[k] for k in ['tick','bank','age','selected','facility','status','pending','commands','sites']}
    q['label']=label
    economy['samples'].append(q)
    (a.out/'economic-progress.json').write_text(json.dumps(economy,ensure_ascii=False,indent=2))
    print('ECONOMY',label,q['tick'],q['bank'],q['age'],q['status'],flush=True)
    return q
   def command_find(actions,navs):
    visited=set()
    for _ in range(9):
     target=cmd(actions)
     if target:return target
     signature=tuple(x['action'] for x in status()['native']['commands'])
     nav=cmd([x for x in navs if (x,signature) not in visited])
     if not nav:break
     visited.add((nav['row']['action'],signature));tap(nav);page.wait_for_timeout(250)
    return None
   def age_or_funds(condition,budget=85000):
    return page.wait_for_function(condition,timeout=budget,polling=1000).json_value()
   def click_chosen(q):
    before=checkpoint_economy('before '+q['row']['action'])
    ack=tap(q)
    after=checkpoint_economy('after '+q['row']['action'])
    return {'before':before,'reply':ack,'after':after}
   try:
    checkpoint_economy('barracks done')
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read(),n=s.native;return s.fatal||n.hud.bank.every((v,i)=>v>=[80,60,30][i])}")
    # R21 actual completion leaves the builder selected. Explicitly use a
    # physical trusted touch on own visible main keep, clear selection, then
    # require the exact native acknowledgement before any paid action.
    badge=page.evaluate("""()=>{const e=document.querySelector('.vc-native-keep-aid'),s=ValleyCrownRenderStatus.read();if(!e||e.hidden||e.disabled)return null;const r=e.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2];if(r.width<44||r.height<44||!e.contains(document.elementFromPoint(...point)))return null;return {point,id:s.native.seat,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),type:'tap',badge:true}}""")
    keep=badge or pick('keep')
    economy['keep_touch_target']=keep
    economy['keep_selection']=tap(keep)
    page.wait_for_function("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;return n.hud.status==='已選主城。'&&n.hud.selected.length===0&&n.hud.facility===-1&&d.hud.selected.length===0&&d.hud.facility===-1}""",timeout=12000)
    economy['keep_selection_pass']=True
    checkpoint_economy('own main keep selected')
    target=command_find(['grand_age'],['deck_open','economy','deck_next','deck_prev','grand_keep'])
    assert target,{'missing_age_command':checkpoint_economy('age command missing')}
    economy['age_command']=click_chosen(target)
    assert economy['age_command']['reply']['accepted']
    page.screenshot(path=str(a.out/'actual-age-research.png'),timeout=20000)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read();return s.fatal||(s.native?.hud.age===2&&s.displayed?.hud.age===2)}",150000)
    age=checkpoint_economy('Age II observed');economy['age_pass']=age['age']==2
    assert economy['age_pass']
    page.screenshot(path=str(a.out/'actual-age-ii.png'),timeout=20000)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read(),n=s.native;return s.fatal||n.hud.bank[1]>=90&&n.hud.bank[2]>=25}",70000)
    market_worker=pick('worker',kind='market');tap(market_worker);mw=market_worker['id']
    target=command_find(['grand_market_build'],['deck_open','economy','deck_next','deck_prev','build'])
    assert target,{'missing_market_command':checkpoint_economy('market command missing')}
    economy['market_arm']=click_chosen(target)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.pending==='market'&&s.displayed?.hud.pending==='market'}",10000)
    point=pick('build',mw,'market')
    before=checkpoint_economy('market placement candidate')
    ack=tap(point)
    market=next((q for q in ack.get('currentBuildEvidence',{}).get('ownVisibleSites',[]) if q['kind']=='market'),None)
    economy['market_placement']={'before':before,'reply':ack,'site':market}
    assert market,{'native_market_site_not_observed':ack}
    mid=market['id'];page.screenshot(path=str(a.out/'actual-paid-market.png'),timeout=20000)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read();return s.fatal||(s.native?.sites?.some(q=>q.kind==='market'&&q.owner===s.native.seat&&q.done)&&s.displayed?.sites?.some(q=>q.kind==='market'&&q.owner===s.native.seat&&q.done))}",180000)
    q=checkpoint_economy('market completed')
    economy['market_complete_pass']=any(v['id']==mid and v['done'] for v in q['sites'])
    assert economy['market_complete_pass']
    economy['market_render_evidence']=page.evaluate("""id=>{const s=ValleyCrownRenderStatus.read(),e=s.evidence;return {tick:s.displayed.tick,missing:e.missing,tevy:e.tevy?.rendered?.filter(q=>q.id==='site:'+id||q.id===id),staticRows:e.staticRows?.filter(q=>q.id==='site:'+id||q.id===id)}}""",mid)
    page.screenshot(path=str(a.out/'actual-completed-market.png'),timeout=20000)
    # Completed native facility footprint, unobscured trusted screen tap.
    facility=page.wait_for_function("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.sites?.find(q=>q.id===id&&q.done&&q.owner===s.seat);if(!a||!n?.input_allowed||!c||!n.sites.some(z=>z.id===id&&z.done)||st.evidence?.missing?.length)return false;const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};const actors=s.actors.map(q=>project([q.world[0],q.world[1]+.52,q.world[2]]));const raw=a.footprint.map(cell=>({cell,point:project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]),dist:Math.hypot(cell[0]-a.cell[0],cell[1]-a.cell[1])})),points=raw.filter(q=>hit(q.point)&&actors.every(a=>Math.hypot(a[0]-q.point[0],a[1]-q.point[1])>15)).sort((a,b)=>a.dist-b.dist);return points.length?{id,point:points[0].point,cell:points[0].cell,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:s.tick}:false}""",arg=mid,timeout=12000).json_value()
    economy['market_select']=tap(facility)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.facility>=0&&s.displayed?.hud.facility===s.native.hud.facility}",10000)
    source=command_find(['grand_market_source0'],['deck_open','economy','deck_next','deck_prev'])
    assert source,{'source_unavailable':checkpoint_economy('source unavailable')}
    economy['source_select']=click_chosen(source)
    quote=command_find(['grand_market_trade1'],['deck_next','deck_prev'])
    assert quote,{'quote_missing':checkpoint_economy('quote missing')}
    economy['quote']=quote
    economy['trade']=click_chosen(quote)
    page.screenshot(path=str(a.out/'actual-market-transaction.png'),timeout=20000)
    age_or_funds("()=>{const s=ValleyCrownRenderStatus.read();return s.fatal||s.native?.hud.status?.includes('交易完成')}",80000)
    q=checkpoint_economy('native trade settlement')
    economy['trade_complete_pass']='交易完成' in q['status']
   except Exception as e:
    economy['hold']=repr(e);print('ECONOMY HOLD',repr(e),flush=True)
    try:checkpoint_economy('last actual')
    except Exception:pass
   finally:
    (a.out/'economic-progress.json').write_text(json.dumps(economy,ensure_ascii=False,indent=2))
  data['barracks_core_pass']=bool(data.get('opening_pass') and data.get('selection_pass') and data.get('paid_pass') and data.get('completed_pass'))
  data['pass']=bool(data['barracks_core_pass'] and data.get('economic_progression',{}).get('age_pass'))
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:
   data['diagnostic']=page.evaluate("()=>{const s=window.ValleyCrownRenderStatus?.read();return {started:s?.started,fatal:s?.fatal,errors:s?.errors,events:s?.events.slice(-8),requests:s?.requests.slice(-8),replies:s?.replies.slice(-8),hud:s?.native?.hud&&{pending:s.native.hud.pending,selected:s.native.hud.selected,bank:s.native.hud.bank,commands:s.native.hud.commands},buttons:[...document.querySelectorAll('button[data-actual-action]')].map(b=>{const r=b.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {action:b.dataset.actualAction,disabled:b.disabled,rect:r.toJSON(),hit:p?.closest('button')?.dataset.actualAction??String(p?.className)}})}}");page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
if not data.get('pass'):raise SystemExit(1)
