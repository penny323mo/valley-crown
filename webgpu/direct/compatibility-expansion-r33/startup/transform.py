#!/usr/bin/env python3
"""R33 startup handoff: authenticated held native game, no new authority."""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'exact source mismatch: {s.count(a)} {a[:110]}')
    return s.replace(a,b,1)

HELPER=r'''
// Startup and runtime recovery share the same native identity verifier.
// This classifier is read-only: neither branch presents a draw or issues a
// lifecycle command. Only the existing explicit trusted Resume path does so.
function r33FrozenNativeIdentity(s) {
 const n=s?.native_viewport_recovery;
 if(s?.active!==true||s.paused!==true||s.input_allowed!==false||s.hud?.lifecycle_state!=="paused"||
   !Number.isSafeInteger(s.session)||s.session<=0||!Number.isSafeInteger(s.tick)||s.tick<0||!Number.isSafeInteger(s.sequence)||s.sequence<0||
   n?.profile!=="r29-viewport-safe-resume-v1"||n.hold!==false||n.actual_paused!==true||n.actual_tick!==s.tick||
   n.actual_native_battle_attached!==true||n.actual_viewport_disable_3d!==true||n.actual_old_battle_fallback_forbidden!==true||
   n.automatic_save!==false||n.automatic_return!==false||typeof n.actual_model_identity!=="string"||!/^[-]?\d+$/.test(n.actual_model_identity)||n.actual_model_identity==="0"||
   !Number.isSafeInteger(n.generation)||n.generation<0)return null;
 return Object.freeze({session:s.session,tick:s.tick,sequence:s.sequence,model_identity:n.actual_model_identity,nativeGeneration:n.generation});
}
function r33StartupRoute(s,g,f,verifyHeld){
 const h=verifyHeld(s),n=s?.native_viewport_recovery;
 if(!f||s?.active!==true||s.session!==f.session||s.tick!==f.tick||s.sequence<f.sequence||n?.actual_model_identity!==f.model_identity||
    n?.profile!=="r29-viewport-safe-resume-v1"||n.actual_viewport_disable_3d!==true||n.actual_native_battle_attached!==true||
    n.actual_old_battle_fallback_forbidden!==true||n.automatic_save!==false||n.automatic_return!==false||s.paused!==true||s.input_allowed!==false)return {kind:"invalid"};
 if(n.hold===true){
  if(!h||h.generation<=f.nativeGeneration||h.challenge_sequence<f.sequence)return {kind:"held-await-native"};
  const k=g?.heldRecoveryState;
  if(g?.nativeFallback===true)return {kind:"held-fallback",h};
  const match=k?.active===true&&k.session===h.session&&k.tick===h.tick&&k.model_identity===h.model_identity&&k.generation===h.generation&&k.challenge_sequence===h.challenge_sequence;
  return {kind:match?"held-same":"held-await-renderer",h};
 }
 if(n.hold!==false||s.hud?.lifecycle_state!=="paused")return {kind:"invalid"};
 // The validated native bridge publishes enabled, visible, connected buttons.
 // Never route a generated recovery token through the ordinary Resume lane.
 const tokens=s.hud.lifecycle_commands?.filter(r=>r.action==="resume"&&typeof r.token==="string"&&/^lifecycle:[-]?\d+$/.test(r.token)&&typeof r.label==="string"&&r.label.length>0&&Array.isArray(r.rect)&&r.rect.length===4&&r.rect.every(Number.isFinite)&&r.rect[2]>0&&r.rect[3]>0)??[];
 return {kind:tokens.length===1?"ordinary":"unavailable",token:tokens.length===1?tokens[0].token:null};
}
function r33StartupMayComplete(p,ack,startupGeneration){
 return !!p&&p.startupGeneration===startupGeneration&&ack?.accepted===true&&ack.rendererReleased===true&&ack.session===p.session&&ack.model_identity===p.model_identity&&ack.heldTick===p.tick&&ack.generation>=p.generation&&ack.sequence>=p.challenge_sequence&&ack.tick>=p.tick;
}
'''
def transform_launch(s):
    s=once(s,'const errors=[],replies=[],requests=[],events=[],passive=[],actualStartupStages=[];', '''let startupRecoveryPending=null;
const startupDiagnostics=[];
const errors=[],replies=[],requests=[],events=[],passive=[],actualStartupStages=[];''')
    s=once(s,'function fail(e){if(fatal){error(e);return;}error(e);fatal=true;', '''function fail(e){if(fatal){error(e);return;}if(loading||startupRecoveryPending)r33RecordStartup("failure-before-cleanup",{error:String(e?.message??e)});error(e);fatal=true;startupRecoveryPending=null;''')
    s=once(s,'function r30PaintResume(){\n const c=r30CurrentRecovery();r30Panel.hidden=!c.active;\n if(!c.active)return;', '''function r30PaintResume(){
 const c=r30CurrentRecovery();r30Panel.hidden=!c.active||loading;
 if(r30Panel.hidden)return;''')
    s=once(s,' if(accepted){nativeMenuPending=false;nativeMenuSawPaused=false;nativeMenuBadge.hidden=true;overlay("",false);}', ''' if(accepted){
  if(startupRecoveryPending){
   if(!r33StartupMayComplete(startupRecoveryPending,r30ResumeLastAck,startGeneration)){fail(Error("Actual startup recovery release identity mismatch"));return;}
   r33RecordStartup("same-native-explicit-startup-resume-released",{ack:r30ResumeLastAck});
   startupRecoveryPending=null;ownedPause=null;loading=false;started=true;
   log("actual-new-static-game-ready",{session:h.session,ownedPause:false,scope:"Timber4 compatibility",backend:"webgl2",actualExplicitStartupRecoveryResume:true,request_id:p.request_id});
  }
  nativeMenuPending=false;nativeMenuSawPaused=false;nativeMenuBadge.hidden=true;overlay("",false);
 }''')
    # Startup panel does not become interactive under loader.
    s=once(s,' if(!ev.isTrusted||r30ResumePending||r30ResumeButton.disabled||r30Panel.hidden)return;', ''' if(!ev.isTrusted||loading||r30ResumePending||r30ResumeButton.disabled||r30Panel.hidden)return;''')
    s=once(s,' if(!ev.isTrusted||r30ResumePending||r30Panel.hidden||r30NativeMenuButton.disabled)return;', ''' if(!ev.isTrusted||loading||r30ResumePending||r30Panel.hidden||r30NativeMenuButton.disabled)return;''')
    s=once(s,'const local=(rel="")=>new URL(rel,assetBase).href;\nasync function begin(s)', '''const local=(rel="")=>new URL(rel,assetBase).href;
'''+HELPER+r'''
function r33RecordStartup(stage,extra={}){
 // Capture the actual wire tokens and hold provenance before cleanup can
 // dispose the game or invalidate native draw state. No command dispatch.
 const n=client.snapshot,d=game?.displayedSnapshot,e=game?.evidence,h=n?.native_viewport_recovery,g=game?.heldRecoveryState;
 const x={stage,session:n?.session??null,tick:n?.tick??null,sequence:n?.sequence??null,paused:n?.paused??null,input_allowed:n?.input_allowed??null,lifecycle:n?.hud?.lifecycle_state??null,
  actualLifecycleTokens:(n?.hud?.lifecycle_commands??[]).map(r=>({action:r.action,token:r.token,label:r.label,rect:r.rect})),
  actualHold:h?{...h}:null,actualRendererHeld:g?{...g}:null,actualNativeFallback:game?.nativeFallback??null,
  actualDisplayed:d?{session:d.session,tick:d.tick,sequence:d.sequence}:null,actualFrame:e?{session:e.session,sequence:e.sequence,status:e.status,backend:e.actual_backend,missing:e.missing?.slice(0,12)??null}:null,
  actualLease:drawLease.recoveryReceipt(),hostDrawState:host.native_draw_state,hostHeartbeat:host.native_draw_heartbeat,...extra};
 bounded(startupDiagnostics,x,16);log("actual-r33-startup-diagnostic",x);return x;
}
async function begin(s)''')
    s=once(s,'loading=true;actualStartupStages.length=0;ownedPause=null;', '''loading=true;actualStartupStages.length=0;startupDiagnostics.length=0;startupRecoveryPending=null;ownedPause=null;''')
    s=once(s,'const frozenSignature=signature(current),frozenTick=current.tick;', '''const frozenIdentity=r33FrozenNativeIdentity(current);
 if(!frozenIdentity){r33RecordStartup("freeze-native-identity-unavailable");throw Error("Actual frozen native model identity unavailable");}
 const frozenSignature=signature(current),frozenTick=current.tick;
 r33RecordStartup("frozen-native-loading",{frozenIdentity,openingKind});''')
    a=s.index(' const frameWaitStart=performance.now();\n const matched=await wait(')
    b=s.index('\n // Cold Continue or user-existing pause remains paused;',a)
    s=s[:a]+r''' const classify=()=>r33StartupRoute(client.snapshot,game,frozenIdentity,r30RecoveryVerifier.heldRecoveryIdentity);
 const assertFrozen=()=>{
  const q=client.snapshot;
  if(generation!==startGeneration||fatal||!eligible(q)||signature(q)!==frozenSignature)throw Error("Actual frozen native startup state changed");
  if(ownedPause&&(openingKind!=="new"||ownedPause.session!==sid||ownedPause.generation!==generation||ownedPause.signature!==frozenSignature))throw Error("Loading pause ownership no longer exact");
 };
 async function handoffHeld(stage){
  r33RecordStartup(stage,{frozenIdentity,openingKind,route:classify()});
  // A published native challenge may precede the renderer's held-state
  // adoption. The owned game is already attached; wait for exact identity.
  await wait(()=>{if(generation!==startGeneration||fatal||game?.nativeFallback===true)throw Error("Actual held startup renderer unavailable");const r=classify();if(r.kind==="invalid"||r.kind==="unavailable"||r.kind==="ordinary"||r.kind==="held-fallback")throw Error("Actual startup hold identity changed");return r.kind==="held-same"&&r;},15000);
  assertFrozen();
  const final=classify();
  if(final.kind!=="held-same"||gameSession!==sid)throw Error("Actual held startup identity no longer exact");
  startupRecoveryPending=Object.freeze({...final.h,openingKind,startupGeneration:generation,ownedLoadingPause:!!ownedPause});
  // Ownership of the ordinary pause is no longer actionable. The active
  // renderer hold superseded it; the real generation-bound button owns Resume.
  ownedPause=null;loading=false;overlay("",false);
  r33RecordStartup("startup-recovery-pending",{startupRecoveryPending});
  r30PaintResume();
 }
 const heldRoute=r=>["held-same","held-await-native","held-await-renderer"].includes(r.kind);
 const frameWaitStart=performance.now();
 const matched=await wait(()=>{
  if(generation!==startGeneration||fatal||game?.nativeFallback===true)throw Error("Actual startup renderer unavailable");
  const n=client.snapshot,d=game?.displayedSnapshot,e=game?.evidence,r=classify();
  if(heldRoute(r))return {held:true}; // existing held renderer owns its GPU completion
  if(r.kind==="held-fallback"||r.kind==="invalid")throw Error("Actual startup native pause identity invalid");
  return n?.active&&n.session===sid&&n.tick===frozenTick&&n.hud.lifecycle_state==="paused"&&d?.session===sid&&d.sequence===n.sequence&&d.tick===n.tick&&e?.session===sid&&e.sequence===d.sequence&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&Array.isArray(e.missing)&&e.missing.length===0&&e.actual_backend==="webgl2"&&{held:false,e};
 },150000);
 if(matched.held){await handoffHeld("held-before-ordinary-frame");return;}
 startupStage({stage:"wait_actual_matched_snapshot",duration_ms:Math.round(performance.now()-frameWaitStart),ok:true});
 const fenceStart=performance.now(),gpu=await game.firstFrameEvidence();
 const firstFrameOK=gpu.actual_backend==="webgl2"&&gpu.webgl2_context_confirmed===true&&!gpu.device_lost&&gpu.uncaptured_errors?.length===0;
 startupStage({stage:"actual_first_frame_completion",duration_ms:Math.round(performance.now()-fenceStart),ok:firstFrameOK});
 r33RecordStartup("ordinary-frame-completion",{frozenIdentity,openingKind,gpu,matchedSequence:matched.e.sequence,route:classify()});
 assertFrozen();if(!firstFrameOK)throw Error("Actual new GPU frame not admitted");
 log("actual-matched-compatibility-visible-frame",{session:sid,tick:frozenTick,sequence:matched.e.sequence,backend:gpu.actual_backend,webgl2_context_confirmed:true,public:false});
 const route=classify();
 if(heldRoute(route)){await handoffHeld("held-after-ordinary-frame");return;}
 if(route.kind!=="ordinary")throw Error("Actual ordinary Resume unavailable and no verified same-native hold");
 if(ownedPause){
  const before=client.snapshot;
  r33RecordStartup("before-exact-owned-ordinary-resume",{route});
  // One ordinary Resume attempt only. A native hold can race the validated
  // visible token inside the bridge. Never retry or synthesize a token.
  let reply;
  try{reply=await sendLifecycle("resume",sid);}
  catch(e){
   const after=classify();r33RecordStartup("ordinary-resume-rejected",{error:String(e?.message??e),route:after});
   if(heldRoute(after)){await handoffHeld("hold-after-ordinary-resume-rejection");return;}
   throw e;
  }
  const resumed=await wait(()=>{const q=client.snapshot;return q?.active&&q.session===sid&&q.sequence>before.sequence&&q.hud.lifecycle_state==="battle"&&q.input_allowed&&q;});
  if(reply.accepted!==true)throw Error("Actual owned Resume refused");log("actual-owned-resume",{session:sid,tick:resumed.tick,request_id:reply.request_id});ownedPause=null;
 }''' +s[b:]
    # Native fallback remains explicit and cannot mark startup ready.
    s=once(s,'if(!s?.active){r30ClearResumePending();r30ResumeLastRequest=null;r30ResumeLastAck=null;}','if(!s?.active){r30ClearResumePending();r30ResumeLastRequest=null;r30ResumeLastAck=null;startupRecoveryPending=null;}')
    s=once(s,'if(game.nativeFallback&&game.nativeFallbackReady&&game.heldRecoveryState?.active!==true){if(!revealSafe(s))','if(game.nativeFallback&&game.nativeFallbackReady&&game.heldRecoveryState?.active!==true){if(startupRecoveryPending){r33RecordStartup("startup-held-native-menu-or-fallback");startupRecoveryPending=null;}if(!revealSafe(s))')
    # Expose exact diagnostic state in all the read-only health pathways.
    assert s.count('started,loading,fatal,message,errors')==2
    s=s.replace('started,loading,fatal,message,errors','started,loading,fatal,message,errors,startupRecoveryPending,startupDiagnostics')
    s=once(s,'started,loading,fatal,message,recoveryResume:r30ReadRecovery()','started,loading,fatal,message,startupRecoveryPending,startupDiagnostics,recoveryResume:r30ReadRecovery()')
    return s

if __name__=='__main__':
    from pathlib import Path
    import argparse
    a=argparse.ArgumentParser();a.add_argument('source');a.add_argument('dest');q=a.parse_args()
    Path(q.dest).write_text(transform_launch(Path(q.source).read_text()))
