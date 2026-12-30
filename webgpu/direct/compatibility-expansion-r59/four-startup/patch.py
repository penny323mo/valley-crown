from pathlib import Path
out=Path('/tmp/vc-r59-prep/four-startup')
bases=[('r58',Path('/tmp/vc-r58-four-private-aaf880380c856951/runtime'),'compatibility-expansion-r48-scene.mjs','r53-spacing-integrate.mjs'),('r59hd',Path('/tmp/vc-r59-prep/four-hd-stage/candidate/runtime'),'r58-four-hd-scene.mjs','r58-four-hd-integrate.mjs')]
for variant,base,scene,integrate in bases:
 s=(base/scene).read_text()
 orig='onStartupStage=()=>{},pixelRatio=1'
 assert orig in s
 s=s.replace(orig,'onStartupStage=()=>{},progressivePaidAssets=false,pixelRatio=1',1)
 # report begin as well as settled. Existing callback only observes completion.
 s=s.replace('const t=performance.now();try{const result=await f();','const t=performance.now();onStartupStage({stage,phase:"started"});try{const result=await f();',1)
 # Preserve exact original factory and guard; lazy barracks only in this explicit opt in.
 start=s.index(' const barracksPilot=combinedBarracks?await timed(')
 end=s.index('\n',start)
 line=s[start:end]
 expr=line.replace(' const barracksPilot=combinedBarracks?await timed',' const loadBarracks=()=>combinedBarracks?timed',1)
 s=s[:start]+expr+'\n let barracksPilot=progressivePaidAssets?null:await loadBarracks();'+s[end:]
 start=s.index(' const [stageArtV2,r13Storehouse]=await r13Pair')
 end=s.index('\n\n',start)
 old=s[start:end]
 # Keep exact pinned factories and eager behavior default
 pair=old.split('await r13Pair("construction_and_storage_source_pair",',1)[1].split('\n let storehouseSource=',1)[0]
 # extract exact callbacks via known delimiter
 a,b=pair.split(',async()=>{',1)
 b='async()=>{'+b[:-2] # strip ); 
 assert b.endswith('}')
 replacement=f''' const loadConstruction={a};
 const loadStorehouse={b};
 const [initialStage,initialStorehouse]=progressivePaidAssets?[null,{{source:null,failure:null}}]:await r13Pair("construction_and_storage_source_pair",loadConstruction,loadStorehouse);
 let stageArtV2=initialStage,storehouseSource=initialStorehouse.source,storehouseSourceFailure=initialStorehouse.failure;
 // Opt-in only, preserve current-source authorization and all existing art gates.
 // Native renders and receives input whenever a newly current paid source is still pending.
 if(progressivePaidAssets&&(!explicitCastleGL||expectedBackend!=="webgl2"||!combinedBarracks||!candidateNativeConstructionSourceArt||!candidateCompletedStorehouse||privateActualAshSource||privateActualMountedSources))throw Error("HOLD unsupported progressive paid scope");
 let progressiveDisposed=false;
 const paidLanes={{
  barracks:{{state:progressivePaidAssets?"deferred":"ready",factory:loadBarracks,accept:v=>{{barracksPilot=v;}}}},
  construction:{{state:progressivePaidAssets?"deferred":"ready",factory:loadConstruction,accept:v=>{{stageArtV2=v;}}}},
  storehouse:{{state:progressivePaidAssets?"deferred":"ready",factory:loadStorehouse,accept:v=>{{storehouseSourceFailure=v.failure;if(v.failure||!v.source)throw Error(v.failure||"missing completed storehouse source");storehouseSource=v.source;}}}}
 }};
 function paidReceipt(){{return Object.fromEntries(Object.entries(paidLanes).map(([id,x])=>[id,{{state:x.state,error:x.error??null}}]));}}
 function requiredPaidLanes(s){{
  const names=new Set();
  // Same visible cell predicate as the authoritative entity loop: no hidden or guessed sites.
  for(const a of s.sites){{if(!visible(s,a.cell))continue;
   if(a.done&&a.kind==="barracks")names.add("barracks");
   if(!a.done&&(["housing","barracks"].includes(a.kind)||r47StableEnabled&&a.kind==="stable")&&a.construction_art_pose?.construction_progress)names.add("construction");
   if(a.done&&a.kind==="storehouse")names.add("storehouse");
  }}
  return [...names];
 }}
 function prepareCurrentPaidAssets(s){{
  if(!progressivePaidAssets)return {{ready:true,required:[],lanes:paidReceipt()}};
  if(progressiveDisposed||!currentScope(s))throw Error("HOLD progressive source native scope");
  const required=requiredPaidLanes(s);
  for(const id of required){{const lane=paidLanes[id];
   if(lane.state==="failed")throw Error("HOLD required paid source "+id+": "+lane.error);
   if(lane.state!=="deferred")continue;
   lane.state="pending";const started=performance.now();
   onStartupStage({{stage:"lazy_paid_"+id,phase:"started",actualNativeTick:s.tick,actualNativeSequence:s.sequence}});
   lane.promise=Promise.resolve().then(lane.factory).then(v=>{{lane.accept(v);lane.state="ready";}},e=>{{throw e;}}).catch(e=>{{lane.error=String(e);lane.state="failed";}}).then(()=>onStartupStage({{stage:"lazy_paid_"+id,phase:"settled",ok:lane.state==="ready",duration_ms:Math.round(performance.now()-started),error:lane.error??null}}));
  }}
  return {{ready:required.every(id=>paidLanes[id].state==="ready"),required,lanes:paidReceipt()}};
 }}
 onStartupStage({{stage:"paid_sources_initial_gate",phase:"settled",ok:true,progressivePaidAssets,lanes:paidReceipt()}});
'''
 s=s[:start]+replacement+s[end:]
 s=s.replace('return {backend:actualBackend,probeDirectIron:','return {backend:actualBackend,prepareCurrentPaidAssets,probeDirectIron:',1)
 s=s.replace('  if(!currentScope(s)){','  if(progressivePaidAssets&&currentScope(s)&&!prepareCurrentPaidAssets(s).ready)throw Error("HOLD current paid source not yet ready; use real native canvas");\n  if(!currentScope(s)){',1)
 # defer renderer teardown until in-flight lazy loaders finish; never let async loader use disposed renderer
 s=s.replace('dispose(){ridge?.dispose();','dispose(){progressiveDisposed=true;const pending=Object.values(paidLanes).filter(x=>x.state==="pending").map(x=>x.promise);if(pending.length){Promise.allSettled(pending).then(disposeScene);return;}disposeScene();}};\n function disposeScene(){ridge?.dispose();',1)
 assert s.endswith('\n}\n')
 # original dispose closes object; replace only final closure 
 s=s.replace('renderer.dispose();}};\n}', 'renderer.dispose();}\n}',1)
 s=s.replace('lastEvidence={actualR47StableSource:','lastEvidence={actualProgressivePaidSources:{enabled:progressivePaidAssets,lanes:paidReceipt(),required:progressivePaidAssets?requiredPaidLanes(s):[]},actualR47StableSource:',1)
 (out/variant/scene).write_text(s)
 t=(base/integrate).read_text()
 t=t.replace(' let scene=null,view=null,portraits=null,closed=false,raf=0,displayed=null,lastEvidence=null,visible=false,lastAnimation=0;', ''' let scene=null,view=null,portraits=null,closed=false,raf=0,displayed=null,lastEvidence=null,visible=false,lastAnimation=0;
 const session=client.snapshot.session;
 let lastPaidGate='',startupStages=[];
 function startupStage(stage){startupStages.push(stage);onEvidence({kind:'r59-progressive-startup-stage',...stage,actualStartupStages:startupStages.slice(),nativeRetained:true});}
 function showNative(){root.style.opacity='0';root.style.pointerEvents='none';nativeCanvas.style.pointerEvents=oldPointer;visible=false;}
 function showThree(){root.style.opacity='1';root.style.pointerEvents='auto';nativeCanvas.style.pointerEvents='none';visible=true;}
 function paidReady(s){const gate=scene.prepareCurrentPaidAssets(s);const sig=JSON.stringify(gate);if(sig!==lastPaidGate){lastPaidGate=sig;onEvidence({kind:'r59-current-paid-source-gate',...gate,session:s.session,sequence:s.sequence,nativeRetained:true,nativeDrawLease:false});}return gate.ready;}
 function latestCurrent(){const s=client.snapshot;if(closed||!isAdmittedSpacingFrame(s)||!client.isFresh?.()||s.session!==session||document.hidden)throw Error('R59 native session lost during progressive startup');return s;}
 ''',1)
 t=t.replace('  const [catalog,barracks,barracksAudit,icons]=await Promise.all([','  startupStage({stage:"catalog_and_portraits",phase:"started"});\n  const [catalog,barracks,barracksAudit,icons]=await Promise.all([',1)
 t=t.replace('  portraits=icons;', '  portraits=icons;startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});',1)
 t=t.replace('assetBase:local(),','assetBase:local(),progressivePaidAssets:true,onStartupStage:startupStage,',1)
 t=t.replace('  const initial=client.snapshot,e=scene.sync(initial,performance.now());','  let initial=latestCurrent();\n  while(!paidReady(initial)){showNative();await new Promise(resolve=>setTimeout(resolve,100));initial=latestCurrent();}\n  const e=scene.sync(initial,performance.now());',1)
 t=t.replace("  root.style.opacity='1';root.style.pointerEvents='auto';nativeCanvas.style.pointerEvents='none';visible=true;\n  onEvidence", "  showThree();\n  onEvidence",1)
 # Check gate before GPU pending; don't expose stale source while waiting.
 t=t.replace("   const g=scene.deviceHealth();","   if(!paidReady(s)){showNative();raf=requestAnimationFrame(frame);return;}\n   const g=scene.deviceHealth();",1)
 t=t.replace("if(s.sequence!==displayed.sequence){","if(s.sequence!==displayed.sequence){",1)
 t=t.replace('lastEvidence=e;view.sync(s,e);onEvidence','lastEvidence=e;view.sync(s,e);showThree();onEvidence',1)
 t=t.replace('   }else if(now-lastAnimation>=100)', '   }else if(!visible){showThree();}else if(now-lastAnimation>=100)',1)
 # Keep full telemetry available in actual first frame evidence
 t=t.replace('sourceReady:true,public:false','sourceReady:true,actualStartupStages:startupStages.slice(),actualProgressivePaidSources:e.actualProgressivePaidSources,public:false',1)
 (out/variant/integrate).write_text(t)
