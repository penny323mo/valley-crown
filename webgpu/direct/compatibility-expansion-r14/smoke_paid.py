#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r14.html');p.add_argument('--kind',choices=['housing','barracks'],default='housing');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualStartupStages:s.actualStartupStages,events:s.events.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  stamps={e['kind']:e['ms'] for e in result['events'] if 'ms' in e}
  if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
   t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
   data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
  print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput}}""")
  page.screenshot(path=str(a.out/'actual-opening.png'),timeout=30000)
  data['opening_pass']=True
  def status():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed;return {native:{tick:n.tick,sequence:n.sequence,bank:n.hud.bank,selected:n.hud.selected,facility:n.hud.facility,status:n.hud.status,pending:n.hud.pending,commands:n.hud.commands,sites:n.sites.filter(q=>q.owner===n.seat),actors:n.actors.filter(q=>q.seat===n.seat)},shown:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected},request:s.latestRequest,passive:s.passive.slice(-2),replies:s.replies.slice(-12),errors:s.errors}}""")
  # Positions are read only from *actual displayed* native snapshot.
  # No synthetic model state or direct bridge calls.
  def pick(typ,worker=None,kind=None,exclude=None):
   return page.wait_for_function("""async ({typ,worker,kind,exclude})=>{
    const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');
    if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2')return false;
    const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const hit=pt=>{const [px,py]=pt,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
    const rows=s.actors.map(q=>({...q,point:project([q.world[0],q.world[1]+.52,q.world[2]])})),near=(pt,skip)=>Math.min(...rows.filter(q=>q.id!==skip).map(q=>Math.hypot(q.point[0]-pt[0],q.point[1]-pt[1])));
    const common={tick:s.tick,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session};
    const advice=await import('./runtime/current-placement-advice-r10.mjs');
    if(typ==='worker'){
      const lead=advice.priorHomeLead(s),dist=q=>lead?Math.hypot(q.cell[0]-lead[0],q.cell[1]-lead[1]):0;
      const cand=rows.filter(q=>q.kind==='worker'&&q.seat===s.seat&&q.visual?.clip!=='Walk'&&['idle','gather'].includes(q.mode)&&hit(q.point)&&n.actors.some(a=>a.id===q.id&&a.visual?.clip!=='Walk'&&a.world.every((v,i)=>Math.abs(v-q.world[i])<.02))).map(q=>({...q,spacing:near(q.point,q.id)})).filter(q=>q.spacing>15).sort((a,b)=>(lead?dist(a)-dist(b):0)||(b.mode==='idle')-(a.mode==='idle')||((b.id===5)-(a.id===5))||((b.id===4)-(a.id===4))||b.spacing-a.spacing);
      return cand.length?{...common,id:cand[0].id,point:cand[0].point,mode:cand[0].mode,clip:cand[0].visual?.clip,world:cand[0].world}:false;
    }
    if(!n.hud.selected.includes(worker)||!s.hud.selected.includes(worker))return false;
    const row=rows.find(q=>q.id===worker);
    if(!row)return false;
    if(typ==='resource'){
      const stocks=s.stocks.filter(q=>q.left>0).map(q=>({...q,point:project(q.world)})).filter(q=>hit(q.point)&&near(q.point)>18).sort((a,b)=>Math.hypot(a.world[0]-row.world[0],a.world[2]-row.world[2])-Math.hypot(b.world[0]-row.world[0],b.world[2]-row.world[2]));
      return stocks.length?{...common,id:stocks[0].id,kind:stocks[0].kind,cell:stocks[0].cell,point:stocks[0].point}:false;
    }
    if(typ==='build'){
      const ranked=advice.rankHomeCandidates(s,n,{kind,excluded:exclude??[],pointOf:c=>project([c[0]*t.cell_m,0,c[1]*t.cell_m]),hit,near});
      return ranked.length?{...common,...ranked[0],from:row.world,rankedPreviewCandidates:ranked.map(({cell,basis,score,rankEvidence})=>({cell,basis,score,rankEvidence}))}:false;
    }
    const taken=[...s.actors,...s.stocks,...s.keeps,...s.sites,...s.flags].flatMap(q=>[q.cell,...(q.footprint??[]),...(q.cells??[])]).filter(a=>Array.isArray(a)&&a.length===2);
    const rad=typ==='ground'?0:kind==='housing'?1:2;
    for(let dist=4;dist<=14;dist++)for(const [dx,dz] of [[dist,0],[0,dist],[-dist,0],[0,-dist],[dist,dist],[-dist,dist],[dist,-dist],[-dist,-dist]]){
      const cell=[row.cell[0]+dx,row.cell[1]+dz];
      if(exclude?.some(q=>String(q)===String(cell)))continue;
      const pts=[];for(let y=-rad;y<=rad;y++)for(let x=-rad;x<=rad;x++)if(rad!==2||Math.abs(x)+Math.abs(y)<=3)pts.push([cell[0]+x,cell[1]+y]);
      if(pts.some(q=>{const i=(q[1]+t.radius)*t.width+q[0]+t.radius;return !t.current[i]||!t.explored[i]||![1,2,3].includes(t.known[i])||taken.some(a=>Math.hypot(a[0]-q[0],a[1]-q[1])<2)}))continue;
      const point=project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]);if(!hit(point)||near(point)<18)continue;
      return {...common,cell,point,from:row.world};
    }return false;
   }""",arg={"typ":typ,"worker":worker,"kind":kind,"exclude":exclude or []},timeout=15000).json_value()
  def wait_reply(prior,typ='tap'):
   return page.wait_for_function("""({prior,typ})=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>prior&&q.type===typ);if(!r)return false;return s.replies.find(q=>q.request_id===r.request_id&&q.session===s.native.session)||false}""",arg={"prior":prior,"typ":typ},timeout=12000).json_value()
  def tap(p):
   page.touchscreen.tap(*p['point'])
   q=wait_reply(p['priorRequest'],p.get('type','tap'))
   data['steps'].append({'target':p,'reply':q,'observed':status()});print('TOUCH',p.get('row',{}).get('action',p.get('cell',p.get('id'))),q.get('accepted'),flush=True)
   assert q['accepted'],q
   return q
  chosen=pick('worker');data['worker_stationary_aim']=chosen;start=tap(chosen)
  worker=chosen['id'];assert worker in start['selected'],start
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
  reply=tap(target)
  page.wait_for_function("kind=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.pending===kind&&s.displayed?.hud.pending===kind}",arg=a.kind,timeout=8000)
  before=status();data['before_placement']=before
  point=pick('build',worker,a.kind)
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
  data['placement_reply']=ack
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
   v=page.evaluate("""({site_id,worker})=>{const s=window.ValleyCrownRenderStatus?.read(),n=s?.native,d=s?.displayed,e=s?.evidence;const sample=z=>z&&{session:z.session,tick:z.tick,sequence:z.sequence,active:z.active,input_allowed:z.input_allowed,lifecycle:z.hud?.lifecycle_state,bank:z.hud?.bank,site:z.sites?.find(q=>q.id===site_id)??null,builder:z.actors?.find(q=>q.id===worker)??null};return {native:sample(n),displayed:sample(d),fatal:s?.fatal,errors:s?.errors,render:e&&{status:e.status,backend:e.actual_backend,sequence:e.sequence,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,construction:e.actualNativeConstructionSourceArt??e.actualNativeConstructionProgressArt??null,barracks:e.actualCurrentBarracks??null,stageRows:e.staticRows?.filter?.(r=>r.id==='site:'+site_id||r.id===site_id||r.site_id===site_id)??null},recentEvents:s?.events?.slice(-5)}}""",{'site_id':site_id,'worker':worker})
   v['motion_observation']=page.evaluate("""()=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,e=st.evidence;const rows=e?.actors??[];return {tick:s?.tick,sequence:s?.sequence,actualExtraFrames:e?.actualR14Throughput?.actualAdditionalRenderFrames??e?.actualR13Throughput?.actualAdditionalRenderFrames??e?.actualR11Throughput?.actualAdditionalRenderFrames??null,walking:(s?.actors??[]).filter(a=>a.seat===s.seat&&a.visual?.clip==='Walk').slice(0,4).map(a=>{const r=rows.find(q=>q.id===a.id);return {id:a.id,world:a.world,nativePhase:a.visual?.phase,renderedPhase:r?.pose?.phase,motion:r?.pose?.actualR14NativeMotion??r?.pose?.actualR13NativeMotion??r?.pose?.actualR12NativeMotion??null}})}}""")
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
  # Continue this same real, paid 4P match, distinguishing UI, native payment,
  # actual spawn, displayed source model, and movement. No synthetic state.
  if data.get('completed_pass') and a.kind=='barracks':
   tr=data['production_observation']={'site_id':site_id,'samples':[]}
   def prod_state():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence;return {native:{tick:n.tick,sequence:n.sequence,session:n.session,seat:n.seat,facility:n.hud.facility,selected:n.hud.selected,bank:n.hud.bank,status:n.hud.status,view:n.view,commands:n.hud.commands,actors:n.actors.filter(a=>a.seat===n.seat)},displayed:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected,view:d.view,actors:d.actors.filter(a=>a.seat===d.seat)},requests:s.requests.slice(-15),replies:s.replies.slice(-15),render:{missing:e.missing,sequence:e.sequence,actors:e.actors?.map(a=>({id:a.id,kind:a.kind,position:a.position,pose:a.pose&&{name:a.pose.name,phase:a.pose.phase,actual_native_snapshot_sample:a.pose.actual_native_snapshot_sample,actualR12NativeMotion:a.pose.actualR12NativeMotion,actualR13NativeMotion:a.pose.actualR13NativeMotion,actualR14NativeMotion:a.pose.actualR14NativeMotion}}))},fatal:s.fatal}}""")
   def prior_of(q):return max([0]+[x.get('request_id',0) for x in q['requests']+q['replies']])
   def persist():
    (a.out/'production-observation.json').write_text(json.dumps(tr,ensure_ascii=False,indent=2))
   # Query effective visibility as well as aria-expanded. A tap may be
   # delivered even if the input API throws; never blindly toggle again.
   def drawer_state():
    return page.evaluate("""()=>{const t=document.querySelector('.vc-economy-toggle'),p=document.querySelector('.vc-economy-ledger');const rect=p?.getBoundingClientRect(),css=p&&getComputedStyle(p);return {togglePresent:!!t,panelPresent:!!p,expanded:t?.getAttribute('aria-expanded'),hidden:p?.hidden,visible:!!p&&!p.hidden&&css.display!=='none'&&css.visibility!=='hidden'&&rect.width>0&&rect.height>0,panelRect:rect?.toJSON()}} """)
   def tapped_css(selector,post=None,deadline=12):
    q=page.evaluate("""sel=>{const e=document.querySelector(sel);if(!e||e.disabled)return {ok:false,reason:'missing or disabled'};const r=e.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...point);return {point,ok:r.width>0&&r.height>0&&(hit===e||e.contains(hit)),rect:r.toJSON(),hit:hit?.tagName+' '+hit?.className}} """,selector)
    record={'selector':selector,'before':drawer_state(),'target':q}
    tr.setdefault('trusted_dom_taps',[]).append(record)
    if not q.get('ok'):
     record['after']=drawer_state();persist();return False
    try:page.touchscreen.tap(*q['point'])
    except Exception as err:record['input_error']=repr(err)
    # Read the postcondition, even after input error. No additional tap.
    until=time.monotonic()+deadline
    while True:
     record['after']=drawer_state()
     if not post or post(record['after']):record['condition_pass']=True;break
     if time.monotonic()>=until:record['condition_pass']=False;break
     page.wait_for_timeout(250)
    persist();return record.get('condition_pass',False)
   def closed():
    d=drawer_state()
    return d['panelPresent'] and d['togglePresent'] and d['expanded']=='false' and not d['visible']
   def close_drawer_once():
    d=drawer_state();tr.setdefault('drawer_checks',[]).append(d)
    if closed():return True
    if d['visible']:
     tapped_css('.vc-econ-close',lambda x:x['expanded']=='false' and not x['visible'])
    d=drawer_state();tr.setdefault('drawer_checks',[]).append(d);persist()
    return closed()
   def filter_state(key):
    return page.evaluate("""key=>{const b=document.querySelector('[data-production-filter="'+key+'"]');return b?.getAttribute('aria-pressed')==='true'}""",key)
   def ledger_check():
    try:
     if not drawer_state()['visible']:
      assert tapped_css('.vc-economy-toggle',lambda d:d['expanded']=='true' and d['visible']),drawer_state()
     def set_filter(key):
      if filter_state(key):return
      assert tapped_css('button[data-production-filter="'+key+'"]',lambda _:filter_state(key)),key
     set_filter('military')
     sel=f'.vc-production-row-r11[data-native-site-id="{site_id}"]'
     row=page.locator(sel);row.wait_for(state='visible',timeout=8000)
     tr['military_row']={'text':row.inner_text(),'complete':row.get_attribute('data-complete')}
     assert tr['military_row']['complete']=='true',tr['military_row']
     set_filter('construction');tr['construction_excludes_completed']=row.count()==0
     assert tr['construction_excludes_completed']
     set_filter('military');row.wait_for(state='visible',timeout=8000)
     page.screenshot(path=str(a.out/'actual-production-ledger.png'),timeout=20000)
     before_loc=prod_state()
     # Locate needs a valid camera request, not absence of native calls.
     # If its row isn't already hit-testable, don't force-scroll/click.
     loc=row.locator('.vc-economy-focus')
     if loc.count()==1 and loc.is_enabled():
      tapped_css(sel+' .vc-economy-focus',lambda d:d['expanded']=='false' and not d['visible'])
      camera_reply=wait_reply(prior_of(before_loc),'camera')
      after_loc=prod_state()
      tr['locate']={'before':{k:before_loc['native'][k] for k in ['tick','view','facility','selected','bank']},'reply':camera_reply,'after':{k:after_loc['native'][k] for k in ['tick','view','facility','selected','bank']},'new_requests':[r for r in after_loc['requests'] if r.get('request_id',0)>prior_of(before_loc)]}
      tr['locate_camera_only_pass']=bool(camera_reply.get('accepted') and before_loc['native']['facility']==after_loc['native']['facility'] and before_loc['native']['selected']==after_loc['native']['selected'] and tr['locate']['new_requests'] and all(q['type']=='camera' for q in tr['locate']['new_requests']))
      tr['camera_moved']=before_loc['native']['view']['focus']!=after_loc['native']['view']['focus'];tr['locate_already_focused']=tr['locate_camera_only_pass'] and not tr['camera_moved']
     else:tr['locate_skipped']='facility row already selected or not enabled'
    except Exception as err:tr['ledger_error']=repr(err)
    finally:
     try:tr['ledger_closed_after']=close_drawer_once()
     except Exception as err:tr['ledger_close_error']=repr(err)
     persist()
   # Choose center-ground inside the exact native footprint, with sufficient
   # separation from the rendered actors and no native/DOM HUD overlap.
   try:
    assert close_drawer_once(),{'drawer_not_closed':drawer_state()}
    facility=page.wait_for_function("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.sites?.find(q=>q.id===id&&q.done&&q.owner===s.seat);if(!a||!n?.input_allowed||!c||!n.sites.some(z=>z.id===id&&z.done)||st.evidence?.missing?.length)return false;const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};const actors=s.actors.map(q=>project([q.world[0],q.world[1]+.52,q.world[2]]));const raw=a.footprint.map(cell=>({cell,point:project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]),dist:Math.hypot(cell[0]-a.cell[0],cell[1]-a.cell[1])})),points=raw.filter(q=>hit(q.point)&&actors.every(a=>Math.hypot(a[0]-q.point[0],a[1]-q.point[1])>15)).sort((a,b)=>a.dist-b.dist);return points.length?{id,point:points[0].point,cell:points[0].cell,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:s.tick}:false}""",arg=site_id,timeout=12000).json_value()
    tr['facility_touch']=facility;tr['facility_reply']=tap(facility)
    page.wait_for_function("""id=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.facility===id&&s.displayed?.hud.facility===id&&s.native.hud.selected.length===0&&s.displayed.sites.some(q=>q.id===id&&q.selected===true)}""",arg=site_id,timeout=10000)
    tr['facility_selected_pass']=True
    hint=page.locator(f'.vc-production-handoff-r11[data-production-site-id="{site_id}"]')
    try:
     hint.wait_for(state='visible',timeout=3000);tr['contextual_hint']={'text':hint.inner_text(),'action':hint.get_attribute('data-production-action')}
    except Exception as exc:tr['hint_error']=repr(exc)
    train=None;nav_seen=set()
    for _ in range(5):
     train=cmd(['spear'])
     if train:break
     nav=cmd([x for x in ['deck_open','train','deck_next','deck_prev'] if x not in nav_seen])
     if not nav:break
     nav_seen.add(nav['row']['action']);tap(nav)
     page.wait_for_timeout(200)
    assert train and train['row']['method']=='command',{'missing_native_train':True,'commands':prod_state()['native']['commands']}
    before=prod_state();row=train['row'];cost=row.get('display_cost')
    expected=[30,20,0] # pinned Timber native source, separately tagged if display_cost absent.
    if cost is not None:assert cost==expected,{'unexpected_current_display_cost':cost}
    assert all(x>=y for x,y in zip(before['native']['bank'],expected)),{'not_naturally_affordable':before['native']['bank']}
    tr['training_command']=train;tr['training_before']=before['native'];tr['known_native_source_cost']=expected;tr['actual_display_cost']=cost
    button=page.locator('button[data-actual-action="spear"][data-actual-token="'+row['token']+'"]')
    if button.count()==1:
     tr['actual_training_button']={'text':button.inner_text(),'role':button.get_attribute('data-production-role'),'funding':button.get_attribute('data-production-funding')}
    page.screenshot(path=str(a.out/'actual-facility-production.png'),timeout=20000)
    # Capture directly adjacent receipt to compare spend; passive concurrent deposits
    # are possible; don't overclaim exact debit if the observations disagree.
    fresh=cmd(['spear']);assert fresh and fresh['row']['method']=='command',{'training_control_changed':True}
    train=fresh;before=prod_state();assert before['native']['facility']==site_id and all(x>=y for x,y in zip(before['native']['bank'],expected))
    tr['training_command']=train;tr['training_before']=before['native'];tr['actual_display_cost']=train['row'].get('display_cost')
    ids={q['id'] for q in before['native']['actors']}
    ack=tap(train);tr['training_reply']=ack
    after=prod_state()
    bank=(ack.get('currentBuildEvidence') or {}).get('bank')
    tr['training_after']={k:after['native'][k] for k in ['tick','sequence','bank','status','facility']}
    tr['paid_delta']=[x-y for x,y in zip(before['native']['bank'],bank)] if bank else None
    tr['exact_training_debit_pass']=bool(tr['paid_delta']==expected)
    tr['routed_train_pass']=bool(ack.get('accepted') and after['native']['facility']==site_id)
    native_status=after['native']['status'];fresh_status=native_status!=before['native']['status']
    exact_status=native_status in ('已排入所選兵營訓練。','已排入訓練。')
    same_tick=ack.get('tick')==before['native']['tick']
    tr['native_queue_confirmed']=bool(tr['routed_train_pass'] and exact_status and (fresh_status or (same_tick and tr['exact_training_debit_pass'])))
    tr['accepted_train_pass']=tr['native_queue_confirmed']  # routed input alone is not success
    tr['training_fresh_status']=fresh_status;tr['training_same_tick_receipt']=same_tick
    tr['queue_field_available']=False
    receipt=page.locator('.vc-command-receipt-r8')
    if receipt.count()==1:tr['actual_training_ui_receipt']={'text':receipt.inner_text(),'tone':receipt.get_attribute('data-tone')}
    page.screenshot(path=str(a.out/'actual-training-command.png'),timeout=20000)
    persist();print('TRAIN',tr['accepted_train_pass'],tr['paid_delta'],tr['training_after']['status'],flush=True)
    if tr['accepted_train_pass']:
     start=time.monotonic()
     while time.monotonic()-start<70:
      v=prod_state();new=[q for q in v['native']['actors'] if q['kind']=='spear' and q['id'] not in ids]
      tr['samples'].append({'elapsed':round(time.monotonic()-start,2),'tick':v['native']['tick'],'bank':v['native']['bank'],'new_native':new,'new_displayed':[q for q in v['displayed']['actors'] if q['kind']=='spear' and q['id'] not in ids],'rendered':[q for q in v['render']['actors'] or [] if q['kind']=='spear' and q['id'] not in ids],'missing':v['render']['missing']})
      persist()
      if len(new)==1:
       born=new[0]['id'];sample=tr['samples'][-1]
       if any(q['id']==born for q in sample['new_displayed']) and any(q['id']==born for q in sample['rendered']) and not sample['missing']:
        tr['actual_spawn_pass']=True;tr['spawn_id']=born;tr['spawn_tick']=v['native']['tick'];page.screenshot(path=str(a.out/'actual-trained-spear.png'),timeout=20000);break
      if v['fatal']:break
      page.wait_for_timeout(4000)
     print('SPAWN',tr.get('actual_spawn_pass'),tr.get('spawn_id'),flush=True)
     # Actual trusted move of the freshly trained actor. Two independent native
     # source samples suffice to verify motion; no extrapolated video frames.
     if tr.get('actual_spawn_pass'):
      try:
       born=tr['spawn_id']
       aim=page.wait_for_function("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.actors?.find(q=>q.id===id&&q.seat===s.seat);if(!a||!n?.input_allowed||!c)return false;const v=s.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const point=project([a.world[0],a.world[1]+.52,a.world[2]]),at=[x+(point[0]-r.left)*w/r.width,y+(point[1]-r.top)*h/r.height];if(document.elementFromPoint(...point)!==c||[...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h))return false;return {id,point,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:s.tick}}""",arg=born,timeout=8000).json_value()
       selected=tap(aim);assert born in selected.get('selected',[]),selected
       page.wait_for_function('id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)',arg=born,timeout=6000)
       target=pick('ground',born);move=tap(target);tr['motion_order']={'aim':aim,'target':target,'reply':move}
       samples=[]
       for i in range(4):
        v=prod_state();actor=next((q for q in v['native']['actors'] if q['id']==born),None);render=next((q for q in v['render']['actors'] or [] if q['id']==born),None)
        samples.append({'tick':v['native']['tick'],'native':actor,'render':render})
        if actor and actor.get('visual',{}).get('clip')=='Walk' and i in (1,2):page.screenshot(path=str(a.out/f'actual-trained-move-{i}.png'),timeout=15000)
        page.wait_for_timeout(1400)
       tr['motion_samples']=samples
       tr['actual_motion_pass']=any(a.get('native',{}).get('world')!=b.get('native',{}).get('world') and a.get('render',{}).get('pose',{}).get('name')=='Walk' and b.get('render',{}).get('pose',{}).get('name')=='Walk' for a,b in zip(samples,samples[1:]) if a.get('native') and b.get('native') and a.get('render') and b.get('render'))
      except Exception as exc:tr['motion_error']=repr(exc)
      finally:persist()
   except Exception as exc:
    tr['training_error']=repr(exc)
    try:
     tr['facility_hit_diagnostic']=page.evaluate("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.sites?.find(q=>q.id===id&&q.done&&q.owner===s.seat);if(!a||!n?.input_allowed||!c||!n.sites.some(z=>z.id===id&&z.done)||st.evidence?.missing?.length)return {site:!!a,nativeInput:n?.input_allowed,canvas:!!c,nativeSite:n?.sites?.some(z=>z.id===id&&z.done),missing:st.evidence?.missing};const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const actors=s.actors.map(q=>project([q.world[0],q.world[1]+.52,q.world[2]]));const rows=a.footprint.map(cell=>{const point=project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]),[px,py]=point,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height],e=document.elementFromPoint(px,py),nativeExcluded=[...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h),actorOverlap=actors.some(z=>Math.hypot(z[0]-px,z[1]-py)<=15);return {cell,point,domCanvas:e===c,domTag:e?.tagName,domClass:String(e?.className??''),nativeExcluded,actorOverlap}});return {count:rows.length,domReject:rows.filter(q=>!q.domCanvas).length,nativeReject:rows.filter(q=>q.nativeExcluded).length,actorReject:rows.filter(q=>q.actorOverlap).length,legal:rows.filter(q=>q.domCanvas&&!q.nativeExcluded&&!q.actorOverlap).length,rows}}""",arg=site_id)
     tr['drawer_at_error']=drawer_state()
    except Exception as err:tr['hit_diagnostic_error']=repr(err)
    try:tr['last_actual_state']=prod_state();page.screenshot(path=str(a.out/'actual-production-last.png'),timeout=20000)
    except Exception as err:tr['last_screenshot_error']=repr(err)
   finally:persist()
   # Optional ledger behavior after actual native production; never obstruct the priority.
   if tr.get('actual_spawn_pass'):ledger_check()
   # One optional actual atlas read: no new scenario and no gameplay command.
   try:
    if close_drawer_once() and not prod_state()['fatal']:
     q=page.evaluate("()=>{const b=document.querySelector('.vc-atlas-launch');if(!b||b.disabled)return null;const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2],h=document.elementFromPoint(...p);return r.width>=44&&r.height>=44&&(h===b||b.contains(h))?p:null}")
     if q:
      page.touchscreen.tap(*q)
      card=page.locator('.vc-strategic-atlas')
      card.wait_for(state='visible',timeout=4000)
      tr['actual_supply_atlas']={'text':card.inner_text(),'mode':page.locator('.vc-supply-mode-r13 button[aria-pressed="true"]').inner_text()}
      page.screenshot(path=str(a.out/'actual-supply-atlas.png'),timeout=15000)
   except Exception as exc:tr['atlas_error']=repr(exc)
   finally:persist()
  if a.kind=='housing':
   data['atlas_observation']={}
   atlas=data['atlas_observation']
   try:
    # Optional actual deck close, preserving native presentation-control token.
    close=cmd(['deck_close'])
    if close:
     atlas['native_deck_close_reply']=tap(close)
     page.wait_for_function("()=>!Array.from(document.querySelectorAll('button[data-actual-action=deck_close]')).some(b=>!b.hidden&&!b.disabled&&b.getBoundingClientRect().width>0)",timeout=6000)
    def trusted_css(selector):
     q=page.evaluate("""sel=>{const b=document.querySelector(sel);if(!b||b.disabled)return null;const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2],h=document.elementFromPoint(...p);return r.width>=44&&r.height>=44&&(h===b||b.contains(h))?p:null}""",selector)
     assert q,{'not_hit_testable':selector}
     page.touchscreen.tap(*q)
    trusted_css('.vc-atlas-launch')
    page.wait_for_function("()=>{const p=document.querySelector('.vc-strategic-atlas');return p&&!p.hidden&&p.getBoundingClientRect().height>0}",timeout=8000)
    def atlas_state():
     return page.evaluate("""()=>{const st=ValleyCrownRenderStatus.read(),s=st.native,box=sel=>{const e=document.querySelector(sel);if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,w:r.width,h:r.height,scrollHeight:e.scrollHeight,clientHeight:e.clientHeight,objectFit:getComputedStyle(e).objectFit,intrinsicWidth:e instanceof HTMLCanvasElement?e.width:null,intrinsicHeight:e instanceof HTMLCanvasElement?e.height:null}},mode=document.querySelector('.vc-supply-mode-r13 button[aria-pressed=true],.vc-supply-mode-r14 button[aria-pressed=true]');return {tick:s.tick,bank:s.hud.bank,selected:s.hud.selected,facility:s.hud.facility,view:s.view,viewport:[innerWidth,innerHeight],card:box('.vc-atlas-card'),map:box('.vc-atlas-map'),mapstage:box('.vc-atlas-mapstage-r14'),legend:box('.vc-atlas-legend-r14'),footer:box('.vc-atlas-foot'),sidebar:box('.vc-atlas-sidebar'),mode:mode?.textContent,text:document.querySelector('.vc-strategic-atlas')?.innerText}}""")
    first=atlas_state();atlas['home']=first
    vp=first['viewport']
    atlas['bounds_pass']=all(q and q['x']>=0 and q['y']>=0 and q['right']<=vp[0]+1 and q['bottom']<=vp[1]+1 for q in [first['card'],first['map'],first['mapstage'],first['legend'],first['footer']])
    c=first['map'];stage=first['mapstage'];edge=min(c['w'],c['h']) if c else 0
    atlas['map_content_square']={'side':edge,'left':c['x']+(c['w']-edge)/2,'top':c['y']+(c['h']-edge)/2} if c else None
    rect=atlas['map_content_square'];atlas['map_square_pass']=bool(c and stage and c['objectFit']=='contain' and c['intrinsicWidth']==c['intrinsicHeight']==256 and edge>=100 and rect['left']>=stage['x']-1 and rect['top']>=stage['y']-1 and rect['left']+edge<=stage['right']+1 and rect['top']+edge<=stage['bottom']+1)
    page.screenshot(path=str(a.out/'actual-supply-atlas.png'),timeout=15000)
    trusted_css('.vc-supply-mode-r13 button:nth-child(2),.vc-supply-mode-r14 button:nth-child(2)')
    page.wait_for_function("()=>{const p=document.querySelector('.vc-supply-mode-r13 button:nth-child(2),.vc-supply-mode-r14 button:nth-child(2)');return p?.getAttribute('aria-pressed')==='true'}",timeout=6000)
    atlas['camera']=atlas_state();atlas['mode_switch_pass']=atlas['camera']['mode']!=first['mode'] and atlas['camera']['selected']==first['selected'] and atlas['camera']['facility']==first['facility'] and atlas['camera']['view']==first['view']
    page.screenshot(path=str(a.out/'actual-supply-camera-mode.png'),timeout=15000)
    trusted_css('.vc-atlas-close')
    page.wait_for_function("()=>document.querySelector('.vc-strategic-atlas')?.hidden===true",timeout=6000)
    atlas['close_pass']=True
   except Exception as exc:
    atlas['error']=repr(exc)
    try:page.screenshot(path=str(a.out/'actual-atlas-last.png'),timeout=15000)
    except Exception:pass
  if not data.get('completed_pass'):data['failure']=observation.get('outcome','Completion not observed')
  data['pass']=bool(data.get('construction_site_pass') and data.get('exact_debit_pass') and data.get('completed_pass'))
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
