/** R53 source candidate: actual R51/R50 native authority, isolated R48
 * Three scene+HUD. No old renderer host, native draw suppression, save or
 * fallback fabricated. Native still renders underneath; performance HOLD
 * must remain visible until independently qualified. */
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from './r83-startup-admission.mjs';
import {createDynamicBattle} from './r58-four-hd-scene.mjs';
import {mountBattleConsole} from './compatibility-expansion-r48-console.mjs';
import {loadVerifiedCommandPortraitsWithStable as loadVerifiedCommandPortraits} from './verified-command-portraits-stable-r10.mjs';
const pins=Object.freeze({
 budget:{file:'r93-budget-rows.json',bytes:24161,sha256:'91a716a08344732b23c4fd045f33b14316c3bc0a9143c65877b147da4e9dda2b'},
 catalog:{file:'assembled-catalog.json',bytes:51688,sha256:'766c125e6e9556399f575bb2c96a98ae4920805e838bbc37acba3875df8ac381'},
 barracks:{file:'barracks-source.json',bytes:46898,sha256:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'},
 barracksAudit:{file:'independent-barracks-source-audit.json',bytes:6747,sha256:'12444aa29a709307e187590bebd3534296f8dd86154ff99740f35235fb510ab6'},
 portraits:{file:'command-portraits.json',bytes:18225,sha256:'6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff'},
 storehouse:{file:'storehouse-source-manifest.json',bytes:2033,sha256:'d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c'},
 stage:{file:'manifest.json',bytes:2200,sha256:'f3d2d938c504f608dec4a46fe5ceadb49063b487186837983dabefec7eab723c'},
 prototypes:{file:'actual-stage-prototypes-v2.json',bytes:368205,sha256:'2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80'}
});
async function actualJSON(base,pin){
 const url=new URL(pin.file,base);
 if(url.origin!==location.origin)throw Error('R53 only actual same-origin assets');
 const r=await fetch(url,{cache:'no-store',redirect:'error'});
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
export async function openSpacingThreeGame({client,nativeCanvas,assetBase,r58HDMode,startupOptIn,onEvidence=()=>{},onHold=()=>{}}){
 if(!["full-2k","mobile-balanced-2k-diffuse"].includes(r58HDMode))throw Error("R58 explicit four HD mode required");
 if(!isSpacingRendererHostAdmitted(window)||!isAdmittedSpacingFrame(client?.snapshot)||!client.isFresh?.()||!(nativeCanvas instanceof HTMLCanvasElement)||document.hidden)throw Error('R53 native current artist host not admitted');
 const base=new URL(assetBase,location.href);
 if(base.origin!==location.origin||!base.pathname.endsWith('/'))throw Error('R53 same-origin immutable staged asset directory');
 const local=(p='')=>new URL(p,base).href;
 const rootLayer=layer(nativeCanvas),root=rootLayer.root,oldPointer=nativeCanvas.style.pointerEvents;
 root.dataset.actualR58FourHDMode=r58HDMode;
 const hdBadge=document.createElement('span');
 hdBadge.textContent=r58HDMode==='full-2k'?'HD 2K 來源':'HD 2K 色圖／1K 細節';
 Object.assign(hdBadge.style,{position:'absolute',top:'max(76px, env(safe-area-inset-top))',right:'max(8px,env(safe-area-inset-right))',fontSize:'10px',color:'#e6d7b3',background:'#17201ddd',padding:'3px 6px',borderRadius:'3px',pointerEvents:'none',zIndex:'30'});

 let scene=null,view=null,portraits=null,closed=false,raf=0,displayed=null,lastEvidence=null,visible=false,lastAnimation=0;
 const session=client.snapshot.session;
 let lastPaidGate='',startupStages=[],drawTrace=[],warmup=null;
 const diagnosticTrace={mark(phase,s,_unused,submission){drawTrace.push({phase,session:s?.session??null,sequence:s?.sequence??null,tick:s?.tick??null,wallMs:Math.round(performance.now()),actualSubmissionCount:submission??null});if(drawTrace.length>24)drawTrace.shift();}};
 const rendererDiagnostic=q=>onEvidence({kind:'r86-actual-gpu-diagnostic',...q,recentActualDrawTrace:drawTrace.slice()});
 function sceneFamilies(s){
  const keys=new Set();
  for(const a of s.actors)keys.add('actor:'+a.kind+':'+a.team+':'+a.seat);
  for(const a of s.sites)keys.add('site:'+a.kind+':'+a.team+':'+a.done);
  for(const a of s.keeps)keys.add('keep:'+a.team);
  for(const a of s.stocks)keys.add('stock:'+a.kind);
  return [...keys].sort();
 }
 function warmedCurrent(s){
  const current=scene.currentPaidAssetsReady(s),families=sceneFamilies(s);
  return {ready:!!warmup&&current.ready&&current.required.every(x=>warmup.paid.includes(x))&&families.every(x=>warmup.families.includes(x)),current,families};
 }
 function startupStage(stage){startupStages.push(stage);onEvidence({kind:'r59-progressive-startup-stage',...stage,actualStartupStages:startupStages.slice(),nativeRetained:true});}
 function showNative(){root.style.opacity='0';root.style.pointerEvents='none';nativeCanvas.style.pointerEvents=oldPointer;visible=false;}
 function showThree(){root.style.opacity='1';root.style.pointerEvents='auto';nativeCanvas.style.pointerEvents='none';visible=true;}
 function paidReady(s){const gate=scene.prepareCurrentPaidAssets(s);const sig=JSON.stringify(gate);if(sig!==lastPaidGate){lastPaidGate=sig;onEvidence({kind:'r59-current-paid-source-gate',...gate,session:s.session,sequence:s.sequence,nativeRetained:true,nativeDrawLease:client.snapshot?.presentation_lease?.state==="active"});}return gate.ready;}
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
 function handoffEvent(phase,detail={}){const q={stage:"first_frame_fresh_native_handoff",phase,...detail,nativeRetained:true,nativeDrawLease:client.snapshot?.presentation_lease?.state==="active"};startupStage(q);}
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
 async function hiddenWarmupLive(){
  // Native remains visible/active; no input suspension or lease. Exactly
  // ONE actual hidden current draw compiles/uploads real existing scene art.
  // Not a display candidate or proof. No fallback to stale warmup pixels.
  showNative();
  const prepDeadline=performance.now()+22000;
  let s=null;
  while(performance.now()<prepDeadline){
   assertSameCurrent();const current=client.snapshot;
   if(current.startup_transition?.state==='native'&&current.presentation_lease?.state==='native'&&client.isFresh(1200)&&current.input_allowed&&paidReady(current)){s=current;break;}
   await sleep();
  }
  if(!s)throw Error('R86 hidden warmup current source unavailable');
  const before=scene.gpuFrameDiagnostics(),state=scene.gpuFrameState();
  if(state!=='ready'||before.actualFencePending||before.actualFault)throw Error('R86 hidden warmup GPU gate HOLD '+JSON.stringify({state,before}));
  const begin=performance.now(),deadline=begin+45000;
  drawTrace=[];diagnosticTrace.mark('hidden-sync-enter',s);
  startupStage({stage:'r86_hidden_native_live_warmup',phase:'started',session:s.session,sequence:s.sequence,tick:s.tick,nativeVisible:true,nativeLease:false});
  let e;
  try{e=scene.sync(s,begin);}catch(error){rendererDiagnostic({scope:'hidden_unleased_warmup',phase:'scene_sync',reason:String(error)});throw error;}
  diagnosticTrace.mark('hidden-sync-return',s);
  if(!exactLiveEvidence(s,e,scene,r58HDMode,true))throw Error('R86 hidden warmup actual art HOLD '+JSON.stringify({status:e?.status,missing:e?.missing,drawTrace}));
  const proof=await scene.hiddenWarmupFence(s,before,deadline,rendererDiagnostic);
  if(!proof.actualGpuCompletionObserved||!proof.notVisibleFrameProof||root.style.opacity!=='0'||root.style.pointerEvents!=='none')throw Error('R86 actual hidden warmup boundary violated');
  const ready=scene.currentPaidAssetsReady(s);
  warmup={sequence:s.sequence,families:sceneFamilies(s),paid:ready.required.slice()};
  startupStage({stage:'r86_hidden_native_live_warmup',phase:'settled',actualWarmupScene:{session:s.session,sequence:s.sequence,tick:s.tick},actualWarmupGPU:proof,actualDrawTrace:drawTrace.slice(),nativeVisible:true,nativeLease:false,neverDisplayOrCommitWarmup:true,actualWallMs:Math.round(performance.now()-begin)});
 }
 async function frozenFirstFrame(){
  await hiddenWarmupLive();
  // Need an actual fresher publication *after* warmup has completed. Native
  // may advance normally; if a new unwarmed family/lane appears, fail closed
  // while native remains running. Never auto retry a second warmup.
  const afterWarmupPublication=client.snapshot?.sequence??warmup.sequence;
  const intentDeadline=performance.now()+3000;
  let current=null;
  while(performance.now()<intentDeadline){
   assertSameCurrent();const next=client.snapshot;
   if(next.sequence>afterWarmupPublication&&client.isFresh(1200)&&next.input_allowed){const readiness=warmedCurrent(next);if(!readiness.ready)throw Error('R86 new unwarmed source family before intent '+JSON.stringify(readiness));current=next;break;}
   await sleep();
  }
  if(!current)throw Error('R86 no fresh native publication after real hidden warmup');
  freezePending=true;
  const armed=await client.startupPrepare(current,startupOptIn);
  const frozen=armed?.snapshot,t=frozen?.startup_transition,a=armed?.startup_watchdog_ack;
  if(!armed?.accepted||a?.actual_process_callback!==true||a.accepted_pulse<=a.request_pulse||a.accepted_pulse!==t?.actual_watchdog_pulses||armed?.startup_eligibility?.watchdog_post_intent_native_process_pulse!==true||t?.state!=='preparing'||!t.native_changed_process||!t.actual_native_process_disabled||!t.native_3d_enabled||!t.native_simulation_ticks_frozen||frozen.input_allowed||t.actual_match_paused||t.frozen_sequence!==frozen.sequence||t.frozen_tick!==frozen.tick)throw Error('R83 actual native frozen-scene ACK HOLD '+JSON.stringify({reason:armed?.reason,gates:armed?.startup_eligibility??null,status:t}));
  const deadline=performance.now()+t.remaining_ms-200;
  startupStage({stage:'r83_frozen_native_scene',phase:'ack',actualNativeFreeze:t,actualNativeWatchdogAck:a,nativeRetained:true});
  // The factual native canvas remains visible; prevent duplicate input and
  // communicate this deliberate bounded transition, not a game pause/save.
  nativeCanvas.style.pointerEvents='none';
  const notice=document.createElement('div');notice.textContent='正在切換 3D 畫面 · 暫停操作';
  Object.assign(notice.style,{position:'fixed',top:'max(8px,env(safe-area-inset-top))',left:'50%',transform:'translateX(-50%)',padding:'8px 12px',background:'#18231ee8',color:'#f0e0b7',zIndex:2147483500,pointerEvents:'none'});document.body.append(notice);
  try{
   const readiness=warmedCurrent(frozen);if(!readiness.ready)throw Error("R86 actual frozen art not already warmed "+JSON.stringify(readiness));
   const ready=scene.gpuFrameState(),before=scene.gpuFrameDiagnostics();
   if(ready!=='ready'||before.actualFencePending||before.actualFault)throw Error('R83 real GPU gate not ready');
   const drawStarted=performance.now();drawTrace=[];diagnosticTrace.mark('frozen-sync-enter',frozen);
   let e;try{e=scene.sync(frozen,drawStarted);}catch(error){rendererDiagnostic({scope:'exact_final_frame',phase:'scene_sync',reason:String(error),deadlineRemainingMs:Math.round(deadline-performance.now())});throw error;}
   diagnosticTrace.mark('frozen-sync-return',frozen);
   rendererDiagnostic({scope:'exact_final_frame',phase:'scene_sync_complete',actualSyncWallMs:Math.round(performance.now()-drawStarted),deadlineRemainingMs:Math.round(deadline-performance.now()),actualRasterBudget:e?.actualR32RasterBudget??null,actualGate:scene.gpuFrameDiagnostics(),actualHealth:scene.deviceHealth()});
   if(!exactLiveEvidence(frozen,e,scene,r58HDMode,true))throw Error('R83 actual complete frozen frame HOLD');
   const proof=await scene.leaseFrameProof(frozen,before,deadline,rendererDiagnostic);
   // The live host must publish a fresh REAL heartbeat again after the
   // potentially expensive render, but the exact frozen digest/nonce and
   // actual unchanged tick/scene allows its original sequence to be used.
   while(performance.now()<deadline){
    const current=client.snapshot,x=current?.startup_transition;
    if(closed||document.hidden||x?.state!=='preparing'||x.nonce!==t.nonce||x.digest!==t.digest||x.frozen_tick!==t.frozen_tick||current.session!==frozen.session)throw Error('R83 frozen scene cancelled/changed during real render');
    if(client.isFresh(1500)&&isAdmittedSpacingFrame(current))break;
    await sleep();
   }
   if(performance.now()>=deadline||!client.isFresh(1500))throw Error('R83 no current unchanged frozen heartbeat');
   view.sync(frozen,e);
   return {frozen,e,proof,t,deadline,drawWallMs:Math.round(performance.now()-drawStarted)};
  }finally{notice.remove();}
 }
 const resize=()=>rootLayer.fit();
 let activeLeaseId='',leaseFrame=null,leaseBusy=false,ackDeadline=0,freezePending=false;
 const currentLease=()=>client.snapshot?.presentation_lease;
 function ackNative(p){return p?.snapshot?.presentation_lease?.state==='native'&&!p.snapshot.presentation_lease.actual_viewport_disable_3d&&!p.snapshot.presentation_lease.native_changed_3d;}
 function ackLease(p,wanted,id,source){const x=p?.snapshot?.presentation_lease;
  if(!p?.accepted||x?.state!==wanted||x.lease_id!==id||x.ack_frame_sequence!==source.sequence||x.lease_session!==source.session||x.lease_model_instance!==source.presentation_lease.offer.model_instance||
     (wanted==='active'?(!x.actual_viewport_disable_3d||!x.native_changed_3d):x.actual_viewport_disable_3d||x.native_changed_3d))throw Error('R65 actual native lease ACK rejected '+JSON.stringify({reason:p?.reason,status:x}));
  ackDeadline=performance.now()+x.remaining_ms-150;return x;
 }
 async function releaseAndRestore(){
  root.style.pointerEvents='none';nativeCanvas.style.pointerEvents='none';
  const mask=document.createElement('div');mask.textContent='正在恢復原生戰場…';
  Object.assign(mask.style,{position:'absolute',inset:'0',display:'grid',placeItems:'center',background:'#17201d',color:'#e6d7b3',zIndex:'99'});root.append(mask);
  let restored=false;const bound=performance.now()+3500;
  try{
   client.abandonStartupIntent();
   const last=client.snapshot;
   if(last?.startup_transition?.state==='preparing'){const p=await client.startupCancel();restored=ackNative(p)&&!p.snapshot.startup_transition.native_changed_process;}else if(activeLeaseId&&last?.active){const p=await client.release(last,activeLeaseId);restored=ackNative(p);}
  }catch{}
  while(!restored&&performance.now()<bound){
   const x=currentLease();if(x?.state==='native'&&!x.actual_viewport_disable_3d&&!x.native_changed_3d&&client.snapshot?.startup_transition?.state==='native'&&!client.snapshot.startup_transition.native_changed_process){restored=true;break;}
   await sleep();
  }
  if(restored){await Promise.race([new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))),new Promise(r=>setTimeout(r,100))]);}
  return restored;
 }
 async function close(reason){
  if(closed)return;closed=true;cancelAnimationFrame(raf);
  let restored=true;
  // A live/armed lease has to restore native actual property; no fake
  // visible fallback assertion based on CSS alone.
  if(freezePending||client.snapshot?.startup_transition?.state==='preparing'||activeLeaseId||currentLease()?.state==='active'||currentLease()?.state==='armed')restored=await releaseAndRestore();
  nativeCanvas.style.pointerEvents=oldPointer;
  window.removeEventListener('resize',resize);document.removeEventListener('visibilitychange',onVisibility);
  try{view?.dispose();}finally{try{portraits?.dispose();}finally{try{scene?.dispose();}finally{root.remove();}}}
  onEvidence({kind:'r65-native-fallback',actualNativeRestoreAck:restored,nativeRetained:true,actualFallbackPixelsVerified:false,reason:reason??null});
  if(reason||!restored)onHold((reason||'')+(restored?'':' · 原生恢復未確認'));
 }
 async function nextLeaseFrame(prior,deadline,opening=false){
  while(performance.now()<deadline){
   assertSameCurrent();const s=client.snapshot;
   if(s.sequence<=prior||!client.isFresh(1100)||!paidReady(s)){await sleep();continue;}
   const d=scene.gpuFrameDiagnostics();if(scene.gpuFrameState()!=='ready'){await sleep();continue;}
   // Capture before AFTER polling previous software gate.
   const before=scene.gpuFrameDiagnostics();
   const e=scene.sync(s,performance.now());
   if(!exactLiveEvidence(s,e,scene,r58HDMode,opening))throw Error('R65 exact actual native source frame HOLD');
   const proof=await scene.leaseFrameProof(s,before,deadline,rendererDiagnostic);
   if(closed||client.snapshot.session!==s.session||client.snapshot.sequence-s.sequence>2||!client.isFresh(1350))throw Error('R65 current frame superseded before attestation');
   view.sync(s,e);return {s,e,proof};
  }
  throw Error('R65 bounded fresh lease frame unavailable');
 }
 const onVisibility=()=>{if(document.hidden)close('R53 hidden document; native battle retained');};
 try{
  startupStage({stage:"catalog_and_portraits",phase:"started"});
  // Small exact source contracts first; serial, no unbounded startup decode.
  const catalog=await actualJSON(local(),pins.catalog),sourceBudgetIndex=await actualJSON(local(),pins.budget);
  assertSameCurrent();
  const barracks=await actualJSON(local('barracks/'),pins.barracks),barracksAudit=await actualJSON(local('barracks/'),pins.barracksAudit);
  portraits=await loadVerifiedCommandPortraits({assetBase:local('portraits/'),manifestPin:pins.portraits});startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  const initialNativeSnapshot=client.snapshot,initialModel=initialNativeSnapshot?.presentation_lease?.offer?.model_instance;
  if(!client.isFresh(1500)||!initialModel||!initialNativeSnapshot.input_allowed)throw Error("R93 exact fresh native opening before allocation");
  const assertStartupCurrent=()=>!closed&&!document.hidden&&client.snapshot?.session===session&&client.snapshot?.presentation_lease?.offer?.model_instance===initialModel&&isAdmittedSpacingFrame(client.snapshot);
  if(!isAdmittedSpacingFrame(client.snapshot)||document.hidden)throw Error('R53 actual native current frame changed during preparation');
  view=mountBattleConsole({parent:root,client,verifiedPortraits:portraits,expectedBackend:'webgl2',premiumCurrent:true,placementPreview:false,onNativeMenu:()=>close('R53 user returned to real native canvas'),onHold:close,onGesture:q=>onEvidence({kind:'r53-native-command-observation',...q}),probeDirectIron:(shown,at)=>visible&&shown===displayed?scene?.probeDirectIron(shown,at)??null:null});
  scene=await createDynamicBattle({canvas:view.canvas,nativeCanvas,initialNativeSnapshot,sourceBudgetIndex,assertStartupCurrent,catalog,assetBase:local(),diagnosticTrace,progressivePaidAssets:true,onStartupStage:startupStage,r58HDMode,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend:'webgl2',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2',
   tevyBase:local('tevy/'),decoderBase:local('tevy-decoders/'),terrainAssetBase:local('terrain-pbr/'),woodlandAssetBase:local('woodland/'),
   barracksBase:local('barracks/'),barracksManifestPin:pins.barracks,barracksIndependentAudit:barracksAudit,
   candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateOriginalWardenHall:true,candidatePaidMass:true,candidateNonwood:true,candidateIronstoneLedge:true,nonwoodAssetBase:local('nonwood/'),candidateMatureHouse:true,candidateMatureGarrison:true,candidateGarrisonPrecinct:true,
   candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:true,candidateCompletedStorehouse:true,completedStorehouseBase:local('completed-storehouse/'),completedStorehouseManifestPin:pins.storehouse,nativeConstructionStageBase:local('construction-stage/'),nativeConstructionStageManifestPin:pins.stage,nativeConstructionStagePrototypePin:pins.prototypes});
  if(scene.backend!=='webgl2'||!isAdmittedSpacingFrame(client.snapshot))throw Error('R53 actual renderer/native host changed');
  const {frozen,e,proof,t,deadline,drawWallMs}=await frozenFirstFrame();
  displayed=frozen;lastEvidence=e;root.append(hdBadge);
  root.style.opacity='1';root.style.pointerEvents='none';visible=true;
  await Promise.race([new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))),new Promise((_,reject)=>setTimeout(()=>reject(Error('R83 actual browser paint boundary unavailable')),120))]);
  if(performance.now()>=deadline||document.hidden||!client.isFresh(1500))throw Error('R83 committed display deadline/fresh heartbeat HOLD');
  const activated=await client.startupCommit(frozen,proof,root);
  activeLeaseId=activated?.snapshot?.presentation_lease?.lease_id||'';
  if(!activeLeaseId||activated.snapshot.startup_transition.state!=='native'||activated.snapshot.startup_transition.native_changed_process||activated.snapshot.startup_transition.actual_native_process_disabled)throw Error('R83 actual atomic native resume ACK HOLD');
  ackLease(activated,'active',activeLeaseId,frozen);freezePending=false;leaseFrame=frozen;showThree();
  onEvidence({kind:'actual-r83-native-lease-first-frame',r58HDMode,session:frozen.session,sequence:frozen.sequence,tick:frozen.tick,nativeRetained:true,nativeDrawLease:true,actualFrozenScene:t,actualGpuProof:proof,actualNativeAck:activated.snapshot.presentation_lease,actualNativeResume:activated.snapshot.startup_transition,actualFrozenDrawWallMs:drawWallMs,public:false,physicalPhonePresentation:false});
 }catch(e){await close(String(e));throw e;}
 async function frame(now){
  if(closed||leaseBusy)return;leaseBusy=true;
  try{
   const q=currentLease();
   if(document.hidden||q?.state!=='active'||q.lease_id!==activeLeaseId||!q.actual_viewport_disable_3d||performance.now()>=ackDeadline)throw Error('R65 native lease no longer active');
   // Attest only genuinely NEW same-session source frame; no passive read,
   // cached proof or arbitrary animation draw can renew native 3D lease.
   const next=await nextLeaseFrame(leaseFrame.sequence,ackDeadline);
   const renewed=await client.renew(next.s,activeLeaseId,next.proof);
   ackLease(renewed,'active',activeLeaseId,next.s);
   displayed=next.s;leaseFrame=next.s;lastEvidence=next.e;
   onEvidence({kind:'actual-r65-native-lease-renewed',session:next.s.session,sequence:next.s.sequence,tick:next.s.tick,actualNativeAck:renewed.snapshot.presentation_lease,actualGpuProof:next.proof,nativeDrawLease:true});
  }catch(e){await close(String(e));}
  finally{leaseBusy=false;if(!closed)raf=requestAnimationFrame(frame);}
 }
 window.addEventListener('resize',resize);document.addEventListener('visibilitychange',onVisibility);
 raf=requestAnimationFrame(frame);
 return {get displayedSnapshot(){return displayed;},get evidence(){return lastEvidence;},get retainedNative(){return true;},reply(p){if(!closed)view.reply(p);},dispose:()=>close(null)};
}
