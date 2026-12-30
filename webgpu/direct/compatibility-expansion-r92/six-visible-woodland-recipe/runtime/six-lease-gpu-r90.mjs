const same=(a,b)=>!!a&&!!b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
export async function proveSixLeaseGpuFrame({renderer,canvas,projection,readProjection}){
 const gl=renderer?.backend?.gl??renderer?.backend?.context;
 if(!(gl instanceof WebGL2RenderingContext)||gl.canvas!==canvas||gl.isContextLost()||document.hidden||!canvas.isConnected||canvas.style.visibility!=='visible'||!canvas.width||!canvas.height||!projection?.actualFrame||!projection.interactiveScope||projection.missingCount!==0||!same(projection,readProjection())||!(renderer.info.render.drawCalls>0))throw Error('R90 no actual current submitted WebGL2 scene frame');
 const start=performance.now(),fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);if(!fence)throw Error('R90 actual GPU fence unavailable');gl.flush();
 try{
  while(performance.now()-start<=600&&!document.hidden&&!gl.isContextLost()&&same(projection,readProjection())&&readProjection().actualFrame){
   const s=gl.clientWaitSync(fence,0,0);
   if(s===gl.ALREADY_SIGNALED||s===gl.CONDITION_SATISFIED){if(gl.getError()!==gl.NO_ERROR)throw Error('R90 GL error after same actual render');return Object.freeze({source_session:projection.session,source_sequence:projection.sequence,source_tick:projection.tick,backend:'webgl2',context_confirmed:true,frame_submitted:true,gpu_completion_observed:true});}
   if(s===gl.WAIT_FAILED)throw Error('R90 GPU wait failed');
   await new Promise(resolve=>requestAnimationFrame(resolve));
  }throw Error('R90 actual GPU proof expired or superseded');
 }finally{if(!gl.isContextLost())gl.deleteSync(fence);}
}
