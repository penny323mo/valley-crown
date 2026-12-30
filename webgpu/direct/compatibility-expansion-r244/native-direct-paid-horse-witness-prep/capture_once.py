#!/usr/bin/env python3
"""One private native Web physical paid cavalry route and one actual raster, no retries."""
import argparse,base64,hashlib,importlib.util,json,math,os,pathlib,re,tempfile,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
P=W/'vc-r150-chainmail-ridge-web-prep/capture_once.py'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p):return json.loads(p.read_text())
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
need(sha(P)=='7fee58fc7a4f92d5108b93e07d956b156dbdb7c9cb54c48832fe6d892b5a7550','exact previous physical UI harness')
spec=importlib.util.spec_from_file_location('r150',P);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
CAP=(960,540);h.CAPTURE_BACKING=CAP
# Distinct lower compositor/backing workload, no source/model/command changes.
# Actual native art and payment gates remain strict.
h.GLUE_JS=h.GLUE_JS.replace("if(a==='barracks'){","if(a==='stable'){").replace("res://ui/portraits/r104/barracks.png","res://ui/portraits/r104/stable.png")
z=h.GLUE_JS.index('function exactBarracksArm(');end=h.GLUE_JS.index('function groundTarget(',z)
h.GLUE_JS=h.GLUE_JS[:z]+h.GLUE_JS[z:end].replace('exactBarracksArm','exactStableArm').replace('barracks','stable')+h.GLUE_JS[end:]
h.GLUE_JS+=r'''
function HW(q){return W(q)?.r235_paid_horse_observer}
function observer(q){const w=HW(q);return w?.schema==='vc-r235-private-native-paid-horse-passive/1'&&w.actual_observation_only&&w.actual_current_source_witness?.enabled===true&&q.title.native_authored_horse_private?.enabled===true;}
function stableTarget(q,id){const r=HW(q)?.actual_current_stables?.find(s=>s.id===id);if(!r||!r.actual_native_select_point?.length)return false;return groundTarget(q,{...r,point:r.actual_native_select_point});}
function paidHorse(q,args){const a=W(q)?.actual_callback_trace?.filter(x=>x.label==='horse'&&x.accepted&&x.same_native_tick&&JSON.stringify(x.actual_bank_delta)==='[43,12,15]'&&x.actual_training?.facility===args.id&&x.actual_training?.current_queue?.length===x.actual_training?.prior_queue?.length+1&&x.actual_training?.current_queue?.at(-1)?.kind==='horse')??[];if(a.length!==1)return false;q.actualHorseCallback=a[0];return true}
function currentHorse(q,args,close){const w=HW(q),r=q.title?.native_authored_horse_private,n=native(q);if(!observer(q)||r.error||r.expected_source_sha256!=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70')return false;
 const newids=w.actual_owned_horse_ids.filter(x=>!args.old.includes(x));if(newids.length!==1)return false;const id=newids[0],a=n.actors.find(x=>x.id===id&&x.kind==='horse'&&x.seat===0&&x.hp>0),s=r.actual_current_rows.find(x=>x.id===id),p=w.actual_current_horse_mesh_rects.find(x=>x.id===id);
 if(!a||!s||!p||s.actual_source_triangles!==10444||s.actual_current_imported_horse_bind_count!==56||JSON.stringify(s.actual_coat_maps_pixels)!=='[2048,2048,2048]'||!s.actual_same_existing_native_rider_body_lance_grip_selection_objects||s.human_rider_art_upgraded!==false||s.actual_native_gameplay_mutation!==false||s.actual_source_socket_native_rider_distance>.055||p.actual_native_actor_query!==id||!p.actual_canvas_contains||p.actual_hud_overlap)return false;
 const b=p.actual_projected_mesh_local_aabb_rect,v=q.title.viewport,rect=q.nativeCanvas.rect;
 if(close&&(p.actual_orthographic_size>15.5||b[2]*rect[2]/v[0]<65||b[3]*rect[3]/v[1]<60))return false;
 const gl=q.actualGLTargetWitness,now=performance.now(),age=now-gl?.actualAnyLastDrawBrowserMs;
 if(close&&(!q.nativeCanvas.actualWebGLContext?.observed||!Number.isFinite(age)||age<0||age>1500||!gl.actualAnyDrawCount))return false;
 q.actualHorse={id,actor:a,source:s,projection:p};return true;
}
'''
WORKER_EVENT=r"""async ({ident,timeoutMs})=>{
 const start=performance.now(),counts={};let last=null;
 return await new Promise(resolve=>{
   let done=false,timer=null;const finish=(candidate,reason)=>{if(done)return;done=true;clearTimeout(timer);removeEventListener('valley-crown-r90-four-native-aim',observe);resolve({candidate,reason,counts,last,elapsedMs:performance.now()-start,readOnly:true});};
   const observe=ev=>{
     const p=ev?.detail??window.ValleyCrownR90FourNativeAim,t=performance.now(),scope=window.ValleyCrownR238NativeScope?.(),c=document.getElementById('canvas'),rect=c?.getBoundingClientRect(),age=p?t-p.published_browser_ms:null;
     let reason='current-native-aim-held';last={publication:p?{sequence:p.sequence,tick:p.tick,model:p.model_instance,ready:p.ready,workers:p.workers?.map(w=>({id:w.id,stable_ms:w.stable_ms,cargo:w.cargo,mode:w.mode}))}:null,age,scope};
     // Godot's signed 64-bit compact aim ID is rounded by JSON numeric
     // transport. Never use it alone: exact string host scope + session
     // and art stamp are independently matched to admitted native identity.
     if(p?.schema==='vc-r90-four-native-light-current-aim/1'&&p===window.ValleyCrownR90FourNativeAim&&p.private&&!p.public&&p.observation_only&&p.active&&p.ready&&p.picked?.length===0&&scope?.fresh&&scope.active&&scope.lease==='native'&&scope.transition==='native'&&scope.session===ident[0]&&scope.model===ident[1]&&p.model_instance===Number(ident[1])&&Number.isFinite(age)&&age>=0&&age<=120&&rect){
       const w=(p.workers??[]).filter(w=>w.id===w.actual_native_direct_id&&w.actual_tick===p.tick&&w.cargo===0&&w.mode!=='build'&&w.stable_ms>=250).sort((a,b)=>b.stable_ms-a.stable_ms||a.id-b.id);
       reason='no-visible-stable-current-direct-worker';
       for(const x of w){
         const xy=[rect.left+x.point[0]*rect.width/p.viewport[0],rect.top+x.point[1]*rect.height/p.viewport[1]];
         if(document.elementFromPoint(...xy)!==c)continue;
         return finish({id:x.id,point:xy,logical:x.point,ageMs:age,stableMs:x.stable_ms,sequence:p.sequence,tick:p.tick,roundedAimModel:p.model_instance,scope,observedBrowserMs:t},'actual native current direct stable worker point');
       }
     }
     counts[reason]=(counts[reason]??0)+1;
   };
   addEventListener('valley-crown-r90-four-native-aim',observe);timer=setTimeout(()=>finish(null,'bounded read-only fresh aim timeout'),timeoutMs);observe(null);
 });
}"""
RECHECK=r"""({ident,candidate})=>{
 const p=window.ValleyCrownR90FourNativeAim,t=performance.now(),scope=window.ValleyCrownR238NativeScope?.(),c=document.getElementById('canvas'),rect=c?.getBoundingClientRect(),age=p?t-p.published_browser_ms:null,w=p?.workers?.find(w=>w.id===candidate.id&&w.actual_native_direct_id===candidate.id&&w.actual_tick===p.tick&&w.cargo===0&&w.mode!=='build'&&w.stable_ms>=250);
 if(!p?.active||!p.ready||p.picked?.length!==0||!scope?.fresh||!scope.active||scope.session!==ident[0]||scope.model!==ident[1]||scope.lease!=='native'||scope.transition!=='native'||p.model_instance!==Number(ident[1])||!w||!rect||!Number.isFinite(age)||age<0||age>120||Math.hypot(w.point[0]-candidate.logical[0],w.point[1]-candidate.logical[1])>.5)return {ok:false,reason:'current worker freshness/identity/position held',age,scope};
 const xy=[rect.left+w.point[0]*rect.width/p.viewport[0],rect.top+w.point[1]*rect.height/p.viewport[1]];
 if(document.elementFromPoint(...xy)!==c)return {ok:false,reason:'current canvas hit held'};
 return {ok:true,id:w.id,point:xy,logical:w.point,ageMs:age,stableMs:w.stable_ms,sequence:p.sequence,tick:p.tick,roundedAimModel:p.model_instance,scope,observedBrowserMs:t};
}"""
h.GLUE_JS+=r"""
function exactDirectWorker(q,a){
 if(q.touches.length!==a.events||H(q).selected?.length!==1||H(q).selected[0]!==a.id||H(q).facility!==-1||H(q).pending!=='')return false;
 if(!native(q).actors?.some(x=>x.id===a.id&&x.kind==='worker'&&x.seat===0&&x.hp>0))return false;
 const rows=q.title?.actual_native_direct_touch_trace??[];
 const d=rows.filter(x=>x.down&&!x.canceled&&x.model===Number(a.ident[1])&&x.first_pick_eligible&&x.clear_ground&&x.own_direct_candidate?.actor===a.id&&x.owned_intent_after===a.id&&x.picked_before?.length===0&&x.aim_sequence>=a.seq&&Math.hypot(x.screen[0]-a.logical[0],x.screen[1]-a.logical[1])<=3);
 const pairs=d.flatMap(x=>rows.filter(u=>!u.down&&!u.canceled&&u.model===x.model&&u.index===x.index&&u.native_ms>=x.native_ms&&u.owned_intent_before===a.id&&u.picked_before?.length===0&&u.picked_after?.length===1&&u.picked_after[0]===a.id&&u.pending_after===''&&Math.hypot(u.screen[0]-a.logical[0],u.screen[1]-a.logical[1])<=3).map(u=>({down:x,up:u,elapsedNativeMs:u.native_ms-x.native_ms,elapsedNativeTicks:u.native_tick_after-x.native_tick_before})));
 const admitted=pairs.filter(x=>x.elapsedNativeMs<=450&&x.elapsedNativeTicks<=4||x.up.first_pick_eligible&&x.up.clear_ground&&x.up.own_direct_candidate?.actor===a.id);
 if(admitted.length!==1)return false;
 q.actualNativeDirectWorker={...admitted[0],strictBoundedNativeIntent:admitted[0].elapsedNativeMs<=450&&admitted[0].elapsedNativeTicks<=4,actualNativeCurrentDirectSameActorOnRelease:admitted[0].up.own_direct_candidate?.actor===a.id,exactNativeSourceAllowsSameCurrentDirectPickAfterExpiredMovingIntent:false};
 // Current source returns to the original direct picker only when the
 // expired capture still resolves to the same actor; never retarget.
 q.actualNativeDirectWorker.exactNativeSourceAllowsSameCurrentDirectPickAfterExpiredMovingIntent=!q.actualNativeDirectWorker.strictBoundedNativeIntent&&q.actualNativeDirectWorker.actualNativeCurrentDirectSameActorOnRelease;
 return true;
}
"""
def direct_worker(run,label):
 q=run.wait(label+'_clear_context','q=>H(q).selected.length===0&&H(q).facility===-1&&H(q).pending===""&&observer(q)',cap=25000)
 observed=run.page.evaluate(WORKER_EVENT,{'ident':run.ident,'timeoutMs':run.remain(30000)})
 run.r['actual_direct_worker_current_event']=observed;run.persist()
 c=observed.get('candidate');need(c is not None,'no genuine read-only current native aim; no touch')
 # Separate bounded fresh read, no input before exact same actor/point.
 fresh=run.page.evaluate(RECHECK,{'ident':run.ident,'candidate':c});run.r['actual_direct_worker_pre_touch_recheck']=fresh;run.persist();need(fresh['ok'],'candidate not current; no touch')
 b=run.tap(label,q,fresh)
 q2=run.wait(label+'_actual_native_direct_pick','(q,a)=>exactDirectWorker(q,a)',cap=45000,args={'events':b+2,'id':fresh['id'],'seq':fresh['sequence'],'logical':fresh['logical'],'ident':run.ident})
 run.check_events(label,q2,b);run.r['actual_direct_worker_native_trace']=q2['actualNativeDirectWorker'];run.persist()
 return fresh['id'],q2
