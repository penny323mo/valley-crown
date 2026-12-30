#!/usr/bin/env python3
"""Cloud-only R42 qualification: one actual Timber4 resource shortcut with native acknowledgement, cargo and art readback. No repeated scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math,hashlib
from pathlib import Path
from four_proof import cargo_gate,order_gate,logistics_gate
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r42.html');p.add_argument('--match-budget',type=int,default=100);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True;a.out.mkdir(parents=True,exist_ok=False);assert 1<=a.match_budget<=240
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
data={'scope':'R42 single actual Timber4 selected-worker resource shortcut, exact native acknowledgement and same-worker positive cargo; no full match or phone GPU claim','steps':[],'errors':[],'private':True,'webgpu_admission':False,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256(Path(__file__).with_name('four_proof.py').read_bytes()).hexdigest()};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r42-actual-profile-')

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
   def write_atomic(name,value):
    p=a.out/name;t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(value,ensure_ascii=False,indent=2));t.replace(p)
   # R40 opening art already proved. Do not capture another GPU screenshot
   # or require waiting four extra ticks before the actual resource command.
   data['runtime_pre_capture']=check_playable('first matched frame')
   data['opening_pass']=True;data['opening_art_capture_skipped']='R40 already proved opening materials; command-first R42 smoke'
   persist_all()
   # Selection is the only preparatory native action. Use an exact physical
   # world touch on a live, isolated, stationary, empty own worker.
   def action_state():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;
      const pack=x=>x&&({tick:x.tick,sequence:x.sequence,session:x.session,active:x.active,paused:x.paused,inputAllowed:x.input_allowed,hold:!!x.native_viewport_recovery?.hold,seat:x.seat,selected:x.hud?.selected,facility:x.hud?.facility,status:x.hud?.status,bank:x.hud?.bank,logistics:x.own_logistics_current??null,actors:x.actors.filter(q=>q.seat===x.seat&&q.kind==='worker').map(q=>({id:q.id,seat:q.seat,kind:q.kind,mode:q.mode,selected:q.selected,world:q.world,cell:q.cell,hp:q.hp,amount:q.cargo_amount,material:q.cargo_material,has_cargo:q.has_cargo,clip:q.visual?.clip})),stocks:x.stocks.filter(q=>q.owner===x.seat&&q.left>0).map(q=>({id:q.id,kind:q.kind,owner:q.owner,cell:q.cell,world:q.world,left:q.left}))});
      const controls=[...document.querySelectorAll('button[data-r40-gather-kind]')].map(b=>{const r=b.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],visible=!b.hidden&&r.width>0&&r.height>0&&getComputedStyle(b).display!=='none'&&getComputedStyle(b).visibility==='visible';return {kind:Number(b.dataset.r40GatherKind),text:b.innerText,disabled:b.disabled,visible,box:[r.x,r.y,r.width,r.height],point,hit:visible&&document.elementFromPoint(...point)?.closest('button')===b,dataset:{...b.dataset}};});
      const locator=[...document.querySelectorAll('button[data-r41-stock-locator],button[data-r41-stock-locate-kind]')].map(b=>{const r=b.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],visible=!b.hidden&&r.width>0&&r.height>0&&getComputedStyle(b).display!=='none'&&getComputedStyle(b).visibility==='visible';return {launch:b.dataset.r41StockLocator==='true',kind:b.dataset.r41StockLocateKind===undefined?null:Number(b.dataset.r41StockLocateKind),stock:b.dataset.r41TargetStock??null,visible,disabled:b.disabled,hit:visible&&document.elementFromPoint(...point)?.closest('button')===b,box:[r.x,r.y,r.width,r.height],point};});
      const guide=document.querySelector('.vc-r41-stock-guide:not([hidden])'),duty=document.querySelector('.vc-detail[data-r42-worker-duty]');return {native:pack(n),displayed:pack(d),render:e&&{session:e.session,sequence:e.sequence,tick:e.tick,status:e.status,backend:e.actual_backend,missing:e.missing,actors:e.actors?.filter(q=>q.kind==='worker').map(q=>({id:q.id,kind:q.kind,position:q.position,exact:q.pose?.exact,cargo:q.pose?.actualR35NativeCargo??null}))},requests:s.requests,replies:s.replies,workerDuty:duty?{dataset:duty.dataset.r42WorkerDuty,text:duty.innerText?.slice(0,500)}:null,controls,locator,guide:guide&&{stock:guide.dataset.r41StockGuideId,text:guide.innerText},fatal:s.fatal,nativeFallback:s.actualNativeFallback,resourcePreview:e?.actualR41ResourcePreview??null,rasterBudget:e?.actualR32RasterBudget??null};}""")
   def raw_ack(prior,typ,label,seconds=14):
    until=min(deadline,time.monotonic()+seconds);q={};samples=[]
    while time.monotonic()<until:
     # Existing narrow actual probe is read-only and filters request floor.
     probe=page.evaluate("(id)=>ValleyCrownRenderStatus.readActionProbe(id)",prior)
     req=next((r for r in probe.get('requests') or [] if r.get('type')==typ and r.get('request_id',0)>prior),None)
     ack=next((r for r in probe.get('replies') or [] if req and r.get('request_id')==req.get('request_id') and r.get('session')==req.get('session')),None)
     samples.append(probe);data[label]={'request':req,'reply':ack,'probe_samples':samples[-4:]};persist_all()
     if ack:
      q=action_state();data[label]['live']=q;persist_all();return req,ack,q
     if probe.get('fatal') or probe.get('actualNativeFallback') or ((probe.get('native') or {}).get('native_viewport_recovery') or {}).get('hold'):break
     page.wait_for_timeout(650)
    raise RuntimeError('No exact native '+label+' response; single actual touch, no retry')
   history={}
   def history_read(q):
    for side in ('native','displayed'):
     for row in (q.get(side) or {}).get('actors',[]):
      if row.get('has_cargo') is True and row.get('amount',0)>0 and row.get('material') in (0,1,2):
       history.setdefault(str(row['id']),{})[str(row['material'])]={'tick':q[side]['tick'],'sequence':q[side]['sequence'],'side':side,'actor':row}
   # Aiming only; never mutate native model or supply artificial gesture.
   expression="""history=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world');
    if(!n?.active||!d?.active||n.paused||d.paused||!n.input_allowed||!d.input_allowed||n.session!==d.session||e?.session!==d.session||e.sequence!==d.sequence||e.actual_backend!=='webgl2'||e.missing?.length||n.hud.selected.length||d.hud.selected.length||n.hud.pending||d.hud.pending||n.hud.rally||d.hud.rally||n.hud.facility!==-1||d.hud.facility!==-1||JSON.stringify(n.view)!==JSON.stringify(d.view)||!c)return false;
    const v=d.view,[x,y,w,h]=v.logical_rect,r=c.getBoundingClientRect(),H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;
    const project=p=>{const delta=p.map((z,i)=>z-v.position[i]),dot=b=>b.reduce((a,z,i)=>a+z*delta[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/W),r.top+r.height*(.5-dot(v.basis[1])/H)]};
    const point=q=>project([q.world[0],q.world[1]+.52,q.world[2]]),dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),near=(a,b)=>Math.hypot(a[0]-b[0],a[2]-b[2]);
    const exclusions=[...n.hud.world_input_exclusions,...d.hud.world_input_exclusions,...n.hud.commands.map(z=>z.rect),...d.hud.commands.map(z=>z.rect)];
    const hit=([px,py])=>{const at=[x+(px-r.left)*w/r.width,y+(py-r.top)*h/r.height];return px>r.left+4&&px<r.right-4&&py>r.top+4&&py<r.bottom-4&&document.elementFromPoint(px,py)===c&&!exclusions.some(([a,b,u,v])=>at[0]>=a&&at[0]<a+u&&at[1]>=b&&at[1]<b+v)};
    const current=(s,cell)=>{const t=s.terrain,i=(cell[1]+t.radius)*t.width+cell[0]+t.radius;return cell.every(x=>Number.isInteger(x)&&Math.abs(x)<t.radius)&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i])};
    const live=d.actors.filter(z=>z.hp>0),all=[...d.actors,...n.actors].filter(z=>z.hp>0);let cand=[];
    for(const q of live){if(q.seat!==d.seat||q.kind!=='worker'||q.has_cargo||q.cargo_amount!==0||!['idle','gather'].includes(q.mode)||String(q.visual?.clip).toLowerCase()==='walk'||!current(d,q.cell))continue;
      const z=n.actors.find(a=>a.id===q.id&&a.hp>0&&a.seat===n.seat&&a.kind==='worker'&&a.mode===q.mode&&!a.has_cargo&&a.cargo_amount===0&&String(a.visual?.clip).toLowerCase()!=='walk'&&a.world.every((v,i)=>Math.abs(v-q.world[i])<.02));if(!z||!current(n,z.cell))continue;
      const p=point(q);if(!hit(p)||all.some(a=>a.id!==q.id&&dist(point(a),p)<=16)||!e.actors?.some(a=>a.id===q.id&&a.kind==='worker'&&a.position.every((v,i)=>Math.abs(v-q.world[i])<.002)))continue;
      const stocks=d.stocks.filter(k=>k.owner===d.seat&&k.left>0&&k.kind===2&&current(d,k.cell)&&n.stocks.some(b=>b.id===k.id&&b.owner===n.seat&&b.kind===k.kind&&b.left>0&&current(n,b.cell))).map(k=>({...k,distance:near(k.world,q.world)})).filter(k=>k.distance<=15).sort((a,b)=>a.distance-b.distance);
      if(!stocks.length)continue;
      const observed=Object.values(history[String(q.id)]??{}).filter(a=>a.actor.material!==2).sort((a,b)=>b.tick-a.tick)[0]??null;
      cand.push({id:q.id,point:p,world:q.world,mode:q.mode,priorObservedDifferent:observed,stock:stocks[0],score:Number(q.mode==='idle')*1e4+Number(!!observed)*1000-stocks[0].distance*10});}
    cand.sort((a,b)=>b.score-a.score||a.id-b.id);return cand.length?{...cand[0],session:n.session,tick:n.tick,sequence:n.sequence,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0))}:false;
   }"""
   aim=None;until=min(deadline,time.monotonic()+16)
   while time.monotonic()<until:
    aim=page.evaluate(expression,history)
    if aim:break
    check_playable('one selection aim');page.wait_for_timeout(650)
   assert aim,'No safely isolated stationary own empty worker within one selection budget'
   data['worker_aim']=aim;data['observed_prior_material_only']=history;data['selection_attempted']=True;persist_all()
   page.touchscreen.tap(*aim['point']);data['selection_sent']=True;persist_all()
   req,ack,q=raw_ack(aim['priorRequest'],'tap','selection')
   worker=aim['id']
   data['selection_pass']=bool(ack.get('accepted') is True and req.get('session')==ack.get('session')==aim['session'] and ack.get('request_id')==req.get('request_id') and ack.get('selected')==[worker]);persist_all()
   assert data['selection_pass'],'Actual native selected actor differs; no second selection'
   # Resolve newly visible selected-worker resource action from actual enabled
   # button and exact matched native/displayed one worker. No hidden command.
   kind=2
   def eligible(q):
    n=q.get('native') or {};d=q.get('displayed') or {};e=q.get('render') or {}
    if not (n.get('selected')==d.get('selected')==[worker] and n.get('session')==d.get('session')==e.get('session')==aim['session'] and n.get('facility')==d.get('facility')==-1 and e.get('sequence')==d.get('sequence') and not n.get('hold') and n.get('inputAllowed') and d.get('inputAllowed')):return None
    ns=next((a for a in n['actors'] if a['id']==worker),None);ds=next((a for a in d['actors'] if a['id']==worker),None)
    if not ns or not ds or ns['has_cargo'] or ds['has_cargo'] or ns['amount']!=0 or ds['amount']!=0:return None
    buttons=[b for b in q.get('controls') or [] if b['kind']==kind and b['visible'] and not b['disabled'] and b['hit'] and min(b['box'][2:])>=44]
    if len(buttons)!=1:return None
    target=(buttons[0].get('dataset') or {}).get('r40TargetStock','')
    if not target.isdigit():return None
    stock=next((v for v in n['stocks'] if v['id']==int(target) and v['kind']==kind),None)
    if not stock or math.hypot(stock['world'][0]-ns['world'][0],stock['world'][2]-ns['world'][2])>15:return None
    return buttons[0]
   # If no current on-screen Iron shortcut exists, an optional single actual
   # locator may bring an already-current rendered stock into frame. A locator
   # is camera-only; no assignment implied by pan or the later guide marker.
   def touchable(row):return row and row['visible'] and not row['disabled'] and row['hit'] and min(row['box'][2:])>=44
   def locate_once(pre):
    launch=next((v for v in pre.get('locator') or [] if v['launch'] and touchable(v)),None)
    if not launch:return False
    data['locator_launch_touch']=launch;persist_all();page.touchscreen.tap(*launch['point'])
    now=action_state();choice=next((v for v in now.get('locator') or [] if not v['launch'] and v['kind']==kind and touchable(v) and str(v.get('stock')).isdigit()),None)
    data['locator_material_choice']=choice;persist_all()
    if not choice:return False
    prior=max([0]+[r.get('request_id',0) or 0 for r in now['requests']+now['replies']])
    target=int(choice['stock']);data['locator_actual_touch_attempted']=True;persist_all();page.touchscreen.tap(*choice['point'])
    req,ack,post=raw_ack(prior,'r41-native-stock-locate','locator_ack',seconds=10)
    end=min(deadline,time.monotonic()+8);receipt=None;guide=None
    while time.monotonic()<end:
     receipt=next((r for r in post['requests'] if r.get('type')=='r41-native-stock-locate-receipt' and r.get('request_id')==req.get('request_id') and r.get('session')==req.get('session')),None)
     guide=next((r for r in post['requests'] if r.get('type')=='r41-stock-guide-observed' and r.get('request_id')==req.get('request_id') and r.get('session')==req.get('session')),None)
     if receipt and guide:break
     if not (post.get('native') or {}).get('inputAllowed'):break
     page.wait_for_timeout(650);post=action_state()
    confirmed=bool(req.get('native_camera_only') is True and req.get('assignment_issued') is False and req.get('stock_id')==target and req.get('resource_kind')==kind and req.get('selected_ids')==[worker] and ack.get('request_id')==req.get('request_id') and ack.get('session')==req.get('session')==aim['session'] and ack.get('accepted') is True and receipt and receipt.get('nativeAccepted') is True and receipt.get('selection_unchanged') is True and receipt.get('camera_changed') is True and receipt.get('confirmed') is True and receipt.get('assignment_issued') is False and receipt.get('stock_id')==target and receipt.get('resource_kind')==kind)
    presented=bool(confirmed and guide and guide.get('actual_current_render') is True and guide.get('assignment_issued') is False and guide.get('stock_id')==target and guide.get('resource_kind')==kind and guide.get('sequence',-1)>=receipt.get('sequence',0) and (post.get('guide') or {}).get('stock')==str(target))
    data['locator_proof']={'camera_only_confirmed':confirmed,'actual_guide_observed':presented,'request':req,'reply':ack,'receipt':receipt,'guide_receipt':guide,'current_visible_guide':post.get('guide')};persist_all()
    return confirmed
   control=None;until=min(deadline,time.monotonic()+16);locator_attempted=False
   while time.monotonic()<until:
    q=action_state();history_read(q);control=eligible(q)
    if control:break
    if not locator_attempted and any(v['launch'] and touchable(v) for v in q.get('locator') or []):
     locator_attempted=True;located=locate_once(q)
     if located:until=min(deadline,time.monotonic()+12)
    check_playable('actual selected-worker shortcut readiness');page.wait_for_timeout(650)
   assert control,'No actual enabled 44px Iron resource shortcut for exact empty selected worker'
   sampled_stock_id=int(control['dataset']['r40TargetStock'])
   prior=max([0]+[r.get('request_id',0) or 0 for r in q['requests']+q['replies']])
   data['resource_before']={'control':control,'state':q,'priorRequest':prior,'prior_material_history':history}
   data['resource_shortcut_tap_attempted']=True;persist_all()
   page.touchscreen.tap(*control['point']);data['resource_shortcut_tap_sent']=True;persist_all()
   rq,ap,post=raw_ack(prior,'r40-native-resource-order','resource_ack',seconds=15)
   # Native ack and app-specific acknowledgement receipt must join exactly same
   # request/session; either separately label raw partial results.
   until=min(deadline,time.monotonic()+6)
   while True:
    o=order_gate(q,post,rq,ap,worker,kind,prior,sampled_stock_id);data['resource_order_gate']=o;persist_all()
    if o['pass'] or time.monotonic()>=until:break
    page.wait_for_timeout(350);post=action_state()
   print('ACTUAL RESOURCE SHORTCUT',json.dumps(o,ensure_ascii=False),flush=True)
   assert o['pass'],'Trusted click exact local target and native/UI material receipt not established; no retry'
   stock_id=o['stock_id']; stock_cell=o['stock_cell']
   data['click_target_vs_earlier_poll']={'actual_clicked_stock_id':stock_id,'earlier_sampled_stock_id':sampled_stock_id,'same':stock_id==sampled_stock_id};persist_all()
   # Observe only the same worker positive matching cargo after this ack.
   # Empty selected worker is not necessarily a newly assigned worker; report
   # causal scope separately and do not infer from bank growth.
   samples=[];until=min(deadline-5,time.monotonic()+82);cargo={};found=False;native_witness=None;capture_once=False
   assignment=None;loaded_exact=None;deposit=None
   baseline=(o['actual_click_witness'].get('live_logistics') or {});old_row=next((z for z in baseline.get('workers') or [] if z.get('worker')==worker),None)
   data['native_logistics_click_baseline']=baseline or None;data['native_logistics_prior_stock']=old_row.get('stock') if old_row else None;persist_all()
   while time.monotonic()<until:
    z=action_state();samples.append({k:z[k] for k in ('native','displayed','render','controls','workerDuty','fatal','nativeFallback','resourcePreview','rasterBudget')});cargo=cargo_gate(q,z,ap,worker,kind,native_witness)
    logistics=logistics_gate(z,ap,worker,kind,stock_id,stock_cell)
    if logistics['exact_selected_stock_observed'] and assignment is None:assignment=logistics
    if logistics['native_loaded_iron_from_exact_stock'] and loaded_exact is None:loaded_exact=logistics
    if logistics['native_exact_deposit_event'] and deposit is None:deposit=logistics
    data['native_logistics_observation']={'latest':logistics,'first_current_exact_stock':assignment,'first_loaded_from_exact_stock':loaded_exact,'first_exact_deposit_event':deposit}
    data['cargo_observation']={'gate':cargo,'latest':samples[-1],'samples_count':len(samples)}
    write_atomic('cargo-observations.json',samples);persist_all()
    if cargo['native_positive']:
     native_witness=native_witness or cargo;data.setdefault('first_native_matching_cargo',samples[-1]);persist_all()
    if cargo['pass']:
     found=True;data.setdefault('first_matching_rendered_cargo',cargo)
     if not capture_once and time.monotonic()<until-8:
      capture_once=True
      before=action_state();left=max(.2,min(8,until-time.monotonic()))
      try:
       method=actual_cdp_png(a.out/'actual-r42-resource-cargo.png',seconds=left);after=action_state()
       before_c=cargo_gate(q,before,ap,worker,kind,native_witness);after_c=cargo_gate(q,after,ap,worker,kind,native_witness);bracketed=before_c['pass'] and after_c['pass']
       name='actual-r42-resource-cargo.png'
       if not bracketed:
        name='diagnostic-r42-resource-cargo.png';(a.out/'actual-r42-resource-cargo.png').rename(a.out/name)
       data.setdefault('actual_capture_checkpoints',{})[name]={'before':before,'after':after,'actual_screenshot':True,'capture':method,'same_actual_cargo_bracket':bracketed,'before_gate':before_c,'after_gate':after_c}
       data['actual_cargo_capture_pass']=bracketed
      except Exception as capture_error:
       data['cargo_capture_error']=repr(capture_error)
      persist_all()
    if found and deposit:break
    if z.get('fatal') or z.get('nativeFallback') or (z.get('native') or {}).get('hold') or (z.get('native') or {}).get('paused'):break
    page.wait_for_timeout(1300)
   data['same_worker_cargo_observed']=found
   data['native_exact_stock_observed']=bool(assignment);data['native_exact_stock_loaded']=bool(loaded_exact);data['native_exact_deposit_verified']=bool(deposit)
   data['cargo_causal_scope']='actual_click_native_prior_different_stock' if old_row and old_row.get('stock')!=stock_id and assignment else 'matching_same_stock_post_ack_prior_job_not_distinguished'
   persist_all()
   # Full functional pass requires changed native cargo with exact render
   # association; a screenshot can become diagnostic when cargo is deposited
   # during readback. The first R40 opening screenshot has its own art proof.
   data['final_runtime']=check_playable('post resource action')
   data['functional_pass']=bool(data['opening_pass'] and data['selection_pass'] and o['pass'] and found and not inactive(data['final_runtime']))
   data['pass']=bool(data['functional_pass'] and assignment and loaded_exact and deposit)
   write_atomic('resource-shortcut-proof.json',{'scope':'one actual native shortcut and matching same actor cargo, optional actual camera-only stock locator; opening capture intentionally skipped','order':o,'cargo':data.get('first_matching_rendered_cargo') or cargo,'exact_native_logistics':data.get('native_logistics_observation'),'functional_pass':data.get('functional_pass'),'causal_scope':data['cargo_causal_scope'],'cargo_capture_bracket':data.get('actual_cargo_capture_pass',False),'pass':data['pass']})
   persist_all();capture_trace_once()
  except Exception as exc:
   data['failure']=repr(exc);data['pass']=False
   # This handler executes INSIDE sync_playwright and BEFORE browser closure.
   # Preserve exact live DOM hit geometry and native status without retries.
   if page:
    try:
     if 'action_state' in locals():data['failure_action_observation']=action_state()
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
