from pathlib import Path
import hashlib,json,difflib
d=Path(__file__).parent
base=Path('/tmp/vc-r83-prep/native-watchdog-pulse/web-overlay/runtime')
def rep(s,a,b):
 assert s.count(a)==1,(s.count(a),a);return s.replace(a,b)
# Use exact source template, not admitted filled public stage. All native wire
# remains R83; R86 is a new renderer-only source candidate.
p=base/'r58-four-hd-scene.mjs';old=p.read_text();s=old
s=rep(s,' function prepareCurrentPaidAssets(s){',''' function currentPaidAssetsReady(s){
  if(!progressivePaidAssets)return {ready:true,required:[],lanes:paidReceipt(),readOnly:true};
  if(progressiveDisposed||!currentScope(s))throw Error("HOLD progressive current paid source scope");
  const required=requiredPaidLanes(s);
  return {ready:required.every(id=>paidLanes[id].state==="ready"),required,lanes:paidReceipt(),readOnly:true};
 }
 function prepareCurrentPaidAssets(s){''')
s=rep(s,'return {backend:actualBackend,prepareCurrentPaidAssets,','return {backend:actualBackend,prepareCurrentPaidAssets,currentPaidAssetsReady,')
needle='async leaseFrameProof(s,before,deadline){if(!activeScope||lastSession!==s.session||lastSequence!==s.sequence||lastEvidence?.sequence!==s.sequence)throw Error(\'R65 exact actual last scene source mismatch\');return attestActualLeaseFrame({renderer,gl,frame:s,evidence:lastEvidence,gate:r29Gate,health:()=>({lost,uncaptured}),before,deadline});}'
s=rep(s,needle,'''async leaseFrameProof(s,before,deadline,onDiagnostic){if(!activeScope||lastSession!==s.session||lastSequence!==s.sequence||lastEvidence?.sequence!==s.sequence)throw Error('R86 exact actual last scene source mismatch');return attestActualLeaseFrame({renderer,gl,frame:s,evidence:lastEvidence,gate:r29Gate,health:()=>({lost,uncaptured}),before,deadline,onDiagnostic});},async hiddenWarmupFence(s,before,deadline,onDiagnostic){if(!activeScope||lastSession!==s.session||lastSequence!==s.sequence||lastEvidence?.sequence!==s.sequence||s.startup_transition?.state!=='native'||!s.input_allowed)throw Error('R86 hidden warmup must be actual live unleased frame');return attestActualLeaseFrame({renderer,gl,frame:s,evidence:lastEvidence,gate:r29Gate,health:()=>({lost,uncaptured}),before,deadline,hiddenWarmup:true,onDiagnostic});}''')
(d/'r58-four-hd-scene.mjs').write_text(s)
(d/'scene.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='r83/scene',tofile='r86/scene')))
p=base/'r58-four-hd-integrate.mjs';old=p.read_text();s=old
s=rep(s," let lastPaidGate='',startupStages=[];",""" let lastPaidGate='',startupStages=[],drawTrace=[],warmup=null;
 const diagnosticTrace={mark(phase,s,_unused,submission){drawTrace.push({phase,session:s?.session??null,sequence:s?.sequence??null,tick:s?.tick??null,wallMs:Math.round(performance.now()),actualSubmissionCount:submission??null});if(drawTrace.length>24)drawTrace.shift();}};
 const rendererDiagnostic=q=>onEvidence({kind:'r86-actual-gpu-diagnostic',...q,recentActualDrawTrace:drawTrace.slice()});
 function sceneFamilies(s){
  const keys=new Set();
  for(const a of s.actors)keys.add('actor:'+a.kind+':'+a.team);
  for(const a of s.sites)keys.add('site:'+a.kind+':'+a.team+':'+a.done);
  for(const a of s.keeps)keys.add('keep:'+a.team);
  for(const a of s.stocks)keys.add('stock:'+a.kind);
  return [...keys].sort();
 }
 function warmedCurrent(s){
  const current=scene.currentPaidAssetsReady(s),families=sceneFamilies(s);
  return {ready:!!warmup&&current.ready&&current.required.every(x=>warmup.paid.includes(x))&&families.every(x=>warmup.families.includes(x)),current,families};
 }""")
mark=' async function frozenFirstFrame(){'
s=rep(s,mark,''' async function hiddenWarmupLive(){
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
'''+mark)
a=s.index('  // Prewarm assets on live native state; do not freeze during downloads.',s.index(mark));b=s.index('  freezePending=true;',a)
s=s[:a]+'''  await hiddenWarmupLive();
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
'''+s[b:]
s=rep(s,'   if(!paidReady(frozen))throw Error("R83 actual frozen paid assets not ready");','   const readiness=warmedCurrent(frozen);if(!readiness.ready)throw Error("R86 actual frozen art not already warmed "+JSON.stringify(readiness));')
s=rep(s,"   const drawStarted=performance.now(),e=scene.sync(frozen,drawStarted);","""   const drawStarted=performance.now();drawTrace=[];diagnosticTrace.mark('frozen-sync-enter',frozen);
   let e;try{e=scene.sync(frozen,drawStarted);}catch(error){rendererDiagnostic({scope:'exact_final_frame',phase:'scene_sync',reason:String(error),deadlineRemainingMs:Math.round(deadline-performance.now())});throw error;}
   diagnosticTrace.mark('frozen-sync-return',frozen);
   rendererDiagnostic({scope:'exact_final_frame',phase:'scene_sync_complete',actualSyncWallMs:Math.round(performance.now()-drawStarted),deadlineRemainingMs:Math.round(deadline-performance.now()),actualRasterBudget:e?.actualR32RasterBudget??null,actualGate:scene.gpuFrameDiagnostics(),actualHealth:scene.deviceHealth()});""")
# Only current frozen actual proof now uses precise onDiagnostic.
s=rep(s,'const proof=await scene.leaseFrameProof(frozen,before,deadline);','const proof=await scene.leaseFrameProof(frozen,before,deadline,rendererDiagnostic);')
s=rep(s,'scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase:local(),progressivePaidAssets:true','scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase:local(),diagnosticTrace,progressivePaidAssets:true')
s=s.replace('await scene.leaseFrameProof(s,before,deadline);','await scene.leaseFrameProof(s,before,deadline,rendererDiagnostic);')
(d/'r58-four-hd-integrate.mjs').write_text(s)
(d/'integrate.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='r83/integrate',tofile='r86/integrate')))
oldatt=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-private-stage/runtime/r65-frame-attest.mjs').read_text()
(d/'attest.patch').write_text(''.join(difflib.unified_diff(oldatt.splitlines(True),(d/'r65-frame-attest.mjs').read_text().splitlines(True),fromfile='r83/attest',tofile='r86/attest')))
print('source-only overlay generated')
