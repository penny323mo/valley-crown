"""R14 exact native render bridge profiling and bounded redundant mask work.

R13 actual steady sync art ~27ms, entities ~2.5ms, tail ~17ms, renderer
submit ~21ms, yet native source-arrival samples ~699–1209ms.  This lane
does not change native tick/scheduling or relax exact interpolation.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R14 exact source anchor '+a[:100]+' count '+str(s.count(a)))
    return s.replace(a,b,1)

FOG=r'''// Exact byte-string cache, private to a bridge lease; every consumer receives
// fresh typed arrays, even on a hit. A change in any mask reruns all
// cross-mask invariants. Strings, not digests or epochs, are the cache key.
function createR14FogDecoder(){
 let previous=null,session=null,packets=0,exactTripleHits=0,decodedMasks=0,validatedCells=0;
 function clear(){previous=null;session=null;packets=0;exactTripleHits=0;decodedMasks=0;validatedCells=0;}
 const code=v=>v===1||v===2||v===3;
 function read(t,scope){
  if(scope!==session){clear();session=scope;}
  const src=[t.current_b64,t.explored_b64,t.known_terrain_b64],size=t.width*t.width;
  assert(src.every(v=>typeof v==="string"),"fog wire strings");
  const p=previous?.size===size?previous:null;
  const same=src.map((v,i)=>p?.src[i]===v);
  const data=src.map((v,i)=>{if(same[i])return p.data[i];decodedMasks++;return decode(v);});
  const [current,explored,known]=data;
  assert(data.every(a=>a.length===size),"fog byte count");
  if(same.every(Boolean))exactTripleHits++;
  else{
   for(let i=0;i<size;i++){
    const k=known[i],legal=code(k);
    assert(k===0||legal||k===255,"terrain code");
    assert(!(current[i]>0&&explored[i]===0),"current/explored relation");
    assert(!(explored[i]===0&&legal),"unexplored terrain leak");
   }
   validatedCells+=size;
  }
  previous={src,size,data};packets++;
  return data.map(a=>a.slice());
 }
 return {read,clear,receipt:()=>({actualPacketsValidated:packets,actualExactTripleCacheHits:exactTripleHits,actualMaskDecodes:decodedMasks,actualCellsCrossValidated:validatedCells,exactStringKeys:true,consumerArraysIndependent:true})};
}
function createR14BridgeClock(){
 let p=null;
 const round=n=>Math.round(n*100)/100;
 function clear(){p=null;}
 function record(s,received,parsed,validated,done){
  if(!s.active){clear();return;}
  if(!p||p.session!==s.session)p={session:s.session,packets:0,firstWall:received,lastWall:null,gaps:0,gapTotal:0,gapMin:Infinity,gapMax:0,parse:0,prepare:0,validation:0,lastSequence:null,lastTick:null};
  if(p.lastWall!==null){const delta=Math.max(0,received-p.lastWall);p.gaps++;p.gapTotal+=delta;p.gapMin=Math.min(p.gapMin,delta);p.gapMax=Math.max(p.gapMax,delta);}
  p.packets++;p.lastWall=received;p.lastSequence=s.sequence;p.lastTick=s.tick;
  p.parse+=parsed-received;p.prepare+=validated-parsed;p.validation+=done-validated;
 }
 function receipt(){if(!p)return null;return {actualSession:p.session,actualAcceptedPackets:p.packets,actualLastSequence:p.lastSequence,actualLastTick:p.lastTick,actualElapsedReceiveWallMs:round(p.lastWall-p.firstWall),actualArrivalGapSamples:p.gaps,actualMeanNativeCallbackGapMs:p.gaps?round(p.gapTotal/p.gaps):null,actualMinNativeCallbackGapMs:p.gaps?round(p.gapMin):null,actualMaxNativeCallbackGapMs:p.gaps?round(p.gapMax):null,actualMeanJsonParseMs:round(p.parse/p.packets),actualMeanArtRefAndEnvelopePrepareMs:round(p.prepare/p.packets),actualMeanSnapshotValidationMs:round(p.validation/p.packets),nativeTickPolicyUnchanged:true};}
 return {clear,record,receipt};
}
'''
OLD_VALID='''  const current=decode(t.current_b64), explored=decode(t.explored_b64), known=decode(t.known_terrain_b64);
  assert([current,explored,known].every(a=>a.length===t.width*t.width),"fog byte count");
  for(let i=0;i<known.length;i++) {
    assert([0,1,2,3,255].includes(known[i]),"terrain code");
    assert(!(current[i]>0&&explored[i]===0),"current/explored relation");
    assert(!(explored[i]===0&&[1,2,3].includes(known[i])),"unexplored terrain leak");
  }'''

def transform_launch(s):
    s=once(s,'function validateSnapshot(s,{nonwoodArt=false,','function validateSnapshot(s,{r14Fog,nonwoodArt=false,')
    s=once(s,OLD_VALID,'  const [current,explored,known]=r14Fog.read(t,s.session);')
    # Keep exact existing validation and onError behavior; cache lifetime is
    # private to installBridge and reset on detach or failed packet.
    anchor='  function clearArt(){art=null;artDigest="";artSession=0;host.art_cache_digest="";host.art_cache_session=0;}'
    s=once(s,anchor,'  const r14Fog=createR14FogDecoder(),r14Clock=createR14BridgeClock();\n'+anchor)
    s=once(s,'detach(){callback=null;snapshot=null;nextId=1;clearArt();queueMicrotask(()=>onSnapshot(null));}', 'detach(){callback=null;snapshot=null;nextId=1;clearArt();r14Fog.clear();r14Clock.clear();queueMicrotask(()=>onSnapshot(null));}')
    s=once(s,'        const p=JSON.parse(encoded);assert(p.schema===PROTOCOL,"packet");', '        const r14Receive=performance.now();const p=JSON.parse(encoded),r14Parsed=performance.now();assert(p.schema===PROTOCOL,"packet");')
    s=once(s,'        const next=validateSnapshot(raw,{nonwoodArt,logisticsProbe,ashSettlementArt,outpostStockPresentation,nativeRidgeArt,nativeArmourSource,nativeMountedSource});', '        if(!raw?.active)r14Fog.clear();const r14Validate=performance.now();\n        const next=validateSnapshot(raw,{r14Fog,nonwoodArt,logisticsProbe,ashSettlementArt,outpostStockPresentation,nativeRidgeArt,nativeArmourSource,nativeMountedSource});\n        r14Clock.record(next,r14Receive,r14Parsed,r14Validate,performance.now());')
    s=once(s,'      }catch(e){clearArt();queueMicrotask(()=>onError(e));}','      }catch(e){clearArt();r14Fog.clear();r14Clock.clear();queueMicrotask(()=>onError(e));}')
    s=once(s,'  return {get snapshot(){return snapshot;},snapshotRequest:()=>send("snapshot"),','  return {get snapshot(){return snapshot;},readR14Throughput:()=>({bridge:r14Clock.receipt(),fog:r14Fog.receipt()}),snapshotRequest:()=>send("snapshot"),')
    s=once(s,'function validateSnapshot(s,{r14Fog,nonwoodArt=false,',FOG+'\nfunction validateSnapshot(s,{r14Fog,nonwoodArt=false,')
    return s

INTEGRATE='''   const b=client.readR14Throughput?.()??null;
   if(!r14Sync||r14Sync.session!==s.session)r14Sync={session:s.session,n:0,scene:0,console:0,lease:0,lastWall:null,gapTotal:0,gaps:0,maxGap:0};
   const p=r14Sync;p.n++;p.scene+=sceneEnd-start;p.console+=consoleEnd-sceneEnd;p.lease+=leaseEnd-consoleEnd;
   if(p.lastWall!==null){const gap=Math.max(0,start-p.lastWall);p.gaps++;p.gapTotal+=gap;p.maxGap=Math.max(p.maxGap,gap);}
   p.lastWall=start;const round=n=>Math.round(n*100)/100;
   return {actualSceneSyncSamples:p.n,actualMeanSceneSyncWallMs:round(p.scene/p.n),actualMeanConsoleSyncWallMs:round(p.console/p.n),actualMeanDrawLeaseWallMs:round(p.lease/p.n),actualMeanSceneSyncStartGapMs:p.gaps?round(p.gapTotal/p.gaps):null,actualMaxSceneSyncStartGapMs:p.gaps?round(p.maxGap):null,actualBridgeThroughput:b,actualBridgeSequenceMatchesRendered:b?.bridge?.actualLastSequence===s.sequence&&b?.bridge?.actualSession===s.session,actualNativeTick:s.tick,actualNativeSequence:s.sequence,nativeModelOrTickMutation:false};
'''
def transform_integrate(s):
    s=once(s,' function render(now){',' let r14Sync=null;\n function recordR14Sync(s,start,sceneEnd,consoleEnd,leaseEnd){\n'+INTEGRATE+' }\n function render(now){')
    a='try{latest=scene.sync(s,now);displayedSnapshot=s;view.sync(s,latest);lastFrame=now;renewDraw(s);onEvidence({kind:"scene-snapshot",...latest});}'
    b='try{const r14Start=performance.now();latest=scene.sync(s,now);const r14Scene=performance.now();displayedSnapshot=s;view.sync(s,latest);const r14Console=performance.now();lastFrame=now;renewDraw(s);latest.actualR14Throughput=recordR14Sync(s,r14Start,r14Scene,r14Console,performance.now());onEvidence({kind:"scene-snapshot",...latest});}'
    return once(s,a,b)

OLD_CELL=''' const i=(z*w+x)*4,A=a.slice(i,i+4),known=A[0]===255;
  if(A.some(v=>v!==0&&v!==255)||known&&!current(t,ox+x,oz+z)||!known&&(A[1]||A[2]||A[3]||d.slice(i,i+4).some(Boolean)))throw Error('HOLD hidden current authority payload');
  if(!known)noncurrent++;else{counts[0]++;for(let j=1;j<4;j++)counts[j]+=A[j]===255?1:0}
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){const j=((z*3+dz)*w*3+x*3+dx)*4;
   if(!A[1]&&r.slice(j,j+4).some(Boolean)||!A[2]&&(c[j]||c[j+1])||!A[3]&&(c[j+2]||c[j+3]))throw Error('HOLD source detail outside real authority');
  }'''
NEW_CELL=''' const i=(z*w+x)*4,a0=a[i],a1=a[i+1],a2=a[i+2],a3=a[i+3],known=a0===255;
  // Identical authority checks without allocating a 4-byte array at each
  // source cell and each of its nine detail texels.
  if((a0!==0&&a0!==255)||(a1!==0&&a1!==255)||(a2!==0&&a2!==255)||(a3!==0&&a3!==255)||known&&!current(t,ox+x,oz+z)||!known&&(a1||a2||a3||d[i]||d[i+1]||d[i+2]||d[i+3]))throw Error('HOLD hidden current authority payload');
  if(!known)noncurrent++;else{counts[0]++;counts[1]+=a1===255?1:0;counts[2]+=a2===255?1:0;counts[3]+=a3===255?1:0}
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){const j=((z*3+dz)*w*3+x*3+dx)*4;
   if(!a1&&(r[j]||r[j+1]||r[j+2]||r[j+3])||!a2&&(c[j]||c[j+1])||!a3&&(c[j+2]||c[j+3]))throw Error('HOLD source detail outside real authority');
  }'''
def transform_terrain(s):
    return once(s,OLD_CELL,NEW_CELL)

def overlay(p):return {}
