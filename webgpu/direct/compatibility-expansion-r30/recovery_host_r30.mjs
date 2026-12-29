/** Source-only host contract for the separately compiled R29 native recovery proposal.
 * Not imported by the existing PCK/WebGL2 candidate. Call only after a new signed
 * native artifact, exact renderer-frame completion, and explicit user repair.
 * Produces no heartbeat, dispatches no command, never restores a legacy viewport. */
const PROFILE='r29-viewport-safe-resume-v1';
const nat=n=>Number.isSafeInteger(n)&&n>=0;
const pos=n=>nat(n)&&n>0;
const model=x=>typeof x==='string'&&/^-?\d+$/.test(x)&&x!=='0';
export function heldRecoveryIdentity(s){
 const r=s?.native_viewport_recovery;
 if(s?.active!==true||s.paused!==true||s.input_allowed!==false||s.hud?.lifecycle_state!=='paused'||!pos(s.session)||!nat(s.tick)||!nat(s.sequence))return null;
 if(r?.profile!==PROFILE||r.hold!==true||r.actual_paused!==true||r.actual_native_battle_attached!==true||r.actual_viewport_disable_3d!==true||r.actual_old_battle_fallback_forbidden!==true||r.automatic_save!==false||r.automatic_return!==false||r.actual_tick!==s.tick||r.actual_hold_tick!==s.tick||!model(r.actual_model_identity)||!pos(r.generation)||!nat(r.challenge_sequence)||s.sequence<r.challenge_sequence)return null;
 return Object.freeze({generation:r.generation,session:s.session,model_identity:r.actual_model_identity,tick:s.tick,challenge_sequence:r.challenge_sequence});
}
const same=(a,b)=>!!a&&!!b&&a.generation===b.generation&&a.session===b.session&&a.model_identity===b.model_identity&&a.tick===b.tick&&a.challenge_sequence===b.challenge_sequence;
/** A receipt can only describe an already completed actual current-view draw.
 * frameCompletion must come from the real renderer completion gate, not a
 * timer, predicted draw, screenshot, test proxy, or CPU submission alone.
 * heartbeat is read back from the existing successful real draw lease.
 */
export function recoveryFrameReceipt({heldAtStart,currentHeld,renderedHeld,evidence,frameCompletion,actualLease,previousHeartbeat}){
 const a=heldRecoveryIdentity(heldAtStart),b=heldRecoveryIdentity(currentHeld),c=heldRecoveryIdentity(renderedHeld);
 if(!same(a,b)||!same(a,c)||!nat(previousHeartbeat))return null;
 if(!nat(renderedHeld.sequence)||renderedHeld.sequence<a.challenge_sequence||renderedHeld.sequence>currentHeld.sequence)return null;
 if(evidence?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence.session!==a.session||evidence.sequence!==renderedHeld.sequence||!Array.isArray(evidence.missing)||evidence.missing.length!==0||!['webgl2','webgpu'].includes(evidence.actual_backend))return null;
 if(frameCompletion?.actualGpuComplete!==true||frameCompletion.session!==a.session||frameCompletion.sequence!==renderedHeld.sequence||frameCompletion.visible!==true||frameCompletion.generation!==a.generation)return null;
 if(actualLease?.presented!==true||actualLease.visible!==true||actualLease.session!==a.session||actualLease.sequence!==renderedHeld.sequence||!pos(actualLease.heartbeat)||actualLease.heartbeat<=previousHeartbeat)return null;
 return Object.freeze({generation:a.generation,session:a.session,model_identity:a.model_identity,tick:a.tick,sequence:renderedHeld.sequence,heartbeat:actualLease.heartbeat});
}
/** No automatic resume. A caller must pass an actual trusted user gesture and
 * use the unique generation-bound current native lifecycle token verbatim. */
export function explicitRecoveryResumeToken(s,receipt,gesture){
 const h=heldRecoveryIdentity(s),r=s?.native_viewport_recovery;
 if(!h||r.resume_ready!==true||gesture?.isTrusted!==true||!receipt||receipt.generation!==h.generation||receipt.session!==h.session||receipt.model_identity!==h.model_identity||receipt.tick!==h.tick||!nat(receipt.sequence)||receipt.sequence<h.challenge_sequence||receipt.sequence>s.sequence||!pos(receipt.heartbeat))return null;
 const rows=s.hud.lifecycle_commands?.filter(q=>q.action==='resume_external_renderer'&&typeof q.token==='string'&&q.token.endsWith(':generation:'+h.generation));
 return rows?.length===1?rows[0].token:null;
}
