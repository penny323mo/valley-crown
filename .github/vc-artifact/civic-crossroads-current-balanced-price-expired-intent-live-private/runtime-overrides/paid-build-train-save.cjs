"use strict";
// No direct model or bridge calls. Actual current DOM/native token controls,
// actual native current cell geometry, exact typed Save debit proof. Private.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {runActualSaveArchive}=require("./live-save-archive.cjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
async function runPaid({page,hostName,proof,out,receipt,save,worker}){
 const current=async()=>{const q=await proof.expect();assert(q.snapshot.hud.lifecycle_state==="battle");return q.snapshot;};
 const archive=async label=>{const d=path.join(out,label);fs.mkdirSync(d);const q=await runActualSaveArchive({page,hostName,proof,n:4,version:3,inspectVersion,out:d,receipt,save,namespace:"vc-three-v1"});return {typed:q.typed,state:q.state,cycle:structuredClone(receipt.actualSaveCycle)};};
 const debit=(a,b)=>a.player0Bank.map((x,i)=>{const n=b.deposited[i]-a.deposited[i];assert(Number.isSafeInteger(n)&&n>=0);return x+n-b.player0Bank[i];});
 const ids=r=>r.ownSites.map(x=>[x.index,x.kind,x.pos,x.owner,x.paid_pad,x.ruined]);
 const rig=r=>r.ownTroops.map(x=>[x.id,x.kind]);
 const s=await current();assert.deepEqual(s.hud.selected,[worker]);assert(s.actors.some(a=>a.id===worker&&a.seat===0&&a.kind==="worker")&&!s.hud.pending);
 receipt.actualPaidLifecycle={scope:"actual selected worker, current native command cards and real placement, typed V3 bank evidence",actualPaidBarracks:false,actualTraining:false,actualColdResume:false,controls:[],stages:[]};save();
 async function visibleAction(action){
  let direction="previous";const seen=new Set();
  for(let i=0;i<14;i++){
   const s=await current();assert.equal(s.hud.commands.filter(c=>c.action===action).length,1,"exact current native action not unique "+action);
   const pos=await page.evaluate(({hostName,action})=>{const h=window[hostName].game.host;const visible=e=>{const r=e.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !e.disabled&&r.width>=43.9&&r.height>=43.9&&getComputedStyle(e).visibility==="visible"&&(e===p||e.contains(p));};
    const rows=[...h.querySelectorAll("button[data-actual-action]")].filter(e=>visible(e)),matches=rows.filter(e=>e.dataset.actualAction===action);if(matches.length===1)return {yes:true};if(matches.length>1)throw Error("ambiguous actual current card");
    const pages=[...h.querySelectorAll(".vc-pages button")].filter(visible),p=pages.find(e=>e.getAttribute("aria-label")==="上一頁指令"),n=pages.find(e=>e.getAttribute("aria-label")==="下一頁指令"),rect=e=>{if(!e)return null;const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};
    return {previous:rect(p),next:rect(n),visible:rows.map(e=>[e.dataset.actualAction,e.getAttribute("aria-label")]),observedAtMs:Date.now()};},{hostName,action});
   if(pos.yes)return;
   if(direction==="previous"&&!pos.previous)direction="next";
   const key=JSON.stringify([direction,pos.visible,!!pos.previous,!!pos.next]);assert(!seen.has(key),"HOLD repeated actual local page state");seen.add(key);
   receipt.actualPaidLifecycle.localPageTrace??=[];receipt.actualPaidLifecycle.localPageTrace.push({action,direction,...pos});save();
   const point=direction==="previous"?pos.previous:pos.next;assert(point,"actual local presentation page target missing "+action);
   assert(0<=Date.now()-pos.observedAtMs&&Date.now()-pos.observedAtMs<=10000,"HOLD stale actual local page target");await page.touchscreen.tap(...point);
  }throw Error("bounded actual DOM card traversal not found "+action);
 }
 async function tap(action){await visibleAction(action);const t=await proof.tapButton("command",action);receipt.actualPaidLifecycle.controls.push({action,proof:t.proof});save();return t;}
 // Exact native source: same-category tab does not reset console_page.
 // Traverse actual enabled Previous until first boundary, then Next once per
 // state. A category tap may restart backward traversal once. No hidden call.
 async function seek(action,category){
  let categoryTapped=false,direction="previous";const seen=new Set(),trace={action,category,rows:[]};receipt.actualPaidLifecycle.nativePageTraversal??=[];receipt.actualPaidLifecycle.nativePageTraversal.push(trace);save();
  for(let i=0;i<24;i++){
   const s=await current(),rows=s.hud.commands,brief=rows.map(x=>({action:x.action,label:x.label,method:x.method,token:x.token,rect:x.rect})).sort((a,b)=>a.action.localeCompare(b.action)||a.token.localeCompare(b.token));
   const target=rows.filter(x=>x.action===action);assert(target.length<=1,"ambiguous current native target");
   const actual=(name,method)=>rows.find(x=>x.action===name&&x.method===method);
   const prev=actual("deck_prev","presentation_control"),next=actual("deck_next","presentation_control"),open=actual("deck_open","presentation_control"),cat=category&&actual(category,"set_deck_category");
   if(direction==="previous"&&!prev&&!open)direction="next";
   const row={iteration:i+1,session:s.session,tick:s.tick,sequence:s.sequence,direction,categoryTapped,commandRows:brief,hasPrevious:!!prev,hasNext:!!next};trace.rows.push(row);save();
   if(target.length===1){await visibleAction(action);row.foundExactTarget=true;save();return;}
   if(open){row.tapped="deck_open";await tap(row.tapped);direction="previous";continue;}
   if(cat&&!categoryTapped){categoryTapped=true;row.tapped=category;await tap(category);direction="previous";continue;}
   const pageKey=JSON.stringify([categoryTapped,direction,prev?.token??null,next?.token??null,brief.map(x=>[x.action,x.method])]);
   assert(!seen.has(pageKey),"HOLD repeated native page identity "+action);seen.add(pageKey);
   if(direction==="previous"){assert(prev);row.tapped="deck_prev";await tap(row.tapped);}
   else if(next){row.tapped="deck_next";await tap(row.tapped);}
   else{row.actualLastPageWithoutTarget=true;save();throw Error("actual exhaustive native page traversal did not find "+action);}
  }throw Error("bounded exhaustive native command traversal not found "+action);
 }
 const before=await archive("paid-before");assert(!before.typed.ownSites.some(x=>x.kind==="barracks"));receipt.actualPaidLifecycle.stages.push({label:"before",cycle:before.cycle});receipt.actualPaidLifecycle.actualGrandHouseArmCancelNotRepeatedPriorActualScopeSha256="e23fc278854e1425ab0f1c48c654ec2b2efc407a08c828dcfc6b22f6dd3616ea";save();
 await seek("barracks","build");let q=await current();assert.equal(q.hud.commands.filter(x=>x.action==="barracks"&&x.method==="command").length,1);assert.deepEqual(q.hud.commands.find(x=>x.action==="barracks").display_cost,[0,70,0]);receipt.actualPaidLifecycle.actualNativeAuthorizedBarracksPrice=[0,70,0];save();
 await tap("barracks");q=await current();assert.equal(q.hud.pending,"barracks");assert.deepEqual(q.hud.selected,[worker]);
 // Discover an actual valid-looking 21-cell footprint from current authority.
 // Whole actual keep/site/stock/actor masks and true current grass. Native
 // remains final placement judge. Same known native shape as actual R196e,
 // independently confirmed after payment; no invented free terrain.
 const shot=await proof.capture("actual-paid-barracks-current-field-discovery");
 const planSet=await page.evaluate(({hostName,worker})=>{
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
  rows.sort((a,b)=>a.dist-b.dist||b.margin-a.margin||a.cell[0]-b.cell[0]||a.cell[1]-b.cell[1]);if(!rows.length)throw Error("No current visible nonoverlapping barracks footprint; HOLD without tap");return {rows:rows.slice(0,96),observedAtMs:Date.now()};
 },{hostName,worker});

 // Read-only actual native authority discovery; no placement/payment here.
 // A candidate is only eligible if its current native probe returns exact same
 // full footprint and current worker. Native red/green comes from its reply.
 const probeRows=planSet.rows.filter((x,i,a)=>i===0||[...a.slice(0,i)].every((y,j)=>j%4!==0||Math.hypot(x.cell[0]-y.cell[0],x.cell[1]-y.cell[1])>=2));
 const probed=[];let legal=null,illegal=null;
 for(const c of [...probeRows,...planSet.rows].filter((v,i,a)=>a.findIndex(w=>w.cell.join(",")===v.cell.join(","))===i).slice(0,36)){
  const native=await page.evaluate(async({hostName,c})=>{const q=window[hostName],s=q.client.snapshot,g=q.game,d=g.displayedSnapshot;
   if(!s?.active||s.session!==c.session||s.hud.pending!=="barracks"||s.hud.selected.join(",")!==String(c.worker)||!q.client.placementPreview||d?.session!==s.session||JSON.stringify(d.view)!==JSON.stringify(s.view))return {hold:"current context changed"};
   const p=q.project(s.view,[c.cell[0]*s.terrain.cell_m,0,c.cell[1]*s.terrain.cell_m]),r=g.canvas.getBoundingClientRect(),[x,y,w,h]=s.view.logical_rect,css=[Math.round(r.left+(p[0]-x)*r.width/w),Math.round(r.top+(p[1]-y)*r.height/h)];
   if(document.elementFromPoint(...css)!==g.canvas)return {hold:"not actual visible canvas"};
   const request_id=q.client.placementPreview(p),until=performance.now()+15000;
   while(performance.now()<until){const a=q.replies.find(v=>v.request_id===request_id&&v.session===s.session);if(a)return {request_id,reply:{accepted:a.accepted,reason:a.reason,session:a.session,preview:a.placement_preview??null},actualProbeCell:c.cell};await new Promise(f=>setTimeout(f,40));}
   return {hold:"no actual preview response"};
  },{hostName,c});
  probed.push(native);receipt.actualPaidLifecycle.authorityProbes=probed;save();
  if(native.hold)continue;
  const p=native.reply.preview;if(native.reply.accepted===false){assert(!p,"hidden rejected result leaked geometry");continue;}
  assert.equal(native.reply.reason,"read_only_current_barracks_preview");assert(p&&p.model_mutated===false&&p.payment===false&&p.worker===worker&&p.session===c.session&&p.kind==="barracks"&&p.schema==="vc-current-barracks-preview/1");assert.deepEqual(p.cell,c.cell);assert.deepEqual(p.footprint.map(x=>x.join(",")).sort(),c.mask.map(x=>x.join(",")).sort());
  if(p.legal&&!legal)legal=c;if(!p.legal&&!illegal)illegal=c;if(legal&&illegal)break;
 }
 assert(legal&&illegal,"actual current visible native red and green discovery missing; HOLD before paid tap");
 async function observePoint(c){return page.evaluate(({hostName,c})=>{const q=window[hostName],s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,r=g.canvas.getBoundingClientRect(),[x,y,w,h]=s.view.logical_rect,t=s.terrain,m=t.cell_m;
  if(s.hud.pending!=="barracks"||s.hud.selected.join(",")!==String(c.worker)||s.session!==c.session||d?.session!==s.session||JSON.stringify(d.view)!==JSON.stringify(s.view)||d.sequence!==g.evidence.sequence)throw Error("actual current placement scope unavailable");
  const logical=q.project(s.view,[c.cell[0]*m,0,c.cell[1]*m]),css=[Math.round(r.left+(logical[0]-x)*r.width/w),Math.round(r.top+(logical[1]-y)*r.height/h)];if(document.elementFromPoint(...css)!==g.canvas)throw Error("actual current canvas hit absent");
  return {...c,logical,css,sequence:s.sequence,tick:s.tick,requestCount:q.requests.length,replyCount:q.replies.length,observedAtMs:Date.now(),previousIds:s.sites.filter(x=>x.owner===0).map(x=>x.id)};
 },{hostName,c});}
 async function rawPreview(c,expect,captureBeforeConfirm=true){const p=await observePoint(c),t=Date.now();assert(t>=p.observedAtMs&&t-p.observedAtMs<=10000,"stale preview touch blocked");await page.touchscreen.tap(...p.css);
  await page.waitForFunction(({hostName,p,expect})=>{const q=window[hostName],s=q.client.snapshot,e=q.game.host.querySelector('[data-actual-placement-overlay="barracks"]');return e?.dataset.actualPreviewState===expect&&e.dataset.actualPreviewCell===p.cell.join(",")&&e.querySelectorAll("polygon").length===21&&q.requests.slice(p.requestCount).some(x=>x.type==="placement-preview"&&!x.confirmIntent&&q.replies.slice(p.replyCount).some(r=>r.request_id===x.request_id&&r.accepted&&r.placement_preview?.legal===(expect==="legal")&&r.placement_preview.payment===false))&&s.hud.pending==="barracks"&&JSON.stringify(s.sites.filter(x=>x.owner===0).map(x=>x.id))===JSON.stringify(p.previousIds);},{hostName,p,expect},{timeout:45000,polling:100});
  const actual=await page.evaluate(({hostName,p,expect})=>{const q=window[hostName],x=q.requests.slice(p.requestCount).find(x=>x.type==="placement-preview"&&!x.confirmIntent),r=q.replies.find(r=>r.request_id===x.request_id);return{plan:p,request:x,reply:r.placement_preview,expected:expect,currentBank:q.client.snapshot.hud.bank,actualNoPayment:r.placement_preview.payment===false};},{hostName,p,expect});const shot=captureBeforeConfirm?await proof.capture("actual-paid-"+expect+"-footprint"):null;receipt.actualPaidLifecycle[expect+"Preview"]={...actual,actualOriginalScreenshot:shot?.shot??null,...(!captureBeforeConfirm?{actualFreshGreenDOMBeforeImmediateConfirmation:true,priorIndependentLegalOriginalSha256:"deb11b847ed189e75f4ec1cad604521a03cdd790d0b247f35e35ee11210a2448",priorIndependentVisualSessionNotThisSession:true}:{})};save();return {...actual,actualOriginalScreenshot:shot?.shot??null};
 }
 await rawPreview(illegal,"illegal");const firstLegal=await rawPreview(legal,"legal",false);
 async function waitNeutral(v){await page.waitForFunction(({hostName,p})=>{const q=window[hostName],s=q.client.snapshot,e=q.game.host.querySelector('[data-actual-placement-overlay="barracks"]');return s.session===p.session&&s.hud.pending==="barracks"&&s.hud.selected.join(",")===String(p.worker)&&s.tick-p.tick>30&&e?.dataset.actualPreviewState==="recheck"&&e.dataset.actualPreviewCell===p.cell.join(",")&&e.querySelectorAll("polygon").length===21;},{hostName,p:v.reply},{timeout:180000,polling:100});return page.evaluate(({hostName,p})=>{const q=window[hostName],s=q.client.snapshot,e=q.game.host.querySelector('[data-actual-placement-overlay="barracks"]');return {session:s.session,tick:s.tick,sequence:s.sequence,age:s.tick-p.tick,cell:p.cell,state:e.dataset.actualPreviewState,polygons:e.querySelectorAll("polygon").length,requestCount:q.requests.length,ownSites:s.sites.filter(x=>x.owner===0).map(x=>x.id)};},{hostName,p:v.reply});}
 receipt.actualPaidLifecycle.firstExpiredNeutral=await waitNeutral(firstLegal);save();
 // Genuine different target after expiry is necessarily a first/read-only tap,
 // never a paid continuation. Require actual 8 logical px separation.
 assert(Math.hypot(...legal.logical.map((n,i)=>n-illegal.logical[i]))>8,"Distinct actual candidate separation unavailable; HOLD");
 const different=await rawPreview(illegal,"illegal");assert(!different.request.confirmIntent&&different.reply.payment===false&&different.reply.model_mutated===false);receipt.actualPaidLifecycle.actualExpiredChangedCellNoPayment={firstLegal:firstLegal.reply,neutral:receipt.actualPaidLifecycle.firstExpiredNeutral,actualDifferent:different.reply,request:different.request};save();
 const checked=await rawPreview(legal,"legal",false);receipt.actualPaidLifecycle.secondExpiredNeutral=await waitNeutral(checked);save();
 const neutralShot=await proof.capture("actual-expired-intent-neutral-current");receipt.actualPaidLifecycle.actualExpiredNeutralOriginalScreenshot=neutralShot.shot;save();
 // No compositor/screenshot between actual legal reply and same-point raw
 // confirmation. Exact actual product preview lifetime remains 30 ticks.
 const groundCDP=await page.context().newCDPSession(page);let plan=await page.evaluate(({hostName,c,checked})=>{
  const q=window[hostName],g=q.game,canvas=g.canvas,view=q.client.snapshot.view,r=canvas.getBoundingClientRect(),[x,y,w,h]=view.logical_rect;
  const logical=q.project(view,[c.cell[0]*q.client.snapshot.terrain.cell_m,0,c.cell[1]*q.client.snapshot.terrain.cell_m]),css=[Math.round(r.left+(logical[0]-x)*r.width/w),Math.round(r.top+(logical[1]-y)*r.height/h)],previewTick=checked.reply.tick;
  const state=()=>{const s=q.client.snapshot,d=g.displayedSnapshot,e=g.host.querySelector('[data-actual-placement-overlay="barracks"]');return {session:s.session,tick:s.tick,sequence:s.sequence,shownSequence:d?.sequence,selected:s.hud.selected,pending:s.hud.pending,siteIds:s.sites.filter(x=>x.owner===0).map(x=>x.id),view:s.view,shownView:d?.view,requestCount:q.requests.length,replyCount:q.replies.length,green:e?.dataset.actualPreviewState==="recheck"&&e.dataset.actualPreviewCell===c.cell.join(",")&&e.querySelectorAll("polygon").length===21,pointCurrent:document.elementFromPoint(...css)===canvas,maskCurrent:c.mask.every(z=>{const i=(z[1]+s.terrain.radius)*s.terrain.width+z[0]+s.terrain.radius;return s.terrain.current[i]>0&&s.terrain.explored[i]>0;})};};
  const initial=state(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);if(!initial.green||!initial.pointCurrent||!initial.maskCurrent||initial.session!==c.session||initial.selected.join()!==String(c.worker)||initial.pending!=="barracks"||initial.sequence!==initial.shownSequence||!same(initial.view,initial.shownView)||initial.tick-previewTick<=30)throw Error("HOLD fresh actual green unavailable; no paid tap");
  if(window.__actualGreenConfirmGuard?.listener)for(const name of ["pointerdown","pointerup","pointercancel"])document.removeEventListener(name,window.__actualGreenConfirmGuard.listener,true);
  const tentativeAtMs=Date.now(),guard={anchor:null,refresh:null,events:[],blocked:false,pointer:null};
  guard.refreshAnchor=()=>{const n=state(),ok=guard.anchor===null&&!guard.events.length&&!guard.blocked&&n.session===initial.session&&same(n.selected,initial.selected)&&n.pending===initial.pending&&same(n.siteIds,initial.siteIds)&&same(n.view,initial.view)&&same(n.view,n.shownView)&&n.requestCount===initial.requestCount&&n.sequence===n.shownSequence&&n.green&&n.pointCurrent&&n.maskCurrent&&n.tick-previewTick>30;
   if(!ok){guard.blocked=true;return guard.refresh={ok:false,actualBrowserRefreshMs:Date.now(),current:n};}
   guard.anchor=Date.now();return guard.refresh={ok:true,actualBrowserRefreshMs:guard.anchor,current:n};
  };guard.listener=e=>{const n=state(),age=guard.anchor===null?null:Date.now()-guard.anchor,good=e.isTrusted&&e.pointerType==="touch"&&e.target===canvas&&Math.hypot(e.clientX-css[0],e.clientY-css[1])<=2&&n.session===initial.session&&same(n.selected,initial.selected)&&n.pending===initial.pending&&same(n.siteIds,initial.siteIds)&&same(n.view,initial.view)&&same(n.view,n.shownView)&&n.requestCount===initial.requestCount&&n.sequence===n.shownSequence&&n.green&&n.pointCurrent&&n.maskCurrent&&age!==null&&age>=0&&age<=10000&&n.tick-previewTick>30&&((e.type==="pointerdown"&&guard.events.length===0)||(e.type==="pointerup"&&guard.events.length===1&&e.pointerId===guard.pointer));
   if(e.type==="pointerdown")guard.pointer=e.pointerId;guard.blocked||=!good;guard.events.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,pointerId:e.pointerId,age,actualPreviewAgeTicks:n.tick-previewTick,current:n,blocked:guard.blocked});if(guard.blocked){e.preventDefault();e.stopImmediatePropagation();}if(e.type==="pointerup"||e.type==="pointercancel")for(const name of ["pointerdown","pointerup","pointercancel"])document.removeEventListener(name,guard.listener,true);
  };window.__actualGreenConfirmGuard=guard;for(const name of ["pointerdown","pointerup","pointercancel"])document.addEventListener(name,guard.listener,true);
  return {...c,logical,css,session:initial.session,sequence:initial.sequence,tick:initial.tick,requestCount:initial.requestCount,replyCount:initial.replyCount,previousIds:initial.siteIds,observedAtMs:tentativeAtMs,previewTick,actualGreen:initial};
 },{hostName,c:legal,checked});
 const tentativeGround=structuredClone(plan),placementTapAtMs=Date.now(),touch=[{x:plan.css[0],y:plan.css[1],id:1,radiusX:1,radiusY:1,force:1}];
 const [anchorResult]=await Promise.all([groundCDP.send("Runtime.evaluate",{expression:"window.__actualGreenConfirmGuard.refreshAnchor()",returnByValue:true}),groundCDP.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:touch}),groundCDP.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);await groundCDP.detach();
 const refresh=anchorResult.result?.value??null;
 if(refresh?.ok)plan={...plan,observedAtMs:refresh.actualBrowserRefreshMs,tick:refresh.current.tick,sequence:refresh.current.sequence,actualGreen:refresh.current};
 const actualGreenGuard=await page.evaluate(()=>({anchor:window.__actualGreenConfirmGuard.anchor,refresh:window.__actualGreenConfirmGuard.refresh,events:window.__actualGreenConfirmGuard.events,blocked:window.__actualGreenConfirmGuard.blocked}));
 receipt.actualPaidLifecycle.ground={plan,tentativeGround,actualQueuedGroundRefresh:refresh,actualQueuedGroundRefreshException:anchorResult.exceptionDetails??null,actualOriginalScreenshot:null,placementTapAtMs,inputAuthority:"actual-native-preview-positive-then-second-trusted-raw-confirmation",actualGreenGuard};save();
 assert(refresh?.ok&&!anchorResult.exceptionDetails&&JSON.stringify(refresh)===JSON.stringify(actualGreenGuard.refresh)&&actualGreenGuard.anchor===plan.observedAtMs&&refresh.actualBrowserRefreshMs>=tentativeGround.observedAtMs&&!actualGreenGuard.blocked&&actualGreenGuard.events.map(x=>x.type).join(",")==="pointerdown,pointerup"&&actualGreenGuard.events.every(x=>x.trusted&&x.pointerType==="touch"&&!x.blocked&&x.age>=0&&x.age<=10000&&x.actualPreviewAgeTicks>30),"HOLD actual green physical guard incomplete; no repeated paid action");
 await page.waitForFunction(({hostName,plan})=>{const q=window[hostName],s=q.client.snapshot;return q.requests.slice(plan.requestCount).filter(x=>x.type==="placement-preview"&&x.confirmIntent===true&&x.expiredIntentRecheck===true).length===1&&q.requests.slice(plan.requestCount).filter(x=>x.type==="tap").length===1&&q.requests.slice(plan.requestCount).some(x=>x.type==="tap"&&x.actualPreviewConfirmation?.cell.join(",")===plan.cell.join(",")&&x.actualPreviewConfirmation?.worker===plan.worker&&x.actualPreviewConfirmation.expiredIntentRecheck===true&&Math.hypot(...x.at.map((v,i)=>v-plan.logical[i]))<3&&q.replies.slice(plan.replyCount).some(r=>r.request_id===x.request_id&&r.accepted&&r.session===plan.session))&&s.sites.some(x=>x.owner===0&&x.kind==="barracks"&&x.cell.join(",")===plan.cell.join(",")&&!plan.previousIds.includes(x.id))&&!s.hud.pending;},{hostName,plan},{timeout:45000,polling:100});
 const placed=await page.evaluate(({hostName,plan})=>{const q=window[hostName],s=q.client.snapshot;return s.sites.find(x=>x.owner===0&&x.kind==="barracks"&&x.cell.join(",")===plan.cell.join(",")&&!plan.previousIds.includes(x.id));},{hostName,plan});assert.equal(placed.footprint.length,21);assert.deepEqual(placed.footprint.map(x=>x.join(",")).sort(),plan.mask.map(x=>x.join(",")).sort());
 receipt.actualPaidLifecycle.nativePlacement=placed;receipt.actualPaidLifecycle.actualExpiredIntentFreshPaidRaw=await page.evaluate(({hostName,plan})=>{const q=window[hostName],requests=q.requests.slice(plan.requestCount);return {requests,replies:q.replies.slice(plan.replyCount).filter(x=>requests.some(r=>r.request_id===x.request_id)),session:q.client.snapshot.session,tick:q.client.snapshot.tick};},{hostName,plan});save();const paidShot=await proof.capture("actual-paid-native-barracks-placed");receipt.actualPaidLifecycle.actualPlacedOriginalScreenshot=paidShot.shot;save();
 const paid=await archive("paid-placed");const site=paid.typed.ownSites.find(x=>x.index===placed.id);assert(site?.kind==="barracks"&&site.paid_pad&&!site.legacy_pad&&site.owner===0&&!site.ruined&&paid.typed.ownSites.length===before.typed.ownSites.length+1);assert.deepEqual(debit(before.typed,paid.typed),[0,70,0]);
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
