#!/usr/bin/env python3
"""Cloud-only R45 qualification: one actual Timber4 command-belt scope with native paid training or paid housing. No repeated scenario or deployment."""
import argparse, threading,json,time,ssl,subprocess,tempfile,os,asyncio,base64,struct,math,hashlib
from pathlib import Path
from r45_proof import roof_gate,belt_gate,roof_bracket,belt_bracket,physical_edges,current,stable_frame,house_crop

from aim_readiness import READY_FN
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('out',type=Path);p.add_argument('--entry',default='compatibility-expansion-r45.html');p.add_argument('--match-budget',type=int,default=120);p.add_argument('--loopback',action='store_true');p.add_argument('--no-controlled-hold',action='store_true');a=p.parse_args();a.no_controlled_hold=True
assert hashlib.sha256((a.package.parent/'manifest.json').read_bytes()).hexdigest()=='1ef84d0a65c2d6306f0fad5f8c5b649b90fd4221cf23b2282790314c9e19c20f','exact package manifest required'
assert hashlib.sha256((a.package/'runtime/compatibility-expansion-r45-console.mjs').read_bytes()).hexdigest()=='03422b81b3ed92d04be5b24f639795fcfac756d935b10a8dcd01c3c8f19d1b2a','exact console required'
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
data={'scope':'R45 one real opening, exact R44-prequalified direct worker or ready facility control selection, one native belt training when an admitted completed military facility exists; otherwise one paid housing completion and real thatch marker. No repeated world selection, no duplicate payment, one screenshot only.','steps':[],'errors':[],'private':True,'webgpu_admission':False,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256(Path(__file__).with_name('r45_proof.py').read_bytes()).hexdigest()};page=None
profile=tempfile.TemporaryDirectory(prefix='vc-r45-actual-profile-')

