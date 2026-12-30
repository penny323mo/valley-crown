#!/usr/bin/env python3
"""Cloud-only R46 qualification: one actual Timber4 raw food/wood tap with native material acknowledgement and compact contextual feedback. No repeated scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math,hashlib
from pathlib import Path
from four_proof import cargo_gate,logistics_gate,direct_gate,switch_gate
from art_proof import selection_gate
from r46_proof import raw_order_gate,feedback_gate,capture_state_valid,capture_bracket,landscape_bracket
from aim_readiness import READY_FN
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r46.html');p.add_argument('--match-budget',type=int,default=120);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True
a.manifest_sha='94c535156fe0825b732370ea900d9f108541984268fb4c5dda8ef8c18a724e54';a.console_sha='0c4bb9480548329baab93221572e03b510994ba416692fde44d3e1c627a63b83';a.scene_sha='88007c819a95e52c6b68005b482d1a2c65362875ebac4828fa169a03071794ca'
assert hashlib.sha256((a.package.parent/'manifest.json').read_bytes()).hexdigest()==a.manifest_sha,'exact integrated manifest pin required'
assert hashlib.sha256((a.package/'runtime/compatibility-expansion-r46-console.mjs').read_bytes()).hexdigest()==a.console_sha,'exact integrated console pin required'
assert hashlib.sha256((a.package/'runtime/compatibility-expansion-r46-scene.mjs').read_bytes()).hexdigest()==a.scene_sha,'exact integrated scene pin required'
a.out.mkdir(parents=True,exist_ok=False);assert 1<=a.match_budget<=240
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
data={'scope':'R46 one real opening, bounded physical direct worker selection, one distinct raw visible food/wood stock-centre tap, native material ACK and compact R46 receipt, independently observed cargo if available; no second selection/order, no iron repetition, one actual screenshot attempt','steps':[],'errors':[],'private':True,'webgpu_admission':False,'manifest_sha256':a.manifest_sha,'console_sha256':a.console_sha,'scene_sha256':a.scene_sha,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256(Path(__file__).with_name('r46_proof.py').read_bytes()).hexdigest()};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r46-actual-profile-')

try:
 with sync_playwright() as p:
  try:
   env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
   def start_browser():
    context=p.chromium.launch_persistent_context(profile.name,executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'],viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
    q=context.pages[0] if context.pages else context.new_page()
    q.on('pageerror',lambda e:data['errors'].append(str(e)))
    q.add_init_script("""window.__vcR43Trusted=[];addEventListener('pointerdown',e=>{const t=e.target.closest?.('button[data-r43-switch-worker]')??e.target;if(t?.matches?.('button[data-r43-switch-worker],canvas.vc-world')){window.__vcR43Trusted.push({event:'down',trusted:e.isTrusted,type:e.pointerType,target:t.matches('canvas.vc-world')?'battlefield':'worker-switch',point:[e.clientX,e.clientY],actor:t.dataset?.r43ActorId??null,at:performance.now()});if(window.__vcR43Trusted.length>24)window.__vcR43Trusted.shift();}},true);addEventListener('pointerup',e=>{const t=e.target.closest?.('button[data-r43-switch-worker]')??e.target;if(t?.matches?.('button[data-r43-switch-worker],canvas.vc-world')){window.__vcR43Trusted.push({event:'up',trusted:e.isTrusted,type:e.pointerType,target:t.matches('canvas.vc-world')?'battlefield':'worker-switch',point:[e.clientX,e.clientY],actor:t.dataset?.r43ActorId??null,at:performance.now()});if(window.__vcR43Trusted.length>24)window.__vcR43Trusted.shift();}},true);""")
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
   data['opening_pass']=True;data['opening_art_capture_skipped']='Command-first R46; at most one actual battle capture at terminal outcome'
   persist_all()
   # Install a narrow observer once, on the actual label and exact native rail
   # attributes only; no global subtree watcher, no simulated UI action.
   page.evaluate("""()=>{const host=document.querySelector('.vc-battle'),label=host?.querySelector('.vc-world-feedback-label'),msg=host?.querySelector('.vc-r31-status-rail'),native=msg?.querySelector('.vc-r31-native-status'),res=host?.querySelector('.vc-r40-gather-status');
    if(!host||!label||!msg||!native)throw Error('R46 actual contextual HUD nodes unavailable');
    const visible=x=>!!x&&!x.hidden&&getComputedStyle(x).display!=='none'&&getComputedStyle(x).visibility!=='hidden'&&x.getBoundingClientRect().width>0&&x.getBoundingClientRect().height>0;
    // Evaluate only one bounded scalar row for actual mutation, retaining no
    // scene arrays, asset pixels or per-frame histories.
    const read=()=>({at:performance.now(),request:label.dataset.r46Request??null,session:label.dataset.r46Session??null,material:label.dataset.r46Material??null,proof:label.dataset.r46Proof??null,tone:label.dataset.tone??null,visible:visible(label),visibleCount:[...host.querySelectorAll('.vc-world-feedback-label')].filter(visible).length,icon:!!label.querySelector('.vc-world-feedback-symbol svg'),title:label.querySelector('.vc-r46-feedback-title')?.textContent??null,detail:label.querySelector('.vc-r46-feedback-detail')?.textContent??null,nativeText:native.textContent,nativeEchoHidden:!visible(native),nativeEchoMarker:msg.dataset.r46NativeEcho==='true',resourceStatusVisible:visible(res)&&!!res.textContent,resourceRequest:res?.dataset.r46Request??null});
    window.__vcR46Trace=[];window.__vcR46Read=read;let key='';
    const sample=()=>{const q=read(),{at,...rest}=q,k=JSON.stringify(rest);if(k!==key){key=k;window.__vcR46Trace.push(q);if(window.__vcR46Trace.length>30)window.__vcR46Trace.shift();}};
    const o=new MutationObserver(sample);o.observe(label,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['hidden','data-tone','data-r46-request','data-r46-proof','data-r46-session','data-r46-material']});o.observe(msg,{attributes:true,attributeFilter:['data-r46-native-echo']});o.observe(native,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['hidden']});if(res)o.observe(res,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['data-r46-echo','data-r46-request','data-r46-session']});
    sample();return true;}""")
   def action_state():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;
      const minCSS=r=>!!r&&r.width>=44&&r.height>=44;const pack=x=>x&&({tick:x.tick,sequence:x.sequence,session:x.session,active:x.active,paused:x.paused,inputAllowed:x.input_allowed,hold:!!x.native_viewport_recovery?.hold,seat:x.seat,selected:x.hud?.selected,facility:x.hud?.facility,status:x.hud?.status,bank:x.hud?.bank,logistics:x.own_logistics_current??null,actors:x.actors.filter(q=>q.seat===x.seat&&q.kind==='worker').map(q=>({id:q.id,seat:q.seat,kind:q.kind,mode:q.mode,selected:q.selected,world:q.world,cell:q.cell,hp:q.hp,amount:q.cargo_amount,material:q.cargo_material,has_cargo:q.has_cargo,clip:q.visual?.clip})),stocks:x.stocks.filter(q=>q.owner===x.seat&&q.left>0).map(q=>({id:q.id,kind:q.kind,owner:q.owner,cell:q.cell,world:q.world,left:q.left}))});
      const controls=[...document.querySelectorAll('button[data-r40-gather-kind]')].map(b=>{const r=b.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],visible=!b.hidden&&r.width>0&&r.height>0&&getComputedStyle(b).display!=='none'&&getComputedStyle(b).visibility==='visible';return {kind:Number(b.dataset.r40GatherKind),text:b.innerText,disabled:b.disabled,visible,box:[r.x,r.y,r.width,r.height],point,hit:visible&&document.elementFromPoint(...point)?.closest('button')===b,dataset:{...b.dataset}};});
      const locator=[...document.querySelectorAll('button[data-r41-stock-locator],button[data-r41-stock-locate-kind]')].map(b=>{const r=b.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],visible=!b.hidden&&r.width>0&&r.height>0&&getComputedStyle(b).display!=='none'&&getComputedStyle(b).visibility==='visible';return {launch:b.dataset.r41StockLocator==='true',kind:b.dataset.r41StockLocateKind===undefined?null:Number(b.dataset.r41StockLocateKind),stock:b.dataset.r41TargetStock??null,visible,disabled:b.disabled,hit:visible&&document.elementFromPoint(...point)?.closest('button')===b,box:[r.x,r.y,r.width,r.height],point};});
      const guide=document.querySelector('.vc-r41-stock-guide:not([hidden])'),duty=document.querySelector('.vc-detail[data-r42-worker-duty]'),switchButton=document.querySelector('button[data-r43-switch-worker=true]');const sr=switchButton?.getBoundingClientRect(),sp=sr&&[sr.x+sr.width/2,sr.y+sr.height/2];return {native:pack(n),displayed:pack(d),render:e&&{session:e.session,sequence:e.sequence,tick:e.tick,status:e.status,backend:e.actual_backend,missing:e.missing,actors:e.actors?.filter(q=>q.kind==='worker').map(q=>({id:q.id,kind:q.kind,position:q.position,exact:q.pose?.exact,cargo:q.pose?.actualR35NativeCargo??null}))},requests:s.requests,replies:s.replies,passive:s.passive??[],touchDiagnostic:JSON.parse(document.querySelector('.vc-battle')?.dataset.r44TouchDiagnostic||'[]'),trustedEvents:(window.__vcR43Trusted??[]).slice(-12),feedbackTrace:(window.__vcR46Trace??[]).slice(-30),feedbackNow:window.__vcR46Read?.()??null,switchWorker:switchButton&&{actor:switchButton.dataset.r43ActorId,enabled:!switchButton.hidden&&!switchButton.disabled&&minCSS(sr),hit:document.elementFromPoint(...sp)?.closest('button')===switchButton,point:sp,state:switchButton.dataset.r43State},workerDuty:duty?{dataset:duty.dataset.r42WorkerDuty,text:duty.innerText?.slice(0,500)}:null,controls,locator,guide:guide&&{stock:guide.dataset.r41StockGuideId,text:guide.innerText},fatal:s.fatal,nativeFallback:s.actualNativeFallback,resourcePreview:e?.actualR41ResourcePreview??null,rasterBudget:e?.actualR32RasterBudget??null};}""")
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
   expression="""()=>{const ready=READY_FN,h0=ValleyCrownRenderStatus.readRuntime(),v0=h0?.actualR28RenderDiagnostics?.lastRender,l0=h0?.actualR28RenderDiagnostics?.lastLease;if(!v0||!l0||performance.now()-v0.wall>250||performance.now()-l0.wall>250)return false;const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world');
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
      cand.push({id:q.id,point:p,world:q.world,mode:q.mode,score:Number(q.mode==='idle')*1e4});}
    cand.sort((a,b)=>b.score-a.score||a.id-b.id);const readiness=ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now());return cand.length&&readiness?{...cand[0],session:n.session,tick:n.tick,sequence:n.sequence,readiness,eventFloor:window.__vcR43Trusted?.at(-1)?.at??0,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0))}:false;
   }""".replace("READY_FN",READY_FN)
   order={};gate={}
   def capture_state():
    return page.evaluate("""()=>{const s=ValleyCrownRenderStatus.read(),h=ValleyCrownRenderStatus.readRuntime(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world'),r=c?.getBoundingClientRect(),css=c&&getComputedStyle(c),lease=h?.actualR28RenderDiagnostics?.lastLease;return {native:n&&{session:n.session,sequence:n.sequence,tick:n.tick,active:n.active,paused:n.paused,input_allowed:n.input_allowed,hold:n.native_viewport_recovery?.hold,view:n.view,keeps:n.keeps?.map(q=>({id:q.id,world:q.world,cell:q.cell,yaw:q.yaw,alive:q.alive}))},displayed:d&&{session:d.session,sequence:d.sequence,tick:d.tick,active:d.active,paused:d.paused,view:d.view,keeps:d.keeps?.map(q=>({id:q.id,world:q.world,cell:q.cell,yaw:q.yaw,alive:q.alive}))},render:e&&{session:e.session,sequence:e.sequence,tick:e.tick,status:e.status,backend:e.actual_backend,missing:e.missing,raster:e.actualR32RasterBudget,terrain:e.currentTerrainArt?.actualR46ConnectedGroundcover??null,terrainStatus:e.currentTerrainArt?.status,tuft:e.currentTufts?.actualR46ConnectedGroundcover??null,tuftStatus:e.currentTufts?.status,living:e.currentTufts?.actualR21LivingGrass,keepArt:e.tevy?.rendered?.filter(x=>x.kind==='town_center').map(x=>({id:x.id,world:x.world,yaw:x.yaw,actual_full_triangle_sat:x.actual_full_triangle_sat,triangles:x.triangles,actual_asset_sha:x.actual_asset_sha}))},lease,visible:!!(c&&r.width>0&&r.height>0&&css.visibility==='visible'&&css.display!=='none'&&!document.hidden&&!s.actualNativeFallback&&!s.fatal),viewport:[innerWidth,innerHeight],canvas:r&&[r.x,r.y,r.width,r.height],feedbackNow:window.__vcR46Read?.()??null};}""")
   def capture_battle_once(reason):
    if data.get('battle_capture_attempted') or not data.get('opening_pass'):return
    data['battle_capture_attempted']=True
    a0=capture_state()
    if not capture_state_valid(a0):
     data['capture_skipped']={'reason':'no exact current visible battle frame','before':a0};persist_all();return
    name='actual-r46-four-contextual-feedback.png'
    try:
     cap=actual_cdp_png(a.out/name,seconds=8);a1=capture_state();proof=capture_bracket(a0,a1,order,gate);land=landscape_bracket(a0,a1)
     if not proof['pass']:
      diag='actual-r46-four-groundcover.png' if land['pass'] else 'diagnostic-r46-four-battle.png';(a.out/name).rename(a.out/diag);name=diag
     data['actual_capture_checkpoints']={name:{'before':a0,'after':a1,'capture':cap,'actual_screenshot':True,'reason':reason,'feedback_bracket':proof,'groundcover_bracket':land}}
     data['capture_pass']=proof['pass'];data['groundcover_capture_pass']=land['pass']
    except Exception as exc:data['capture_error']=repr(exc)
    persist_all()
   aim=None;until=min(deadline,time.monotonic()+16);aim_reads=0
   while time.monotonic()<until and aim_reads<32:
    aim_reads+=1;aim=page.evaluate(expression)
    if aim:break
    page.wait_for_timeout(225)
   data['worker_aim_reads']=aim_reads
   assert aim,'No exact fresh isolated empty worker; no tap sent'
   data['worker_aim']=aim;data['selection_attempted']=True
   page.touchscreen.tap(*aim['point']);data['selection_sent']=True;persist_all()
   req,ack,q=raw_ack(aim['priorRequest'],'tap','selection')
   worker=aim['id']
   data['selection_gate']=selection_gate(aim,req,ack,q);data['selection_pass']=data['selection_gate']['pass'];persist_all()
   assert data['selection_pass'],'Exact actual selected worker not verified; no second selection'
   # A raw canvas touch on one source-qualified actual stock centre, NOT an
   # artificial shortcut click or internal worldTap bridge call. Reuse exact
   # current resource centre admission from source, not an ore ray or target ID.
   # Both materials can be considered read-only; only one actual tap is sent.
   RAW_AIM="""async worker=>{const ready=READY_FN,M=await import('./runtime/compatibility-resource-orders-r46.mjs'),h0=ValleyCrownRenderStatus.readRuntime(),v0=h0?.actualR28RenderDiagnostics?.lastRender,l0=h0?.actualR28RenderDiagnostics?.lastLease;if(!v0||!l0||performance.now()-v0.wall>250||performance.now()-l0.wall>250)return null;
    const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world');if(!c||!ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now())||JSON.stringify(n.hud.selected)!==JSON.stringify([worker])||JSON.stringify(d.hud.selected)!==JSON.stringify([worker])||n.hud.facility!==-1||d.hud.facility!==-1||n.hud.pending||d.hud.pending||n.hud.rally||d.hud.rally)return null;
    const a=n.actors.find(q=>q.id===worker&&q.kind==='worker'&&q.seat===n.seat),b=d.actors.find(q=>q.id===worker&&q.kind==='worker'&&q.seat===d.seat);
    if(!a||!b||a.has_cargo||b.has_cargo||a.cargo_amount!==0||b.cargo_amount!==0)return null;
    const rect=c.getBoundingClientRect(),hit=xy=>document.elementFromPoint(...xy)===c;
    const opts=[0,1].map(k=>M.resourceOrderTarget(d,n,e,rect,hit,k)).filter(q=>q&&q.selected_ids.length===1&&q.selected_ids[0]===worker&&q.eligible_empty_ids.length===1&&q.eligible_empty_ids[0]===worker).sort((a,b)=>a.distance-b.distance||a.kind-b.kind);
    const target=opts[0];if(!target||!hit(target.xy))return null;
    const admission=ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now());if(!admission)return null;const art=e.staticRows.find(q=>q.id==='stock:'+target.stock_id),ns=n.stocks.find(q=>q.id===target.stock_id),ds=d.stocks.find(q=>q.id===target.stock_id);if(!art||!ns||!ds)return null;
    const pack=(x,z)=>({session:x.session,tick:x.tick,sequence:x.sequence,active:x.active,paused:x.paused,inputAllowed:x.input_allowed,hold:!!x.native_viewport_recovery?.hold,seat:x.seat,selected:x.hud.selected,facility:x.hud.facility,actors:[{id:z.id,seat:z.seat,kind:z.kind,mode:z.mode,selected:z.selected,world:z.world,cell:z.cell,hp:z.hp,amount:z.cargo_amount,material:z.cargo_material,has_cargo:z.has_cargo,clip:z.visual?.clip}]});
    return {...target,id:worker,point:target.xy,prior_status:n.hud.status,raw_canvas_center_only:true,opaque_mesh_ray_claim:false,actual_stock_art_id:art.id,actual_stock_art_kind:art.kind,current_stock:{native:{id:ns.id,kind:ns.kind,owner:ns.owner,cell:ns.cell,left:ns.left},displayed:{id:ds.id,kind:ds.kind,owner:ds.owner,cell:ds.cell,left:ds.left}},readiness:admission,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),eventFloor:window.__vcR43Trusted?.at(-1)?.at??0,before:{native:pack(n,a),displayed:pack(d,b)}};}""".replace('READY_FN',READY_FN)
   target=None;end=min(deadline-5,time.monotonic()+16);reads=0
   while time.monotonic()<end and reads<16:
    reads+=1;target=page.evaluate(RAW_AIM,worker)
    if target:break
    page.wait_for_timeout(350)
   data['raw_stock_aim_reads']=reads;data['raw_stock_aim']=target
   assert target,'No exact current visible food/wood stock centre; no actual action sent'
   page.touchscreen.tap(*target['point']);data['raw_food_or_wood_tap_sent']=True;persist_all()
   rq,ap,post=raw_ack(target['priorRequest'],'tap','raw_material',seconds=15)
   order=raw_order_gate(target,rq,ap,post);data['native_material_order_gate']=order;persist_all()
   assert order['pass'],'Raw food/wood action exact native material ACK not proved; no retry'
   # UI may be observed from the real narrow mutation ledger even if the
   # label expired before the next full snapshot; never infer first pixel.
   gate=feedback_gate(order,post);end=min(deadline,time.monotonic()+4);observations=0
   while not gate['pass'] and time.monotonic()<end and observations<4:
    observations+=1;post=action_state();gate=feedback_gate(order,post)
    if gate['pass']:break
    page.wait_for_timeout(250)
   data['compact_feedback_gate']=gate;data['native_material_ack_pass']=True;persist_all()
   # Capture once while exact acknowledged feedback may still be visible. If
   # either bracket lacks that same receipt, mark actual PNG diagnostic only.
   capture_battle_once('post_exact_material_ACK')
   # Independent optional same selected worker cargo evidence. No second
   # input, no exact stock/assignment/deposit inference from team bank.
   seen=None;loaded=None;kind=target['kind'];samples=[];until=min(deadline,time.monotonic()+48)
   while time.monotonic()<until and len(samples)<24:
    z=action_state();cargo=cargo_gate(target['before'],z,ap,worker,kind,seen)
    samples.append({'native':z['native'],'displayed':z['displayed'],'render':z['render'],'cargo':cargo})
    if cargo['native_positive'] and seen is None:seen=cargo
    if cargo['pass']:loaded=cargo;break
    if z.get('fatal') or z.get('nativeFallback') or (z.get('native') or {}).get('hold') or (z.get('native') or {}).get('paused'):break
    page.wait_for_timeout(1600)
   data['cargo_native_positive_observed']=bool(seen);data['cargo_render_observed']=bool(loaded)
   data['actual_material_cargo_independent']={'native':seen,'render_matched':loaded,'exact_stock_assignment_verified':False,'deposit_verified':False,'material_only':True,'prior_job_causal_scope':'exact new material ACK followed by same empty worker positive material; prior source not independently known'}
   write_atomic('r46-cargo-observations.json',samples);data['pass']=bool(data['selection_pass'] and order['pass'] and gate['pass'])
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
     if 'capture_battle_once' in locals():capture_battle_once('bounded_failure')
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
