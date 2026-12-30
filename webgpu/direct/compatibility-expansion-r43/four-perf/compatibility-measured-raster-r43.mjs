// Adaptive private software-only fallback after observed real fence/cadence
// overruns. This neither submits a frame nor renews a native draw lease.
// The physical hardware path, logical viewport and input remain unchanged.
export function createMeasuredRasterBudget(profile, requestedRatio){
 const enabled=profile.software===true, baseline=profile.pixelRatio;
 const emergency=enabled?Math.min(baseline,.375):baseline;
 const severe=enabled?Math.min(emergency,.3125):baseline;
 const ceiling=enabled?Math.max(baseline,Math.min(.75,requestedRatio)):baseline;
 const ladder=[...new Set([severe,emergency,baseline,Math.max(baseline,Math.min(ceiling,.625)),ceiling])].sort((a,b)=>a-b);
 const baseLevel=ladder.indexOf(baseline), emergencyLevel=ladder.indexOf(emergency), severeLevel=ladder.indexOf(severe);
 let level=baseLevel,good=0,changes=0,promotions=0,reductions=0,observations=0,slowCount=0,
 severeCount=0,severeReductions=0,lastObservedRatio=null,last=null,lastObservedCount=null,lastDuration=null,lastCadence=null,lastReason='baseline';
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
   observations++;lastObservedCount=complete;lastObservedRatio=ladder[last.level];lastDuration=fenceWall-last.wall;lastCadence=now-last.wall;
   if(lastDuration>1100||lastCadence>1400){
    slowCount++;
    // R42's actual fence #60 completed at 1858 ms, followed by #61 pending
    // beyond the native lease. At the old minimum (.375) another reduction
    // was impossible. Permit precisely one deeper raster tier for confirmed
    // software after a *completed* severe fence at that minimum. A delayed
    // poll is included in this measured wall interval; no claim of actual GPU
    // time. No changes to native lease policy, scheduling or pending fence.
    if(lastDuration>1700&&last.level<=emergencyLevel){
      severeCount++;
      if(level>severeLevel){severeReductions++;change(renderer,severeLevel,held?'held-completed-severe-fence-raster-reduction':'completed-severe-fence-raster-reduction');}
      else change(renderer,severeLevel,'completed-severe-fence-raster-floor');
    }else change(renderer,Math.min(level,emergencyLevel),held?'held-observed-slow-fence-emergency':'observed-slow-fence-emergency');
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
  last={count:complete,wall:now,level};
 }
 return {beforeDraw,effectiveRatio:()=>ladder[level],receipt:gl=>({schema:'vc-r43-real-raster-budget/1',softwareConfirmed:enabled,pixelRatio:ladder[level],requestedRatio,ladder:ladder.slice(),actualFramebuffer:[gl?.drawingBufferWidth??null,gl?.drawingBufferHeight??null],actualFenceObservations:observations,actualConsecutiveLowLatencyFrames:good,actualPromotions:promotions,actualReductions:reductions,actualRatioChanges:changes,actualSlowFenceObservations:slowCount,actualSevereCompletedFenceObservations:severeCount,actualSevereRasterReductions:severeReductions,actualLastObservedDrawRatio:lastObservedRatio,actualSevereThresholdMs:1700,actualSoftwareOnlyDeepMinimum:severe,lastObservedFenceLatencyMs:lastDuration,lastObservedDrawCadenceMs:lastCadence,lastReason,heldNeverPromotes:true,hardwareProfileUnchanged:true,sourceCameraAndInputUnchanged:true,nativeLeaseUnchanged:true,realDrawOnly:true})};
}
