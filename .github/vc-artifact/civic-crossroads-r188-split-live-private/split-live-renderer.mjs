/** Private dual-process live renderer. Actual raw packets from isolated Godot
 * authority via Playwright authenticated binding; no simulation/save state here. */
import {installBridge,worldToLogical} from "./bridge-client.mjs";
import {createDynamicBattle} from "./dynamic-battle-scene.mjs";
import {mountBattleConsole} from "./battle-console.mjs";
export function installSplitClient(nonce){
 if(typeof nonce!=="string"||nonce.length!==64||window.__R185)throw Error("single authenticated private relay required");
 const q={errors:[],replies:[],requests:[],latest:null,game:null,received:0};
 q.client=installBridge(window,{onSnapshot:s=>{q.latest=s;q.received++;},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
 window.ValleyCrownRenderBridge.attach(encoded=>{
  // Only transport; the original Godot native bridge performs all authority,
  // payment, path, visibility and gameplay work.
  window.__VC_SPLIT_REQUEST({nonce,encoded}).catch(e=>q.errors.push(String(e)));
 });
 q.project=worldToLogical;window.__R185=q;
 return {installed:true};
}
export async function openSplitGame({catalog,assetBase}){
 const q=window.__R185;if(!q?.client.snapshot?.active||q.game)throw Error("active real native relay required");
 const old=document.createElement("main");old.dataset.actualPrivateSplitThreeGame="true";Object.assign(old.style,{position:"fixed",inset:"0",overflow:"hidden",margin:"0",padding:"0"});document.body.append(old);
 let scene,latest=null,displayed=null,raf=0,closed=false,held=false;
 const hold=e=>{q.errors.push(String(e));held=true;};
 const view=mountBattleConsole({parent:old,client:q.client,onNativeMenu:()=>hold("original native menu exists only in actual separate authority browser"),onHold:hold,onGesture:r=>q.requests.push(r),expectedBackend:"webgpu"});
 try{scene=await createDynamicBattle({canvas:view.canvas,catalog,assetBase,pixelRatio:Math.min(devicePixelRatio||1,2),expectedBackend:"webgpu",artProfile:"tevy-current",tevyBase:assetBase+"tevy/",decoderBase:assetBase+"tevy-decoders/",terrainAssetBase:assetBase+"terrain-pbr/"});}
 catch(e){view.dispose();old.remove();throw e;}
 if(scene.backend!=="webgpu"){view.dispose();old.remove();scene.dispose();throw Error("actual separate WebGPU backend required");}
 function render(now){
  if(closed)return;
  try{
   const s=q.client.snapshot;
   if(!s?.active)hold("actual native authority session inactive");
   else if(!held&&(!latest||latest.session!==s.session||latest.sequence!==s.sequence)){
    latest=scene.sync(s,now);displayed=s;view.sync(s,latest);
   }else if(!held)scene.frame?.(now);
  }catch(e){hold(e)}
  raf=requestAnimationFrame(render);
 }
 q.game={firstFrameEvidence:()=>scene.firstFrameEvidence(),get evidence(){return latest;},get displayedSnapshot(){return displayed;},get nativeFallback(){return held;},canvas:view.canvas,host:view.host,reply:p=>view.reply(p),dispose(){closed=true;cancelAnimationFrame(raf);view.dispose();old.remove();scene.dispose();}};
 raf=requestAnimationFrame(render);
 return {actualSeparateLiveRenderer:true,actualBackend:scene.backend};
}
