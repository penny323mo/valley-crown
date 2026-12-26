/** Private actual browser integration. Existing official Godot host installed
 * synchronously before startup by runner; no simulation or synthetic states. */
import {createDynamicBattle} from "./dynamic-battle-scene.mjs";
import {mountBattleConsole} from "./battle-console-portraits.mjs";
import {loadVerifiedCommandPortraits} from "./verified-command-portraits.mjs";
export async function openActualHostedGame({client,catalog,assetBase,onEvidence,onError,nativeCanvas,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,portraitBase=null,portraitManifestPin=null,candidateKeepCourt=false,candidatePaidMass=false,candidateNonwood=false,nonwoodAssetBase=null,candidateFortifiedCourt=false,candidateArchitectureContact=false,drawLease=null,safeViewportRecovery=false,privateStockBatchReview=false}){
 if(expectedBackend!=="webgpu"||artProfile!=="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu"||!candidatePaidMass||!candidateFortifiedCourt||!candidateArchitectureContact||candidateNonwood||!safeViewportRecovery||!drawLease||client?.snapshot?.lineage!==4)throw Error("HOLD exact v4 private integrated authority profile");
 if(!(nativeCanvas instanceof HTMLCanvasElement)||!client?.snapshot?.active)throw Error("Actual native match/canvas unavailable");
 const rect=nativeCanvas.getBoundingClientRect();if(rect.width<=0||rect.height<=0)throw Error("Native canvas geometry unavailable");
 if(safeViewportRecovery&&(!drawLease||expectedBackend!=="webgpu"))throw Error("Actual safe new-only viewport authority requires WebGPU lease");
 if(drawLease&&(typeof drawLease.present!=="function"||typeof drawLease.native!=="function"||typeof drawLease.preload!=="function"))throw Error("HOLD malformed explicit native draw lease");
 // Caller installs explicit drawLease synchronously on actual host before Engine.
 // If a new draft is opened after explicit fallback, lease may already have a
 // valid original mask; do not invent one or acquire native state by guess.
 if(drawLease)drawLease.preload(client.snapshot.session);
 const old=makeLayer(rect);document.body.append(old);
 // New WebGPU canvas physically covers the live native render. Underlying
 // original canvas remains same rect, alive, and no longer touch-targeted
 // during the private match. Native title/Save menus still existing seam.
 const preserve={visibility:nativeCanvas.style.visibility,pointerEvents:nativeCanvas.style.pointerEvents};
 let scene=null,latest=null,displayedSnapshot=null,raf=0,lastFrame=0,closed=false,nativeFallback=false,nativeFallbackReady=false,fallbackEpoch=0;
 let safeRecoveryEvidence=null,actualStockBatchPreloaderPair=null;
 let originalMask=client.snapshot?.native_draw_budget?.suppressed&&Number.isSafeInteger(client.snapshot.native_draw_budget.saved_native_camera_mask)?client.snapshot.native_draw_budget.saved_native_camera_mask:null;
 const finishNativeFallback=()=>{nativeFallbackReady=true;nativeCanvas.style.visibility=preserve.visibility;nativeCanvas.style.pointerEvents=preserve.pointerEvents;view?.hide();old.hidden=true;};
 const restore=(reason="actual-native-lifecycle")=>{
  if(safeViewportRecovery){
   if(nativeFallback)return;
   nativeFallback=true;nativeFallbackReady=false;const epoch=++fallbackEpoch,session=client.snapshot?.session;old.style.pointerEvents="none";drawLease.native("failed");
   const started=performance.now();
   const check=()=>{if(epoch!==fallbackEpoch)return;const s=client.snapshot,n=s?.native_viewport_recovery;
    if(s?.active===false){finishNativeFallback();safeRecoveryEvidence={actual_inactive_title:true,reason};onEvidence({kind:"actual-safe-native-title-inactive",reason});return;}
    if(s?.active===true&&s.session===session&&n?.profile==="r252o-riverwood-viewport-safe-title-v1"&&n.hold===true&&n.actual_paused===true&&s.paused===true&&!s.input_allowed&&n.actual_viewport_disable_3d===true&&n.actual_native_battle_attached===true&&n.actual_old_battle_fallback_forbidden===true&&n.automatic_save===false&&n.automatic_return===false&&n.actual_hold_tick===n.actual_tick&&typeof n.actual_model_identity==="string"&&/^[-]?\d+$/.test(n.actual_model_identity)&&n.actual_model_identity!=="0"){
     safeRecoveryEvidence={reason,session,sequence:s.sequence,actual:n};finishNativeFallback();onEvidence({kind:"actual-safe-native-recovery-canvas-only",...safeRecoveryEvidence});return;
    }
    if(performance.now()-started<30000)setTimeout(check,100);else onError("HOLD native paused save/title recovery not actually confirmed; do not reveal old battlefield");
   };check();return;
  }
  nativeFallback=true;nativeFallbackReady=false;const epoch=++fallbackEpoch;
  if(!drawLease){finishNativeFallback();return;}
  drawLease.native();const start=performance.now();
  // Real original mask readback; inactive original title has no battle world.
  // No "fallback restored" claim until actual native authority reports it.
  const check=()=>{if(epoch!==fallbackEpoch)return;const s=client.snapshot,b=s?.native_draw_budget;
   if(s?.active===false||(b?.suppressed===false&&Number.isSafeInteger(originalMask)&&b.actual_native_camera_mask===originalMask)){finishNativeFallback();onEvidence({kind:"actual-native-draw-fallback-restored",active:s?.active??null,nativeDraw:b??null});return;}
   if(performance.now()-start<8000)setTimeout(check,100);else onError("HOLD original native draw fallback not independently restored");
  };check();
 };
 const renewDraw=s=>{
  if(!drawLease)return;
  const b=s?.native_draw_budget;
  if(b?.suppressed&&Number.isSafeInteger(b.saved_native_camera_mask)&&b.saved_native_camera_mask>0)originalMask=b.saved_native_camera_mask;
  const css=getComputedStyle(view.canvas),r=view.canvas.getBoundingClientRect(),visible=!nativeFallback&&!view.host.hidden&&!old.hidden&&css.visibility==="visible"&&css.display!=="none"&&r.width>0&&r.height>0;
  if(!drawLease.present(s,latest,visible)&&latest?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH")restore();
 };
 let verifiedPortraits,view;
 try{verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});view=mountBattleConsole({verifiedPortraits,parent:old,client,onNativeMenu:()=>restore("actual-user-recovery-menu"),onHold:onError,onGesture:q=>onEvidence({kind:"ui-routed-request",...q}),expectedBackend});}
 catch(e){if(drawLease){drawLease.native("failed");verifiedPortraits?.dispose();old.remove();}throw e;}
 try {scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend,artProfile,tevyBase,decoderBase,terrainAssetBase,woodlandAssetBase,barracksBase,barracksManifestPin,barracksIndependentAudit,candidateKeepCourt,candidatePaidMass,candidateNonwood,nonwoodAssetBase,candidateFortifiedCourt,candidateArchitectureContact,riverwoodLive:true,candidateRiverwoodWaterRelief:true,smoothRiverwoodShore:true,candidateCourtBatch:true,candidateHouseBatch:true,candidateAdaptiveShadow:true,candidateNaturalRiverBank:true,candidateLandscapeDefinition:true,candidateClearWaterCore:true,candidateRiverwoodStaticStockBatch:privateStockBatchReview});}
 catch(e){restore();view.dispose();verifiedPortraits.dispose();old.remove();throw e;}
 if(scene.backend!==expectedBackend){restore();view.dispose();verifiedPortraits.dispose();old.remove();scene.dispose();throw Error("Actual renderer backend unavailable");}
 nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";
 // A/B before first live lease: native is actually paused by the original
 // cold restore, protected by its own preloader window. Never renew stale
 // heartbeat or forge WeakMap authority. Each arm renders the same captured
 // real native snapshot while a current live proof confirms unchanged state.
 if(privateStockBatchReview){
  if(!safeViewportRecovery)throw Error("HOLD private actual count-safe preload required");
  const s=client.snapshot,n=s?.native_viewport_recovery;
  if(!s?.active||!s.paused||s.input_allowed||s.hud.lifecycle_state!=="paused"||!n?.actual_viewport_disable_3d||n.hold)throw Error("HOLD actual current paused native preloader");
  const key=q=>JSON.stringify([q.tick,q.session,q.view,q.hud.bank,q.hud.selected,q.hud.pending,q.stocks,q.sites,q.keeps,q.flags,q.terrain.current_b64,q.terrain.explored_b64,q.terrain.known_terrain_b64,q.actors.map(a=>[a.id,a.kind,a.seat,a.team,a.cell,a.world,a.yaw,a.mode,a.hp,a.selected,a.cargo_amount,a.cargo_material])]);
  const authority=key(s),model=n.actual_model_identity,start=performance.now(),admit=()=>{const q=client.snapshot,t=q?.native_viewport_recovery;if(!q?.active||!q.paused||q.input_allowed||key(q)!==authority||t?.actual_model_identity!==model||!t.actual_viewport_disable_3d||t.hold)throw Error("HOLD paused current native authority changed during exact GPU pair");return q;};
  const pix=()=>new Promise((resolve,reject)=>view.canvas.toBlob(async blob=>{try{if(!blob||blob.type!=="image/png")throw Error("actual GPU canvas PNG readback absent");const b=new Uint8Array(await blob.arrayBuffer());let t="";for(let i=0;i<b.length;i+=32768)t+=String.fromCharCode(...b.subarray(i,i+32768));resolve({png:btoa(t),bytes:b.length,width:view.canvas.width,height:view.canvas.height});}catch(e){reject(e)}},"image/png"));
  try{latest=scene.sync(s,1000);displayedSnapshot=s;view.sync(s,latest);const a=await scene.privateCurrentStockBatchArm("baseline",s,admit()),x=await pix();const b=await scene.privateCurrentStockBatchArm("candidate",s,admit()),y=await pix();const a2=await scene.privateCurrentStockBatchArm("baseline",s,admit()),x2=await pix();const b2=await scene.privateCurrentStockBatchArm("candidate",s,admit()),y2=await pix();const end=admit();
   actualStockBatchPreloaderPair={schema:"vc-r252y-actual-same-native-paused-warmed-abab-stock-batch/1",actualSameCapturedNativePacket:true,actualUnchangedCurrentPausedAuthority:true,actualSameSignedModel:model,actualCapturedSequence:s.sequence,actualCapturedTick:s.tick,actualCurrentNativeEndSequence:end.sequence,actualElapsedMs:performance.now()-start,actualNoLeaseRenewedForStalePacket:true,actualNoNativeInput:true,baseline:{...a,canvas:x},candidate:{...b,canvas:y},baselineReplay:{...a2,canvas:x2},candidateRestore:{...b2,canvas:y2},public:false};
  }catch(e){restore("actual-private-stock-pair-hold");throw e;}
 }
 function resize(){
  const q=nativeCanvas.getBoundingClientRect();Object.assign(old.style,{left:q.left+"px",top:q.top+"px",width:q.width+"px",height:q.height+"px"});
 }
 function render(now){
  if(closed)return;if(!nativeFallback){const s=client.snapshot;
   if(safeViewportRecovery){const health=scene.deviceHealth();if(health.lost||health.uncaptured.length){onEvidence({kind:"actual-webgpu-device-health-fault",health});restore("actual-webgpu-device-health-fault");raf=requestAnimationFrame(render);return;}}
   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}
   else if(!latest||latest.session!==s.session||latest.sequence!==s.sequence){try{latest=scene.sync(s,now);displayedSnapshot=s;view.sync(s,latest);lastFrame=now;renewDraw(s);onEvidence({kind:"scene-snapshot",...latest});}catch(e){if(safeViewportRecovery){onEvidence({kind:"actual-webgpu-sync-fault",error:String(e)});restore("actual-webgpu-sync-fault");}else{onError(String(e));restore();}}}
   else if(now-lastFrame>=1000/30){if(safeViewportRecovery){try{scene.frame?.(now);lastFrame=now;renewDraw(s);}catch(e){onEvidence({kind:"actual-webgpu-frame-fault",error:String(e)});restore("actual-webgpu-frame-fault");}}else{scene.frame?.(now);lastFrame=now;renewDraw(s);}}
  }raf=requestAnimationFrame(render);
 }
 window.addEventListener("resize",resize);raf=requestAnimationFrame(render);
 return {get actualStockBatchPreloaderPair(){return actualStockBatchPreloaderPair;},firstFrameEvidence:()=>scene.firstFrameEvidence(),get evidence(){return latest;},get displayedSnapshot(){return displayedSnapshot;},get nativeFallback(){return nativeFallback;},get nativeFallbackReady(){return nativeFallbackReady;},get safeRecoveryEvidence(){return safeRecoveryEvidence?structuredClone(safeRecoveryEvidence):null;},deviceHealth:()=>scene.deviceHealth(),canvas:view.canvas,host:view.host,
  resumeAfterActualNative(){if(safeViewportRecovery&&nativeFallback)throw Error("Safe recovery requires actual Return to title; no old battle resume");if(!scene||!client.snapshot?.active||!client.snapshot.input_allowed)throw Error("Actual native match not resumed");nativeFallback=false;nativeFallbackReady=false;fallbackEpoch++;old.hidden=false;latest=null;nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";},
  reply:p=>view.reply(p),dispose(){closed=true;cancelAnimationFrame(raf);window.removeEventListener("resize",resize);restore();view.dispose();verifiedPortraits.dispose();old.remove();scene.dispose();}
 };
}
function makeLayer(r){const e=document.createElement("main");e.dataset.actualPrivateThreeGame="true";Object.assign(e.style,{position:"fixed",left:r.left+"px",top:r.top+"px",width:r.width+"px",height:r.height+"px",zIndex:2147483000,overflow:"hidden",margin:"0",padding:"0"});return e;}
