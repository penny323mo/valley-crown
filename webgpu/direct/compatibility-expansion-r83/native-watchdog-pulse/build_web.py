from pathlib import Path
d=Path(__file__).resolve().parent
base=Path('/tmp/vc-r81-prep/four-combined-web')
def rep(s,a,b):
 assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
for name in ['r77-startup-admission.mjs','r58-four-hd-integrate.mjs','r58-four-hd-scene.mjs','boot.template.mjs']:
 p=base/name if name=='boot.template.mjs' else base/'web-overlay/runtime'/name
 s=p.read_text().replace('R77','R83').replace('r77','r83').replace('vc-r83-four-live-intent-transition/1','vc-r83-four-watchdog-pulse-transition/1').replace('vc-r83-atomic-frozen-visible-scene/1','vc-r83-pulse-ack-frozen-visible-scene/1')
 if name=='r77-startup-admission.mjs':
  s=rep(s,"[HOST,'ValleyCrownR69StartupLeaseBridge'","[HOST,'ValleyCrownR77StartupLeaseBridge','ValleyCrownR69StartupLeaseBridge'")
  s=rep(s,"typeof t.actual_watchdog_always_mode!=='boolean'","typeof t.actual_watchdog_process_live!=='boolean'||!I(t.actual_watchdog_last_pulse_ms)||typeof t.actual_watchdog_always_mode!=='boolean'")
  s=rep(s,"return t.actual_watchdog_always_mode&&t.actual_watchdog_outside_frozen_subtree","return t.actual_watchdog_process_live&&t.actual_watchdog_last_pulse_ms>=0&&t.actual_watchdog_always_mode&&t.actual_watchdog_outside_frozen_subtree")
  s=rep(s,"lastPacketWall=-Infinity;const pending=new Map();","lastPacketWall=-Infinity,acceptedFreezeNonce='';const pending=new Map();")
  s=rep(s,"serial=0;inactive=true;lastPacketWall=-Infinity;}","serial=0;inactive=true;lastPacketWall=-Infinity;acceptedFreezeNonce='';}")
  s=rep(s,"   inactive=false;lastSeq=f.sequence;latest=f;lastPacketWall=performance.now();if(d.artReady)admittedFrames.add(f);","""   // An asynchronously frozen ACK is valid only for the exact outstanding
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
   inactive=false;lastSeq=f.sequence;latest=f;lastPacketWall=performance.now();if(d.artReady)admittedFrames.add(f);""")
  s=rep(s,"const timer=setTimeout(()=>{pending.delete(q.request_id);reject(Error('R61 native reply timeout'));},1100);","const timer=setTimeout(()=>{pending.delete(q.request_id);reject(Error('R61 native reply timeout'));},q.type==='startup_prepare'?3500:1100);")
  s=rep(s,"pending.set(q.request_id,{request:q,resolve:p=>","pending.set(q.request_id,{request:q,sentAt:performance.now(),resolve:p=>")
  s=rep(s," function startupCancel(){",""" function abandonStartupIntent(){
  // If native receives a later pulse ACK after abandonment, receive() above
  // denies the actual frozen ACK and native restores itself.
  for(const [id,p] of pending.entries())if(p.request.type==='startup_prepare'){pending.delete(id);p.reject?.(Error('R83 explicit startup intent abandoned'));}
 }
 function startupCancel(){""")
  s=rep(s,"const client={userOptIn,startupPrepare,startupCommit,startupCancel,","const client={userOptIn,startupPrepare,startupCommit,startupCancel,abandonStartupIntent,")
 if name=='r58-four-hd-integrate.mjs':
  s=rep(s," const frozen=armed?.snapshot,t=frozen?.startup_transition;"," const frozen=armed?.snapshot,t=frozen?.startup_transition,a=armed?.startup_watchdog_ack;")
  s=rep(s,"if(!armed?.accepted||t?.state!=='preparing'","if(!armed?.accepted||a?.actual_process_callback!==true||a.accepted_pulse<=a.request_pulse||a.accepted_pulse!==t?.actual_watchdog_pulses||armed?.startup_eligibility?.watchdog_post_intent_native_process_pulse!==true||t?.state!=='preparing'")
  s=rep(s,"actualNativeFreeze:t,nativeRetained:true","actualNativeFreeze:t,actualNativeWatchdogAck:a,nativeRetained:true")
  s=rep(s,"  try{\n   const last=client.snapshot;","  try{\n   client.abandonStartupIntent();\n   const last=client.snapshot;")
  # If hidden while initial asynchronous intent is outstanding, browser host
  # rejects actual freeze ACK; root can close overlay directly on visibility.
  # Existing listener is installed after setup; no closure before initialized.
 if name=='boot.template.mjs':
  s=rep(s,"startup_eligibility:p.startup_eligibility??null,tick:","startup_eligibility:p.startup_eligibility??null,startup_watchdog_ack:p.startup_watchdog_ack??null,tick:")
 (d/'web'/name.replace('r77','r83')).write_text(s)
