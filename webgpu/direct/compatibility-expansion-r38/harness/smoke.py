#!/usr/bin/env python3
"""Cloud-only R38 qualification: one actual Timber4 paid building, completed native footprint plus exact R37/R38 art in live renderer and genuine capture. No repeated scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math,hashlib
from pathlib import Path
from proof import gate,bracket,baseline_compare,projected_bounds
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r38.html');p.add_argument('--match-budget',type=int,default=220);p.add_argument('--kind',choices=('barracks','housing'),default='barracks');p.add_argument('--baseline-receipt',type=Path,default=Path('/tmp/vc-r33-smoke/receipt.json'));p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True;a.out.mkdir(parents=True,exist_ok=True);assert 1<=a.match_budget<=240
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
data={'scope':'R38 single actual Timber4 match: native paid construction through completed same-site R37/R38 art and genuine captured current frame; no additional gameplay scenario or full-match claim','steps':[],'errors':[],'private':True,'webgpu_admission':False};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r38-actual-profile-')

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
   data['opening']=page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),n=s.native,e=s.evidence;return {tick:n.tick,camera:n.view,bank:n.hud.bank,backend:e.actual_backend,terrain:e.currentTerrainArt,woodland:e.actualCurrentWoodlandFloor,tufts:e.currentTufts,storehouse:e.actualR3StorehouseSource,settlement:e.tevy,topology:e.terrain,staticRows:e.staticRows,woods:e.currentWoodsArt,nonwood:e.currentNonwoodArt,fog:e.currentFogVeil,lighting:e.lighting,actors:e.actors,missing:e.missing,draws:e.draws,actualR14Throughput:e.actualR14Throughput,actualR15Throughput:e.actualR15Throughput,actualR28Evidence:Object.fromEntries(Object.entries(e).filter(([k])=>k.includes("R29")||k.includes("R31")||k.includes("R32")||k.includes("R33")||k.includes("R34")||k.includes("R35")||k.includes("R36")||k.includes("R37")||k.includes("R38")))}}""")
   data['runtime_post_opening']=check_playable('opening after actual native advancement; no readback')
   data['opening_pass']=True;persist_all()
   # Do not spend a GPU readback on a duplicate opening. One real screenshot is reserved for completed architecture.
   kind=a.kind;data['paid_build_kind']=kind;persist_all()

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
     if(typ==='ground'){
       const nv=n.view,sameView=Math.abs(v.orthographic_size-nv.orthographic_size)<1e-5&&v.position.every((z,i)=>Math.abs(z-nv.position[i])<1e-4)&&v.basis.every((u,i)=>u.every((z,j)=>Math.abs(z-nv.basis[i][j])<1e-5))&&v.logical_rect.every((z,i)=>Math.abs(z-nv.logical_rect[i])<1e-4);
       if(!sameView||n.hud.pending||s.hud.pending||n.hud.selected.length!==1||s.hud.selected.length!==1||n.hud.facility!==-1||s.hud.facility!==-1||st.evidence.sequence!==s.sequence||n.session!==s.session)return false;
     }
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
     const taken=[...s.actors,...s.stocks,...s.keeps,...s.sites,...s.flags,...n.actors,...n.stocks,...n.keeps,...n.sites,...n.flags].flatMap(q=>[q.cell,...(q.footprint??[]),...(q.cells??[])]).filter(a=>Array.isArray(a)&&a.length===2);
     const rad=typ==='ground'?0:kind==='housing'?1:2;
     for(let dist=4;dist<=14;dist++)for(const [dx,dz] of [[dist,0],[0,dist],[-dist,0],[0,-dist],[dist,dist],[-dist,dist],[dist,-dist],[-dist,-dist]]){
       const cell=[row.cell[0]+dx,row.cell[1]+dz];
       if(exclude?.some(q=>String(q)===String(cell)))continue;
       const pts=[];for(let y=-rad;y<=rad;y++)for(let x=-rad;x<=rad;x++)if(kind==='market'||rad!==2||Math.abs(x)+Math.abs(y)<=3)pts.push([cell[0]+x,cell[1]+y]);
       if(pts.some(q=>{const i=(q[1]+t.radius)*t.width+q[0]+t.radius;return !t.current[i]||!t.explored[i]||!(typ==='ground'?[1,3]:[1,2,3]).includes(t.known[i])||taken.some(a=>Math.hypot(a[0]-q[0],a[1]-q[1])<2)}))continue;
       const point=project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]);if(!hit(point)||near(point)<18)continue;
       if(typ==='ground'){
         const nt=n.terrain,idx=(cell[1]+nt.radius)*nt.width+cell[0]+nt.radius;
         const logical=[x+(point[0]-r.left)*w/r.width,y+(point[1]-r.top)*h/r.height];
         if(!nt.current[idx]||!nt.explored[idx]||![1,3].includes(nt.known[idx])||[...s.hud.world_input_exclusions,...s.hud.commands.map(q=>q.rect)].some(([x,y,w,h])=>logical[0]>=x&&logical[0]<x+w&&logical[1]>=y&&logical[1]<y+h))continue;
         if(n.actors.some(q=>{const p=project([q.world[0],q.world[1]+.52,q.world[2]]);return q.hp>0&&Math.hypot(p[0]-point[0],p[1]-point[1])<18}))continue;
       }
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
    data.setdefault('trusted_action_receipts',[]).append({'target':p,'native_reply':q});persist_all()
    data['steps'].append({'target':p,'reply':q,'observed':status()});print('TOUCH',p.get('row',{}).get('action',p.get('cell',p.get('id'))),q.get('accepted'),flush=True)
    check_playable('after touch');assert q['accepted'],q
    return q
   chosen=pick('worker');data['worker_stationary_aim']=chosen;persist_all();assert isinstance(chosen,dict),'No actual stationary worker';start=tap(chosen)
   worker=chosen['id'];assert worker in start['selected'],start
   wait_native("id=>ValleyCrownRenderStatus.read().displayed?.hud.selected.includes(id)",arg=worker,timeout=8000)
   data['selection_pass']=True;persist_all();page.wait_for_timeout(1100)
   # Native command deck is the sole authority for a button and its cost.
   # Navigation is bounded; never click a hidden/unbound command.
   actions=['barracks','grand_barracks'] if kind=='barracks' else ['housing']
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
   site=sites[0];assert site['owner']==0 and site['kind']==kind and site['cell']==point['cell'] and len(site['footprint'])==(21 if kind=='barracks' else 9) and not site['done'],site
   expected=70 if kind=='barracks' else 45
   delta=cost_before[1]-fresh['bank'][1]
   data['payment']={'before':cost_before,'after':fresh['bank'],'expected_wood':expected,'observed_wood_delta':delta,'site':sites[0]}
   data['construction_site_pass']=True
   data['exact_debit_pass']=delta==expected
   data['paid_pass']=data['exact_debit_pass'];data['bank_observation_scope']='exact immediate native preview/commit receipts' if kind=='barracks' else 'native pre-tap sample versus paid reply; unrelated concurrent economy possible'
   site_id=sites[0]['id'];persist_all();check_playable('native paid site; no readback')
   # A single real paid site observation; no artificial tick, extra orders or replay.
   wall_budget=max(1,deadline-time.monotonic()-16)
   observation=data['construction_observation']={'site_id':site_id,'builder_id':worker,'budget_seconds':wall_budget,'samples':[],'no_native_speed_or_rules_mutated':True}
   obs_start=time.monotonic()
   def write_atomic(name,value):
    path=a.out/name;tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2));tmp.replace(path)
   def watch_site():
    q=page.evaluate("""({site_id,worker})=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed;const sample=z=>z&&({session:z.session,tick:z.tick,sequence:z.sequence,paused:z.paused,active:z.active,inputAllowed:z.input_allowed,hold:z.native_viewport_recovery?.hold??false,bank:z.hud?.bank,site:z.sites?.find(q=>q.id===site_id)??null,builder:z.actors?.find(q=>q.id===worker)??null});return {native:sample(n),displayed:sample(d),fatal:s.fatal,nativeFallback:s.actualNativeFallback,render:s.evidence&&{session:s.evidence.session,sequence:s.evidence.sequence,status:s.evidence.status,backend:s.evidence.actual_backend,missing:s.evidence.missing}}}""",{'site_id':site_id,'worker':worker})
    q['elapsed_seconds']=round(time.monotonic()-obs_start,3);observation['samples'].append(q);write_atomic('construction-observation.json',observation)
    z=q['native'] or {};site=z.get('site') or {}
    print('CONSTRUCTION',json.dumps({'elapsed_seconds':q['elapsed_seconds'],'tick':z.get('tick'),'site_id':site.get('id'),'done':site.get('done'),'progress':site.get('construction_art_pose'),'builder_mode':(z.get('builder') or {}).get('mode')},ensure_ascii=False),flush=True)
    return q
   q=watch_site();last_tick=(q.get('native') or {}).get('tick');last_advance=time.monotonic()
   while not ((q.get('native') or {}).get('site') or {}).get('done'):
    check_playable('watch actual paid building')
    if time.monotonic()-obs_start>=wall_budget or deadline-time.monotonic()<16:
     observation['outcome']='native completion not observed within single explicit budget';break
    if time.monotonic()-last_advance>=35:
     observation['outcome']='native tick did not advance for 35 wall seconds';break
    if ((q.get('native') or {}).get('site') or {}).get('construction_art_pose',{}).get('native_halted'):
     observation['outcome']='native site halted; no retry';break
    page.wait_for_timeout(2500);q=watch_site()
    if (q.get('native') or {}).get('tick')!=last_tick:
     last_tick=(q.get('native') or {}).get('tick');last_advance=time.monotonic()
   data['native_completed_pass']=bool(((q.get('native') or {}).get('site') or {}).get('done'))
   if not data['native_completed_pass']:
    write_atomic('construction-observation.json',observation);persist_all();raise RuntimeError(observation.get('outcome','native building not completed'))
   data['completed']={'site':q['native']['site'],'tick':q['native']['tick'],'bank':q['native']['bank']};persist_all()
   wait_native('id=>ValleyCrownRenderStatus.read().displayed?.sites?.some(q=>q.id===id&&q.done===true)',arg=site_id,timeout=12000)
   data['displayed_completed_pass']=True;persist_all()
   def art_checkpoint():
    # Read one immutable full status copy; the exact renderer row, corresponding native/displayed site, and capture viewport.
    return page.evaluate("""({site_id,kind})=>{const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence,id='site:'+site_id,c=document.querySelector('canvas.vc-world');const sample=z=>z&&({session:z.session,tick:z.tick,sequence:z.sequence,seat:z.seat,active:z.active,paused:z.paused,inputAllowed:z.input_allowed,hold:z.native_viewport_recovery?.hold??false,bank:z.hud?.bank,camera:z.view,site:z.sites?.find(q=>q.id===site_id)??null});const row=(kind==='barracks'?e?.actualCurrentBarracks:e?.tevy)?.rendered?.find(x=>x.id===id&&x.kind===kind);return {native:sample(n),displayed:sample(d),render:e&&{session:e.session,tick:e.tick,sequence:e.sequence,status:e.status,backend:e.actual_backend,missing:e.missing,row:row??null,staticRow:e.staticRows?.find(q=>q.id===id)??null},fatal:s.fatal,nativeFallback:s.actualNativeFallback,canvas:c?.getBoundingClientRect()?.toJSON()??null,viewport:[innerWidth,innerHeight]}}""",{'site_id':site_id,'kind':kind})
   before_art=art_checkpoint();art_gate=gate(before_art,site,ack['session'])
   until=min(deadline-12,time.monotonic()+10)
   while not art_gate['pass'] and time.monotonic()<until:
    check_playable('completed native site awaits exact live art');page.wait_for_timeout(700);before_art=art_checkpoint();art_gate=gate(before_art,site,ack['session'])
   data['completed_render_evidence']=before_art;data['completed_same_site_mesh']=art_gate
   data['completed_mesh_pass']=art_gate['pass'];data['completed_pass']=art_gate['pass'];observation['outcome']='native completed, same-site model proof '+('passed' if art_gate['pass'] else 'not confirmed')
   write_atomic('construction-observation.json',observation);write_atomic('completed-art-receipt.json',{'checkpoint':before_art,'proof':art_gate,'paid_site':site});persist_all()
   print('COMPLETED ART',json.dumps(art_gate,ensure_ascii=False),flush=True)
   assert art_gate['pass'],{'same_site_art_gate':art_gate}
   # One genuine actual capture. Re-check exact current art both sides of the readback.
   check_playable('before completed art screenshot')
   before_art=art_checkpoint();assert gate(before_art,site,ack['session'])['pass'],'exact current model changed before capture'
   name='actual-r38-completed-'+kind+'.png'
   data['capture_attempted']=True;persist_all()
   cap=actual_cdp_png(a.out/name,seconds=min(12,deadline-time.monotonic()))
   cap['sha256']=hashlib.sha256((a.out/name).read_bytes()).hexdigest()
   after_art=art_checkpoint();proof=bracket(before_art,after_art,site,ack['session'])
   clip=None
   try:clip=projected_bounds(before_art)
   except (TypeError,KeyError,ValueError,ZeroDivisionError,IndexError) as err:data['crop_aid_error']=repr(err)
   shot={'before':before_art,'after':after_art,'active_after':bool(proof['pass']),'actual_screenshot':True,'capture':cap,'same_completed_live_model_bracket':proof,'suggested_crop_xyxy':clip}
   if not proof['pass']:
    diag='diagnostic-'+name;(a.out/name).rename(a.out/diag);name=diag
   data.setdefault('actual_capture_checkpoints',{})[name]=shot
   if a.baseline_receipt.is_file():
    baseline=json.loads(a.baseline_receipt.read_text());data['baseline_comparison']=baseline_compare(baseline,before_art,after_art,site,ack['session'])
   data['actual_completed_art_capture_pass']=proof['pass']
   data['final_runtime']=runtime_checkpoint()
   data['pass']=bool(data['opening_pass'] and data['paid_pass'] and data['native_completed_pass'] and data['displayed_completed_pass'] and art_gate['pass'] and proof['pass'] and not inactive(data['final_runtime']))
   write_atomic('completed-art-receipt.json',{'paid_site':site,'proof':proof,'screenshot':name,'capture':cap,'suggested_crop_xyxy':clip,'baseline_comparison':data.get('baseline_comparison'),'final_pass':data['pass']})
   print('ACTUAL CAPTURE',json.dumps({'name':name,'sha256':cap['sha256'],'proof':proof['pass'],'crop':clip,'baseline_comparison_eligible':(data.get('baseline_comparison') or {}).get('eligible_for_same_camera_completed_stage_comparison')},ensure_ascii=False),flush=True)
   persist_all();capture_trace_once()
  except Exception as exc:
   data['failure']=repr(exc);data['pass']=False
   # This handler executes INSIDE sync_playwright and BEFORE browser closure.
   # Preserve exact live DOM hit geometry and native status without retries.
   if page:
    try:
     if 'status' in locals():data['failure_action_observation']=status()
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
