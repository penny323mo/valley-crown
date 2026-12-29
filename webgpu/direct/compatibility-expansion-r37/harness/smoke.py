#!/usr/bin/env python3
"""Cloud-only R37 qualification: one actual Timber4 opening, native matched group resource selection/tap and visible same-worker cargo. No repeat scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r37.html');p.add_argument('--match-budget',type=int,default=95);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True;a.out.mkdir(parents=True,exist_ok=True);assert 1<=a.match_budget<=240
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
data={'scope':'R37 single real Timber4 match: actual opening, trusted grouped workers selection and one direct resource tap, exact native reply/group receipt/selected actor cargo joined to actual renderer; no repeated scenario, no full match claim','steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r37-actual-profile-')

try:
 with sync_playwright() as p:
  try:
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
   # One actual trusted tap, no test-side menu automation.
   page.wait_for_function("()=>{const s=ValleyCrownEntryTitleStatus.read(),b=document.querySelector('[data-vc-r28-start]');return s.visible&&!s.pending&&s.snapshot?.state==='primary'&&b&&!b.disabled}",timeout=60000)
   # Avoid GPU readback before/deep in the match: R28 demonstrated that actual menu already.
   quick=page.locator('[data-vc-r28-start]');assert quick.count()==1 and quick.is_enabled()
   # Actual title/menu capture before the player's one entry gesture. Never
   # present this image as a playable battle or synthetic concept.
   def title_state():
    return page.evaluate("""()=>{const t=ValleyCrownEntryTitleStatus.read(),b=document.querySelector('[data-vc-r28-start]'),r=b?.getBoundingClientRect(),p=r&&[r.x+r.width/2,r.y+r.height/2],n=ValleyCrownRenderStatus.readRuntime()?.native;return {href:location.href,titleState:t.snapshot?.state,visible:t.visible,pending:t.pending,startEnabled:!!b&&!b.disabled,startHit:!!p&&document.elementFromPoint(...p)?.closest('button')===b,nativeActive:n?.active??false,viewport:[innerWidth,innerHeight]}}""")
   # R33's actual primary title Playwright screenshot timed out while waiting
   # for the compositor. Use the actual Chrome Page.captureScreenshot route,
   # bounded inside the same Playwright CDP event loop. This is a read-only
   # real compositor capture; never fabricate a fallback or open a second game.
   def actual_cdp_png(path,seconds=12):
    session=page.context.new_cdp_session(page)
    async def command():
     return await asyncio.wait_for(session._impl_obj.send(method='Page.captureScreenshot',params={'format':'png','fromSurface':True,'captureBeyondViewport':False}),seconds)
    raw=session._sync(command())
    bits=base64.b64decode(raw['data'],validate=True)
    assert bits[:8]==b'\x89PNG\r\n\x1a\n' and bits[12:16]==b'IHDR','actual CDP screenshot invalid PNG'
    w,h=struct.unpack('>II',bits[16:24]);assert (w,h)==(844,390),(w,h)
    path.write_bytes(bits)
    return {'method':'Page.captureScreenshot','bytes':len(bits),'pixel_size':[w,h],'bounded_seconds':seconds}
   # The prior R34 real title is archived; no duplicate GPU readback.
   pre=title_state()
   assert pre['visible'] and pre['titleState']=='primary' and pre['startEnabled'] and pre['startHit'] and not pre['pending'] and not pre['nativeActive'],pre
   data['title_entry_before']=pre
   data['title_entry_trusted_tap_attempted']=True
   # Strict hit check above: direct ordinary touch avoids an artificial
   # locator stability gate; the live primary title owns handling.
   quick_point=page.evaluate("""()=>{const b=document.querySelector('[data-vc-r28-start]'),r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}""")
   page.touchscreen.tap(*quick_point)
   data['title_entry_trusted_tap_sent']=True
   receipt=page.wait_for_function("()=>{const s=ValleyCrownRenderStatus.read(),ok=s.events.find(e=>e.kind==='actual-r28-quick-title-complete'),hold=s.events.find(e=>e.kind==='actual-r28-quick-title-hold');return ok||hold?{ok:!!ok,hold:hold??null,steps:s.events.filter(e=>e.kind==='actual-r28-quick-title-step')}:false}",timeout=90000,polling=250).json_value()
   data['quick_start']=receipt;data['steps']=list(receipt['steps']);print('QUICK START',json.dumps(receipt,ensure_ascii=False),flush=True)
   assert receipt['ok'] and [q['action'] for q in receipt['steps']]==['open_maps','open_civic','open_crossroads','new','new_variant'],receipt
   # Third outcome is a first-class startup state, not a failure or implicit
   # game-ready. The launcher's actual same-hold handoff owns this signal.
   # Poll the narrow health view; clone the full immutable diagnostic only once.
   ready_pred="""()=>{const h=window.ValleyCrownRenderStatus?.readRuntime?.();return !!(h?.started||h?.fatal||h?.startupRecoveryPending)}"""
   def startup_summary():
    return page.evaluate("""()=>{const h=window.ValleyCrownRenderStatus?.readRuntime?.(),st=window.ValleyCrownRenderStatus?.readMatch?.(),s=window.ValleyCrownRenderStatus?.read(),n=st?.native,d=st?.displayed,e=s?.evidence;return {started:h?.started,fatal:h?.fatal,loading:h?.loading,message:h?.message,startupRecoveryPending:h?.startupRecoveryPending??s?.startupRecoveryPending??null,errors:s?.errors,actualStartupStages:s?.actualStartupStages,events:s?.events?.filter(e=>['new','actual-native-session','actual-owned-pause','actual-matched-compatibility-visible-frame','actual-owned-resume','actual-new-static-game-ready'].includes(e.kind)||/startup|recovery|hold|preload|asset|initial|timing/i.test(e.kind)).slice(-70),native:n&&{tick:n.tick,session:n.session,sequence:n.sequence,active:n.active,paused:n.paused,input_allowed:n.input_allowed,actors:n.actors?.length,bank:n.hud?.bank,state:n.hud?.lifecycle_state,lifecycle_commands:n.hud?.lifecycle_commands,recovery:n.native_viewport_recovery},displayed:d&&{session:d.session,tick:d.tick,sequence:d.sequence,recovery:d.native_viewport_recovery},recoveryResume:st?.recoveryResume,ownedPause:h?.ownedPause,actualRenderDiagnostics:h?.actualR28RenderDiagnostics,startupDiagnostics:h?.startupDiagnostics??s?.startupDiagnostics??null,evidence:e&&{status:e.status,backend:e.actual_backend,sequence:e.sequence,draws:e.draws,missing:e.missing},requests:st?.requests?.slice(-8),replies:st?.replies?.slice(-8)}}""")
   try:
    page.wait_for_function(ready_pred,timeout=160000,polling=500)
   except TimeoutError as exc:
    data['startup_wait_error']=repr(exc)
   result=startup_summary()
   data['initial_startup_observation']=result
   (a.out/'receipt.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
   print('ACTUAL STARTUP OBSERVATION',json.dumps(result,ensure_ascii=False),flush=True)

   def runtime_checkpoint():
    return page.evaluate("""()=>{const s=window.ValleyCrownRenderStatus?.readRuntime(),n=s?.native;return s&&{started:s.started,fatal:s.fatal,message:s.message,errors:s.errors,actualNativeFallback:s.actualNativeFallback,safeRecoveryEvidence:s.safeRecoveryEvidence,actualRenderDiagnostics:s.actualR28RenderDiagnostics,heldRecoveryState:s.heldRecoveryState,recoveryResume:s.recoveryResume,actualR30Trace:s.actualR30Trace,ownedPause:s.ownedPause,startupRecoveryPending:s.startupRecoveryPending??null,startupDiagnostics:s.startupDiagnostics??null,native:n&&{tick:n.tick,sequence:n.sequence,session:n.session,paused:n.paused,active:n.active,input_allowed:n.input_allowed,lifecycle:n.hud?.lifecycle_state,recovery:n.native_viewport_recovery,drawBudget:n.native_draw_budget},displayed:s.displayed&&{tick:s.displayed.tick,sequence:s.displayed.sequence,paused:s.displayed.paused},events:s.events.filter(e=>/fault|recovery|fallback|hold|lease|error|diagnostic/i.test(e.kind)).slice(-24),last:s.events.slice(-8).map(({kind,ms,session,tick,sequence,error,reason})=>({kind,ms,session,tick,sequence,error,reason}))}}""")
   deadline=time.monotonic()+90 # separate single startup recovery bound; match budget resets only after actual ready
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
    return (n or {}).get('active') is True and (n or {}).get('paused') is True and (n or {}).get('input_allowed') is False and (n or {}).get('lifecycle')=='paused' and r.get('profile')=='r29-viewport-safe-resume-v1' and r.get('hold') is True and r.get('actual_paused') is True and r.get('actual_hold_tick')==(n or {}).get('tick')==r.get('actual_tick') and r.get('actual_native_battle_attached') is True and r.get('actual_viewport_disable_3d') is True and r.get('actual_old_battle_fallback_forbidden') is True and r.get('automatic_save') is False and r.get('automatic_return') is False and isinstance((n or {}).get('session'),int) and n['session']>0 and isinstance(r.get('generation'),int) and r['generation']>0 and isinstance(r.get('challenge_sequence'),int) and r['challenge_sequence']>=0 and isinstance(n.get('sequence'),int) and n['sequence']>=r['challenge_sequence'] and isinstance(r.get('actual_model_identity'),str) and r['actual_model_identity'].lstrip('-').isdigit() and r['actual_model_identity']!='0'
   def hold_identity(n):
    r=(n or {}).get('recovery') or {}
    return {'session':n.get('session'),'tick':n.get('tick'),'generation':r.get('generation'),'model_identity':r.get('actual_model_identity'),'challenge_sequence':r.get('challenge_sequence')}
   def same_frozen_model(a,b):
    return all(a.get(k)==b.get(k) for k in ('session','tick','model_identity'))
   def fresh_hold(n,original,previous):
    if not held(n):return False
    now=hold_identity(n)
    return same_frozen_model(now,original) and (now['generation']==previous['generation'] and now['challenge_sequence']==previous['challenge_sequence'] or now['generation']>previous['generation'] and now['challenge_sequence']>=previous['challenge_sequence'])
   def inactive(q):
    n=(q or {}).get('native') or {}
    return q is None or q.get('fatal') or q.get('actualNativeFallback') or (n.get('recovery') or {}).get('hold') or n.get('paused') or not n.get('active')
   def native_hold_state():
    # Read exact native authority + currently visible recovery UI; no control
    # call, source mutation or inferred renderer-ready state.
    return page.evaluate("""()=>{const st=ValleyCrownRenderStatus.readMatch(),n=st.native,d=st.displayed,r=n?.native_viewport_recovery,b=document.querySelector('button[data-r30-resume]');const rect=b?.getBoundingClientRect(),point=rect&&[rect.x+rect.width/2,rect.y+rect.height/2],visible=b&&(!b.hidden)&&rect.width>0&&rect.height>0&&getComputedStyle(b).visibility==='visible'&&getComputedStyle(b).display!=='none'&&document.visibilityState==='visible'&&document.elementFromPoint(...point)?.closest('button')===b;const own=n?.actors?.filter(q=>q.seat===n.seat).map(q=>({id:q.id,kind:q.kind,hp:q.hp,cell:q.cell,world:q.world}));const sites=n?.sites?.filter(q=>q.owner===n.seat).map(q=>({id:q.id,kind:q.kind,cell:q.cell,done:q.done,hp:q.hp}));return {native:n&&{session:n.session,tick:n.tick,sequence:n.sequence,paused:n.paused,active:n.active,input_allowed:n.input_allowed,lifecycle:n.hud?.lifecycle_state,recovery:r},world:n&&{bank:n.hud?.bank,actors:own,sites},displayed:d&&{session:d.session,tick:d.tick,sequence:d.sequence,paused:d.paused,recovery:d.native_viewport_recovery},resume:st.recoveryResume??null,actualReadyButton:!!visible&&!b.disabled,buttonPoint:visible?point:null,started:st.started,startupRecoveryPending:st.startupRecoveryPending??null,tokenRows:n?.hud?.lifecycle_commands?.filter(q=>q.action==='resume_external_renderer')??[],requests:st.requests?.slice(-10),replies:st.replies?.slice(-10),fatal:st.fatal,actualNativeFallback:st.actualNativeFallback}}""")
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
    assert fresh_hold(f['native'],original,original) and fresh_hold(g['native'],original,hold_identity(f['native'])),{'actual_hold_identity_changed': [f,g]}
    assert f['world']==g['world'],{'held_world_changed':True}
    ro['freeze_observation']={'first_native':f['native'],'second_native':g['native'],'world_exact_equal':True,'bank':g['world']['bank'],'own_actor_ids':[x['id'] for x in g['world']['actors']],'own_site_ids':[x['id'] for x in g['world']['sites']]}
    if trigger=='controlled_external_RAF_delay':
     ro['fault_delay_released']=page.evaluate('()=>window.__vcR30ControlledRAF.release()')
     assert ro['fault_delay_released']['withheld']>0 and ro['fault_delay_released']['starts']==ro['fault_delay_released']['stops']==1,ro['fault_delay_released']
    persist_all()
    # Wait for the genuine per-generation renderer receipt AND native READY
    # token. The held-only draw may advance sequence but not held model tick.
    # Native validates a 3s sample window; make exactly one immediate tap.
    until=min(deadline,time.monotonic()+50);ready=None;fresh=hold_identity(g['native']);ro['observed_hold_challenges']=[original,fresh] if fresh!=original else [original]
    while time.monotonic()<until:
     # Native may renew its own challenge before ANY tap. Keep the same frozen
     # model/tick/session and demand a valid exact current-generation receipt.
     h=runtime_checkpoint();hn=h.get('native') or {}
     assert not h.get('fatal') and fresh_hold(hn,original,fresh),{'recovery_left_same_hold':h}
     now=hold_identity(hn)
     if now!=fresh:ro['observed_hold_challenges'].append(now);fresh=now
     if not (h.get('recoveryResume') or {}).get('ready'):
      page.wait_for_timeout(200);continue
     k=native_hold_state();n=k['native'] or {};r=n.get('recovery') or {}
     assert not k.get('fatal') and fresh_hold(n,original,fresh),{'recovery_left_same_hold':k}
     now=hold_identity(n)
     if now!=fresh:ro['observed_hold_challenges'].append(now);fresh=now
     receipt=(k.get('resume') or {}).get('receipt') or {};rows=k['tokenRows']
     matches=(r.get('resume_ready') is True and k['actualReadyButton'] and len(rows)==1 and
        rows[0]['token'].endswith(':generation:'+str(r['generation'])) and
        receipt.get('generation')==r['generation'] and receipt.get('session')==n['session'] and
        receipt.get('model_identity')==r['actual_model_identity'] and receipt.get('tick')==n['tick'] and
        isinstance(receipt.get('sequence'),int) and r['challenge_sequence']<=receipt['sequence']<=n['sequence'] and
        isinstance(receipt.get('heartbeat'),int) and receipt['heartbeat']>0 and
        (k.get('displayed') or {}).get('session')==n['session'] and (k.get('displayed') or {}).get('tick')==n['tick'] and (k.get('displayed') or {}).get('sequence',-1)>=receipt['sequence'] and
        ((k.get('displayed') or {}).get('recovery') or {}).get('generation')==r['generation'] and ((k.get('displayed') or {}).get('recovery') or {}).get('actual_model_identity')==r['actual_model_identity'] and ((k.get('displayed') or {}).get('recovery') or {}).get('challenge_sequence')==r['challenge_sequence'])
     if matches:ready=k;break
     page.wait_for_timeout(160)
    assert ready,{'no_actual_recovery_ready':native_hold_state(),'runtime':runtime_checkpoint()}
    assert ready['world']==g['world'],{'held_model_mutated_during_real_renderer_draw':True}
    ro['ready']=ready;ro['actual_resume_token']=ready['tokenRows'][0]['token'];ro['tapped_hold_identity']=hold_identity(ready['native'])
    prior=max([0]+[row.get('request_id',0) for row in (ready.get('requests') or [])+(ready.get('replies') or [])])
    # The read above confirmed the actual visible enabled button and center hit.
    # Native READY may expire in 3s; no locator retry or extra diagnostic before dispatch.
    assert ready.get('buttonPoint') and len(ready['buttonPoint'])==2, 'Missing current trusted recovery hit point'
    ro['trusted_resume_tap_attempted']=True;persist_all()
    page.touchscreen.tap(*ready['buttonPoint'])
    ro['trusted_resume_tap_sent']=True;persist_all()
    # No calls into native or manual unpause; pass only actual matching native
    # lifecycle reply and actual later tick on same world/session.
    until=min(deadline,time.monotonic()+30);ack=None;resumed=None
    while time.monotonic()<until:
     k=native_hold_state();n=k['native'] or {};r=n.get('recovery') or {}
     rq=next((x for x in k.get('requests') or [] if x.get('request_id',0)>prior and x.get('action')=='resume_external_renderer' and x.get('token')==ro['actual_resume_token']),None)
     if rq:
      ack=next((x for x in k.get('replies') or [] if x.get('request_id')==rq['request_id'] and x.get('session')==original['session']),None) or ack
      if ack:
       ro['native_resume_request']=rq;ro['native_resume_reply']=ack
       assert ack.get('accepted') is True and ack.get('reason')=='same_native_renderer_resume',ack
     ui_ack=(k.get('resume') or {}).get('lastAck') or {}
     renderer_released=bool(ack and ui_ack.get('request_id')==ack['request_id'] and ui_ack.get('accepted') is True and ui_ack.get('rendererReleased') is True and ui_ack.get('session')==original['session'] and ui_ack.get('generation')==ro['tapped_hold_identity']['generation'] and ui_ack.get('model_identity')==original['model_identity'] and ui_ack.get('heldTick')==original['tick'])
     if renderer_released and (trigger!='natural_startup_hold' or k.get('started') is True) and n.get('session')==original['session'] and r.get('actual_model_identity')==original['model_identity'] and n.get('active') and n.get('input_allowed') and not n.get('paused') and r.get('hold') is False and n.get('tick',-1)>original['tick']+1 and (k.get('displayed') or {}).get('session')==original['session'] and (k.get('displayed') or {}).get('tick',-1)>original['tick'] and not k.get('actualNativeFallback'):
       resumed=k;break
     if k.get('fatal'):raise RuntimeError('fatal after one trusted recovery tap')
     if ack and r.get('hold') is True and r.get('generation')!=ready['native']['recovery']['generation']:
       raise RuntimeError('Second native hold after one resume; no retry')
     page.wait_for_timeout(200)
    assert resumed,{'same_session_progress_not_proven':native_hold_state(),'resume_reply':ack}
    ro['resumed']=resumed;ro['complete']=True;persist_all()
    print('REAL WATCHDOG RECOVERY',json.dumps({'trigger':trigger,'held_tick':original['tick'],'resumed_tick':resumed['native']['tick'],'session':original['session'],'model':original['model_identity'],'generation':ready['native']['recovery']['generation'],'request_id':ack['request_id']},ensure_ascii=False),flush=True)
    return runtime_checkpoint()
   # Startup waits for actual renderer handoff OR ordinary ready. A verified
   # first hold needs the same UI recovery flow before asserting started.
   if result.get('startupRecoveryPending') and not result.get('fatal') and not result.get('started'):
    initial=runtime_checkpoint()
    data['startup_recovery_initial_checkpoint']=initial;persist_all()
    startup_pending=result['startupRecoveryPending'];startup_native=initial.get('native') or {}
    assert isinstance(startup_pending,dict) and fresh_hold(startup_native,startup_pending,startup_pending),{'startup_signal_without_same_native_hold':initial,'startup_pending':startup_pending}
    recover_once('initial matched startup frame','natural_startup_hold',initial)
   result=startup_summary();data['result']=result;persist_all()
   stamps={e['kind']:e['ms'] for e in (result.get('events') or []) if 'ms' in e}
   if all(k in stamps for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready')):
    t,n,f,r=(stamps[k] for k in ('new','actual-native-session','actual-matched-compatibility-visible-frame','actual-new-static-game-ready'))
    data['tap_to_battle']={'title_to_native_seconds':(n-t)/1000,'native_to_first_frame_seconds':(f-n)/1000,'title_to_ready_seconds':(r-t)/1000,'cloud_swiftshader_only':True}
   print('ACTUAL STARTUP FINAL',json.dumps(result,ensure_ascii=False),flush=True)
   if not result.get('started') or result.get('fatal') or (result.get('evidence') or {}).get('backend')!='webgl2':
    data['startup_failure_native_observation']=result
    capture_trace_once();persist_all()
   assert result.get('started') is True and not result.get('fatal') and (result.get('evidence') or {}).get('backend')=='webgl2',result
   deadline=time.monotonic()+a.match_budget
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
   def wait_native(expression,arg=None,timeout=12000,polling=500,compact=False):
    check_playable('before native wait')
    left=int(1000*(deadline-time.monotonic()))
    if left<=0:raise RuntimeError('single-match wall budget exceeded')
    # The client snapshot is read only; no bridge requests, no state injection.
    # Reuse the one immutable status copy per polling turn to avoid redundant structured clones.
    expression=expression.replace('window.ValleyCrownRenderStatus.read()','__vcStatus').replace('ValleyCrownRenderStatus.read()','__vcStatus')
    guard="""async (arg)=>{const __vcStatus=window.ValleyCrownRenderStatus?.readMatch(),n=__vcStatus?.native; if(__vcStatus?.fatal||__vcStatus?.actualNativeFallback||n?.native_viewport_recovery?.hold||n?.paused||n?.active===false)return {__vcWatchHold:true}; return await (EXPR)(arg)}""".replace('EXPR',expression)
    if compact:guard=guard.replace('window.ValleyCrownRenderStatus?.readMatch()', '(window.ValleyCrownRenderStatus?.readActionProbe?.()??window.ValleyCrownRenderStatus?.readMatch())')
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
    before=page.evaluate("()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;return {native:{session:n.session,tick:n.tick,sequence:n.sequence,selection:n.hud.selected,facility:n.hud.facility},displayed:{session:d.session,tick:d.tick,sequence:d.sequence,camera:d.view,actors:d.actors.map(q=>({id:q.id,kind:q.kind,cell:q.cell,world:q.world,mode:q.mode,selected:q.selected,seat:q.seat,has_cargo:q.has_cargo,cargo_amount:q.cargo_amount,cargo_material:q.cargo_material})),sites:d.sites.map(q=>({id:q.id,kind:q.kind,cell:q.cell,done:q.done,selected:q.selected})),selection:d.hud.selected},render:{backend:e.actual_backend,sequence:e.sequence,missing:e.missing}}}")
    capture_method=actual_cdp_png(a.out/name,seconds=min(8,left/1000))
    q=runtime_checkpoint()
    cp={'before':before,'after':{'native':q.get('native'),'displayed':q.get('displayed')},'active_after':not inactive(q),'actual_screenshot':True,'capture':capture_method}
    if inactive(q):
     diag='diagnostic-'+name;(a.out/name).rename(a.out/diag)
     data.setdefault('actual_capture_checkpoints',{})[diag]=cp;persist_all()
     raise RuntimeError('Actual game capture ended in hold; labelled diagnostic only')
    data.setdefault('actual_capture_checkpoints',{})[name]=cp;persist_all()
    print('CAPTURE',name,before['displayed']['tick'],q['native']['tick'],flush=True)
    return q
   data['runtime_pre_capture']=check_playable('first matched frame')
   start_tick=data['runtime_pre_capture']['native']['tick']
   wait_native('tick=>ValleyCrownRenderStatus.read().native.tick>=tick+4',arg=start_tick,timeout=22000,polling=750,compact=True)
   data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR28Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R29")||k.includes("R31")||k.includes("R32")||k.includes("R33")||k.includes("R34")||k.includes("R35")||k.includes("R36")||k.includes("R37")))}}""")
   data['runtime_post_opening']=check_playable('opening after actual native advancement; no readback')
   data['opening_pass']=True;persist_all()
   try:capture('actual-r37-opening.png')
   except Exception as exc:data['opening_capture_error']=repr(exc);persist_all()
   check_playable('after opening screenshot')

   # R37: a single actual selection and one actual native resource tap.
   # Do not issue additional gameplay commands. All aims and records are
   # read-only current native/displayed snapshots, not a forced job or clock.
   group=data['gather_observation']={'attempted':True,'selection_pass':False,'native_gather_ack_pass':False,'r36_group_receipt_pass':False,'new_native_matching_cargo_pass':False,'actual_visible_cargo_pass':False,'single_worker_fallback':False}
   def persist_group():
    path=a.out/'gather-action.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(group,ensure_ascii=False,separators=(',',':')));tmp.replace(path)
   def within_budget(seconds):return min(deadline,time.monotonic()+seconds)
   # Common projection agrees with native select_rectangle's +.52m actor
   # anchor and native world logical point. The actual visible canvas and
   # BOTH cameras' current input exclusions must admit the physical point.
   common_js="""
    const api=ValleyCrownRenderStatus,st=api.readMatch(),n=st.native,d=st.displayed,e=st.evidence,c=document.querySelector('canvas.vc-world');
    if(!c||st.fatal||st.actualNativeFallback||!n?.active||!d?.active||!n.input_allowed||!d.input_allowed||n.paused||d.paused||n.native_viewport_recovery?.hold||d.native_viewport_recovery?.hold||n.hud.pending||d.hud.pending||n.hud.rally===true||d.hud.rally===true||n.session!==d.session||e?.sequence!==d.sequence||e?.session!==d.session||e?.actual_backend!=='webgl2'||e?.missing?.length)return false;
    const v=d.view,nv=n.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect,ratio=w/h,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
    if(!(r.width>0&&r.height>0)||Math.abs(v.orthographic_size-nv.orthographic_size)>1e-5||!v.position.every((z,i)=>Math.abs(z-nv.position[i])<1e-4)||!v.basis.every((u,i)=>u.every((z,j)=>Math.abs(z-nv.basis[i][j])<1e-5))||!v.logical_rect.every((z,i)=>Math.abs(z-nv.logical_rect[i])<1e-4))return false;
    const finite=Number.isFinite,sort=xs=>xs.slice().sort((a,b)=>a-b),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),equalPos=(a,b)=>a?.length===3&&b?.length===3&&a.every((z,i)=>Math.abs(z-b[i])<.002),distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
    const project=pos=>{const diff=pos.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((q,z,i)=>q+z*diff[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
    const logical=pt=>[x+(pt[0]-r.left)*w/r.width,y+(pt[1]-r.top)*h/r.height];
    const hit=pt=>{const [px,py]=pt,[lx,ly]=logical(pt);if(!pt.every(finite)||px<r.left+2||py<r.top+2||px>=r.right-2||py>=r.bottom-2||px<1||py<1||px>=innerWidth-1||py>=innerHeight-1||document.elementFromPoint(px,py)!==c)return false;return ![...n.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect),...d.hud.world_input_exclusions,...d.hud.commands.map(q=>q.rect)].some(([xx,yy,W,H])=>lx>=xx&&lx<xx+W&&ly>=yy&&ly<yy+H)};
    const current=(s,cell)=>{const t=s.terrain,i=(cell[1]+t.radius)*t.width+cell[0]+t.radius;return cell.length===2&&cell.every(Number.isSafeInteger)&&cell.every(q=>Math.abs(q)<t.radius)&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i])};
    const row=a=>({id:a.id,seat:a.seat,team:a.team,kind:a.kind,mode:a.mode,has_cargo:a.has_cargo,cargo_amount:a.cargo_amount,cargo_material:a.cargo_material,selected:a.selected,cell:a.cell,world:a.world,clip:a.visual?.clip??null});
    const visible=a=>e.actors?.some(q=>q.id===a.id&&q.kind===a.kind&&equalPos(q.position,a.world));
    const anchor=a=>project([a.world[0],a.world[1]+.52,a.world[2]]),own=(s,a)=>a.seat===s.seat&&a.hp>0&&current(s,a.cell),empty=a=>a.kind==='worker'&&a.has_cargo===false&&a.cargo_amount===0&&a.mode!=='build'&&a.mode!=='depot_build';
    const pair=q=>{const p=n.actors.find(z=>z.id===q.id);return p&&own(n,p)&&p.kind===q.kind&&p.mode===q.mode&&p.has_cargo===q.has_cargo&&p.cargo_amount===q.cargo_amount&&p.cargo_material===q.cargo_material?{displayed:{...row(q),point:anchor(q)},native:{...row(p),point:anchor(p)}}:null};
    const priorRequest=Math.max(0,...st.requests.map(q=>q.request_id??0),...st.replies.map(q=>q.request_id??0));
    const meta={session:n.session,tick:n.tick,sequence:n.sequence,displayedTick:d.tick,displayedSequence:d.sequence,priorRequest,renderSequence:e.sequence,canvas:[r.left,r.top,r.width,r.height],camera:v};
   """
   # A rectangle plans for two own workers, including the best possible
   # empty idle/non-gatherer. Add modest motion margins to match both current
   # actor positions; don't manufacture a worker by assuming its old tile.
   selection_expression="""()=>{COMMON
    const pairs=d.actors.filter(q=>own(d,q)&&visible(q)).map(pair).filter(Boolean);
    const all=d.actors.filter(q=>own(d,q)).map(q=>({id:q.id,kind:q.kind,point:anchor(q)}));
    const nativeAll=n.actors.filter(q=>own(n,q)).map(q=>({id:q.id,kind:q.kind,point:anchor(q)}));
    const workers=pairs.filter(q=>q.displayed.kind==='worker'&&hit(q.displayed.point)&&hit(q.native.point));
    const candidates=[];
    const activePair=q=>empty(q.displayed)&&empty(q.native),fresh=q=>activePair(q)&&!['gather','build','depot_build'].includes(q.native.mode);
    const inRect=(z,L,T,R,B)=>z.point[0]>=L&&z.point[0]<R&&z.point[1]>=T&&z.point[1]<B;
    for(let i=0;i<workers.length;i++)for(let j=i+1;j<workers.length;j++)for(const margin of [12,17,23,30]){
     const first=workers[i],second=workers[j],xy=[first.displayed.point,first.native.point,second.displayed.point,second.native.point];
     const L=Math.min(...xy.map(q=>q[0]))-margin,R=Math.max(...xy.map(q=>q[0]))+margin,T=Math.min(...xy.map(q=>q[1]))-margin,B=Math.max(...xy.map(q=>q[1]))+margin;
     if(Math.hypot(R-L,B-T)<24)continue;
     const ds=sort(all.filter(z=>inRect(z,L,T,R,B)).map(z=>z.id)),ns=sort(nativeAll.filter(z=>inRect(z,L,T,R,B)).map(z=>z.id));
     if(!same(ds,ns)||ds.length<2)continue;
     const picked=pairs.filter(q=>ds.includes(q.native.id));if(picked.length!==ds.length)continue;
     const w=picked.filter(q=>q.native.kind==='worker');if(w.length<2||!w.some(activePair))continue;
     const vacant=w.filter(activePair).length,ready=w.filter(fresh).length,military=picked.length-w.length;
     // Native resource commands (not military ground) are easier to isolate
     // in worker-only groups. Prefer robust margins over a tiny exact box.
     for(const [start,end] of [[[L,T],[R,B]],[[R,B],[L,T]],[[L,B],[R,T]],[[R,T],[L,B]]]){
      if(!hit(start)||!hit(end))continue;
      const score=ready*1e5+vacant*1e3+w.length*30-military*300-Math.hypot(R-L,B-T)*.25-Math.abs(margin-17)*2;
      candidates.push({...meta,type:'box',start,end,expected:picked,expected_ids:ds,expected_workers:w.map(q=>q.native.id),fresh_ids:w.filter(fresh).map(q=>q.native.id),score});
     }
    }
    candidates.sort((a,b)=>b.score-a.score);if(candidates[0])return candidates[0];
    // Honest single-worker fallback BEFORE any touch: only a proven hit
    // against an empty, current displayed/native actor outside overlapping taps.
    const solo=workers.filter(activePair).filter(q=>nativeAll.every(z=>z.id===q.native.id||distance(z.point,q.native.point)>13)&&all.every(z=>z.id===q.displayed.id||distance(z.point,q.displayed.point)>13)&&distance(q.displayed.point,q.native.point)<2).sort((a,b)=>Number(fresh(b))-Number(fresh(a))||a.native.id-b.native.id)[0];
    return solo?{...meta,type:'tap',point:solo.displayed.point,expected:[solo],expected_ids:[solo.native.id],expected_workers:[solo.native.id],fresh_ids:fresh(solo)?[solo.native.id]:[]}:false;
   }""".replace('COMMON',common_js)
   def poll_aim(expression,arg=None,seconds=12,allow_solo=False):
    until=within_budget(seconds);fallback=None
    while time.monotonic()<until:
     q=page.evaluate(expression,arg)
     if q:
      if not allow_solo or q.get('type')=='box':return q
      fallback=q
      # A viable single tap is narrower than the R36 group feature. Give
      # a few seconds for a reachable group; avoid a stale single aim.
      if until-time.monotonic()<3:return q
     h=page.evaluate("()=>{const s=ValleyCrownRenderStatus.readActionProbe();return {fatal:s.fatal,fallback:s.actualNativeFallback,native:s.native}}")
     if h['fatal'] or h['fallback'] or (h.get('native') or {}).get('paused'):break
     page.wait_for_timeout(min(500,max(30,int((until-time.monotonic())*1000))))
    # Never dispatch an old solo aim from a previous camera frame.
    if allow_solo and fallback and time.monotonic()<deadline:
     q=page.evaluate(expression,arg)
     if q:return q
    raise RuntimeError('No admitted physical aim within the single-match bound')
   selection=group['selection_aim']=poll_aim(selection_expression,seconds=9,allow_solo=True);persist_group();persist_all()
   group['selection_action_attempted']=True;group['single_worker_fallback']=selection['type']=='tap';persist_group()
   if selection['type']=='box':
    # CDP native touch input, not JS dispatchEvent or direct bridge command.
    # The two moves latch the real one-finger rectangle; no screenshot during
    # the held pointer because readback could stall the GPU/heartbeat.
    cdp=b.new_cdp_session(page)
    def point(v):return {'x':v[0],'y':v[1],'id':1,'radiusX':3,'radiusY':3,'force':1}
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(selection['start'])]})
    try:
     for f in [.60,1.0]:
      v=[q+(z-q)*f for q,z in zip(selection['start'],selection['end'])]
      cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[point(v)]})
    finally:cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
   else:page.touchscreen.tap(*selection['point'])
   group['selection_action_sent']=True;persist_group()
   # Capture raw response BEFORE any active/hold guard. Both the raw native
   # reply and its independent R36 group UI receipt are kept, including parser
   # mismatch. The read-only action probe's bounded history contains both.
   action_expression="""a=>{const api=ValleyCrownRenderStatus,s=api.readActionProbe(a.priorRequest),n=s.native,d=s.displayed,e=s.evidence,req=s.requests.find(r=>r.type===a.type&&r.request_id>a.priorRequest),ack=req&&s.replies.find(q=>q.request_id===req.request_id&&q.session===a.session);const group=req&&s.requests.find(r=>r.type==='r36-group-gather-receipt'&&r.request_id===req.request_id&&r.session===a.session);const foot=[...document.querySelectorAll('[data-r36-group-task]')].map(el=>{let row=null;try{row=JSON.parse(el.dataset.r36GroupTask)}catch{}return {hidden:el.hidden,text:el.innerText,mode:row,visible:!el.hidden&&el.getBoundingClientRect().width>0&&el.getBoundingClientRect().height>0}});return {native:n,displayed:d,render:e,fatal:s.fatal,actualNativeFallback:s.actualNativeFallback,requests:s.requests,replies:s.replies,request:req??null,reply:ack??null,groupReceipt:group??null,footer:foot}}"""
   def read_action_observation(aim):return page.evaluate(action_expression,aim)
   def await_ack(aim,label,seconds=12):
    until=within_budget(seconds);samples=[];group[label+'_samples']=samples
    while True:
     q=read_action_observation(aim);samples.append(q)
     group[label+'_latest']=q
     if q['request']:group[label+'_raw_request']=q['request']
     if q['reply']:group[label+'_raw_reply']=q['reply'];persist_group();return q
     persist_group()
     if time.monotonic()>=until:break
     page.wait_for_timeout(min(350,max(25,int((until-time.monotonic())*1000))))
    raise RuntimeError('No exact native reply for '+label+'; no repeated gesture')
   sel_ack=await_ack(selection,'selection');group['selection_ack']=sel_ack;persist_group()
   sr,sp=sel_ack['request'],sel_ack['reply']
   assert sp['accepted'] is True and sr['request_id']==sp['request_id'] and sr['session']==sp['session']==selection['session'],sel_ack
   selected=sorted(sp.get('selected') or [])
   assert selected,{'native_box_or_single_tap_selected_nothing':sel_ack}
   group['actual_selected_ids']=selected;group['selection_projection_matches']=selected==selection['expected_ids'];persist_group()
   # Real selection may differ from prospective rectangle if actors move
   # during the trusted input. Do not substitute the projected IDs; target
   # phase admits only the actual selected current displayed/native workers.
   target_expression="""({ids,actualOpeningMaterials})=>{COMMON
    if(n.hud.facility!==-1||d.hud.facility!==-1||!same(sort(n.hud.selected),ids)||!same(sort(d.hud.selected),ids))return false;
    const matched=d.actors.filter(q=>ids.includes(q.id)&&own(d,q)&&q.selected&&visible(q)).map(pair).filter(q=>q&&q.native.selected);if(matched.length!==ids.length)return false;
    const workers=matched.filter(q=>q.native.kind==='worker'),eligible=workers.filter(q=>empty(q.displayed)&&empty(q.native));if(!eligible.length)return false;
    const all=[...d.actors.filter(q=>q.hp===undefined||q.hp>0).map(q=>anchor(q)),...n.actors.filter(q=>q.hp===undefined||q.hp>0).map(q=>anchor(q))];
    const near=(p,points)=>Math.min(Infinity,...points.map(q=>distance(p,q)));
    const targets=[];
    for(const stock of d.stocks){
     if(stock.owner!==d.seat||stock.left<=0||![0,1,2].includes(stock.kind)||!current(d,stock.cell))continue;
     const live=n.stocks.find(q=>q.id===stock.id&&q.owner===n.seat&&q.kind===stock.kind&&q.left>0&&same(q.cell,stock.cell)&&equalPos(q.world,stock.world)&&current(n,q.cell));if(!live)continue;
     const p=project(stock.world);if(!hit(p)||near(p,all)<17)continue;
     const keepNear=[...d.keeps,...n.keeps].some(q=>q.alive!==false&&Math.hypot(q.cell[0]-stock.cell[0],q.cell[1]-stock.cell[1])<=8||q.alive!==false&&distance(p,project([q.world[0],q.world[1]+2,q.world[2]]))<32);
     if(keepNear)continue;
     if([...d.sites,...n.sites].some(q=>q.footprint?.some(c=>Math.hypot(c[0]-stock.cell[0],c[1]-stock.cell[1])<2)||distance(p,project([q.world[0],q.world[1]+1,q.world[2]]))<21))continue;
     // A previously empty non-gatherer creates the strongest causal test.
     // An empty gatherer with a different actually seen opening cargo
     // material is next. No known prior material is labelled UNKNOWN.
     const fresh=eligible.filter(q=>!['gather','build','depot_build'].includes(q.native.mode));
     const changed=eligible.filter(q=>actualOpeningMaterials[q.native.id]!==undefined&&actualOpeningMaterials[q.native.id]!==stock.kind);
     const from=eligible.map(q=>({actor_id:q.native.id,dist:Math.hypot(stock.world[0]-q.native.world[0],stock.world[2]-q.native.world[2])})).sort((a,b)=>a.dist-b.dist);
     if(from[0].dist>14)continue;
     // Choose a near resource (high likelihood of one observed cargo cycle),
     // preference for distinct material only when it was actually observed.
     const score=fresh.length*2000+changed.length*120-from[0].dist*10-(from[1]?.dist??from[0].dist)*.4;
     targets.push({...meta,type:'tap',stock:{id:stock.id,kind:stock.kind,owner:stock.owner,cell:stock.cell,world:stock.world,left:stock.left,nativeLeft:live.left},point:p,logicalPoint:logical(p),matched,selected:ids,eligible:eligible.map(q=>q.native.id),fresh_ids:fresh.map(q=>q.native.id),different_prior_material_ids:changed.map(q=>q.native.id),distance_m:from,score});
    }
    targets.sort((a,b)=>b.score-a.score);return targets[0]||false;
   }""".replace('COMMON',common_js)
   opening_materials={}
   # This is actual seen opening material, not a private native job/goal.
   for actor in data.get('opening',{}).get('actors',[]):
    cr=(actor.get('pose') or {}).get('actualR35NativeCargo')
    if cr and cr.get('amount',0)>0:opening_materials[str(cr['actor_id'])]=cr['material']
   # Also consume only actually sampled opening actor cargo at the capture;
   # actor IDs/world are own visible native snapshot rows.
   for actor in data.get('actual_capture_checkpoints',{}).get('actual-r37-opening.png',{}).get('before',{}).get('displayed',{}).get('actors',[]):
    if actor.get('seat')==0 and actor.get('kind')=='worker' and actor.get('has_cargo') is True and actor.get('cargo_amount',0)>0:opening_materials[str(actor['id'])]=actor['cargo_material']
   aim=group['target_aim']=poll_aim(target_expression,{'ids':selected,'actualOpeningMaterials':opening_materials},seconds=12);persist_group()
   selected_workers=[q['native'] for q in aim['matched'] if q['native']['kind']=='worker'];worker_ids=[q['id'] for q in selected_workers]
   group['selection_pass']=True;group['selected_worker_ids']=worker_ids;group['selection_native_displayed_matched']=True;group['selected_at_least_two_workers']=len(worker_ids)>=2
   group['single_worker_fallback']=len(worker_ids)==1;group['eligible_worker_ids']=aim['eligible'];group['pre_order_matched_workers']=aim['matched'];group['actual_prior_observed_material_only']=opening_materials
   group['target_kind']=['food','wood','iron'][aim['stock']['kind']];group['target_stock_id']=aim['stock']['id'];group['group_task_expected']=len(selected)>=2 and len(worker_ids)>=1;persist_group();persist_all()
   # The aim above is immediately before the single trusted resource tap.
   # No extra deck interaction, synthetic assignment, repeated command, or
   # auto-economy bank assertion.
   group['resource_tap_attempted']=True;persist_group();page.touchscreen.tap(*aim['point']);group['resource_tap_sent']=True;persist_group()
   actual=await_ack(aim,'gather');group['actual_resource_ack']=actual;persist_group();persist_all()
   req,ack=actual['request'],actual['reply'];kind=aim['stock']['kind']
   exact_status=ack.get('native_status');group['actual_native_status']=exact_status
   labels=['村民已出發採集糧食。','村民已出發採集木材。','村民已出發採集鐵礦。']
   point_distance=math.hypot(*[q-z for q,z in zip(req.get('at',[-1,-1]),aim['logicalPoint'])])
   group['logical_target_residual_px']=point_distance;group['actual_native_worker_reply']=ack.get('own_selected_workers')
   no_actor_intent=not any(req.get(k) for k in ('touch_actor_intent','military_ground_intent','hostile_contact_r28'))
   correct_selection=sorted(ack.get('selected') or [])==selected
   group['native_gather_ack_pass']=bool(ack['accepted'] is True and req['request_id']==ack['request_id'] and req['session']==ack['session']==aim['session'] and point_distance<3 and no_actor_intent and correct_selection and exact_status==labels[kind] and any(q.get('mode')=='gather' for q in ack.get('own_selected_workers') or []))
   # Preserve a recognized group receipt separately. Exact callback may be
   # absent despite genuine native resource acceptance (parser/later status).
   def group_receipt_ok(obs):
    row=obs.get('groupReceipt') or {}
    expected=['糧食','木材','鐵礦'][kind]
    return bool(group['group_task_expected'] and row.get('type')=='r36-group-gather-receipt' and row.get('request_id')==req['request_id'] and row.get('session')==ack['session'] and row.get('actualAccepted') is True and row.get('native_status')==exact_status and row.get('reported_resource')==expected and sorted(row.get('selected_ids') or [])==selected and sorted(row.get('worker_ids') or [])==sorted(worker_ids) and row.get('tick')==ack['tick'] and row.get('sequence')==ack['sequence'])
   def read_receipt(obs):
    if group_receipt_ok(obs):
     group['r36_group_receipt_pass']=True;group['r36_group_receipt']=obs['groupReceipt'];group['r36_footer_observation']=obs['footer'];persist_group()
   read_receipt(actual)
   # The raw ACK is a reply to this physical target; a mismatch cannot prove
   # target acceptance even if generic native tap accepted or a bank grows.
   # Always keep raw receipts, even when no later active frame can be shown.
   print('ACTUAL GATHER ACK',json.dumps({'request':req,'reply':ack,'exact_native_status':exact_status,'group_receipt':group.get('r36_group_receipt'),'group_selected':selected,'target':aim['stock'],'pass':group['native_gather_ack_pass']},ensure_ascii=False),flush=True)
   persist_group();persist_all()
   if not group['native_gather_ack_pass']:
    raise RuntimeError('Native resource intent not established by exact reply status/selection/worker mode; no second target tap')
   cargo_expression="""a=>{const api=ValleyCrownRenderStatus,s=api.readMatch(),n=s.native,d=s.displayed,e=s.evidence,id=new Set(a.selected);const row=z=>({id:z.id,kind:z.kind,seat:z.seat,team:z.team,mode:z.mode,selected:z.selected,cell:z.cell,world:z.world,has_cargo:z.has_cargo,amount:z.cargo_amount,material:z.cargo_material,clip:z.visual?.clip??null});const pack=x=>x&&({session:x.session,tick:x.tick,sequence:x.sequence,active:x.active,paused:x.paused,inputAllowed:x.input_allowed,hold:x.native_viewport_recovery?.hold??false,selected:x.hud?.selected,status:x.hud?.status,stock:x.stocks?.find(z=>z.id===a.stock.id)??null,actors:x.actors.filter(z=>z.seat===x.seat&&z.kind==='worker'&&id.has(z.id)).map(row)});const q=s.requests.find(z=>z.type==='r36-group-gather-receipt'&&z.request_id===a.request_id&&z.session===a.session),art=e?.actors?.filter(z=>id.has(z.id)&&z.pose?.actualR35NativeCargo).map(z=>({id:z.id,kind:z.kind,position:z.position,exact:z.pose.exact,cargo:z.pose.actualR35NativeCargo}))??[];const footer=[...document.querySelectorAll('[data-r36-group-task]')].map(el=>{let row=null;try{row=JSON.parse(el.dataset.r36GroupTask)}catch{}return {visible:!el.hidden&&el.getBoundingClientRect().width>0&&el.getBoundingClientRect().height>0,text:el.innerText,mode:row}});const duty=[...document.querySelectorAll('.vc-r37-duty-legend[data-r37-native-duties]')].map(el=>({visible:!el.hidden&&el.getBoundingClientRect().height>0,text:el.innerText,wire:el.dataset.r37NativeDuties}));return {native:pack(n),displayed:pack(d),render:{session:e?.session,sequence:e?.sequence,status:e?.status,backend:e?.actual_backend,actors:art},groupReceipt:q??null,footer,duty,fatal:s.fatal,actualNativeFallback:s.actualNativeFallback}}"""
   cargo_arg={'session':aim['session'],'selected':selected,'stock':aim['stock'],'request_id':req['request_id']}
   pre_workers={q['native']['id']:q for q in aim['matched'] if q['native']['kind']=='worker'}
   fresh_ids=set(aim['fresh_ids']);different_ids=set(aim['different_prior_material_ids']);eligible_ids=set(aim['eligible']);group['cargo_samples']=[]
   # First observe the exact native actor and the exact submitted render
   # sequence. A positive amount for a different actor, preexisting load,
   # or generic bank growth is NOT proof of this player's command.
   def cargo_active(q):
    n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {}
    return not q['fatal'] and not q['actualNativeFallback'] and n.get('active') and d.get('active') and not n.get('hold') and not d.get('hold') and not n.get('paused') and not d.get('paused') and n.get('inputAllowed') and d.get('inputAllowed') and n.get('session')==d.get('session')==e.get('session')==aim['session'] and e.get('sequence')==d.get('sequence') and e.get('backend')=='webgl2' and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and n.get('tick',-1)>ack['tick'] and d.get('tick',-1)>=ack['tick'] and d.get('sequence',-1)>=ack['sequence'] and sorted(n.get('selected') or [])==sorted(d.get('selected') or [])==selected
   def inspect_cargo(q):
    read_receipt(q)
    n,d,e=q['native'] or {},q['displayed'] or {},q['render'] or {}
    for actor in n.get('actors',[]):
     actorid=actor['id']
     if actorid not in eligible_ids or actor['amount']<=0 or actor['material']!=kind or actor['has_cargo'] is not True or n.get('tick',-1)<=ack['tick']:continue
     # Exact same matched worker was observed empty in both render and native
     # state before the tap. If already in gather mode, causality is narrower.
     pre=pre_workers[actorid]
     if pre['native']['cargo_amount']!=0 or pre['displayed']['cargo_amount']!=0:continue
     strength='new_non_gathering_worker' if actorid in fresh_ids else 'different_previously_observed_cargo_material' if actorid in different_ids else 'matching_cargo_after_group_ack_prior_job_unknown'
     seen={'actor_id':actorid,'before':pre,'native':actor,'native_tick':n['tick'],'native_sequence':n['sequence'],'causal_scope':strength,'group_receipt_mode_transition':actorid in (group.get('r36_group_receipt') or {}).get('new_gather_mode_ids',[])}
     group.setdefault('native_matching_cargo_first',seen);group['new_native_matching_cargo_pass']=True
    if not cargo_active(q):return False
    for shown in d.get('actors',[]):
     i=shown['id'];live=next((z for z in n.get('actors',[]) if z['id']==i),None);before=pre_workers.get(i)
     if i not in eligible_ids or not live or not before or before['native']['cargo_amount']!=0 or before['displayed']['cargo_amount']!=0 or shown['material']!=kind or shown['has_cargo'] is not True or shown['amount']<=0:continue
     # Native current may be slightly ahead (cargo already deposited): exact
     # displayed native state and matching renderer cargo amount/world suffice.
     # Separately REQUIRE a native positive sample on the same actor and material.
     # Historical first sample may be from a different worker: find same ID.
     observed=next(({'tick':v['native']['tick'],'sequence':v['native']['sequence'],'actor':z} for v in group['cargo_samples'] if v.get('native') and v['native']['tick']>ack['tick'] for z in v['native']['actors'] if z['id']==i and z['has_cargo'] is True and z['amount']>0 and z['material']==kind),None)
     if not observed:continue
     for art in e.get('actors',[]):
      g=art.get('cargo') or {}
      if art['id']!=i or art['kind']!='worker' or art['exact'] is not True or g.get('status')!='ACTUAL_R35_OWN_NATIVE_CARGO_MODEL' or g.get('actor_id')!=i or g.get('material')!=kind or g.get('amount')!=shown['amount'] or g.get('native_sequence')!=d['sequence'] or g.get('triangle_count',0)<=0:continue
      sw=g.get('source_world');world=shown['world']
      if not isinstance(sw,list) or len(sw)!=3 or max(abs(a-b) for a,b in zip(sw,world))>.002 or max(abs(a-b) for a,b in zip(art['position'],world))>.002:continue
      group['actual_visible_cargo_pass']=True;group['actual_visible_cargo']={'actor_id':i,'pre_order':before,'native_sample':observed,'displayed_actor':shown,'rendered_actor':art,'rendered_native_sequence':d['sequence'],'rendered_native_tick':d['tick'],'active_after':True,'causal_scope':'new_non_gathering_worker' if i in fresh_ids else 'different_previously_observed_cargo_material' if i in different_ids else 'matching_cargo_after_group_ack_prior_job_unknown'};return True
    return False
   # Aim at one real short harvest cycle; up to all remaining bounded time,
   # but reserve 8s for a single actual screenshot if result merits one.
   observe_until=min(deadline-8,time.monotonic()+55);found=False
   while True:
    q=page.evaluate(cargo_expression,cargo_arg);group['cargo_samples'].append(q);group['latest_cargo_observation']=q
    found=inspect_cargo(q);persist_group()
    print('ACTUAL CARGO SAMPLE',json.dumps({'tick':(q.get('native') or {}).get('tick'),'displayedTick':(q.get('displayed') or {}).get('tick'),'actors':(q.get('native') or {}).get('actors'),'renderedCargoActors':(q.get('render') or {}).get('actors'),'groupReceipt':bool(group.get('r36_group_receipt_pass'))},ensure_ascii=False),flush=True)
    if found:break
    if (q.get('native') or {}).get('paused') or (q.get('native') or {}).get('hold') or q['fatal'] or q['actualNativeFallback'] or time.monotonic()>=observe_until:break
    page.wait_for_timeout(min(1100,max(25,int((observe_until-time.monotonic())*1000))))
   group['cargo_observation_deadline_or_hold']=not found;persist_group();persist_all()
   # One focused real compositor screenshot only, after proof or an active
   # matched group ACK if cargo wasn't established. Mark it honestly; do not
   # use a stale/select-only screenshot as proof of visible cargo.
   q=group['latest_cargo_observation'];n=q.get('native') or {}
   if cargo_active(q) and time.monotonic()<deadline-1 and (found or group['r36_group_receipt_pass']):
    shot='actual-r37-post-order.png'
    try:
     # Actual compositor capture bracketed by read-only same-session samples.
     # A cargo model in an earlier submitted frame is not the captured photo.
     before_shot=page.evaluate(cargo_expression,cargo_arg)
     assert cargo_active(before_shot),'No current input-ready rendered frame for the screenshot'
     left=max(.2,min(8,deadline-time.monotonic()));png=actual_cdp_png(a.out/shot,seconds=left)
     after_shot=page.evaluate(cargo_expression,cargo_arg)
     captured_active=cargo_active(after_shot)
     captured_id=(group.get('actual_visible_cargo') or {}).get('actor_id')
     def exact_cargo_in_sample(v):
      d=v.get('displayed') or {};e=v.get('render') or {}
      displayed=next((x for x in d.get('actors',[]) if x['id']==captured_id),None)
      art=next((x for x in e.get('actors',[]) if x['id']==captured_id),None)
      g=(art or {}).get('cargo') or {}
      return bool(displayed and art and displayed['has_cargo'] and displayed['amount']>0 and displayed['material']==kind and g.get('actor_id')==captured_id and g.get('material')==kind and g.get('amount')==displayed['amount'] and g.get('native_sequence')==d['sequence']==e['sequence'])
     cargo_bracket=bool(found and captured_active and exact_cargo_in_sample(before_shot) and exact_cargo_in_sample(after_shot))
     receipt_bracket=bool(captured_active and all(any(x.get('visible') and ((x.get('mode') or {}).get('receipt') or {}).get('request_id')==req['request_id'] for x in v['footer']) for v in (before_shot,after_shot)))
     named='diagnostic-r37-post-order.png' if not captured_active else 'actual-r37-cargo.png' if cargo_bracket else 'actual-r37-group-ack.png' if receipt_bracket else shot
     if named!=shot:(a.out/shot).rename(a.out/named)
     data.setdefault('actual_capture_checkpoints',{})[named]={'before':before_shot,'after':after_shot,'active_after':captured_active,'actual_screenshot':True,'capture':png,'exact_same_actor_cargo_in_bracket':cargo_bracket,'exact_visible_group_receipt_in_bracket':receipt_bracket,'no_claim_exact_presented_pixel_sequence':True}
     group['focused_capture']=named;persist_group();persist_all()
    except Exception as exc:group['focused_capture_error']=repr(exc)
   group['actual_group_assignment_causality']=bool(group.get('actual_visible_cargo_pass') and (group.get('actual_visible_cargo') or {}).get('causal_scope')=='new_non_gathering_worker' and (group.get('actual_visible_cargo') or {}).get('actor_id') in (group.get('r36_group_receipt') or {}).get('new_gather_mode_ids',[]))
   data['same_session_recovery_pass']=bool(ro.get('complete')) if ro.get('attempted') else None
   data['final_runtime']=runtime_checkpoint()
   data['individual_gather_ack_pass']=group['native_gather_ack_pass']
   data['complete_group_slice_pass']=bool(data['opening_pass'] and group['selected_at_least_two_workers'] and group['native_gather_ack_pass'] and group['r36_group_receipt_pass'] and group['new_native_matching_cargo_pass'] and group['actual_visible_cargo_pass'] and not data.get('terminal_runtime_hold'))
   data['complete_slice_pass']=data['complete_group_slice_pass']
   group['group_ack_and_same_actor_cargo_observed_not_per_worker_job_proof']=data['complete_group_slice_pass']
   data['pass']=bool(data['complete_group_slice_pass'] and not inactive(data['final_runtime']) and (data['final_runtime'].get('native') or {}).get('input_allowed') is True)
   if not data['pass']:data['bounded_partial_reason']='Some actual group/cargo gates remained unproven in the single real match; inspect gather_observation independently, no rerun.'
   capture_trace_once();persist_group();persist_all()
  except Exception as exc:
   data['failure']=repr(exc);data['pass']=False
   # This handler executes INSIDE sync_playwright and BEFORE browser closure.
   # Preserve exact live DOM hit geometry and native status without retries.
   if page:
    try:
     if 'read_action_observation' in locals() and 'aim' in locals():
      data['failure_action_observation']=read_action_observation(aim)
     if 'persist_group' in locals():persist_group()
     if 'runtime_checkpoint' in locals():
      data['runtime_stop']=runtime_checkpoint()
     if 'capture_trace_once' in locals():capture_trace_once()
    except Exception as err:data['runtime_capture_error']=repr(err)
   (a.out/'receipt.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
   print('HOLD (live context)',repr(exc),flush=True)
  finally:
   if 'b' in locals():
    try:b.close()
    except Exception as err:data.setdefault('browser_close_error',repr(err))

except Exception as exc:
 data.setdefault('failure',repr(exc));data['pass']=False
 print('HOLD (context startup/shutdown)',repr(exc),flush=True)

finally:
 srv.shutdown();(a.out/'receipt.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));profile.cleanup()
if not data.get('pass'):raise SystemExit(1)
