// Restore genuine framebuffer detail only after observed software WebGL2 headroom.
// This deliberately neither calls render nor drives the presentation lease.
// Hardware remains at the caller's original quality, including its shadow pass.
export function createMeasuredRasterBudget(profile, requestedRatio){
 const enabled=profile.software===true;
 const base=profile.pixelRatio;
 const ceiling=enabled?Math.max(base,Math.min(.75,requestedRatio)):base;
 const ladder=[...new Set([base, Math.max(base,Math.min(ceiling,.625)),ceiling])].sort((a,b)=>a-b);
 let level=0, good=0, changes=0, promotions=0, reductions=0, observations=0,
     last=null, lastObservedCount=null, lastDuration=null,lastCadence=null,lastReason='baseline';
 const finite=n=>typeof n==='number'&&Number.isFinite(n);
 function change(renderer,index,reason){
  if(index===level)return;
  // Three.js setPixelRatio updates the actual drawing buffer while preserving the
  // CSS size; no camera, pointer transform, logical rect or source texture mutation.
  renderer.setPixelRatio(ladder[index]);
  if(index>level)promotions++;else reductions++;
  level=index;changes++;lastReason=reason;good=0;
 }
 function beforeDraw(renderer,gate,now,held=false){
  if(!enabled)return;
  if(!finite(now)||gate?.actualFault||gate?.actualFencePending!==false){good=0;last=null;return;}
  const complete=gate.actualCompletedFences, submitted=gate.actualGpuSubmissions;
  if(!Number.isSafeInteger(complete)||complete<0||!Number.isSafeInteger(submitted)||submitted!==complete){good=0;last=null;return;}
  if(held){change(renderer,0,'held-recovery-baseline');good=0;last=null;return;}
  const fenceWall=gate.lastActualFenceCompleteWallMs;
  // Exactly one prior software submission and its real completed fence. A duplicate
  // receipt or a skipped/hidden frame can never be counted as another fast draw.
  if(last&&complete===last.count+1&&complete!==lastObservedCount&&finite(fenceWall)&&fenceWall>=last.wall&&fenceWall<=now){
   observations++;lastObservedCount=complete;lastDuration=fenceWall-last.wall;lastCadence=now-last.wall;
   // Include scheduling latency, not just the driver return or submitted work.
   // The thresholds intentionally leave considerable room before the existing
   // independent 3 s native watchdog. A delayed frame drops immediately to base.
   if(lastDuration>650||lastCadence>900){change(renderer,0,'slow-fence-or-cadence');good=0;}
   else if(lastDuration<=260&&lastCadence<=420){
    good++;
    if(good>=12&&level<ladder.length-1)change(renderer,level+1,'twelve-real-low-latency-frames');
   }else good=0;
  }else if(last){good=0;}
  last={count:complete,wall:now};
 }
 return {beforeDraw,effectiveRatio:()=>ladder[level],receipt:gl=>({schema:'vc-r32-real-raster-budget/1',softwareConfirmed:enabled,pixelRatio:ladder[level],requestedRatio,ladder:ladder.slice(),actualFramebuffer:[gl?.drawingBufferWidth??null,gl?.drawingBufferHeight??null],actualFenceObservations:observations,actualConsecutiveLowLatencyFrames:good,actualPromotions:promotions,actualReductions:reductions,actualRatioChanges:changes,lastObservedFenceLatencyMs:lastDuration,lastObservedDrawCadenceMs:lastCadence,lastReason,heldNeverPromotes:true,hardwareProfileUnchanged:true,sourceCameraAndInputUnchanged:true,nativeLeaseUnchanged:true,realDrawOnly:true})};
}
