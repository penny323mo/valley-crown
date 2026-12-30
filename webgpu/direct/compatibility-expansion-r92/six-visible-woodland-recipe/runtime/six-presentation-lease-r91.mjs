/** Separate native-3D-only lease. No command/gesture authorization and no
 * changes to the 700ms physical input freshness policy. Same-page GPU fence
 * attestation does not claim compositor scanout, hardware or native pixels. */
export const LEASE_PROFILE='vc-r90-six-native-3d-lease/1';
const WIRE='vc-r90-six-presentation-lease/1',FRESH=700,ACK=900,RENEW=500;
const same=(a,b)=>!!a&&!!b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
const stamp=p=>p?{session:p.session,sequence:p.sequence,tick:p.tick}:null;
export function createSixPresentationLease({target,getContext,getCallback,onRestored,onFault}){
 const now=()=>target.performance.now();let status=null,packet=null,received=0,unknownActive=false,serial=0,pending=null,checking=false,releaseWanted=null,disabledForAttempt=false,attemptEpoch=null,lastProof=null,lastAttemptAt=-Infinity,lastRenewAt=-Infinity,lastAck=null,lastReason='waiting-native-lease-capability',generation=0;
 const history=[];function note(v){history.push({at:now(),...v});if(history.length>24)history.shift();}
 function active(){return status?.state==='active'&&status.actual_viewport_disable_3d===true&&status.native_changed_3d===true;}
 function retainsVisual(){return unknownActive||active()||pending?.type==='lease_activate'||pending?.type==='lease_release'&&pending.wasActive;}
 function resetAttempt(epoch){if(attemptEpoch!==epoch){attemptEpoch=epoch;disabledForAttempt=false;releaseWanted=null;lastProof=null;checking=false;generation++;}}
 function observe(raw,ack){
  const p=raw?.presentation_lease_six,o=p?.offer,previous=status;
  const priorMayHaveDisabled=unknownActive||active()||pending?.type==='lease_activate'||pending?.type==='lease_release'&&pending.wasActive;
  const restore=p?.last_actual_restore;
  const matchedRestore=!!(priorMayHaveDisabled&&previous?.lease_id&&restore?.actual_saved_viewport_restored===true&&restore.actual_prior_disable_3d===false&&restore.lease_id===previous.lease_id&&restore.lease_session===previous.lease_session&&restore.lease_model_instance===previous.lease_model_instance);
  if(!raw?.active){
   if(p?.schema===LEASE_PROFILE&&p.state==='native'&&p.native_changed_3d===false&&(matchedRestore||!priorMayHaveDisabled)){
    packet=null;status=p;pending=null;unknownActive=false;generation++;disabledForAttempt=true;releaseWanted=null;lastReason='native-inactive-explicit-restoration';onRestored?.(lastReason);return;
   }
   if(priorMayHaveDisabled){unknownActive=true;requestRelease('native capability disappeared before explicit restore');return;}
   packet=null;status=null;generation++;return;
  }
  if(p?.schema!==LEASE_PROFILE||!['native','armed','active'].includes(p.state)){
   // Preserve last actual lease identity for release and stale shield, never
   // treat a missing/malformed active packet as native restoration.
   if(priorMayHaveDisabled){unknownActive=true;requestRelease('missing-native-lease-status-await-restore');return;}
   packet=null;status=null;generation++;return;
  }
  if(p.state==='active'&&(!p.native_changed_3d||!p.actual_viewport_disable_3d||p.lease_session!==raw.session||typeof p.lease_model_instance!=='string')){
   unknownActive=priorMayHaveDisabled;requestRelease('invalid-native-active-status');return;
  }
  if(p.state==='native'&&priorMayHaveDisabled){
   // A real restore of saved viewport is required after an observed active
   // lease. If activation was rejected before any observed disable, an
   // explicit current viewport present and enabled also safely suffices.
   const noObservedDisable=previous?.state==='armed'&&pending?.type==='lease_activate'&&ack?.accepted===false&&p.actual_viewport_present===true&&p.actual_viewport_disable_3d===false&&p.native_changed_3d===false;
   if(!matchedRestore&&!noObservedDisable){unknownActive=true;requestRelease('native restore identity not established');return;}
   unknownActive=false;
  }else if(p.state==='active')unknownActive=false;
  if(packet&&packet.session!==raw.session){serial=0;generation++;pending=null;disabledForAttempt=true;releaseWanted=null;}
  packet=stamp(raw);received=now();status={...p,offer:o&&same(o,raw)?{...o}:null};
  if(ack&&ack.schema===WIRE&&pending&&ack.lease_request_id===pending.id&&ack.session===raw.session){
   const sent=pending;pending=null;lastAck={...ack,type:sent.type};note({type:sent.type,accepted:ack.accepted,reason:ack.reason,state:p.state,actualViewportDisable3d:p.actual_viewport_disable_3d});
   if(!ack.accepted){disabledForAttempt=true;releaseWanted=p.state!=='native'?'lease-request-rejected':null;lastReason=ack.reason;}
   else if(sent.type==='lease_activate'||sent.type==='lease_renew'){lastRenewAt=now();lastReason=ack.reason;}
  }
  if(p.state==='native'&&p.actual_viewport_disable_3d===false&&p.native_changed_3d===false&&(previous?.state!=='native'||releaseWanted)){
   const why=releaseWanted??p.reason;releaseWanted=null;pending=null;disabledForAttempt=true;generation++;lastReason=why;onRestored?.(why);
  }
 }
 function send(type,offer=null,proof=null){
  if(pending||!packet||typeof getCallback()!=='function')return false;
  const model=offer?.model_instance??status?.lease_model_instance;if(typeof model!=='string'||!model)return false;
  const q={schema:WIRE,type,request_id:++serial,session:packet.session,model_instance:model,lease_id:type==='lease_acquire'?'':status?.lease_id??''};
  if(type!=='lease_release'){if(!offer||!proof)return false;Object.assign(q,{sequence:offer.sequence,tick:offer.tick,token:offer.token,frame:proof});}
  if(type==='lease_activate')q.overlay_visible=true;
  pending={id:q.request_id,type,at:now(),wasActive:active()};lastAttemptAt=now();note({type,sequence:offer?.sequence??null,phase:'sent'});
  try{getCallback()(JSON.stringify(q));return true;}catch(e){pending=null;disabledForAttempt=true;releaseWanted='lease-transport-fault';lastReason=String(e);return false;}
 }
 function requestRelease(why){disabledForAttempt=true;releaseWanted=why;generation++;lastReason=why;}
 function tick(){
  const c=getContext();if(c?.epoch!==null&&c?.epoch!==undefined)resetAttempt(c.epoch);
  if(pending&&now()-pending.at>ACK){disabledForAttempt=true;releaseWanted='lease-ack-timeout';lastReason=releaseWanted;/* native watchdog owns unknown result; status packet must resolve first */}
  if(!c||!c.scene||!c.canvas?.isConnected||target.document.hidden||c.closing||c.fault){if(status?.state==='active'||status?.state==='armed'||pending?.type==='lease_activate')requestRelease('preview-no-longer-safe');}
  if(releaseWanted){
   if(!unknownActive&&status?.state==='native'&&status.actual_viewport_disable_3d===false&&!pending){const why=releaseWanted;releaseWanted=null;onRestored?.(why);return;}
   if(!pending&&status?.state!=='native'&&status?.lease_id)send('lease_release');
   return;
  }
  if(!c||!status||disabledForAttempt||pending||checking||!packet||target.document.hidden)return;
  if(active()&&(now()-received>FRESH||now()-lastRenewAt>1200))return requestRelease('no-current-frame-renewal');
  const r=c.projection,o=status.offer;
  if(!o||!same(packet,r)||!same(o,r)||!r?.actualFrame||!r.interactiveScope||r.missingCount!==0||!same(c.native,r)||now()-received>FRESH||c.canvas.style.visibility!=='visible'||!c.canvas.width||!c.canvas.height)return;
  if(status.state==='native'&&status.actual_viewport_disable_3d!==false||status.state==='armed'&&status.actual_viewport_disable_3d!==false)return;
  if(status.state==='active'&&now()-lastRenewAt<RENEW||status.ack_frame_sequence&&r.sequence<=status.ack_frame_sequence||now()-lastAttemptAt<180)return;
  const t=now(),epoch=c.epoch,g=generation,offer={...o};checking=true;
  c.scene.proveLeaseGpuFrame(r).then(proof=>{
   const live=getContext();checking=false;if(g!==generation||disabledForAttempt||pending||releaseWanted||!live||live.epoch!==epoch)return;
   if(!same(packet,offer)||!same(live.native,offer)||!same(live.projection,offer)||!same(live.projection,r)||!live.projection.actualFrame||!live.projection.interactiveScope||live.canvas.style.visibility!=='visible'||target.document.hidden||now()-received>FRESH||now()-t>FRESH){lastReason='GPU proof no longer current';return;}
   lastProof={...proof,witnessAt:now()};const type=status.state==='native'?'lease_acquire':status.state==='armed'?'lease_activate':'lease_renew';
   send(type,offer,proof);
  }).catch(e=>{checking=false;lastReason=String(e);if(active())requestRelease('GPU-frame-proof-failed');else if(status?.state==='armed')requestRelease('arm-second-proof-failed');});
 }
 function detached(){generation++;unknownActive=false;status=null;packet=null;pending=null;releaseWanted=null;disabledForAttempt=true;lastReason='native detach; fallback not asserted by JS';}
 return {observe,tick,requestRelease,retainsVisual,active,detached,read(){return {profile:LEASE_PROFILE,state:status?.state??'no-native-capability',actualNativeViewportDisable3d:status?.actual_viewport_disable_3d??null,actualNativeChanged3d:status?.native_changed_3d??null,nativeStatusUncertain:unknownActive,lastAck,lastProof,lastReason,releaseWanted,pending:pending?{...pending}:null,currentNative:packet,history:history.slice(),frameAttestationNotNativePixelVerification:true,nativeSimulationMutation:false,physicalInputFreshnessUnchanged700ms:true};}};
}
