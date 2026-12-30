// Real local WebGL2 proof. Only actual scene draw + fence retirement can
// produce a branded attestation accepted by the R61 host. Brand is a local
// programming guard, not independent trusted-party GPU pixel verification.
const proofs=new WeakMap();
export function isActualLeaseProof(proof,frame){return !!proof&&proofs.get(proof)===frame;}
export async function attestActualLeaseFrame({renderer,gl,frame,evidence,gate,health,before,deadline}){
 if(!frame?.presentation_lease?.offer||evidence?.session!==frame.session||evidence?.sequence!==frame.sequence||
    evidence?.actual_backend!=='webgl2'||evidence.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence.missing?.length!==0||
    !globalThis.WebGL2RenderingContext||!(gl instanceof WebGL2RenderingContext)||gl.isContextLost()||
    !renderer?.domElement?.width||!renderer?.domElement?.height||gl.canvas!==renderer.domElement||
    document.hidden||performance.now()>=deadline)throw Error('R65 actual rendered current frame unavailable');
 const stats=renderer.info?.render;
 if(!(Math.max(stats?.calls??0,stats?.drawCalls??0)>0))throw Error('R65 actual scene draws unavailable');
 // R64 correction: actual software gate state() polls and retires its GL
 // sync object; gl.finish alone is insufficient. No forged ready flag.
 const check=()=>{const d=gate.receipt(),h=health();if(d.actualFault||h.lost||h.uncaptured?.length||gl.isContextLost()||document.hidden||performance.now()>=deadline)throw Error('R65 GPU fault/deadline');return d;};
 const wait=()=>new Promise(r=>setTimeout(r,10));
 let d=check();
 while(gate.state()==='pending'){await wait();d=check();}
 d=check();
 if(gate.state()!=='ready'||d.actualFencePending||d.actualEnabled&&(d.actualCompletedFences-before.actualCompletedFences!==1))throw Error('R65 software submission fence not genuinely retired');
 // Independently issue a real WebGL2 completion fence after this scene's
 // draw, including hardware path where software gate is intentionally off.
 const f=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
 if(!f)throw Error('R65 WebGL fence allocation failed');
 gl.flush();
 try{
  while(true){
   check();const status=gl.clientWaitSync(f,0,0);
   if(status===gl.ALREADY_SIGNALED||status===gl.CONDITION_SATISFIED){
    if(gl.getError()!==gl.NO_ERROR)throw Error('R65 actual WebGL error');
    const proof=Object.freeze({source_session:frame.session,source_sequence:frame.sequence,source_tick:frame.tick,backend:'webgl2',context_confirmed:true,frame_submitted:true,gpu_completion_observed:true});
    proofs.set(proof,frame);return proof;
   }
   if(status===gl.WAIT_FAILED)throw Error('R65 actual WebGL fence wait failed');
   await wait();
  }
 }finally{if(!gl.isContextLost())gl.deleteSync(f);}
}
