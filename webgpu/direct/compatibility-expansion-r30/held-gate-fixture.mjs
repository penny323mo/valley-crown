import assert from 'node:assert/strict';
import {createR29SoftwareFrameGate} from './held-syntax/gate.mjs';
let state=1,ids=0,deletes=0,flushes=0,waits=0;
const gl={SYNC_GPU_COMMANDS_COMPLETE:5,TIMEOUT_EXPIRED:1,ALREADY_SIGNALED:2,CONDITION_SATISFIED:3,WAIT_FAILED:4,
 fenceSync(a,b){assert.equal(a,5);assert.equal(b,0);return {id:++ids}},
 flush(){flushes++},
 clientWaitSync(f,flags,timeout){assert.equal(flags,0);assert.equal(timeout,0);waits++;return state},
 deleteSync(f){assert.ok(f.id);deletes++}};
const held={generation:7,session:1,sequence:92,tick:384,visibilityEpoch:1,visible:true,model_identity:'-9223371752061532673',challenge_sequence:90};
const h=createR29SoftwareFrameGate(gl,false);
h.submittedFrame();assert.equal(ids,0);assert.equal(h.state(),'ready');assert.equal(h.completion(),null);
h.submittedFrame(held);assert.equal(ids,1);assert.equal(flushes,1);assert.equal(h.state(),'pending');assert.equal(h.completion(),null);assert.equal(h.receipt().actualPendingFrame.sequence,92);
assert.throws(()=>h.submittedFrame(held),/in-flight/);
state=3;assert.equal(h.state(),'ready');assert.equal(deletes,1);assert.equal(h.completion().actualGpuComplete,true);assert.equal(h.completion().submission_id,1);assert.equal(h.completion().model_identity,held.model_identity);
const prior=h.completion();h.submittedFrame({...held,sequence:93});assert.equal(h.completion(),null);assert.equal(h.receipt().actualPendingFrame.submission_id,2);
state=2;assert.equal(h.state(),'ready');assert.equal(h.completion().submission_id,2);assert.equal(prior.sequence,92);assert.equal(h.completion().sequence,93);
h.submittedFrame({...held,sequence:94});state=4;assert.equal(h.state(),'fault');assert.equal(h.completion(),null);assert.equal(h.receipt().actualCompletedFences,2);h.dispose();
const sw=createR29SoftwareFrameGate(gl,true);state=3;sw.submittedFrame();assert.equal(sw.state(),'ready');assert.equal(sw.completion(),null);assert.equal(sw.receipt().actualCompletedFences,1);assert.equal(sw.receipt().heartbeatFromGate,false);assert.throws(()=>sw.submittedFrame({...held,visible:false}),/invalid held/);sw.dispose();
console.log('PASS actual gate identity/ordering contract with MOCK GL; no GPU/browser claim', {ids,deletes,flushes,waits});
