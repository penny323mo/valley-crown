/** Private 6P narrow interactive preview: native touch dispatcher only.
 * No synthetic DOM events, simulation writes, native draw lease or public admission. */
import {uniqueCell,cellPolygon} from './actual-topology.mjs';
import {current} from './compatibility-parallel-authority-r46.mjs';
import {parseHudRows,sameCommand,mapIntent} from './compatibility-parallel-command-hud-r48.mjs';
import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';
import {classifyNativeContextTap,sameTapIntent} from './compatibility-parallel-context-r53.mjs';
import {SEMANTIC,exactSemanticProfile,isSemanticIntent,wireSemantic,exactSemanticAck} from './parallel-semantic-request-r73.mjs';
import {diagnoseCurrentAim} from './parallel-current-classifier-aim-r82.mjs';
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
 if(!exactSemanticProfile(raw)||!h||typeof h.pending!=='string'||typeof h.rally!=='boolean'||h.lifecycle_state!=='battle')return null;
 if(!Array.isArray(h.world_input_exclusions)||h.world_input_exclusions.length>512||!h.world_input_exclusions.every(rect))return null;
 return {session:raw.session,sequence:raw.sequence,tick:raw.tick,semanticInputProfile:SEMANTIC,exclusions:h.world_input_exclusions.map(x=>x.slice()),pending:h.pending,rally:h.rally,hud:parseHudRows(raw)};
}
// Named predicates on the same current projection consumed by the gesture.
 // Native packet receipt (at) remains the only freshness clock.