try:
 with sync_playwright() as p:
  try:
   env={k:v for k,v in os.environ.items() if k.lower() not in ['http_proxy','https_proxy','all_proxy','no_proxy']}
   def start_browser():
    context=p.chromium.launch_persistent_context(profile.name,executable_path='/tmp/chromium',headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server','--host-resolver-rules=MAP vc-host.test 127.0.0.1','--ignore-certificate-errors'],viewport={'width':844,'height':390},device_scale_factor=1,has_touch=True,is_mobile=True,ignore_https_errors=not a.loopback)
    q=context.pages[0] if context.pages else context.new_page()
    q.on('pageerror',lambda e:data['errors'].append(str(e)))
    q.add_init_script("""window.__vcR45Trusted=[];for(const event of ['pointerdown','pointerup'])addEventListener(event,e=>{const b=e.target.closest?.('button'),t=b?.matches('[data-vc-r25-worker-quick]')?'quick-worker':b?.matches('[data-vc-r29-facility]')?'quick-facility':b?.matches('[data-actual-action]')?'command':e.target.matches?.('canvas.vc-world')?'battlefield':null;if(!t)return;window.__vcR45Trusted.push({event,trusted:e.isTrusted,type:e.pointerType,target:t,point:[e.clientX,e.clientY],actor:b?.dataset?.actualActorId??null,facility:b?.dataset?.actualFacilityId??null,token:b?.dataset?.actualToken??null,action:b?.dataset?.actualAction??null,at:performance.now(),eventTimestamp:e.timeStamp});if(window.__vcR45Trusted.length>40)window.__vcR45Trusted.shift();},true);""")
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
   data['opening_pass']=True;data['opening_art_capture_skipped']='Command-first R45; at most one actual battle capture at terminal outcome'
   persist_all()
   # Choose one opening scope. A real ready military facility may be selected via native quick control; otherwise reuse the successful R44 direct worker selection admission for an independent paid housing scenario. No alternate tap on rejection.
   def action_state(detail=False):
    return page.evaluate("""detail=>{const s=detail?ValleyCrownRenderStatus.read():ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world'),h=document.querySelector('.vc-battle'),head=h?.querySelector('.vc-r45-deck-head'),deck=h?.querySelector('.vc-deck');
    const pack=x=>x&&({session:x.session,sequence:x.sequence,tick:x.tick,seat:x.seat,active:x.active,paused:x.paused,input_allowed:x.input_allowed,hold:x.native_viewport_recovery?.hold,view:x.view,bank:x.hud.bank,selected:x.hud.selected,facility:x.hud.facility,pending:x.hud.pending,commands:x.hud.commands,category:x.hud.deck_category,status:x.hud.status,sites:x.sites.filter(q=>q.owner===x.seat),actors:x.actors.filter(q=>q.seat===x.seat)});
    const box=b=>{if(!b)return null;const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2];return {rect:[r.x,r.y,r.width,r.height],point:p,visible:!b.hidden&&r.width>0&&r.height>0&&getComputedStyle(b).display!=='none'&&getComputedStyle(b).visibility==='visible',enabled:!b.disabled,hit:document.elementFromPoint(...p)?.closest('button')===b,text:b.innerText,ariaLabel:b.getAttribute('aria-label'),attrs:{...b.dataset},fits:b.scrollWidth<=b.clientWidth+2&&b.scrollHeight<=b.clientHeight+2}};
    const dr=deck?.getBoundingClientRect(),hr=head?.getBoundingClientRect(),r=c?.getBoundingClientRect();
    return {native:pack(n),displayed:pack(d),render:e&&{session:e.session,sequence:e.sequence,tick:e.tick,status:e.status,backend:e.actual_backend,missing:e.missing,actors:e.actors?.map(a=>({id:a.id,kind:a.kind,position:a.position})),houses:e.tevy?.rendered?.filter(q=>q.kind==='housing'),raster:e.actualR32RasterBudget},lease:ValleyCrownRenderStatus.readRuntime()?.actualR28RenderDiagnostics?.lastLease,quickWorker:box(h?.querySelector('button[data-vc-r25-worker-quick]')),quickFacility:box(h?.querySelector('button[data-vc-r29-facility]')),belt:{state:h?.dataset.r45CommandBelt??null,head:head&&{visible:!head.hidden,context:head.dataset.r45Context??null,last:head.dataset.r45LastEnqueue??null,text:head.innerText,rect:hr?.toJSON()},deck:deck&&{visible:!deck.hidden,rect:dr?.toJSON()},buttons:[...h.querySelectorAll('.vc-deck button[data-actual-token]')].map(box).filter(b=>b.visible)},trustedEvents:(window.__vcR45Trusted??[]).slice(-20),passive:s.passive?.slice(-4),touchDiagnostic:JSON.parse(h?.dataset.r44TouchDiagnostic||'[]'),requests:s.requests.slice(-20),replies:s.replies.slice(-20),fatal:s.fatal,nativeFallback:s.actualNativeFallback,visible:!!(c&&r.width>0&&r.height>0&&getComputedStyle(c).display!=='none'&&getComputedStyle(c).visibility==='visible'&&!document.hidden),canvas:r&&[r.x,r.y,r.width,r.height],viewport:[innerWidth,innerHeight]};}""",detail)
   def capture_battle_once(reason):
    if data.get('battle_capture_attempted') or not data.get('opening_pass'):return
    data['battle_capture_attempted']=True
    x=action_state()
    if not current(x):
     data['capture_skipped']={'reason':'No admitted current battle frame','before':x};persist_all();return
    try:
     name='diagnostic-r45-four-battle.png';cap=actual_cdp_png(a.out/name,seconds=8);y=action_state()
     data['actual_capture_checkpoints']={name:{'reason':reason,'before':x,'after':y,'capture':cap,'actual_screenshot':True,'current_same_camera_bracket':stable_frame(x,y),'feature_bracket':{'pass':False,'reason':'requested feature incomplete; actual diagnostic battle only'}}}
    except Exception as exc:data['capture_error']=repr(exc)
    persist_all()
   def read_until(fn,seconds=12,max_reads=18,poll_ms=350):
    end=min(deadline,time.monotonic()+seconds)
    for _ in range(max_reads):
     if time.monotonic()>=end:break
     q=fn()
     if q:return q
     page.wait_for_timeout(poll_ms)
    return None
   def raw_ack(prior,typ,label,token=None,seconds=14):
    until=min(deadline,time.monotonic()+seconds);samples=[]
    while time.monotonic()<until:
     probe=page.evaluate("(id)=>ValleyCrownRenderStatus.readActionProbe(id)",prior)
     req=next((r for r in probe.get('requests') or [] if r.get('type')==typ and r.get('request_id',0)>prior and (token is None or (r.get('token')==token and not r.get('origin')))),None)
     ack=next((r for r in probe.get('replies') or [] if req and r.get('request_id')==req.get('request_id') and r.get('session')==req.get('session')),None)
     samples.append(probe);data[label]={'request':req,'reply':ack,'probe_samples':samples[-4:]};persist_all()
     if ack:
      q=action_state();data[label]['live']=q;persist_all();return req,ack,q
     if probe.get('fatal') or probe.get('actualNativeFallback') or ((probe.get('native') or {}).get('native_viewport_recovery') or {}).get('hold'):break
     page.wait_for_timeout(650)
    raise RuntimeError('No exact native '+label+' response after one physical touch; no retry')
   def touch(target,label,typ,token=None):
    # No read, IO or locator wait between immutable candidate and actual touch.
    page.touchscreen.tap(*target['point'])
    data.setdefault('physical_actions',[]).append({'label':label,'aim':target});persist_all()
    req,ack,q=raw_ack(target['floor'],typ,label,token)
    gate=physical_edges(target,q)
    data[label]['trusted_gate']=gate;persist_all()
    assert gate['pass'] and ack.get('accepted') is True and req.get('session')==ack.get('session')==target['session'],'Physical edges or exact native ACK rejected; no retry'
    return req,ack,q
   selector_aim="""()=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;if(!n?.active||!d?.active||n.paused||d.paused||!n.input_allowed||!d.input_allowed||n.session!==d.session||e?.session!==d.session||e?.sequence!==d.sequence||e?.missing?.length||e?.actual_backend!=='webgl2'||n.hud.selected.length||d.hud.selected.length||n.hud.pending||d.hud.pending||n.hud.facility!==-1||d.hud.facility!==-1||JSON.stringify(n.view)!==JSON.stringify(d.view))return null;
   const candidate=(sel,target)=>{const b=document.querySelector(sel),r=b?.getBoundingClientRect(),p=r&&[r.x+r.width/2,r.y+r.height/2],facility=target==='quick-facility',id=Number(facility?b?.dataset.actualFacilityId:b?.dataset.actualActorId);if(!b||b.hidden||b.disabled||!r||r.width<44||r.height<30||document.elementFromPoint(...p)?.closest('button')!==b||!Number.isSafeInteger(id)||id<0|| (facility?b.dataset.r29Result:b.dataset.vcR28PickState)!=='ready')return null;
   const np=(facility?n.sites:n.actors).find(q=>q.id===id),dp=(facility?d.sites:d.actors).find(q=>q.id===id);if(!np||!dp||JSON.stringify(np.cell)!==JSON.stringify(dp.cell)||np.kind!==dp.kind||(!facility&& (np.seat!==n.seat||dp.seat!==d.seat||np.kind!=='worker'||np.hp<=0||dp.hp<=0))||(facility&&(np.owner!==n.seat||dp.owner!==d.seat||!np.done||!dp.done||!['barracks','stable'].includes(np.kind))))return null;
   return {target,id,kind:np.kind,point:p,rect:[r.x,r.y,r.width,r.height],session:n.session,sequence:n.sequence,tick:n.tick,displayed_sequence:d.sequence,displayed_tick:d.tick,bank:n.hud.bank,oldActorIds:n.actors.filter(q=>q.seat===n.seat).map(q=>q.id),floor:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),eventFloor:window.__vcR45Trusted?.at(-1)?.at??0,sourceReady:true};};
   return candidate('button[data-vc-r29-facility]','quick-facility');}"""
   WORKER_AIM="""()=>{const ready=READY_FN,h0=ValleyCrownRenderStatus.readRuntime(),v0=h0?.actualR28RenderDiagnostics?.lastRender,l0=h0?.actualR28RenderDiagnostics?.lastLease;if(!v0||!l0||performance.now()-v0.wall>250||performance.now()-l0.wall>250)return false;const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world');
    if(!n?.active||!d?.active||n.paused||d.paused||!n.input_allowed||!d.input_allowed||n.session!==d.session||e?.session!==d.session||e.sequence!==d.sequence||e.actual_backend!=='webgl2'||e.missing?.length||n.hud.bank[1]<45||n.hud.selected.length||d.hud.selected.length||n.hud.pending||d.hud.pending||n.hud.rally||d.hud.rally||n.hud.facility!==-1||d.hud.facility!==-1||JSON.stringify(n.view)!==JSON.stringify(d.view)||!c)return false;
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
    cand.sort((a,b)=>b.score-a.score||a.id-b.id);const readiness=ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now());return cand.length&&readiness?{...cand[0],target:'battlefield',kind:'worker',eventFloor:window.__vcR45Trusted?.at(-1)?.at??0,session:n.session,tick:n.tick,sequence:n.sequence,readiness,floor:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0))}:false;
   }""".replace("READY_FN",READY_FN)
   target=page.evaluate(selector_aim)
   if not target:target=read_until(lambda:page.evaluate(WORKER_AIM),seconds=16,max_reads=32)
   assert target,'No currently admitted actual direct worker or completed facility selector within one bounded window; no selection tap'
   data['selected_scope']='training' if target['target']=='quick-facility' else 'housing'
   data['selection_aim']=target
   req,ack,q=touch(target,'opening_selection','tap')
   ident=target['id']
   training=data['selected_scope']=='training'
   if training:
    assert q['native']['facility']==ident and q['native']['selected']==[],'Exact current facility selection not established'
   else:
    assert ack.get('selected')==[ident] and q['native']['selected']==[ident],'Exact selected worker not established'
   data['selection_pass']=True;persist_all()
   CMD="""({actions,ident,training})=>{const s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence;const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);if(!n?.active||!d?.active||!n.input_allowed||!d.input_allowed||n.paused||d.paused||n.session!==d.session||e?.sequence!==d.sequence||e?.session!==d.session||e?.missing?.length||!eq(n.view,d.view)||n.hud.pending||d.hud.pending||!(training?n.hud.facility===ident&&d.hud.facility===ident&&n.hud.selected.length===0&&d.hud.selected.length===0:eq(n.hud.selected,[ident])&&eq(d.hud.selected,[ident])))return null;
   for(const a of actions)for(const b of document.querySelectorAll('button[data-actual-action]')){const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2];if(b.dataset.actualAction!==a||b.hidden||b.disabled||r.width<44||r.height<44||document.elementFromPoint(...p)?.closest('button')!==b)continue;const x=n.hud.commands.find(q=>q.token===b.dataset.actualToken&&q.action===a),z=d.hud.commands.find(q=>q.token===b.dataset.actualToken&&q.action===a);if(!x||!z||!eq(x,z)||typeof x.token!=='string')continue;return {target:'command',point:p,row:x,token:x.token,action:a,session:n.session,tick:n.tick,bank:n.hud.bank,status:n.hud.status,oldActorIds:n.actors.filter(q=>q.seat===n.seat).map(q=>q.id),belt:document.querySelector('.vc-battle')?.dataset.r45CommandBelt??null,floor:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),eventFloor:window.__vcR45Trusted?.at(-1)?.at??0};}return null;}"""
   def cmd(actions):return page.evaluate(CMD,{'actions':actions,'ident':ident,'training':training})
   desired=['spear'] if training and target['kind']=='barracks' else ['horse'] if training else ['housing']
   navs=['deck_open','train' if training else 'build','deck_next','deck_prev']
   visited=set()
   arm=None
   for _ in range(5):
    opts=desired+[x for x in navs if x not in visited]
    aim=read_until(lambda:cmd(opts),seconds=5,max_reads=8)
    if not aim:break
    if aim['action'] in desired:
     arm=aim;break
    if aim['action']=='deck_open':
     # Source auto-open owns the selected context. A pending automatic command is not duplicated.
     if any(r.get('origin')=='r30-native-contextual-deck' and r.get('session')==target['session'] and r.get('action')=='deck_open' for r in q.get('requests',[])):
      visited.add('deck_open');continue
     aim=read_until(lambda:cmd(desired+[x for x in navs if x not in visited]),seconds=4,max_reads=5)
     if not aim:break
     if aim['action'] in desired:arm=aim;break
    visited.add(aim['action'])
    _,_,q=touch(aim,'nav_'+aim['action'],'command',aim['token'])
   assert arm,'Exact native desired command never became visible; no fabricated action'
   # Record actual belt layout independently of the action. Re-acquire exact row just once for trusted selection.
   q=action_state();data['belt_before']=q;data['belt_before_gate']=belt_gate(q)
   arm=read_until(lambda:cmd(desired),seconds=4,max_reads=6)
   assert arm,'Exact native command disappeared before one physical touch'
   cost=arm['row'].get('display_cost')
   expected=[30,20,0] if desired==['spear'] else [45,0,12] if desired==['horse'] else [0,45,0]
   # Pricing authority is actual exact native row; enforce known house/spear cost, do not assume horse cost.
   if desired==['horse']:
    assert isinstance(cost,list) and len(cost)==3 and all(isinstance(x,int) and x>=0 for x in cost),'Horse native price unavailable'
    expected=cost
   else:assert cost==expected or (training and cost is None),{'actual_native_price':cost,'expected':expected}
   assert all(x>=y for x,y in zip(arm['bank'],expected)),'Native bank cannot afford action'
   req,a0,q=touch(arm,'paid_training' if training else 'arm_housing','command',arm['token'])
   data['command_pass']=True;persist_all()
   if training:
    # Exact accepted enqueue is stronger than transport ACK; native status and exact source historical receipt, not queue count or ETA.
    exact_status='已排入所選兵營訓練。' if target['kind']=='barracks' else '已排入所選馬廄訓練。'
    debit=(a0.get('currentBuildEvidence') or {}).get('bank');delta=[x-y for x,y in zip(arm['bank'],debit)] if isinstance(debit,list) else None
    data['training_receipt']={'actual_native_display_cost':cost,'price_scope':'native row if present, otherwise pinned source spear cost only','expected_price':expected,'native_bank_before':arm['bank'],'native_bank_reply':debit,'observed_delta':delta,'actual_status':a0.get('native_status'),'prior_status':arm['status'],'exact_debit':delta==expected}
    data['native_enqueue_pass']=a0.get('native_status') in (exact_status,'已排入訓練。') and (arm['status']!=exact_status or delta==expected and a0.get('tick')==arm['tick'])
    assert data['native_enqueue_pass'],'Native selected-facility enqueue not confirmed'
    obs=[]
    def retained():
     z=action_state();obs.append(z);data['training_observations']=obs[-8:];persist_all()
     r45=belt_gate(z);head=(z.get('belt') or {}).get('head') or {}
     auto=[r for r in z['requests'] if r.get('origin')=='r31-native-training-deck-collapse' and r.get('request_id',0)>a0['request_id']]
     if auto:raise RuntimeError('Automatic training-close request unexpectedly issued')
     return z if r45['pass'] and head.get('last')==str(a0['request_id']) and z['native']['facility']==ident and z['displayed']['facility']==ident and z['displayed']['tick']>=a0['tick'] else None
    q=read_until(retained,seconds=20,max_reads=12);data['belt_training_retained_pass']=bool(q);persist_all()
    assert q,'Native enqueue accepted; actual retained R45 belt not proven'
    def capture_state():return action_state()
    capture_gate=lambda z:belt_gate(z)['pass'] and (z.get('belt') or {}).get('head',{}).get('last')==str(a0['request_id'])
    bracket=lambda x,y:belt_bracket(x,y,str(a0['request_id']))
    label='retained-training-belt'
   else:
    def place():
     return page.evaluate("""async worker=>{const ready=READY_FN,s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world'),h=ValleyCrownRenderStatus.readRuntime();if(!c||!n?.active||!d?.active||!n.input_allowed||!d.input_allowed||n.hud.pending!=='housing'||d.hud.pending!=='housing'||JSON.stringify(n.hud.selected)!==JSON.stringify([worker])||JSON.stringify(d.hud.selected)!==JSON.stringify([worker])||JSON.stringify(n.view)!==JSON.stringify(d.view)||n.hud.bank[1]<45||!ready(s,h,performance.now()))return null;
     const v=d.view,t=d.terrain,r=c.getBoundingClientRect(),[x,y,w,H]=v.logical_rect,ratio=w/H,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
     const project=pos=>{const z=pos.map((x,i)=>x-v.position[i]),dot=a=>a.reduce((q,b,i)=>q+b*z[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
     const hit=p=>{const at=[x+(p[0]-r.left)*w/r.width,y+(p[1]-r.top)*H/r.height];return document.elementFromPoint(...p)===c&&![...n.hud.world_input_exclusions,...d.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect),...d.hud.commands.map(q=>q.rect)].some(([a,b,u,v])=>at[0]>=a&&at[0]<a+u&&at[1]>=b&&at[1]<b+v)};
     const rows=[...n.actors,...d.actors].filter(q=>q.hp>0).map(q=>project([q.world[0],q.world[1]+.52,q.world[2]])),near=p=>Math.min(...rows.map(q=>Math.hypot(p[0]-q[0],p[1]-q[1])));
     const M=await import('./runtime/current-market-placement-advice-r21.mjs');const ranked=M.rankHomeCandidates(d,n,{kind:'housing',excluded:[],pointOf:k=>project([k[0]*t.cell_m,0,k[1]*t.cell_m]),hit,near});const q=ranked[0];if(!q||!hit(q.point))return {rankFailed:true};
     return {...q,target:'battlefield',session:n.session,tick:n.tick,bank:n.hud.bank,oldSites:n.sites.filter(q=>q.owner===n.seat).map(q=>q.id),floor:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),eventFloor:window.__vcR45Trusted?.at(-1)?.at??0};}""".replace('READY_FN',READY_FN),ident)
    rank=read_until(place,seconds=8,max_reads=6)
    assert rank and not rank.get('rankFailed'),'No single current housing candidate from source ranking; no paid tap'
    data['ranked_house_candidate']=rank
    # Recheck exact same candidate against current footprint, actor occupancy, exact visible camera
    # and fresh lease; no second route search, no different cell or hidden native command.
    FRESH_PLACE="""({cell,worker})=>{const ready=READY_FN,s=ValleyCrownRenderStatus.readMatch(),n=s.native,d=s.displayed,c=document.querySelector('canvas.vc-world'),h=ValleyCrownRenderStatus.readRuntime();if(!c||!n?.active||!d?.active||!n.input_allowed||!d.input_allowed||n.hud.pending!=='housing'||d.hud.pending!=='housing'||JSON.stringify(n.hud.selected)!==JSON.stringify([worker])||JSON.stringify(d.hud.selected)!==JSON.stringify([worker])||JSON.stringify(n.view)!==JSON.stringify(d.view)||n.hud.bank[1]<45||!ready(s,h,performance.now()))return null;
     const v=d.view,t=d.terrain,r=c.getBoundingClientRect(),[x,y,w,H]=v.logical_rect,ratio=w/H,wh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio,ww=wh*ratio;
     const project=pos=>{const z=pos.map((x,i)=>x-v.position[i]),dot=a=>a.reduce((q,b,i)=>q+b*z[i],0);return [r.left+r.width*(.5+dot(v.basis[0])/ww),r.top+r.height*(.5-dot(v.basis[1])/wh)]};
     const point=project([cell[0]*t.cell_m,0,cell[1]*t.cell_m]),at=[x+(point[0]-r.left)*w/r.width,y+(point[1]-r.top)*H/r.height];
     if(document.elementFromPoint(...point)!==c||[...n.hud.world_input_exclusions,...d.hud.world_input_exclusions,...n.hud.commands.map(q=>q.rect),...d.hud.commands.map(q=>q.rect)].some(([a,b,u,v])=>at[0]>=a&&at[0]<a+u&&at[1]>=b&&at[1]<b+v))return null;
     const now=(q,k)=>{const t=q.terrain,i=(k[1]+t.radius)*t.width+k[0]+t.radius;return k.every(a=>Math.abs(a)<t.radius)&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
     const mask=[];for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)mask.push([cell[0]+dx,cell[1]+dz]);
     const same=(a,b)=>a?.[0]===b?.[0]&&a?.[1]===b?.[1];
     const occupied=q=>[...q.actors.filter(a=>a.hp>0),...q.sites,...q.stocks.filter(a=>a.left>0),...q.keeps,...q.flags].flatMap(a=>[a.cell,...(a.footprint??[]),...(a.cells??[])]);
     if(mask.some(k=>!now(n,k)||!now(d,k)||occupied(n).some(a=>same(a,k))||occupied(d).some(a=>same(a,k))))return null;
     if([...n.actors,...d.actors].filter(a=>a.hp>0).some(q=>{const p=project([q.world[0],q.world[1]+.52,q.world[2]]);return Math.hypot(p[0]-point[0],p[1]-point[1])<18;}))return null;
     if(!ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now()))return null;
     return {cell,point,target:'battlefield',session:n.session,tick:n.tick,bank:n.hud.bank,oldSites:n.sites.filter(q=>q.owner===n.seat).map(q=>q.id),floor:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0)),eventFloor:window.__vcR45Trusted?.at(-1)?.at??0};}""".replace('READY_FN',READY_FN)
    candidate=read_until(lambda:page.evaluate(FRESH_PLACE,{'cell':rank['cell'],'worker':ident}),seconds=12,max_reads=16)
    assert candidate,'No fresh actual eligible point following exact native housing arm; no placement tap'
    req,pay,q=touch(candidate,'paid_housing','tap')
    fresh=pay.get('currentBuildEvidence') or {};sites=[v for v in fresh.get('ownVisibleSites') or [] if v.get('kind')=='housing' and v.get('id') not in candidate['oldSites']]
    assert len(sites)==1 and sites[0]['owner']==0 and sites[0]['cell']==candidate['cell'] and len(sites[0]['footprint'])==9 and not sites[0]['done'],'Native paid site not established'
    site=sites[0];sid=site['id'];before=candidate['bank'];after=fresh['bank'];delta=before[1]-after[1]
    data['housing_payment']={'site':site,'before_bank':before,'reply_bank':after,'wood_delta':delta,'expected':45,'same_tick':pay['tick']==candidate['tick'],'scope':'native pre-touch and exact reply, concurrent economy possible when ticks differ'}
    data['native_site_pass']=True;data['exact_wood_delta_pass']=delta==45;persist_all()
    seen=[]
    def completed():
     z=action_state()
     if all(any(v.get('id')==sid and v.get('done') is True for v in (z.get(k) or {}).get('sites',[])) for k in ('native','displayed')):
      # The narrow readMatch intentionally omits tevy model rows. Only after
      # native completion read full immutable status for current exact model.
      z=action_state(True)
     p=roof_gate(z,site,pay['session']);seen.append({'native_tick':(z.get('native') or {}).get('tick'),'proof':p,'native_site':next((v for v in z['native']['sites'] if v['id']==sid),None)});data['house_observations']=seen[-30:];persist_all()
     if z.get('fatal') or z.get('nativeFallback') or (z.get('native') or {}).get('hold'):raise RuntimeError('Native hold during paid construction, no repeated orders')
     return z if p['site_model_pass'] else None
    q=read_until(completed,seconds=max(1,deadline-time.monotonic()-12),max_reads=36,poll_ms=1800)
    assert q,'Paid site actual completion/model not verified within one bounded scenario'
    data['house_gate']=roof_gate(q,site,pay['session']);data['suggested_house_crop_xyxy']=house_crop(q,site);data['new_thatch_pass']=data['house_gate']['thatch_pass'];data['native_completed_pass']=True
    persist_all()
    def capture_state():return action_state(True)
    capture_gate=lambda z:roof_gate(z,site,pay['session'])['site_model_pass']
    bracket=lambda x,y:roof_bracket(x,y,site,pay['session'])
    label='paid-house'
   # One genuine compositor capture only, no screenshot on startup or retries.
   def capture_battle_once(reason):
    if data.get('battle_capture_attempted'):return
    data['battle_capture_attempted']=True
    x=capture_state()
    if not capture_gate(x):
     data['capture_skipped']={'reason':'actual current feature unavailable','before':x};persist_all();return
    name='actual-r45-four-'+label+'.png'
    try:
     cap=actual_cdp_png(a.out/name,seconds=8);y=capture_state();proof=bracket(x,y)
     if not proof['pass']:
      diag='diagnostic-'+name;(a.out/name).rename(a.out/diag);name=diag
     data['actual_capture_checkpoints']={name:{'before':x,'after':y,'capture':cap,'actual_screenshot':True,'reason':reason,'feature_bracket':proof}}
     data['capture_pass']=proof['pass']
    except Exception as exc:data['capture_error']=repr(exc)
    persist_all()
   data['functional_pass']=bool(data['selection_pass'] and data['command_pass'] and (data.get('native_enqueue_pass') and data.get('belt_training_retained_pass') if training else data.get('native_site_pass') and data.get('exact_wood_delta_pass') and data.get('native_completed_pass')))
   data['pass']=bool(data['functional_pass'] and (training or data.get('new_thatch_pass')))
   persist_all();capture_battle_once('actual_feature_result');capture_trace_once()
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
