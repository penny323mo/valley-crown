"""R30 explicit verified held-frame same-native-session resume; source-only host patch."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R30 explicit resume exact anchor mismatch: "+a[:180])
    return s.replace(a,b,1)

# The R29 exact future-host verifier, embedded in the classic launcher scope so
# admission works before Engine startup and no extra async module load is needed.
VERIFIER=r'''
const r30RecoveryVerifier=(()=>{
 const PROFILE='r29-viewport-safe-resume-v1';
 const nat=n=>Number.isSafeInteger(n)&&n>=0;
 const pos=n=>nat(n)&&n>0;
 const model=x=>typeof x==='string'&&/^-?\d+$/.test(x)&&x!=='0';
 function heldRecoveryIdentity(s){
  const r=s?.native_viewport_recovery;
  if(s?.active!==true||s.paused!==true||s.input_allowed!==false||s.hud?.lifecycle_state!=='paused'||!pos(s.session)||!nat(s.tick)||!nat(s.sequence))return null;
  if(r?.profile!==PROFILE||r.hold!==true||r.actual_paused!==true||r.actual_native_battle_attached!==true||r.actual_viewport_disable_3d!==true||r.actual_old_battle_fallback_forbidden!==true||r.automatic_save!==false||r.automatic_return!==false||r.actual_tick!==s.tick||r.actual_hold_tick!==s.tick||!model(r.actual_model_identity)||!pos(r.generation)||!nat(r.challenge_sequence)||s.sequence<r.challenge_sequence)return null;
  return Object.freeze({generation:r.generation,session:s.session,model_identity:r.actual_model_identity,tick:s.tick,challenge_sequence:r.challenge_sequence});
 }
 const same=(a,b)=>!!a&&!!b&&a.generation===b.generation&&a.session===b.session&&a.model_identity===b.model_identity&&a.tick===b.tick&&a.challenge_sequence===b.challenge_sequence;
 function recoveryFrameReceipt({heldAtStart,currentHeld,renderedHeld,evidence,frameCompletion,actualLease,previousHeartbeat}){
  const a=heldRecoveryIdentity(heldAtStart),b=heldRecoveryIdentity(currentHeld),c=heldRecoveryIdentity(renderedHeld);
  if(!same(a,b)||!same(a,c)||!nat(previousHeartbeat))return null;
  if(!nat(renderedHeld.sequence)||renderedHeld.sequence<a.challenge_sequence||renderedHeld.sequence>currentHeld.sequence)return null;
  if(evidence?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence.session!==a.session||evidence.sequence!==renderedHeld.sequence||!Array.isArray(evidence.missing)||evidence.missing.length!==0||!['webgl2','webgpu'].includes(evidence.actual_backend))return null;
  if(frameCompletion?.actualGpuComplete!==true||frameCompletion.session!==a.session||frameCompletion.sequence!==renderedHeld.sequence||frameCompletion.visible!==true||frameCompletion.generation!==a.generation)return null;
  if(actualLease?.presented!==true||actualLease.visible!==true||actualLease.session!==a.session||actualLease.sequence!==renderedHeld.sequence||!pos(actualLease.heartbeat)||actualLease.heartbeat<=previousHeartbeat)return null;
  return Object.freeze({generation:a.generation,session:a.session,model_identity:a.model_identity,tick:a.tick,sequence:renderedHeld.sequence,heartbeat:actualLease.heartbeat});
 }
 function readyToken(s,receipt){
  const h=heldRecoveryIdentity(s),r=s?.native_viewport_recovery;
  if(!h||r.resume_ready!==true||!receipt||receipt.generation!==h.generation||receipt.session!==h.session||receipt.model_identity!==h.model_identity||receipt.tick!==h.tick||!nat(receipt.sequence)||receipt.sequence<h.challenge_sequence||receipt.sequence>s.sequence||!pos(receipt.heartbeat))return null;
  const rows=s.hud.lifecycle_commands?.filter(q=>q.action==='resume_external_renderer'&&typeof q.token==='string'&&q.token.endsWith(':generation:'+h.generation));
  return rows?.length===1?rows[0].token:null;
 }
 function explicitRecoveryResumeToken(s,receipt,gesture){return gesture?.isTrusted===true?readyToken(s,receipt):null;}
 return Object.freeze({heldRecoveryIdentity,recoveryFrameReceipt,readyToken,explicitRecoveryResumeToken});
})();
'''
LEASE=r'''
 // A held draw becomes a real visible lease only after the renderer's own
 // exact GPU fence completion. The heartbeat and wire receipt are committed
 // together synchronously, never on an uncompleted or hidden frame.
 const presentRecovery=({heldAtStart,currentHeld,renderedHeld,evidence,frameCompletion,visible})=>{
  if(closed||host.native_viewport_3d_profile!=="r29-viewport-safe-resume-v1"||visible!==true||document.visibilityState!=="visible"||currentHeld!==readCurrent()||!Number.isSafeInteger(frameCompletion?.submission_id)||frameCompletion.submission_id<1)return null;
  const h=r30RecoveryVerifier.heldRecoveryIdentity(currentHeld);
  if(!h||(lastSession&&lastSession!==h.session))return null;
  if(lastRecoverySubmission&&lastRecoverySubmission.session===h.session&&frameCompletion.submission_id<=lastRecoverySubmission.id)return null;
  const previousHeartbeat=host.native_draw_heartbeat,heartbeat=previousHeartbeat+1;
  if(!Number.isSafeInteger(heartbeat))return null;
  const actualLease={presented:true,visible:true,session:h.session,sequence:renderedHeld?.sequence,heartbeat};
  const receipt=r30RecoveryVerifier.recoveryFrameReceipt({heldAtStart,currentHeld,renderedHeld,evidence,frameCompletion,actualLease,previousHeartbeat});
  if(!receipt)return null;
  lastSession=h.session;lastRecoverySubmission={session:h.session,id:frameCompletion.submission_id};
  host.native_draw_session=h.session;host.native_draw_heartbeat=heartbeat;host.native_draw_state="presented";host.native_recovery_frame=receipt;lastRecoveryReceiptWall=performance.now();
  return receipt;
 };
 const recoveryReceipt=()=>performance.now()-lastRecoveryReceiptWall<=2800?(host.native_recovery_frame??null):null;
'''
UI=r'''
// Only the real, held view can expose this dedicated recovery gesture.
// Native Save/Return remains a separate explicit native menu; no automatic
// Save, Return, restart or Resume and no legacy battlefield transient.
let r30ResumePending=null,r30ResumeLastRequest=null,r30ResumeLastAck=null;
const r30Panel=document.createElement("section");r30Panel.id="vc-r30-held-actions";r30Panel.hidden=true;
r30Panel.setAttribute("role","group");r30Panel.setAttribute("aria-label","戰局畫面恢復");
Object.assign(r30Panel.style,{position:"fixed",zIndex:"2147483646",bottom:"max(16px, env(safe-area-inset-bottom,0px))",left:"50%",transform:"translateX(-50%)",width:"min(530px,calc(100vw - 36px))",background:"#18251f",color:"#e7dcc2",padding:"14px",border:"1px solid #ad9660",boxShadow:"0 8px 28px #000a",boxSizing:"border-box",font:"600 14px/1.4 system-ui,sans-serif",textAlign:"center",pointerEvents:"auto"});
const r30PanelText=document.createElement("p");r30PanelText.setAttribute("role","status");r30PanelText.style.margin="0 0 10px";
const r30Actions=document.createElement("div");Object.assign(r30Actions.style,{display:"flex",flexWrap:"wrap",gap:"8px",justifyContent:"center"});
const r30Button=(text,attr)=>{const b=document.createElement("button");b.type="button";b.textContent=text;b.setAttribute(attr,"");Object.assign(b.style,{minHeight:"44px",padding:"8px 15px",font:"inherit",border:"1px solid #ad9660",borderRadius:"2px",background:"#2b4035",color:"#f4e7c6",touchAction:"manipulation"});return b;};
const r30ResumeButton=r30Button("恢復戰局","data-r30-resume"),r30NativeMenuButton=r30Button("開啟儲存／返回選單","data-r30-native-menu");
r30ResumeButton.style.background="#c9ad70";r30ResumeButton.style.color="#17251a";
r30Actions.append(r30ResumeButton,r30NativeMenuButton);r30Panel.append(r30PanelText,r30Actions);document.body.append(r30Panel);
function r30CurrentRecovery(){
 const s=client.snapshot,h=r30RecoveryVerifier.heldRecoveryIdentity(s),g=game?.heldRecoveryState,receipt=drawLease.recoveryReceipt();
 const active=!!(r30RecoveryOptIn&&!fatal&&h&&g?.active===true&&g.generation===h.generation&&g.session===h.session&&g.model_identity===h.model_identity&&g.tick===h.tick&&g.challenge_sequence===h.challenge_sequence);
 const token=active&&receipt?.heartbeat===host.native_draw_heartbeat&&host.native_draw_state==="presented"&&document.visibilityState==="visible"?r30RecoveryVerifier.readyToken(s,receipt):null;
 return {active,s,h,receipt,token};
}
function r30PaintResume(){
 const c=r30CurrentRecovery();r30Panel.hidden=!c.active;
 if(!c.active)return;
 nativeMenuBadge.hidden=true;
 const waiting=!!r30ResumePending,ready=!!c.token&&!waiting;
 r30ResumeButton.disabled=!ready;r30ResumeButton.hidden=!ready;
 r30NativeMenuButton.disabled=waiting;
 r30Panel.dataset.r30RecoveryState=waiting?"submitting":ready?"ready":"checking";
 const message=waiting?"等候原生戰局確認恢復…":ready?"已核對同一戰局畫面。請按「恢復戰局」繼續。":"本局已安全暫停，正在確認同一戰局的即時畫面；仍可開啟原生儲存或返回選單。";
 if(r30PanelText.textContent!==message)r30PanelText.textContent=message;
}
function r30ReadRecovery(){const c=r30CurrentRecovery();return {active:c.active,ready:!!c.token&&!r30ResumePending,receipt:c.receipt,pending:r30ResumePending?{request_id:r30ResumePending.request_id,receipt:r30ResumePending.receipt}:null,lastRequest:r30ResumeLastRequest,lastAck:r30ResumeLastAck};}
function r30ClearResumePending(){if(r30ResumePending?.timer)clearTimeout(r30ResumePending.timer);r30ResumePending=null;}
function r30OnResumeReply(p){
 const tx=r30ResumePending;if(!tx||p.request_id!==tx.request_id||p.session!==tx.receipt.session)return;
 r30ClearResumePending();
 const s=p.snapshot,n=s?.native_viewport_recovery,c=client.snapshot,h=tx.receipt,accepted=p.accepted===true&&p.reason==="same_native_renderer_resume"&&s?.active===true&&s.session===h.session&&s.sequence>h.sequence&&s.tick>=h.tick&&s.paused===false&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&n?.profile==="r29-viewport-safe-resume-v1"&&n.hold===false&&n.actual_model_identity===h.model_identity&&n.actual_viewport_disable_3d===true&&n.actual_native_battle_attached===true&&n.actual_old_battle_fallback_forbidden===true&&c?.active===true&&c.session===h.session&&c.native_viewport_recovery?.actual_model_identity===h.model_identity&&c.input_allowed===true;
 let rendererReleased=false;
 if(accepted&&game&&gameSession===h.session){try{rendererReleased=game.resumeAfterActualNative({reply:p,token:tx.token,generation:h.generation})===true;}catch(e){error(e);}}
 r30ResumeLastAck=Object.freeze({request_id:p.request_id,accepted,reason:p.reason,rendererReleased,session:h.session,generation:h.generation,model_identity:h.model_identity,heldTick:h.tick,tick:s?.tick??null,sequence:s?.sequence??null});
 log("actual-r30-native-recovery-reply",r30ResumeLastAck);
 if(accepted&&!rendererReleased){fail(Error("Native Resume succeeded but renderer re-admission was not confirmed"));return;}
 if(accepted){nativeMenuPending=false;nativeMenuSawPaused=false;nativeMenuBadge.hidden=true;overlay("",false);}
 r30PaintResume();
}
r30ResumeButton.addEventListener("click",ev=>{
 if(!ev.isTrusted||r30ResumePending||r30ResumeButton.disabled||r30Panel.hidden)return;
 const c=r30CurrentRecovery(),token=r30RecoveryVerifier.explicitRecoveryResumeToken(c.s,c.receipt,ev);
 if(!c.active||!token||token!==c.token){r30PaintResume();return;}
 const tx={receipt:c.receipt,token,request_id:0,timer:0};r30ResumePending=tx;r30PaintResume();
 try{
  const id=client.lifecycle(token);tx.request_id=id;
  const req={request_id:id,session:c.h.session,action:"resume_external_renderer",sequence:c.s.sequence,tick:c.s.tick,token,generation:c.h.generation,receipt:c.receipt};
  r30ResumeLastRequest=Object.freeze(req);bounded(requests,req);log("actual-r30-explicit-native-recovery-request",req);
  tx.timer=setTimeout(()=>{if(r30ResumePending!==tx)return;r30ClearResumePending();r30ResumeLastAck={request_id:id,accepted:false,reason:"actual native recovery reply timeout",session:c.h.session,generation:c.h.generation};r30PaintResume();},10000);
 }catch(e){r30ClearResumePending();error(e);r30PaintResume();}
});
r30NativeMenuButton.addEventListener("click",ev=>{
 if(!ev.isTrusted||r30ResumePending||r30Panel.hidden||r30NativeMenuButton.disabled)return;
 if(game?.showNativeRecoveryMenu(ev)===true){r30Panel.hidden=true;revealSafe(client.snapshot);log("actual-r30-explicit-native-menu",{session:client.snapshot?.session,tick:client.snapshot?.tick});}
});
document.addEventListener("visibilitychange",()=>r30PaintResume());
'''

def transform_launch(s):
    s=once(s,"function createNativeDrawLease(host){",VERIFIER+"\nfunction createNativeDrawLease(host,{readCurrent=()=>null}={}){")
    s=once(s,"let lastSession=0,closed=false;","let lastSession=0,closed=false,lastRecoverySubmission=null,lastRecoveryReceiptWall=-Infinity;")
    s=once(s,"host.native_draw_state=state;host.native_draw_session=0;};","host.native_draw_state=state;host.native_draw_session=0;delete host.native_recovery_frame;};")
    s=once(s,"lastSession=session;host.native_draw_session=session;host.native_draw_state='preload';","if(lastSession!==session)lastRecoverySubmission=null;lastSession=session;delete host.native_recovery_frame;host.native_draw_session=session;host.native_draw_state='preload';")
    s=once(s,"host.native_draw_session=s.session;host.native_draw_heartbeat++;host.native_draw_state='presented';return true;","delete host.native_recovery_frame;host.native_draw_session=s.session;host.native_draw_heartbeat++;host.native_draw_state='presented';return true;")
    s=once(s,"return {preload,present,native,dispose(){",LEASE+"\n return {preload,present,presentRecovery,recoveryReceipt,native,dispose(){")
    s=once(s,"n?.profile===\"r268-viewport-safe-title-recovery-v1\"&&n.hold===true","n?.profile===r30RecoveryProfile&&n.hold===true")
    s=once(s,'host.native_viewport_3d_profile="r268-viewport-safe-title-recovery-v1";','const r30RecoveryOptIn=cfg.private_actual_native_recovery_resume_opt_in===true&&cfg.public===false&&cfg.namespace==="vc-three-v1";if(!r30RecoveryOptIn)throw Error("HOLD exact private native recovery opt-in missing");const r30RecoveryProfile="r29-viewport-safe-resume-v1";host.native_viewport_3d_profile=r30RecoveryProfile;')
    s=once(s,"createNativeDrawLease(host);host.native_draw_profile","createNativeDrawLease(host,{readCurrent:()=>client.snapshot});host.native_draw_profile")
    s=once(s,"error(e);fatal=true;r24TitlePrewarm.discard();","error(e);fatal=true;r30Panel.hidden=true;r30ClearResumePending();r24TitlePrewarm.discard();")
    s=once(s,"try{game?.reply(p)}catch(e){error(e)}}","try{game?.reply(p)}catch(e){error(e)}r30OnResumeReply(p)}")
    s=once(s,'const titleState=()=>',UI+'\nconst titleState=()=>')
    s=once(s,'client.snapshot.native_viewport_recovery?.profile!=="r268-viewport-safe-title-recovery-v1"','client.snapshot.native_viewport_recovery?.profile!==r30RecoveryProfile')
    s=once(s,'async function handleSnapshot(s){if(s?.active&&!heldSafe(s))','async function handleSnapshot(s){if(!s?.active){r30ClearResumePending();r30ResumeLastRequest=null;r30ResumeLastAck=null;}r30PaintResume();if(s?.active&&!heldSafe(s))')
    s=once(s,'if(game.nativeFallback&&game.nativeFallbackReady){','if(game.nativeFallback&&game.nativeFallbackReady&&game.heldRecoveryState?.active!==true){')
    s=once(s,'native:r28ReadNativeHealth(client.snapshot),displayed:', 'recoveryResume:r30ReadRecovery(),native:r28ReadNativeHealth(client.snapshot),displayed:')
    s=once(s,'native:client.snapshot,displayed:game?.displayedSnapshot,evidence:', 'recoveryResume:r30ReadRecovery(),native:client.snapshot,displayed:game?.displayedSnapshot,evidence:')
    s=once(s,'message,native:client.snapshot,displayed:game?.displayedSnapshot??null','message,recoveryResume:r30ReadRecovery(),native:client.snapshot,displayed:game?.displayedSnapshot??null')
    return s

def transform_console(s):
    # The generic native lifecycle adapter cannot dispatch the special
    # generation-bound recovery token. Only the dedicated real held frame UI.
    return once(s,'const rows=s.hud.lifecycle_commands??[],state=s.hud.lifecycle_state,k=','const rows=(s.hud.lifecycle_commands??[]).filter(c=>c.action!=="resume_external_renderer"),state=s.hud.lifecycle_state,k=')