function freshnessFailure(ctx,t,{allowHidden=false}={}){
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
 if(!r?.actualFrame||r.interactiveScope!==true)return 'projection-uncommitted';
 if(!allowHidden&&(canvas.style.visibility!=='visible'||canvas.style.pointerEvents!=='auto'))return 'canvas-hidden';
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
const fresh=(ctx,t,options)=>freshnessFailure(ctx,t,options)===null;
const stamp=x=>x?{session:x.session??null,sequence:x.sequence??null,tick:x.tick??null}:null;
function toLogical(ctx,client){
 const box=ctx.canvas.getBoundingClientRect(),[x,y,w,h]=ctx.a.view.logical_rect;
 return[x+(client[0]-box.left)*w/box.width,y+(client[1]-box.top)*h/box.height];
}
const blocked=(ctx,p)=>!inside(p,ctx.a.view.logical_rect)||ctx.surface.exclusions.some(r=>inside(p,r,2));
function actualCell(a,p){const g=ground(a.view,p);if(!g)return null;const c=uniqueCell(a.terrain,g[0],g[2]);return c&&current(a.terrain,c)?c:null;}
// Exact native point oracle is still the inherited native controller. This
 // source-only client gate no longer limits all non-ground taps to selection.
 export function classifyTap(ctx,p){return classifyNativeContextTap(ctx,p,{project,ground,blocked});}
 export function classifyBox(ctx,a,b){
 if(blocked(ctx,a)||blocked(ctx,b)||!actualCell(ctx.a,a)||!actualCell(ctx.a,b))return null;
 const x=Math.min(a[0],b[0]),y=Math.min(a[1],b[1]),w=Math.abs(a[0]-b[0]),h=Math.abs(a[1]-b[1]);if(w<8||h<8)return null;
 const box=[x,y,w,h];
 // Refuse a box that sweeps a native UI rectangle, even if endpoints pass.
 if(ctx.surface.exclusions.some(r=>x<r[0]+r[2]&&x+w>r[0]&&y<r[1]+r[3]&&y+h>r[1]))return null;
 if(ctx.a.withheld?.some(w=>w.kind==='actors'))return null;
 const own=ctx.a.rows.actors.filter(row=>row.seat===0&&inside(project(ctx.a.view,[row.world[0],row.world[1]+.52,row.world[2]]),box));
 if(!own.length||own.some(row=>!ctx.r.rendered?.some(q=>q.id==='actor:'+row.id)))return null;
 return {type:'world_box_px',a,b,expected:{kind:'box',actors:own.map(row=>row.id)}};
}
export function createSixInteraction({getContext,getCallback,now=()=>performance.now(),onCue=()=>{}}){
 let enabled=false,armedEpoch=null,openIntent=null,pending=null,seq=0,gesture=null,lastRequest=null,lastReply=null,lastSemanticViolation=null,reason='not-enabled',canvas=null,handlers=null;
 const counts={sent:0,accepted:0,rejected:0,blocked:0,unknown:0};
 const pointerTrace=[],motionTiming=[],cameraTiming=[];
 let awaitingCameraFrame=null,cueActive=false;
 // Visual cue is strictly advisory; failures never change the command path.
 function clearCue(){if(!cueActive)return;cueActive=false;try{onCue(null)}catch(_){}}
 function updateCue(c,t){
  const g=gesture;
  if(!g||!fresh(c,t)||g.camera!==cameraKey(c.a.view)||t-g.at>MAX_GESTURE){clearCue();return;}
  const points=[...g.points.values()];
  if(points.some(p=>blocked(c,p.end))){clearCue();return;}
  try{
   const cue=cueGeometry(c.a.view.logical_rect,points,g.multi);
   if(cue){cueActive=true;onCue(cue);}else clearCue();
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
 function release(){clearCue();if(gesture&&canvas)for(const id of gesture.points.keys())try{if(canvas.hasPointerCapture?.(id))canvas.releasePointerCapture(id)}catch(_){}gesture=null;}
 function close(r='closed'){enabled=false;armedEpoch=null;openIntent=null;release();endCameraTiming('unmeasured: '+r);if(pending){counts.unknown++;reason=r+': unconfirmed request (never retried)';pending=null;}else reason=r;}
 function bind(c){if(canvas===c)return;unbind();canvas=c;
  handlers={pointerdown:down,pointermove:move,pointerup:up,pointercancel:cancel,lostpointercapture:lost};
  for(const [k,f]of Object.entries(handlers))c.addEventListener(k,f);
 }
 function unbind(){close('unbound');if(canvas&&handlers)for(const [k,f] of Object.entries(handlers))canvas.removeEventListener(k,f);canvas=null;handlers=null;}
 // The genuine preview click is the only user intent. It is latched
 // synchronously before import/startup, but never arms a hidden/stale frame.
 const ownsIntent=c=>!!openIntent&&!!c&&c.epoch===openIntent.epoch&&c.startingSession===openIntent.session&&c.a?.session===openIntent.session&&c.canvas===openIntent.canvas;
 function ctx(){const c=getContext();return c?{...c,armed:enabled&&armedEpoch===c.epoch&&ownsIntent(c)}:null;}
 function requestOpen(e,{epoch,session,canvas:requestedCanvas,trigger}){
  if(!e?.isTrusted||e.currentTarget!==trigger||trigger?.id!=='vc-r46-parallel-preview'||requestedCanvas!==canvas||!canvas?.isConnected||!Number.isSafeInteger(epoch)||!Number.isSafeInteger(session)||session<=0||typeof getCallback()!=='function'||openIntent)return false;
  openIntent={epoch,session,canvas:requestedCanvas,requestedAt:now(),trustedPreviewOpen:true};reason='trusted preview open; waiting exact native frame';return true;
 }
 // Only structural freshness can make the host show its canvas; visibility
 // is intentionally excluded here to avoid the previous hide/ready cycle.
 // Actual arming and all physical gestures still require visible exact canvas.
 function canPresent(){const c=getContext();return ownsIntent(c)&&typeof getCallback()==='function'&&fresh({...c,armed:true},now(),{allowHidden:true});}
 function available(){const c=getContext();return ownsIntent(c)&&fresh({...c,armed:true},now())&&typeof getCallback()==='function';}
 function ready(){return enabled&&!pending&&available()&&fresh(ctx(),now());}
 // Read-only exact-current witness. Use one owned projection and one clock
 // snapshot instead of opaque ready()/available()/ctx() reads. Native gesture
 // dispatch still independently uses the original eventFailure/freshness gate.
 function previewAim(request){
  const c=ctx(),t=now(),a=c?.a,r=c?.r,s=c?.surface;
  const stamp=v=>v?{session:v.session??null,sequence:v.sequence??null,tick:v.tick??null}:null;
  const gate={active:!!a?.active,enabled,armedEpoch,epoch:c?.epoch??null,ownedIntent:ownsIntent(c),callback:typeof getCallback()==='function',pending:!!pending,armed:!!c?.armed,canvasConnected:!!c?.canvas?.isConnected,visibility:c?.canvas?.style.visibility??null,pointerEvents:c?.canvas?.style.pointerEvents??null,native:stamp(a),projection:stamp(r),surface:stamp(s),projectionCommitted:r?.actualFrame===true,interactiveScope:r?.interactiveScope===true,packetAgeMs:Number.isFinite(c?.at)?t-c.at:null,maxAgeMs:MAX_AGE,documentVisible:!c?.canvas?.ownerDocument?.hidden,witnessAt:t,hostReason:reason};
  const failure=gate.pending?'request-pending':!gate.callback?'native-callback-missing':!gate.ownedIntent?'preview-intent-not-owned':!gate.enabled?'interaction-not-enabled':freshnessFailure(c,t);
  if(failure)return {candidate:null,reason:'actual current interaction not ready',gateReason:failure,gate};
  const checked=diagnoseCurrentAim({c,request,now,fresh,project,ground,classifyTap,wireSemantic});
  return {...checked,gateReason:checked.candidate?'actual-current-candidate':'classifier-held',gate};
 }
 function suspend(r){enabled=false;armedEpoch=null;release();if(!pending)reason=r;}
 function down(e){
  if(!e.isTrusted||e.button!==0||!['touch','mouse','pen'].includes(e.pointerType)||e.currentTarget!==canvas)return;
  const c=ctx(),t=now(),failure=eventFailure(c,t);
  if(failure){witness('pointerdown',e,c,t,failure);return deny(failure);}
  const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){witness('pointerdown',e,c,t,'native-ui-exclusion');return deny('native UI exclusion');}
  witness('pointerdown',e,c,t,'exact-current');
  if(!gesture){gesture={serial:++gestureSerial,epoch:c.epoch,session:c.a.session,camera:cameraKey(c.a.view),at:now(),points:new Map(),multi:false};const w=pointerTrace.at(-1);w.gestureStartedAt=gesture.at;w.gestureAgeMs=0;}
  if(gesture.points.has(e.pointerId)||gesture.points.size>=2||gesture.multi||gesture.epoch!==c.epoch){release();return deny('gesture ownership');}
  if(gesture.points.size===1&&now()-gesture.at>500){release();return deny('late second pointer');}
  gesture.points.set(e.pointerId,{start:p,end:p,up:false,startIntent:classifyTap(c,p)});
  if(gesture.points.size===2)gesture.multi=true;
  e.preventDefault();e.stopPropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){release();return deny('pointer capture failed');}
  updateCue(c,now());
 }
 function move(e){
  if(!e.isTrusted||!gesture?.points.has(e.pointerId)||e.currentTarget!==canvas)return;
  const c=ctx();if(!c||!fresh(c,now())||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera, current projection or ownership changed');}
  motionWitness(e,c,now());
  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();updateCue(c,now());
 }
 function cancel(e){if(gesture?.points.has(e.pointerId)){release();deny('pointer cancelled');}}
 function lost(e){const p=gesture?.points.get(e.pointerId);if(p&&!p.up){release();deny('capture lost');}}
 function up(e){
  if(!e.isTrusted||!gesture?.points.has(e.pointerId)||e.currentTarget!==canvas)return;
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
   if(dist(p[0].start,p[0].end)<=8){
    const endIntent=classifyTap(c,p[0].end);
    // A moving/vanished/occluded unit or changed selection must never become
    // a different command merely because release now hits something else.
    if(sameTapIntent(p[0].startIntent,endIntent))command=endIntent;
   }else command=classifyBox(c,p[0].start,p[0].end);
  }
  release();if(!command)return deny('no unambiguous eligible native action');send(c,command,t,eventTiming(e,t));
 }
 // Only exact authorized native button or one bounded camera action.
 function pressHUD(e,intent){
  if(!e?.isTrusted||!intent||gesture)return deny('HUD untrusted or active gesture');
  const c=ctx(),t=now(),failure=eventFailure(c,t);
  if(failure)return deny(failure);
  let command=null;
  if(intent.kind==='command'){
   const row=c.surface.hud?.rows.find(x=>x.token===intent.row?.token);
   if(!sameCommand(row,intent.row))return deny('HUD native token changed');
   command={type:'command',token:row.token,expected:{kind:'native-command',action:row.action,label:row.label}};
  }else if(intent.kind==='map'){
   command=mapIntent(c.a,intent.world,project);
  }else if(intent.kind==='zoom'&&[.8,1.25].includes(intent.zoom)){
   command={type:'camera',pan:[0,0],zoom:intent.zoom,expected:{kind:'camera'}};
  }
  if(!command)return deny('HUD no eligible native action');
  return send(c,command,t,eventTiming(e,t))===true;
 }
 function send(c,command,releasedAt,releaseEvent){
  const cb=getCallback(),live=ctx();if(pending||!cb||!fresh(live,now())||live.epoch!==c.epoch||!match(live.a,c.a))return deny('lost input ownership');
  const {expected,...rest}=command;
  const semantic=isSemanticIntent(expected),request=semantic?wireSemantic(live,rest,expected,seq+1,ground):{schema:P,session:c.a.session,request_id:seq+1,...rest};
  if(!request)return deny('R71 semantic current intent held; no raw fallback');
  seq++;pending={session:c.a.session,id:seq,epoch:c.epoch,sentAt:now(),sequence:c.a.sequence,tick:c.a.tick,expected,semanticRequest:semantic?copy(request):null};
  if(rest.type==='camera'){
   endCameraTiming('unmeasured: superseded by subsequent camera request');
   awaitingCameraFrame={request_id:seq,epoch:c.epoch,session:c.a.session,releasedAt,sentAt:pending.sentAt,source:stamp(c.a),sourceCameraKey:cameraKey(c.a.view),releaseEvent:copy(releaseEvent),status:'awaiting-exact-ack'};
   cameraTiming.push(awaitingCameraFrame);if(cameraTiming.length>12)cameraTiming.shift();
  }
  lastRequest={...copy(pending),camera:copy(c.a.view),projection:stamp(c.r),packetReceivedAt:c.at,packetAgeMs:now()-c.at,drawBeganAt:c.r.drawBeganAt??null,drawCommittedAt:c.r.drawCommittedAt??null,type:request.type,requestSchema:request.schema,semanticRequest:semantic?copy(request):null,token:rest.token??null,at:request.at??rest.at??null,a:rest.a??null,b:rest.b??null,pan:rest.pan??null,zoom:rest.zoom??null};counts.sent++;reason='awaiting native result';
  try{cb(JSON.stringify(request));return true}catch(err){close('native callback error');return false;}
 }
 function acknowledge(packet,validated){
  if(!pending||!Number.isSafeInteger(packet?.request_id))return;
  if(packet.request_id!==pending.id||packet.request_id<=0)return; // generic zero-id/native error is not a matching ACK
  if(packet.session!==pending.session||!validated?.active||validated.session!==pending.session||validated.sequence<=pending.sequence||validated.tick<pending.tick||typeof packet.accepted!=='boolean'){close('bad native acknowledgement');return;}
  const p=pending;
  if(p.semanticRequest&&packet.accepted===true&&!exactSemanticAck(packet,validated,p)){
   lastSemanticViolation={request_id:packet.request_id,reason:String(packet.reason??''),wire:copy(p.semanticRequest),actualAck:copy(packet.semantic_input),actualNativeSelected:copy(validated.native.selected),acceptedFlag:true};
   close('R71 accepted flag lacks exact native semantic mutation witness');return;
  }
  pending=null;packet.accepted?counts.accepted++:counts.rejected++;
  const m=awaitingCameraFrame;
  if(m&&m.request_id===p.id){
   const k=cameraKey(validated.view);
   if(!packet.accepted)endCameraTiming('unmeasured: native rejected');
   else if(k===m.sourceCameraKey)endCameraTiming('unmeasured: camera unchanged');
   else{m.ack={at:now(),request_id:packet.request_id,sequence:validated.sequence,tick:validated.tick,cameraKey:k};m.status='awaiting-exact-frame';}
  }
  lastReply={request_id:packet.request_id,accepted:packet.accepted,session:validated.session,sequence:validated.sequence,tick:validated.tick,reason:String(packet.reason??''),selected:validated.native.selected.slice(),camera:copy(validated.view),expected:copy(p.expected),semanticInput:p.semanticRequest?copy(packet.semantic_input):null,semanticVerified:!!(p.semanticRequest&&packet.accepted&&exactSemanticAck(packet,validated,p))};
  if(p.expected?.kind==='select')lastReply.observedOwnSelection=packet.accepted&&validated.native.selected.length===1&&validated.native.selected[0]===p.expected.actor;
  if(p.expected?.kind==='box')lastReply.observedOwnSelection=packet.accepted&&validated.native.selected.length===p.expected.actors.length&&p.expected.actors.every(id=>validated.native.selected.includes(id));
  reason=packet.accepted?'native accepted (semantic result requires observed state)':'native rejected';
  return copy(lastReply); // exact ACK metadata, not a semantic outcome
 }
 function observe(){
  if(!openIntent)return;
  const c=getContext(),t=now();
  // Even in native fallback, an outstanding exact request expires once,
  // revoking its intent. Never retry or re-dispatch on a later frame.
  if(pending&&t-pending.sentAt>ACK_MS){close('ack timeout');return;}
  if(!c){suspend('waiting exact attempt projection');return;}
  if(!ownsIntent(c)||!c.a?.active||c.a.native.winner>=0||typeof getCallback()!=='function'){close('native attempt/session no longer owned');return;}
  const failure=freshnessFailure({...c,armed:true},t);
  if(failure){suspend('native fallback: '+failure);return;}
  const first=!enabled;enabled=true;armedEpoch=c.epoch;
  if(first&&!pending)reason='armed by trusted preview open on exact current frame';
  const current=ctx();recordCameraFrame(current,t);
  if(gesture&&t-gesture.at>MAX_GESTURE)release();
 }
 return {bind,unbind,close,requestOpen,canPresent,observe,acknowledge,pressHUD,previewAim,hudState(){return {ready:ready(),pending:!!pending,reason,lastReply:lastReply?{...lastReply}:null}},uiState(){return{enabled,available:available(),ready:ready()}},read(){return{enabled,available:available(),ready:ready(),armedEpoch,previewOpenIntent:openIntent?{epoch:openIntent.epoch,session:openIntent.session,requestedAt:openIntent.requestedAt,trustedPreviewOpen:true,armedCurrentFrame:enabled&&available(),suspended:!enabled||!available()}:null,pending:copy(pending),reason,...counts,lastRequest:copy(lastRequest),lastReply:copy(lastReply),lastSemanticViolation:copy(lastSemanticViolation),pointerTrace:copy(pointerTrace),motionTiming:copy(motionTiming),cameraTiming:copy(cameraTiming),cameraTimingScope:'exact matching committed frame while canvas visible, not compositor scanout or hardware latency',cueActive,gestureTimingLimits:{maxAgeMs:MAX_AGE,maxGestureMs:MAX_GESTURE,ackMs:ACK_MS},nativeDrawLease:false,fullGameControls:false}}};
}
