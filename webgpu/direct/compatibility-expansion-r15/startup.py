"""R15 exact shadow-fit streaming and actual packet-to-frame telemetry."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R15 throughput anchor count {s.count(a)}: {a[:100]}")
    return s.replace(a,b,1)

def transform_launch(s):
    # Existing bridge records only fully accepted authoritative native
    # callbacks. Expose same performance clock at exact callback/validation.
    s=once(s,'p.packets++;p.lastWall=received;p.lastSequence=s.sequence;', 'p.packets++;p.lastWall=received;p.lastValidationCompleteWall=done;p.lastSequence=s.sequence;')
    s=once(s,'actualLastTick:p.lastTick,actualElapsedReceiveWallMs:', 'actualLastTick:p.lastTick,actualLastNativeCallbackWallMs:p.lastWall,actualLastNativeValidationCompleteWallMs:p.lastValidationCompleteWall,actualElapsedReceiveWallMs:')
    return s

PROFILER=r'''// Measure native accepted-packet age and browser RAF scheduling directly,
// from the same page's monotonic performance clock. Counts coalesced *accepted*
// packet callbacks, never inferred sequence number gaps, dropped game ticks
// or GPU presentation. Every received native snapshot remains unchanged.
export function createR15RenderProfiler(){
 let p=null,lastRaf=null,lastRafEnd=null;
 const round=x=>Number.isFinite(x)?Math.round(x*100)/100:null;
 const mean=(sum,n)=>n?round(sum/n):null;
 function newSession(session){p={session,rafCount:0,rafGapN:0,rafGapTotal:0,rafGapMax:0,rafLateN:0,rafLateTotal:0,rafUnaccountedN:0,rafUnaccountedTotal:0,rafUnaccountedMax:0,rafHandlerN:0,rafHandlerTotal:0,rafHandlerMax:0,syncCount:0,packetAgeN:0,packetAgeTotal:0,packetAgeMax:0,validationAgeN:0,validationAgeTotal:0,matchedBridgeN:0,previousPackets:null,coalescedPacketCallbacks:0,packetCounterResets:0,sameTickSyncs:0,previousTick:null,lightFitCount:0,lightFitTotal:0};lastRaf=null;lastRafEnd=null;}
 function begin(session,rafStamp,entered){
  if(!Number.isSafeInteger(session)||session<=0||!Number.isFinite(entered))return;
  if(p?.session!==session)newSession(session);
  p.rafCount++;
  if(lastRaf!==null){const gap=Math.max(0,entered-lastRaf);p.rafGapN++;p.rafGapTotal+=gap;p.rafGapMax=Math.max(p.rafGapMax,gap);}
  // Time following this renderer's own previous callback, excluding its
  // synchronous work. May contain native engine work, browser scheduling,
  // GPU waits or other tasks. Never label it GPU or WASM time.
  if(lastRafEnd!==null){const gap=Math.max(0,entered-lastRafEnd);p.rafUnaccountedN++;p.rafUnaccountedTotal+=gap;p.rafUnaccountedMax=Math.max(p.rafUnaccountedMax,gap);}
  if(Number.isFinite(rafStamp)){p.rafLateN++;p.rafLateTotal+=Math.max(0,entered-rafStamp);}
  lastRaf=entered;
 }
 function end(session,finished){
  if(p?.session!==session||lastRaf===null||!Number.isFinite(finished))return;
  const wall=Math.max(0,finished-lastRaf);p.rafHandlerN++;p.rafHandlerTotal+=wall;p.rafHandlerMax=Math.max(p.rafHandlerMax,wall);lastRafEnd=finished;
 }
 function sync(s,started,throughput,lighting){
  if(p?.session!==s.session)newSession(s.session);
  p.syncCount++;
  if(p.previousTick===s.tick)p.sameTickSyncs++;p.previousTick=s.tick;
  const b=throughput?.actualBridgeThroughput?.bridge;
  if(b?.actualSession===s.session&&b.actualLastSequence===s.sequence){
   p.matchedBridgeN++;
   const age=started-b.actualLastNativeCallbackWallMs,validationAge=started-b.actualLastNativeValidationCompleteWallMs;
   if(Number.isFinite(age)&&age>=0){p.packetAgeN++;p.packetAgeTotal+=age;p.packetAgeMax=Math.max(p.packetAgeMax,age);}
   if(Number.isFinite(validationAge)&&validationAge>=0){p.validationAgeN++;p.validationAgeTotal+=validationAge;}
   const packets=b.actualAcceptedPackets;
   if(Number.isSafeInteger(packets)&&packets>=1){
    if(p.previousPackets!==null){if(packets>=p.previousPackets)p.coalescedPacketCallbacks+=Math.max(0,packets-p.previousPackets-1);else p.packetCounterResets++;}
    p.previousPackets=packets;
   }
  }
  const ms=lighting?.actualR15ShadowFit?.actualMeasuredWallMs;
  if(Number.isFinite(ms)&&ms>=0){p.lightFitCount++;p.lightFitTotal+=ms;}
  return {...receipt(),actualNativeTick:s.tick,actualNativeSequence:s.sequence};
 }
 function receipt(){if(!p)return null;
 return {actualSession:p.session,actualRafCallbacks:p.rafCount,actualRafGapSamples:p.rafGapN,actualMeanRafEntryGapMs:mean(p.rafGapTotal,p.rafGapN),actualMaxRafEntryGapMs:p.rafGapN?round(p.rafGapMax):null,actualMeanRafTimestampToEntryMs:mean(p.rafLateTotal,p.rafLateN),actualMeanBetweenOwnRafHandlersMs:mean(p.rafUnaccountedTotal,p.rafUnaccountedN),actualMaxBetweenOwnRafHandlersMs:p.rafUnaccountedN?round(p.rafUnaccountedMax):null,actualOwnRafHandlerCompletedSamples:p.rafHandlerN,actualMeanOwnRafHandlerMs:mean(p.rafHandlerTotal,p.rafHandlerN),actualMaxOwnRafHandlerMs:p.rafHandlerN?round(p.rafHandlerMax):null,actualRenderedSnapshotSamples:p.syncCount,actualRenderedSameTickAdjacentSamples:p.sameTickSyncs,actualMatchingAcceptedBridgeSamples:p.matchedBridgeN,actualMeanLatestNativeCallbackToSceneStartMs:mean(p.packetAgeTotal,p.packetAgeN),actualMaxLatestNativeCallbackToSceneStartMs:p.packetAgeN?round(p.packetAgeMax):null,actualMeanLatestValidationCompleteToSceneStartMs:mean(p.validationAgeTotal,p.validationAgeN),actualAcceptedCallbacksCoalescedBetweenObservedSyncs:p.coalescedPacketCallbacks,actualBridgePacketCounterResets:p.packetCounterResets,actualMeanShadowFitWallMs:mean(p.lightFitTotal,p.lightFitCount),nativeTickPolicyUnchanged:true,noSyntheticFrames:true,unattributedRafGapNotGpuOrNativeCpuAttribution:true};
 }
 return {begin,end,sync,receipt};
}
'''

def transform_integrate(s):
    s=once(s,'import {mountBattleConsole}', 'import {createR15RenderProfiler} from "./compatibility-r15-render-profile.mjs";\nimport {mountBattleConsole}')
    s=once(s,'let r14Sync=null;', 'let r14Sync=null;const r15Profiler=createR15RenderProfiler();')
    # Wrap each actual callback with begin/end only; no extra callback, frame,
    # timeout, native request or scheduling policy.
    s=once(s,'if(closed)return;if(!nativeFallback){const s=client.snapshot;', 'if(closed)return;const r15Session=client.snapshot?.active?client.snapshot.session:null;r15Profiler.begin(r15Session,now,performance.now());try{if(!nativeFallback){const s=client.snapshot;')
    s=once(s,'}raf=requestAnimationFrame(render);\n }','}raf=requestAnimationFrame(render);}finally{r15Profiler.end(r15Session,performance.now());}\n }')
    s=once(s,'onEvidence({kind:"scene-snapshot",...latest});','latest.actualR15Throughput=r15Profiler.sync(s,r14Start,latest.actualR14Throughput,latest.lighting);onEvidence({kind:"scene-snapshot",...latest});')
    return s

def transform_scene(s):
    s=once(s,'./compatibility-daylight-r5.mjs','./compatibility-daylight-r15.mjs')
    # Original concatenate+compare did not guarantee collision because masks
    # are validated base64; exact individual string equality is equivalent.
    s=once(s,'let lastFog="",lastViewport=null,','let lastFog=null,lastViewport=null,')
    s=once(s,'lastFog="";lastSession=s.session;','lastFog=null;lastSession=s.session;')
    s=once(s,'const fog=s.terrain.current_b64+"|"+s.terrain.explored_b64+"|"+s.terrain.known_terrain_b64;if(fog!==lastFog){terrainInfo=rebuildTerrain(s);lastFog=fog;}', 'const fog=[s.terrain.current_b64,s.terrain.explored_b64,s.terrain.known_terrain_b64];if(!lastFog||fog.some((v,i)=>v!==lastFog[i])){terrainInfo=rebuildTerrain(s);lastFog=fog;}')
    return s

def daylight(s):
    s=once(s,'const corners=(box,f)=>{for(let j=0;j<8;j++)f(new T.Vector3(j&1?box.max.x:box.min.x,j&2?box.max.y:box.min.y,j&4?box.max.z:box.min.z))};','''// Exact light-space corners; one reusable vector instead of allocating two
// vectors per corner. Same eight original points and original order.
function streamCorners(box,ls,matrix,scratch){for(let j=0;j<8;j++)ls.expandByPoint(scratch.set(j&1?box.max.x:box.min.x,j&2?box.max.y:box.min.y,j&4?box.max.z:box.min.z).applyMatrix4(matrix));}''')
    s=once(s,'const focus=new T.Vector3(...snapshot.view.focus),floor=new T.Box3(),shadowPoints=[];', 'const r15Start=performance.now(),focus=new T.Vector3(...snapshot.view.focus),floor=new T.Box3(),floorPoints=[];')
    s=once(s,'shadowPoints.push(w);','floorPoints.push(w);')
    s=once(s,'let casterCount=0,casterTriangles=0,woodTevyCount=0;', '''let casterCount=0,casterTriangles=0,woodTevyCount=0,shadowPointCount=floorPoints.length;
  const ls=new T.Box3(),scratch=new T.Vector3();for(const point of floorPoints)ls.expandByPoint(scratch.copy(point).applyMatrix4(lc.matrixWorldInverse));''')
    s=s.replace('corners(worldBox,v=>shadowPoints.push(v));','streamCorners(worldBox,ls,lc.matrixWorldInverse,scratch);shadowPointCount+=8;')
    if 'corners(worldBox' in s or s.count('shadowPointCount+=8;')!=2: raise ValueError("exact daylight corner paths")
    s=once(s,'if(casterCount<=0||!shadowPoints.length)','if(casterCount<=0||!shadowPointCount)')
    s=once(s,'const ls=new T.Box3();for(const p of shadowPoints)ls.expandByPoint(p.clone().applyMatrix4(lc.matrixWorldInverse));','')
    s=once(s,'actual_shadow_fit:[lc.left,lc.right,lc.bottom,lc.top,lc.near,lc.far],','actual_shadow_fit:[lc.left,lc.right,lc.bottom,lc.top,lc.near,lc.far],actualR15ShadowFit:{actualStreamedPoints:shadowPointCount,actualScratchWorldCorners:1,actualOldTemporaryCasterCornerVectorsAvoided:casterCount*16,actualMeasuredWallMs:performance.now()-r15Start,exactLightSpaceBounds:true,shadowResolutionAndFilterUnchanged:true},')
    return s

def overlay(p):
    src=Path(p)/'runtime/compatibility-daylight-r5.mjs'
    return {'runtime/compatibility-daylight-r15.mjs':daylight(src.read_text()).encode(),'runtime/compatibility-r15-render-profile.mjs':PROFILER.encode()}
