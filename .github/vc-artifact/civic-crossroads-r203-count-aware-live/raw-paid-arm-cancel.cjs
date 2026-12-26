"use strict";
// Actual raw new-renderer command discovery and no-charge cancel witness.
// This is NOT a paid placement or completed building. Exact current UI/native
// control identity required. Caller fresh isolated browser; single actual selected worker.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {runActualSaveCycle}=require("./live-save-cycle.cjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
async function armCancel({page,hostName,proof,out,receipt,save,mapCount}){
 assert([2,6].includes(mapCount));
 const current=async()=>{const q=await proof.expect();assert.equal(q.snapshot.hud.lifecycle_state,"battle");return q.snapshot;};
 const original=await current(),ids=original.hud.selected;assert(ids.length===1&&original.actors.some(a=>a.id===ids[0]&&a.seat===0&&a.kind==="worker")&&!original.hud.pending);
 const archive=async name=>{const d=path.join(out,name);fs.mkdirSync(d);const q=await runActualSaveCycle({page,hostName,proof,n:mapCount,version:3,inspectVersion,out:d,receipt,save});return {storage:q,cycle:structuredClone(receipt.actualSaveCycle)};};
 const before=await archive("arm-cancel-before");
 // Only actual currently native authorized control. DOM pagination is itself
 // presentation-only; target actual freshly observed 44 CSS pixel buttons.
 async function show(action,method){
  for(let i=0;i<8;i++){
   const q=await current();assert(q.hud.commands.some(c=>c.action===action&&(!method||c.method===method)),"actual action not currently authorized");
   const cap=await proof.capture("locate-"+action+"-"+i),p=await page.evaluate(({hostName,action})=>{const h=window[hostName].game.host;const visible=e=>{const r=e.getBoundingClientRect();return !e.disabled&&r.width>=43.9&&r.height>=43.9&&getComputedStyle(e).visibility==="visible"&&(e===document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)||e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)));};const matches=[...h.querySelectorAll("button[data-actual-action]")].filter(e=>e.dataset.actualAction===action&&visible(e));if(matches.length===1)return {found:true};if(matches.length>1)throw Error("Ambiguous actual command");const n=[...h.querySelectorAll(".vc-pages button")].find(e=>e.getAttribute("aria-label")==="下一頁指令"&&visible(e));if(!n)return {found:false};const r=n.getBoundingClientRect();return {found:false,pageButton:[r.x+r.width/2,r.y+r.height/2]};},{hostName,action});
   if(p.found)return;
   assert(p.pageButton&&Date.now()-cap.shot.capturedAtMs<=10000,"No current actual gesture-safe command page");
   await page.touchscreen.tap(...p.pageButton);
  }throw Error("Actual visible command page not found");
 }
 // Native category itself may be needed first. No guessed coordinates or
 // simulated signal/direct game commands. Exact action/method from native.
 let q=await current();
 if(!q.hud.commands.some(c=>c.action==="barracks")){
  const build=q.hud.commands.filter(c=>c.action==="build"&&c.method==="set_deck_category");assert.equal(build.length,1,"Actual build category unavailable");
  await show("build","set_deck_category");await proof.tapButton("command","build");
 }
 await show("barracks","command");const arm=await proof.tapButton("command","barracks");
 q=await current();assert.equal(q.hud.pending,"barracks");assert.deepEqual(q.hud.selected,ids);
 const armed=await proof.capture("actual-barracks-armed-discovery-no-ground-tap");
 // Cancel identity obtained from current native command rows, not guessed.
 const cancels=q.hud.commands.filter(c=>c.method==="command"&&/^取消(?:建造|指令|放置)?(?:\s|$)/.test(c.label.trim())&&/cancel/i.test(c.action));
 assert.equal(cancels.length,1,"Exact authorized Cancel absent; HOLD without ground tap");
 await show(cancels[0].action,"command");const cancel=await proof.tapButton("command",cancels[0].action);
 q=await current();assert.equal(q.hud.pending,"");assert.deepEqual(q.hud.selected,ids);
 const after=await archive("arm-cancel-after");
 const a=before.storage.typed,b=after.storage.typed;assert(b.ticks>a.ticks);
 assert.deepEqual(a.workerIds,b.workerIds);assert.deepEqual(a.ownSites.map(x=>[x.index,x.kind,x.pos,x.owner,x.paid_pad]),b.ownSites.map(x=>[x.index,x.kind,x.pos,x.owner,x.paid_pad]));
 assert.deepEqual(a.ownTroops.map(x=>[x.id,x.kind]),b.ownTroops.map(x=>[x.id,x.kind]));
 assert.deepEqual(a.ownFlags.map(x=>x.index),b.ownFlags.map(x=>x.index));assert.deepEqual(a.pledges,b.pledges);
 const debit=a.player0Bank.map((v,i)=>v+(b.deposited[i]-a.deposited[i])-b.player0Bank[i]);assert(b.deposited.every((v,i)=>v>=a.deposited[i]));assert.deepEqual(debit,[0,0,0]);
 receipt.actualArmCancel={actualRaw:true,worker:ids[0],arm:arm.proof,cancel:cancel.proof,armedScreenshot:armed.shot,typedBefore:before.cycle,typedAfter:after.cycle,depositAdjustedDebit:debit,actualPaid:false,actualGroundPlacement:false,actualCompletedBuilding:false,actualTraining:false};save();
 return receipt.actualArmCancel;
}
module.exports={armCancel};
