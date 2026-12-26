"use strict";
// Actual browser-only fault and raw native recovery proof. No production
// device hook, no model injection, no direct command/token dispatch,
// no synthetic save bytes and no automatic save/return.
const assert=require("node:assert/strict"),crypto=require("node:crypto"),fs=require("node:fs"),path=require("node:path");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
async function installActualDeviceWitness(page){
 const setup=await page.evaluate(()=>{
  const proto=globalThis.GPUAdapter?.prototype,desc=proto&&Object.getOwnPropertyDescriptor(proto,"requestDevice");
  if(!desc||typeof desc.value!=="function"||!desc.configurable||window.__R268ActualDeviceWitness)throw Error("actual GPUAdapter requestDevice witness unavailable");
  const original=desc.value,devices=[],lost=[];
  Object.defineProperty(proto,"requestDevice",{...desc,value:async function(...args){const device=await original.apply(this,args);devices.push(device);device.lost.then(e=>lost.push({index:devices.indexOf(device),reason:e.reason,message:e.message,at:Date.now()}));return device;}});
  window.__R268ActualDeviceWitness={devices,lost,restore:()=>Object.defineProperty(proto,"requestDevice",desc)};
  return {installed:true,actualDeviceCount:devices.length};
 });
 assert.deepEqual(setup,{installed:true,actualDeviceCount:0});
}
async function runActualRecovery({page,receipt,save,out,inspectVersion}){
 assert(typeof inspectVersion==="function");
 const key="valley-crown.three.v1.realm.session.civic-crossroads-timber.v1.4";
 const storage=()=>page.evaluate(async()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage).sort(),idb:(await indexedDB.databases()).map(x=>x.name).sort()}));
 const state=()=>page.evaluate(()=>{const s=window.__R185.client.snapshot,h=window.ValleyCrownRenderBridge,c=document.querySelector("canvas#canvas"),r=c?.getBoundingClientRect();return {session:s?.session,tick:s?.tick,sequence:s?.sequence,active:s?.active,input:s?.input_allowed,paused:s?.paused,lifecycle:s?.hud?.lifecycle_state,commands:s?.hud?.lifecycle_commands??[],recovery:s?.native_viewport_recovery??null,bank:s?.hud?.bank,focus:s?.view?.focus,zoom:s?.view?.orthographic_size,current:s?.terrain?.current_b64,explored:s?.terrain?.explored_b64,rect:r?[r.x,r.y,r.width,r.height]:null,nativeVisible:c&&getComputedStyle(c).visibility==="visible"&&getComputedStyle(c).pointerEvents!=="none",hostState:h.native_draw_state};});
 const ck=(ok,msg)=>{receipt.checks.push({ok:!!ok,msg});save();assert(ok,msg)};
 const before=await state(),healthy=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());
 ck(before.active&&before.session>0&&before.lifecycle==="battle"&&before.input&&!before.paused&&before.recovery?.profile==="r268-viewport-safe-title-recovery-v1"&&!before.recovery.hold&&before.recovery.actual_viewport_disable_3d&&healthy.actual_backend==="webgpu"&&healthy.actual_gpu_queue_completed&&!healthy.device_lost&&!healthy.uncaptured_errors.length,"actual current healthy WebGPU battle before controlled real loss");
 const initial=await storage();assert.deepEqual(initial.session,[]);assert.deepEqual(initial.idb,[]);assert(!Object.hasOwn(initial.local,key),"disposable actual recovery profile must begin with no own slot");
 receipt.actualR268Recovery={scope:"actual real WebGPU device destruction and native CanvasLayer raw Save/cancel/Return, no automatic write or return",key,session:before.session,beforeTick:before.tick,beforeSequence:before.sequence,initialLocalKeys:Object.keys(initial.local),actualLegacyFallbackAllowed:false,rawControls:[],screenshots:[],actualNativeSaveOnly:false,actualTitleReturn:false};save();
 receipt.actualDiagnosticStage="actual_controlled_real_gpu_device_loss";save();
 const fault=await page.evaluate(()=>{const w=window.__R268ActualDeviceWitness;if(!w||w.devices.length!==1||w.lost.length)throw Error("exact one actual live Three GPUDevice required");const d=w.devices[0];if(!(d instanceof GPUDevice))throw Error("actual GPUDevice identity missing");w.restore();const at=Date.now();d.destroy();return {actualDeviceDestroyed:true,deviceCount:w.devices.length,at};});
 receipt.actualR268Recovery.actualFault=fault;save();
 await page.waitForFunction(()=>window.__R268ActualDeviceWitness?.lost.some(x=>x.index===0&&x.reason==="destroyed"),null,{timeout:15000});
 receipt.actualR268Recovery.actualDeviceLost=await page.evaluate(()=>window.__R268ActualDeviceWitness.lost.slice());save();
 await page.waitForFunction(session=>{const q=window.__R185,s=q.client.snapshot,r=s?.native_viewport_recovery,c=document.querySelector("canvas#canvas");return s?.session===session&&s.active&&s.paused&&!s.input_allowed&&s.hud.lifecycle_state==="paused"&&r?.hold===true&&r.actual_native_battle_attached===true&&r.actual_viewport_disable_3d===true&&r.actual_paused===true&&r.actual_old_battle_fallback_forbidden===true&&r.automatic_save===false&&r.automatic_return===false&&c&&getComputedStyle(c).visibility==="visible"&&getComputedStyle(c).pointerEvents!=="none";},before.session,{timeout:45000});
 const held=await state();receipt.actualR268Recovery.held=held;save();ck(held.recovery.actual_model_identity===before.recovery.actual_model_identity&&held.tick===held.recovery.actual_hold_tick&&held.commands.some(x=>x.action==="request_save")&&held.commands.some(x=>x.action==="request_title")&&!held.commands.some(x=>x.action==="resume")&&held.nativeVisible,"actual same authoritative battle paused, old 3D stays disabled, actual Save/Return available, Resume absent");
 assert.deepEqual(await storage(),initial);receipt.actualR268Recovery.noAutomaticWrite=true;save();
 const shot=async(label)=>{const b=await page.screenshot({scale:"css",timeout:30000});const file=label+".png";fs.writeFileSync(path.join(out,file),b,{flag:"wx"});receipt.actualR268Recovery.screenshots.push({file,sha256:H(b),bytes:b.length,kind:"actual native recovery/title UI; not old battlefield",unmodified:true});save();};
 await shot("actual-r268-native-safe-held");
 const wait=async(kind)=>{await page.waitForFunction(({kind,session})=>{const s=window.__R185.client.snapshot;if(kind==="title")return s?.active===false&&s.session===0;return s?.active&&s.session===session&&s.hud.lifecycle_state===kind&&s.paused&&!s.input_allowed&&s.native_viewport_recovery?.hold===true;},{kind,session:held.session},{timeout:45000});const s=await state();if(kind!=="title")ck(s.tick===held.tick&&s.recovery.actual_viewport_disable_3d===true&&s.recovery.actual_native_battle_attached===true&&!s.commands.some(x=>x.action==="resume"),"actual recovery remains frozen and no legacy draw/Resume during "+kind);return s;};
 // Native actual CanvasLayer control hit, not a direct bridge lifecycle call.
 const raw=async(action,expected)=>{
  const anchor=await page.evaluate(({action,session,tick})=>{
   const q=window.__R185,s=q.client.snapshot,c=document.querySelector("canvas#canvas"),row=s.hud.lifecycle_commands.filter(x=>x.action===action);
   if(!s.active||s.session!==session||s.tick!==tick||!s.paused||s.input_allowed||!s.native_viewport_recovery?.hold||row.length!==1||!c||getComputedStyle(c).visibility!=="visible"||getComputedStyle(c).pointerEvents==="none")throw Error("actual recovery native visible button absent "+action);
   const r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,[x,y,w,h]=row[0].rect,point=[Math.round(r.left+(x+w/2-vx)*r.width/vw),Math.round(r.top+(y+h/2-vy)*r.height/vh)];
   if(document.elementFromPoint(...point)!==c||w*r.width/vw<43.9||h*r.height/vh<43.9)throw Error("actual native recovery button obscured or below44px "+action);
   const plan={action,label:row[0].label,token:row[0].token,point,rect:row[0].rect,cssSize:[w*r.width/vw,h*r.height/vh],session:s.session,tick:s.tick,sequence:s.sequence,actualCanvas:[r.x,r.y,r.width,r.height],atMs:Date.now()};
   const old=window.__R268RawRecoveryPointer;if(old?.listener)for(const type of ["pointerdown","pointerup","pointercancel"])document.removeEventListener(type,old.listener,true);
   const witness={plan,events:[]};witness.listener=e=>{if(e.pointerType!=="touch")return;const n=q.client.snapshot,rr=c.getBoundingClientRect(),rows=n?.hud?.lifecycle_commands??[],cur=rows.filter(z=>z.action===action&&z.token===plan.token&&z.label===plan.label),age=Date.now()-plan.atMs;
    const same=n?.session===plan.session&&n.tick===plan.tick&&n.paused&&!n.input_allowed&&n.native_viewport_recovery?.hold&&cur.length===1&&JSON.stringify(cur[0].rect)===JSON.stringify(plan.rect)&&JSON.stringify([rr.x,rr.y,rr.width,rr.height])===JSON.stringify(plan.actualCanvas);
    witness.events.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,at:[e.clientX,e.clientY],ageMs:age,same:!!same,canvasHit:e.target===c&&document.elementFromPoint(e.clientX,e.clientY)===c,session:n?.session,tick:n?.tick,sequence:n?.sequence,actualCurrentToken:cur[0]?.token??null});if(e.type==="pointerup"||e.type==="pointercancel")for(const type of ["pointerdown","pointerup","pointercancel"])document.removeEventListener(type,witness.listener,true);
   };window.__R268RawRecoveryPointer=witness;for(const type of ["pointerdown","pointerup","pointercancel"])document.addEventListener(type,witness.listener,{capture:true,passive:true});
   return plan;
  },{action,session:held.session,tick:held.tick});
  receipt.actualR268Recovery.rawControls.push(anchor);save();
  // Real physical touch on original native canvas at current exact button.
  await page.touchscreen.tap(...anchor.point);
  const actualPointer=await page.evaluate(()=>window.__R268RawRecoveryPointer?.events??[]);anchor.actualPointer=actualPointer;save();
  assert.deepEqual(actualPointer.map(e=>e.type),["pointerdown","pointerup"]);assert(actualPointer.every(e=>e.trusted&&e.pointerType==="touch"&&e.same&&e.canvasHit&&e.session===anchor.session&&e.tick===anchor.tick&&e.actualCurrentToken===anchor.token&&e.ageMs>=0&&e.ageMs<=10000&&Math.hypot(...e.at.map((v,i)=>v-anchor.point[i]))<=2),"HOLD actual native raw recovery pointer/freshness not proven; no retry");
  if(expected)await wait(expected);
 };
 receipt.actualDiagnosticStage="actual_safe_recovery_explicit_storage";save();
 await raw("request_save","confirm");await shot("actual-r268-native-save-confirm");
 await raw("cancel_save","paused");assert.deepEqual(await storage(),initial);receipt.actualR268Recovery.cancelSaveNoWrite=true;save();
 await raw("request_save","confirm");await raw("confirm_save",null);
 await page.waitForFunction(key=>!!localStorage.getItem(key),key,{timeout:300000});
 await wait("paused");
 const saved=await storage(),rawSave=saved.local[key],typed=inspectVersion(rawSave,4,3);
 for(const v of [1,2])assert.throws(()=>inspectVersion(rawSave,4,v));
 const siblings=x=>Object.fromEntries(Object.entries(x.local).filter(([k])=>k!==key));
 assert.deepEqual(siblings(saved),siblings(initial));assert.deepEqual(saved.session,initial.session);assert.deepEqual(saved.idb,initial.idb);
 assert.equal(typed.ticks,held.tick);assert.deepEqual(typed.player0Bank,held.bank);assert(typed.focus.length===2&&[...typed.focus,typed.zoom,...held.focus,held.zoom].every(Number.isFinite));const wireFocus=[held.focus[0],held.focus[2]];assert.deepEqual(typed.focus.map(Math.fround),wireFocus.map(Math.fround));assert.equal(Math.fround(typed.zoom),Math.fround(held.zoom));receipt.actualR268Recovery.nativePhysicalFloat32Pose={savedFocus:typed.focus,bridgeFocus:wireFocus,savedZoom:typed.zoom,bridgeZoom:held.zoom,exactFloat32:true};assert.equal(typed.currentSightSha256,H(Buffer.from(held.current,"base64")));assert.equal(typed.exploredSightSha256,H(Buffer.from(held.explored,"base64")));
 const contentName="actual-r268-native-explicit-save-v3-4p.transport.json";fs.writeFileSync(path.join(out,contentName),rawSave,{flag:"wx"});receipt.actualR268Recovery.actualNativeSaveOnly=true;receipt.actualR268Recovery.saved={file:contentName,sha256:H(rawSave),bytes:Buffer.byteLength(rawSave),typed};save();
 await shot("actual-r268-native-saved-held");receipt.actualDiagnosticStage="actual_safe_recovery_explicit_title";save();
 await raw("request_title","confirm");await raw("cancel_title","paused");assert.deepEqual(await storage(),saved);receipt.actualR268Recovery.cancelTitleNoRewrite=true;save();
 await raw("request_title","confirm");await shot("actual-r268-native-return-confirm");await raw("confirm_title","title");
 assert.deepEqual(await storage(),saved);receipt.actualR268Recovery.actualTitleReturn=true;receipt.actualR268Recovery.titleState=await state();save();
 await shot("actual-r268-native-title-restored");
 return receipt.actualR268Recovery;
}
module.exports={installActualDeviceWitness,runActualRecovery};