def opt_command(run,label,action,confirmed,args=None,category=None,stable=False):
 seen=set();options=[action,'deck_open']+([category] if category else [])
 for i in range(3):
  q=run.wait(label+'_available_'+str(i),'(q,a)=>cmd(q,a)',cap=30000,args=[a for a in options if a not in seen])
  t=q['actualActionTarget'];chosen=t['action'];seen.add(chosen)
  b=run.tap(label if chosen==action else label+'_'+chosen,q,t)
  if chosen==action:
   ar={'events':b+2,**(args or {})}
   if stable:ar.update({'worker':h.hud(q)['selected'][0],'priorSerial':t['routeSerial'],'instance':t['instance'],'logical':[t['rect'][0]+t['rect'][2]/2,t['rect'][1]+t['rect'][3]/2]})
   q=run.wait(label+'_confirmed',confirmed,cap=35000,args=ar);run.check_events(label,q,b);return q
  q=run.wait(label+'_navigation_'+chosen,'(q,n)=>q.touches.length>=n',cap=15000,args=b+2);run.check_events(label+'_'+chosen,q,b)
 raise ValueError('actual command not exposed '+action)
def pinch(run,q):
 # One real two-finger outward pinch; exact native camera, no bridge methods.
 vp=q['title']['viewport'];r=q['nativeCanvas']['rect'];boxes=h.hud(q)['world_input_exclusions'];before=len(q['touches']);cam=q['readback']['native']['view'];size=cam['orthographic_size'];need(size>15.5,'close pinch only when needed')
 b=q['actualHorse']['projection']['actual_projected_mesh_local_aabb_rect'];mid=[b[0]+b[2]/2,b[1]+b[3]/2]
 def safe(x,y):return 18<x<vp[0]-18 and 18<y<vp[1]-18 and not any(a-6<x<a+c+6 and d-6<y<d+e+6 for a,d,c,e in boxes)
 center=next((p for p in [mid,[vp[0]*.5,vp[1]*.5],[vp[0]*.55,vp[1]*.48]] if all(safe(p[0]+sgn*ds,p[1]) for sgn in (-1,1) for ds in (35,50,70))),None);need(center,'actual safe close gesture corridor')
 def pts(ds):return [{'x':r[0]+(center[0]+s*ds)*r[2]/vp[0],'y':r[1]+center[1]*r[3]/vp[1],'id':i,'radiusX':4,'radiusY':4,'force':1} for i,s in enumerate((-1,1))]
 run.checkpoint('attempt_one_close_pinch',native_size=size,center=center)
 run.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(35)})
 for ds in (42,50,60,70):run.cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(ds)})
 run.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 q=run.wait('actual_native_close_camera','(q,a)=>q.touches.length>=a.events&&native(q).view.orthographic_size<a.size*.9',cap=30000,args={'events':before+4,'size':size});run.check_events('close_pinch',q,before,expected=4);return q
