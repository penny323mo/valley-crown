// R61 opt-in renderer evidence, not a screenshot or independent GPU pixel audit.
// This routine must wrap the actual Three render, not a synthetic probe draw.
// It makes no authority request and never pauses native rendering.
export async function proveR61Frame(renderer, packet, draw, {
  timeoutMs=850, signal
}={}) {
  const offer=packet?.presentation_lease?.offer;
  const gl=renderer?.getContext?.(),canvas=renderer?.domElement;
  if (!offer || offer.sequence!==packet.sequence || offer.session!==packet.session ||
      offer.tick!==packet.tick || !globalThis.WebGL2RenderingContext ||
      !(gl instanceof WebGL2RenderingContext) || gl.isContextLost() ||
      gl.canvas!==canvas || !canvas?.width || !canvas?.height ||
      document.hidden || typeof draw!=='function' || signal?.aborted) {
    throw Error('R61 real current-frame context unavailable');
  }
  // draw must synchronously render this exact native packet. No substitute
  // art, static image, previous framebuffer, unsubmitted update or probe.
  const start=performance.now();
  const result=draw(packet);
  if (result && typeof result.then==='function') throw Error('R61 draw must be synchronous');
  if (!(renderer.info?.render?.calls>0) || gl.isContextLost()) {
    throw Error('R61 actual scene draw not observed');
  }
  const fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
  if (!fence) throw Error('R61 GPU fence allocation failed');
  gl.flush();
  try {
    while (!signal?.aborted && !document.hidden && !gl.isContextLost() &&
           performance.now()-start<=timeoutMs) {
      const status=gl.clientWaitSync(fence,0,0);
      if (status===gl.ALREADY_SIGNALED || status===gl.CONDITION_SATISFIED) {
        if (gl.getError()!==gl.NO_ERROR) throw Error('R61 render GL error');
        return Object.freeze({
          source_session:packet.session, source_sequence:packet.sequence,
          source_tick:packet.tick, backend:'webgl2', context_confirmed:true,
          frame_submitted:true, gpu_completion_observed:true
        });
      }
      if (status===gl.WAIT_FAILED) throw Error('R61 GPU wait failed');
      await new Promise(resolve=>requestAnimationFrame(resolve));
    }
    throw Error('R61 GPU evidence timed out or invalidated');
  } finally {
    if (!gl.isContextLost()) gl.deleteSync(fence);
  }
}
