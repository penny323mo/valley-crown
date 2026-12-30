import {isActualLeaseProof} from './r65-frame-attest.mjs';
// R65 R61 wire real native authority. Decoder accepts actual R61 envelope directly; no R53 wire coercion.
// Not the R180 old bridge, not the R52 native-only pack, no fake lineage.
export const HOST='ValleyCrownR83StartupLeaseBridge';
export const WIRE='vc-r83-four-watchdog-pulse-transition/1';
export const BASE='vc-r51-spacing-four/1';
export const MODEL='vc-r50-timber-reserved-contacts/1';
export const GEOMETRY='v15_civic_crossroads_4p_geometry_v1';
export const LEASE='vc-r61-native-3d-lease/1';
export const STARTUP='vc-r83-pulse-ack-frozen-visible-scene/1';
export const NATIVE_READBACK_ONLY='vc-r120-native-only-passive-observer/1';
const OLD_R52='dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00';
// Deliberately empty until independently exported and proved R53 new native
// route, exact browser bytes and reviewed R48 source closure are all pinned.
export const QUALIFIED_PACK_SHA256='953265a92cf2b2102150fe7881de06757d7dfba755b38b6f57d1d9738f6ea560';
export const QUALIFIED_ROUTE_PROOF_SHA256='48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775';
export const QUALIFIED_RENDER_SOURCE_SHA256='7f5f2739676d0c7df11d38fc8fb1d86f535cd3c961849f99c229aec9959a2af2';
const SHA=/^[0-9a-f]{64}$/;
const I=Number.isSafeInteger, F=Number.isFinite;
const obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const v=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(F);
const cell=x=>v(x,2)&&x.every(I)&&Math.max(...x.map(Math.abs))<128;
const at=([x,y])=>(y+128)*257+x+128;
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const fail=x=>{throw Error('R65 native source HOLD: '+x);};
const ck=(ok,what)=>{if(!ok)fail(what);};
const exact=(q,fields)=>obj(q)&&Object.keys(q).length===fields.length&&fields.every(k=>Object.hasOwn(q,k));
const array=(x,what)=>{ck(Array.isArray(x),what);return x;};
const decode=(x,size)=>{
 ck(typeof x==='string'&&x.length===4*Math.ceil(size/3),'base64 size');
 const decoded=atob(x);ck(decoded.length===size,'actual byte count');
 const bytes=new Uint8Array(size);for(let i=0;i<size;i++)bytes[i]=decoded.charCodeAt(i);
 return bytes;
};
function leaseFrame(s){
 const p=s.presentation_lease,o=p?.offer;
 return p?.schema===LEASE&&['native','armed','active'].includes(p.state)&&typeof p.reason==='string'&&
 typeof p.lease_id==='string'&&I(p.lease_session)&&typeof p.lease_model_instance==='string'&&I(p.ack_frame_sequence)&&I(p.remaining_ms)&&p.remaining_ms>=0&&p.remaining_ms<=2200&&
 typeof p.actual_viewport_disable_3d==='boolean'&&typeof p.native_changed_3d==='boolean'&&p.native_canvas_retained===true&&p.native_simulation_mutation===false&&p.gpu_evidence==='same_page_host_attestation_not_native_pixel_verification'&&
 o?.session===s.session&&o.sequence===s.sequence&&o.tick===s.tick&&typeof o.model_instance==='string'&&/^-?[0-9]+$/.test(o.model_instance)&&I(o.issued_ms)&&SHA.test(o.token)&&
 (p.state==='native'?!p.native_changed_3d&&p.lease_id===''&&p.remaining_ms===0:p.lease_session===s.session&&p.lease_model_instance===o.model_instance&&SHA.test(p.lease_id)&&p.ack_frame_sequence>0&&p.ack_frame_sequence<s.sequence&&p.remaining_ms>0&&(p.state==='active'?p.actual_viewport_disable_3d&&p.native_changed_3d:!p.actual_viewport_disable_3d&&!p.native_changed_3d));
}
function startupFrame(s){
 const t=s.startup_transition,o=s.presentation_lease?.offer;
 if(t?.schema!==STARTUP||typeof t.reason!=='string'||!['native','preparing'].includes(t.state)||!I(t.remaining_ms)||t.remaining_ms<0||t.remaining_ms>16000||
    typeof t.actual_native_process_disabled!=='boolean'||typeof t.native_changed_process!=='boolean'||typeof t.native_3d_enabled!=='boolean'||t.native_canvas_retained!==true||typeof t.actual_match_paused!=='boolean'||typeof t.native_simulation_ticks_frozen!=='boolean'||!I(t.actual_watchdog_pulses)||t.actual_watchdog_pulses<0||typeof t.actual_watchdog_process_live!=='boolean'||!I(t.actual_watchdog_last_pulse_ms)||typeof t.actual_watchdog_always_mode!=='boolean'||typeof t.actual_watchdog_outside_frozen_subtree!=='boolean')return false;
 if(t.state==='native')return !t.native_changed_process&&!t.native_simulation_ticks_frozen&&t.nonce===''&&t.digest===''&&t.remaining_ms===0;
 return t.actual_watchdog_process_live&&t.actual_watchdog_last_pulse_ms>=0&&t.actual_watchdog_always_mode&&t.actual_watchdog_outside_frozen_subtree&&t.actual_native_process_disabled&&t.native_changed_process&&t.native_3d_enabled&&t.native_simulation_ticks_frozen&&!t.actual_match_paused&&!s.input_allowed&&
   t.frozen_session===s.session&&t.frozen_model_instance===o.model_instance&&I(t.frozen_sequence)&&t.frozen_sequence>0&&t.frozen_sequence<=s.sequence&&t.frozen_tick===s.tick&&SHA.test(t.nonce)&&SHA.test(t.digest)&&t.remaining_ms>0;
}
const admittedFrames=new WeakSet(), admittedHosts=new WeakSet();
function scope(s){
 const a=s?.spacing_authority,r=s?.r53_render_authority,t=s?.terrain;
 return s?.schema===WIRE&&s.active===true&&s.lineage===51&&s.seat===0&&I(s.session)&&s.session>0&&I(s.sequence)&&s.sequence>0&&I(s.tick)&&s.tick>=0&&
 a?.profile===BASE&&a.model===MODEL&&a.native_model_identity==='v17_civic_crossroads_timber_model_4p_v1'&&a.geometry===GEOMETRY&&a.count===4&&a.coordinate_space==='square_xy'&&Array.isArray(a.cell_basis_world_xz)&&a.cell_basis_world_xz.length===2&&a.cell_basis_world_xz.every((q,i)=>v(q,2)&&q.every((x,j)=>Math.abs(x-(i===j?.85:0))<1e-6))&&a.native_direct_scene===true&&a.native_canvas_required===true&&a.host_native_draw_lease===false&&a.save_mode==='fresh_only_codec_unqualified'&&
 r?.schema==='vc-r53-current-spacing-art/1'&&r.base_scope===BASE&&r.model===MODEL&&r.geometry===GEOMETRY&&r.source_view_script==='res://frontier_r51_spacing_view.gd'&&r.native_canvas_required===true&&r.native_draw_lease===false&&r.native_simulation_mutation===false&&r.public===false&&
 leaseFrame(s)&&startupFrame(s)&&t?.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6;
}
export function isAdmittedSpacingFrame(s){return admittedFrames.has(s)&&scope(s);}
export function isSpacingRendererHostAdmitted(target){return !!target&&admittedHosts.has(target[HOST]);}
function artTerrain(p,current){
 const r=p.r53_render_authority,t=p.terrain_art_current;
 ck(t?.schema==='vc-current-terrain-art/1'&&typeof t.eligible==='boolean'&&r.actual_terrain_eligible===t.eligible,'terrain source status');
 if(!t.eligible){ck(typeof t.reason==='string','terrain HOLD reason');return false;}
 ck(t.source_shader_sha==='f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b'&&Math.abs(t.cell_m-.85)<1e-6&&t.gate_downsample_2x2_within_current_cell===true&&v(t.origin,2)&&t.origin.every(I)&&v(t.size,2)&&t.size.every(i=>I(i)&&i>0&&i<=112),'exact native terrain source');
 const [sx,sy]=t.size,[ox,oy]=t.origin,n=sx*sy;
 ck(n*80<=1000000&&ox>=-128&&oy>=-128&&ox+sx-1<=128&&oy+sy-1<=128,'native crop extent');
 const design=decode(t.design_b64,n*4),authority=decode(t.authority_b64,n*4),road=decode(t.road_b64,n*36),court=decode(t.court_b64,n*36);
 let currentCount=0,reserved=0,paid=0,gate=0;
 for(let y=0;y<sy;y++)for(let x=0;x<sx;x++){
  const c=[ox+x,oy+y],i=(y*sx+x)*4,seen=cell(c)&&current[at(c)]>0;
  ck(authority[i]===(seen?255:0),'current-only native crop authority');
  for(let k=1;k<4;k++)ck(authority[i+k]===0||seen&&authority[i+k]===255,'current-only feature mask');
  if(seen){currentCount++;reserved+=+(authority[i+1]===255);paid+=+(authority[i+2]===255);gate+=+(authority[i+3]===255);}
  else ck(design.subarray(i,i+4).every(b=>b===0),'no hidden design');
  for(let dy=0;dy<3;dy++)for(let dx=0;dx<3;dx++){
   const j=((y*3+dy)*sx*3+x*3+dx)*4;
   if(!seen||authority[i+1]===0)ck(road.subarray(j,j+4).every(b=>b===0),'no hidden/reserved-off road sample');
   if(!seen||authority[i+2]===0)ck(court[j]===0&&court[j+1]===0,'no hidden/nonpaid court');
   if(!seen||authority[i+3]===0)ck(court[j+2]===0&&court[j+3]===0,'no hidden/non-gate court');
  }
 }
 ck(currentCount===t.current_count&&currentCount>0&&reserved===t.reserved_count&&paid===t.paid_count&&gate===t.gate_count,'native crop counts');
 return true;
}
function artStocks(p,visible){
 const used=new Set(),ids=new Set();
 for(const [name,schema,kinds] of [
  ['stock_art_current','vc-r188-current-stock-art/1',[1]],
  ['nonwood_stock_art_current','vc-r210-current-nonwood-stock-art/1',[0,2]]
 ]){
  const a=p[name];ck(a?.schema===schema,'stock actual authority schema');
  for(const r of array(a.rows,'stock rows')){
   const s=p.stocks.find(q=>q.id===r.id);
   ck(exact(r,['id','kind','left','owner','cell','world','cells'])&&s&&kinds.includes(r.kind)&&!ids.has(r.id)&&r.kind===s.kind&&r.left===s.left&&r.left>0&&r.owner===s.owner&&eq(r.cell,s.cell)&&eq(r.world,s.world),'actual visible stock identity');
   ids.add(r.id);ck(Array.isArray(r.cells)&&r.cells.length>0&&r.cells.length<=(r.kind===1?256:25)&&r.cells.some(c=>eq(c,r.cell)),'native mask');
   for(const c of r.cells){const k=c.join(',');ck(visible(c)&&!used.has(k),'current unique stock mask');used.add(k);}
  }
 }
}
function artSettlement(p,visible,current){
 const a=p.settlement_authority;
 ck(a?.schema==='vc-r183-settlement-authority/1'&&typeof a.eligible==='boolean','settlement exact source');
 if(!a.eligible)return;
 ck(a.no_new_model_geometry===true&&a.no_paid_workcourt_exported_yet===true,'native settlement source authority');
 const roads=decode(a.road_current_b64,257*257);
 for(let i=0;i<roads.length;i++)ck(roads[i]===0||roads[i]===1&&current[i]>0,'no hidden settlement roads');
 const ids=new Set();
 for(const r of array(a.rows,'settlement rows')){
  const keep=r.kind==='town_center',s=(keep?p.keeps:p.sites).find(q=>q.id===r.id);
  ck(s&&r.key===(keep?'keep:':'site:')+r.id&&!ids.has(r.key)&&r.team===0&&s.team===0&&r.complete===true&&(keep?s.alive:s.done&&s.kind===r.kind)&&eq(s.cell,r.cell)&&eq(s.world,r.pose?.world)&&F(r.pose?.yaw)&&Array.isArray(r.cells)&&r.cells.length>0&&r.cells.every(visible)&&new Set(r.cells.map(c=>c.join(','))).size===r.cells.length,'exact current settlement row');
  if(!keep)ck(r.cells.length===s.footprint.length&&r.cells.every(c=>s.footprint.some(q=>eq(q,c))),'actual full paid footprint');
  ids.add(r.key);
 }
}
// Pure decoder used for source checks; it cannot mark a frame admitted.
export function decodeSpacingFrame(p,{nativeReadbackOnly=false}={}){
 try{
  ck(p?.schema===WIRE&&I(p.session)&&I(p.sequence)&&p.sequence>=0&&typeof p.active==='boolean','wire');
  if(!p.active){ck(p.session===0&&exact(p,['schema','session','sequence','active']),'inactive');return {ok:true,frame:p,artReady:false};}
  ck(scope(p),'R50/R51 geometry and profile');
  ck(typeof p.paused==='boolean'&&typeof p.input_allowed==='boolean'&&I(p.winner),'actual native lifecycle');
  const a=p.view,t=p.terrain,h=p.hud;
  ck(v(a?.logical_rect,4)&&a.logical_rect[2]>0&&a.logical_rect[3]>0&&v(a.position,3)&&v(a.focus,3)&&Array.isArray(a.basis)&&a.basis.length===3&&a.basis.every(x=>v(x,3))&&F(a.orthographic_size)&&a.orthographic_size>0&&[0,1].includes(a.keep_aspect)&&F(a.near)&&F(a.far)&&a.far>a.near,'native camera');
  const n=257*257,current=decode(t.current_b64,n),explored=decode(t.explored_b64,n),known=decode(t.known_terrain_b64,n);
  for(let i=0;i<n;i++){
   const c=[i%257-128,Math.floor(i/257)-128],inside=cell(c);
   ck(inside?([0,1,2,3].includes(known[i])&&(!current[i]||!!explored[i])&&(explored[i]?[1,2,3].includes(known[i]):known[i]===0)):(known[i]===255&&!current[i]),'no hidden terrain');
  }
  const visible=c=>cell(c)&&current[at(c)]>0&&explored[at(c)]>0&&[1,2,3].includes(known[at(c)]);
  for(const name of ['actors','sites','keeps','stocks','flags']){
   const ids=new Set();
   for(const r of array(p[name],name)){
    ck(obj(r)&&I(r.id)&&r.id>=0&&!ids.has(r.id)&&visible(r.cell)&&v(r.world,3)&&!['path','goal','bank','traffic_states'].some(k=>k in r),'visible actual row '+name);ids.add(r.id);
    if(name==='actors') ck(v(r.cell_world,3)&&Math.abs(r.cell_world[0]-r.cell[0]*.85)<1e-4&&Math.abs(r.cell_world[2]-r.cell[1]*.85)<1e-4&&Math.abs(r.cell_world[1])<1e-5&&I(r.seat)&&r.seat>=0&&r.seat<4,'native actor cell vs posed world');
    if(name==='sites')ck(Array.isArray(r.footprint)&&r.footprint.length>0&&r.footprint.every(visible),'full paid site');
   }
  }
  ck(obj(h)&&Array.isArray(h.bank)&&h.bank.length===3&&h.bank.every(x=>I(x)&&x>=0)&&Array.isArray(h.selected)&&h.selected.every(id=>p.actors.some(x=>x.id===id&&x.seat===0&&x.selected===true))&&I(h.facility)&&(h.facility===-1||p.sites.some(x=>x.id===h.facility&&x.owner===0)),'native HUD ownership');
  for(const name of ['commands','lifecycle_commands']){
   const list=array(h[name],name);
   ck(new Set(list.map(x=>x.token)).size===list.length&&list.every(x=>typeof x.token==='string'&&x.token.startsWith(name==='commands'?'button:':'lifecycle:')&&typeof x.action==='string'&&typeof x.label==='string'&&v(x.rect,4)),'actual command tokens');
  }
  ck(typeof h.lifecycle_state==='string'&&Array.isArray(h.world_input_exclusions)&&h.world_input_exclusions.every(q=>v(q,4)&&q[2]>0&&q[3]>0)&&!h.lifecycle_commands.some(x=>['request_save','confirm_save','cancel_save','resume_external_renderer'].includes(x.action)),'native current exclusions/no legacy save');
  ck(!['native_draw_budget','native_viewport_recovery','traffic_states','six_authority','own_logistics_current','native_ridge_art_current','outpost_stock_presentation','ash_settlement_authority'].some(k=>k in p),'no old protocol data');
  // A deliberately reduced packet is valid ONLY on the agreed passive
  // observer. Existing full-renderer host never admits this packet.
  if(nativeReadbackOnly){
   const a=p.r53_render_authority,t=p.terrain_art_current,b=p.settlement_authority;
   ck(a.native_readback_only===NATIVE_READBACK_ONLY&&typeof a.actual_native_landscape_refreshed==='boolean'&&a.actual_terrain_eligible===false&&exact(t,['schema','eligible','reason'])&&t.schema==='vc-current-terrain-art/1'&&t.eligible===false&&t.reason==='explicit_native_only_observer_no_optional_renderer_crop'&&exact(b,['schema','eligible'])&&b.schema==='vc-r183-settlement-authority/1'&&b.eligible===false&&p.presentation_lease.state==='native'&&!p.presentation_lease.actual_viewport_disable_3d&&p.startup_transition.state==='native'&&!p.startup_transition.actual_native_process_disabled&&p.startup_transition.native_3d_enabled,'explicit passive native-only readback');
  }else ck(!Object.hasOwn(p.r53_render_authority,'native_readback_only'),'full renderer requires full source contract');
  const art=artTerrain(p,current);artStocks(p,visible);artSettlement(p,visible,current);
  return {ok:true,frame:{...p,terrain:{...t,current,explored,known}},artReady:art&&p.settlement_authority.eligible};
 }catch(e){return {ok:false,error:String(e)};}
}
const OLD_R56='aaf880380c856951fc78150184e67dfcc63f319d41bc94aad11c853d5de96c41';
const cfgQualified=()=>[QUALIFIED_PACK_SHA256,QUALIFIED_ROUTE_PROOF_SHA256,QUALIFIED_RENDER_SOURCE_SHA256].every(h=>SHA.test(h))&&![OLD_R52,OLD_R56,'782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250'].includes(QUALIFIED_PACK_SHA256);
export function installSpacingThreeHost(target,receipt,{onSnapshot=()=>{},onReply=()=>{},onHold=()=>{},nativeReadbackOnly=false}={}){
 if(!cfgQualified()||receipt?.actualSha256!==QUALIFIED_PACK_SHA256||receipt?.routeProofSha256!==QUALIFIED_ROUTE_PROOF_SHA256||receipt?.renderSourceSha256!==QUALIFIED_RENDER_SOURCE_SHA256)return {ok:false,reason:'exact new R61 exported pack/route/source pins not filled'};
 if(!target||[HOST,'ValleyCrownR77StartupLeaseBridge','ValleyCrownR69StartupLeaseBridge','ValleyCrownR61PresentationBridge','ValleyCrownSpacingThreeBridge','ValleyCrownRenderBridge','ValleyCrownSpacingRenderBridge'].some(k=>target[k]))return {ok:false,reason:'single exact R61 native host required'};
 let cb=null,latest=null,lastSession=0,lastSeq=-1,serial=0,inactive=true,lastPacketWall=-Infinity,acceptedFreezeNonce='';const pending=new Map();
 const failPending=why=>{for(const p of pending.values())p.reject?.(Error(why));pending.clear();};
 function reset(){failPending('native detached');latest=null;lastSession=0;lastSeq=-1;serial=0;inactive=true;lastPacketWall=-Infinity;acceptedFreezeNonce='';}
 function hold(reason){latest=null;failPending(reason);queueMicrotask(()=>onHold(reason));return false;}
 const host={enabled:true,protocol:WIRE,profile:BASE,model:MODEL,geometry:GEOMETRY,nativeCanvasRequired:true,presentationLease:LEASE,startupTransition:STARTUP,
  attach(next){if(typeof next!=='function')return hold('missing native callback');cb=next;reset();},
  detach(){cb=null;reset();queueMicrotask(()=>onSnapshot(null));},
  receive(raw){
   if(typeof raw!=='string'||raw.length>2*1024*1024)return hold('wire bytes');
   let packet;try{packet=JSON.parse(raw);}catch{return hold('JSON');}
   if(packet?.schema!==WIRE)return hold('native R61 wire identity');
   const d=decodeSpacingFrame(packet.snapshot,{nativeReadbackOnly});if(!d.ok)return hold(d.error);
   const f=d.frame;
   if(!f.active){latest=f;inactive=true;failPending('native battle inactive');queueMicrotask(()=>onSnapshot(f));return true;}
   if(f.session<lastSession||f.session===lastSession&&(inactive||f.sequence<=lastSeq))return false;
   if(f.session!==lastSession){failPending('native session changed');serial=0;lastSession=f.session;}
   // An asynchronously frozen ACK is valid only for the exact outstanding
   // trusted intent, by its real subsequent native process pulse. Late,
   // hidden or abandoned acknowledgments return false to native, triggering
   // actual native state restoration immediately, not fake CSS fallback.
   const t=f.startup_transition,p=pending.get(packet.request_id);
   if(t?.state==='preparing'){
    if(!acceptedFreezeNonce){
     const a=packet.startup_watchdog_ack;
     if(document.hidden||p?.request.type!=='startup_prepare'||performance.now()-p.sentAt>3500||packet.accepted!==true||packet.session!==p.request.session||f.session!==p.request.session||f.presentation_lease.offer.model_instance!==p.request.model_instance||a?.actual_process_callback!==true||!I(a.request_pulse)||!I(a.accepted_pulse)||a.accepted_pulse<=a.request_pulse||a.accepted_pulse!==t.actual_watchdog_pulses||a.clock_monotonic_ms!==t.actual_watchdog_last_pulse_ms||packet.startup_eligibility?.watchdog_post_intent_native_process_pulse!==true)return hold('R83 late/hidden/unbound actual freeze ACK');
     acceptedFreezeNonce=t.nonce;
    }else if(document.hidden||acceptedFreezeNonce!==t.nonce)return hold('R83 actual frozen heartbeat no longer bound');
   }else acceptedFreezeNonce='';
   inactive=false;lastSeq=f.sequence;latest=f;lastPacketWall=performance.now();if(d.artReady&&!nativeReadbackOnly)admittedFrames.add(f);
   queueMicrotask(()=>onSnapshot(f));
   if(I(packet.request_id)&&packet.request_id>0&&pending.has(packet.request_id)){
    const p=pending.get(packet.request_id);pending.delete(packet.request_id);
    if(packet.session!==p.request.session||f.session!==p.request.session||typeof packet.accepted!=='boolean'||typeof packet.reason!=='string'){p.reject?.(Error('native reply identity'));return hold('native reply identity');}
    const response={...packet,snapshot:f};queueMicrotask(()=>{p.resolve?.(response);onReply(response);});
   }
   return true;
  }
 };
 Object.defineProperty(host,"nativeReadbackOnly",{value:nativeReadbackOnly?NATIVE_READBACK_ONLY:null,writable:false,configurable:false});
 function sendRequest(q,wait=false){
  if(nativeReadbackOnly)throw Error("passive native-only observer cannot dispatch");
  if(!cb||pending.size>=16)throw Error('actual native callback unavailable');
  q={...q,schema:WIRE,request_id:++serial};
  if(!wait){pending.set(q.request_id,{request:q});try{cb(JSON.stringify(q));}catch(e){pending.delete(q.request_id);throw e;}return q.request_id;}
  return new Promise((resolve,reject)=>{
   const timer=setTimeout(()=>{pending.delete(q.request_id);reject(Error('R61 native reply timeout'));},q.type==='startup_prepare'?3500:1100);
   pending.set(q.request_id,{request:q,sentAt:performance.now(),resolve:p=>{clearTimeout(timer);resolve(p)},reject:e=>{clearTimeout(timer);reject(e)}});
   try{cb(JSON.stringify(q));}catch(e){clearTimeout(timer);pending.delete(q.request_id);reject(e);}
  });
 }
 function command(type,fields){
  const s=latest;
  if(s?.startup_transition?.state!=='native'||!isAdmittedSpacingFrame(s)||performance.now()-lastPacketWall>1500||!s.active||type!=='lifecycle'&&!s.input_allowed)throw Error('未取得當前原生指令');
  const fieldShape={world_tap_px:['at'],world_box_px:['a','b'],camera:['pan','zoom'],command:['token'],lifecycle:['token']}[type];
  if(!fieldShape||!exact(fields,fieldShape))throw Error('invalid native command');
  const point=x=>v(x,2)&&x[0]>=0&&x[1]>=0&&x[0]<=s.view.logical_rect[0]+s.view.logical_rect[2]&&x[1]<=s.view.logical_rect[1]+s.view.logical_rect[3];
  if(type==='world_tap_px'&&!point(fields.at)||type==='world_box_px'&&(!point(fields.a)||!point(fields.b))||type==='camera'&&(!v(fields.pan,2)||!F(fields.zoom)))throw Error('actual logical command points');
  if(type==='command'&&!s.hud.commands.some(x=>x.token===fields.token)||type==='lifecycle'&&!s.hud.lifecycle_commands.some(x=>x.token===fields.token))throw Error('原生指令已變更');
  return sendRequest({session:s.session,sequence:s.sequence,type,...fields});
 }
 function lease(type,frame,id='',proof=null,overlay=null){
  if(!frame?.active||!frame.presentation_lease?.offer||frame.session!==latest?.session||frame.presentation_lease.offer.model_instance!==latest?.presentation_lease?.offer.model_instance)throw Error('R61 lease scope changed');
  const o=frame.presentation_lease.offer;
  const q={type,session:frame.session,model_instance:o.model_instance,lease_id:id};
  if(type!=='lease_release'){
   if(!isAdmittedSpacingFrame(frame)||!isActualLeaseProof(proof,frame)||performance.now()-lastPacketWall>1350||latest.sequence-frame.sequence>2||document.hidden)throw Error('R61 actual fresh frame evidence not available');
   Object.assign(q,{sequence:o.sequence,tick:o.tick,token:o.token,frame:proof});
  }
  if(type==='lease_activate'){
   const r=overlay?.getBoundingClientRect(),cs=overlay&&getComputedStyle(overlay);
   if(!overlay?.isConnected||!r?.width||!r?.height||cs?.opacity!=='1'||cs?.visibility!=='visible'||cs?.display==='none')throw Error('R61 actual overlay not visible');
   q.overlay_visible=true;
  }
  return sendRequest(q,true);
 }
 // User opt-in is recorded once from real trusted entry click, not from
 // later arbitrary script. No world command during frozen state.
 const optIns=new WeakMap();
 function userOptIn(event){
  if(!event?.isTrusted||event.type!=='click'||document.hidden||!isAdmittedSpacingFrame(latest)||!latest.input_allowed)throw Error('R83 explicit user click required');
  const key=Object.freeze({});optIns.set(key,{session:latest.session,model:latest.presentation_lease.offer.model_instance,at:performance.now()});return key;
 }
 function startupPrepare(frame,key){
  const opt=optIns.get(key);optIns.delete(key);
  if(!opt||performance.now()-opt.at>180000||!isAdmittedSpacingFrame(frame)||frame!==latest||!frame.input_allowed||document.hidden||performance.now()-lastPacketWall>1350||frame.session!==opt.session||frame.presentation_lease.offer.model_instance!==opt.model)throw Error('R83 actual current opt-in scope unavailable');
  const o=frame.presentation_lease.offer;
  // Transition-only intent, never a stale frame proof or gameplay command.
  return sendRequest({type:'startup_prepare',session:o.session,model_instance:o.model_instance,explicit_user_opt_in:true},true);
 }
 function startupCommit(frozen,proof,overlay){
  const t=frozen?.startup_transition,l=latest?.startup_transition;
  const rect=overlay?.getBoundingClientRect(),cs=overlay&&getComputedStyle(overlay);
  if(!isAdmittedSpacingFrame(frozen)||!isActualLeaseProof(proof,frozen)||t?.state!=='preparing'||frozen.sequence!==t.frozen_sequence||l?.state!=='preparing'||t.nonce!==l.nonce||t.digest!==l.digest||t.frozen_tick!==latest.tick||t.frozen_session!==latest.session||t.frozen_model_instance!==latest.presentation_lease.offer.model_instance||performance.now()-lastPacketWall>1500||document.hidden)throw Error('R83 frozen authority or actual current heartbeat mismatch');
  if(!overlay?.isConnected||!rect?.width||!rect?.height||cs?.opacity!=='1'||cs?.visibility!=='visible'||cs?.display==='none')throw Error('R83 actual overlay not visible');
  return sendRequest({type:'startup_commit',session:t.frozen_session,model_instance:t.frozen_model_instance,nonce:t.nonce,digest:t.digest,sequence:t.frozen_sequence,tick:t.frozen_tick,frame:proof,overlay_visible:true},true);
 }
 function abandonStartupIntent(){
  // If native receives a later pulse ACK after abandonment, receive() above
  // denies the actual frozen ACK and native restores itself.
  for(const [id,p] of pending.entries())if(p.request.type==='startup_prepare'){pending.delete(id);p.reject?.(Error('R83 explicit startup intent abandoned'));}
 }
 function startupCancel(){
  const t=latest?.startup_transition;
  if(t?.state!=='preparing')throw Error('R83 no actual startup transition');
  return sendRequest({type:'startup_cancel',session:t.frozen_session,model_instance:t.frozen_model_instance,nonce:t.nonce},true);
 }
 const client={userOptIn,startupPrepare,startupCommit,startupCancel,abandonStartupIntent,get snapshot(){return latest;},get receivedAt(){return lastPacketWall;},isFresh(maxMs=1500){return !!latest&&performance.now()-lastPacketWall<=maxMs;},worldTap:at=>command('world_tap_px',{at}),worldBox:(a,b)=>command('world_box_px',{a,b}),camera:(pan,zoom)=>command('camera',{pan,zoom}),command:token=>command('command',{token}),lifecycle:token=>command('lifecycle',{token}),
 renew:(frame,id,proof)=>lease('lease_renew',frame,id,proof),release:(frame,id)=>lease('lease_release',frame,id)};
 target[HOST]=host;admittedHosts.add(host);const exposed=nativeReadbackOnly?Object.freeze({get snapshot(){return latest;},get receivedAt(){return lastPacketWall;},isFresh(maxMs=1500){return !!latest&&performance.now()-lastPacketWall<=maxMs;}}):client;return {ok:true,host,client:exposed};
}