def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('pins',type=pathlib.Path);p.add_argument('--pins-sha',required=True);p.add_argument('--chromium',default='/tmp/chromium');a=p.parse_args()
 prior=W/'vc-r239-native-four-paid-horse-browser-proof/receipt.json';old=get(prior);need(sha(prior)=='bf337298138e20b6d2fab7cdc8a52fb65c8d5b09be17da2c1144034195e15158' and old['blocked_phase']=='stable_worker_actual_fixed_callback' and not old['actual_paid_stable'] and not old['actual_raster'] and old['actual_transport_receipts']['stable_worker']['delivery_observed'],'exact prior genuine fixed HUD input HOLD; not retried')
 need(sha(a.pins)==a.pins_sha,'exact independently frozen actual future route pins');pin=get(a.pins);st=a.stage.resolve();sr=st/'stage-receipt.json';s=get(sr);m=get(st/'native-only-manifest.json')
 need(pin['schema']=='vc-r239-actual-r238-stage-pin-freeze/1' and str(st)==pin['actual_stage_path'] and s['schema']=='vc-r238-native-only-stage-receipt/1' and m['schema']=='vc-r238-private-native-only-stage/1' and s['actual_prior_stage_sha256']==pin['actual_original_stage_sha256'] and s['native_export_reused'] and not s['actual_pack_adoption_runtime_proven'],'exact R238 split stage lineage')
 need(pin['source_receipt_sha256']=='391dfcc26ca32cc83c458a726b2e9812792553be469eca9d0ec5938477a13352' and pin['import_receipt_sha256']=='8c14a6afaeab5b4800aff1c400a301c456cea3d843e969360376bc982c1b128b' and pin['actual_native_art_proof_sha256']=='48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775' and m['native_art_proof_sha256']==pin['actual_native_art_proof_sha256'],'current R236 actual import, prior R229 native-only proof')
 for rel,hash_ in pin['actual_observer_source_pins'].items():need(sha(W/'vc-r236-integrated-private-source/project'/rel)==hash_,'exact current native observer source '+rel)
 need(sha(sr)==pin['actual_stage_sha256'] and s['native_only_private'] and not s['public'] and sha(st/'native-only-manifest.json')==s['manifest_sha256'],'exact private closed stage')
 for n in ['source_receipt','import_receipt','actual_export_receipt']:
  need(sha(W/pin[n+'_path'])==pin[n+'_sha256'],'exact actual dependency '+n)
 ex=get(W/pin['actual_export_receipt_path']);need(ex['actual_export'] and ex['source_receipt_sha256']==pin['source_receipt_sha256'] and ex['actual_import_receipt_sha256']==pin['import_receipt_sha256'] and sha(W/pin['actual_export_receipt_path'])==s['actual_export_sha256'],'exact current source/import/export')
 need(s['actual_current_source_receipt_sha256']==pin['source_receipt_sha256'] and s['actual_current_import_receipt_sha256']==pin['import_receipt_sha256'],'exact same observer import')
 flags=m['private_user_args'];need(flags==pin['private_user_args'] and len(flags)==13 and '--r224-worker-leather-2k-pilot' not in flags and all(flags.count(f)==1 for f in ['--r219-native-authored-horse-pilot','--r235-private-paid-horse-observer']),'actual explicit private horse observer flags')
 need(m['pack']['sha256']==ex['pack_sha256']==s['pack_sha256'] and m['transport_variant']=='r179-exclusive-verified-mainpack-adoption','exact current actual pack')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=sr},'exact stage path closure')
 for n,x in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==x['bytes'] and sha(f)==x['sha256'],'exact staged '+n)
 boot=re.sub(r'\s+','',(st/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])'
 need(guard in boot and "args:['--main-pack',p.path,'--',...m.private_user_args]" in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]"),'exact real boot guarded flags')
 ver=pin['readback_version'];need(ver=='R238','exact current host global')
 h.READ=h.READ.replace('R150',ver).replace('r150',ver.lower());h.PASSIVE=h.PASSIVE.replace('R150',ver).replace('r150',ver.lower()).replace((P.parent/'webgl-actual-target-witness.js').read_text(),(W/'vc-r206-current-close-material-witness-prep/webgl-actual-target-witness.js').read_text())
 a.out.mkdir(exist_ok=False);start=time.monotonic();res={'schema':'vc-r244-native-web-direct-paid-horse-raster/1','actual_prior_r239_hold_sha256':'bf337298138e20b6d2fab7cdc8a52fb65c8d5b09be17da2c1144034195e15158','actual_capture_backing':list(CAP),'direct_world_worker_only':True,'fixed_worker_shortcut_not_retried':True,'actual_base_source_receipt_sha256':pin['source_receipt_sha256'],'actual_base_import_receipt_sha256':pin['import_receipt_sha256'],'prior_native_horse_proof_sha256':pin['actual_native_art_proof_sha256'],'prior_native_horse_proof_not_current_web':True,'private':True,'public':False,'phone_verified':False,'actual_browser_run':True,'actual_paid_stable':False,'actual_paid_horse':False,'actual_raster':False,'actual_visual_capture_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'source_errors':[],'console_errors':[],'page_errors':[],'requests':[],'responses':[],'_started':start,'failure':None,'blocked_phase':None,'stage_sha256':sha(sr),'actual_pack_sha256':m['pack']['sha256']}
 def persist():save(a.out/'receipt.json',res)
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def do_GET(self):
   u=urlsplit(self.path)
   if u.query or u.fragment or u.path[1:] not in files:self.send_error(404);return
   super().do_GET()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port)
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r235-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAP[0],'height':CAP[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda e:res['page_errors'].append(str(e)[:1000]));page.on('request',lambda e:res['requests'].append({'url':e.url,'method':e.method}));page.on('response',lambda e:res['responses'].append({'url':e.url,'status':e.status,'bytes':e.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':res['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','invalid call. nonexistent','failed to compile shader']):res['source_errors'].append(t[:1500]);persist()
   page.on('console',console);cdp=ctx.new_cdp_session(page);run=h.Session(page,cdp,res,persist,start+540)
   page.route('http**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
   page.add_init_script(h.PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrown"+ver+"NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.some(b=>b.name==='NewSpacingFour')}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(h.READ);ad=q['readback']['actualPackAdoption'];need(ad['actualSameBackingBuffer'] and ad['actualExternalRefDropped'] and not ad['actualPackPreloadQueueUsed'] and ad['actualBytes']==m['pack']['bytes'] and ad['actualPath']==m['pack']['path'],'actual exclusive exact pack adopted')
   t=q['title'];b=next(b for b in t['buttons'] if b['name']=='NewSpacingFour');need(b['enabled'] and b['rect']==b['clip'] and t['r158_title_modes']['actual_selected_count']==4 and not t['r158_title_modes']['actual_layout_hold'],'actual default 4P native title')
   x,y,w,z=b['rect'];vw,vh=t['viewport'];pt=[(x+w/2)*CAP[0]/vw,(y+z/2)*CAP[1]/vh];need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",pt),'actual canvas title target')
   run.direct_touch('title',pt,0);q=run.wait('actual_native_four_opening',"q=>observer(q)&&q.title.native_hud?.actual_mounted&&!q.title.native_hud?.actual_geometry_hold",cap=160000);run.ident=h.identity(q);run.check_events('title',q,0)
   need(any(r['url']==origin+'/'+m['pack']['path'] and r['status']==200 and r['bytes']==str(m['pack']['bytes']) for r in res['responses']),'exact actual pack transfer')
   worker,q=direct_worker(run,'direct_stable_worker')
   q=opt_command(run,'arm_stable','stable','(q,a)=>q.touches.length>=a.events&&exactStableArm(q,a)',category='build',stable=True)
   sid,q=run.placement('pay_stable','stable',worker,[67,8],[0,84,0]);res['actual_paid_stable']=True;persist()
   q=run.wait('actual_same_stable_completed','(q,id)=>activeSite(q,id,"stable",true)&&HW(q).actual_current_stables.some(x=>x.id===id)',cap=125000,args=sid)
   strow=next(x for x in q['title']['native_paid_market_witness']['r235_paid_horse_observer']['actual_current_stables'] if x['id']==sid)
   if not strow['actual_native_select_point']:q=run.pan('center_paid_stable',q,strow['actual_projected_center'])
   q=run.wait('current_native_stable_select_target','(q,id)=>stableTarget(q,id)',cap=20000,args=sid);b=run.tap('select_native_stable',q,q['actualActionTarget'])
   q=run.wait('actual_native_stable_selected','(q,a)=>q.touches.length>=a.events&&H(q).facility===a.id&&H(q).pending===""',cap=25000,args={'events':b+2,'id':sid});run.check_events('select_native_stable',q,b)
   q=run.wait('actual_native_horse_affordable','q=>balance(q,[43,12,15])',cap=45000)
   q=opt_command(run,'train_one_native_horse','horse','(q,a)=>q.touches.length>=a.events&&paidHorse(q,a)',{'id':sid},category='train')
   pay=q['actualHorseCallback'];res['actual_paid_horse_queue']=pay;res['actual_paid_horse']=True;persist()
   args={'old':pay['actual_training']['own_horse_ids_before']}
   q=run.wait('current_new_paid_horse_spawn_and_bound','(q,a)=>currentHorse(q,a,false)&&HW(q).actual_current_stables.some(s=>s.id==='+str(sid)+'&&s.actual_native_queue.length===0)',cap=65000,args=args)
   if q['actualHorse']['projection']['actual_orthographic_size']>15.5:pinch(run,q)
   pre=run.wait('one_actual_horse_close_capture_pre','(q,a)=>currentHorse(q,a,true)',cap=25000,args=args);res['actual_close_pre']=pre;res['cdp_capture_attempted']=True;persist()
   raw=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True)
   file=a.out/'actual-native-paid-horse-960x540.png';file.write_bytes(raw)
   with Image.open(file) as im:need(im.size==CAP and im.format=='PNG','actual compositor format');im.verify()
   res['actual_raster']=True;res['screenshot']={'path':file.name,'sha256':sha(file),'qualified':False};persist()
   post=run.wait('one_actual_horse_close_capture_post','(q,a)=>currentHorse(q,a,true)',cap=18000,args=args);res['actual_close_post']=post;persist()
   need(pre['actualHorse']['id']==post['actualHorse']['id'] and pre['readback']['native']['view']==post['readback']['native']['view'] and pre['actualHorse']['actor']['cell']==post['actualHorse']['actor']['cell'],'same native horse/current camera/cell bracket')
   a0=pre['actualHorse']['projection']['actual_projected_mesh_local_aabb_rect'];a1=post['actualHorse']['projection']['actual_projected_mesh_local_aabb_rect'];vp=pre['title']['viewport'];sx=CAP[0]/vp[0];sy=CAP[1]/vp[1]
   x0=max(0,math.floor(min(a0[0],a1[0])*sx)-20);y0=max(0,math.floor(min(a0[1],a1[1])*sy)-25);x1=min(CAP[0],math.ceil(max(a0[0]+a0[2],a1[0]+a1[2])*sx)+20);y1=min(CAP[1],math.ceil(max(a0[1]+a0[3],a1[1]+a1[3])*sy)+20)
   with Image.open(file) as im:
    crop=im.crop((x0,y0,x1,y1));rgb=crop.convert('RGB');sample=list(rgb.getdata());need(len(set(sample))>100,'nonuniform current projected horse crop');crop.save(a.out/'actual-native-paid-horse-original-pixels.png')
   res['screenshot'].update({'qualified':True,'crop_original_pixels':[x0,y0,x1,y1],'crop_sha256':sha(a.out/'actual-native-paid-horse-original-pixels.png'),'scope':'actual compositor bracket with same current paid horse source material and projected local mesh AABB; not animated vertex/pixel segmentation, GPU completion or whole rider quality proof'});res['actual_visual_capture_pass']=True;persist();ctx.close()
 except Exception as e:res['failure']=repr(e)
 finally:server.shutdown();res['pass']=res['actual_paid_stable'] and res['actual_paid_horse'] and res['actual_visual_capture_pass'] and not res['source_errors'] and not res['page_errors'];persist()
 return 0 if res['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
