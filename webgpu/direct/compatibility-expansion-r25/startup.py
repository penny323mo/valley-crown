"""R25 cooperative render pacing for CPU-heavy native-authoritative WebGL2.

No native packet mutation, no new input, no stale lease renewal, no render
resolution/asset degradation. An expensive actual presentation gets a bounded
browser-task window before requesting the next RAF. Same-sequence animation
cadence measures elapsed time after the last actual render completed, rather
than time from the previous RAF timestamp (which included render cost).
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R25 integration anchor "+repr(a[:100])+" count "+str(s.count(a)))
    return s.replace(a,b,1)

MODULE=r'''/** Actual presentation-only cooperative pacing; never advances native
 * simulation, queues native commands, substitutes a packet or fake frame. */
export function createR25PresentationPacer(){
 let session=null,drawStarted=null,drawEnded=null,lastDrawMs=0,submitted=0,expensive=0,optional=0,
   deferredOptional=0,plannedWindows=0,completedWindows=0,windowMs=0,
   maxWindowMs=0,lastPlannedMs=0,yieldStarted=null;
 const round=x=>Math.round(x*100)/100;
 function reset(s){
  if(s===session)return;
  session=s;drawStarted=drawEnded=null;lastDrawMs=0;submitted=expensive=optional=deferredOptional=
   plannedWindows=completedWindows=windowMs=maxWindowMs=lastPlannedMs=0;yieldStarted=null;
 }
 function draw(start,end,kind){
  if(!Number.isFinite(start)||!Number.isFinite(end)||end<start||
     !['native','animation'].includes(kind))throw Error('invalid R25 completed render timing');
  drawStarted=start;drawEnded=end;lastDrawMs=end-start;submitted++;
  if(lastDrawMs>=45)expensive++;if(kind==='animation')optional++;
 }
 // A same-sequence synthetic animation render is not an authoritative
 // snapshot refresh. Give the existing native/browser tasks breathing
 // room; new native snapshots always take the existing immediate sync path
 // once the next RAF is reached.
 function animationDue(now){
  if(drawEnded===null)return true;
  const interval=Math.max(1000/30,Math.min(120,lastDrawMs*.22));
  const ok=now-(lastDrawMs>=45?drawEnded:drawStarted)>=interval;
  if(!ok)deferredOptional++;
  return ok;
 }
 function planWindow({eligible,actualDraw,start,end}){
  // Only a confirmed visible, admitted battle and an actual just-completed
  // draw merit a delay. Never intentionally defer startup, fallback,
  // modal lifecycle/recovery, no-draw polling or cheap renders.
  if(!eligible||!actualDraw||!Number.isFinite(start)||!Number.isFinite(end)||end-start<45)return 0;
  const delay=Math.round(Math.max(12,Math.min(72,(end-start)*.15)));
  if(yieldStarted!==null)throw Error('R25 duplicate pending render window');
  plannedWindows++;lastPlannedMs=delay;yieldStarted=end;return delay;
 }
 function finishWindow(now){
  if(yieldStarted===null||!Number.isFinite(now)||now<yieldStarted)return;
  const gap=now-yieldStarted;yieldStarted=null;completedWindows++;windowMs+=gap;maxWindowMs=Math.max(maxWindowMs,gap);
 }
 function receipt(){
  return {actualSession:session,actualCompletedDraws:submitted,actualCostlyDraws:expensive,
   actualOptionalAnimationDraws:optional,actualOptionalAnimationNotDueChecks:deferredOptional,
   actualLastDrawWallMs:round(lastDrawMs),actualPlannedBrowserTaskWindows:plannedWindows,
   actualCompletedBrowserTaskWindows:completedWindows,actualLastPlannedDelayMs:lastPlannedMs,
   actualMeanTimerWakeGapMs:completedWindows?round(windowMs/completedWindows):null,
   actualMaxTimerWakeGapMs:completedWindows?round(maxWindowMs):null,
   maximumIntentionalDelayMs:72,exactNativeSnapshotReadOnEveryScheduledRaf:true,
   actualResolutionMeshAndMaterialsUnchanged:true,nativeInputAndSimulationUnchanged:true,
   timerWakeGapIsWallNotMeasuredInputLatency:true};
 }
 return {reset,draw,animationDue,planWindow,finishWindow,receipt};
}
'''

def transform_integrate(s):
    s=once(s,'import {createR15RenderProfiler} from "./compatibility-r15-render-profile.mjs";',
       'import {createR15RenderProfiler} from "./compatibility-r15-render-profile.mjs";\nimport {createR25PresentationPacer} from "./compatibility-r25-presentation-pacer.mjs";')
    s=once(s,'let scene=null,latest=null,displayedSnapshot=null,raf=0,lastFrame=0,closed=false,',
       'let scene=null,latest=null,displayedSnapshot=null,raf=0,renderYieldTimer=0,lastFrame=0,closed=false,')
    s=once(s,'let r14Sync=null;const r15Profiler=createR15RenderProfiler();',
       '''let r14Sync=null;const r15Profiler=createR15RenderProfiler(),r25Pacer=createR25PresentationPacer();
 function r25Schedule(delay){
  if(closed)return;
  if(delay>0){renderYieldTimer=setTimeout(()=>{renderYieldTimer=0;r25Pacer.finishWindow(performance.now());if(!closed)raf=requestAnimationFrame(render);},delay);}
  else raf=requestAnimationFrame(render);
 }
 function r25CanYield(s){
  // Never hold a lifecycle transition, active fallback, prior failed or
  // mismatched scene, or a hidden native drawing surface. This is checked
  // after the synchronous frame and existing lease renewal have finished.
  return !nativeFallback&&!!s?.active&&s.input_allowed===true&&s.paused!==true&&s.hud?.lifecycle_state==="battle"&&displayedSnapshot?.session===s.session&&displayedSnapshot?.hud?.lifecycle_state==="battle"&&latest?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&latest.missing?.length===0&&latest.session===s.session&&latest.sequence===s.sequence&&!view.host.hidden&&!old.hidden&&!document.hidden;
 }''')
    s=once(s,'if(closed)return;const r15Session=client.snapshot?.active?client.snapshot.session:null;r15Profiler.begin(r15Session,now,performance.now());try{',
       'if(closed)return;const r25Start=performance.now(),r15Session=client.snapshot?.active?client.snapshot.session:null;r25Pacer.reset(r15Session);let r25ActualDraw=false;r15Profiler.begin(r15Session,now,r25Start);try{')
    s=once(s,'restore("actual-compatibility-webgl2-device-health-fault");raf=requestAnimationFrame(render);return;',
       'restore("actual-compatibility-webgl2-device-health-fault");return;')
    s=once(s,'renewDraw(s);latest.actualR14Throughput=recordR14Sync(s,r14Start,r14Scene,r14Console,performance.now());latest.actualR15Throughput=r15Profiler.sync(s,r14Start,latest.actualR14Throughput,latest.lighting);onEvidence({kind:"scene-snapshot",...latest});',
       'renewDraw(s);latest.actualR14Throughput=recordR14Sync(s,r14Start,r14Scene,r14Console,performance.now());latest.actualR15Throughput=r15Profiler.sync(s,r14Start,latest.actualR14Throughput,latest.lighting);if(latest.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"){r25Pacer.draw(r14Start,performance.now(),"native");r25ActualDraw=true;}latest.actualR25Pacing=r25Pacer.receipt();onEvidence({kind:"scene-snapshot",...latest});')
    s=once(s,'else if(now-lastFrame>=1000/30){if(safeViewportRecovery){try{scene.frame?.(now);lastFrame=now;renewDraw(s);}catch(e){onEvidence({kind:"actual-compatibility-webgl2-frame-fault",error:String(e)});restore("actual-compatibility-webgl2-frame-fault");}}else{scene.frame?.(now);lastFrame=now;renewDraw(s);}}',
       '''else if(r25Pacer.animationDue(performance.now())){const r25FrameStart=performance.now();if(safeViewportRecovery){try{const frame=scene.frame?.(now);lastFrame=now;renewDraw(s);if(frame?.actual_render_frame===true){r25Pacer.draw(r25FrameStart,performance.now(),"animation");r25ActualDraw=true;}}catch(e){onEvidence({kind:"actual-compatibility-webgl2-frame-fault",error:String(e)});restore("actual-compatibility-webgl2-frame-fault");}}else{const frame=scene.frame?.(now);lastFrame=now;renewDraw(s);if(frame?.actual_render_frame===true){r25Pacer.draw(r25FrameStart,performance.now(),"animation");r25ActualDraw=true;}}}''')
    s=once(s,'}raf=requestAnimationFrame(render);}finally{r15Profiler.end(r15Session,performance.now());}',
       '} }finally{const r25End=performance.now();r15Profiler.end(r15Session,r25End);r25Schedule(r25Pacer.planWindow({eligible:r25CanYield(client.snapshot),actualDraw:r25ActualDraw,start:r25Start,end:r25End}));}')
    s=once(s,'dispose(){closed=true;cancelAnimationFrame(raf);window.removeEventListener("resize",resize);',
       'dispose(){closed=true;cancelAnimationFrame(raf);if(renderYieldTimer)clearTimeout(renderYieldTimer);renderYieldTimer=0;window.removeEventListener("resize",resize);')
    return s

def overlay(p): return {"runtime/compatibility-r25-presentation-pacer.mjs":MODULE.encode()}
