/** R53 source candidate: actual R51/R50 native authority, isolated R48
 * Three scene+HUD. No old renderer host, native draw suppression, save or
 * fallback fabricated. Native still renders underneath; performance HOLD
 * must remain visible until independently qualified. */
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from './r53-spacing-render-admission.mjs';
import {createDynamicBattle} from './r58-four-hd-scene.mjs';
import {mountBattleConsole} from './compatibility-expansion-r48-console.mjs';
import {loadVerifiedCommandPortraitsWithStable as loadVerifiedCommandPortraits} from './verified-command-portraits-stable-r10.mjs';
const pins=Object.freeze({
 catalog:{file:'assembled-catalog.json',bytes:51688,sha256:'766c125e6e9556399f575bb2c96a98ae4920805e838bbc37acba3875df8ac381'},
 barracks:{file:'barracks-source.json',bytes:46898,sha256:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'},
 barracksAudit:{file:'independent-barracks-source-audit.json',bytes:6747,sha256:'12444aa29a709307e187590bebd3534296f8dd86154ff99740f35235fb510ab6'},
 portraits:{file:'command-portraits.json',bytes:18225,sha256:'6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff'},
 storehouse:{file:'storehouse-source-manifest.json',bytes:2033,sha256:'d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c'},
 stage:{file:'manifest.json',bytes:2200,sha256:'f3d2d938c504f608dec4a46fe5ceadb49063b487186837983dabefec7eab723c'},
 prototypes:{file:'actual-stage-prototypes-v2.json',bytes:368205,sha256:'2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80'}
});
async function actualJSON(base,pin,signal){
 const url=new URL(pin.file,base);
 if(url.origin!==location.origin)throw Error('R53 only actual same-origin assets');
 const r=await fetch(url,{cache:'no-store',redirect:'error',signal});
 if(!r.ok)throw Error('R53 verified asset unavailable '+pin.file);
 const bytes=await r.arrayBuffer();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(bytes.byteLength!==pin.bytes||sha!==pin.sha256)throw Error('R53 asset bytes differ '+pin.file);
 return JSON.parse(new TextDecoder().decode(bytes));
}
function layer(nativeCanvas){
 const root=document.createElement('main');root.dataset.actualR53SpacingThree='true';
 Object.assign(root.style,{position:'fixed',zIndex:2147483000,margin:0,padding:0,overflow:'hidden',opacity:'0',pointerEvents:'none'});
 function fit(){const q=nativeCanvas.getBoundingClientRect();Object.assign(root.style,{left:q.left+'px',top:q.top+'px',width:q.width+'px',height:q.height+'px'});}
 fit();document.body.append(root);return {root,fit};
}
const preparedHandles=new WeakMap();
const validMode=m=>["full-2k","mobile-balanced-2k-diffuse"].includes(m);
function sourceBase(assetBase){
 const base=new URL(assetBase,location.href);
 if(base.origin!==location.origin||!base.pathname.endsWith('/'))throw Error('R64 same-origin immutable asset directory required');
 return base;
}
async function constructScene({canvas,catalog,local,barracksAudit,r58HDMode,startupStage}){
 return createDynamicBattle({canvas,catalog,assetBase:local(),progressivePaidAssets:true,onStartupStage:startupStage,r58HDMode,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend:'webgl2',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2',
   tevyBase:local('tevy/'),decoderBase:local('tevy-decoders/'),terrainAssetBase:local('terrain-pbr/'),woodlandAssetBase:local('woodland/'),
   barracksBase:local('barracks/'),barracksManifestPin:pins.barracks,barracksIndependentAudit:barracksAudit,
   candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateOriginalWardenHall:true,candidatePaidMass:true,candidateNonwood:true,candidateIronstoneLedge:true,nonwoodAssetBase:local('nonwood/'),candidateMatureHouse:true,candidateMatureGarrison:true,candidateGarrisonPrecinct:true,
   candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:true,candidateCompletedStorehouse:true,completedStorehouseBase:local('completed-storehouse/'),completedStorehouseManifestPin:pins.storehouse,nativeConstructionStageBase:local('construction-stage/'),nativeConstructionStageManifestPin:pins.stage,nativeConstructionStagePrototypePin:pins.prototypes});
}
async function prepareInputs(local,signal){
 // All input jobs settle before cleanup, so an early failure cannot leak portraits.
 const rows=await Promise.allSettled([
   actualJSON(local(),pins.catalog,signal),
   actualJSON(local('barracks/'),pins.barracks,signal),
   actualJSON(local('barracks/'),pins.barracksAudit,signal),
   loadVerifiedCommandPortraits({assetBase:local('portraits/'),manifestPin:pins.portraits})
 ]);
 const failed=rows.find(row=>row.status==='rejected');
 if(failed||signal?.aborted){if(rows[3].status==='fulfilled')rows[3].value.dispose();throw failed?.reason??new DOMException('Preparation cancelled','AbortError');}
 return {catalog:rows[0].value,barracksAudit:rows[2].value,portraits:rows[3].value};
}
function loseOwnContext(canvas){try{canvas.getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext();}catch{}}
// Only creates an off-DOM renderer + actual immutable source resources. Never
// calls sync/render/frame/paid asset gates or mounts a battle command console.
export async function prewarmFourTitle({client,nativeCanvas,assetBase,r58HDMode,signal,onStage=()=>{}}){
 if(!validMode(r58HDMode)||!isSpacingRendererHostAdmitted(window)||client?.snapshot?.active!==false||client.snapshot.session!==0||document.hidden||!(nativeCanvas instanceof HTMLCanvasElement)||signal?.aborted)throw Error("R64 title opt-in admission failed");
 const base=sourceBase(assetBase),local=(p='')=>new URL(p,base).href;
 const canvas=document.createElement('canvas');canvas.width=1;canvas.height=1;
 let inputs=null,scene=null;const stages=[];
 function stage(row){stages.push(row);if(!signal?.aborted)onStage(row);}
 try{
  stage({stage:"catalog_and_portraits",phase:"started"});
  inputs=await prepareInputs(local,signal);
  stage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  if(signal?.aborted)throw new DOMException('Preparation cancelled','AbortError');
  scene=await constructScene({canvas,catalog:inputs.catalog,local,barracksAudit:inputs.barracksAudit,r58HDMode,startupStage:stage});
  if(signal?.aborted||document.hidden||!isSpacingRendererHostAdmitted(window))throw Error('R64 title preparation cancelled or host changed');
  if(scene.backend!=='webgl2'||scene.deviceHealth().lost||scene.deviceHealth().uncaptured.length)throw Error('R64 prewarm renderer health HOLD');
  const handle=Object.freeze({dispose(){const p=preparedHandles.get(handle);if(!p)return;preparedHandles.delete(handle);try{p.scene.dispose();}finally{try{p.portraits.dispose();}finally{loseOwnContext(p.canvas);}}}});
  preparedHandles.set(handle,{client,nativeCanvas,base:base.href,mode:r58HDMode,scene,canvas,portraits:inputs.portraits,stages:stages.slice()});
  return handle;
 }catch(error){try{scene?.dispose();}finally{try{inputs?.portraits?.dispose();}finally{loseOwnContext(canvas);}}throw error;}
}
function exactLiveEvidence(s,e,scene,mode,opening=false){
 const ground=e?.currentTerrainArt?.actualR58FourHDGround;
 const hall=e?.tevy?.rendered?.find(r=>r.id==='keep:0')?.actual_keep_court?.actual_original_warden_hall?.actual_material_provenance?.stone?.actualR58FourHDStone;
 if(ground?.mode!==mode||ground.actualBoundNativeCurrentTSLTextures!==true||ground.actualRuntimeDecoded!==true)return false;
 if(opening&&hall?.mode!==mode)return false;
 if(hall&&(hall.actualRuntimeDecoded!==true||hall.actualMapBound!==true||hall.actualBoundMaps?.length!==5))return false;
 return isAdmittedSpacingFrame(s)&&scene?.backend==='webgl2'&&e?.actual_backend==='webgl2'&&e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&e.session===s.session&&e.sequence===s.sequence&&Array.isArray(e.missing)&&e.missing.length===0;
}
// Explicit after native title has genuinely started. Caller must pass actual
// host-installed client and prequalified new source graph, not R48 old boot.
export async function openSpacingThreeGame({client,nativeCanvas,assetBase,r58HDMode,preparedTitle=null,onEvidence=()=>{},onHold=()=>{}}){
 if(!["full-2k","mobile-balanced-2k-diffuse"].includes(r58HDMode))throw Error("R58 explicit four HD mode required");
 if(!isSpacingRendererHostAdmitted(window)||!isAdmittedSpacingFrame(client?.snapshot)||!client.isFresh?.()||!(nativeCanvas instanceof HTMLCanvasElement)||document.hidden)throw Error('R53 native current artist host not admitted');
 const base=new URL(assetBase,location.href);
 if(base.origin!==location.origin||!base.pathname.endsWith('/'))throw Error('R53 same-origin immutable staged asset directory');
 const local=(p='')=>new URL(p,base).href;
 const prepared=preparedTitle?preparedHandles.get(preparedTitle):null;
 if(preparedTitle&&(!prepared||prepared.client!==client||prepared.nativeCanvas!==nativeCanvas||prepared.base!==base.href||prepared.mode!==r58HDMode))throw Error('R64 single-use prepared source mismatch');
 const rootLayer=layer(nativeCanvas),root=rootLayer.root,oldPointer=nativeCanvas.style.pointerEvents;
 root.dataset.actualR58FourHDMode=r58HDMode;
 const hdBadge=document.createElement('span');
 hdBadge.textContent=r58HDMode==='full-2k'?'HD 2K 來源':'HD 2K 色圖／1K 細節';
 Object.assign(hdBadge.style,{position:'absolute',top:'max(76px, env(safe-area-inset-top))',right:'max(8px,env(safe-area-inset-right))',fontSize:'10px',color:'#e6d7b3',background:'#17201ddd',padding:'3px 6px',borderRadius:'3px',pointerEvents:'none',zIndex:'30'});

 let scene=prepared?.scene??null,view=null,portraits=prepared?.portraits??null,closed=false,raf=0,displayed=null,lastEvidence=null,visible=false,lastAnimation=0;
 if(preparedTitle)preparedHandles.delete(preparedTitle);
 const session=client.snapshot.session;
 let lastPaidGate='',startupStages=[];
 function startupStage(stage){startupStages.push(stage);onEvidence({kind:'r59-progressive-startup-stage',...stage,actualStartupStages:startupStages.slice(),nativeRetained:true});}
 function showNative(){root.style.opacity='0';root.style.pointerEvents='none';nativeCanvas.style.pointerEvents=oldPointer;visible=false;}
 function showThree(){root.style.opacity='1';root.style.pointerEvents='auto';nativeCanvas.style.pointerEvents='none';visible=true;}
 function paidReady(s){const gate=scene.prepareCurrentPaidAssets(s);const sig=JSON.stringify(gate);if(sig!==lastPaidGate){lastPaidGate=sig;onEvidence({kind:'r59-current-paid-source-gate',...gate,session:s.session,sequence:s.sequence,nativeRetained:true,nativeDrawLease:false});}return gate.ready;}
 // Host owns packet freshness: do not modify its clock, threshold, data or draw lease.
 const HANDOFF_WALL_MS=45000,HANDOFF_MAX_DRAWS=3,HANDOFF_POLL_MS=50;
 function freshness(s=client.snapshot){
  const admitted=isAdmittedSpacingFrame(s),fresh=client.isFresh?.()===true;
  // The existing host exposes only an age predicate, not its last wall timestamp.
  // Report the measured age band via that predicate, not an invented exact age.
  const bounds=[100,250,500,1000,1500,2500,5000,10000,30000,60000,120000];
  let lower=null,upper=null;
  for(const n of bounds){if(client.isFresh?.(n)===true){upper=n;break;}lower=n;}
  return {actualNativeSession:s?.session??null,actualNativeSequence:s?.sequence??null,actualNativeTick:s?.tick??null,actualNativePacketAgeBandMs:{gt:lower,lte:upper},actualHostFresh1500ms:fresh,admitted,documentHidden:document.hidden,closed};
 }
 function assertSameCurrent(s=client.snapshot){
  const f=freshness(s);
  if(f.closed||f.documentHidden||!f.admitted||f.actualNativeSession!==session)throw Error('R61 native authority/session changed '+JSON.stringify(f));
  return f;
 }
 function handoffEvent(phase,detail={}){const q={stage:"first_frame_fresh_native_handoff",phase,...detail,nativeRetained:true,nativeDrawLease:false};startupStage(q);}
 const sleep=()=>new Promise(resolve=>setTimeout(resolve,HANDOFF_POLL_MS));
 // The renderer's gate owns its *actual* GL sync object. gl.finish alone
 // never deletes that object, and subsequent submits correctly reject it.
 // Poll the existing zero-wait gate; never synthesize a ready/completed bit.
 async function awaitActualFenceReady(deadline,attempt,phase,before=null){
  let announced=false;
  while(performance.now()<deadline){
   assertSameCurrent();const wall=performance.now();
   const state=scene.gpuFrameState(),receipt=scene.gpuFrameDiagnostics(),health=scene.deviceHealth();
   if(state==='fault'||health.lost||health.uncaptured?.length||receipt.actualFault)throw Error('R64 actual GPU fence fault '+JSON.stringify({attempt,phase,state,receipt,health}));
   if(state==='ready'){
    if(receipt.actualFencePending)throw Error('R64 contradictory actual GPU fence readiness');
    const completed=before?receipt.actualCompletedFences-before.actualCompletedFences:null;
    // Under software gating a fresh submit must have a real fence retirement
    // in addition to gl.finish. Hardware normal rendering uses its existing
    // ungated path and claims no software-fence retirement.
    if(phase==='after_gpu'&&receipt.actualEnabled&&completed!==1)throw Error('R64 expected one actual software fence retirement '+JSON.stringify({before,receipt,completed}));
    const detail={attempt,gatePhase:phase,actualGateState:state,actualGatePollWallMs:Math.round(performance.now()-wall),actualGateReceipt:receipt,actualSoftwareFenceRetired:receipt.actualEnabled&&completed===1};
    handoffEvent('actual_gpu_gate_ready',detail);return detail;
   }
   if(state!=='pending')throw Error('R64 unknown actual GPU gate state '+String(state));
   if(!announced){announced=true;handoffEvent('waiting_for_actual_gpu_fence',{attempt,phase,actualGateReceipt:receipt});}
   showNative();await sleep();
  }
  throw Error('R64 bounded actual GPU fence wait expired '+JSON.stringify({attempt,phase,actualGateReceipt:scene.gpuFrameDiagnostics(),...freshness()}));
 }
 async function currentAfter(previousSequence,deadline,attempt){
  let waitCause='';
  while(performance.now()<deadline){
   const now=client.snapshot,fresh=assertSameCurrent(now);
   if(!fresh.actualHostFresh1500ms||now.sequence<=previousSequence){
    const reason=!fresh.actualHostFresh1500ms?'native_packet_stale':'await_new_native_sequence';
    if(reason!==waitCause){waitCause=reason;handoffEvent('waiting',{attempt,reason,previousSequence,...fresh});}
   }else if(!paidReady(now)){
    if(waitCause!=='paid_source_pending'){waitCause='paid_source_pending';handoffEvent('waiting',{attempt,reason:waitCause,previousSequence,...fresh});}
   }else return now;
   // Yield genuine event-loop turns; no browser reload, no replay, no frozen simulation.
   await sleep();
  }
  throw Error('R61 bounded fresh native handoff expired '+JSON.stringify({attempt,previousSequence,waitCause,...freshness()}));
 }
 async function firstCurrentFrame(){
  const started=performance.now(),deadline=started+HANDOFF_WALL_MS;
  let priorSequence=-1;
  for(let attempt=1;attempt<=HANDOFF_MAX_DRAWS;attempt++){
   await awaitActualFenceReady(deadline,attempt,"before_fresh_packet");
   const s=await currentAfter(priorSequence,deadline,attempt),before=assertSameCurrent(s);
   // A genuinely current packet is necessary before doing any synchronous render.
   if(!before.actualHostFresh1500ms||s!==client.snapshot)continue;
   const ready=scene.gpuFrameState(),gateBefore=scene.gpuFrameDiagnostics();
   if(ready!=="ready"||gateBefore.actualFencePending||gateBefore.actualFault)throw Error("R64 non-ready actual gate at submit "+JSON.stringify(gateBefore));
   priorSequence=s.sequence;
   handoffEvent('draw_started',{attempt,...before});
   const renderStart=performance.now(),e=scene.sync(s,renderStart);
   if(!exactLiveEvidence(s,e,scene,r58HDMode,true))throw Error('R61 first real complete source frame HOLD');
   const gpuStart=performance.now(),gpu=await scene.firstFrameEvidence(),gpuCompletedWall=performance.now();
   if(gpu?.actual_backend!=='webgl2'||!gpu.webgl2_context_confirmed||gpu.device_lost||gpu.uncaptured_errors?.length)throw Error('R61 actual WebGL2 proof HOLD '+JSON.stringify(gpu));
   const actualFence=await awaitActualFenceReady(deadline,attempt,'after_gpu',gateBefore),after=assertSameCurrent();
   const proved=after.actualHostFresh1500ms&&after.actualNativeSequence===s.sequence&&after.actualNativeSession===s.session;
   const detail={attempt,submittedSequence:s.sequence,submittedTick:s.tick,actualSceneSyncMs:Math.round(gpuStart-renderStart),actualGpuCompletionMs:Math.round(gpuCompletedWall-gpuStart),actualFenceRetirement:actualFence,actualHandoffWallMs:Math.round(performance.now()-started),...after,proved};
   handoffEvent(proved?'proved':'held_for_new_packet',{...detail,reason:proved?null:!after.actualHostFresh1500ms?'native_packet_stale_after_gpu':'native_packet_advanced_during_gpu'});
   if(proved&&performance.now()<deadline){
    view.sync(s,e);const uiPacket=assertSameCurrent();
    if(uiPacket.actualHostFresh1500ms&&uiPacket.actualNativeSequence===s.sequence&&performance.now()<deadline)return {initial:s,e,gpu,handoff:{...detail,actualAfterConsoleSync:uiPacket}};
    handoffEvent('held_for_new_packet',{attempt,reason:'native_packet_changed_or_expired_after_console_sync',submittedSequence:s.sequence,...uiPacket});
   }
   // Critical: reject completed but stale render. Native remains visible throughout.
   // Only a sequence strictly newer than the submitted one may be rendered again.
   showNative();if(performance.now()>=deadline)break;
   await sleep();
  }
  throw Error('R61 no fresh completed actual frame within bounded startup handoff '+JSON.stringify({priorSequence,maxDraws:HANDOFF_MAX_DRAWS,elapsedMs:Math.round(performance.now()-started),...freshness()}));
 }
 
 const resize=()=>rootLayer.fit();
 function close(reason){
  if(closed)return;closed=true;cancelAnimationFrame(raf);
  // The true original native canvas was never hidden or given a lease.
  // Remove only the new DOM overlay. Native game remains the same session.
  nativeCanvas.style.pointerEvents=oldPointer;
  window.removeEventListener('resize',resize);document.removeEventListener('visibilitychange',onVisibility);
  try{view?.dispose();}finally{try{portraits?.dispose();}finally{try{scene?.dispose();}finally{if(prepared)loseOwnContext(prepared.canvas);root.remove();}}}
  if(reason)onHold(reason);
 }
 const onVisibility=()=>{if(document.hidden)close('R53 hidden document; native battle retained');};
 try{
  let catalog,barracksAudit;
  if(!prepared){
   startupStage({stage:"catalog_and_portraits",phase:"started"});
   const inputs=await prepareInputs(local);
   ({catalog,barracksAudit,portraits}=inputs);
   startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  }
  if(!isAdmittedSpacingFrame(client.snapshot)||document.hidden)throw Error('R53 actual native current frame changed during preparation');
  view=mountBattleConsole({parent:root,client,...(prepared?{canvas:prepared.canvas}:{}),verifiedPortraits:portraits,expectedBackend:'webgl2',premiumCurrent:true,placementPreview:false,onNativeMenu:()=>close('R53 user returned to real native canvas'),onHold:close,onGesture:q=>onEvidence({kind:'r53-native-command-observation',...q}),probeDirectIron:(shown,at)=>visible&&shown===displayed?scene?.probeDirectIron(shown,at)??null:null});
  if(prepared){scene=prepared.scene;startupStage({stage:"title_prewarm_reused",phase:"settled",ok:true,actualPreparedStages:prepared.stages});}
  else scene=await constructScene({canvas:view.canvas,catalog,assetBase:local(),local,barracksAudit,r58HDMode,startupStage});
  if(scene.backend!=='webgl2'||!isAdmittedSpacingFrame(client.snapshot))throw Error('R53 actual renderer/native host changed');
  const {initial,e,gpu,handoff}=await firstCurrentFrame();
  // Recheck the host after the await; no stale/superseded packet is made visible.
  const finalPacket=assertSameCurrent();
  if(!finalPacket.actualHostFresh1500ms||finalPacket.actualNativeSequence!==initial.sequence)throw Error('R61 native packet changed at visible commit '+JSON.stringify(finalPacket));
  displayed=initial;lastEvidence=e;root.append(hdBadge);
  showThree();
  onEvidence({kind:'actual-r58-four-hd-three-first-frame',r58HDMode,groundHD:e.currentTerrainArt.actualR58FourHDGround,session:initial.session,sequence:initial.sequence,tick:initial.tick,nativeRetained:true,nativeDrawLease:false,sourceReady:true,actualFreshNativeHandoff:handoff,actualStartupStages:startupStages.slice(),actualProgressivePaidSources:e.actualProgressivePaidSources,public:false,physicalPhonePresentation:false,gpu});
 }catch(e){close(String(e));throw e;}
 function frame(now){
  if(closed)return;
  try{
   const s=client.snapshot;
   if(!isAdmittedSpacingFrame(s)||!client.isFresh?.()||s.session!==displayed.session||document.hidden)throw Error('R53 native source/scene changed');
   if(!paidReady(s)){showNative();raf=requestAnimationFrame(frame);return;}
   const g=scene.deviceHealth();
   if(g.lost||g.uncaptured.length)throw Error('R53 renderer fault');
   const state=scene.gpuFrameState();
   if(state==='fault')throw Error('R53 actual GPU queue fault');
   if(state==='pending'){raf=requestAnimationFrame(frame);return;}
   if(s.sequence!==displayed.sequence){
    const e=scene.sync(s,now);if(!exactLiveEvidence(s,e,scene,r58HDMode))throw Error('R53 current source no longer fully renders');
    displayed=s;lastEvidence=e;view.sync(s,e);showThree();onEvidence({kind:'actual-r53-three-native-frame',session:s.session,sequence:s.sequence,tick:s.tick,missing:e.missing.length,nativeDrawLease:false});
   }else if(!visible){showThree();}else if(now-lastAnimation>=100){scene.frame(now);lastAnimation=now;} // conservative 10Hz additional interpolation; native still renders
   raf=requestAnimationFrame(frame);
  }catch(e){close(String(e));}
 }
 window.addEventListener('resize',resize);document.addEventListener('visibilitychange',onVisibility);
 raf=requestAnimationFrame(frame);
 return {get displayedSnapshot(){return displayed;},get evidence(){return lastEvidence;},get retainedNative(){return true;},reply(p){if(!closed)view.reply(p);},dispose:()=>close(null)};
}
