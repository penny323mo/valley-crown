#!/usr/bin/env python3
"""Private R116, one real ordinary paid market Web session; no synthetic model commands."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
CAPTURE_BACKING=(960,540)
RUN_CAP_SECONDS=720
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
READ="()=>{const r=window.ValleyCrownR116NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false,actualWebGLContext:(()=>{try{const gl=window.__r116ActualWebGL;if(!gl||gl.canvas!==c)return {observed:false};return {observed:true,drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],defaultContextAntialias:gl.getContextAttributes()?.antialias??null,internalMSAARenderbufferObserved:false,configuredNoAAIsSourceSettingNotGPUMeasurement:true};}catch(_){return {observed:false};}})()}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,touches:window.__nativeOnlyTouches??[]};}"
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
 try{row.actualCurrentNativeScope=window.ValleyCrownR116NativeScope?.()??null;}catch(_){row.scopeError=true;}
},{capture:true,passive:true});
}"""
ART_JS="q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;return n?.active&&n.tick>=40&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.actual_leaf_mip_textures_bound&&e?.actual_top_source_alpha_preserved&&e?.actual_tiny_mip_coverage_derivative_bound&&e?.forest_tiny_mip_coverage_derivative?.actual_current_complete_derivative_groves_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound))&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;}"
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
function cmd(q,actions){for(const a of actions){const rows=H(q).commands.filter(x=>x.action===a);if(rows.length!==1)continue;const r=rows[0],p=css(q,[r.rect[0]+r.rect[2]/2,r.rect[1]+r.rect[3]/2]);if(!hit(p))continue;q.actualActionTarget={action:a,rect:r.rect,token:r.token,point:p,nativeTick:native(q).tick,method:r.method};return true;}return false}
function groundTarget(q,row){if(!row?.point||row.point.length!==2)return false;const p=css(q,row.point);if(!hit(p)||H(q).world_input_exclusions.some(b=>boxContains(b,row.point)))return false;q.actualActionTarget={...row,point:p,logical:row.point};return true;}
function paid(q,k,cost,cell=null){const a=W(q)?.actual_callback_trace?.filter(x=>x.label===k&&x.accepted&&x.same_native_tick&&x.actual_bank_delta?.every((n,i)=>n===cost[i]))??[];if(a.length!==1)return false;const x=a[0];if(k==='grand_age'){if(!(x.before.age===1&&x.after.age===1&&x.before.age_left===0&&x.after.age_left>0))return false;}else{if(!x.paid_site||x.after.site_count!==x.before.site_count+1||x.paid_site.kind!==k||x.paid_site.cell[0]!==cell[0]||x.paid_site.cell[1]!==cell[1])return false;}q.actualPaidCallback=x;return true;}
function activeSite(q,id,k,done){return native(q).sites.some(x=>x.id===id&&x.kind===k&&x.owner===0&&x.done===done);}
function balance(q,cost){return cost.every((n,i)=>H(q).bank[i]>=n)}
function marketArt(q,id){
 const a=q.title.native_market_semantic_hd;
 if(a?.schema!=='vc-r116-market-semantic-hd/1'||!a.actual_merchant_geometry||!a.actual_structural_wood_2k_bound||!a.actual_fabric_2k_weave_detail_bound||a.hd_quality_ready!==false||!a.fabric_original_1k_pattern_and_256_arm_retained||!a.retained_props_original_atlas)return false;
 const m=a.actual_markets?.filter(x=>x.site===id&&x.owner===0&&x.actual_native_cells===21&&x.actual_original_query_and_roof_preserved);
 if(m?.length!==1||m[0].actual_stalls?.length!==2)return false;
 const pins={
 '62e7a54a897d0133d9691620f52a412a192a095051aa7c6554e9024a174a17a2':{R115_retained_bread_basket_sack:[3608,'retained'],R115_wood_frame_counter:[234,'wood'],R115_striped_awning:[704,'fabric']},
 '560285e13f0abc1c40ec19442092ff9e13f90888851a291edfe09bb91d92324a':{R115_retained_rail_degenerate_original_uv:[40,'retained'],R115_wood_frame_counter:[212,'wood'],R115_dyed_merchant_fabric:[4332,'fabric']}
 };
 const dims=(v,x,y)=>Array.isArray(v)&&v.length===2&&v[0]===x&&v[1]===y;
 return new Set(m[0].actual_stalls.map(s=>s.actual_source_geometry_sha256)).size===2&&m[0].actual_stalls.every(s=>{
  const pin=pins[s.actual_source_geometry_sha256];if(!pin||s.actual_roles?.length!==3||new Set(s.actual_roles.map(r=>r.role)).size!==3)return false;
  return s.actual_roles.every(r=>{
   if(!r.actual_material_bound||!r.actual_exact_original_atlas_identity||JSON.stringify(r.actual_exact_original_atlas_pixels)!=='[[1024,1024],[512,512],[256,256]]'||pin[r.role]?.[0]!==r.actual_triangles||pin[r.role]?.[1]!==r.kind)return false;
   const d=r.actual_detail;
   if(r.kind==='retained')return r.actual_retained_original_material_identity===true;
   if(r.kind==='wood')return dims(d.diffuse_pixels,2048,2048)&&dims(d.normal_pixels,1024,1024)&&dims(d.arm_pixels,1024,1024)&&d.diffuse_source_sha256==='90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413'&&d.normal_source_sha256==='2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99'&&d.arm_source_sha256==='24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095';
   return r.kind==='fabric'&&dims(d.diffuse_pixels,2048,2052)&&dims(d.normal_pixels,1024,1026)&&dims(d.arm_pixels,256,256)&&d.exact_original_pattern_retained===true&&d.diffuse_source_sha256==='7f7ef6ab8144fee8d45e507308a2a135441158b7aeca7e0ccfb34d7bbc58c682'&&d.normal_source_sha256==='90d3f590a8a132c78537c8a44b8288a442a351997d2d14266b1dae3fe61fc661';
  });
 });
}
function marketRect(q,id){const a=W(q)?.actual_current_market_screen_points?.filter(x=>x.id===id&&x.actual_current_completed&&x.actual_footprint_cells===21);if(a?.length!==1)return false;q.actualMarketRect=a[0];return true;}
'''
# Read-only direct native event listener; actual browser tap later. No second IPC
# attempt, no claiming edge freshness from the age sampled before dispatch.
WORKER_JS=r'''async ({ident,preferred,timeoutMs,mode})=>{
 const began=performance.now();return await new Promise(resolve=>{
  let done=false,timer=null,last=null;const counts={};const finish=(candidate,reason)=>{if(done)return;done=true;if(timer!==null)clearTimeout(timer);removeEventListener('valley-crown-r90-four-native-aim',on);resolve({candidate,reason,counts,last,actualWaitMs:performance.now()-began,readOnly:true});};
  const on=ev=>{const p=ev?.detail??window.ValleyCrownR90FourNativeAim,scope=window.ValleyCrownR116NativeScope?.(),time=performance.now(),age=p?time-p.published_browser_ms:null;let reason='no_current_event';
   const canvas=document.getElementById('canvas'),r=canvas?.getBoundingClientRect();
   last=p?{sequence:p.sequence,tick:p.tick,ageMs:age,ready:p.ready,workers:p.workers?.map(w=>({id:w.id,mode:w.mode,stable_ms:w.stable_ms,cargo:w.cargo}))}:null;
   if(p?.schema==='vc-r90-four-native-light-current-aim/1'&&p===window.ValleyCrownR90FourNativeAim&&p.observation_only&&p.private&&!p.public&&p.ready&&p.active&&!p.picked?.length&&scope?.fresh&&scope.active&&scope.session===ident[0]&&scope.model===ident[1]&&scope.lease==='native'&&scope.transition==='native'&&Number.isFinite(age)&&age>=0&&age<=120&&r){
     reason='no_stable_requested_worker';const ws=(p.workers??[]).filter(w=>preferred.includes(w.id)&&w.id===w.actual_native_direct_id&&w.cargo===0&&w.mode!=='build'&&(!mode||mode===w.mode)&&w.stable_ms>=250&&w.actual_tick===p.tick).sort((a,b)=>preferred.indexOf(a.id)-preferred.indexOf(b.id));
     for(const w of ws){const x=r.left+w.point[0]*r.width/p.viewport[0],y=r.top+w.point[1]*r.height/p.viewport[1];if(document.elementFromPoint(x,y)!==canvas){reason='canvas_blocked';continue;}return finish({id:w.id,logical:w.point,point:[x,y],ageMs:age,actualNativeDirectCandidate:true,actualTick:p.tick,sequence:p.sequence,stableMs:w.stable_ms,scope,observedBrowserMs:time},'actual native current worker event');}
   }
   counts[reason]=(counts[reason]??0)+1;
  };
  addEventListener('valley-crown-r90-four-native-aim',on);timer=setTimeout(()=>finish(null,'bounded worker event timeout'),timeoutMs);on(null);
 });
}'''
class Session:
 def __init__(self,page,cdp,result,persist,deadline):
  self.page=page;self.cdp=cdp;self.r=result;self.persist=persist;self.deadline=deadline;self.ident=None;self.current=None;self.used=set()
 def remain(self,cap=90000):
  ms=min(cap,int((self.deadline-time.monotonic())*1000));need(ms>100,'absolute 12min session cap');return ms
 def checkpoint(self,label,**info):
  self.r['checkpoints'].append({'phase':label,'elapsed_ms':(time.monotonic()-self.r['_started'])*1000,**info});self.persist()
 def wait(self,label,predicate,cap=90000,args=None):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  # One strict native/art sample per completed phase, not a separate
  # race-prone page.evaluate after wait readiness. Predicate reads only q.
  ident=value_js(self.ident);arg=value_js(args)
  expr="()=>{"+WITNESS_JS+"\n"+GLUE_JS+";const gate=q=>same(q,"+ident+")&&("+predicate+")(q,"+arg+")===true;return captureOneAtomicCurrentNativeSample("+READ+",gate,{requireArtStamp:true,targetBacking:"+value_js(list(CAPTURE_BACKING))+"});}"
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
   try:self.r['last_failed_passive_input']=self.page.evaluate("()=>({pointer:window.__nativeOnlyTouches??[],all:window.__r116PassiveInput??[],nativeTrace:window.ValleyCrownSpacingReadback?.actual_native_direct_touch_trace??null})")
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
    b=self.tap(label,q,target)
    q2=self.wait(label+'_confirmed',"(q,args)=>q.touches.length>=args.minEvents&&("+after+")(q)",cap=cap,args={'minEvents':b+2})
    self.check_events(label,q2,b);return q2
   b=self.tap(label+'_navigate_'+chosen,q,target)
   q2=self.wait(label+'_navigated_'+chosen,"(q,args)=>q.touches.length>=args&&true",cap=15000,args=b+2)
   self.check_events(label+'_navigate_'+chosen,q2,b)
  raise ValueError('current genuine command not exposed after bounded real navigation '+action)
 def worker(self,label,preferred,mode=None):
  q=self.wait(label+'_clear_context',"(q)=>H(q).selected.length===0&&H(q).facility===-1&&H(q).pending===''",cap=30000)
  witness=self.page.evaluate(WORKER_JS,{'ident':self.ident,'preferred':preferred,'timeoutMs':self.remain(30000),'mode':mode})
  self.r[label+'_worker_event']=witness;self.persist()
  c=witness.get('candidate');need(c is not None and c['actualNativeDirectCandidate'],'no actual current stable worker: '+label)
  b=self.tap(label,q,c)
  q2=self.wait(label+'_selected',"(q,args)=>q.touches.length>=args.events&&H(q).selected.length===1&&H(q).selected[0]===args.id&&H(q).facility===-1",cap=25000,args={'events':b+2,'id':c['id']})
  ev=self.check_events(label,q2,b)
  trace=q2['title'].get('actual_native_direct_touch_trace',[])
  pairs=[x for x in trace if x.get('own_direct_candidate',{}).get('actor')==c['id'] or x.get('owned_intent_after')==c['id'] or c['id'] in x.get('picked_after',[])]
  need(any(x.get('down') is True and x.get('own_direct_candidate',{}).get('actor')==c['id'] for x in pairs) and any(x.get('down') is False and c['id'] in x.get('picked_after',[]) for x in pairs),'actual native direct worker down/up classifier and picked actor '+label)
  self.r[label+'_actual_native_trace']=pairs;self.persist()
  return c['id'],q2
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
 need(s['schema']=='vc-r116-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'],'exact private R116 native route')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'actual closed stage file tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact actual stage file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256'] and m['native_only_private'],'exact native stage manifest')
 a.out.mkdir(exist_ok=False)
 started=time.monotonic();deadline=started+RUN_CAP_SECONDS
 result={'schema':'vc-r116-actual-ordinary-paid-market-web-proof/1','actual_browser_run':True,'private':True,'public':False,'deployment':False,'phone_verified':False,'market_hd_quality_ready':False,'optional_worker_clothing_qualified':False,'explicit_requested_backing':list(CAPTURE_BACKING),'actual_market_raster':False,'actual_ordinary_market_paid':False,'actual_ordinary_market_completed':False,'native_opening_pass':False,'full_product_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':a.stage_sha,'pack_sha256':s['pack_sha256'],'failure':None,'blocked_phase':None,'run_cap_seconds':RUN_CAP_SECONDS,'_started':started}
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
   page.wait_for_function("()=>{const r=window.ValleyCrownR116NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=run.remain(100000),polling=500)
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
   # Actual direct current worker; one trusted tap, exact native selection.
   worker,q=run.worker('barracks_worker',[1,2,6])
   result['actual_barracks_worker']=worker
   run.command('arm_barracks','barracks',"(q)=>H(q).pending==='barracks'",category='build')
   sid,q=run.placement('pay_barracks','barracks',worker,[67,8],[0,70,0])
   result['actual_barracks_paid']=True;result['barracks_site']=sid;persist()
   q=run.wait('barracks_complete_and_age2_affordable',"(q,args)=>activeSite(q,args,'barracks',true)&&H(q).age===1&&balance(q,[80,60,30])",cap=240000,args=sid)
   result['actual_barracks_complete']=True;persist()
   # Existing native keep body, not a synthetic select call.
   if hud(q)['selected'] or hud(q)['facility']!=-1:
    q=run.wait('keep_current_query_target',"(q)=>groundTarget(q,W(q)?.actual_keep_select_point)",cap=20000)
    b=run.tap('select_keep',q,q['actualActionTarget'])
    q=run.wait('keep_context_selected',"(q,args)=>q.touches.length>=args&&H(q).selected.length===0&&H(q).facility===-1&&H(q).pending===''&&H(q).status==='已選主城。'",cap=25000,args=b+2)
    run.check_events('select_keep',q,b)
   q=run.command('pay_age2','grand_age',"(q)=>paid(q,'grand_age',[80,60,30])",category='economy')
   result['actual_age2_payment']=q['actualPaidCallback'];result['actual_age2_paid']=True;persist()
   q=run.wait('actual_age2_complete_and_market_affordable',"(q)=>H(q).age===2&&balance(q,[0,90,25])&&H(q).selected.length===0&&H(q).facility===-1&&H(q).pending===''",cap=240000)
   result['actual_age2_complete']=True;persist()
   # Original paid builder now idle, actual native current observation only.
   market_worker,q=run.worker('market_worker',[worker],mode='idle')
   need(market_worker==worker,'same real paid builder now idle')
   run.command('arm_market','grand_market_build',"(q)=>H(q).pending==='market'",category='economy')
   market_id,q=run.placement('pay_market','market',market_worker,[62,9],[0,90,25])
   need(len(q['actualPaidCallback']['paid_site']['footprint'])==21,'actual paid market 21 native cells')
   result['actual_ordinary_market_paid']=True;result['market_id']=market_id;persist()
   q=run.wait('actual_market_completed',"(q,args)=>activeSite(q,args,'market',true)",cap=240000,args=market_id)
   result['actual_ordinary_market_completed']=True;persist()
   q=run.wait('actual_authored_market_bound',"(q,args)=>marketArt(q,args)&&marketRect(q,args)",cap=60000,args=market_id)
   result['actual_authored_market_before_framing']=q['title']['native_market_semantic_hd'];rect=q['actualMarketRect'];persist()
   if not rect['actual_canvas_contains'] or rect['actual_hud_overlap']:
    x,y,w,h=rect['actual_visual_rect'];q=run.pan('market_actual_framing_pan',q,[x+w/2,y+h/2])
   q=run.wait('market_actual_visible_render_ready',"(q,args)=>marketArt(q,args)&&marketRect(q,args)&&q.actualMarketRect.actual_canvas_contains&&!q.actualMarketRect.actual_hud_overlap",cap=45000,args=market_id)
   need(not result['source_errors'] and not result['page_errors'],'actual current source/script/render errors absent before raster')
   result['pre_capture_q']=q;result['cdp_capture_attempted']=True;persist()
   img=a.out/'actual-r116-paid-authored-market-960x540.png';start_ns=time.monotonic_ns();run.remain()
   capture=cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})
   end_ns=time.monotonic_ns();raw=base64.b64decode(capture['data'],validate=True);need(raw.startswith(b'\x89PNG\r\n\x1a\n'),'actual CDP compositor PNG')
   img.write_bytes(raw)
   with Image.open(img) as im:need(im.format=='PNG' and im.size==CAPTURE_BACKING,'actual 960 native compositor image');im.verify()
   result['actual_market_raster']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'raster':list(CAPTURE_BACKING),'actual_browser_pixels':True,'qualified':False,'capture_method':'CDP Page.captureScreenshot fromSurface true','capture_duration_ms':(end_ns-start_ns)/1e6,'market_art_hd_quality_ready':False};persist()
   after=run.wait('market_post_capture_current_witness',"(q,args)=>marketArt(q,args)&&marketRect(q,args)&&q.actualMarketRect.actual_canvas_contains&&!q.actualMarketRect.actual_hud_overlap",cap=35000,args=market_id)
   result['post_capture_q']=after;persist()
   need(identity(q)==identity(after)==run.ident and q['readback']['native']['view']==after['readback']['native']['view'] and q['nativeCanvas']==after['nativeCanvas'] and not result['source_errors'] and not result['page_errors'],'same current native model and camera before/after actual market capture')
   result['screenshot']['qualified']=True
   result['screenshot']['actual_tick_bracket']=[tick(q),tick(after)]
   result['screenshot']['exact_image_tick_not_observed']=True
   result['screenshot']['scope']='real ordinary paid market current source render; actual genuine 2K structural wood and 2K fabric weave, original 1K fabric pattern and retained props, no phone/public proof'
   box=q['actualMarketRect']['actual_visual_rect'];x,y,w,h=box
   crop=(max(0,math.floor(x-8)),max(0,math.floor(y-8)),min(CAPTURE_BACKING[0],math.ceil(x+w+8)),min(CAPTURE_BACKING[1],math.ceil(y+h+8)))
   need(crop[2]>crop[0] and crop[3]>crop[1],'actual current rendered geometry crop')
   dis=a.out/'actual-r116-paid-market-detail-native-crop.png'
   with Image.open(img) as im:im.crop(crop).save(dis)
   result['actual_market_crop']={'path':dis.name,'sha256':sha(dis),'actual_geometry_projected_rect':box,'crop_box':list(crop),'no_resize_or_enhancement':True,'prior_matching_paid_web_market_image_available':False}
   result['actual_market_material_rows']=after['title']['native_market_semantic_hd']['actual_markets'];persist()
   ctx.close()
 except Exception as exc:
  result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-started
 result['pass']=bool(result['actual_ordinary_market_paid'] and result['actual_ordinary_market_completed'] and result['actual_market_raster'] and result.get('screenshot',{}).get('qualified') and not result['failure'] and not result['source_errors'] and not result['page_errors'] and result.get('actual_pack_transfer'))
 result['full_product_pass']=False;result.pop('_started',None);persist()
 print(json.dumps({k:result[k] for k in ['pass','actual_ordinary_market_paid','actual_ordinary_market_completed','actual_market_raster','actual_elapsed_seconds','blocked_phase','failure']},indent=2))
 return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
