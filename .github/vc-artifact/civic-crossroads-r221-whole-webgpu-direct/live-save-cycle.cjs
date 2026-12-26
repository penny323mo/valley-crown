"use strict";
// Actual Three UI routed Save lifecycle. No direct command/model call; no data
// injection or save mutation. Caller owns exact immutable browser fixture,
// current complete new renderer, prior disposable profile and genuine cold relaunch.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
async function runActualSaveCycle({page,hostName,proof,n,version,inspectVersion,out,receipt,save,namespace}){
 assert([2,4,6].includes(n)&&[2,3].includes(version)&&typeof inspectVersion==="function");
 assert(["legacy","vc-three-v1"].includes(namespace));
 const actualMode=await page.evaluate(()=>{const h=window.ValleyCrownRenderBridge,g=Object.getOwnPropertyDescriptor(window,"ValleyCrownNewEngineSaveNamespace"),d=h&&Object.getOwnPropertyDescriptor(h,"save_namespace");if(!g&&!d)return "legacy";return g&&d&&g.value==="vc-three-v1"&&d.value===g.value&&g.writable===false&&g.configurable===false&&d.writable===false&&d.configurable===false?"vc-three-v1":"hold";});assert.equal(actualMode,namespace);
 const prefix=version===3?"valley-crown.realm.session.civic-crossroads-timber.v1.":"valley-crown.realm.session.civic-crossroads-product.v2.",key=(namespace==="vc-three-v1"?prefix.replace("valley-crown.","valley-crown.three.v1."):prefix)+n;
 const storage=()=>page.evaluate(async()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage).sort(),idb:(await indexedDB.databases()).map(x=>x.name).sort()}));
 const waitState=async(state)=>{await page.waitForFunction(({hostName,state})=>{const s=window[hostName]?.client?.snapshot;return s?.active&&s.hud.lifecycle_state===state;},{hostName,state},{timeout:45000});return proof.expect();};
 const original=await storage();assert.deepEqual(original.session,[]);assert.deepEqual(original.idb,[]);
 const originalRaw=original.local[key]??null,originalTyped=originalRaw===null?null:inspectVersion(originalRaw,n,version);
 receipt.actualSaveCycle={scope:"actual integrated Three UI lifecycle raw controls to native exact Save; cold continuation separate",version,count:n,key,namespace,originalSha256:originalRaw===null?null:H(originalRaw),siblings:Object.fromEntries(Object.entries(original.local).filter(([k])=>k!==key).map(([k,v])=>[k,H(v)])),cancelNoWrite:false,confirmed:false,unsavedResumeNoRewrite:false,coldContinueComplete:false};save();
 await proof.tapButton("lifecycle","pause");await waitState("paused");
 await proof.tapButton("lifecycle","request_save");await waitState("confirm");
 await proof.tapButton("lifecycle","cancel_save");await waitState("paused");
 assert.deepEqual(await storage(),original);receipt.actualSaveCycle.cancelNoWrite=true;save();
 await proof.tapButton("lifecycle","request_save");await waitState("confirm");
 await proof.tapButton("lifecycle","confirm_save");
 await page.waitForFunction(({key,old})=>{const x=localStorage.getItem(key);return !!x&&x!==old;},{key,old:originalRaw},{timeout:300000});
 await waitState("paused");const state=await storage();assert.deepEqual(state.session,original.session);assert.deepEqual(state.idb,original.idb);
 const siblings=x=>Object.fromEntries(Object.entries(x.local).filter(([k])=>k!==key));assert.deepEqual(siblings(state),siblings(original));
 const raw=state.local[key],typed=inspectVersion(raw,n,version);for(const v of [1,2,3])if(v!==version)assert.throws(()=>inspectVersion(raw,n,v));
 assert(typed.ticks>0&&(!originalTyped||typed.ticks>=originalTyped.ticks));
 const name="actual-three-ui-confirmed-v"+version+"-"+n+"p.transport.json";fs.writeFileSync(path.join(out,name),raw,{flag:"wx"});
 receipt.actualSaveCycle.confirmed=true;receipt.actualSaveCycle.confirmedRaw={file:name,bytes:Buffer.byteLength(raw),sha256:H(raw),typed};save();
 await proof.tapButton("lifecycle","resume");await waitState("battle");
 assert.deepEqual(await storage(),state);receipt.actualSaveCycle.unsavedResumeNoRewrite=true;save();
 return {state,typed,key,sha256:H(raw)};
}
module.exports={runActualSaveCycle};
