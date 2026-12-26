/** Private actual browser integration. Existing official Godot host installed
 * synchronously before startup by runner; no simulation or synthetic states. */
import {createDynamicBattle} from "./dynamic-battle-scene.mjs";
import {mountBattleConsole} from "./battle-console-portraits.mjs";
import {loadVerifiedCommandPortraits} from "./verified-command-portraits.mjs";
export async function openActualHostedGame({client,catalog,assetBase,onEvidence,onError,nativeCanvas,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,portraitBase=null,portraitManifestPin=null,candidateKeepCourt=false,candidatePaidMass=false,candidateNonwood=false,nonwoodAssetBase=null,candidateFortifiedCourt=false,candidateArchitectureContact=false,drawLease=null}){
 if(expectedBackend!=="webgpu"||artProfile!=="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu"||!candidatePaidMass||!candidateFortifiedCourt||!candidateArchitectureContact||candidateNonwood||!drawLease||client?.snapshot?.lineage!==4)throw Error("HOLD exact v4 private integrated authority profile");
 if(!(nativeCanvas instanceof HTMLCanvasElement)||!client?.snapshot?.active)throw Error("Actual native match/canvas unavailable");
 const rect=nativeCanvas.getBoundingClientRect();if(rect.width<=0||rect.height<=0)throw Error("Native canvas geometry unavailable");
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
 let originalMask=client.snapshot?.native_draw_budget?.suppressed&&Number.isSafeInteger(client.snapshot.native_draw_budget.saved_native_camera_mask)?client.snapshot.native_draw_budget.saved_native_camera_mask:null;
 const finishNativeFallback=()=>{nativeFallbackReady=true;nativeCanvas.style.visibility=preserve.visibility;nativeCanvas.style.pointerEvents=preserve.pointerEvents;view.hide();old.hidden=true;};
 const restore=()=>{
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
 try{verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});view=mountBattleConsole({verifiedPortraits,parent:old,client,onNativeMenu:restore,onHold:onError,onGesture:q=>onEvidence({kind:"ui-routed-request",...q}),expectedBackend});}
 catch(e){if(drawLease){drawLease.native("failed");verifiedPortraits?.dispose();old.remove();}throw e;}
 try {scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend,artProfile,tevyBase,decoderBase,terrainAssetBase,woodlandAssetBase,barracksBase,barracksManifestPin,barracksIndependentAudit,candidateKeepCourt,candidatePaidMass,candidateNonwood,nonwoodAssetBase,candidateFortifiedCourt,candidateArchitectureContact,riverwoodLive:true,candidateRiverwoodWaterRelief:true,smoothRiverwoodShore:true,candidateCourtBatch:true,candidateHouseBatch:true,candidateAdaptiveShadow:true,candidateNaturalRiverBank:true,candidateLandscapeDefinition:true,candidateClearWaterCore:true});}
 catch(e){restore();view.dispose();verifiedPortraits.dispose();old.remove();throw e;}
 if(scene.backend!==expectedBackend){restore();view.dispose();verifiedPortraits.dispose();old.remove();scene.dispose();throw Error("Actual renderer backend unavailable");}
 nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";
 function resize(){
  const q=nativeCanvas.getBoundingClientRect();Object.assign(old.style,{left:q.left+"px",top:q.top+"px",width:q.width+"px",height:q.height+"px"});
 }
 function render(now){
  if(closed)return;if(!nativeFallback){const s=client.snapshot;
   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}
   else if(!latest||latest.session!==s.session||latest.sequence!==s.sequence){try{latest=scene.sync(s,now);displayedSnapshot=s;view.sync(s,latest);lastFrame=now;renewDraw(s);onEvidence({kind:"scene-snapshot",...latest});}catch(e){onError(String(e));restore();}}
   else if(now-lastFrame>=1000/30){scene.frame?.(now);lastFrame=now;renewDraw(s);}
  }raf=requestAnimationFrame(render);
 }
 window.addEventListener("resize",resize);raf=requestAnimationFrame(render);
 return {firstFrameEvidence:()=>scene.firstFrameEvidence(),get evidence(){return latest;},get displayedSnapshot(){return displayedSnapshot;},get nativeFallback(){return nativeFallback;},get nativeFallbackReady(){return nativeFallbackReady;},canvas:view.canvas,host:view.host,
  resumeAfterActualNative(){if(!scene||!client.snapshot?.active||!client.snapshot.input_allowed)throw Error("Actual native match not resumed");nativeFallback=false;nativeFallbackReady=false;fallbackEpoch++;old.hidden=false;latest=null;nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";},
  reply:p=>view.reply(p),dispose(){closed=true;cancelAnimationFrame(raf);window.removeEventListener("resize",resize);restore();view.dispose();verifiedPortraits.dispose();old.remove();scene.dispose();}
 };
}
function makeLayer(r){const e=document.createElement("main");e.dataset.actualPrivateThreeGame="true";Object.assign(e.style,{position:"fixed",left:r.left+"px",top:r.top+"px",width:r.width+"px",height:r.height+"px",zIndex:2147483000,overflow:"hidden",margin:"0",padding:"0"});return e;}
