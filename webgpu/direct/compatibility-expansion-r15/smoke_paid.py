#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS qualification: trusted touch, read-only native receipts. No injected inputs or live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r15.html');p.add_argument('--kind',choices=['housing','barracks'],default='housing');p.add_argument('--resource',action='store_true');p.add_argument('--loopback',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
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
profile=tempfile.TemporaryDirectory(prefix='vc-r15-actual-profile-')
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
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput}}""")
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
  data['movement']={}
  move=data['movement']
  try:
   chosen=pick('worker');move['stationary_aim']=chosen;first=tap(chosen)
   worker=chosen['id'];assert worker in first['selected'],first
   page.wait_for_function("id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)",arg=worker,timeout=8000)
   move['selected_pass']=True
   move['actual_selection_art']=page.evaluate("()=>ValleyCrownRenderStatus.read().evidence.actualR15Selection??null")
   page.screenshot(path=str(a.out/'actual-selected.png'),timeout=20000)
   ground=pick('ground',worker);move['ground_aim']=ground
   before=status()['native'];origin_world=next(z['world'] for z in before['actors'] if z['id']==worker)
   ack=tap(ground);move['native_move_reply']=ack
   move['routed_move_pass']=bool(ack.get('accepted'))
   samples=[]
   for i in range(7):
    x=page.evaluate("""id=>{const st=ValleyCrownRenderStatus.read(),n=st.native,d=st.displayed,e=st.evidence,own=s=>s?.actors.find(q=>q.id===id&&q.seat===s.seat);return {tick:n?.tick,sequence:n?.sequence,actor:own(n),shown:own(d),render:e?.actors?.find(q=>q.id===id),missing:e?.missing??null,throughput:e?.actualR15Throughput??e?.actualR14Throughput??null,fatal:st.fatal}}""",worker)
    samples.append(x);move['samples']=samples
    if x['actor'] and x['shown'] and x['render'] and x['actor']['world']!=origin_world and x['shown']['world']==x['actor']['world'] and not x['missing']:
     move['native_displayed_move_pass']=True
     if not (a.out/'actual-movement.png').exists():page.screenshot(path=str(a.out/'actual-movement.png'),timeout=20000)
    if x['actor'] and x['actor'].get('cell')==ground['cell'] and move.get('native_displayed_move_pass'):
     move['arrival_pass']=True;break
    if x['fatal']:break
    page.wait_for_timeout(1600)
   print('MOVE',move.get('native_displayed_move_pass'),move.get('arrival_pass'),flush=True)
  except Exception as exc:move['error']=repr(exc)
  (a.out/'movement-observation.json').write_text(json.dumps(move,ensure_ascii=False,indent=2))
  # Atlas uses the same actual selected actor and no gameplay order.
  atlas=data['atlas_observation']={}
  try:
   def css_tap(selector):
    q=page.evaluate("""sel=>{const b=document.querySelector(sel);if(!b||b.disabled)return null;const r=b.getBoundingClientRect(),pt=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...pt);return r.width>=44&&r.height>=44&&(b===hit||b.contains(hit))?pt:null}""",selector)
    assert q,{'not_hit_testable':selector}
    page.touchscreen.tap(*q)
   css_tap('.vc-atlas-launch')
   page.wait_for_function("()=>{const el=document.querySelector('.vc-strategic-atlas');return el&&!el.hidden}",timeout=8000)
   css_tap('.vc-supply-mode-r13 button:nth-child(3)')
   page.wait_for_function("()=>document.querySelector('.vc-supply-mode-r13 button:nth-child(3)')?.getAttribute('aria-pressed')==='true'",timeout=8000)
   atlas['selected_mode']=page.evaluate("""()=>{const st=ValleyCrownRenderStatus.read(),p=document.querySelector('.vc-strategic-atlas');return {text:p.innerText,selected:st.native.hud.selected,mode:document.querySelector('.vc-supply-mode-r13 button[aria-pressed=true]')?.textContent,rect:p.getBoundingClientRect().toJSON()}}""")
   atlas['pass']=bool(atlas['selected_mode']['selected'])
   page.screenshot(path=str(a.out/'actual-actor-supply-atlas.png'),timeout=15000)
   css_tap('.vc-atlas-close')
   page.wait_for_function("()=>document.querySelector('.vc-strategic-atlas')?.hidden===true",timeout=6000)
   atlas['close_pass']=True
  except Exception as exc:
   atlas['error']=repr(exc)
   try:
    if page.evaluate("()=>document.querySelector('.vc-strategic-atlas')?.hidden===false"):
     css_tap('.vc-atlas-close')
     page.wait_for_function("()=>document.querySelector('.vc-strategic-atlas')?.hidden===true",timeout=6000)
   except Exception as err:atlas['close_error']=repr(err)
  data['save_observation']={}
  save=data['save_observation']
  def read_frozen():
   return page.evaluate("""async()=>{const st=ValleyCrownRenderStatus.read(),n=st.native,d=st.displayed,e=st.evidence;if(!n?.active)return {active:false,fatal:st.fatal};const digest=async x=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(x))),v=>v.toString(16).padStart(2,'0')).join('');const keep=z=>({id:z.id,kind:z.kind,seat:z.seat,owner:z.owner,cell:z.cell,world:z.world,hp:z.hp,mode:z.mode,done:z.done,left:z.left,cargo_amount:z.cargo_amount,cargo_material:z.cargo_material,footprint:z.footprint,alive:z.alive});const rows=a=>a.map(keep).sort((a,b)=>String(a.id).localeCompare(String(b.id)));return {active:n.active,session:n.session,sequence:n.sequence,tick:n.tick,paused:n.paused,input:n.input_allowed,state:n.hud.lifecycle_state,label:n.hud.lifecycle_label,bank:n.hud.bank,selection:n.hud.selected,facility:n.hud.facility,view:n.view,actors:rows(n.actors),stocks:rows(n.stocks),sites:rows(n.sites),keeps:rows(n.keeps),fog:{current:await digest(n.terrain.current_b64),explored:await digest(n.terrain.explored_b64),known:await digest(n.terrain.known_terrain_b64)},displayed:d&&{session:d.session,tick:d.tick,sequence:d.sequence},render:e&&{sequence:e.sequence,missing:e.missing,backend:e.actual_backend,throughput:e.actualR15Throughput??e.actualR14Throughput},fatal:st.fatal}}""")
  def life(action,next_state=None):
   q=page.wait_for_function("""action=>{const st=ValleyCrownRenderStatus.read(),n=st.native,d=st.displayed;if(!n?.active||!d||st.fatal)return false;const rows=n.hud.lifecycle_commands.filter(z=>z.action===action);if(rows.length!==1)return false;const row=rows[0],b=[...document.querySelectorAll('button[data-actual-lifecycle-action]')].find(z=>z.dataset.actualLifecycleAction===action&&z.dataset.actualToken===row.token&&!z.disabled&&!z.hidden);if(!b)return false;const r=b.getBoundingClientRect(),pt=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...pt);return r.width>=44&&r.height>=44&&hit&&(b===hit||b.contains(hit))?{action,token:row.token,label:row.label,point:pt,prior:Math.max(0,...st.requests.map(z=>z.request_id??0),...st.replies.map(z=>z.request_id??0)),session:n.session,tick:n.tick}:false}""",arg=action,timeout=16000).json_value()
   page.touchscreen.tap(*q['point'])
   ack=wait_reply(q['prior'],'lifecycle')
   save.setdefault('actions',[]).append({'target':q,'reply':{k:ack.get(k) for k in ['accepted','reason','request_id','tick','session','sequence']}})
   assert ack.get('accepted'),ack
   if next_state:page.wait_for_function("state=>{const st=ValleyCrownRenderStatus.read();return st.native?.hud.lifecycle_state===state&&st.displayed?.hud.lifecycle_state===state&&!st.fatal}",arg=next_state,timeout=20000)
   print('LIFECYCLE',action,ack.get('accepted'),flush=True)
  try:
   life('pause','paused');save['paused_before']=read_frozen()
   page.screenshot(path=str(a.out/'actual-paused.png'),timeout=25000)
   life('request_save','confirm')
   page.screenshot(path=str(a.out/'actual-save-confirm.png'),timeout=25000)
   life('confirm_save')
   page.wait_for_function("""()=>{const st=ValleyCrownRenderStatus.read(),n=st.native,d=st.displayed;if(n?.hud?.lifecycle_state!=='paused'||d?.hud?.lifecycle_state!=='paused')return false;const label=n.hud.lifecycle_label??'';return label.includes('已儲存')&&!label.includes('未能')?label:false}""",timeout=25000)
   save['saved']=read_frozen();save['actual_native_saved_label']=save['saved']['label'];save['save_pass']=True
   page.screenshot(path=str(a.out/'actual-saved.png'),timeout=25000)
   # Close whole physical browser context cleanly. Same empty test profile
   # persisted by native game, no injected save bytes.
   b.close();save['browser_closed']=True;page=None
   b,page=start_browser();save['browser_reopened']=True
   for act in ['open_maps','open_civic','open_crossroads']:step('entry',act)
   step('title','continue',4,0);step('title','continue_variant',4,3)
   page.wait_for_function("""()=>{const st=window.ValleyCrownRenderStatus?.read();return st?.started&&st.native?.paused&&st.native?.hud?.lifecycle_state==='paused'&&st.displayed?.hud?.lifecycle_state==='paused'&&st.evidence?.actual_backend==='webgl2'&&!st.evidence?.missing?.length&&!st.fatal}""",timeout=160000)
   save['restored']=read_frozen()
   keys=['tick','bank','actors','stocks','sites','keeps','fog']
   save['compared']={k:save['saved'].get(k)==save['restored'].get(k) for k in keys}
   save['exact_cold_state_pass']=all(save['compared'].values()) and save['restored']['paused'] and not save['restored']['input']
   page.screenshot(path=str(a.out/'actual-cold-continue.png'),timeout=25000)
   life('resume','battle');save['resumed']=read_frozen()
   save['resume_pass']=bool(save['resumed']['input'] and not save['resumed']['paused'])
   page.screenshot(path=str(a.out/'actual-resumed.png'),timeout=25000)
   print('COLD',save['exact_cold_state_pass'],save['compared'],save['resume_pass'],flush=True)
  except Exception as exc:
   save['error']=repr(exc);print('SAVE HOLD',repr(exc),flush=True)
   if page:
    try:
     save['last']=read_frozen()
     page.screenshot(path=str(a.out/'actual-save-last.png'),timeout=20000)
    except Exception as nested:save['last_error']=repr(nested)
  finally:
   (a.out/'save-observation.json').write_text(json.dumps(save,ensure_ascii=False,indent=2))
  data['pass']=bool(move.get('native_displayed_move_pass') or save.get('save_pass'))
  b.close()
except Exception as e:
 data['failure']=str(e);data['pass']=False;print('HOLD',repr(e),flush=True)
 if page:
  try:page.screenshot(path=str(a.out/'diagnostic.png'),timeout=20000)
  except Exception:pass
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
