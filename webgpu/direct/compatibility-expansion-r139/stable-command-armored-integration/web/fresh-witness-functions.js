// Source-only future harness helper. Embed these functions in one wait_for_function
// page task with trusted existing READ+art predicate. No native input or state change.
function actualNativeStrictGates(q,{requireArtStamp=true,targetBacking=null}={}){
  const r=q?.readback,n=r?.native,l=n?.presentation_lease,t=n?.startup_transition,a=q?.title,c=q?.nativeCanvas,f=r?.freshness;
  const now=performance.now();
  const hostAge=Number.isFinite(f?.actualHostReceivedAtMs)?now-f.actualHostReceivedAtMs:null;
  const artAge=Number.isFinite(a?.actual_art_browser_published_ms)?now-a.actual_art_browser_published_ms:null;
  const gates={booted:r?.booted===true,fresh:r?.nativeFresh===true,active:n?.active===true,wire:n?.schema==='vc-r83-four-watchdog-pulse-transition/1',leaseNative:l?.state==='native',nativeViewportEnabled:l?.actual_viewport_disable_3d===false,transitionNative:t?.state==='native',nativeProcessNotChanged:t?.native_changed_process===false,titleActive:a?.active===true,nativeSeats:a?.seats===4,nativeModelBound:a?.model_bound===true,canvasConnected:c?.connected===true,canvasVisible:c?.visibility==='visible',canvasDisplayed:typeof c?.display==='string'&&c.display!=='none',noOverlay:q?.overlay===false,noServiceWorker:q?.serviceWorker===false,currentHostSchema:f?.schema==='vc-r110-current-host-readback-age/1',hostSnapshotAvailable:f?.hostSnapshotAvailable===true,hostSameSnapshot:f?.sameHostSnapshot===true,hostStrictAge:hostAge!==null&&hostAge>=0&&hostAge<=1500,hostCloneFresh:Number.isFinite(f?.actualAgeBeforeCloneMs)&&f.actualAgeBeforeCloneMs>=0&&f.actualAgeBeforeCloneMs<=1500&&Number.isFinite(f?.actualAgeAfterCloneMs)&&f.actualAgeAfterCloneMs>=0&&f.actualAgeAfterCloneMs<=1500,hostIdentityExact:f?.actualHostFrameSession===n?.session&&f?.actualHostFrameSequence===n?.sequence&&f?.actualHostFrameTick===n?.tick};
  if(requireArtStamp){
    gates.artActualFresh=artAge!==null&&artAge>=0&&artAge<=1500;
    gates.artSameSession=Number.isSafeInteger(a?.actual_art_session)&&a.actual_art_session>0&&a.actual_art_session===n?.session;
    gates.artSameModel=typeof a?.actual_art_model_instance==='string'&&a.actual_art_model_instance===l?.offer?.model_instance;
    gates.artTickMeasured=Number.isSafeInteger(a?.actual_art_tick)&&a.actual_art_tick===a?.tick;
  }
  if(targetBacking){gates.backingExact=c?.width===targetBacking[0]&&c?.height===targetBacking[1];gates.cssExact=Array.isArray(c?.rect)&&c.rect[0]===0&&c.rect[1]===0&&c.rect[2]===targetBacking[0]&&c.rect[3]===targetBacking[1];gates.dprOne=c?.reportedDevicePixelRatio===1&&c?.effectiveBackingDpr?.[0]===1&&c?.effectiveBackingDpr?.[1]===1;}
  return {gates,all:Object.values(gates).every(x=>x===true),hostAgeMs:hostAge,artAgeMs:artAge,actualNativeTick:n?.tick??null,actualArtTick:a?.actual_art_tick??null,actualNativeSession:n?.session??null,actualNativeSequence:n?.sequence??null,actualNativeModel:l?.offer?.model_instance??null,actualArtSession:a?.actual_art_session??null,actualArtModel:a?.actual_art_model_instance??null,actualHostReason:f?.lastHostHoldReason??r?.reason??null,actualCloneMs:f?.actualCloneDurationMs??null,sampledBrowserMs:now};
}
function captureOneAtomicCurrentNativeSample(read,artGate,opts={}){
  const started=performance.now();
  let q=read(),d=actualNativeStrictGates(q,opts),artReady=false,artError='';
  // Keep product-specific readiness separate from transport safety. Do not
  // clone all fields on ordinary failed-poll cycles; preserve diagnostic only.
  if(d.all){try{artReady=artGate(q)===true;}catch(e){artError=String(e).slice(0,300);}}
  // Product phase predicate is not necessarily art. Keep the strict
  // actual native/readback gates unchanged; when they all pass, preserve
  // exact command semantics even if the current requested predicate fails.
  const h=q?.readback?.native?.hud, route=q?.title?.native_command_route_trace;
  const phaseObservation=d.all?{predicateMatched:artReady,model:q?.readback?.native?.presentation_lease?.offer?.model_instance??null,nativeTick:q?.readback?.native?.tick??null,pending:h?.pending??null,status:h?.status??null,selected:h?.selected??null,siteCount:q?.readback?.native?.sites?.length??null,commandRows:h?.commands?.filter(x=>['barracks','stable','deck_open','deck_close','build'].includes(x.action))??[],routeSchema:route?.schema??null,routeProfile:route?.actual_trace_profile??null,actualRootInputRegistered:route?.actual_root_input_registered??null,actualRootEvents:route?.actual_root_events??null,actualScopeSkippedRaw:route?.actual_scope_skipped_raw??null,actualRegisteredActions:route?.actual_registered_command_actions??null,actualGridCommit:q?.title?.r137_command_grid_commit??null,actualPrivateBodyEnabled:q?.title?.native_armored_spear_private?.private_enabled??null,actualPrivateLeatherEnabled:q?.title?.native_armored_spear_private?.native_leather_semantic_source?.enabled??null,routeSerial:route?.serial??null,routeLastRows:route?.rows?.slice(-12)??[]}:null;
  let last={...d,artReady,artError,actualPhaseObservation:phaseObservation,actualSampleElapsedMs:performance.now()-started};
  const old=window.__vcCurrentNativeWitnessDiagnostic;
  const prev=old?.phaseLabel===opts.phaseLabel?old:null;
  const failed=Object.keys(d.gates).filter(k=>!d.gates[k]);
  if(!artReady)failed.push('artGate');
  const counts={...(prev?.failedGateCounts??{})};for(const k of failed)counts[k]=(counts[k]??0)+1;
  window.__vcCurrentNativeWitnessDiagnostic={phaseLabel:opts.phaseLabel??null,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last,lastStrictPhaseObservation:phaseObservation??prev?.lastStrictPhaseObservation??null};
  if(!d.all||!artReady)return false;
  // Same JS task: structured clone of current evidence, no second page.evaluate
  // race between readiness and readback. Strict age still must survive clone.
  const immutableData=structuredClone(q);
  const end=actualNativeStrictGates(immutableData,opts);
  if(!end.all){
    const f=Object.keys(end.gates).filter(k=>!end.gates[k]);
    for(const k of f)counts[k]=(counts[k]??0)+1;
    window.__vcCurrentNativeWitnessDiagnostic={phaseLabel:opts.phaseLabel??null,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last:{...end,artReady,artError,actualSampleElapsedMs:performance.now()-started,phase:'after_full_clone'},lastStrictPhaseObservation:phaseObservation??prev?.lastStrictPhaseObservation??null};
    return false;
  }
  // Preserve actual capture data from the qualified observation. The subsequent
  // screenshot must independently have fresh same identity pre/post, not solely
  // this result. No claim exact simulation tick of compositor frame.
  return {q:immutableData,actualWitness:{...end,artReady,actualSampleElapsedMs:performance.now()-started,actualSameTaskReadAndGate:true,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts}};
}
