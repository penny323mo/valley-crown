// Actual real WebGL2 draw/fence evidence. Hidden warmup returns diagnostics
// only, never branded visible frame proof. Final exact frozen frame still
// requires actual fence completion and untouched native freshness gates.
const proofs=new WeakMap();
export function isActualLeaseProof(proof,frame){return !!proof&&proofs.get(proof)===frame;}
const wait=()=>new Promise(r=>setTimeout(r,10));
export async function attestActualLeaseFrame({renderer,gl,frame,evidence,gate,health,before,deadline,hiddenWarmup=false,onDiagnostic=()=>{}}){
 const started=performance.now(),identity={session:frame?.session??null,sequence:frame?.sequence??null,tick:frame?.tick??null},scope=hiddenWarmup?'hidden_unleased_warmup':'exact_final_frame';
 let phase='preflight',lastStatus=null,externalPolls=0,gateBefore=before??null;
 const diagnostic=reason=>{
  const t=performance.now(),h=health(),d=gate.receipt();
  return {scope,phase,reason,identity,elapsedMs:Math.round(t-started),deadlineRemainingMs:Math.round(deadline-t),actualDocumentHidden:document.hidden,actualContextLost:gl?.isContextLost?.()??null,actualDeviceHealth:h,actualGateBefore:gateBefore,actualGate:d,actualExternalFencePolls:externalPolls,actualLastClientWaitStatus:lastStatus,actualFramebuffer:[gl?.drawingBufferWidth??null,gl?.drawingBufferHeight??null],actualDrawCalls:Math.max(renderer?.info?.render?.calls??0,renderer?.info?.render?.drawCalls??0),actualRasterBudget:evidence?.actualR32RasterBudget??null,nativeSimulationMutation:false};
 };
 const fail=reason=>{const d=diagnostic(reason);onDiagnostic(d);throw Error('R86 GPU HOLD '+JSON.stringify(d));};
 const check=()=>{
  const d=gate.receipt(),h=health();
  if(d.actualFault)fail('software_gate_fault');
  if(h.lost)fail('renderer_device_lost');
  if(h.uncaptured?.length)fail('renderer_uncaptured_error');
  if(gl.isContextLost())fail('webgl_context_lost');
  if(document.hidden)fail('document_hidden');
  if(performance.now()>=deadline)fail('bounded_gpu_deadline_elapsed');
  return d;
 };
 if(!frame?.presentation_lease?.offer||evidence?.session!==frame.session||evidence?.sequence!==frame.sequence||
    evidence?.actual_backend!=='webgl2'||evidence.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence.missing?.length!==0||
    !globalThis.WebGL2RenderingContext||!(gl instanceof WebGL2RenderingContext)||
    !renderer?.domElement?.width||!renderer?.domElement?.height||gl.canvas!==renderer.domElement)fail('exact_render_context_source_unavailable');
 if(!(Math.max(renderer.info?.render?.calls??0,renderer.info?.render?.drawCalls??0)>0))fail('no_actual_scene_draw_calls');
 check();
 phase='retire_real_software_submission_fence';
 let state=gate.state(),d=check();
 while(state==='pending'){await wait();check();state=gate.state();d=check();}
 if(state!=='ready'||d.actualFencePending||d.actualEnabled&&(d.actualCompletedFences-before.actualCompletedFences!==1||d.actualGpuSubmissions-before.actualGpuSubmissions!==1))fail('exact_one_software_submission_fence_not_retired');
 onDiagnostic(diagnostic('software_gate_ready'));
 // Independently issue real WebGL fence after actual scene render, including
 // hardware path where normal software one-in-flight gate is disabled.
 phase='allocate_real_external_completion_fence';
 check();const f=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
 if(!f)fail('webgl_fence_allocation_failed');
 gl.flush();
 try{
  phase='poll_real_external_completion_fence';
  while(true){
   check();const status=gl.clientWaitSync(f,0,0);lastStatus=status;externalPolls++;
   if(status===gl.ALREADY_SIGNALED||status===gl.CONDITION_SATISFIED){
    check();
    const error=gl.getError();if(error!==gl.NO_ERROR){lastStatus=error;fail('webgl_actual_error_after_completion');}
    const complete=diagnostic('real_gpu_fence_completed');
    onDiagnostic(complete);
    if(hiddenWarmup)return Object.freeze({...complete,actualGpuCompletionObserved:true,actualSceneSubmitted:true,notVisibleFrameProof:true});
    const proof=Object.freeze({source_session:frame.session,source_sequence:frame.sequence,source_tick:frame.tick,backend:'webgl2',context_confirmed:true,frame_submitted:true,gpu_completion_observed:true});
    proofs.set(proof,frame);return proof;
   }
   if(status===gl.WAIT_FAILED)fail('webgl_completion_fence_wait_failed');
   if(status!==gl.TIMEOUT_EXPIRED)fail('webgl_completion_fence_unknown_wait_status');
   await wait();
  }
 }finally{if(!gl.isContextLost())gl.deleteSync(f);}
}
