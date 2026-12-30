/** Private 6P narrow interactive preview: native touch dispatcher only.
 * No synthetic DOM events, simulation writes, native draw lease or public admission. */
import {uniqueCell,cellPolygon} from './actual-topology.mjs';
import {current} from './compatibility-six-authority-r39.mjs';
import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';
import {makeLiveCamera,LIVE_PROFILE} from './compatibility-six-live-camera-r45.mjs';
const P='vc-crossroads-render/1',MAX_AGE=700,MAX_GESTURE=2500,ACK_MS=2000;
const finite=Number.isFinite,vec=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const rect=r=>vec(r,4)&&r[2]>0&&r[3]>0;
const copy=x=>x==null?null:structuredClone(x);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const center=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];
const inside=(p,r,pad=0)=>p[0]>=r[0]-pad&&p[1]>=r[1]-pad&&p[0]<r[0]+r[2]+pad&&p[1]<r[1]+r[3]+pad;
const span=v=>{const r=v.logical_rect,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(r[2]/r[3]);return[hh*r[2]/r[3],hh]};
const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0);
export function project(v,p){
 const [x,y,w,h]=v.logical_rect,[ww,hh]=span(v),d=p.map((n,i)=>n-v.position[i]);
 return[x+w*(.5+dot(v.basis[0],d)/ww),y+h*(.5-dot(v.basis[1],d)/hh)];
}
export function ground(v,p){
 const [x,y,w,h]=v.logical_rect,[ww,hh]=span(v),a=((p[0]-x)/w-.5)*ww,b=(.5-(p[1]-y)/h)*hh;
 const o=v.position.map((n,i)=>n+a*v.basis[0][i]+b*v.basis[1][i]),axis=v.basis[2];
 if(Math.abs(axis[1])<1e-6)return null;
 const t=o[1]/axis[1];if(!finite(t)||t<v.near||t>v.far)return null;
 return[o[0]-t*axis[0],0,o[2]-t*axis[2]];
}
const cameraKey=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]);
const match=(a,b)=>a&&b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
export function parseNativeInputSurface(raw){
 const h=raw?.hud;
 if(!h||typeof h.pending!=='string'||typeof h.rally!=='boolean'||h.lifecycle_state!=='battle')return null;
 if(!Array.isArray(h.world_input_exclusions)||h.world_input_exclusions.length>512||!h.world_input_exclusions.every(rect))return null;
 return {session:raw.session,sequence:raw.sequence,tick:raw.tick,exclusions:h.world_input_exclusions.map(x=>x.slice()),pending:h.pending,rally:h.rally};
}
// Named predicates on the same current projection consumed by the gesture.
 // Native packet receipt (at) remains the only freshness clock.
