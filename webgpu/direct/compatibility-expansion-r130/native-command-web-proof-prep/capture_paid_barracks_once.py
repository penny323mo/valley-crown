#!/usr/bin/env python3
"""Private R130: one actual worker/ordinary barracks arm + paid legal placement, no synthetic native commands."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
CAPTURE_BACKING=(960,540)
RUN_CAP_SECONDS=480
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def identity(q):
 n=q['readback']['native'];return [n['session'],n['presentation_lease']['offer']['model_instance']]
def hud(q):return q['readback']['native']['hud']
def tick(q):return q['readback']['native']['tick']
def current_witness(q):return q['title']['native_paid_market_witness']
def value_js(obj):return json.dumps(obj,separators=(',',':'))
READ="()=>{const r=window.ValleyCrownR130NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false,actualWebGLContext:(()=>{try{const gl=window.__r116ActualWebGL;if(!gl||gl.canvas!==c)return {observed:false};return {observed:true,drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],defaultContextAntialias:gl.getContextAttributes()?.antialias??null,internalMSAARenderbufferObserved:false,configuredNoAAIsSourceSettingNotGPUMeasurement:true};}catch(_){return {observed:false};}})()}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"
PASSIVE=r"""{
const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas')window.__r116ActualWebGL=gl;return gl;};
window.__nativeOnlyTouches=[];window.__r116PassiveInput=[];
for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel'])addEventListener(type,e=>{
 const t=performance.now(),c=document.getElementById('canvas'),isPointer=type.startsWith('pointer'),p=window.ValleyCrownR90FourNativeAim??null;
 const points=isPointer?[{x:e.clientX,y:e.clientY,id:e.pointerId}]:Array.from(e.changedTouches??[],z=>({x:z.clientX,y:z.clientY,id:z.identifier}));
 // Record the DOM event first. Native snapshot callbacks are not needed to
 // observe transport delivery and cannot prevent that observation.
 const row={type,trusted:e.isTrusted,pointerType:isPointer?e.pointerType:'touch',x:points[0]?.x??null,y:points[0]?.y??null,target:e.target?.id||'',browserMs:t,points,actualDomHit:points.length>0&&points.every(z=>document.elementFromPoint(z.x,z.y)===c),actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:null};
 window.__r116PassiveInput.push(row);
 if(isPointer&&(type==='pointerdown'||type==='pointerup'))window.__nativeOnlyTouches.push(row);
 try{row.actualCurrentNativeScope=window.ValleyCrownR130NativeScope?.()??null;}catch(_){row.scopeError=true;}
},{capture:true,passive:true});
}"""
ART_JS="q=>{const n=q.title,h=n?.native_hud,k=n?.r126_native_field_skin,route=n?.native_command_route_trace;return n?.active&&n.tick>=40&&h?.actual_mounted&&!h?.actual_geometry_hold&&h.actual_native_command_identity_retained&&k?.actual_mounted&&k.actual_map_original&&k.actual_commands_original&&k.actual_map_square&&k.actual_map_area?.[2]>=166&&k.actual_native_icons?.worker?.actual_icon&&k.actual_native_icons.worker.actual_atlas_source==='res://ui/folios/command-folio-atlas.png'&&JSON.stringify(k.actual_native_icons.worker.actual_atlas_region)==='[404,259,88,122]'&&route?.schema==='vc-r123-native-command-routing-trace/1'&&route.observation_only===true&&route.native_command_dispatch_unchanged===true&&route.synthetic_input===false;}"
WITNESS_JS=(D/'fresh-witness-functions.js').read_text()
# Browser-only passive state and current exact points; no command injection.
GLUE_JS=r'''
function native(q){return q.readback.native}
function H(q){return native(q).hud}
function W(q){return q.title.native_paid_market_witness}
function same(q,ident){const n=native(q);return !ident||(n.session===ident[0]&&n.presentation_lease.offer.model_instance===ident[1]&&W(q)?.model_instance===ident[1]);}
function css(q,p){const c=q.nativeCanvas.rect,v=q.title.viewport;return [c[0]+p[0]*c[2]/v[0],c[1]+p[1]*c[3]/v[1]]}
function hit(p){const c=document.getElementById('canvas');return Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&document.elementFromPoint(...p)===c;}
function boxContains(b,p){return p[0]>=b[0]&&p[0]<=b[0]+b[2]&&p[1]>=b[1]&&p[1]<=b[1]+b[3]}
function route(q){return q.title?.native_command_route_trace}
function cmd(q,actions){for(const a of actions){
 const rows=H(q).commands.filter(x=>x.action===a);if(rows.length!==1)continue;
 const r=rows[0],p=css(q,[r.rect[0]+r.rect[2]/2,r.rect[1]+r.rect[3]/2]),s=q.title.native_hud.actual_safe_rect,cv=q.nativeCanvas.rect,v=q.title.viewport;
 if(!hit(p)||r.rect[2]*cv[2]/v[0]<44||r.rect[3]*cv[3]/v[1]<44||r.rect[0]<s[0]||r.rect[1]<s[1]||r.rect[0]+r.rect[2]>s[0]+s[2]||r.rect[1]+r.rect[3]>s[1]+s[3])continue;
 let instance=null;
 if(a==='barracks'){
  instance=String(r.token).split(':')[1];const art=q.title.native_current_portrait_art?.actual_visible_command_art?.filter(x=>x.native_button_instance===instance)??[];
  if(r.method!=='command'||!instance||art.length!==1||art[0].native_button_disabled||JSON.stringify(art[0].native_button_rect)!==JSON.stringify(r.rect)||JSON.stringify(art[0].native_button_visible_clip)!==JSON.stringify(r.rect)||art[0].actual_source?.source_texture_path!=='res://ui/portraits/r104/barracks.png'||!route(q)?.serial&&route(q)?.serial!==0)continue;
 }
 q.actualActionTarget={action:a,rect:r.rect,token:r.token,point:p,nativeTick:native(q).tick,method:r.method,instance,routeSerial:route(q)?.serial??-1};return true;}return false}
function exactBarracksArm(q,args){
 const t=route(q),id=args.instance,model=native(q).presentation_lease.offer.model_instance;
 if(t?.schema!=='vc-r123-native-command-routing-trace/1'||t.model_instance!==model||H(q).pending!=='barracks'||H(q).selected.length!==1||H(q).selected[0]!==args.worker)return false;
 const rows=t.rows.filter(x=>x.serial>args.priorSerial&&x.model_instance===model);
 const enter=rows.filter(x=>x.phase==='actual_command_enter'&&x.action==='barracks');
 const exit=rows.filter(x=>x.phase==='actual_command_return'&&x.action==='barracks');
 const down=rows.filter(x=>x.phase==='button_down'&&x.action==='barracks'&&x.button?.instance===id);
 const up=rows.filter(x=>x.phase==='button_up'&&x.action==='barracks'&&x.button?.instance===id);
 if(enter.length!==1||exit.length!==1||down.length!==1||up.length!==1)return false;
 const a=enter[0],b=exit[0];
 if(a.button?.instance!==id||a.button.pressed_connections!==1||a.serial>=b.serial||down[0].serial>=a.serial||up[0].serial<=down[0].serial||!b.same_native_tick||!b.armed||!b.actual_bank_unchanged||!b.actual_site_count_unchanged||b.before.pending!==''||b.after.pending!=='barracks'||b.before.selected?.length!==1||b.before.selected[0]!==args.worker||b.after.selected[0]!==args.worker)return false;
 q.actualNativeArmTrace={enter:a,returned:b,buttonDown:down[0],buttonUp:up[0],allActualRows:rows};
 return true;
}
function groundTarget(q,row){if(!row?.point||row.point.length!==2)return false;const p=css(q,row.point);if(!hit(p)||H(q).world_input_exclusions.some(b=>boxContains(b,row.point)))return false;q.actualActionTarget={...row,point:p,logical:row.point};return true;}
function paid(q,k,cost,cell=null){const a=W(q)?.actual_callback_trace?.filter(x=>x.label===k&&x.accepted&&x.same_native_tick&&x.actual_bank_delta?.every((n,i)=>n===cost[i]))??[];if(a.length!==1)return false;const x=a[0];if(k==='grand_age'){if(!(x.before.age===1&&x.after.age===1&&x.before.age_left===0&&x.after.age_left>0))return false;}else{if(!x.paid_site||x.after.site_count!==x.before.site_count+1||x.paid_site.kind!==k||x.paid_site.cell[0]!==cell[0]||x.paid_site.cell[1]!==cell[1])return false;}q.actualPaidCallback=x;return true;}
function activeSite(q,id,k,done){return native(q).sites.some(x=>x.id===id&&x.kind===k&&x.owner===0&&x.done===done);}
function balance(q,cost){return cost.every((n,i)=>H(q).bank[i]>=n)}
'''
class Session:
 def __init__(self,page,cdp,result,persist,deadline):
  self.page=page;self.cdp=cdp;self.r=result;self.persist=persist;self.deadline=deadline;self.ident=None;self.current=None;self.used=set()
 def remain(self,cap=90000):
  ms=min(cap,int((self.deadline-time.monotonic())*1000));need(ms>100,'absolute bounded 8min session cap');return ms
 def checkpoint(self,label,**info):
  self.r['checkpoints'].append({'phase':label,'elapsed_ms':(time.monotonic()-self.r['_started'])*1000,**info});self.persist()
 def wait(self,label,predicate,cap=90000,args=None):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  # One strict native/art sample per completed phase, not a separate
  # race-prone page.evaluate after wait readiness. Predicate reads only q.
  ident=value_js(self.ident);arg=value_js(args)
  expr="()=>{"+WITNESS_JS+"\n"+GLUE_JS+";const gate=q=>same(q,"+ident+")&&("+predicate+")(q,"+arg+")===true;return captureOneAtomicCurrentNativeSample("+READ+",gate,{requireArtStamp:true,targetBacking:"+value_js(list(CAPTURE_BACKING))+",phaseLabel:"+value_js(label)+"});}"
  try:
   h=self.page.wait_for_function(expr,timeout=self.remain(cap),polling=700);o=h.json_value()
   self.r['last_atomic_witness']=o;self.persist()
   need(o['actualWitness']['all'] and o['actualWitness']['artReady'] and o['actualWitness']['actualSameTaskReadAndGate'],'actual strict same-task native witness')
   q=o['q']
   need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error during '+label)
   if self.ident is not None:need(identity(q)==self.ident,'same exact real native model/session')
   self.current=q
   self.checkpoint(label,tick=tick(q),native_session=identity(q),witness=o['actualWitness'],hud=hud(q),market_witness=q['title'].get('native_paid_market_witness'))
   return q
  except Exception:
   try:self.r['last_failed_witness_diagnostic']=self.page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
   except Exception:pass
   try:self.r['last_failed_passive_input']=self.page.evaluate("()=>({pointer:window.__nativeOnlyTouches??[],all:window.__r116PassiveInput??[],nativeTrace:window.ValleyCrownSpacingReadback?.actual_native_direct_touch_trace??null,actualNativeCommandRoute:window.ValleyCrownSpacingReadback?.native_command_route_trace??null})")
   except Exception:pass
   self.r['blocked_phase']=label;self.persist();raise
 def direct_touch(self,label,p,before,q=None):
  # One explicit CDP trusted touch pair, no Playwright synthetic DOM events.
  # Command acknowledgement alone is not proof of actual DOM delivery.
  transport={'point':p,'before_pointer_events':before,'attempted':True,'cdp_acks':[],'delivery_observed':False}
  self.r.setdefault('actual_transport_receipts',{})[label]=transport;self.persist()
  start=time.monotonic_ns();self.remain()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':float(p[0]),'y':float(p[1]),'id':0,'radiusX':1,'radiusY':1,'force':1}]})
  transport['cdp_acks'].append({'type':'touchStart','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  transport['cdp_acks'].append({'type':'touchEnd','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  # Observe DOM delivery independently of the heavyweight native semantic gate.
  # This read-only wait never sends another physical input or changes selection.
  try:
   h=self.page.wait_for_function("(before)=>{const p=window.__nativeOnlyTouches??[],all=window.__r116PassiveInput??[];return p.length>=before+2?{pointer:p.slice(before),all}:false;}",arg=before,timeout=self.remain(15000),polling=250)
   observed=h.json_value()
  except Exception as e:
   transport['delivery_wait_error']=repr(e)
   try:observed=self.page.evaluate("(before)=>({pointer:(window.__nativeOnlyTouches??[]).slice(before),all:window.__r116PassiveInput??[]})",before)
   except Exception as ee:transport['delivery_evidence_error']=repr(ee);observed=None
  transport['actual_observed_events']=observed;self.persist()
  events=(observed or {}).get('pointer',[])
  valid=(len(events)==2 and [z['type'] for z in events]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and z['actualDomHit'] and math.hypot(z['x']-p[0],z['y']-p[1])<=2 for z in events))
  transport['delivery_observed']=bool(valid);self.persist()
  need(valid,'actual trusted canvas transport unconfirmed: '+label)
  return before
 def tap(self,label,q,target):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  need(label not in self.used,'never repeat attempted real action '+label);self.used.add(label)
  p=target['point'];need(len(p)==2 and all(math.isfinite(float(x)) for x in p),'observed current real point')
  before=len(q['touches']);self.checkpoint('attempt_'+label,point=p,native_tick=tick(q),actual_target=target,pointer_events_before=before)
  return self.direct_touch(label,p,before,q)
 def check_events(self,label,q,before,expected=2):
  events=q['touches'][before:];need(len(events)==expected and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and z['actualDomHit'] for z in events),'actual trusted canvas event receipt '+label)
  need(sum(z['type']=='pointerdown' for z in events)==expected//2 and sum(z['type']=='pointerup' for z in events)==expected//2,'actual trusted down/up pairs '+label)
  self.r['actual_input_receipts'][label]=events;self.persist()
  return events
 def command(self,label,action,after,category=None,cap=60000):
  # Only current visible enabled native controls via genuine existing
  # callbacks. Each navigation action is distinct and at most once/phase.
  options=[action,'deck_open']
  if category:options.append(category)
  visited=set()
  for step in range(3):
   q=self.wait(label+'_available_'+str(step)," (q,args)=>cmd(q,args)",cap=cap,args=[a for a in options if a not in visited])
   target=q['actualActionTarget'];chosen=target['action'];visited.add(chosen)
   if chosen==action:
    need(chosen=='barracks' and target['routeSerial']>=0 and target['instance'],'current exact native barracks trace and target before physical tap')
    chosen_worker=hud(q)['selected'];need(len(chosen_worker)==1,'one actual selected native worker')
    b=self.tap(label,q,target)
    q2=self.wait(label+'_confirmed',"(q,args)=>q.touches.length>=args.minEvents&&exactBarracksArm(q,args)",cap=cap,args={'minEvents':b+2,'priorSerial':target['routeSerial'],'instance':target['instance'],'worker':chosen_worker[0]})
    self.check_events(label,q2,b);self.r['actual_barracks_arm_trace']=q2['actualNativeArmTrace'];self.persist();return q2
   b=self.tap(label+'_navigate_'+chosen,q,target)
   q2=self.wait(label+'_navigated_'+chosen,"(q,args)=>q.touches.length>=args&&true",cap=15000,args=b+2)
   self.check_events(label+'_navigate_'+chosen,q2,b)
  raise ValueError('current genuine command not exposed after bounded real navigation '+action)
 def worker(self,label):
  q=self.wait(label+'_fixed_hud_ready',"""(q)=>{const f=q.title.native_fixed_worker_selection,h=q.title.native_hud;
   if(H(q).selected.length!==0||H(q).facility!==-1||H(q).pending!==''||f?.schema!=='vc-r119-native-current-fixed-worker-selection/1'||f.actual_name!=='R119SelectVisibleWorker'||!f.actual_visible||!f.actual_enabled||f.actual_pressed_connections!==1||!f.actual_current_eligible_ids?.length||f.bridge_action_added||!f.actual_scope_diagnostic?.eligible_scope||f.actual_scope_diagnostic?.web_runtime!==true||f.actual_scope_diagnostic?.actual_native_surface_web!==true||!f.actual_scope_diagnostic?.native_local_bridge_not_external||h.actual_geometry_hold)return false;
   const rect=f.actual_rect,safe=h.actual_safe_rect;if(!rect||!safe||rect[0]<safe[0]||rect[1]<safe[1]||rect[0]+rect[2]>safe[0]+safe[2]||rect[1]+rect[3]>safe[1]+safe[3])return false;
   const cv=q.nativeCanvas.rect,v=q.title.viewport;if(rect[2]*cv[2]/v[0]<44||rect[3]*cv[3]/v[1]<44)return false;
   const pt=css(q,[rect[0]+rect[2]/2,rect[1]+rect[3]/2]);if(!hit(pt))return false;
   q.actualActionTarget={point:pt,rect,action:'fixed_native_visible_worker_button',actual_current_eligible_ids:f.actual_current_eligible_ids,prior_selection:f.actual_last_native_selection};return true;}""",cap=60000)
  target=q['actualActionTarget'];b=self.tap(label,q,target)
  prior=target.get('prior_selection') or {}
  q2=self.wait(label+'_actual_fixed_callback',"""(q,args)=>{const f=q.title.native_fixed_worker_selection,r=f?.actual_last_native_selection;
   return q.touches.length>=args.events&&r?.actual_pressed&&r.authority==='native_local_selection_only'&&r.model_instance===native(q).presentation_lease.offer.model_instance&&r.actual_own_visible_at_press&&r.actual_cargo===0&&r.actual_mode!=='build'&&r.actual_bank_unchanged&&r.actual_actor_unchanged&&r.native_tick_before===r.native_tick_after&&r.native_tick_after>=args.beforeTick&&JSON.stringify(r)!==JSON.stringify(args.prior)&&r.actual_selected_before.length===0&&r.actual_selected_after.length===1&&r.actual_selected_after[0]===r.actor&&H(q).selected.length===1&&H(q).selected[0]===r.actor&&H(q).facility===-1&&H(q).pending==='';}""",cap=30000,args={'events':b+2,'beforeTick':tick(q),'prior':prior})
  self.check_events(label,q2,b)
  r=q2['title']['native_fixed_worker_selection']['actual_last_native_selection']
  self.r[label+'_actual_fixed_gui_receipt']=r;self.persist()
  return r['actor'],q2
 def pan(self,label,q,target):
  # At most one real two-finger translation per distinct placement or
  # framing need. No direct camera callback, no bridge command. Browser
  # trusted native pointer traces and actual camera change required.
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  need(label not in self.used,'never repeat camera gesture '+label);self.used.add(label)
  vp=q['title']['viewport'];p=target
  dx=max(-145,min(145,vp[0]*.5-p[0]));dy=max(-145,min(145,vp[1]*.47-p[1]))
  boxes=hud(q)['world_input_exclusions'];rect=q['nativeCanvas']['rect']
  def free(pt):return 22<pt[0]<vp[0]-22 and 22<pt[1]<vp[1]-22 and not any(b[0]-5<=pt[0]<=b[0]+b[2]+5 and b[1]-5<=pt[1]<=b[1]+b[3]+5 for b in boxes)
  pair=None
  for y in (175,220,265,310):
   for x in (280,400,540,660):
    pts=[[x-40,y],[x+40,y]]
    if all(free([p[0]+dx*t,p[1]+dy*t]) for p in pts for t in (0,.25,.5,.75,1)):
     pair=pts;break
   if pair:break
  need(pair is not None and math.hypot(dx,dy)>10,'no safe current ordinary two-finger pan corridor')
  def css(p):return [rect[0]+p[0]*rect[2]/vp[0],rect[1]+p[1]*rect[3]/vp[1]]
  before=len(q['touches']);cam=q['readback']['native']['view'];self.checkpoint('attempt_'+label,world_camera_before=cam,translation=[dx,dy],points=pair)
  def pts(t):return [{'x':css([p[0]+dx*t,p[1]+dy*t])[0],'y':css([p[0]+dx*t,p[1]+dy*t])[1],'id':i,'radiusX':4,'radiusY':4,'force':1} for i,p in enumerate(pair)]
  self.remain();self.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(0)})
  for f in (.2,.4,.6,.8,1):self.cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(f)})
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  q2=self.wait(label+'_observed',"(q,args)=>q.touches.length>=args.events&&JSON.stringify(native(q).view.focus)!==JSON.stringify(args.focus)",cap=25000,args={'events':before+4,'focus':cam['focus']})
  self.check_events(label,q2,before,expected=4);return q2
 def placement(self,label,kind,worker,cell,cost):
  q=self.wait(label+'_local_preflight',"(q,args)=>{const x=W(q)?.actual_visible_plot;return x?.kind===args.kind&&x.worker===args.worker&&x.cell[0]===args.cell[0]&&x.cell[1]===args.cell[1]&&x.actual_visible_local_preflight===true&&x.actual_tick===q.title.tick;}",cap=60000,args={'kind':kind,'worker':worker,'cell':cell})
  local=q['title']['native_paid_market_witness']['actual_visible_plot']
  if not local['tap_ready']:q=self.pan(label+'_local_pan',q,local['projected_point'])
  q=self.wait(label+'_actual_ground_target',"(q,args)=>{const x=W(q)?.actual_visible_plot;return x?.kind===args.kind&&x.worker===args.worker&&x.cell[0]===args.cell[0]&&x.cell[1]===args.cell[1]&&x.tap_ready===true&&x.actual_visible_local_preflight===true&&x.actual_tick===q.title.tick&&groundTarget(q,x);}",cap=30000,args={'kind':kind,'worker':worker,'cell':cell})
  b=self.tap(label,q,q['actualActionTarget'])
  q2=self.wait(label+'_paid_atomically',"(q,args)=>q.touches.length>=args.events&&paid(q,args.kind,args.cost,args.cell)&&H(q).pending===''&&native(q).sites.some(s=>s.id===q.actualPaidCallback.paid_site.id&&s.owner===0&&s.kind===args.kind)",cap=30000,args={'events':b+2,'kind':kind,'cost':cost,'cell':cell})
  self.check_events(label,q2,b)
  pay=q2['actualPaidCallback'];need(pay['paid_site']['builder']==worker,'same real paid builder')
  self.r[label+'_actual_payment']=pay;self.persist()
  return pay['paid_site']['id'],q2

def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--stage-sha',required=True);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(sha(rp)==a.stage_sha,'exact stage receipt');s=json.loads(rp.read_text())
 need(s['schema']=='vc-r130-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private R130 native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'actual closed stage file tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact actual stage file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native stage manifest')
 a.out.mkdir(exist_ok=False)
 started=time.monotonic();deadline=started+RUN_CAP_SECONDS
 result={'schema':'vc-r130-actual-ordinary-paid-barracks-web-proof/1','actual_browser_run':True,'private':True,'public':False,'deployment':False,'phone_verified':False,'actual_barracks_arm_trace':None,'actual_barracks_paid':False,'actual_ordinary_barracks_70w':False,'explicit_requested_backing':list(CAPTURE_BACKING),'actual_raster':False,'native_opening_pass':False,'full_product_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'failure':None,'blocked_phase':None,'run_cap_seconds':RUN_CAP_SECONDS,'_started':started}
 def persist():save(a.out/'receipt.json',result)
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def ok(self):
   u=urlsplit(self.path);return not u.query and not u.fragment and not u.netloc and u.path.startswith('/') and u.path[1:] in files
  def do_GET(self):
   if not self.ok():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.ok():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port)
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r116-paid-market-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAPTURE_BACKING[0],'height':CAPTURE_BACKING[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]))
   page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}))
   page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console)
   cdp=ctx.new_cdp_session(page);run=Session(page,cdp,result,persist,deadline)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrownR130NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(c['rect']==[0,0,*CAPTURE_BACKING] and [c['width'],c['height']]==list(CAPTURE_BACKING) and c['reportedDevicePixelRatio']==1 and c['effectiveBackingDpr']==[1,1],'actual title real native CSS/backing960x540, DPR1 before any tap')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual genuine NewSpacingFour')
   xy=[c['rect'][0]+(x+w/2)*c['rect'][2]/vw,c['rect'][1]+(y+h/2)*c['rect'][3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title DOM canvas target')
   need(not result['source_errors'] and not result['page_errors'],'actual no source error before title')
   run.checkpoint('attempt_title',point=xy,actual_backing=c);run.direct_touch('title',xy,0)
   op=run.wait('actual_native_opening',ART_JS,cap=120000)
   run.ident=identity(op);run.check_events('title',op,0);need(current_witness(op)['model_instance']==run.ident[1] and current_witness(op)['observation_only'],'actual passive native market observer mounted')
   result['native_opening_pass']=True;result['optional_worker_opening_observation_unqualified']=op['title'].get('native_worker_detail');result['opening_native_identity']=run.ident;result['opening_tick']=tick(op);result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'],'exact actual native pack transferred');persist()
   # Actual fixed native GUI selection; one trusted tap and callback.
   worker,q=run.worker('barracks_worker')
   result['actual_barracks_worker']=worker
   run.command('arm_barracks','barracks',None,category='build')
   sid,q=run.placement('pay_barracks','barracks',worker,[67,8],[0,70,0])
   result['actual_barracks_paid']=True;result['barracks_site']=sid;persist()
   # Exactly one legal paid ordinary barracks, not repeated trials or full
   # market/visual/phone qualification. Actual source native witness
   # reported atomic [0,70,0] payment and exact visible native footprint.
   receipt=result['pay_barracks_actual_payment']
   need(receipt['actual_bank_delta']==[0,70,0] and receipt['same_native_tick'] and receipt['accepted'] and receipt['paid_site']['kind']=='barracks' and receipt['paid_site']['builder']==worker,'actual ordinary native legal paid barracks')
   result['actual_ordinary_barracks_70w']=True
   result['actual_barracks_paid_tick']=receipt['after']['tick']
   persist()
   ctx.close()
 except Exception as exc:
  result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-started
 result['pass']=bool(result.get('actual_ordinary_barracks_70w') and result.get('actual_barracks_arm_trace') and result.get('actual_barracks_paid') and not result['failure'] and not result['source_errors'] and not result['page_errors'] and result.get('actual_pack_transfer'))
 result['full_product_pass']=False;result.pop('_started',None);persist()
 print(json.dumps({k:result.get(k) for k in ['pass','actual_barracks_worker','actual_barracks_paid','actual_ordinary_barracks_70w','actual_elapsed_seconds','blocked_phase','failure']},indent=2))
 return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
