/** Deterministic JS state-machine + mock WebGL2 fence only. NO real GPU,
 * native bridge, native viewport, actual browser or physical pointer proof. */
import assert from 'node:assert/strict';
import {createSixPresentationLease,LEASE_PROFILE} from '/tmp/vc-r91-prep/six-lease-restore/runtime/six-presentation-lease-r91.mjs';
import {proveSixLeaseGpuFrame} from '/tmp/vc-r90-prep/six-safe-presentation-lease/runtime/six-lease-gpu-r90.mjs';
const W='vc-r90-six-presentation-lease/1';
const settle=()=>new Promise(resolve=>setImmediate(resolve));
function rig(){
 let t=0,current=null,context=null,restored=[],sent=[],resolveProof=null,manual=false;
 const target={performance:{now:()=>t},document:{hidden:false}};
 const scene={proveLeaseGpuFrame:r=>{const p={source_session:r.session,source_sequence:r.sequence,source_tick:r.tick,backend:'webgl2',context_confirmed:true,frame_submitted:true,gpu_completion_observed:true};return manual?new Promise(resolve=>{resolveProof=()=>resolve(p);}):Promise.resolve(p);}};
 const canvas={isConnected:true,width:1168,height:540,style:{visibility:'visible'}};
 const controller=createSixPresentationLease({target,getContext:()=>context,getCallback:()=>raw=>sent.push(JSON.parse(raw)),onRestored:why=>restored.push(why)});
 function packet(seq,state,ack=null,opts={}){current={session:1,sequence:seq,tick:seq*2};context={epoch:1,scene,canvas,projection:{...current,actualFrame:true,interactiveScope:true,missingCount:0},native:current,...opts};const active=state==='active';const raw={...current,active:true,presentation_lease_six:{schema:LEASE_PROFILE,state,lease_session:state==='native'?0:1,lease_model_instance:state==='native'?'':'model',lease_id:state==='native'?'':'L',ack_frame_sequence:seq-1,actual_viewport_present:true,actual_viewport_disable_3d:active,native_changed_3d:active,last_actual_restore:state==='native'&&seq>1?{lease_session:1,lease_model_instance:'model',lease_id:'L',actual_saved_viewport_restored:true,actual_prior_disable_3d:false}:null,offer:{...current,model_instance:'model',token:'token'+seq}}};controller.observe(raw,ack);return raw;}
 function ack(q,accepted=true){return {schema:W,session:1,lease_request_id:q.request_id,accepted,reason:accepted?'mock accepted':'mock rejection'};}
 return {controller,packet,ack,sent,restored,target,setTime:v=>t=v,setManual:v=>manual=v,resolve:()=>resolveProof(),context:()=>context};
}
const x=rig();x.packet(1,'native');x.controller.tick();await settle();assert.equal(x.sent.length,1);assert.equal(x.sent[0].type,'lease_acquire');assert.equal(x.controller.retainsVisual(),false);
x.setTime(200);x.packet(2,'armed',x.ack(x.sent[0]));x.controller.tick();await settle();assert.equal(x.sent.length,2);assert.equal(x.sent[1].type,'lease_activate');assert.equal(x.sent[1].overlay_visible,true);assert.equal(x.controller.retainsVisual(),true);
x.setTime(300);x.packet(3,'active',x.ack(x.sent[1]));assert.equal(x.controller.active(),true);x.controller.tick();await settle();assert.equal(x.sent.length,2);
x.setTime(900);x.packet(4,'active');x.controller.tick();await settle();assert.equal(x.sent[2].type,'lease_renew');x.setTime(950);x.packet(5,'active',x.ack(x.sent[2]));
x.controller.requestRelease('trusted-close');x.controller.tick();assert.equal(x.sent[3].type,'lease_release');assert.equal(x.controller.retainsVisual(),true);x.packet(6,'native',x.ack(x.sent[3]));assert.equal(x.controller.retainsVisual(),false);assert.equal(x.controller.active(),false);
const y=rig();y.packet(1,'native');y.setManual(true);y.controller.tick();y.setTime(200);y.packet(2,'native');y.resolve();await settle();assert.equal(y.sent.length,0);assert.equal(y.controller.read().lastReason,'GPU proof no longer current');
const z=rig();z.packet(1,'native');z.target.document.hidden=true;z.controller.tick();await settle();assert.equal(z.sent.length,0);
const w=rig();w.packet(1,'native');w.controller.tick();await settle();w.setTime(200);w.packet(2,'armed',w.ack(w.sent[0]));w.controller.tick();await settle();w.setTime(300);w.packet(3,'active',w.ack(w.sent[1]));assert(w.controller.active());
// Defect probe: malformed/missing lease status during otherwise active raw
// packet drops active state without explicit restored native status.
w.controller.observe({active:true,session:1,sequence:4,tick:8},null);
assert.equal(w.controller.retainsVisual(),true);
assert.equal(w.controller.read().nativeStatusUncertain,true);
w.controller.tick();assert.equal(w.sent[2].type,'lease_release');
// Matching actual restore (mocked) then allows removal.
w.packet(5,'native',w.ack(w.sent[2]));assert.equal(w.controller.retainsVisual(),false);
const defect={missingLeaseStatusWhileActiveRetainsShield:true,actualNativeRestoreProven:false,matchingMockedRestorationReleases:true};
// Mock fence lifecycle: fake context constants and method responses only.
let polls=0,deleted=0,flushed=0,errors=0;
class MockGL {constructor(canvas){this.canvas=canvas;this.SYNC_GPU_COMMANDS_COMPLETE=1;this.ALREADY_SIGNALED=2;this.CONDITION_SATISFIED=3;this.WAIT_FAILED=4;this.NO_ERROR=0;}isContextLost(){return false;}fenceSync(){return {};}flush(){flushed++;}clientWaitSync(){polls++;return this.ALREADY_SIGNALED;}getError(){return errors;}deleteSync(){deleted++;}}
globalThis.WebGL2RenderingContext=MockGL;globalThis.document={hidden:false};globalThis.requestAnimationFrame=f=>setImmediate(f);
const canvas={isConnected:true,width:1168,height:540,style:{visibility:'visible'}},gl=new MockGL(canvas),r={session:1,sequence:9,tick:10,actualFrame:true,interactiveScope:true,missingCount:0},renderer={backend:{gl},info:{render:{drawCalls:7}}};
const proof=await proveSixLeaseGpuFrame({renderer,canvas,projection:r,readProjection:()=>r});assert.equal(proof.gpu_completion_observed,true);assert.equal(flushed,1);assert.equal(deleted,1);assert.equal(polls,1);
errors=9;await assert.rejects(()=>proveSixLeaseGpuFrame({renderer,canvas,projection:r,readProjection:()=>r}),/GL error/);assert.equal(deleted,2);
renderer.info.render.drawCalls=0;await assert.rejects(()=>proveSixLeaseGpuFrame({renderer,canvas,projection:r,readProjection:()=>r}),/no actual current/);assert.equal(flushed,2);assert.equal(deleted,2);
console.log(JSON.stringify({scope:'mocked controller transport/status + mock WebGL2 fence only; no real GPU/native/browser or phone',normal_lifecycle: x.sent.map(q=>q.type),staleGpuSupersededNoRequest:true,hiddenNoRequest:true,fence:{polls,deleted,flushed,mockErrorRejected:true,zeroDrawRejected:true},defect},null,2));
