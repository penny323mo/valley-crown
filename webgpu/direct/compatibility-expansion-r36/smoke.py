#!/usr/bin/env python3
"""Cloud-only R36 qualification: one actual Timber4 opening, native scout atlas interaction and camera-only pan. No paid-build repetition, fault injection or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r36.html');p.add_argument('--match-budget',type=int,default=95);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True;a.out.mkdir(parents=True,exist_ok=True);assert 1<=a.match_budget<=240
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
data={'scope':'R36 single real Timber4 match: actual opening, atlas entry and scout filter/frontier camera dispatch and native displayed pan, no repeated paid construction/training, no deliberate fault or full match claim','steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r36-actual-profile-')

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
    before=page.evaluate("()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;return {native:{session:n.session,tick:n.tick,sequence:n.sequence,selection:n.hud.selected,facility:n.hud.facility},displayed:{session:d.session,tick:d.tick,sequence:d.sequence,camera:d.view,actors:d.actors.map(q=>({id:q.id,kind:q.kind,cell:q.cell,world:q.world,mode:q.mode,selected:q.selected})),sites:d.sites.map(q=>({id:q.id,kind:q.kind,cell:q.cell,done:q.done,selected:q.selected})),selection:d.hud.selected},render:{backend:e.actual_backend,sequence:e.sequence,missing:e.missing}}}")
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
   data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR28Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R29")||k.includes("R31")||k.includes("R32")||k.includes("R33")||k.includes("R34")||k.includes("R35")||k.includes("R36")))}}""")
   data['runtime_post_opening']=check_playable('opening after actual native advancement; no readback')
   data['opening_pass']=True;persist_all()
   try:capture('actual-r36-opening.png')
   except Exception as exc:data['opening_capture_error']=repr(exc);persist_all()
   check_playable('after opening screenshot')

   # Tactical atlas verification never calls native camera or writes a scene.
   # Actual trusted physical taps only; the state machine owns revalidation.
   data['scout_observation']={'attempted':True,'filter_pass':False,'native_pan_pass':False}
   sc=data['scout_observation'];persist_all()
   # A diagnostic read is pure observation. Keep rects, viewport, every
   # ancestor clip/scroll aperture and exact elementFromPoint receiver, not
   # guessed hit positions or Playwright auto-scroll state.
   geometry_js="""(b)=>{const pack=r=>r&&({x:r.x,y:r.y,width:r.width,height:r.height,top:r.top,left:r.left,right:r.right,bottom:r.bottom});const describe=e=>e&&({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',id:e.id||null,filter:e.getAttribute('data-atlas-filter'),targetId:e.getAttribute('data-atlas-target-id'),targetCell:e.getAttribute('data-atlas-target-cell'),targetKind:e.getAttribute('data-atlas-target-kind'),caption:(e.innerText??'').slice(0,90)});if(!b)return null;const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2],rx=document.elementFromPoint(...p),v=visualViewport,style=getComputedStyle(b);const ancestors=[];for(let a=b.parentElement;a;a=a.parentElement){const s=getComputedStyle(a);if(!['overflow','overflowX','overflowY'].some(k=>['auto','scroll','hidden','clip'].includes(s[k])))continue;ancestors.push({element:describe(a),rect:pack(a.getBoundingClientRect()),client:[a.clientWidth,a.clientHeight],scroll:[a.scrollLeft,a.scrollTop],scrollSize:[a.scrollWidth,a.scrollHeight],overflow:[s.overflowX,s.overflowY],touchAction:s.touchAction})}const enabled=!b.hidden&&!b.disabled&&style.visibility==='visible'&&style.display!=='none',within=p[0]>=0&&p[0]<innerWidth&&p[1]>=0&&p[1]<innerHeight,hit=enabled&&within&&r.width>0&&r.height>0&&rx?.closest('button')===b;return {element:describe(b),rect:pack(r),point:p,viewport:{inner:[innerWidth,innerHeight],screen:[screen.width,screen.height],visual:v&&{width:v.width,height:v.height,offsetLeft:v.offsetLeft,offsetTop:v.offsetTop,scale:v.scale}},hidden:b.hidden,disabled:b.disabled,ariaPressed:b.getAttribute('aria-pressed'),style:{display:style.display,visibility:style.visibility,pointerEvents:style.pointerEvents,position:style.position,touchAction:style.touchAction},receiver:describe(rx),receiverButton:describe(rx?.closest('button')),within,hit,ancestors}}"""
   def evidence_ui():
    return page.evaluate("""()=>{const geometry=GEOMETRY,api=ValleyCrownRenderStatus,s=api.readActionProbe?.()??api.readMatch(),n=s.native,d=s.displayed,a=document.querySelector('.vc-strategic-atlas'),f=a?.querySelector('[data-atlas-filter="scout"]');const view=q=>q&&({session:q.session,tick:q.tick,sequence:q.sequence,active:q.active,inputAllowed:q.input_allowed,paused:q.paused,focus:q.view?.focus,selected:q.hud?.selected,facility:q.hud?.facility,pending:q.hud?.pending});return {visible:!!a&&!a.hidden,activeFilter:f?.getAttribute('aria-pressed')??null,layout:a?.dataset.atlasLayout??null,overlayResolvedPadding:a&&[getComputedStyle(a).paddingTop,getComputedStyle(a).paddingRight,getComputedStyle(a).paddingBottom,getComputedStyle(a).paddingLeft],scoutTiming:{samples:Number(a?.dataset.atlasScoutSamples??0),totalMs:Number(a?.dataset.atlasScoutMsTotal??0),maxMs:Number(a?.dataset.atlasScoutMsMax??0)},summary:a?.querySelector('[data-atlas-summary]')?.innerText,foot:a?.querySelector('.vc-atlas-foot')?.innerText,launch:geometry(document.querySelector('.vc-atlas-launch')),filter:geometry(f),rows:[...a?.querySelectorAll('.vc-r16-survey-row:not([hidden])')??[]].map(x=>geometry(x)),native:view(n),displayed:view(d),renderSequence:s.evidence?.sequence,fatal:s.fatal,actualNativeFallback:s.actualNativeFallback,requestCount:s.requests?.length,replyCount:s.replies?.length}}""".replace('GEOMETRY',geometry_js))
   def hit_selector(selector,label,timeout=9000):
    # Sample the current real receiver and status while context is alive. A
    # visibility failure is evidence, not permission to scroll/click blindly.
    until=min(deadline,time.monotonic()+timeout/1000);first=None;last=None;samples=0
    while time.monotonic()<until:
     last=page.evaluate("""sel=>{const geometry=GEOMETRY,all=[...document.querySelectorAll(sel)],api=ValleyCrownRenderStatus,st=api.readActionProbe?.()??api.readMatch(),n=st.native,d=st.displayed;return {selector:sel,count:all.length,geometry:geometry(all[0]),status:{native:{session:n?.session,tick:n?.tick,sequence:n?.sequence,active:n?.active,inputAllowed:n?.input_allowed,paused:n?.paused,selected:n?.hud?.selected,facility:n?.hud?.facility},displayed:{session:d?.session,tick:d?.tick,sequence:d?.sequence,selected:d?.hud?.selected,facility:d?.hud?.facility},fatal:st.fatal,actualNativeFallback:st.actualNativeFallback}}}""".replace('GEOMETRY',geometry_js),selector)
     samples+=1
     if first is None:
      first=last;sc[label]={'first':first,'latest':last,'sampleCount':samples,'trustedTapSent':False};persist_all()
     sc[label].update(latest=last,sampleCount=samples)
     n=last['status']['native']
     if last['status'].get('fatal') or last['status'].get('actualNativeFallback') or n.get('paused') or not n.get('active'):
      persist_all();check_playable('while examining '+label)
     if last['count']==1 and (last.get('geometry') or {}).get('hit') and n.get('inputAllowed') and n.get('session')==last['status']['displayed'].get('session'):
      persist_all();return last['geometry']
     page.wait_for_timeout(300)
    persist_all();raise RuntimeError('Actual tap target not reachable: '+label+'; live rect and receiver recorded')
   def tap_hit(hit,label):
    assert hit['hit'] and not hit['disabled'],hit
    sc[label]['trustedTapAttempted']=True;persist_all()
    page.touchscreen.tap(*hit['point'])
    sc[label]['trustedTapSent']=True;persist_all()
   opening=hit_selector('.vc-atlas-launch','opening_aim')
   tap_hit(opening,'opening_aim')
   page.wait_for_function("()=>!!document.querySelector('.vc-strategic-atlas:not([hidden])')",timeout=9000,polling=250)
   sc['atlas_opened']=True
   # The opening screenshot is the only compositor readback in this run.
   # No atlas image before the target tap; R35 observed slow GPU/lease cadence.
   sc['atlas_open_ui']=evidence_ui();persist_all()
   filter_selector='.vc-strategic-atlas:not([hidden]) [data-atlas-filter="scout"]'
   hit=hit_selector(filter_selector,'filter_aim')
   tap_hit(hit,'filter_aim')
   page.wait_for_function("""()=>{const a=document.querySelector('.vc-strategic-atlas:not([hidden])'),b=a?.querySelector('[data-atlas-filter="scout"]');return b?.getAttribute('aria-pressed')==='true'&&a?.querySelector('.vc-r16-survey-row:not([hidden]):not([disabled])')?true:false}""",timeout=12000,polling=250)
   ui=evidence_ui();assert ui['visible'] and ui['activeFilter']=='true' and ui['rows'] and len(ui['rows'])<=3 and '探索' in ui['summary'],ui
   sc['filter_pass']=True;sc['visible_scout_ui']=ui;persist_all()
   # Actual displayed/native snapshot and row derivation must align; only
   # select a reachable row matching the visible indexed label. No scroll,
   # native command, hidden cell guess or alternative touch is sent.
   target_expression="""async()=>{const geometry=GEOMETRY,st=ValleyCrownRenderStatus.read(),d=st.displayed,n=st.native,a=document.querySelector('.vc-strategic-atlas:not([hidden])');if(!d?.active||!n?.input_allowed||!a||a.querySelector('[data-atlas-filter="scout"]')?.getAttribute('aria-pressed')!=='true'||n.session!==d.session||n.hud.pending||d.hud.pending)return false;const bp=await import('./runtime/scout-frontier-r33.mjs'),mt=await import('./runtime/compatibility-native-map-topology-r6.mjs');const report=bp.scoutFrontier(d);if(!report||!report.contacts.length||n.view.focus.some((x,i)=>Math.abs(x-d.view.focus[i])>.001))return false;const dom=[...a.querySelectorAll('.vc-r16-survey-row:not([hidden])')];for(const [i,row] of report.contacts.entries()){const b=dom[i],g=geometry(b);if(!g?.hit||g.rect.height<36||b.querySelector('strong')?.textContent!=='探索邊線 '+(i+1)||g.element.targetId!==String(row.id)||g.element.targetCell!==JSON.stringify(row.cell)||g.element.targetKind!=='scout')continue;const exact=bp.exactScoutFrontier(d,n,row),pan=mt.nativeCellPan(n,row.cell);if(!exact||!Array.isArray(pan)||Math.hypot(...pan)<1)continue;return {id:row.id,cell:row.cell,unknown:row.unknown,point:g.point,geometry:g,pan,source:'survey-scout-'+row.id,label:b.innerText,targetWorld:[row.x,row.z],focus:n.view.focus,session:n.session,tick:n.tick,sequence:n.sequence,displayedSession:d.session,displayedTick:d.tick,displayedSequence:d.sequence,selected:n.hud.selected,facility:n.hud.facility,priorRequest:Math.max(0,...st.requests.map(r=>r.request_id??0),...st.replies.map(r=>r.request_id??0))};}return false}""".replace('GEOMETRY',geometry_js)
   # Use the actual selected, visible and hit-tested frontier. The target preflight
   # performs one native fog proof, but no extra screenshot or forced layout scroll.
   sc['target_aim']=aim=wait_native(target_expression,timeout=12000,polling=750).json_value()
   persist_all()
   # Read-only action observer: use a compact projection when the current runtime
   # exposes it; otherwise project existing readMatch snapshots once per sample.
   # No client send(), camera(), simulated click or game mutation here.
   action_expression="""a=>{const api=window.ValleyCrownRenderStatus,probe=typeof api?.readActionProbe==='function',s=probe?api.readActionProbe(a.priorRequest):api.readMatch();const view=q=>q&&({session:q.session,tick:q.tick,sequence:q.sequence,active:q.active,paused:q.paused,inputAllowed:q.input_allowed??q.inputAllowed,focus:q.view?.focus??q.focus,selected:q.hud?.selected??q.selected,facility:q.hud?.facility??q.facility,pending:q.hud?.pending??q.pending,hold:!!(q.native_viewport_recovery?.hold??q.hold)});const n=view(s.native),d=view(s.displayed),rows=(s.requests??[]).filter(r=>r.request_id>a.priorRequest),acks=(s.replies??[]).filter(r=>r.request_id>a.priorRequest),r=rows.find(r=>r.type==='strategic-atlas-camera'),ack=r&&acks.find(q=>q.request_id===r.request_id&&q.session===a.session);return {observer:probe?'readActionProbe':'readMatch',wall:performance.now(),native:n,displayed:d,render:{sequence:s.evidence?.sequence??s.renderSequence,session:s.evidence?.session??s.renderSession,status:s.evidence?.status??s.renderStatus},fatal:!!s.fatal,actualNativeFallback:!!s.actualNativeFallback,atlasVisible:!!document.querySelector('.vc-strategic-atlas:not([hidden])'),requests:rows,replies:acks,request:r??null,reply:ack??null,otherRequests:rows.filter(x=>!r||x.request_id!==r.request_id)}}"""
   def read_action_observation(a):
    return page.evaluate(action_expression,a)
   def persist_action():
    # Small atomic action journal; avoid rewriting the larger opening art evidence
    # at every read while the software renderer shares this machine.
    path=a.out/'camera-action.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(sc,ensure_ascii=False,separators=(',',':')));tmp.replace(path)
   # Record exact raw request/reply before any active/held-state guard. R35
   # lost this receipt because check_playable ran before the first ack read.
   # Persist receipt even if native pauses or rejects. No repeat of the touch.
   sc['trusted_frontier_tap_attempted']=True;persist_all()
   page.touchscreen.tap(*aim['point']);sc['trusted_frontier_tap_sent']=True
   ack_deadline=min(deadline,time.monotonic()+12)
   sc['action_samples']=[];actual=None
   while True:
    q=read_action_observation(aim)
    sc['action_samples'].append(q)
    # Write exact evidence immediately on the first sample, raw payload, or hold.
    if len(sc['action_samples'])==1 or q['request'] or q['reply'] or (q['native'] or {}).get('paused') or q['fatal']:
     sc['latest_action_observation']=q;persist_action()
    if q['request']:sc['raw_camera_request']=q['request'];persist_action()
    if q['reply']:
     sc['raw_camera_reply']=q['reply'];sc['actual_native_pan_ack_observation']=q;persist_action();persist_all();actual=q;break
    if time.monotonic()>=ack_deadline:break
    # Even at HOLD allow a brief receipt-only observation; no native recovery
    # occurs here and a frozen acknowledgement is not evidence of active play.
    page.wait_for_timeout(400)
   if not actual:
    sc['latest_action_observation']=sc['action_samples'][-1];persist_action();persist_all()
    raise RuntimeError('No matching actual camera acknowledgement in bounded receipt observation; no repeat')
   req,ack=actual['request'],actual['reply']
   assert req['source']==aim['source'] and req['cell']==aim['cell'] and ack['accepted'] is True and req['request_id']==ack['request_id'],actual
   assert len(req['pan'])==len(aim['pan']) and all(abs(x-y)<.01 for x,y in zip(req['pan'],aim['pan'])),actual
   assert ack.get('selected')==aim['selected'] and actual['native']['selected']==aim['selected'] and actual['native']['facility']==aim['facility'],actual
   assert actual['native']['session']==aim['session'] and not [r for r in actual['otherRequests'] if r.get('type') not in ('snapshot',)],actual
   sc['native_camera_ack_pass']=True
   sc['camera_only_no_unit_order']=True
   print('ACTUAL SCOUT ACK',json.dumps({'request':req,'reply':ack,'native_at_read':actual['native'],'atlas_closed':not actual['atlasVisible']},ensure_ascii=False),flush=True)
   persist_all()
   # This later phase is intentionally separate: accepted native command does
   # not prove an active rendered frame. Require source and displayed camera
   # agreement, exact selection context, and genuinely later native and rendered
   # ticks, with no hold or fallback. Retain the last raw observation if blocked.
   play_deadline=min(deadline,time.monotonic()+18)
   sc['post_pan_samples']=[];post=None
   while True:
    q=read_action_observation(aim);sc['post_pan_samples'].append(q)
    n,d,e=q['native'],q['displayed'],q['render']
    halted=not n or n['paused'] or n['hold'] or not n['active'] or q['fatal'] or q['actualNativeFallback']
    if n and d and n.get('focus') and d.get('focus'):
     shift=sum((v-w)**2 for v,w in zip(n['focus'],aim['focus']))**.5
     target=[aim['targetWorld'][0],aim['focus'][1],aim['targetWorld'][1]]
     residual=sum((v-w)**2 for v,w in zip(n['focus'],target))**.5
     same_camera=all(abs(v-w)<.001 for v,w in zip(n['focus'],d['focus']))
     stable_selection=n['selected']==d['selected']==aim['selected'] and n['facility']==d['facility']==aim['facility']
     no_other_orders=not [r for r in q['otherRequests'] if r.get('type') not in ('snapshot',)]
     q['observed_focus_change_m']=shift;q['target_residual_m']=residual;q['same_native_displayed_focus']=same_camera
     if not halted and not d['paused'] and not d['hold'] and d['active'] and n['inputAllowed'] is True and d['inputAllowed'] is True and n['session']==d['session']==aim['session'] and e.get('session')==aim['session'] and e.get('status')=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e.get('sequence')==d['sequence'] and n['tick']>ack['tick'] and d['tick']>ack['tick'] and d['sequence']>=ack['sequence'] and stable_selection and no_other_orders and same_camera and shift>.05 and residual<.02 and not q['atlasVisible']:
      post=q;break
    sc['latest_post_pan_observation']=q;persist_action()
    if halted or time.monotonic()>=play_deadline:break
    page.wait_for_timeout(650)
   if not post:
    sc['latest_post_pan_observation']=sc['post_pan_samples'][-1];persist_action();persist_all()
    # The action receipt is already persisted. Preserve native hold/trace below;
    # do not replay the original gesture or automatically recover after the pan.
    if (sc['latest_post_pan_observation']['native'] or {}).get('paused'):
     data['terminal_runtime_hold']={'label':'post-pan active-render observation','checkpoint':runtime_checkpoint()};capture_trace_once()
    raise RuntimeError('Actual camera acknowledgement captured; later active rendered frame not yet verified')
   sc['actual_native_pan']=post;sc['native_pan_pass']=True;sc['active_post_pan_pass']=True
   sc['focus_change_m']=post['observed_focus_change_m'];persist_action();persist_all()
   print('ACTUAL SCOUT CAMERA',json.dumps({'cell':aim['cell'],'request_id':req['request_id'],'accepted':ack['accepted'],'distance_m':sc['focus_change_m'],'rendered_native_tick':post['displayed']['tick'],'no_unit_order':True},ensure_ascii=False),flush=True)
   data['same_session_recovery_pass']=bool(ro.get('complete')) if ro.get('attempted') else None
   data['final_runtime']=runtime_checkpoint()
   data['complete_slice_pass']=bool(data['opening_pass'] and sc['filter_pass'] and sc['native_pan_pass'] and sc['camera_only_no_unit_order'] and not data.get('terminal_runtime_hold'))
   data['pass']=bool(data['complete_slice_pass'] and not inactive(data['final_runtime']) and (data['final_runtime'].get('native') or {}).get('input_allowed') is True)
   capture_trace_once();persist_all()
  except Exception as exc:
   data['failure']=repr(exc);data['pass']=False
   # This handler executes INSIDE sync_playwright and BEFORE browser closure.
   # Preserve exact live DOM hit geometry and native status without retries.
   if page:
    try:
     if 'read_action_observation' in locals() and 'aim' in locals():
      data['failure_action_observation']=read_action_observation(aim)
     if 'evidence_ui' in locals():
      data['failure_live_atlas']=evidence_ui()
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
