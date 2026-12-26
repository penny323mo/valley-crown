"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const H=x=>crypto.createHash("sha256").update(x).digest("hex");
exports.runTouchGate=async function({page,cdp,receipt,save,capture,out,workerId,inspectVersion}){
 const snapshot=()=>page.evaluate(()=>window.ValleyCrownRenderStatus.read()), storage=()=>page.evaluate(async()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage).sort(),idb:(await indexedDB.databases()).map(x=>x.name).sort()}));
 const initial=await storage(),key="valley-crown.three.v1.realm.session.civic-crossroads-timber.v1.4";assert.deepEqual(initial,{local:{},session:[],idb:[]});assert.equal(await page.evaluate(()=>window.ValleyCrownNewEngineSaveNamespace),"vc-three-v1");
 receipt.actual_touch_gate={schema:"vc-actual-current-native-touch-up-isolated/1",workerId,controls:[],negatives:[],typedSave:null,cold:false,paid:false};const gate=receipt.actual_touch_gate;save();
 const state=async want=>{await page.waitForFunction(w=>{const q=window.ValleyCrownRenderStatus.read();return q.native?.active&&q.native.hud.lifecycle_state===w&&q.native.session===q.displayed?.session&&q.displayed.hud.lifecycle_state===w&&!q.actualNativeFallback&&!q.fatal;},want,{timeout:45000});return snapshot();};
 async function arm(domain,action,mode){
  return page.evaluate(({domain,action,mode})=>{
   const status=()=>window.ValleyCrownRenderStatus.read(),attr=domain==="lifecycle"?"data-actual-lifecycle-action":"data-actual-action",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),relevant=a=>domain==="lifecycle"?[a.session,a.modelIdentity,a.state,a.token,a.action,a.label,a.nativeRect,a.method]:a;
   function read(){const q=status(),s=q.native,d=q.displayed,h=document.querySelector(".vc-battle"),bs=[...h?.querySelectorAll("button["+attr+"]")??[]].filter(b=>b.getAttribute(attr)===action&&!b.disabled&&b.getClientRects().length);if(!s?.active||!d?.active||s.session!==d.session||bs.length!==1||q.actualNativeFallback||q.fatal)return null;const b=bs[0],r=b.getBoundingClientRect(),p=[Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)],hit=document.elementFromPoint(...p);if(!(hit===b||b.contains(hit))||r.width<44||r.height<44)return null;
    const row=x=>{const rows=(domain==="lifecycle"?x.hud.lifecycle_commands:x.hud.commands)?.filter(c=>c.action===action&&c.token===b.dataset.actualToken&&c.label===b.getAttribute("aria-label"));if(rows?.length!==1)return null;const c=rows[0],a=x.hud;return {session:x.session,modelIdentity:x.native_viewport_recovery?.actual_model_identity??null,state:a.lifecycle_state,token:c.token,action:c.action,label:c.label,nativeRect:c.rect,method:c.method??null,price:c.display_cost??null,selected:a.selected,pending:a.pending,facility:a.facility,bank:a.bank,category:a.deck_category??null,view:x.view,current:x.terrain?.current_b64,explored:x.terrain?.explored_b64};};
    const native=row(s),shown=row(d);if(!native||!shown||!native.modelIdentity||!eq(relevant(native),relevant(shown)))return null;return {native,shown,actualFogSynchronized:native.current===shown.current&&native.explored===shown.explored,actualFullContextSynchronized:eq(native,shown),cssRect:[r.x,r.y,r.width,r.height],p,requestCount:q.requests.length,sequence:s.sequence,shownSequence:d.sequence,tick:s.tick};}
   const old=window.__vcTouchGateObserver;if(old?.listener)for(const type of ["pointerdown","pointermove","pointerup","pointercancel","click","keydown","keyup"])window.removeEventListener(type,old.listener,true);
   const tentative=read();if(!tentative)return null;const g={mode,domain,action,tentative,plan:null,events:[],blocked:false};
   const same=(a,b)=>!!a&&!!b&&eq(relevant(a.native),relevant(b.native))&&eq(relevant(a.shown),relevant(b.shown))&&eq(a.cssRect,b.cssRect)&&eq(a.p,b.p)&&a.requestCount===b.requestCount;
   g.refresh=()=>{const p=read();if(!same(p,tentative)){g.blocked=true;return {ok:false,current:p};}g.plan={...p,anchor:Date.now()};return {ok:true,current:g.plan};};
   g.listener=e=>{const now=Date.now(),q=status(),p=g.plan,cur=read();const physical=e.type==="pointerdown"||e.type==="pointerup",a={type:e.type,trusted:e.isTrusted,pointerType:e.pointerType??null,pointerId:e.pointerId??null,primary:e.isPrimary??null,point:[e.clientX??null,e.clientY??null],key:e.key??null,detail:e.detail??null,sourceFiresTouch:e.sourceCapabilities?.firesTouchEvents??null,at:now,age:p?now-p.anchor:null,same:same(cur,p),current:cur,requestsBeforeEvent:q.requests.slice(tentative.requestCount),requestCount:q.requests.length,defaultPrevented:e.defaultPrevented};
    if(mode==="touch"&&physical){const valid=e.isTrusted&&e.pointerType==="touch"&&e.isPrimary&&p&&a.same&&a.age>=0&&a.age<=10000&&Math.hypot(e.clientX-p.p[0],e.clientY-p.p[1])<=2;if(!valid||g.blocked){g.blocked=true;e.preventDefault();e.stopImmediatePropagation();}}
    g.events.push(a);
   };window.__vcTouchGateObserver=g;for(const type of ["pointerdown","pointermove","pointerup","pointercancel","click","keydown","keyup"])window.addEventListener(type,g.listener,true);return tentative;
  },{domain,action,mode});
 }
 async function disarm(){await page.evaluate(()=>{const g=window.__vcTouchGateObserver;if(g?.listener)for(const type of ["pointerdown","pointermove","pointerup","pointercancel","click","keydown","keyup"])window.removeEventListener(type,g.listener,true);window.__vcTouchGateObserver=null;});}
 async function collect(t){return page.evaluate(t=>{const q=window.ValleyCrownRenderStatus.read(),g=window.__vcTouchGateObserver;return {plan:g?.plan,events:g?.events??[],blocked:g?.blocked??null,requests:q.requests.slice(t.requestCount),replies:q.replies.filter(r=>q.requests.slice(t.requestCount).some(x=>x.request_id===r.request_id)),native:{session:q.native.session,tick:q.native.tick,state:q.native.hud.lifecycle_state,selected:q.native.hud.selected,bank:q.native.hud.bank},shown:{session:q.displayed?.session,tick:q.displayed?.tick,state:q.displayed?.hud?.lifecycle_state,selected:q.displayed?.hud?.selected,bank:q.displayed?.hud?.bank}};},t);}
 const cmdTouch=(type,touchPoints)=>cdp.send("Input.dispatchTouchEvent",{type,touchPoints}), contact=(p,id)=>({x:p[0],y:p[1],id,radiusX:1,radiusY:1,force:1});
 async function control(domain,action,mode="touch",expectedState=null){
  let t=await arm(domain,action,mode);if(!t){gate.controls.push({domain,action,mode,stage:"actual_control_arm_unavailable"});save();throw Error("actual current 44px native control absent "+action);}let queued;
  if(mode==="touch"){
   [queued]=await Promise.all([cdp.send("Runtime.evaluate",{expression:"window.__vcTouchGateObserver.refresh()",returnByValue:true}),cmdTouch("touchStart",[contact(t.p,1)]),cmdTouch("touchEnd",[])]);
   if(queued.exceptionDetails||!queued.result.value?.ok){gate.controls.push({domain,action,mode,tentative:t,stage:"actual_queued_refresh_hold",queued:queued.result.value??null,exception:queued.exceptionDetails??null,actual:await collect(t)});save();throw Error("HOLD queued actual native control changed");}
  }else{
   const refresh=await page.evaluate(()=>window.__vcTouchGateObserver.refresh());if(!refresh.ok){gate.controls.push({domain,action,mode,tentative:t,stage:"actual_mouse_keyboard_refresh_hold",refresh,actual:await collect(t)});save();throw Error("HOLD actual mouse keyboard current control changed");}
   if(mode==="mouse")await page.mouse.click(...t.p);
   else if(mode==="keyboard"){
    let focus=false;for(let i=0;i<60;i++){focus=await page.evaluate(({domain,action})=>{const b=document.activeElement;return b?.tagName==="BUTTON"&&b.getAttribute(domain==="lifecycle"?"data-actual-lifecycle-action":"data-actual-action")===action;},{domain,action});if(focus)break;await page.keyboard.press("Tab");}if(!focus){gate.controls.push({domain,action,mode,tentative:t,stage:"actual_keyboard_focus_hold",actual:await collect(t)});save();throw Error("Actual keyboard focus route unavailable");}await page.keyboard.press("Enter");
   }else throw Error("unexpected mode");
  }
  let waitError=null;try{await page.waitForFunction(({n,action,token})=>{const q=window.ValleyCrownRenderStatus.read(),r=q.requests.slice(n).find(x=>x.action===action&&x.token===token);return r&&q.replies.some(x=>x.request_id===r.request_id&&x.accepted);},{n:t.requestCount,action,token:t.native.token},{timeout:45000,polling:100});}catch(e){waitError=String(e);}
  if(mode==="touch"){try{await page.waitForFunction(()=>window.__vcTouchGateObserver.events.some(e=>e.type==="click"),null,{timeout:12000,polling:100});}catch{}}
  // Real duplicate event observation, not an injected or forced click.
  await new Promise(r=>setTimeout(r,2000));const a=await collect(t),item={domain,action,mode,tentative:t,actual:a,waitError};gate.controls.push(item);save();
  assert(!waitError&&!a.blocked&&a.plan&&a.requests.length===1&&a.replies.length===1);const r=a.requests[0],p=a.replies[0];assert(r.type===domain&&r.action===action&&r.token===t.native.token&&p.request_id===r.request_id&&p.accepted&&p.session===t.native.session);
  if(mode==="touch"){
   const ph=a.events.filter(e=>["pointerdown","pointerup"].includes(e.type));assert.deepEqual(ph.map(e=>e.type),["pointerdown","pointerup"]);assert(ph.every(e=>e.trusted&&e.pointerType==="touch"&&e.primary&&e.same&&e.age>=0&&e.age<=10000&&e.requestCount===t.requestCount));assert(ph[0].pointerId===ph[1].pointerId&&ph.every(e=>e.current.native.modelIdentity===t.native.modelIdentity&&e.current.shown.modelIdentity===t.native.modelIdentity));item.actualPhysicalContext={modelIdentity:t.native.modelIdentity,lifecycleRelevantOnly:domain==="lifecycle",fogSynchronizedAtEndpoints:ph.map(e=>e.current.actualFogSynchronized),fullContextSynchronizedAtEndpoints:ph.map(e=>e.current.actualFullContextSynchronized),prePhysicalAtlasOrBankMayAdvance:domain==="lifecycle",nativeAndShownRelevantExactAtEndpoints:true};
   const clicks=a.events.filter(e=>e.type==="click");assert(clicks.length<=1);if(clicks.length){const c=clicks[0];assert(c.trusted&&c.pointerType==="touch"&&c.pointerId===ph[0].pointerId&&Math.hypot(...c.point.map((n,i)=>n-ph[1].point[i]))<=2&&c.at>=ph[1].at&&c.requestsBeforeEvent.length===1&&c.requestsBeforeEvent[0].request_id===r.request_id);item.actualCompatibility={observed:true,delayMs:c.at-ph[1].at,requestAcceptedOnceBeforeClick:true,noDuplicateAfterClick:true};}else item.actualCompatibility={observed:false,noDuplicateDuringActualObservation:true,browserClickAbsenceNotSuppressionProof:true};
  }else if(mode==="mouse"){const clicks=a.events.filter(e=>e.type==="click");assert(clicks.some(e=>e.trusted&&e.pointerType==="mouse"&&e.requestCount===t.requestCount));}
  else{assert(a.events.some(e=>e.type==="keydown"&&e.trusted&&e.key==="Enter")&&a.events.some(e=>e.type==="click"&&e.trusted&&e.detail===0&&e.requestCount===t.requestCount));}
  save();if(expectedState)await state(expectedState);return item;
 }
 async function negative(kind,baseline){
  const t=await arm("lifecycle","request_save",kind);if(!t){gate.negatives.push({kind,stage:"actual_negative_arm_unavailable"});save();throw Error("Actual negative control unavailable");}const r=t.cssRect,p=t.p;
  const t0=[contact(p,1)],p2=[p[0]+12,p[1]];assert(p2[0]<r[0]+r[2]);
  const moves=kind==="drag"?[["touchStart",t0],["touchMove",[contact(p2,1)]],["touchEnd",[]]]:kind==="cancel"?[["touchStart",t0],["touchCancel",[]]]:[["touchStart",t0],["touchStart",[contact(p,1),contact(p2,2)]],["touchEnd",[]]];
  const [refresh]=await Promise.all([cdp.send("Runtime.evaluate",{expression:"window.__vcTouchGateObserver.refresh()",returnByValue:true}),...moves.map(([type,points])=>cmdTouch(type,points))]);if(!refresh.result.value?.ok||refresh.exceptionDetails){gate.negatives.push({kind,tentative:t,stage:"actual_negative_refresh_hold",refresh:refresh.result.value??null,exception:refresh.exceptionDetails??null,actual:await collect(t)});save();throw Error("HOLD actual negative refresh changed");}
  await new Promise(r=>setTimeout(r,9000));const a=await collect(t),after=await storage(),item={kind,tentative:t,actual:a,storageUnchanged:JSON.stringify(after)===JSON.stringify(baseline)};gate.negatives.push(item);save();
  const ev=a.events.filter(e=>e.trusted&&e.pointerType==="touch");assert(ev.some(e=>e.type==="pointerdown")&&a.requests.length===0&&a.replies.length===0&&a.native.state==="paused"&&item.storageUnchanged);
  if(kind==="drag")assert(ev.some(e=>e.type==="pointermove"&&Math.hypot(...e.point.map((n,i)=>n-t.p[i]))>=9)&&ev.some(e=>["pointerup","pointercancel"].includes(e.type)));
  else if(kind==="cancel")assert(ev.some(e=>e.type==="pointercancel"));
  else assert(new Set(ev.filter(e=>e.type==="pointerdown").map(e=>e.pointerId)).size===2);
 }
 await control("lifecycle","pause","touch","paused");
 await control("lifecycle","request_save","touch","confirm");await control("lifecycle","cancel_save","touch","paused");assert.deepEqual(await storage(),initial);gate.cancelNoWrite=true;save();
 await control("lifecycle","request_save","touch","confirm");const confirm=await control("lifecycle","confirm_save","touch","paused");
 await page.waitForFunction(k=>typeof localStorage.getItem(k)==="string"&&localStorage.getItem(k).length>0,key,{timeout:300000});
 const stored=await storage(),raw=stored.local[key];assert.deepEqual(Object.keys(stored.local),[key]);assert.deepEqual(stored.session,initial.session);assert.deepEqual(stored.idb,initial.idb);const typed=inspectVersion(raw,4,3);assert.throws(()=>inspectVersion(raw,4,1));assert.throws(()=>inspectVersion(raw,4,2));const pause=await snapshot();assert(typed.ticks===pause.native.tick&&typed.ticks>0&&pause.native.hud.lifecycle_state==="paused");
 const file="actual-touch-up-confirmed-v3-4p.transport.json";fs.writeFileSync(path.join(out,file),raw,{flag:"wx"});gate.typedSave={key,file,bytes:Buffer.byteLength(raw),sha256:H(raw),typed,requestId:confirm.actual.requests[0].request_id};save();
 gate.actual_physical_typed_save_scope=true;save();
 for(const k of ["drag","cancel","multitouch"])await negative(k,stored);
 await control("lifecycle","request_save","mouse","confirm");await control("lifecycle","cancel_save","keyboard","paused");assert.deepEqual(await storage(),stored);gate.mouseKeyboardCancelNoRewrite=true;save();
 await control("lifecycle","resume","touch","battle");assert.deepEqual(await storage(),stored);gate.resumeNoRewrite=true;gate.lifecycleComplete=true;save();await disarm();
 async function runDeck(id){const cur=await snapshot();assert(cur.native.hud.selected.join()===String(id)&&cur.displayed.hud.selected.join()===String(id)&&cur.native.actors.some(a=>a.id===id&&a.seat===cur.native.seat&&a.kind==="worker"));gate.workerId=id;save();
  await control("command","deck_open","touch");await control("command","economy","touch");await control("command","deck_close","touch");assert.deepEqual(await storage(),stored);
  gate.complete=gate.controls.length===11&&gate.negatives.length===3&&gate.cancelNoWrite&&gate.resumeNoRewrite&&gate.mouseKeyboardCancelNoRewrite&&!!gate.typedSave;save();assert(gate.complete);await disarm();return gate;
 }
 return {gate,runDeck};
};