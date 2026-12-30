// Adaptive private software-only fallback after observed real fence/cadence
// overruns. This neither submits a frame nor renews a native draw lease.
// The physical hardware path, logical viewport and input remain unchanged.
export function createMeasuredRasterBudget(profile, requestedRatio){
 const enabled=profile.software===true, baseline=profile.pixelRatio;
 const emergency=enabled?Math.min(baseline,.375):baseline;
 const ceiling=enabled?Math.max(baseline,Math.min(.75,requestedRatio)):baseline;
 const ladder=[...new Set([emergency,baseline,Math.max(baseline,Math.min(ceiling,.625)),ceiling])].sort((a,b)=>a-b);
 const baseLevel=ladder.indexOf(baseline);
 let level=baseLevel,good=0,changes=0,promotions=0,reductions=0,observations=0,slowCount=0,
 last=null,lastObservedCount=null,lastDuration=null,lastCadence=null,lastReason='baseline';
 const finite=n=>typeof n==='number'&&Number.isFinite(n);
 function change(renderer,index,reason){
  if(index!==level){
   renderer.setPixelRatio(ladder[index]);
   if(index>level)promotions++;else reductions++;
   level=index;changes++;
  }
  lastReason=reason;good=0;
 }
 function beforeDraw(renderer,gate,now,held=false){
  if(!enabled)return;
  if(!finite(now)||gate?.actualFault||gate?.actualFencePending!==false){good=0;last=null;return;}
  const complete=gate.actualCompletedFences,submitted=gate.actualGpuSubmissions;
  if(!Number.isSafeInteger(complete)||complete<0||!Number.isSafeInteger(submitted)||submitted!==complete){good=0;last=null;return;}
  const fenceWall=gate.lastActualFenceCompleteWallMs;
  const exact=last&&complete===last.count+1&&complete!==lastObservedCount&&finite(fenceWall)&&fenceWall>=last.wall&&fenceWall<=now;
  if(exact){
   observations++;lastObservedCount=complete;lastDuration=fenceWall-last.wall;lastCadence=now-last.wall;
   if(lastDuration>1100||lastCadence>1400){
    slowCount++;change(renderer,0,held?'held-observed-slow-fence-emergency':'observed-slow-fence-emergency');
   }else if(lastDuration>650||lastCadence>900){
    if(level>baseLevel)change(renderer,baseLevel,'observed-moderate-fence-baseline');
    good=0;
   }else if(!held&&lastDuration<=260&&lastCadence<=420){
    good++;
    const threshold=level<baseLevel?24:12;
    if(good>=threshold&&level<ladder.length-1)change(renderer,level+1,'verified-low-latency-frames');
   }else good=0;
  }else if(last){good=0;}
  if(held){if(level>baseLevel)change(renderer,baseLevel,'held-recovery-baseline');good=0;}
  last={count:complete,wall:now};
 }
 return {beforeDraw,effectiveRatio:()=>ladder[level],receipt:gl=>({schema:'vc-r41-real-raster-budget/1',softwareConfirmed:enabled,pixelRatio:ladder[level],requestedRatio,ladder:ladder.slice(),actualFramebuffer:[gl?.drawingBufferWidth??null,gl?.drawingBufferHeight??null],actualFenceObservations:observations,actualConsecutiveLowLatencyFrames:good,actualPromotions:promotions,actualReductions:reductions,actualRatioChanges:changes,actualSlowFenceObservations:slowCount,lastObservedFenceLatencyMs:lastDuration,lastObservedDrawCadenceMs:lastCadence,lastReason,heldNeverPromotes:true,hardwareProfileUnchanged:true,sourceCameraAndInputUnchanged:true,nativeLeaseUnchanged:true,realDrawOnly:true})};
}
