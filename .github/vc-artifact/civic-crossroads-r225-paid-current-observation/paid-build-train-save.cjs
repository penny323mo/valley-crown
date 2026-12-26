"use strict";
// No direct model or bridge calls. Actual current DOM/native token controls,
// actual native current cell geometry, exact typed Save debit proof. Private.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {runActualSaveCycle}=require("./live-save-cycle.cjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
async function runPaid({page,hostName,proof,out,receipt,save,worker}){
 const current=async()=>{const q=await proof.expect();assert(q.snapshot.hud.lifecycle_state==="battle");return q.snapshot;};
 const archive=async label=>{const d=path.join(out,label);fs.mkdirSync(d);const q=await runActualSaveCycle({page,hostName,proof,n:4,version:3,inspectVersion,out:d,receipt,save});return {typed:q.typed,state:q.state,cycle:structuredClone(receipt.actualSaveCycle)};};
 const debit=(a,b)=>a.player0Bank.map((x,i)=>{const n=b.deposited[i]-a.deposited[i];assert(Number.isSafeInteger(n)&&n>=0);return x+n-b.player0Bank[i];});
 const ids=r=>r.ownSites.map(x=>[x.index,x.kind,x.pos,x.owner,x.paid_pad,x.ruined]);
 const rig=r=>r.ownTroops.map(x=>[x.id,x.kind]);
 const s=await current();assert.deepEqual(s.hud.selected,[worker]);assert(s.actors.some(a=>a.id===worker&&a.seat===0&&a.kind==="worker")&&!s.hud.pending);
 receipt.actualPaidLifecycle={scope:"actual selected worker, current native command cards and real placement, typed V3 bank evidence",actualPaidBarracks:false,actualTraining:false,actualColdResume:false,controls:[],stages:[]};save();
 async function visibleAction(action){
  for(let i=0;i<9;i++){
   const s=await current();assert.equal(s.hud.commands.filter(c=>c.action===action).length,1,"exact current native action not unique "+action);
   const pos=await page.evaluate(({hostName,action})=>{const h=window[hostName].game.host;const visible=e=>{const r=e.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !e.disabled&&r.width>=43.9&&r.height>=43.9&&getComputedStyle(e).visibility==="visible"&&(e===p||e.contains(p));};
    const rows=[...h.querySelectorAll("button[data-actual-action]")].filter(e=>e.dataset.actualAction===action&&visible(e));if(rows.length===1)return {yes:true};if(rows.length>1)throw Error("ambiguous actual current card");const n=[...h.querySelectorAll(".vc-pages button")].find(e=>e.getAttribute("aria-label")==="下一頁指令"&&visible(e))??[...h.querySelectorAll(".vc-pages button")].find(e=>e.getAttribute("aria-label")==="上一頁指令"&&visible(e));if(!n)return null;const r=n.getBoundingClientRect();return {next:[r.x+r.width/2,r.y+r.height/2]};},{hostName,action});
   if(pos?.yes)return;assert(pos?.next,"actual local presentation page missing "+action);await page.touchscreen.tap(...pos.next);
  }throw Error("bounded actual DOM card page not found "+action);
 }
 async function tap(action){await visibleAction(action);const t=await proof.tapButton("command",action);receipt.actualPaidLifecycle.controls.push({action,proof:t.proof});save();return t;}
 // Commands are from actual currently visible native buttons only. A closed
 // deck must use its real presentation wire; no hidden or guessed token.
 async function seek(action,category){
  let categoryTapped=false;for(let i=0;i<8;i++){const s=await current();if(s.hud.commands.some(x=>x.action===action)){await visibleAction(action);return;}
   if(s.hud.commands.some(x=>x.action==="deck_open"&&x.method==="presentation_control"))await tap("deck_open");
   else if(category&&s.hud.commands.some(x=>x.action===category&&x.method==="set_deck_category")&&!categoryTapped){await tap(category);categoryTapped=true;}
   else if(s.hud.commands.some(x=>x.action==="deck_next"&&x.method==="presentation_control"))await tap("deck_next");
   else if(s.hud.commands.some(x=>x.action==="deck_prev"&&x.method==="presentation_control"))await tap("deck_prev");
   else throw Error("actual current native command unavailable "+action);
  }throw Error("bounded actual current native command not discovered "+action);
 }
 const before=await archive("paid-before");assert(!before.typed.ownSites.some(x=>x.kind==="barracks"));receipt.actualPaidLifecycle.stages.push({label:"before",cycle:before.cycle});save();
 await seek("grand_house","build");let q=await current();assert.equal(q.hud.commands.filter(x=>x.action==="grand_house"&&x.method==="grand_slot").length,1);
 await tap("grand_house");q=await current();assert.equal(q.hud.pending,"housing");assert.deepEqual(q.hud.selected,[worker]);
 assert.equal(q.hud.commands.filter(x=>x.action==="grand_house"&&x.method==="grand_slot"&&/取消/.test(x.label)).length,1);await tap("grand_house");q=await current();assert.equal(q.hud.pending,"");assert.deepEqual(q.hud.selected,[worker]);receipt.actualPaidLifecycle.actualGrandHouseRawArmCancel=true;save();
 await seek("barracks","build");await tap("barracks");
 q=await current();assert.equal(q.hud.pending,"barracks");assert.deepEqual(q.hud.selected,[worker]);
 const cancel=q.hud.commands.filter(c=>c.action==="barracks"&&/取消/.test(c.label)||/cancel/i.test(c.action)&&/取消/.test(c.label));
 assert.equal(cancel.length,1,"actual current barracks cancel control absent; HOLD");await tap(cancel[0].action);
 q=await current();assert.equal(q.hud.pending,"");assert.deepEqual(q.hud.selected,[worker]);
 const cancelled=await archive("paid-cancelled");assert.deepEqual(ids(cancelled.typed),ids(before.typed));assert.deepEqual(debit(before.typed,cancelled.typed),[0,0,0]);receipt.actualPaidLifecycle.stages.push({label:"cancelled",cycle:cancelled.cycle});save();
 await seek("barracks","build");await tap("barracks");q=await current();assert.equal(q.hud.pending,"barracks");
 // Discover an actual valid-looking 21-cell footprint from current authority.
 // Whole actual keep/site/stock/actor masks and true current grass. Native
 // remains final placement judge. Same known native shape as actual R196e,
 // independently confirmed after payment; no invented free terrain.
 const shot=await proof.capture("actual-paid-barracks-current-field-discovery");
 const plan=await page.evaluate(({hostName,worker})=>{
  const q=window[hostName],s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,v=s.view,t=s.terrain,m=t.cell_m,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  if(s.hud.pending!=="barracks"||s.hud.selected.length!==1||s.hud.selected[0]!==worker||d?.session!==s.session||d.hud.pending!=="barracks"||g.nativeFallback||d.sequence!==g.evidence.sequence||JSON.stringify(d.view)!==JSON.stringify(v))throw Error("no actual current armed visible renderer");
  const a=s.actors.find(a=>a.id===worker&&a.seat===0&&a.kind==="worker");if(!a)throw Error("actual worker lost");
  const auth=s.settlement_authority;if(!auth?.eligible)throw Error("actual current full structure masks missing");
  const key=c=>c.join(","),j=c=>(c[1]+t.radius)*t.width+c[0]+t.radius;
  const full=auth.rows.filter(x=>x.complete&&x.cells?.length);
  const occupied=new Set([...full.flatMap(x=>x.cells),...s.sites.flatMap(x=>x.footprint),...s.actors.map(x=>x.cell),...s.stocks.map(x=>x.cell),...s.flags.map(x=>x.cell),...(s.stock_art_current?.rows??[]).flatMap(x=>x.cells??[])].map(key));
  const keeps=s.keeps.filter(x=>x.alive);if(keeps.some(k=>!full.some(x=>x.key==="keep:"+k.id)))throw Error("actual visible keep missing full current mask");
  const shape=[];for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)if(Math.abs(x)+Math.abs(z)<=3)shape.push([x,z]);if(shape.length!==21)throw Error("exact prior native barracks cell shape");
  const block=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const rows=[];for(let z=-16;z<=16;z++)for(let x=-16;x<=16;x++){
   const c=[a.cell[0]+x,a.cell[1]+z],mask=shape.map(o=>[c[0]+o[0],c[1]+o[1]]);if(mask.some(k=>Math.max(...k.map(Math.abs))>=t.radius||occupied.has(key(k))||!t.current[j(k)]||t.known[j(k)]!==1))continue;
   const p=q.project(v,[c[0]*m,0,c[1]*m]),css=[Math.round(r.left+(p[0]-vx)*r.width/vw),Math.round(r.top+(p[1]-vy)*r.height/vh)];if(block(p)||document.elementFromPoint(...css)!==g.canvas||mask.some(k=>{const l=q.project(v,[k[0]*m,0,k[1]*m]);return block(l)||document.elementFromPoint(r.left+(l[0]-vx)*r.width/vw,r.top+(l[1]-vy)*r.height/vh)!==g.canvas;}))continue;
   const margin=Math.min(...keeps.map(k=>Math.max(...k.cell.map((h,i)=>Math.abs(h-c[i])))));if(margin<12)continue;
   rows.push({cell:c,mask,logical:p,css,margin,dist:Math.hypot(x,z),session:s.session,sequence:s.sequence,tick:s.tick,worker,requestCount:q.requests.length,replyCount:q.replies.length,previousIds:s.sites.filter(x=>x.owner===0).map(x=>x.id)});
  }
  rows.sort((a,b)=>a.dist-b.dist||b.margin-a.margin||a.cell[0]-b.cell[0]||a.cell[1]-b.cell[1]);if(!rows.length)throw Error("No current visible nonoverlapping barracks footprint; HOLD without tap");return {...rows[0],observedAtMs:Date.now()};
 },{hostName,worker});
 assert(plan.session===shot.shot.session);const placementTapAtMs=Date.now();if(placementTapAtMs-plan.observedAtMs>10000||placementTapAtMs<plan.observedAtMs){receipt.actualPaidLifecycle.ground={plan,actualOriginalScreenshot:shot.shot,placementTapAtMs,staleCurrentObservation:true,noTap:true};save();throw Error("HOLD current placement observation stale; no paid tap");}
 // Single actual ground tap derived from current exact geometry, not screenshot.
 await page.touchscreen.tap(...plan.css);receipt.actualPaidLifecycle.ground={plan,actualOriginalScreenshot:shot.shot,placementTapAtMs,inputAuthority:"actual-current-native-full-mask-and-DOM-hit"};save();
 await page.waitForFunction(({hostName,plan})=>{const q=window[hostName],s=q.client.snapshot;return q.requests.slice(plan.requestCount).some(x=>x.type==="tap"&&Math.hypot(...x.at.map((v,i)=>v-plan.logical[i]))<3&&q.replies.slice(plan.replyCount).some(r=>r.request_id===x.request_id&&r.accepted&&r.session===plan.session))&&s.sites.some(x=>x.owner===0&&x.kind==="barracks"&&x.cell.join(",")===plan.cell.join(",")&&!plan.previousIds.includes(x.id))&&!s.hud.pending;},{hostName,plan},{timeout:45000,polling:100});
 const placed=await page.evaluate(({hostName,plan})=>{const q=window[hostName],s=q.client.snapshot;return s.sites.find(x=>x.owner===0&&x.kind==="barracks"&&x.cell.join(",")===plan.cell.join(",")&&!plan.previousIds.includes(x.id));},{hostName,plan});assert.equal(placed.footprint.length,21);assert.deepEqual(placed.footprint.map(x=>x.join(",")).sort(),plan.mask.map(x=>x.join(",")).sort());
 receipt.actualPaidLifecycle.nativePlacement=placed;save();
 const paid=await archive("paid-placed");const site=paid.typed.ownSites.find(x=>x.index===placed.id);assert(site?.kind==="barracks"&&site.paid_pad&&!site.legacy_pad&&site.owner===0&&!site.ruined&&paid.typed.ownSites.length===cancelled.typed.ownSites.length+1);assert.deepEqual(debit(cancelled.typed,paid.typed),[0,70,0]);
 receipt.actualPaidLifecycle.actualPaidBarracks=true;receipt.actualPaidLifecycle.stages.push({label:"paid",cycle:paid.cycle});save();
 // Wait for actual native completion, not a made-up timer or direct advancement.
 await page.waitForFunction(({hostName,id})=>{const q=window[hostName],s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,z=s.sites.find(x=>x.id===id);return z?.done&&d?.sites.some(x=>x.id===id&&x.done)&&g.evidence.sequence===d.sequence&&g.evidence.actualCurrentBarracks?.rendered.some(x=>x.id==="site:"+id&&x.actual_full_triangle_sat===true&&x.actual_candidate_full_current_triangle_sat===true&&Math.abs(x.actual_candidate_uniform_scale-1.15)<.00001);},{hostName,id:placed.id},{timeout:300000,polling:500});
 const completed=await archive("paid-completed");const done=completed.typed.ownSites.find(x=>x.index===placed.id);assert(done?.done&&done.remaining===0&&!done.ruined);assert.deepEqual(debit(paid.typed,completed.typed),[0,0,0]);receipt.actualPaidLifecycle.actualCompletedBarracks=true;receipt.actualPaidLifecycle.stages.push({label:"completed",cycle:completed.cycle});save();
 // Real actual building selection, center of verified current completed
 // native footprint, original camera, no direct simulation command.
 const bshot=await proof.capture("actual-completed-new-barracks-before-selection");
 const building=await page.evaluate(({hostName,id})=>{const q=window[hostName],s=q.client.snapshot,g=q.game,r=g.canvas.getBoundingClientRect(),v=s.view,[vx,vy,vw,vh]=v.logical_rect,a=s.sites.find(x=>x.id===id&&x.done&&x.owner===0);if(!a)throw Error("actual completed paid barracks absent");const p=q.project(v,a.world),css=[Math.round(r.left+(p[0]-vx)*r.width/vw),Math.round(r.top+(p[1]-vy)*r.height/vh)];if(document.elementFromPoint(...css)!==g.canvas||[...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]))throw Error("actual paid building target intercepted");return {css,logical:p,id,session:s.session,requestCount:q.requests.length,observedAtMs:Date.now()};},{hostName,id:placed.id});
 assert(bshot.shot.session===building.session);const buildingTapAtMs=Date.now();if(buildingTapAtMs-building.observedAtMs>10000||buildingTapAtMs<building.observedAtMs){receipt.actualPaidLifecycle.buildingSelection={building,buildingTapAtMs,noTap:true};save();throw Error("HOLD current actual building observation stale; no tap");}
 await page.touchscreen.tap(...building.css);receipt.actualPaidLifecycle.buildingSelection={building,buildingTapAtMs,inputAuthority:"actual-current-native-facility-DOM-hit",visualCheckpoint:bshot.shot};save();

 await page.waitForFunction(({hostName,b})=>{const q=window[hostName],s=q.client.snapshot;return s.hud.facility===b.id&&q.requests.slice(b.requestCount).some(x=>x.type==="tap"&&Math.hypot(...x.at.map((v,i)=>v-b.logical[i]))<3&&q.replies.some(r=>r.request_id===x.request_id&&r.accepted&&r.session===b.session));},{hostName,b:building},{timeout:45000});
 await seek("spear","train");await tap("spear");
 // Only real unique finished new unit and exact paid bank equation. No queue
 // timing guess; waiting for actual native actor can HOLD.
 const troopIds=completed.typed.ownTroops.map(x=>x.id);
 await page.waitForFunction(({hostName,ids})=>{const q=window[hostName],s=q.client.snapshot,g=q.game;return s.actors.some(a=>a.seat===0&&a.kind==="spear"&&!ids.includes(a.id)&&g.evidence.actors.some(z=>z.id===a.id&&z.kind==="spear"));},{hostName,ids:troopIds},{timeout:240000,polling:500});
 const trained=await archive("paid-trained");const recruits=trained.typed.ownTroops.filter(x=>!troopIds.includes(x.id));assert.equal(recruits.length,1);assert.equal(recruits[0].kind,"spear");assert.deepEqual(debit(completed.typed,trained.typed),[30,20,0]);assert.deepEqual(ids(trained.typed),ids(completed.typed));assert.deepEqual(rig(trained.typed).filter(x=>x[0]!==recruits[0].id),rig(completed.typed));
 receipt.actualPaidLifecycle.actualTraining=true;receipt.actualPaidLifecycle.stages.push({label:"trained",cycle:trained.cycle});receipt.actualPaidLifecycle.actualWarmSaveResume=true;receipt.actualPaidLifecycle.finalStorageSha256=trained.typed.storageSha256;receipt.actualPaidLifecycle.actualColdResume=false;save();
 return {storage:trained.state,typed:trained.typed};
}
module.exports={runPaid};
