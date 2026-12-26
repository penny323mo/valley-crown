/** Private actual browser integration. Existing official Godot host installed
 * synchronously before startup by runner; no simulation or synthetic states. */
import {createDynamicBattle} from "./dynamic-battle-scene.mjs";
import {mountBattleConsole} from "./battle-console-count.mjs";
import {createTevySettlementPilot as createSettlement} from "./tevy-pilot-count.mjs";
import {createCurrentWoodsPilot as createWoods} from "./current-woods-pilot-count.mjs";
import {countAwareScope} from "./count-aware-scene-authority.mjs";
export async function openActualHostedGame({client,catalog,assetBase,onEvidence,onError,nativeCanvas,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,mapCount,barracksBase,barracksManifestPin,barracksIndependentAudit}){
 if(![2,6].includes(mapCount)||artProfile!=="r190-current-map-"+expectedBackend+"-complete-barracks"||!countAwareScope(client.snapshot,mapCount))throw Error("HOLD actual count-aware explicit authority");
 if(!(nativeCanvas instanceof HTMLCanvasElement)||!client?.snapshot?.active)throw Error("Actual native match/canvas unavailable");
 const rect=nativeCanvas.getBoundingClientRect();if(rect.width<=0||rect.height<=0)throw Error("Native canvas geometry unavailable");
 const old=makeLayer(rect);document.body.append(old);
 // New WebGPU canvas physically covers the live native render. Underlying
 // original canvas remains same rect, alive, and no longer touch-targeted
 // during the private match. Native title/Save menus still existing seam.
 const preserve={visibility:nativeCanvas.style.visibility,pointerEvents:nativeCanvas.style.pointerEvents};
 let scene=null,latest=null,displayedSnapshot=null,raf=0,lastFrame=0,closed=false,nativeFallback=false,countScopeHeld=false;
 const restore=()=>{nativeFallback=true;nativeCanvas.style.visibility=preserve.visibility;nativeCanvas.style.pointerEvents=preserve.pointerEvents;view.hide();old.hidden=true;};
 const view=mountBattleConsole({parent:old,client,onNativeMenu:restore,onHold:onError,onGesture:q=>onEvidence({kind:"ui-routed-request",...q}),expectedBackend});
 try {scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend,artProfile,tevyBase,decoderBase,terrainAssetBase,woodlandAssetBase,mapCount,countAwarePilots:{createSettlement,createWoods},barracksBase,barracksManifestPin,barracksIndependentAudit});}
 catch(e){restore();view.dispose();old.remove();throw e;}
 if(scene.backend!==expectedBackend){restore();throw Error("Actual WebGPU backend unavailable");}
 nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";
 function resize(){
  const q=nativeCanvas.getBoundingClientRect();Object.assign(old.style,{left:q.left+"px",top:q.top+"px",width:q.width+"px",height:q.height+"px"});
 }
 function render(now){
  if(closed)return;if(!nativeFallback){const s=client.snapshot;
   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}
   else if(!countAwareScope(s,mapCount)){if(!countScopeHeld){countScopeHeld=true;latest=scene.sync(s,now);view.sync(s,latest);onEvidence({kind:"scene-snapshot",...latest});onError("HOLD exact count-aware native authority");}}
   else if(countScopeHeld||!latest||latest.session!==s.session||latest.sequence!==s.sequence){try{countScopeHeld=false;latest=scene.sync(s,now);displayedSnapshot=s;view.sync(s,latest);lastFrame=now;onEvidence({kind:"scene-snapshot",...latest});}catch(e){onError(String(e));restore();}}
   else if(now-lastFrame>=1000/30){scene.frame?.(now);lastFrame=now;}
  }raf=requestAnimationFrame(render);
 }
 window.addEventListener("resize",resize);raf=requestAnimationFrame(render);
 return {firstFrameEvidence:()=>scene.firstFrameEvidence(),get evidence(){return latest;},get displayedSnapshot(){return displayedSnapshot;},get nativeFallback(){return nativeFallback;},canvas:view.canvas,host:view.host,
  resumeAfterActualNative(){if(!scene||!countAwareScope(client.snapshot,mapCount)||!client.snapshot.input_allowed)throw Error("Actual native match not resumed");nativeFallback=false;old.hidden=false;latest=null;nativeCanvas.style.visibility="hidden";nativeCanvas.style.pointerEvents="none";},
  reply:p=>view.reply(p),dispose(){closed=true;cancelAnimationFrame(raf);window.removeEventListener("resize",resize);restore();view.dispose();old.remove();scene.dispose();}
 };
}
function makeLayer(r){const e=document.createElement("main");e.dataset.actualPrivateThreeGame="true";Object.assign(e.style,{position:"fixed",left:r.left+"px",top:r.top+"px",width:r.width+"px",height:r.height+"px",zIndex:2147483000,overflow:"hidden",margin:"0",padding:"0"});return e;}
