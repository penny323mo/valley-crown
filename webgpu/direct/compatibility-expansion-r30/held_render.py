"""R30 genuine matched held-frame draw, WebGL2 only.
Source changes applied to exact R29 and a qualified matching R29 native
recovery challenge pack, never to the ordinary production/native-only route."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R30 held anchor {s.count(a)} {a[:100]}')
 return s.replace(a,b,1)

GATE=r'''
// One real WebGL2 fence for software ordinary frames, plus one real fence for
// all held recovery frames (hardware normal rendering remains unchanged).
// A handle is generation/session/tick/sequence-bound at actual submission,
// not constructed later from whatever native snapshot now happens to exist.
export function createR29SoftwareFrameGate(gl,enabled){
 let fence=null,fault=null,submitted=0,polls=0,deferred=0,completed=0,lastCompleteWall=null,pendingFrame=null,lastCompletedFrame=null;
 const active=enabled===true,nat=x=>Number.isSafeInteger(x)&&x>=0,pos=x=>nat(x)&&x>0;
 function fail(reason){fault=reason;lastCompletedFrame=null;return 'fault';}
 function state(){
  if(fault)return 'fault';
  if(!fence)return 'ready';
  try{
   ++polls;const q=gl.clientWaitSync(fence,0,0);
   if(q===gl.TIMEOUT_EXPIRED){deferred++;return 'pending';}
   if(q!==gl.ALREADY_SIGNALED&&q!==gl.CONDITION_SATISFIED)return fail('actual GPU fence wait failed');
   gl.deleteSync(fence);fence=null;completed++;lastCompleteWall=performance.now();
   lastCompletedFrame=pendingFrame===null?null:Object.freeze({...pendingFrame,completedWall:lastCompleteWall,actualGpuComplete:true});pendingFrame=null;
   return 'ready';
  }catch(e){return fail('actual GPU fence poll: '+String(e));}
 }
 function submittedFrame(recoveryFrame=null){
  if(!active&&recoveryFrame===null)return;
  if(fault||fence)throw Error('HOLD in-flight GPU frame gate');
  if(recoveryFrame!==null&&(!pos(recoveryFrame.generation)||!pos(recoveryFrame.session)||!nat(recoveryFrame.tick)||!nat(recoveryFrame.sequence)||!nat(recoveryFrame.visibilityEpoch)||recoveryFrame.visible!==true||!/^[-]?\d+$/.test(recoveryFrame.model_identity)||recoveryFrame.model_identity==='0'))throw Error('HOLD invalid held actual submission identity');
  try{
   fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);if(!fence)throw Error('no actual fence');
   pendingFrame=recoveryFrame===null?null:Object.freeze({...recoveryFrame,submission_id:submitted+1,submittedWall:performance.now()});
   lastCompletedFrame=null;
   gl.flush();submitted++;
  }catch(e){fail('actual GPU fence submit: '+String(e));throw Error(fault);}
 }
 function completion(){return lastCompletedFrame;}
 function dispose(){if(fence){try{gl.deleteSync(fence);}catch(_){}fence=null;}pendingFrame=null;lastCompletedFrame=null;}
 function receipt(){return {actualEnabled:active,actualFencePending:!!fence,actualGpuSubmissions:submitted,actualZeroWaitPolls:polls,actualPendingDeferrals:deferred,actualCompletedFences:completed,lastActualFenceCompleteWallMs:lastCompleteWall,actualPendingFrame:pendingFrame,actualLastCompletedFrame:lastCompletedFrame,actualFault:fault,oneInFlight:true,blockingWait:false,nativeSimulationMutation:false,heartbeatFromGate:false,hardwareNormalFenceUnchanged:true};}
 return {state,submittedFrame,completion,dispose,receipt};
}
'''

HELD=r'''
 // Private opt-in same native model, actual world held. This lane never
 // presents an ordinary heartbeat, dispatches input, or advances the model.
 let r30Held=null,r30Pending=null,r30LastAttempt=-Infinity,r30LastValid=-Infinity,r30VisibleEpoch=0;
 const r30VisibilityChanged=()=>{r30VisibleEpoch++;if(!document.hidden&&r30Held)r30LastValid=performance.now();};
 document.addEventListener('visibilitychange',r30VisibilityChanged);
 function r30CanvasVisible(){
  const css=getComputedStyle(view.canvas),rect=view.canvas.getBoundingClientRect();
  return !closed&&!nativeFallback&&!document.hidden&&document.visibilityState==='visible'&&!view.host.hidden&&!old.hidden&&view.canvas.isConnected&&css.visibility==='visible'&&css.display!=='none'&&rect.width>0&&rect.height>0;
 }
 function r30EqualIdentity(a,b){
  return !!a&&!!b&&a.generation===b.generation&&a.session===b.session&&a.model_identity===b.model_identity&&a.tick===b.tick&&a.challenge_sequence===b.challenge_sequence;
 }
 function r30ProcessHeld(s,now){
  old.style.pointerEvents='none';view.host.inert=true;
  const id=heldRecoveryIdentity(s);
  if(!id){
   // Native challenge may precede its own published sequence, or a trusted
   // Resume is already in transit. No tactical input or lease in either case.
   if(r30Held&&s?.active&&s.session===r30Held.session&&s.native_viewport_recovery?.actual_model_identity===r30Held.model_identity)return;
   return;
  }
  if(!r30EqualIdentity(r30Held,id)){
   const first=!r30Held;r30Held={...id,phase:'waiting_actual_frame',lastFrameReceipt:null};r30Pending=null;r30LastAttempt=-Infinity;r30LastValid=performance.now();
   old.style.pointerEvents='none';nativeCanvas.style.visibility='hidden';nativeCanvas.style.pointerEvents='none';
   if(first)onEvidence({kind:'actual-r30-held-render-admitted',...id,inputDisabled:s.input_allowed===false});
  }
  const health=scene.deviceHealth();
  if(health.lost||health.uncaptured.length){restore('actual-r30-held-device-fault');return;}
  const state=scene.gpuFrameState();
  if(state==='fault'){restore('actual-r30-held-fence-fault');return;}
  if(performance.now()-r30LastValid>15000&&r30CanvasVisible()){restore('actual-r30-held-no-valid-frame-timeout');return;}
  if(state==='pending')return;
  if(r30Pending){
   const p=r30Pending,done=scene.gpuFrameCompletion();r30Pending=null;
   const current=client.snapshot,currentId=heldRecoveryIdentity(current);
   const visible=r30CanvasVisible()&&r30VisibleEpoch===p.visibilityEpoch;
   if(done?.actualGpuComplete===true&&done.generation===id.generation&&done.session===id.session&&done.model_identity===id.model_identity&&done.tick===id.tick&&done.sequence===p.renderedHeld.sequence&&done.visibilityEpoch===p.visibilityEpoch&&r30EqualIdentity(id,currentId)&&r30EqualIdentity(id,heldRecoveryIdentity(p.renderedHeld))&&visible){
    const receipt=drawLease.presentRecovery({heldAtStart:p.heldAtStart,currentHeld:current,renderedHeld:p.renderedHeld,evidence:p.evidence,frameCompletion:done,visible});
    if(receipt){
     r30Held.phase='actual_frame_lease';r30Held.lastFrameReceipt=receipt;r30LastValid=performance.now();
     onEvidence({kind:'actual-r30-held-frame-recovery-lease',receipt,completion:done});
    }
   }
  }
  if(!r30CanvasVisible()||performance.now()-r30LastAttempt<650)return;
  // Actual candidate synchronization and visible draw only when the native
  // held identity is current, with one independent GPU fence regardless of
  // whether the normal hardware path uses any fence.
  const held=client.snapshot,heldId=heldRecoveryIdentity(held);
  if(!r30EqualIdentity(id,heldId)||latest?.session===held.session&&latest.sequence===held.sequence)return;
  const metadata=Object.freeze({...heldId,sequence:held.sequence,visibilityEpoch:r30VisibleEpoch,visible:true});
  r30LastAttempt=performance.now();
  try{
   const e=scene.sync(held,now,metadata);
   const after=performance.now();
   latest=e;displayedSnapshot=held;r28LastRender={kind:'held_recovery',session:held.session,sequence:held.sequence,tick:held.tick,wall:after,durationMs:after-r30LastAttempt,status:e.status};
   if(e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.session!==id.session||e.sequence!==held.sequence||e.missing?.length!==0){restore('actual-r30-held-current-art-not-admitted');return;}
   r30Pending={heldAtStart:held,renderedHeld:held,evidence:e,visibilityEpoch:r30VisibleEpoch};
   r30Held.phase='submitted_actual_frame';
   // Do not bind console state while held: all ordinary Three inputs are
   // disabled, and the explicit recovery overlay owns lifecycle actions.
  }catch(e){onEvidence({kind:'actual-r30-held-sync-fault',error:String(e)});restore('actual-r30-held-sync-fault');}
 }
 function r30ExplicitResume({reply,token,generation}={}){
  const h=r30Held,s=client.snapshot,n=s?.native_viewport_recovery;
  if(!h||nativeFallback||generation!==h.generation||typeof token!=='string'||!token.endsWith(':generation:'+h.generation)||reply?.accepted!==true||reply.reason!=='same_native_renderer_resume'||reply.session!==h.session||!Number.isSafeInteger(reply.request_id)||reply.request_id<=0||!reply.snapshot?.active||reply.snapshot.session!==h.session||reply.snapshot.native_viewport_recovery?.hold!==false||s?.active!==true||s.session!==h.session||s.paused!==false||s.input_allowed!==true||s.hud?.lifecycle_state!=='battle'||n?.profile!=='r29-viewport-safe-resume-v1'||n.hold!==false||n.actual_viewport_disable_3d!==true||n.actual_model_identity!==h.model_identity||s.tick<h.tick||s.sequence<h.challenge_sequence)throw Error('HOLD actual same native renderer resume not confirmed');
  r30Held=null;r30Pending=null;old.style.pointerEvents='';view.host.inert=false;latest=null;
  onEvidence({kind:'actual-r30-held-render-native-release',session:s.session,tick:s.tick,sequence:s.sequence,generation,request_id:reply.request_id,model_identity:h.model_identity});
  return true;
 }
'''

def transform_gate(s):
 if 'export function createR29SoftwareFrameGate' not in s or 'generation' in s:raise ValueError('require untouched R29 fence gate')
 return GATE

def transform_scene(s):
 s=once(s,"./compatibility-software-frame-gate-r29.mjs","./compatibility-software-frame-gate-r30.mjs")
 s=once(s,'gpuFrameState:()=>r29Gate.state(),gpuFrameDiagnostics:()=>r29Gate.receipt(),','gpuFrameState:()=>r29Gate.state(),gpuFrameCompletion:()=>r29Gate.completion(),gpuFrameDiagnostics:()=>r29Gate.receipt(),')
 s=once(s,'sync(s,now=performance.now()){','sync(s,now=performance.now(),r30HeldFrame=null){')
 # First actual renderer submit after state synchronization; animation never
 # invents a held-frame identity.
 s=once(s,'renderer.info.reset();renderer.render(scene,cam);r29Gate.submittedFrame();\n','renderer.info.reset();renderer.render(scene,cam);r29Gate.submittedFrame(r30HeldFrame);\n')
 return s

def transform_integrate(s):
 s=once(s,'import {createR15RenderProfiler}', 'import {heldRecoveryIdentity} from "./compatibility-native-recovery-host-r30.mjs";\nimport {createR15RenderProfiler}')
 s=once(s,'typeof drawLease.preload!=="function"))','typeof drawLease.preload!=="function"||typeof drawLease.presentRecovery!=="function"))')
 s=once(s,'r28Capture(reason);nativeFallback=true;', 'r28Capture(reason);r30Held=null;r30Pending=null;nativeFallback=true;')
 s=once(s,'n?.profile==="r268-viewport-safe-title-recovery-v1"&&n.hold===true','["r268-viewport-safe-title-recovery-v1","r29-viewport-safe-resume-v1"].includes(n?.profile)&&n.hold===true')
 # Insert after scene exists, so dispose/restore paths can clear held fields
 # declared earlier even when scene setup throws. Function declarations close
 # over scene and view; both are assigned before first RAF.
 a=' let r14Sync=null;const r15Profiler='
 s=once(s,a,HELD+a)
 s=once(s,'   // Native recovery is already authoritative.','''   // Actual new-profile watchdog hold is separate from normal input/render.
   if(s?.active&&s.native_viewport_recovery?.profile==="r29-viewport-safe-resume-v1"&&s.native_viewport_recovery.hold===true){r30ProcessHeld(s,now);return;}
   if(r30Held){
    if(!s?.active||s.session!==r30Held.session)restore("actual-r30-held-native-detached");
    // A released native snapshot must wait for the explicit accepted reply.
    return;
   }
   // Native recovery is already authoritative.''')
 s=once(s,'return {firstFrameEvidence:()=>scene.firstFrameEvidence(),','''return {get heldRecoveryState(){return r30Held?{active:true,...r30Held}:null;},showNativeRecoveryMenu(gesture){if(!gesture?.isTrusted||!r30Held||nativeFallback)return false;restore("actual-user-recovery-menu");return true;},firstFrameEvidence:()=>scene.firstFrameEvidence(),''')
 s=once(s,'resumeAfterActualNative(){if(safeViewportRecovery&&nativeFallback)', 'resumeAfterActualNative(accepted){if(r30Held)return r30ExplicitResume(accepted);if(safeViewportRecovery&&nativeFallback)')
 s=once(s,'window.removeEventListener("resize",resize);restore();','window.removeEventListener("resize",resize);document.removeEventListener("visibilitychange",r30VisibilityChanged);restore();')
 # Declare state before restore() can run in construction failure.
 a=' let r30Held=null,r30Pending=null,r30LastAttempt=-Infinity,r30LastValid=-Infinity,r30VisibleEpoch=0;\n'
 s=once(s,a,'')
 s=once(s,' let safeRecoveryEvidence=null;',' let safeRecoveryEvidence=null;\n'+a.rstrip())
 return s

def overlay(p):
 p=Path(p)/'runtime'
 return {'runtime/compatibility-software-frame-gate-r30.mjs':transform_gate((p/'compatibility-software-frame-gate-r29.mjs').read_text()).encode(),'runtime/compatibility-native-recovery-host-r30.mjs':Path(__file__).with_name('recovery_host_r30.mjs').read_bytes()}
