/** Opt-in private six-player camera intent planner.
 * Never renders a predicted camera or writes native state. Relative request
 * composition is anchored to the initial native projection and reconciled
 * only against exact accepted native views + committed current frames. */
export const LIVE_PROFILE='r45-authoritative-coalesced-camera/1';
export const LIMITS=Object.freeze({gestureMs:2500,stepIntervalMs:120,liveSteps:2,totalSteps:4,focusEpsilon:.015,sizeEpsilon:.003});
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),clone=v=>structuredClone(v);
const finite=Number.isFinite,vec=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),mid=(a,b)=>a.map((x,i)=>(x+b[i])*.5);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),near=(a,b,eps=1e-5)=>vec(a,b.length)&&dist(a,b)<=eps;
const stamp=v=>({session:v.session,sequence:v.sequence,tick:v.tick});
const valid=(v)=>v&&vec(v.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&vec(v.focus,3)&&vec(v.position,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(r=>vec(r,3))&&[0,1].includes(v.keep_aspect)&&finite(v.orthographic_size)&&v.orthographic_size>=12&&v.orthographic_size<=145;
const renderKey=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]);
const poseKey=v=>JSON.stringify([v.focus,renderKey(v)]);
const unchangedLayout=(a,b)=>valid(a)&&valid(b)&&equal(a.logical_rect,b.logical_rect)&&a.keep_aspect===b.keep_aspect&&a.near===b.near&&a.far===b.far&&a.basis.every((r,i)=>near(r,b.basis[i],2e-5));
const span=(v,size)=>{const [,,w,h]=v.logical_rect,ratio=w/h,hh=v.keep_aspect===1?size:size/ratio;return[hh*ratio,hh]};
export function screenDeltaToGround(v,size,p){
 if(!valid(v)||!vec(p,2)||!finite(size)||size<=0)return null;
 const [,,w,h]=v.logical_rect,[ww,hh]=span(v,size),[right,up]=v.basis;
 // Native ground_on_screen uses the screen-space X/Z axes of the ground
 // plane and their 2x2 determinant, not a normalized ray approximation.
 const ax=[w*right[0]/ww,-h*up[0]/hh],az=[w*right[2]/ww,-h*up[2]/hh];
 const cross=(a,b)=>a[0]*b[1]-a[1]*b[0],det=cross(ax,az);
 if(!finite(det)||Math.abs(det)<1e-5)return null;
 return[cross(p,az)/det,0,cross(ax,p)/det];
}
export function groundDeltaToScreen(v,size,p){
 if(!valid(v)||!vec(p,3)||!finite(size)||size<=0||Math.abs(p[1])>1e-5)return null;
 const [,,w,h]=v.logical_rect,[ww,hh]=span(v,size);
 return[w*dot(v.basis[0],p)/ww,-h*dot(v.basis[1],p)/hh];
}
const clampFocus=(focus,bound)=>[clamp(focus[0],-bound,bound),focus[1],clamp(focus[2],-bound,bound)];
const targetClose=(v,t)=>valid(v)&&dist(v.focus,t.focus)<=LIMITS.focusEpsilon&&Math.abs(v.orthographic_size-t.size)<=LIMITS.sizeEpsilon;
/** Equivalent final *target* to native one-shot release: zoom first, then
 * original total centroid pan at the resulting orthographic size. No
 * accumulated pixel delta at intermediate sizes is used. */
export function absoluteGestureTarget(base,bound,points){
 if(!valid(base)||!finite(bound)||bound<=0||!Array.isArray(points)||points.length!==2||points.some(p=>!vec(p?.start,2)||!vec(p?.end,2)))return null;
 const [a,b]=points,d0=dist(a.start,b.start),d1=dist(a.end,b.end);
 if(d0<16||d1<16)return null;
 const displacement=mid(a.end,b.end).map((x,i)=>x-mid(a.start,b.start)[i]);
 const [,,w,h]=base.logical_rect;if(Math.abs(displacement[0])>w||Math.abs(displacement[1])>h)return null;
 const size=clamp(base.orthographic_size*clamp(d0/d1,.5,2),12,145);
 const delta=screenDeltaToGround(base,size,displacement);if(!delta)return null;
 return{size,focus:clampFocus(base.focus.map((n,i)=>n+delta[i]),bound),displacement,d0,d1,meaningful:Math.hypot(...displacement)>=6||Math.abs(d1-d0)>=6};
}
/** Select one bounded native step toward the absolute target using the exact
 * current acknowledged view. Native clamps zoom to [.5,2] per request and
 * resulting size [12,145]; native pan is at that resulting size. */
