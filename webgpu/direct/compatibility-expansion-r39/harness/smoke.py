#!/usr/bin/env python3
"""Cloud-only R39 qualification: one actual Timber4 opening keep and trusted two-finger zoom with matched current native/render evidence. No repeated scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math,hashlib
from pathlib import Path
from proof import gate,bracket,baseline_compare,zoom_gate,same_view
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r39.html');p.add_argument('--match-budget',type=int,default=100);p.add_argument('--baseline-receipt',type=Path,default=Path('/tmp/vc-r37-smoke/receipt.json'));p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True;a.out.mkdir(parents=True,exist_ok=True);assert 1<=a.match_budget<=240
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
data={'scope':'R39 single actual Timber4 opening: current native/rendered keep model, exact opening and trusted two-finger zoom detail captures; no full match or phone GPU claim','steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r39-actual-profile-')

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
    return {'method':'Page.captureScreenshot','bytes':len(bits),'pixel_size':[w,h],'bounded_seconds':seconds,'sha256':hashlib.sha256(bits).hexdigest()}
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
   # Immutable evidence only: the raw native entity, current displayed native
   # authority and the exact renderer row must bind to the same keep.
   def art_checkpoint():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),c=document.querySelector('canvas.vc-world'),r=c?.getBoundingClientRect();
      const snap=n=>{if(!n)return null;const keep=n.keeps?.find(q=>q.id===0),a=n.settlement_authority?.rows?.find(q=>q.key==='keep:0');const t=n.terrain;const current=([x,z])=>{const i=(z+t.radius)*t.width+x+t.radius;return Number.isInteger(x)&&Number.isInteger(z)&&Math.abs(x)<t.radius&&Math.abs(z)<t.radius&&!!t.current[i]&&!!t.explored[i]&&[1,2,3].includes(t.known[i]);};return {session:n.session,tick:n.tick,sequence:n.sequence,active:n.active,paused:n.paused,input_allowed:n.input_allowed,held:!!n.native_viewport_recovery?.hold,seat:n.seat,lineage:n.lineage,map_width:t?.width,camera:n.view,keep,authority:a,authority_eligible:n.settlement_authority?.eligible,authority_current_cells:a?.cells?.filter(current).length,selection:n.hud?.selected,facility:n.hud?.facility};};
      const e=s.evidence;return {native:snap(s.native),displayed:snap(s.displayed),render:e&&{session:e.session,tick:e.tick,sequence:e.sequence,backend:e.actual_backend,status:e.status,missing:e.missing,row:e.tevy?.rendered?.find(q=>q.id==='keep:0'),static_row:e.staticRows?.find(q=>q.id==='keep:0')},fatal:s.fatal,nativeFallback:s.actualNativeFallback,viewport:[innerWidth,innerHeight],canvas:r&&{left:r.left,top:r.top,width:r.width,height:r.height},visible_site_pin_count:[...document.querySelectorAll('.vc-r10-site-pin')].filter(x=>!x.hidden&&x.getBoundingClientRect().width&&getComputedStyle(x).display!=='none').length};
      }""")
   def settle_art(label,condition=None,seconds=12):
    until=min(deadline,time.monotonic()+seconds);q={}
    while time.monotonic()<until:
     check_playable(label);q=art_checkpoint()
     if gate(q)['pass'] and (condition is None or condition(q)):return q
     page.wait_for_timeout(400)
    data.setdefault('art_gate_failure',[]).append({'label':label,'observation':q,'gate':gate(q)});persist_all()
    raise RuntimeError('No exact live current keep art: '+label)
   def write_atomic(name,value):
    p=a.out/name;t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(value,ensure_ascii=False,indent=2));t.replace(p)
   def art_capture(name,condition=None):
    before=settle_art('before '+name,condition)
    left=deadline-time.monotonic();assert left>1
    method=actual_cdp_png(a.out/name,seconds=min(8,left))
    after=art_checkpoint();p=bracket(before,after)
    cap={'before':before,'after':after,'actual_screenshot':True,'active_after':bool(p['pass']),'capture':method,'same_live_keep_bracket':p}
    if not p['pass']:
     diag='diagnostic-'+name;(a.out/name).rename(a.out/diag);data.setdefault('actual_capture_checkpoints',{})[diag]=cap;persist_all();raise RuntimeError('actual compositor capture not bound to same current keep+camera')
    data.setdefault('actual_capture_checkpoints',{})[name]=cap;persist_all()
    print('ACTUAL KEEP CAPTURE',name,p['before_gate']['triangles'],before['displayed']['tick'],after['displayed']['tick'],flush=True)
    return cap
   data['runtime_pre_capture']=check_playable('first matched frame')
   start_tick=data['runtime_pre_capture']['native']['tick']
   wait_native('tick=>ValleyCrownRenderStatus.read().native.tick>=tick+4',arg=start_tick,timeout=22000,polling=750,compact=True)
   first=settle_art('opening current keep')
   data['opening_pass']=gate(first)['pass'];data['opening_keep_gate']=gate(first);persist_all()
   opening=art_capture('actual-r39-opening.png',lambda q:same_view(first['displayed']['camera'],q['displayed']['camera']))
   if a.baseline_receipt.is_file():
    archived=json.loads(a.baseline_receipt.read_text())
    data['baseline_comparison']=baseline_compare(archived,opening['before'],opening['after'])
   persist_all()
   # Use actual displayed native camera and keep world pose to find a clear
   # physical two-touch pinch path; every sample hits the world canvas and is
   # outside both native and displayed UI reservations. No camera API calls.
   pinch_plan=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,c=document.querySelector('canvas.vc-world'),r=c?.getBoundingClientRect();if(!n?.active||!n.input_allowed||n.paused||!d||!r||s.evidence?.sequence!==d.sequence||n.session!==d.session||JSON.stringify(n.view)!==JSON.stringify(d.view))return null;
    const k=d.keeps?.find(q=>q.id===0&&q.alive),v=d.view,[x,y,w,h]=v.logical_rect;if(!k)return null;
    const H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;
    const target=[k.world[0],k.world[1]+2.6,k.world[2]],delta=target.map((p,i)=>p-v.position[i]),dot=b=>b.reduce((n,p,i)=>n+p*delta[i],0);
    const cx=r.left+r.width*(.5+dot(v.basis[0])/W),cy=r.top+r.height*(.5-dot(v.basis[1])/H);
    const rects=[...(n.hud.world_input_exclusions??[]),...(d.hud.world_input_exclusions??[]),...n.hud.commands.map(q=>q.rect),...d.hud.commands.map(q=>q.rect)];
    const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return px>r.left+9&&px<r.right-9&&py>r.top+9&&py<r.bottom-9&&document.elementFromPoint(px,py)===c&&!rects.some(([a,b,u,v])=>at[0]>=a-2&&at[0]<a+u+2&&at[1]>=b-2&&at[1]<b+v+2)};
    for(const off of [[0,0],[0,18],[0,-18],[-20,0],[20,0]])for(const axis of [[1,0],[0,1],[.707,.707],[.707,-.707]])for(const inner of [38,32,26]){const center=[cx+off[0],cy+off[1]],stages=[0,.33,.67,1].map(f=>[-1,1].map(sign=>center.map((p,i)=>p+sign*axis[i]*inner*(1+f*.85))));if(stages.flat().every(hit))return {stages,center,axis,outer_ratio:1.85,keep:k.id,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),session:n.session,camera:v,viewport:[innerWidth,innerHeight],native_exclusions:rects};}return null;}""")
   data['pinch_plan']=pinch_plan;persist_all()
   assert pinch_plan and pinch_plan['session']==opening['after']['native']['session'],'No factual unobstructed two-finger path near actual keep'
   # Reconfirm exact native keep/camera before sending physical input.
   pre=settle_art('trusted pinch precondition',lambda q:same_view(pinch_plan['camera'],q['native']['camera']))
   gesture_session=page.context.new_cdp_session(page)
   def finger(p,i):return {'x':p[0],'y':p[1],'id':i,'radiusX':3,'radiusY':3,'force':1}
   data['pinch_trusted_cdp_attempted']=True;persist_all()
   gesture_session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[finger(p,i+1) for i,p in enumerate(pinch_plan['stages'][0])]})
   try:
    for arr in pinch_plan['stages'][1:]:
     gesture_session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[finger(p,i+1) for i,p in enumerate(arr)]})
     page.wait_for_timeout(150)
   finally:
    gesture_session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
   data['pinch_trusted_cdp_sent']=True;persist_all()
   # No second pinch or artificial camera mutation; the actual accepted native
   # pinch request and current matched camera must prove the zoom.
   until=min(deadline,time.monotonic()+20);q=pre;tr={'requests':[],'replies':[]};z={'pass':False,'reason':'no window for actual input readback'}
   while time.monotonic()<until:
    check_playable('after one pinch');q=art_checkpoint()
    tr=page.evaluate("""prior=>{const s=ValleyCrownRenderStatus.readMatch();return {requests:s.requests.filter(x=>x.request_id>prior),replies:s.replies.filter(x=>x.request_id>prior)};}""",pinch_plan['priorRequest'])
    z=zoom_gate(pre,q,tr['requests'],tr['replies'],pinch_plan['priorRequest'])
    if z['pass']:break
    page.wait_for_timeout(500)
   data['actual_pinch']={'before':pre,'after':q,'request_transcript':tr,'proof':z};persist_all()
   assert z['pass'],{'native_zoom_not_confirmed':z}
   # Deliberate actual zoomed close-up (not a before/after comparison at
   # mismatched scales). Native camera must remain exact in capture bracket.
   closeup=art_capture('actual-r39-keep-closeup.png',lambda k:same_view(q['displayed']['camera'],k['displayed']['camera']))
   data['final_runtime']=check_playable('post close-up continued active game')
   data['pass']=bool(data['opening_pass'] and opening['same_live_keep_bracket']['pass'] and z['pass'] and closeup['same_live_keep_bracket']['pass'] and not inactive(data['final_runtime']))
   write_atomic('keep-zoom-proof.json',{'scope':'actual private 4P opening and one native trusted pinch, same current model and camera brackets','opening':opening['same_live_keep_bracket'],'baseline_comparison':data.get('baseline_comparison'),'zoom':z,'closeup':closeup['same_live_keep_bracket'],'actual_screenshots':{k:v['capture'] for k,v in data['actual_capture_checkpoints'].items()},'pass':data['pass']})
   persist_all();capture_trace_once()
  except Exception as exc:
   data['failure']=repr(exc);data['pass']=False
   # This handler executes INSIDE sync_playwright and BEFORE browser closure.
   # Preserve exact live DOM hit geometry and native status without retries.
   if page:
    try:
     if 'art_checkpoint' in locals():data['failure_art_observation']=art_checkpoint()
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
