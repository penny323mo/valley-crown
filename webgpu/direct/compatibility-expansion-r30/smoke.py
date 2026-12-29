#!/usr/bin/env python3
"""Cloud-only host-equivalent HTTPS R30 qualification: trusted touch, actual native receipts. One optional controlled external RAF delay; never changes native state, lease, clock, storage or product source. No live deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r30.html');p.add_argument('--match-budget',type=int,default=240);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);assert 1<=a.match_budget<=240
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
data={'scope':'R30 4P Timber single real match: one payment, spawn, at most one genuine watchdog recovery; no full game victory claim','steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r30-actual-profile-')

# Browser-only fault rehearsal: retain actual timestamps and schedule via the
# real RAF. Intercept only the external integration's named render callback at
# its exact R30 module call-site. No other callback, Godot engine RAF, lease,
# native model, visibility state, bridge field or clock is modified.
CONTROLLED_RAF = r"""(()=>{
 'use strict';
 const realRAF=window.requestAnimationFrame.bind(window),realCancel=window.cancelAnimationFrame.bind(window);
 const deferred=new Map(), admittedCallbacks=new WeakSet(), deniedCallbacks=new WeakSet();let blocked=false,starts=0,stops=0,matched=0,invoked=0,withheld=0;
 let pausedAt=null,releasedAt=null;
 const counters=()=>({blocked,starts,stops,matched,invoked,withheld,pausedAt,releasedAt,
                        externalOnly:true,actualClock:true,nativeModelMutation:false,leaseMutation:false});
 window.requestAnimationFrame=function(fn){
   if(typeof fn!=='function'||fn.name!=='render'||deniedCallbacks.has(fn))return realRAF(fn);
   if(!admittedCallbacks.has(fn)){
      if(!(new Error().stack||'').includes('compatibility-expansion-r30-integrate.mjs')){deniedCallbacks.add(fn);return realRAF(fn)}
      admittedCallbacks.add(fn);
   }
   matched++;
   let firstId;
   const deliver=function(ts){
      if(blocked){withheld++;deferred.set(firstId,realRAF(deliver));return;}
      deferred.delete(firstId);invoked++;return fn.call(this,ts);
   };
   firstId=realRAF(deliver);deferred.set(firstId,firstId);return firstId;
 };
 window.cancelAnimationFrame=function(id){
   if(deferred.has(id)){const pending=deferred.get(id);deferred.delete(id);realCancel(pending);return;}
   return realCancel(id);
 };
 Object.defineProperty(window,'__vcR30ControlledRAF',{configurable:false,writable:false,value:Object.freeze({
   pause(){if(blocked||starts||matched<1||invoked<1)throw Error('R30 exact external render callback not eligible');blocked=true;starts++;pausedAt=performance.now();return counters()},
   release(){if(blocked){blocked=false;stops++;releasedAt=performance.now()}return counters()},
   read:counters
 })});
})()"""

try:
 with sync_playwright() as p:
  env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
  def start_browser():
   context=p.chromium.launch_persistent_context(profile.name,executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'],viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
   q=context.pages[0] if context.pages else context.new_page()
   q.on('pageerror',lambda e:data['errors'].append(str(e)))
   if not a.no_controlled_hold:q.add_init_script(CONTROLLED_RAF)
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
  # One actual trusted tap, no test-side menu automation.
  page.wait_for_function("()=>{const s=ValleyCrownEntryTitleStatus.read(),b=document.querySelector('[data-vc-r28-start]');return s.visible&&!s.pending&&s.snapshot?.state==='primary'&&b&&!b.disabled}",timeout=60000)
  # Avoid GPU readback before/deep in the match: R28 demonstrated that actual menu already.
  quick=page.locator('[data-vc-r28-start]');assert quick.count()==1 and quick.is_enabled()
  quick.tap(timeout=30000)
  receipt=page.wait_for_function("()=>{const s=ValleyCrownRenderStatus.read(),ok=s.events.find(e=>e.kind==='actual-r28-quick-title-complete'),hold=s.events.find(e=>e.kind==='actual-r28-quick-title-hold');return ok||hold?{ok:!!ok,hold:hold??null,steps:s.events.filter(e=>e.kind==='actual-r28-quick-title-step')}:false}",timeout=90000,polling=250).json_value()
  data['quick_start']=receipt;data['steps']=receipt['steps'];print('QUICK START',json.dumps(receipt,ensure_ascii=False),flush=True)
  assert receipt['ok'] and [q['action'] for q in receipt['steps']]==['open_maps','open_civic','open_crossroads','new','new_variant'],receipt
  result=page.wait_for_function("""()=>{let s=window.ValleyCrownRenderStatus?.read();return s?.started||s?.fatal?{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualStartupStages:s.actualStartupStages,events:s.events.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:s.native&&{tick:s.native.tick,session:s.native.session,sequence:s.native.sequence,actors:s.native.actors?.length,bank:s.native.hud?.bank,state:s.native.hud?.lifecycle_state},evidence:s.evidence&&{status:s.evidence.status,backend:s.evidence.actual_backend,sequence:s.evidence.sequence,draws:s.evidence.draws,missing:s.evidence.missing}}:false}""",timeout=160000).json_value()
  data['result']=result
  stamps={e['kind']:e['ms'] for e in result['events'] if 'ms' in e}
  if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
   t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
   data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
  print(json.dumps(result,ensure_ascii=False),flush=True)
  assert result['started'] and not result['fatal'] and result['evidence']['backend']=='webgl2',result

  def runtime_checkpoint():
   return page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus?.readRuntime(),n=s?.native;return s&&{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualNativeFallback:s.actualNativeFallback,safeRecoveryEvidence:s.safeRecoveryEvidence,actualRenderDiagnostics:s.actualR28RenderDiagnostics,heldRecoveryState:s.heldRecoveryState,recoveryResume:s.recoveryResume,actualR30Trace:s.actualR30Trace,ownedPause:s.ownedPause,native:n&&{tick:n.tick,sequence:n.sequence,session:n.session,paused:n.paused,active:n.active,input_allowed:n.input_allowed,lifecycle:n.hud?.lifecycle_state,recovery:n.native_viewport_recovery,drawBudget:n.native_draw_budget},displayed:s.displayed&&{tick:s.displayed.tick,sequence:s.displayed.sequence,paused:s.displayed.paused},events:s.events.filter(e=>/fault|recovery|fallback|hold|lease|error|diagnostic/i.test(e.kind)).slice(-24),last:s.events.slice(-8).map(({kind,ms,session,tick,sequence,error,reason})=>({kind,ms,session,tick,sequence,error,reason}))}}""")
  deadline=time.monotonic()+a.match_budget
  kind='barracks'
  data['match_budget_seconds']=a.match_budget
  data['opening_pass']=False
  def persist_all():
   (a.out/'receipt.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
  def capture_trace_once():
   if data.get('frame_trace_read_attempted'):return
   data['frame_trace_read_attempted']=True
   try:data['frame_trace']=page.evaluate("()=>window.ValleyCrownRenderStatus?.readFrameTrace?.()??null")
   except Exception as exc:data['frame_trace_read_error']=repr(exc)
   persist_all()
  data['recovery_observation']={'attempted':False,'complete':False,'normal_spawn_before_recovery':False}
  ro=data['recovery_observation']
  def held(n):
   r=(n or {}).get('recovery') or {}
   return (n or {}).get('active') is True and (n or {}).get('paused') is True and (n or {}).get('input_allowed') is False and (n or {}).get('lifecycle')=='paused' and r.get('profile')=='r29-viewport-safe-resume-v1' and r.get('hold') is True and r.get('actual_hold_tick')==(n or {}).get('tick')==r.get('actual_tick') and r.get('actual_native_battle_attached') is True and r.get('actual_viewport_disable_3d') is True and r.get('actual_old_battle_fallback_forbidden') is True and r.get('automatic_save') is False and r.get('automatic_return') is False
  def hold_identity(n):
   r=(n or {}).get('recovery') or {}
   return {'session':n.get('session'),'tick':n.get('tick'),'generation':r.get('generation'),'model_identity':r.get('actual_model_identity'),'challenge_sequence':r.get('challenge_sequence')}
  def inactive(q):
   n=(q or {}).get('native') or {}
   return q is None or q.get('fatal') or q.get('actualNativeFallback') or (n.get('recovery') or {}).get('hold') or n.get('paused') or not n.get('active')
  def native_hold_state():
   # Read exact native authority + currently visible recovery UI; no control
   # call, source mutation or inferred renderer-ready state.
   return page.evaluate("""()=>{const st=ValleyCrownRenderStatus.readMatch(),n=st.native,d=st.displayed,r=n?.native_viewport_recovery,b=document.querySelector('button[data-r30-resume]');const visible=b&&(!b.hidden)&&b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0&&getComputedStyle(b).visibility==='visible'&&getComputedStyle(b).display!=='none';const own=n?.actors?.filter(q=>q.seat===n.seat).map(q=>({id:q.id,kind:q.kind,hp:q.hp,cell:q.cell,world:q.world}));const sites=n?.sites?.filter(q=>q.owner===n.seat).map(q=>({id:q.id,kind:q.kind,cell:q.cell,done:q.done,hp:q.hp}));return {native:n&&{session:n.session,tick:n.tick,sequence:n.sequence,paused:n.paused,active:n.active,input_allowed:n.input_allowed,lifecycle:n.hud?.lifecycle_state,recovery:r},world:n&&{bank:n.hud?.bank,actors:own,sites},displayed:d&&{session:d.session,tick:d.tick,sequence:d.sequence,paused:d.paused},resume:st.recoveryResume??null,actualReadyButton:!!visible&&!b.disabled,tokenRows:n?.hud?.lifecycle_commands?.filter(q=>q.action==='resume_external_renderer')??[],requests:st.requests?.slice(-10),replies:st.replies?.slice(-10),fatal:st.fatal,actualNativeFallback:st.actualNativeFallback}}""")
  def recover_once(label,trigger,initial=None):
   # This is a single attempted real recovery whether naturally encountered
   # or deliberately rehearsed. A second hold is terminal.
   assert not ro['attempted'],'Second native hold; no retry'
   ro['attempted']=True;ro['trigger']=trigger;ro['label']=label;ro['initial_checkpoint']=initial or runtime_checkpoint();persist_all()
   until=min(deadline,time.monotonic()+12)
   q=ro['initial_checkpoint']
   while time.monotonic()<until and not held(q.get('native') or {}):
    if q.get('fatal'):raise RuntimeError('fatal before actual native watchdog hold')
    page.wait_for_timeout(180);q=runtime_checkpoint()
   assert held(q.get('native') or {}),{'no_actual_native_watchdog_hold':q}
   original=hold_identity(q['native']);r=q['native']['recovery']
   assert original['session']>0 and original['generation']>0 and original['challenge_sequence']>=0 and original['model_identity'],original
   if trigger=='controlled_external_RAF_delay':
    assert r['reason']=='heartbeat_expired',r
   ro['actual_hold_checkpoint']=q;ro['hold_identity']=original
   data.setdefault('first_runtime_hold',{'label':label,'checkpoint':q})
   # Stop and observe a true frozen model before releasing external callbacks.
   f=native_hold_state();page.wait_for_timeout(450);g=native_hold_state()
   assert held(f['native']) and held(g['native']) and all(hold_identity(x['native'])[k]==original[k] for x in (f,g) for k in ('session','tick','model_identity')),{'actual_hold_identity_changed': [f,g]}
   assert f['world']==g['world'],{'held_world_changed':True}
   ro['freeze_observation']={'first_native':f['native'],'second_native':g['native'],'world_exact_equal':True,'bank':g['world']['bank'],'own_actor_ids':[x['id'] for x in g['world']['actors']],'own_site_ids':[x['id'] for x in g['world']['sites']]}
   if trigger=='controlled_external_RAF_delay':
    ro['fault_delay_released']=page.evaluate('()=>window.__vcR30ControlledRAF.release()')
    assert ro['fault_delay_released']['withheld']>0 and ro['fault_delay_released']['starts']==ro['fault_delay_released']['stops']==1,ro['fault_delay_released']
   persist_all()
   # Wait for the genuine per-generation renderer receipt AND native READY
   # token. The held-only draw may advance sequence but not held model tick.
   # Native validates a 3s sample window; make exactly one immediate tap.
   until=min(deadline,time.monotonic()+16);ready=None
   while time.monotonic()<until:
    k=native_hold_state();n=k['native'] or {};r=n.get('recovery') or {}
    assert held(n) and n['session']==original['session'] and n['tick']==original['tick'] and r['actual_model_identity']==original['model_identity'],{'recovery_left_same_hold':k}
    receipt=(k.get('resume') or {}).get('receipt') or {};rows=k['tokenRows']
    matches=(r.get('resume_ready') is True and k['actualReadyButton'] and len(rows)==1 and
       rows[0]['token'].endswith(':generation:'+str(r['generation'])) and
       receipt.get('generation')==r['generation'] and receipt.get('session')==n['session'] and
       receipt.get('model_identity')==r['actual_model_identity'] and receipt.get('tick')==n['tick'] and
       isinstance(receipt.get('sequence'),int) and r['challenge_sequence']<=receipt['sequence']<=n['sequence'] and
       isinstance(receipt.get('heartbeat'),int) and receipt['heartbeat']>0)
    if matches:ready=k;break
    page.wait_for_timeout(160)
   assert ready,{'no_actual_recovery_ready':native_hold_state(),'runtime':runtime_checkpoint()}
   assert ready['world']==g['world'],{'held_model_mutated_during_real_renderer_draw':True}
   ro['ready']=ready;ro['actual_resume_token']=ready['tokenRows'][0]['token'];ro['resume_before']=runtime_checkpoint()
   prior=max([0]+[row.get('request_id',0) for row in (ready.get('requests') or [])+(ready.get('replies') or [])])
   button=page.locator('button[data-r30-resume]');assert button.count()==1 and button.is_visible() and button.is_enabled(),'Missing actual ready recovery button'
   ro['trusted_resume_tap_sent']=True;persist_all()
   button.tap(timeout=4000)
   # No calls into native or manual unpause; pass only actual matching native
   # lifecycle reply and actual later tick on same world/session.
   until=min(deadline,time.monotonic()+14);ack=None;resumed=None
   while time.monotonic()<until:
    k=native_hold_state();n=k['native'] or {};r=n.get('recovery') or {}
    rq=next((x for x in k.get('requests') or [] if x.get('request_id',0)>prior and x.get('action')=='resume_external_renderer' and x.get('token')==ro['actual_resume_token']),None)
    if rq:
     ack=next((x for x in k.get('replies') or [] if x.get('request_id')==rq['request_id'] and x.get('session')==original['session']),None) or ack
     if ack:
      ro['native_resume_request']=rq;ro['native_resume_reply']=ack
      assert ack.get('accepted') is True and ack.get('reason')=='same_native_renderer_resume',ack
    ui_ack=(k.get('resume') or {}).get('lastAck') or {}
    renderer_released=bool(ack and ui_ack.get('request_id')==ack['request_id'] and ui_ack.get('accepted') is True and ui_ack.get('rendererReleased') is True and ui_ack.get('session')==original['session'] and ui_ack.get('model_identity')==original['model_identity'] and ui_ack.get('heldTick')==original['tick'])
    if renderer_released and n.get('session')==original['session'] and r.get('actual_model_identity')==original['model_identity'] and n.get('active') and n.get('input_allowed') and not n.get('paused') and r.get('hold') is False and n.get('tick',-1)>original['tick']+1 and (k.get('displayed') or {}).get('session')==original['session'] and (k.get('displayed') or {}).get('tick',-1)>original['tick'] and not k.get('actualNativeFallback'):
      resumed=k;break
    if k.get('fatal'):raise RuntimeError('fatal after one trusted recovery tap')
    if ack and r.get('hold') is True and r.get('generation')!=ready['native']['recovery']['generation']:
      raise RuntimeError('Second native hold after one resume; no retry')
    page.wait_for_timeout(200)
   assert resumed,{'same_session_progress_not_proven':native_hold_state(),'resume_reply':ack}
   ro['resumed']=resumed;ro['complete']=True;persist_all()
   print('REAL WATCHDOG RECOVERY',json.dumps({'trigger':trigger,'held_tick':original['tick'],'resumed_tick':resumed['native']['tick'],'session':original['session'],'model':original['model_identity'],'generation':ready['native']['recovery']['generation'],'request_id':ack['request_id']},ensure_ascii=False),flush=True)
   return runtime_checkpoint()
  def check_playable(label):
   q=runtime_checkpoint()
   if inactive(q):
    if q is None:raise RuntimeError('native status unavailable: '+label)
    n=q.get('native') or {}
    if q.get('fatal') or not n.get('active') or ro['attempted']:
     data.setdefault('first_runtime_hold',{'label':label,'checkpoint':q});data['terminal_runtime_hold']={'label':label,'checkpoint':q};capture_trace_once()
     raise RuntimeError('native safe recovery or hold; no repeat')
    # A natural R30 watchdog hold gets at most one recovery on the same match,
    # not a new save or new game. If the exact recovery profile is absent,
    # recover_once will fail closed and retain actual evidence.
    q=recover_once(label,'natural_runtime_hold',q)
   if time.monotonic()>=deadline:raise RuntimeError('single-match wall budget exceeded')
   return q
  def wait_native(expression,arg=None,timeout=12000,polling=500):
   check_playable('before native wait')
   left=int(1000*(deadline-time.monotonic()))
   if left<=0:raise RuntimeError('single-match wall budget exceeded')
   # The client snapshot is read only; no bridge requests, no state injection.
   # Reuse the one immutable status copy per polling turn to avoid redundant structured clones.
   expression=expression.replace('window.ValleyCrownRenderStatus.read()','__vcStatus').replace('ValleyCrownRenderStatus.read()','__vcStatus')
   guard="""async (arg)=>{const __vcStatus=window.ValleyCrownRenderStatus?.readMatch(),n=__vcStatus?.native; if(__vcStatus?.fatal||__vcStatus?.actualNativeFallback||n?.native_viewport_recovery?.hold||n?.paused||n?.active===false)return {__vcWatchHold:true}; return await (EXPR)(arg)}""".replace('EXPR',expression)
   # Playwright wait_for_function treats an async predicate Promise as
   # truthy before it resolves on this host. Use direct awaitable evaluate
   # and bounded actual truthy-result polling. Never dispatch another touch.
   until=time.monotonic()+min(timeout,left)/1000
   try:
    while time.monotonic()<until:
     value=page.evaluate(guard,arg)
     if isinstance(value,dict) and value.get('__vcWatchHold'):
      recovery_t0=time.monotonic();check_playable('during native wait');until=min(deadline,until+time.monotonic()-recovery_t0);continue
     if value:
      class ReadOnce:
       def json_value(self):return value
      return ReadOnce()
     page.wait_for_timeout(min(polling,max(25,int((until-time.monotonic())*1000))))
    check_playable('native wait timeout')
    raise TimeoutError('No factual matching native state within bounded wait')
   except Exception:
    check_playable('native wait failed')
    raise
  def capture(name):
   check_playable('before '+name)
   left=int(1000*(deadline-time.monotonic()))
   if left<=0:raise RuntimeError('single-match wall budget exceeded')
   page.screenshot(path=str(a.out/name),timeout=min(12000,left))
   q=runtime_checkpoint()
   if inactive(q):
    (a.out/name).rename(a.out/'actual-diagnostic-after-capture.png');raise RuntimeError('Actual game capture ended in hold; labelled diagnostic only')
   data.setdefault('actual_capture_checkpoints',{})[name]={'tick':q['native']['tick'],'sequence':q['native']['sequence'],'displayed':q.get('displayed')}
   return q
  data['runtime_pre_capture']=check_playable('first matched frame')
  start_tick=data['runtime_pre_capture']['native']['tick']
  wait_native('tick=>ValleyCrownRenderStatus.read().native.tick>=tick+8',arg=start_tick,timeout=22000,polling=700)
  data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR28Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R29")))}}""")
  data['runtime_post_opening']=check_playable('opening after actual native advancement; no readback')
  data['opening_pass']=True;persist_all()
  def status():
   return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed;return {native:{tick:n.tick,sequence:n.sequence,bank:n.hud.bank,age:n.hud.age,selected:n.hud.selected,facility:n.hud.facility,status:n.hud.status,pending:n.hud.pending,commands:n.hud.commands,sites:n.sites.filter(q=>q.owner===n.seat),actors:n.actors.filter(q=>q.seat===n.seat)},shown:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected},request:s.latestRequest,passive:s.passive.slice(-2),replies:s.replies.slice(-12),errors:s.errors}}""")
  # Positions are read only from *actual displayed* native snapshot.
  # No synthetic model state or direct bridge calls.
  def pick(typ,worker=None,kind=None,exclude=None):
   return wait_native("""async ({typ,worker,kind,exclude})=>{
    const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');
    if(!s?.active||!n?.input_allowed||!c||st.fatal||st.evidence?.missing?.length||st.evidence?.actual_backend!=='webgl2')return false;
    const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const hit=pt=>{const [px,py]=pt,at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
    const rows=s.actors.map(q=>({...q,point:project([q.world[0],q.world[1]+.52,q.world[2]])})),near=(pt,skip)=>Math.min(...rows.filter(q=>q.id!==skip).map(q=>Math.hypot(q.point[0]-pt[0],q.point[1]-pt[1])));
    const common={tick:s.tick,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session};
    const advice=await import('./runtime/current-market-placement-advice-r21.mjs');
    if(typ==='worker'){
      const lead=advice.priorHomeLead(s),dist=q=>lead?Math.hypot(q.cell[0]-lead[0],q.cell[1]-lead[1]):0;
      const cand=rows.filter(q=>q.kind==='worker'&&q.seat===s.seat&&q.has_cargo===false&&(q.cargo_amount??0)===0&&String(q.visual?.clip).toLowerCase()!=='walk'&&['idle','gather'].includes(q.mode)&&hit(q.point)&&n.actors.some(a=>a.id===q.id&&String(a.visual?.clip).toLowerCase()!=='walk'&&a.world.every((v,i)=>Math.abs(v-q.world[i])<.02))).map(q=>({...q,spacing:near(q.point,q.id)})).filter(q=>q.spacing>15).sort((a,b)=>(lead?dist(a)-dist(b):0)||(b.mode==='idle')-(a.mode==='idle')||((b.id===5)-(a.id===5))||((b.id===4)-(a.id===4))||b.spacing-a.spacing);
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
   }""",arg={"typ":typ,"worker":worker,"kind":kind,"exclude":exclude or []},timeout=15000).json_value()
  def wait_reply(prior,typ='tap'):
   # One physical action only; wait for factual request+reply, then read
   # the exact matching receipt, never interpret a boolean handle as a reply.
   spec={'prior':prior,'typ':typ}
   expr="""({prior,typ})=>{const s=ValleyCrownRenderStatus.readMatch(),r=s.requests.find(q=>q.request_id>prior&&q.type===typ);if(!r)return false;return s.replies.find(q=>q.request_id===r.request_id&&q.session===s.native.session)||false}"""
   guardexpr=expr.replace('ValleyCrownRenderStatus.readMatch()','ValleyCrownRenderStatus.read()')
   wait_native(guardexpr,arg=spec,timeout=12000)
   q=page.evaluate(expr,spec)
   assert isinstance(q,dict) and q.get('request_id',0)>prior,{'missing_exact_native_reply':spec,'returned':q}
   return q
  def tap(p):
   check_playable('before touch');page.touchscreen.tap(*p['point'])
   q=wait_reply(p['priorRequest'],p.get('type','tap'))
   data['steps'].append({'target':p,'reply':q,'observed':status()});print('TOUCH',p.get('row',{}).get('action',p.get('cell',p.get('id'))),q.get('accepted'),flush=True)
   check_playable('after touch');assert q['accepted'],q
   return q
  chosen=pick('worker');data['worker_stationary_aim']=chosen;persist_all();assert isinstance(chosen,dict),'No actual stationary worker';start=tap(chosen)
  worker=chosen['id'];assert worker in start['selected'],start
  wait_native("id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)",arg=worker,timeout=8000)
  data['selection_pass']=True;persist_all();page.wait_for_timeout(1100)
  # Native command deck is the sole authority for a button and its cost.
  # Navigation is bounded; never click a hidden/unbound command.
  actions=['barracks','grand_barracks']
  def cmd(actions):
   return page.evaluate("""actions=>{const s=ValleyCrownRenderStatus.readMatch(),rows=s.native.hud.commands;for(const a of actions){for(const b of document.querySelectorAll('button[data-actual-action]')){const r=b.getBoundingClientRect();if(b.dataset.actualAction===a&&!b.disabled&&r.width>=44&&r.height>=44&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===b){const row=rows.find(q=>q.token===b.dataset.actualToken&&q.action===a&&s.displayed?.hud?.commands?.some(z=>z.token===q.token&&z.action===q.action));if(row)return {row,point:[r.x+r.width/2,r.y+r.height/2],priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),type:'command'}}}}return null}""",actions)
  target=None
  visited=set()
  for _ in range(5):
   target=cmd(actions)
   if target:break
   opts=[q for q in ['deck_open','build','deck_next','deck_prev'] if q not in visited]
   nav=cmd(opts)
   if not nav:
    data['button_diagnostic']=page.evaluate("()=>Array.from(document.querySelectorAll('button[data-actual-action]')).map(b=>{const r=b.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {action:b.dataset.actualAction,disabled:b.disabled,hidden:b.hidden,rect:r.toJSON(),hit:p?.closest('button')?.dataset.actualAction??p?.className}})");break
   if nav['row']['action']=='deck_open':
    # R30 selects the real context deck automatically once. Wait for the
    # actual displayed rows; never issue a duplicate presentation command.
    page.wait_for_timeout(850);target=cmd(actions)
    if target:break
    latest=cmd(opts)
    if not latest or latest['row']['token']!=nav['row']['token']:continue
    auto=page.evaluate("()=>{const s=ValleyCrownRenderStatus.readMatch();return s.requests.slice(-4).some(q=>q.origin==='r30-native-contextual-deck'&&q.token===s.native.hud.commands.find(r=>r.action==='deck_open')?.token)}")
    if auto:continue
    nav=latest
   visited.add(nav['row']['action']);tap(nav);data['deck_pass']=True
   page.wait_for_timeout(250)
  assert target,{'missing_command':actions,'visible_native_commands':status()['native']['commands']}
  data['arm_command']=target
  data['actual_deck_layout']=page.evaluate("""()=>{const b=[...document.querySelectorAll('button[data-actual-action]')].filter(b=>!b.hidden&&!b.disabled&&b.getBoundingClientRect().width>0),rect=e=>e.getBoundingClientRect().toJSON();return {viewport:[innerWidth,innerHeight],buttons:b.map(e=>({action:e.dataset.actualAction,rect:rect(e),hit:e.contains(document.elementFromPoint(e.getBoundingClientRect().x+e.getBoundingClientRect().width/2,e.getBoundingClientRect().y+e.getBoundingClientRect().height/2))}))}}""")

  data['native_deck_text']=page.evaluate("()=>[...document.querySelectorAll('button[data-actual-action]')].filter(e=>!e.disabled&&!e.hidden).map(e=>({action:e.dataset.actualAction,text:e.innerText}))")
  # Recheck the actual same native action token at the last moment; never tap a stale control.
  fresh_target=cmd(actions);assert fresh_target and fresh_target['row']['token']==target['row']['token'],'arm command changed before tap'
  reply=tap(fresh_target)
  wait_native("kind=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.pending===kind&&s.displayed?.hud.pending===kind}",arg=kind,timeout=8000)
  data['site_survey']=page.evaluate("()=>{const e=document.querySelector('.vc-r18-site-survey');return e?{text:e.innerText,hidden:e.hidden,dataset:{...e.dataset}}:null}")

  point=pick('build',worker,kind)
  before=status();data['before_placement']=before
  data['natural_economy_observed']={'opening_bank':data['opening']['bank'],'before_build_bank':before['native']['bank'],'net_change_before_spend':[y-x for x,y in zip(data['opening']['bank'],before['native']['bank'])],'current_worker_modes':[{k:q.get(k) for k in ('id','mode','has_cargo','cargo_amount')} for q in before['native']['actors'] if q.get('kind')=='worker'],'direct_resource_order_tested':False}
  if kind=='barracks':
   point['type']='placement-preview';preview=tap(point);v=preview['currentBuildEvidence']['currentPlacementPreview']
   assert v and v['cell']==point['cell'] and v['worker']==worker and v['session']==point['session'] and not v['payment'] and not v['model_mutated'],preview
   assert v['legal'],'Selected single native preview not legal; no retry'
   # Repeat trusted same-cell tap, then read actual subsequent native commit receipt.
   data['preview_pass']=True;
   point['priorRequest']=preview['request_id'];check_playable('before explicit site confirmation');page.touchscreen.tap(*point['point'])
   confirmation=wait_native("""prior=>{const s=ValleyCrownRenderStatus.read(),r=s.requests.find(q=>q.request_id>prior&&q.type==='placement-preview'&&q.confirmIntent===true);if(!r)return false;const fresh=s.replies.find(q=>q.request_id===r.request_id&&q.session===s.native.session&&q.accepted&&q.currentBuildEvidence?.currentPlacementPreview?.legal===true);if(!fresh)return false;const a=s.requests.find(q=>q.request_id>r.request_id&&q.type==='tap'&&q.actualPreviewConfirmation?.request_id===r.request_id);const ack=a&&s.replies.find(q=>q.request_id===a.request_id&&q.session===fresh.session&&q.accepted&&q.currentBuildEvidence?.ownVisibleSites?.some(v=>v.kind==='barracks'));return ack?{fresh,ack}:false}""",arg=preview['request_id'],timeout=12000).json_value()
   data['fresh_confirmation_preview']=confirmation['fresh']
   ack=confirmation['ack'];cost_before=confirmation['fresh']['currentBuildEvidence']['bank']
  else:
   ack=tap(point);cost_before=before['native']['bank']
  data['placement_reply']=ack;persist_all()
  fresh=ack['currentBuildEvidence'];existing={q['id'] for q in before['native']['sites']}
  sites=[q for q in fresh['ownVisibleSites'] if q['kind']==kind and q['id'] not in existing]
  assert len(sites)==1,{'site_receipt':fresh,'existing':sorted(existing)}
  expected=70 if kind=='barracks' else 45
  delta=cost_before[1]-fresh['bank'][1]
  data['payment']={'before':cost_before,'after':fresh['bank'],'expected_wood':expected,'observed_wood_delta':delta,'site':sites[0]}
  data['construction_site_pass']=True
  data['exact_debit_pass']=delta==expected
  data['paid_pass']=data['exact_debit_pass']
  site_id=sites[0]['id'];persist_all();check_playable('native paid site; no readback')
  # A passive bounded observation in the already-running browser; no native inputs,
  # artificial ticks or mutations. Keep receipts even if screenshot/browser teardown fails.
  # R10 actual native tick rate 140 / 95.893s. Current source barracks
  # specification = 19.0s, DT=.1s, after delivery and approach (190 work ticks).
  # This is a budget marker, not a new simulation rule, an ETA, or proof
  # of work accrued. Never alter native speed or inject work.
  work_ticks=190 if kind=='barracks' else 120
  paid_tick=ack.get('tick')
  wall_budget=min(155,max(1,deadline-time.monotonic()-50))
  data['construction_observation']={'budget_seconds':wall_budget,'site_id':site_id,'builder_id':worker,'samples':[],
   'budget_basis':{'paid_tick':paid_tick,'reference_r10_ticks_per_wall_second':140/95.893,
    'source_work_ticks_after_approach':work_ticks,'source_team_match_blob':'40a887ad9ab22a8c8d07cb3d4196792787a307f6',
    'first_observed_build_clip_tick_not_exact_work_start':None,'conservative_observation_target_tick':None,
    'no_native_speed_or_rules_mutated':True}}
  observation=data['construction_observation']; observation_start=time.monotonic()
  def checkpoint():
   check_playable('watch construction');v=page.evaluate("""({site_id,worker})=>{const s=window.ValleyCrownRenderStatus?.read(),n=s?.native,d=s?.displayed,e=s?.evidence;const sample=z=>z&&{session:z.session,tick:z.tick,sequence:z.sequence,active:z.active,input_allowed:z.input_allowed,lifecycle:z.hud?.lifecycle_state,bank:z.hud?.bank,site:z.sites?.find(q=>q.id===site_id)??null,builder:z.actors?.find(q=>q.id===worker)??null};return {native:sample(n),displayed:sample(d),fatal:s?.fatal,errors:s?.errors,render:e&&{status:e.status,backend:e.actual_backend,sequence:e.sequence,missing:e.missing,draws:e.draws,actualR11Throughput:e.actualR11Throughput,actualR12Throughput:e.actualR12Throughput,actualR13Throughput:e.actualR13Throughput,actualR14Throughput:e.actualR14Throughput,actualR21Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R21"))),construction:e.actualNativeConstructionSourceArt??e.actualNativeConstructionProgressArt??null,barracks:e.actualCurrentBarracks??null,stageRows:e.staticRows?.filter?.(r=>r.id==='site:'+site_id||r.id===site_id||r.site_id===site_id)??null},recentEvents:s?.events?.slice(-5)}}""",{'site_id':site_id,'worker':worker})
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
    remaining=min(wall_budget-(time.monotonic()-observation_start),deadline-time.monotonic()-50)
    if remaining<=0:observation['bounded_stop_reason']='wall budget';break
    if time.monotonic()-last_advance>=35:observation['bounded_stop_reason']='native tick unchanged for 35 wall seconds';break
    if (site.get('construction_art_pose') or {}).get('native_halted'):
     observation['bounded_stop_reason']='actual site reported halted';break
    target=observation['budget_basis']['conservative_observation_target_tick']
    if target is not None and (n.get('tick') or 0)>=target+20:
     observation['bounded_stop_reason']='conservative work-tick target plus 20 observed ticks exceeded without native done';break
    try:
     wait_native("""id=>{const s=ValleyCrownRenderStatus.read(),q=s.native?.sites?.find(x=>x.id===id);return q?.done===true||!!s.fatal}""",arg=site_id,timeout=max(1,int(min(10,remaining)*1000)),polling=1000)
    except TimeoutError:pass
    v=checkpoint();n,site=update_budget_sample(v)
    if n.get('tick')!=last_tick:
     last_tick=n.get('tick');last_advance=time.monotonic()
   native=v.get('native') or {}
   if (native.get('site') or {}).get('done'):
    data['completed']={'site':native['site'],'tick':native['tick'],'bank':native['bank']}
    data['native_completed_pass']=True
    wait_native('id=>ValleyCrownRenderStatus.read().displayed?.sites?.some(q=>q.id===id&&q.done===true)',arg=site_id,timeout=10000)
    v=checkpoint()
    data['final']=status();data['displayed_completed_pass']=True
    data['completed_render_evidence']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),e=s.evidence;return {tick:s.displayed.tick,camera:s.displayed.view,status:e.status,missing:e.missing,draws:e.draws,staticRows:e.staticRows,barracks:e.actualCurrentBarracks,settlement:e.tevy}}""")
    if kind=='barracks':
     e=data['completed_render_evidence'];row=next((r for r in (e.get('barracks') or {}).get('rendered',[]) if r.get('id') in [site_id,'site:'+str(site_id)]),None)
     static=next((r for r in e.get('staticRows',[]) if r.get('id')=='site:'+str(site_id)),None)
     data['completed_same_site_mesh']={'rendered_row':row,'static_row':static,'exact_native_footprint_count':len(native['site']['footprint'])}
     data['completed_mesh_pass']=bool(row and static and static.get('kind')=='actual-r196:barracks' and row.get('actual_full_triangle_sat') is True and row.get('triangles',0)>0 and row.get('actual_current_occupied_cells')==len(native['site']['footprint']) and not e.get('missing'))
    else:
     e=data['completed_render_evidence'];row=next((r for r in (e.get('settlement') or {}).get('rendered',[]) if r.get('id')=='site:'+str(site_id) and r.get('kind')=='housing'),None)
     static=next((r for r in e.get('staticRows',[]) if r.get('id')=='site:'+str(site_id)),None)
     data['completed_same_site_mesh']={'rendered_row':row,'static_row':static,'exact_native_footprint_count':len(native['site']['footprint'])}
     data['completed_mesh_pass']=bool(row and static and row.get('actual_full_triangle_sat') is True and row.get('triangles',0)>0 and row.get('actual_current_occupied_cells')==len(native['site']['footprint']) and not e.get('missing'))
    data['completed_pass']=bool(data['completed_mesh_pass']);observation['outcome']='native, displayed and same-site mesh completion observed' if data['completed_pass'] else 'native and displayed done, final mesh authority not confirmed'
    persist_all();check_playable('native completed same-site mesh; no pre-training readback')
   else:
    observation['outcome']='native completion not observed within bound'
  except Exception as exc:
   observation['outcome']='observation or displayed completion failed'
   observation['error']=repr(exc)
  finally:
   if not data.get('completed_pass'):
    try:observation['final_runtime']=runtime_checkpoint()
    except Exception as exc:observation['final_checkpoint_error']=repr(exc)
   (a.out/'construction-observation.json').write_text(json.dumps(observation,indent=2,ensure_ascii=False))

  if data.get('completed_pass') and not data.get('terminal_runtime_hold') and time.monotonic()<deadline-8:
   tr=data['production_observation']={'site_id':site_id,'samples':[]}
   def prod_state():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;return {native:{tick:n.tick,sequence:n.sequence,session:n.session,seat:n.seat,facility:n.hud.facility,selected:n.hud.selected,bank:n.hud.bank,status:n.hud.status,view:n.view,commands:n.hud.commands,actors:n.actors.filter(a=>a.seat===n.seat)},displayed:{tick:d.tick,sequence:d.sequence,facility:d.hud.facility,selected:d.hud.selected,view:d.view,actors:d.actors.filter(a=>a.seat===d.seat)},requests:s.requests.slice(-15),replies:s.replies.slice(-15),render:{missing:e.missing,sequence:e.sequence,actors:e.actors?.map(a=>({id:a.id,kind:a.kind,position:a.position,pose:a.pose&&{name:a.pose.name,phase:a.pose.phase,actual_native_snapshot_sample:a.pose.actual_native_snapshot_sample,actualR12NativeMotion:a.pose.actualR12NativeMotion,actualR13NativeMotion:a.pose.actualR13NativeMotion}}))},fatal:s.fatal}}""")
   try:
    drawer=page.evaluate("""()=>{const t=document.querySelector('.vc-economy-toggle'),p=document.querySelector('.vc-economy-ledger');const r=p?.getBoundingClientRect();return {expanded:t?.getAttribute('aria-expanded'),hidden:p?.hidden,visible:!!p&&!p.hidden&&r.width>0&&r.height>0}}""")
    tr['drawer']=drawer;assert not drawer['visible'],{'drawer_obscures_facility':drawer}
    # Native safe deselect: a single trusted empty selection rectangle.
    # Native worldBox explicitly clears selection without move/payment.
    # Never issue a contextual building tap while the previous builder remains selected.
    empty=wait_native("""()=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world');if(!s?.active||!n?.input_allowed||!c||n.hud.pending||s.hud.pending)return false;
     const v=s.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
     const per=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
     const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};
     const pts=[...s.actors,...n.actors].filter(a=>a.seat===n.seat&&a.hp>0).map(a=>per([a.world[0],a.world[1]+.52,a.world[2]]));
     for(let yy=110;yy<265;yy+=18)for(let xx=175;xx<680;xx+=22){const a=[xx,yy],b=[xx+52,yy+44],m=[xx+26,yy+22];if(![a,b,m].every(hit))continue;if(pts.some(([px,py])=>px>=xx-13&&px<=xx+65&&py>=yy-13&&py<=yy+57))continue;return {start:a,end:b,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:n.tick}}return false;}""",timeout=10000).json_value()
    tr['empty_selection_aim']=empty
    cdp=b.new_cdp_session(page)
    def point(v):return {'x':v[0],'y':v[1],'id':1,'radiusX':3,'radiusY':3,'force':1}
    check_playable('before empty box');cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(empty['start'])]})
    for f in [.25,.5,.8,1.0]:
     v=[x+(y-x)*f for x,y in zip(empty['start'],empty['end'])]
     cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[point(v)]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    clear=wait_reply(empty['priorRequest'],'box');tr['native_clear_reply']=clear
    assert clear.get('accepted') and clear.get('selected')==[],clear
    wait_native("()=>{const s=ValleyCrownRenderStatus.read();return s.native.hud.selected.length===0&&s.displayed.hud.selected.length===0&&s.native.hud.facility===-1}",timeout=8000)
    tr['actual_deselect_pass']=True;persist_all()
    facility=wait_native("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.sites?.find(q=>q.id===id&&q.done&&q.owner===s.seat);if(!a||!n?.input_allowed||!c||!n.sites.some(z=>z.id===id&&z.done)||st.evidence?.missing?.length)return false;const v=s.view,t=s.terrain,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return document.elementFromPoint(px,py)===c&&![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h)};const actors=s.actors.map(q=>project([q.world[0],q.world[1]+.52,q.world[2]]));const raw=a.footprint.map(cell=>({cell,point:project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]),dist:Math.hypot(cell[0]-a.cell[0],cell[1]-a.cell[1])})),points=raw.filter(q=>hit(q.point)&&actors.every(a=>Math.hypot(a[0]-q.point[0],a[1]-q.point[1])>15)).sort((a,b)=>a.dist-b.dist);return points.length?{id,point:points[0].point,cell:points[0].cell,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:s.tick}:false}""",arg=site_id,timeout=12000).json_value()
    tr['facility_touch']=facility;tr['facility_reply']=tap(facility)
    wait_native("""id=>{const s=ValleyCrownRenderStatus.read();return s.native?.hud.facility===id&&s.displayed?.hud.facility===id&&s.native.hud.selected.length===0&&s.displayed.sites.some(q=>q.id===id&&q.selected===true)}""",arg=site_id,timeout=10000)
    tr['facility_selected_pass']=True;page.wait_for_timeout(1100)
    train=None;nav_seen=set()
    for _ in range(5):
     train=cmd(['spear'])
     if train:break
     nav=cmd([x for x in ['deck_open','train','deck_next','deck_prev'] if x not in nav_seen])
     if not nav:break
     if nav['row']['action']=='deck_open':
      page.wait_for_timeout(850);train=cmd(['spear'])
      if train:break
      latest=cmd([x for x in ['deck_open','train','deck_next','deck_prev'] if x not in nav_seen])
      if not latest or latest['row']['token']!=nav['row']['token']:continue
      auto=page.evaluate("()=>{const s=ValleyCrownRenderStatus.readMatch();return s.requests.slice(-4).some(q=>q.origin==='r30-native-contextual-deck'&&q.token===s.native.hud.commands.find(r=>r.action==='deck_open')?.token)}")
      if auto:continue
      nav=latest
     nav_seen.add(nav['row']['action']);tap(nav);page.wait_for_timeout(250)
    assert train and train['row']['method']=='command',{'missing_native_train':True,'commands':prod_state()['native']['commands']}
    before=prod_state();expected=[30,20,0];cost=train['row'].get('display_cost')
    assert cost is None or cost==expected,{'unexpected_cost':cost}
    assert before['native']['facility']==site_id and all(x>=y for x,y in zip(before['native']['bank'],expected)),before['native']['bank']
    tr['training_command']=train;tr['training_before']=before['native'];tr['known_native_source_cost']=expected;tr['actual_display_cost']=cost
    ids={q['id'] for q in before['native']['actors']}
    ack=tap(train);tr['training_reply']=ack
    after=prod_state()
    bank=(ack.get('currentBuildEvidence') or {}).get('bank')
    tr['training_after']={k:after['native'][k] for k in ['tick','sequence','bank','status','facility']}
    tr['paid_delta']=[x-y for x,y in zip(before['native']['bank'],bank)] if bank else None
    tr['exact_training_debit_pass']=tr['paid_delta']==expected
    tr['routed_train_pass']=bool(ack.get('accepted') and after['native']['facility']==site_id)
    status_text=after['native']['status'];fresh=status_text!=before['native']['status']
    exact_status=status_text in ('已排入所選兵營訓練。','已排入訓練。')
    tr['native_queue_confirmed']=bool(tr['routed_train_pass'] and exact_status and (fresh or (ack.get('tick')==before['native']['tick'] and tr['exact_training_debit_pass'])))
    tr['accepted_train_pass']=tr['native_queue_confirmed']
    persist_all()
    assert tr['native_queue_confirmed'],tr['training_after']
    spawn_deadline=min(deadline-10,time.monotonic()+65)
    while time.monotonic()<spawn_deadline:
     check_playable('observe paid training')
     v=prod_state();new=[q for q in v['native']['actors'] if q['kind']=='spear' and q['id'] not in ids]
     sm={'tick':v['native']['tick'],'bank':v['native']['bank'],'new_native':new,'new_displayed':[q for q in v['displayed']['actors'] if q['kind']=='spear' and q['id'] not in ids],'rendered':[q for q in v['render']['actors'] or [] if q['kind']=='spear' and q['id'] not in ids],'missing':v['render']['missing']}
     tr['samples'].append(sm);persist_all()
     if len(new)==1 and any(q['id']==new[0]['id'] for q in sm['new_displayed']) and any(q['id']==new[0]['id'] for q in sm['rendered']) and not sm['missing']:
      tr['actual_spawn_pass']=True;tr['spawn_id']=new[0]['id'];tr['spawn_tick']=v['native']['tick']
      ro['normal_spawn_before_recovery']=not ro['attempted'];break
     page.wait_for_timeout(900)
    print('SPAWN',tr.get('actual_spawn_pass'),tr.get('spawn_id'),flush=True)
    # One controlled scheduler fault only AFTER normal production spawn.
    # No fault injection if R30 already naturally exercised recovery.
    if tr.get('actual_spawn_pass') and not ro['attempted'] and not a.no_controlled_hold:
     assert time.monotonic()<deadline-12,'No budget for controlled watchdog hold; no claim'
     ro['fault_precheck']=runtime_checkpoint()
     try:
      ro['fault_delay_started']=page.evaluate('()=>window.__vcR30ControlledRAF.pause()');persist_all()
      recover_once('after normal production spawn','controlled_external_RAF_delay')
     finally:
      ro['fault_delay_final']=page.evaluate('()=>window.__vcR30ControlledRAF.release()');persist_all()
    # Prove the spawned unit survives same-session recovery and can really
    # be selected by trusted touch. No extra movement or screenshot before
    # recovery and stable native progress are verified.
    if tr.get('actual_spawn_pass') and time.monotonic()<deadline-5:
     born=tr['spawn_id']
     aim=wait_native("""id=>{const st=ValleyCrownRenderStatus.read(),s=st.displayed,n=st.native,c=document.querySelector('canvas.vc-world'),a=s?.actors?.find(q=>q.id===id&&q.seat===s.seat);if(!a||!n?.input_allowed||!c)return false;const v=s.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;const project=pos=>{const d=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*d[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};const point=project([a.world[0],a.world[1]+.52,a.world[2]]),at=[x+(point[0]-r.left)*w/r.width,y+(point[1]-r.top)*h/r.height];if(document.elementFromPoint(...point)!==c||[...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>at[0]>=x&&at[0]<x+w&&at[1]>=y&&at[1]<y+h))return false;return {id,point,priorRequest:Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0)),session:n.session,tick:s.tick}}""",arg=born,timeout=8000).json_value()
     selected=tap(aim);assert born in selected.get('selected',[]),selected
     wait_native('id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)',arg=born,timeout=6000)
     tr['trained_selection_reply']=selected;tr['trained_selection_pass']=True;persist_all()
     # Capture exactly once after same-session continued ticks and real unit
     # selection; never add early capture/readback during production or recovery.
     if time.monotonic()<deadline-4:
      cp=check_playable('trained spear selected')
      wait_native('tick=>ValleyCrownRenderStatus.read().native.tick>=tick+3',arg=cp['native']['tick'],timeout=8000,polling=500)
      capture('actual-r30-trained-spear.png')
   except Exception as exc:
    tr['hold']=repr(exc)
    try:tr['runtime_stop']=runtime_checkpoint()
    except Exception as err:tr['runtime_capture_error']=repr(err)
   finally:
    (a.out/'production-observation.json').write_text(json.dumps(tr,ensure_ascii=False,indent=2));persist_all()
  tr=data.get('production_observation') or {}
  data['complete_slice_pass']=bool(data.get('opening_pass') and data.get('selection_pass') and data.get('paid_pass') and data.get('completed_pass') and tr.get('exact_training_debit_pass') and tr.get('native_queue_confirmed') and tr.get('actual_spawn_pass') and tr.get('trained_selection_pass') and not data.get('terminal_runtime_hold'))
  data['normal_production_pass']=bool(data.get('opening_pass') and data.get('paid_pass') and data.get('completed_pass') and tr.get('exact_training_debit_pass') and tr.get('native_queue_confirmed') and tr.get('actual_spawn_pass') and ro['normal_spawn_before_recovery'])
  data['same_session_recovery_pass']=bool(ro.get('complete') and tr.get('actual_spawn_pass') and tr.get('trained_selection_pass'))
  data['final_runtime']=runtime_checkpoint();data['pass']=bool(data['complete_slice_pass'] and data['same_session_recovery_pass'] and not inactive(data['final_runtime']) and (data['final_runtime'].get('native') or {}).get('input_allowed') is True)
  capture_trace_once()
  persist_all()
  b.close()
except Exception as exc:
 data['failure']=repr(exc);data['pass']=False
 if page:
  try:data['runtime_stop']=runtime_checkpoint();capture_trace_once()
  except Exception as err:data['runtime_capture_error']=repr(err)
  # No screenshot/readback on a failed or held match. Keep diagnostic evidence only.
 print('HOLD',repr(exc),flush=True)
finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