export function stepToward(current,target,bound){
 if(!valid(current)||!target||!vec(target.focus,3)||!finite(target.size)||!finite(bound)||bound<=0)return null;
 if(targetClose(current,target))return{reached:true};
 const zoom=clamp(target.size/current.orthographic_size,.5,2),size=clamp(current.orthographic_size*zoom,12,145);
 const [,,w,h]=current.logical_rect,delta=target.focus.map((n,i)=>n-current.focus[i]),raw=groundDeltaToScreen(current,size,delta);
 if(!raw)return null;
 const pan=[clamp(raw[0],-w,w),clamp(raw[1],-h,h)],g=screenDeltaToGround(current,size,pan);if(!g)return null;
 const expected={size,focus:clampFocus(current.focus.map((n,i)=>n+g[i]),bound)};
 if(targetClose(current,expected))return null;
 return{reached:false,pan,zoom,expected,target:clone(target),reachesTarget:dist(expected.focus,target.focus)<=LIMITS.focusEpsilon&&Math.abs(size-target.size)<=LIMITS.sizeEpsilon};
}
export function makeLiveCamera({epoch,session,serial,baseView,bound,startedAt}){
 if(!valid(baseView)||!finite(bound)||bound<=0||!finite(startedAt))return null;
 const base=clone(baseView),steps=[];
 let phase='ready',anchor=clone(base),latest=null,finalTarget=null,finalReleasedAt=null,endedAt=null,reason=null,lastAt=-Infinity,liveCount=0;
 function terminal(){return phase==='complete'||phase==='aborted'||phase==='no-motion'}
 function end(status,why,t){if(!terminal()){phase=status;reason=why;endedAt=t;}return false}
 function abort(why,t){return end('aborted',why,t)}
 function context(c){
  if(!c||c.epoch!==epoch||!c.a?.active||c.a.session!==session||!unchangedLayout(base,c.a.view))return false;
  // While a substep is in flight an ACK's new view may not yet be installed
  // as the host's current snapshot. This permits collecting coalesced finger
  // endpoints only; no request in those phases.
  if(phase==='ready')return poseKey(c.a.view)===poseKey(anchor);
  if(phase==='awaiting-frame')return poseKey(c.a.view)===poseKey(anchor)||poseKey(c.a.view)===steps.at(-1)?.ack?.poseKey;
  if(phase==='awaiting-ack')return poseKey(c.a.view)===poseKey(anchor);
  return false;
 }
 function intent(points,final,t){
  if(terminal())return false;
  if(t-startedAt>LIMITS.gestureMs)return abort('gesture-deadline-before-intent',t);
  const q=absoluteGestureTarget(base,bound,points);
  if(!q){if(final)return abort('invalid-final-geometry',t);latest=null;return false}
  latest=q;
  if(final){
   finalTarget=clone(q);finalReleasedAt=t;
   if(!q.meaningful&&steps.length===0)return end('no-motion','no native action threshold',t);
  }
  return true;
 }
 function propose(c,t){
  if(phase!=='ready'||!latest)return null;
  if(!context(c)){abort('native-view-changed-outside-owned-step',t);return null}
  if(t-startedAt>LIMITS.gestureMs){abort('gesture-deadline-before-next-exact-step',t);return null}
  const final=!!finalTarget,target=finalTarget??latest,step=stepToward(c.a.view,target,bound);
  if(step?.reached){if(final)end('complete','exact current target already reached',t);return null}
  if(!step){if(final)abort('no-admissible-residual-step',t);return null}
  if(steps.length>=LIMITS.totalSteps){if(final)abort('bounded-final-step-budget-exhausted',t);return null}
  if(!final&&(liveCount>=LIMITS.liveSteps||t-lastAt<LIMITS.stepIntervalMs||(!target.meaningful&&steps.length===0)||Math.hypot(...step.pan)<12&&Math.abs(step.zoom-1)<.04))return null;
  return{...step,final,source:stamp(c.a),sourcePoseKey:poseKey(c.a.view)};
 }
 function sent(id,step,t){
  if(phase!=='ready'||!Number.isSafeInteger(id)||steps.length>=LIMITS.totalSteps||t-startedAt>LIMITS.gestureMs)return abort('step-send-contract',t);
  const r={request_id:id,final:step.final,sentAt:t,source:step.source,sourcePoseKey:step.sourcePoseKey,pan:step.pan,zoom:step.zoom,expected:step.expected,target:step.target,reachesTarget:step.reachesTarget};
  steps.push(clone(r));if(!step.final)liveCount++;lastAt=t;phase='awaiting-ack';return true;
 }
 function ack(packet,a,t){
  if(phase!=='awaiting-ack')return false;
  const r=steps.at(-1);
  if(packet?.request_id!==r.request_id||packet.session!==session||packet.accepted!==true||!a?.active||a.session!==session||!Number.isSafeInteger(a.sequence)||a.sequence<=r.source.sequence||!unchangedLayout(base,a.view))return abort('native-exact-ack-rejected-or-absent',t);
  if(!targetClose(a.view,r.expected))return abort('native-camera-result-differs-from-bounded-target',t);
  if(poseKey(a.view)===r.sourcePoseKey)return abort('native-camera-no-progress',t);
  r.ack={...stamp(a),request_id:packet.request_id,at:t,poseKey:poseKey(a.view),renderKey:renderKey(a.view),focus:a.view.focus.slice(),size:a.view.orthographic_size};
  phase='awaiting-frame';return true;
 }
 function frame(c,t){
  if(phase!=='awaiting-frame')return false;
  const r=steps.at(-1),a=c?.a,q=c?.r;
  if(!context(c))return abort('native-camera-ownership-lost-awaiting-frame',t);
  if(!a||!q?.actualFrame||q.error||!c.canvas?.isConnected||c.canvas.style.visibility!=='visible'||!equal(stamp(a),stamp(q))||q.sequence<r.ack.sequence||!q.actualCamera||poseKey(a.view)!==r.ack.poseKey||renderKey(q.actualCamera)!==r.ack.renderKey||!finite(q.drawCommittedAt)||q.drawCommittedAt<r.ack.at||q.drawCommittedAt>t)return false;
  r.frame={...stamp(q),drawCommittedAt:q.drawCommittedAt,observedAt:t,commitDelayMs:q.drawCommittedAt-r.sentAt,finalReleaseToCommitMs:finalReleasedAt!==null&&q.drawCommittedAt>=finalReleasedAt?q.drawCommittedAt-finalReleasedAt:null};
  anchor=clone(a.view);phase='ready';
  if(finalTarget&&targetClose(anchor,finalTarget))end('complete','exact final native view and committed frame',t);
  else if(t-startedAt>LIMITS.gestureMs)abort('gesture-deadline-before-residual-final-target',t);
  return true;
 }
 function deadline(t){
  if(terminal())return;
  // Final already sent within lifetime may confirm afterwards, but never
  // dispatch residual/new work after the original gesture deadline.
  if(t-startedAt>LIMITS.gestureMs&&!(finalTarget&&(phase==='awaiting-ack'||phase==='awaiting-frame')))abort('gesture-deadline-no-final-request',t);
 }
 return{context,intent,propose,sent,ack,frame,deadline,abort,terminal,phase:()=>phase,read:()=>clone({profile:LIVE_PROFILE,serial,epoch,session,startedAt,phase,reason,endedAt,baseView:base,latestTarget:latest,finalTarget,finalReleasedAt,steps,liveCount,limits:LIMITS,finalConfirmed:phase==='complete',nativeMutation:'camera only',sourceFrozen:false})};
}