function freshnessFailure(ctx,t){
 const {a,surface,r,canvas,at,epoch,armed}=ctx??{};
 if(!ctx)return 'no-owned-context';
 if(!armed)return 'not-armed';
 if(!canvas?.isConnected)return 'canvas-disconnected';
 if(!Number.isSafeInteger(epoch))return 'epoch-invalid';
 if(!a?.active)return 'native-inactive';
 if(!a.native?.input_allowed)return 'native-input-disallowed';
 if(a.native.paused)return 'native-paused';
 if(a.native.winner>=0)return 'native-winner';
 if(r?.error)return 'projection-fault';
 if(!r?.actualFrame)return 'projection-uncommitted';
 if(canvas.style.visibility!=='visible')return 'canvas-hidden';
 if(!match(a,r))return 'projection-stamp-mismatch';
 if(!match(a,surface))return 'native-surface-stamp-mismatch';
 if(surface.pending)return 'native-pending';
 if(surface.rally)return 'native-rally';
 if(!Number.isFinite(at)||t-at<0)return 'packet-clock-invalid';
 if(t-at>MAX_AGE)return 'packet-expired';
 if(!r.actualCamera||cameraKey(a.view)!==cameraKey(r.actualCamera))return 'camera-mismatch';
 const box=canvas.getBoundingClientRect(),[, ,w,h]=a.view.logical_rect;
 if(!(box.width>0&&box.height>0&&Math.abs(box.width/box.height-w/h)<.02))return 'canvas-aspect-mismatch';
 return null;
}
const fresh=(ctx,t)=>freshnessFailure(ctx,t)===null;
const stamp=x=>x?{session:x.session??null,sequence:x.sequence??null,tick:x.tick??null}:null;
function toLogical(ctx,client){
 const box=ctx.canvas.getBoundingClientRect(),[x,y,w,h]=ctx.a.view.logical_rect;
 return[x+(client[0]-box.left)*w/box.width,y+(client[1]-box.top)*h/box.height];
}
const blocked=(ctx,p)=>!inside(p,ctx.a.view.logical_rect)||ctx.surface.exclusions.some(r=>inside(p,r,2));
function actualCell(a,p){const g=ground(a.view,p);if(!g)return null;const c=uniqueCell(a.terrain,g[0],g[2]);return c&&current(a.terrain,c)?c:null;}
function nearObjects(a,p){
 const rows=[];
 for(const kind of ['actors','sites','keeps','stocks','flags'])for(const row of a.rows[kind]){
  if(kind==='keeps'&&!row.alive||kind==='stocks'&&row.left<=0)continue;
  const id=kind.replace(/s$/,'')+':'+row.id;
  const anchor=project(a.view,row.world),mask=a.masks.get(id);
  if(kind==='actors'){
   if(dist(anchor,p)<=20)rows.push({id,kind,row,anchor});continue;
  }
  // Project exact native footprint incl. a conservative elevation halo;
  // an unaudited missing mask blocks a larger neighborhood, not clicks on
  // an imputed model.
  const corners=mask?.flatMap(c=>cellPolygon(a.terrain,...c).map(([x,z])=>project(a.view,[x,0,z])))??[];
  if(corners.length){
   const xs=corners.map(q=>q[0]),ys=corners.map(q=>q[1]),lx=Math.min(...xs),ly=Math.min(...ys);
   if(inside(p,[lx,ly,Math.max(...xs)-lx,Math.max(...ys)-ly],45))rows.push({id,kind,row,anchor});
  }else if(dist(anchor,p)<=85)rows.push({id,kind,row,anchor});
 }
 return rows;
}
export function classifyTap(ctx,p){
 const {a,r}=ctx;if(blocked(ctx,p)||!actualCell(a,p))return null;
 const near=nearObjects(a,p);
 const hit=near.filter(x=>x.kind==='actors'&&x.row.seat===0&&dist(x.anchor,p)<=12&&r.rendered?.some(q=>q.id===x.id));
 if(hit.length===1&&near.length===1)return {type:'world_tap_px',at:p,expected:{kind:'select',actor:hit[0].row.id}};
 if(near.length===0&&a.native.selected?.length&&a.native.selected.every(id=>r.rendered?.some(q=>q.id==='actor:'+id)))return {type:'world_tap_px',at:p,expected:{kind:'context-ground',actors:a.native.selected.slice()}};
 return null;
}
export function classifyBox(ctx,a,b){
 if(blocked(ctx,a)||blocked(ctx,b)||!actualCell(ctx.a,a)||!actualCell(ctx.a,b))return null;
 const x=Math.min(a[0],b[0]),y=Math.min(a[1],b[1]),w=Math.abs(a[0]-b[0]),h=Math.abs(a[1]-b[1]);if(w<8||h<8)return null;
 const box=[x,y,w,h];
 // Refuse a box that sweeps a native UI rectangle, even if endpoints pass.
 if(ctx.surface.exclusions.some(r=>x<r[0]+r[2]&&x+w>r[0]&&y<r[1]+r[3]&&y+h>r[1]))return null;
 const own=ctx.a.rows.actors.filter(row=>row.seat===0&&inside(project(ctx.a.view,row.world),box));
 if(!own.length||own.some(row=>!ctx.r.rendered?.some(q=>q.id==='actor:'+row.id)))return null;
 return {type:'world_box_px',a,b,expected:{kind:'box',actors:own.map(row=>row.id)}};
}
export function createSixInteraction({getContext,getCallback,now=()=>performance.now(),onCue=()=>{},schedule=fn=>setTimeout(fn,0)}){
 let enabled=false,armedEpoch=null,pending=null,seq=0,gesture=null,lastRequest=null,lastReply=null,reason='not-enabled',canvas=null,handlers=null;
 const counts={sent:0,accepted:0,rejected:0,blocked:0,unknown:0};
 const pointerTrace=[],motionTiming=[],cameraTiming=[];
 let awaitingCameraFrame=null,cueActive=false;
 let liveMode=false,liveState=null,liveQueued=null,liveDirty=false,liveLayout=null;
 const liveHistory=[];
 // Finger coordinates can be coalesced while an owned step is pending;
 // dispatch still requires the unmodified exact-current freshness gate.
 // Layout changes invalidate coalesced endpoints rather than remapping them.
 const layout=c=>{const b=c?.canvas?.getBoundingClientRect();return b?[b.left,b.top,b.width,b.height]:null;};
 const layoutExact=c=>!!liveLayout&&JSON.stringify(layout(c))===JSON.stringify(liveLayout);
 function liveAllowed(c,t){
  return c&&layoutExact(c)&&liveState?.context(c)&&c.a.native.input_allowed&&!c.a.native.paused&&c.a.native.winner<0&&c.surface&&!c.surface.pending&&!c.surface.rally&&t-gesture.at<=MAX_GESTURE&&getCallback();
 }
 function archiveLive(reason='gesture ended'){
  if(!liveState)return;
  if(!liveState.terminal())liveState.abort(reason,now());
  liveHistory.push(liveState.read());if(liveHistory.length>8)liveHistory.shift();
  liveState=null;liveQueued=null;liveDirty=false;liveLayout=null;
 }
 function queueLive(){
  if(!liveState||liveState.terminal()||liveQueued||!liveDirty||pending||liveState.phase()!=='ready')return;
  const c=ctx(),t=now();
  if(!liveAllowed(c,t)||!fresh(c,t))return;
  if([...gesture.points.values()].some(p=>blocked(c,p.end))){release('native UI exclusion before substep');deny('native UI exclusion before substep');return;}
  const token={state:liveState,serial:gesture.serial};liveQueued=token;
  // Macrotask, never synchronous inside host.receive/native _send while busy.
  try{schedule(()=>{
   if(liveQueued!==token||liveState!==token.state||gesture?.serial!==token.serial)return;
   liveQueued=null;const c=ctx(),t=now();
   if(!liveAllowed(c,t)){release('ownership/deadline lost before substep');deny('ownership/deadline lost before substep');return;}
   if(pending||!fresh(c,t))return;
   if([...gesture.points.values()].some(p=>blocked(c,p.end))){release('native UI exclusion before substep');deny('native UI exclusion before substep');return;}
   const step=liveState.propose(c,t);
   if(liveState.terminal()){release();return;}
   if(!step){liveDirty=false;return;}
   liveDirty=false;
   const cmd={type:'camera',pan:step.pan,zoom:step.zoom,expected:{kind:'live-camera',serial:gesture.serial,final:step.final}};
   send(c,cmd,t,null,step);
  });}catch(_){release('substep scheduling failed');deny('substep scheduling failed');}
 }
 function updateLiveIntent(final,t){
  if(!liveState)return;
  liveState.intent([...gesture.points.values()],final,t);
  if(liveState.terminal()){release();return;}
  liveDirty=true;queueLive();
 }
 function toggleLive(e){
  if(!e?.isTrusted||!enabled||!ready()||pending||gesture)return deny('live camera opt-in unavailable');
  liveMode=!liveMode;return true;
 }
 // Visual cue is strictly advisory; failures never change the command path.
 function clearCue(){if(!cueActive)return;cueActive=false;try{onCue(null)}catch(_){}}
 function updateCue(c,t){
  const g=gesture;
  if(!g||!fresh(c,t)||(!liveState&&g.camera!==cameraKey(c.a.view))||(liveState&&!liveAllowed(c,t))||t-g.at>MAX_GESTURE){clearCue();return;}
  const points=[...g.points.values()];
  if(points.some(p=>blocked(c,p.end))){clearCue();return;}
  try{
   const cue=cueGeometry(c.a.view.logical_rect,points,g.multi);
   if(cue){if(liveState&&cue.type==='pair')cue.label=cue.label.replace('放手生效','同步原生鏡頭');cueActive=true;onCue(cue);}else clearCue();
  }catch(_){clearCue();}
 }
 function endCameraTiming(status){if(awaitingCameraFrame){awaitingCameraFrame.status=status;awaitingCameraFrame.endedAt=now();awaitingCameraFrame=null;}}
 function recordCameraFrame(c,t){
  const m=awaitingCameraFrame,r=c?.r,a=c?.a;
  if(!m||m.status!=='awaiting-exact-frame'||!a?.active||!r?.actualFrame||r.error||!c.canvas?.isConnected||c.canvas.style.visibility!=='visible')return;
  if(c.epoch!==m.epoch||a.session!==m.session||!match(a,r)||r.sequence<m.ack.sequence||!r.actualCamera)return;
  if(cameraKey(a.view)!==m.ack.cameraKey||cameraKey(r.actualCamera)!==m.ack.cameraKey)return;
  const committed=r.drawCommittedAt;
  if(!finite(committed)||committed<m.ack.at||committed<m.releasedAt||committed>t)return;
  m.frame={session:r.session,sequence:r.sequence,tick:r.tick,drawCommittedAt:committed,observedAt:t,releaseToFrameCommitMs:committed-m.releasedAt,releaseToObservationMs:t-m.releasedAt,eventReleaseToFrameCommitMs:finite(m.releaseEvent?.eventTimestampMs)&&m.releaseEvent.eventTimestampMs>=0&&m.releaseEvent.eventTimestampMs<=m.releasedAt?committed-m.releaseEvent.eventTimestampMs:null,ackToFrameCommitMs:committed-m.ack.at};
  m.status='matching-visible-render-committed';m.endedAt=t;awaitingCameraFrame=null;
 }
 let gestureSerial=0;
 // Event timestamp and handler clock are evidence only. Never use event.timeStamp
 // to extend lease, freshness or the 2500ms gesture lifetime measured by now().
 function eventTiming(e,t){
  const eventTimestampMs=Number.isFinite(e.timeStamp)?e.timeStamp:null;
  return {eventTimestampMs,eventDispatchLagMs:eventTimestampMs!==null&&eventTimestampMs>=0&&eventTimestampMs<=t?t-eventTimestampMs:null};
 }
 function motionWitness(e,c,t){
  const g=gesture;if(!g)return;
  const p={at:t,...eventTiming(e,t),native:stamp(c.a),projection:stamp(c.r),packetAgeMs:Number.isFinite(c.at)?t-c.at:null,client:[e.clientX,e.clientY],gestureAgeMs:t-g.at};
  let row=motionTiming.find(x=>x.gestureSerial===g.serial&&x.pointerId===e.pointerId);
  if(!row){row={gestureSerial:g.serial,pointerId:e.pointerId,count:0,first:p,last:p};motionTiming.push(row);if(motionTiming.length>12)motionTiming.shift();}
  row.count++;row.last=p;
 }
 function witness(event,e,c,t,predicate){
  const a=c?.a,r=c?.r,h=c?.hostCached;
  pointerTrace.push({event,pointerId:e.pointerId,at:t,...eventTiming(e,t),client:[e.clientX,e.clientY],gestureSerial:gesture?.serial??(event==='pointerdown'&&predicate==='exact-current'?gestureSerial+1:null),gestureStartedAt:gesture?.at??(event==='pointerdown'&&predicate==='exact-current'?t:null),gestureAgeMs:gesture?t-gesture.at:(event==='pointerdown'&&predicate==='exact-current'?0:null),epoch:c?.epoch??null,enabled,pending:!!pending,predicate,
   native:stamp(a),projection:stamp(r),hostCached:stamp(h),hostCachedFrame:h?.actualFrame??null,
   packetReceivedAt:Number.isFinite(c?.at)?c.at:null,packetAgeMs:Number.isFinite(c?.at)?t-c.at:null,drawBeganAt:r?.drawBeganAt??null,drawCommittedAt:r?.drawCommittedAt??null,
   projectionFrame:r?.actualFrame??false,projectionInvalidated:r?.invalidated??null,
   cameraMatches:!!(a?.view&&r?.actualCamera&&cameraKey(a.view)===cameraKey(r.actualCamera)),
   inputAllowed:a?.native?.input_allowed??null,nativePaused:a?.native?.paused??null,nativePending:!!c?.surface?.pending,nativeRally:!!c?.surface?.rally,canvasVisible:c?.canvas?.style?.visibility==='visible'});
  if(pointerTrace.length>24)pointerTrace.shift();
 }
 const eventFailure=(c,t)=>!getCallback()?'native-callback-missing':pending?'request-pending':freshnessFailure(c,t);
 const deny=r=>{reason=r;counts.blocked++;return false;};
 function release(reason){clearCue();archiveLive(reason);if(gesture&&canvas)for(const id of gesture.points.keys())try{if(canvas.hasPointerCapture?.(id))canvas.releasePointerCapture(id)}catch(_){}gesture=null;}
 function close(r='closed'){enabled=false;armedEpoch=null;liveMode=false;release(r);endCameraTiming('unmeasured: '+r);if(pending){counts.unknown++;reason=r+': unconfirmed request (never retried)';pending=null;}else reason=r;}
 function bind(c){if(canvas===c)return;unbind();canvas=c;
  handlers={pointerdown:down,pointermove:move,pointerup:up,pointercancel:cancel,lostpointercapture:lost};
  for(const [k,f]of Object.entries(handlers))c.addEventListener(k,f);
 }
 function unbind(){close('unbound');if(canvas&&handlers)for(const [k,f] of Object.entries(handlers))canvas.removeEventListener(k,f);canvas=null;handlers=null;}
 function ctx(){const c=getContext();return c?{...c,armed:enabled&&armedEpoch===c.epoch}:null;}
 function toggle(e){
  if(!e?.isTrusted)return deny('untrusted toggle');
  if(enabled){close('disabled');return true;}
  const c=getContext();if(!getCallback()||!fresh({...c,armed:true},now()))return deny('no current exact render/native input');
  enabled=true;armedEpoch=c.epoch;reason='enabled';return true;
 }
 function available(){const c=getContext();return !!c&&fresh({...c,armed:true},now())&&typeof getCallback()==='function';}
 function ready(){return enabled&&available()&&fresh(ctx(),now());}
 function down(e){
  if(!e.isTrusted||e.button!==0||!['touch','mouse','pen'].includes(e.pointerType)||e.currentTarget!==canvas)return;
  if(liveState){release('additional pointer during live gesture');return deny('live gesture ownership');}
  const c=ctx(),t=now(),failure=eventFailure(c,t);
  if(failure){witness('pointerdown',e,c,t,failure);return deny(failure);}
  const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){witness('pointerdown',e,c,t,'native-ui-exclusion');return deny('native UI exclusion');}
  witness('pointerdown',e,c,t,'exact-current');
  if(!gesture){gesture={serial:++gestureSerial,epoch:c.epoch,session:c.a.session,camera:cameraKey(c.a.view),layout:layout(c),at:now(),points:new Map(),multi:false};const w=pointerTrace.at(-1);w.gestureStartedAt=gesture.at;w.gestureAgeMs=0;}
  if(gesture.points.has(e.pointerId)||gesture.points.size>=2||gesture.multi||gesture.epoch!==c.epoch){release();return deny('gesture ownership');}
  if(gesture.points.size===1&&now()-gesture.at>500){release();return deny('late second pointer');}
  gesture.points.set(e.pointerId,{start:p,end:p,up:false,pointerType:e.pointerType});
  if(gesture.points.size===2)gesture.multi=true;
  e.preventDefault();e.stopPropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){release();return deny('pointer capture failed');}
  if(liveMode&&gesture.multi&&gesture.camera===cameraKey(c.a.view)&&JSON.stringify(gesture.layout)===JSON.stringify(layout(c))&&[...gesture.points.values()].every(p=>p.pointerType==='touch')){
   const bound=c.a.terrain.radius*c.a.terrain.cell_m;
   liveState=makeLiveCamera({epoch:gesture.epoch,session:gesture.session,serial:gesture.serial,baseView:c.a.view,bound,startedAt:gesture.at});
   if(liveState)liveLayout=layout(c);
  }
  updateCue(c,now());
 }
 function move(e){
  if(!e.isTrusted||!gesture?.points.has(e.pointerId)||e.currentTarget!==canvas)return;
  const c=ctx(),t=now();
  if(liveState){
   if(gesture.points.get(e.pointerId).up)return;
   if(!liveAllowed(c,t)){release('camera or ownership changed during live gesture');return deny('camera or ownership changed');}
   const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){release('live motion native UI exclusion');return deny('native UI exclusion');}
   motionWitness(e,c,t);gesture.points.get(e.pointerId).end=p;e.preventDefault();e.stopPropagation();updateCue(c,t);
   if(![...gesture.points.values()].some(p=>p.up))updateLiveIntent(false,t);
   return;
  }
  if(!c||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera or ownership changed');}
  motionWitness(e,c,now());
  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();updateCue(c,now());
 }
 function cancel(e){if(gesture?.points.has(e.pointerId)){release('pointer cancelled');deny('pointer cancelled');}}
 function lost(e){const p=gesture?.points.get(e.pointerId);if(p&&!p.up){release('capture lost');deny('capture lost');}}
 function up(e){
  if(!e.isTrusted||!gesture?.points.has(e.pointerId)||e.currentTarget!==canvas)return;
  if(liveState){
   const c=ctx(),g=gesture,t=now(),failure=freshnessFailure(c,t)??(!liveAllowed(c,t)?'live-gesture-ownership-or-deadline':null);
   // Do not send a final residual on uncertain stale pointer-up. Preserve
   // exact-current release edge requirement; pending only blocks dispatch.
   witness('pointerup',e,c,t,failure??'exact-current');
   if(failure){release('live final edge '+failure);return deny(failure);}
   const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){release('live final native UI exclusion');return deny('native UI exclusion');}
   const point=g.points.get(e.pointerId);point.end=p;point.up=true;
   e.preventDefault();e.stopPropagation();if([...g.points.values()].some(p=>!p.up)){updateCue(c,t);return;}
   clearCue();for(const id of g.points.keys())try{if(canvas.hasPointerCapture?.(id))canvas.releasePointerCapture(id)}catch(_){}
   updateLiveIntent(true,t);return;
  }
  const c=ctx(),g=gesture,t=now(),failure=eventFailure(c,t)??(g.epoch!==c.epoch?'gesture-epoch-changed':g.session!==c.a.session?'gesture-session-changed':g.camera!==cameraKey(c.a.view)?'gesture-camera-changed':t-g.at>MAX_GESTURE?'gesture-expired':null);
  witness('pointerup',e,c,t,failure??'exact-current');
  if(failure){release();return deny(failure);}
  const point=g.points.get(e.pointerId);point.end=toLogical(c,[e.clientX,e.clientY]);point.up=true;
  e.preventDefault();e.stopPropagation();if([...g.points.values()].some(p=>!p.up)){updateCue(c,now());return;}
  let command=null;const p=[...g.points.values()];
  if(p.some(z=>blocked(c,z.end))){release();return deny('release on native UI exclusion');}
  if(g.multi&&p.length===2){
   const initial=center(p[0].start,p[1].start),end=center(p[0].end,p[1].end),d0=dist(p[0].start,p[1].start),d1=dist(p[0].end,p[1].end);
   if(d0>=16&&d1>=16&&(dist(initial,end)>=6||Math.abs(d1-d0)>=6)){
    const [,,w,h]=c.a.view.logical_rect,pan=[end[0]-initial[0],end[1]-initial[1]],zoom=Math.max(.5,Math.min(2,d0/d1));
    if(Math.abs(pan[0])<=w&&Math.abs(pan[1])<=h)command={type:'camera',pan,zoom,expected:{kind:'camera'}};
   }
  }else if(p.length===1){
   command=dist(p[0].start,p[0].end)<=8?classifyTap(c,p[0].end):classifyBox(c,p[0].start,p[0].end);
  }
  release();if(!command)return deny('no unambiguous eligible native action');send(c,command,t,eventTiming(e,t));
 }
 function send(c,command,releasedAt,releaseEvent,liveStep=null){
  const cb=getCallback();if(pending||!ready()||!cb){if(liveStep)release('lost exact input at substep dispatch');return deny('lost input ownership');}
  const {expected,...rest}=command,request={schema:P,session:c.a.session,request_id:++seq,...rest};
  pending={session:c.a.session,id:seq,epoch:c.epoch,sentAt:now(),sequence:c.a.sequence,tick:c.a.tick,expected};
  if(liveStep&&(!liveState||!liveState.sent(seq,liveStep,pending.sentAt))){pending=null;release('live step contract at dispatch');return deny('live step contract');}
  if(rest.type==='camera'&&!liveStep){
   endCameraTiming('unmeasured: superseded by subsequent camera request');
   awaitingCameraFrame={request_id:seq,epoch:c.epoch,session:c.a.session,releasedAt,sentAt:pending.sentAt,source:stamp(c.a),sourceCameraKey:cameraKey(c.a.view),releaseEvent:copy(releaseEvent),status:'awaiting-exact-ack'};
   cameraTiming.push(awaitingCameraFrame);if(cameraTiming.length>12)cameraTiming.shift();
  }
  lastRequest={...copy(pending),camera:copy(c.a.view),projection:stamp(c.r),packetReceivedAt:c.at,packetAgeMs:now()-c.at,drawBeganAt:c.r.drawBeganAt??null,drawCommittedAt:c.r.drawCommittedAt??null,type:rest.type,at:rest.at??null,a:rest.a??null,b:rest.b??null,pan:rest.pan??null,zoom:rest.zoom??null};counts.sent++;reason='awaiting native result';
  try{cb(JSON.stringify(request))}catch(err){close('native callback error');}
 }
 function acknowledge(packet,validated){
  if(!pending||!Number.isSafeInteger(packet?.request_id))return;
  if(packet.request_id!==pending.id&&packet.request_id!==0)return;
  if(packet.session!==pending.session||!validated?.active||validated.session!==pending.session||validated.sequence<=pending.sequence||typeof packet.accepted!=='boolean'){close('bad native acknowledgement');return;}
  const p=pending;pending=null;packet.accepted?counts.accepted++:counts.rejected++;
  if(p.expected?.kind==='live-camera'&&liveState){
   if(!liveState.ack(packet,validated,now()))release('exact live-camera acknowledgement lost');
  }
  const m=awaitingCameraFrame;
  if(m&&m.request_id===p.id){
   const k=cameraKey(validated.view);
   if(packet.request_id!==p.id)endCameraTiming('unmeasured: zero-id acknowledgement');
   else if(!packet.accepted)endCameraTiming('unmeasured: native rejected');
   else if(k===m.sourceCameraKey)endCameraTiming('unmeasured: camera unchanged');
   else{m.ack={at:now(),request_id:packet.request_id,sequence:validated.sequence,tick:validated.tick,cameraKey:k};m.status='awaiting-exact-frame';}
  }
  lastReply={request_id:packet.request_id,accepted:packet.accepted,session:validated.session,sequence:validated.sequence,tick:validated.tick,reason:String(packet.reason??''),selected:validated.native.selected.slice(),camera:copy(validated.view),expected:copy(p.expected)};
  reason=packet.accepted?'native accepted (semantic result requires observed state)':'native rejected';
 }
 function observe(){
  if(!enabled)return;
  const c=ctx(),t=now();
  recordCameraFrame(c,t);
  if(gesture&&(!fresh(c,t)||t-gesture.at>MAX_GESTURE))clearCue();
  if(!c||c.epoch!==armedEpoch||!c.a?.active||c.a.session!==c.startingSession||!c.a.native.input_allowed||c.a.native.paused||c.a.native.winner>=0||!c.surface||c.surface.pending||c.surface.rally){close('native input no longer owned');return;}
  if(pending&&now()-pending.sentAt>ACK_MS){close('ack timeout');return;}
  if(liveState){
   if(!layoutExact(c)||!liveState.context(c)){release('native layout or camera owner changed');return;}
   if(fresh(c,t)&&liveState.frame(c,t))liveDirty=true;
   liveState.deadline(t);
   if(liveState.terminal()){release();return;}
   if(liveState.phase()==='ready'&&liveDirty)queueLive();
  }
 }
 return {bind,unbind,close,toggle,toggleLive,observe,acknowledge,uiState(){return{enabled,available:available(),ready:ready(),liveMode,liveToggleAvailable:!!(enabled&&ready()&&!pending&&!gesture)}},read(){return{enabled,available:available(),ready:ready(),liveMode,liveProfile:LIVE_PROFILE,liveAttempt:liveState?.read()??null,liveHistory:copy(liveHistory),armedEpoch,pending:copy(pending),reason,...counts,lastRequest:copy(lastRequest),lastReply:copy(lastReply),pointerTrace:copy(pointerTrace),motionTiming:copy(motionTiming),cameraTiming:copy(cameraTiming),cameraTimingScope:'exact matching committed frame while canvas visible, not compositor scanout or hardware latency',cueActive,gestureTimingLimits:{maxAgeMs:MAX_AGE,maxGestureMs:MAX_GESTURE,ackMs:ACK_MS},nativeDrawLease:false,fullGameControls:false}}};
}
