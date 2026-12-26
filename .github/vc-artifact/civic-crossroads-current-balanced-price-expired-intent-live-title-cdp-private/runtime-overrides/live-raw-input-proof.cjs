"use strict";
// Browser helper for the actual integrated live Three scene only. Reads
// native bridge snapshots but never calls bridge commands/direct game hooks.
// All actions are actual touchscreen / CDP touch input. Caller must pin
// official source, actual Three assets, host name, Chromium and exact backend.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
function makeLiveRawProof({page,context,hostName,backend,out,receipt,save}){
 assert(["webgpu","webgl2"].includes(backend)&&typeof hostName==="string");
 let serial=0,session=null,captureSession=null,captureBackend="playwright";
 receipt.actualRawTouchEvidence??=[];receipt.actualRawScreenEvidence??=[];
 const expect=async(boxGuard=null)=>{
 await page.waitForFunction(({hostName,backend})=>{const q=window[hostName],s=q?.client?.snapshot,g=q?.game,e=g?.evidence;return s?.active&&g&&!g.nativeFallback&&e?.actual_backend===backend&&e?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e?.missing?.length===0&&e?.session===s.session&&e?.sequence===s.sequence;},{hostName,backend},{timeout:30000});
 return page.evaluate(({hostName,backend,boxGuard})=>{
  const q=window[hostName],s=q?.client?.snapshot,g=q?.game;if(!s?.active||!g||!g.host||!g.canvas)throw Error("No actual live integrated authority");
  const r=g.canvas.getBoundingClientRect(),u=g.host.getBoundingClientRect(),cs=getComputedStyle(g.canvas),e=g.evidence??{};
  if(g.nativeFallback||e.actual_backend!==backend||e.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.missing?.length!==0||e.session!==s.session||e.sequence!==s.sequence||cs.visibility!=="visible"||cs.display==="none"||g.host.hidden||r.width<=0||r.height<=0)throw Error("Actual new renderer not ready; no input");
  const qSnapshot=JSON.stringify(s,(k,v)=>{if(["current","explored","known"].includes(k)&&ArrayBuffer.isView(v))return undefined;return ArrayBuffer.isView(v)?Array.from(v):v;});
  let boxPlan=null;
  if(boxGuard){
   const old=window.__vcActualBoxGuard;if(old?.listener)document.removeEventListener("pointerdown",old.listener,true);if(old?.rest)for(const type of ["pointermove","pointerup","pointercancel"])document.removeEventListener(type,old.rest,true);
   if(!s.input_allowed||s.hud.lifecycle_state!=="battle"||s.hud.pending||!Array.isArray(boxGuard.ids)||boxGuard.ids.length<2)throw Error("Actual box plan unavailable");
   const v=s.view,[vx,vy,vw,vh]=v.logical_rect,project=(view,p)=>{const d=p.map((n,i)=>n-view.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0),[x,y,w,h]=view.logical_rect,H=view.keep_aspect===1?view.orthographic_size:view.orthographic_size*h/w,W=H*w/h;return [x+w*(.5+dot(view.basis[0])/W),y+h*(.5-dot(view.basis[1])/H)]};
   const own=s.actors.filter(a=>boxGuard.ids.includes(a.id));if(own.length!==boxGuard.ids.length||own.some(a=>a.seat!==s.seat||a.mode!=="idle"||!boxGuard.stablePlan.actors.some(z=>z.id===a.id&&Math.hypot(...z.world.map((n,i)=>n-a.world[i]))<=.025)))throw Error("Actual naturally idle stable own group no longer available");
   const pp=own.map(a=>project(v,[a.world[0],a.world[1]+.45,a.world[2]])),a=[Math.min(...pp.map(p=>p[0]))-12,Math.min(...pp.map(p=>p[1]))-12],b=[Math.max(...pp.map(p=>p[0]))+12,Math.max(...pp.map(p=>p[1]))+12],steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b];
   const blocked=(snap,p)=>[...snap.hud.commands.map(c=>c.rect),...snap.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
   const css=steps.map(p=>{const x=r.left+(p[0]-vx)*r.width/vw,y=r.top+(p[1]-vy)*r.height/vh;if(blocked(s,p)||document.elementFromPoint(x,y)!==g.canvas)throw Error("Actual current planned box path obstructed");return [x,y]});
   if(Math.hypot(css[3][0]-css[0][0],css[3][1]-css[0][1])<9)throw Error("Actual box drag too short");
   boxPlan={ids:boxGuard.ids,steps,css,session:s.session,sequence:s.sequence,view:s.view,requestCount:q.requests.length,stablePlan:boxGuard.stablePlan};
   const guard={plan:boxPlan,delivery:null,anchor:null,gesture:[],pointerId:null,blocked:false};guard.listener=event=>{if(event.pointerType!=="touch")return;const now=Date.now(),cur=q.client.snapshot,shown=q.game.displayedSnapshot,rr=g.canvas.getBoundingClientRect(),hr=g.host.getBoundingClientRect(),curRows=cur.actors.filter(z=>boxPlan.ids.includes(z.id)),maxAgeMs=guard.anchor==null?null:now-guard.anchor;
    const same=cur.session===boxPlan.session&&shown?.session===cur.session&&shown.sequence===cur.sequence&&cur.input_allowed&&cur.hud.lifecycle_state==="battle"&&!cur.hud.pending&&JSON.stringify(cur.view)===JSON.stringify(boxPlan.view)&&JSON.stringify(shown.view)===JSON.stringify(cur.view)&&rr.left===r.left&&rr.top===r.top&&rr.width===r.width&&rr.height===r.height&&hr.left===u.left&&hr.top===u.top&&hr.width===u.width&&hr.height===u.height;
    const inside=curRows.length===boxPlan.ids.length&&curRows.every(z=>{const p=project(cur.view,[z.world[0],z.world[1]+.45,z.world[2]]);return z.seat===cur.seat&&z.mode==="idle"&&boxPlan.stablePlan.actors.some(y=>y.id===z.id&&Math.hypot(...y.world.map((n,i)=>n-z.world[i]))<=.025)&&p[0]>=a[0]&&p[0]<=b[0]&&p[1]>=a[1]&&p[1]<=b[1];});
    const pathCurrent=!steps.some((p,i)=>blocked(cur,p)||document.elementFromPoint(...css[i])!==g.canvas),startHit=document.elementFromPoint(event.clientX,event.clientY)===g.canvas&&Math.hypot(event.clientX-css[0][0],event.clientY-css[0][1])<=2;
    const ok=event.isTrusted&&same&&inside&&pathCurrent&&startHit&&maxAgeMs!==null&&maxAgeMs>=0&&maxAgeMs<=10000;
    guard.delivery={ok,actualBrowserWallMs:now,actualAnchor:guard.anchor,maxAgeMs,trusted:event.isTrusted,pointerType:event.pointerType,session:cur.session,sequence:cur.sequence,tick:cur.tick,shownSequence:shown?.sequence,selected:cur.hud.selected,same,inside,pathCurrent,startHit,nativeView:cur.view,displayedView:shown?.view,requestCount:q.requests.length,geometry:{viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[rr.x,rr.y,rr.width,rr.height],host:[hr.x,hr.y,hr.width,hr.height]}};
    guard.pointerId=event.pointerId;guard.blocked=!ok;guard.gesture.push({type:event.type,trusted:event.isTrusted,pointerType:event.pointerType,css:[event.clientX,event.clientY],session:cur.session,sequence:cur.sequence,tick:cur.tick,group:curRows.map(z=>({id:z.id,mode:z.mode,world:z.world})),blocked:guard.blocked});document.removeEventListener("pointerdown",guard.listener,true);
    if(!ok){event.preventDefault();event.stopImmediatePropagation();}
   };
   guard.rest=event=>{if(guard.pointerId===null||event.pointerId!==guard.pointerId||event.pointerType!=="touch")return;const cur=q.client.snapshot,rows=cur.actors.filter(z=>boxPlan.ids.includes(z.id));guard.gesture.push({type:event.type,trusted:event.isTrusted,pointerType:event.pointerType,css:[event.clientX,event.clientY],session:cur.session,sequence:cur.sequence,tick:cur.tick,group:rows.map(z=>({id:z.id,mode:z.mode,world:z.world})),blocked:guard.blocked});if(guard.blocked){event.preventDefault();event.stopImmediatePropagation();}if(["pointerup","pointercancel"].includes(event.type))for(const type of ["pointermove","pointerup","pointercancel"])document.removeEventListener(type,guard.rest,true);};
   window.__vcActualBoxGuard=guard;document.addEventListener("pointerdown",guard.listener,true);for(const type of ["pointermove","pointerup","pointercancel"])document.addEventListener(type,guard.rest,true);
  }
  return {snapshot:JSON.parse(qSnapshot),render:JSON.parse(JSON.stringify(e)),viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[r.x,r.y,r.width,r.height],host:[u.x,u.y,u.width,u.height],actualBackend:backend,boxPlan};
 },{hostName,backend,boxGuard});};
 // Actual screenshot backend continuity, never simulate a frame. A genuine
 // Playwright timeout may switch to full direct compositor capture only.
 const directCapture=async()=>{captureSession??=await context.newCDPSession(page);let timer;try{const q=await Promise.race([captureSession.send("Page.captureScreenshot",{format:"png",fromSurface:true,captureBeyondViewport:false,optimizeForSpeed:true}),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error("Actual direct CDP capture timed out 90000ms")),90000))]);return Buffer.from(q.data,"base64");}finally{clearTimeout(timer);}};
 function cssActual(original,geometry){
  const im=PNG.sync.read(original),[w,h]=geometry.viewport;
  if(im.width===w&&im.height===h)return {css:original,conversion:"actual-css-identity",originalDimensions:[im.width,im.height]};
  const d=geometry.dpr;assert(Number.isInteger(d)&&d>=1&&d<=4&&im.width===w*d&&im.height===h*d,"HOLD actual compositor PNG geometry");
  const result=new PNG({width:w,height:h});
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(let k=0;k<4;k++){let n=0;for(let dy=0;dy<d;dy++)for(let dx=0;dx<d;dx++)n+=im.data[((y*d+dy)*im.width+x*d+dx)*4+k];result.data[(y*w+x)*4+k]=Math.round(n/(d*d));}
  return {css:PNG.sync.write(result),conversion:"actual-full-compositor-css-box-"+d+"x"+d,originalDimensions:[im.width,im.height]};
 }
 const capture=async(label,boxSpec=null)=>{
  let before=await expect(),began=Date.now(),original;
  receipt.actualRawCaptureAttempts??=[];
  if(captureBackend==="playwright"){
   try{original=await page.screenshot({scale:"css",animations:"allow",timeout:45000});}
   catch(e){if(!/TimeoutError|Timeout .* exceeded/.test(String(e)))throw e;receipt.actualRawCaptureAttempts.push({label,backend:"Playwright.page.screenshot",beganAtMs:began,endedAtMs:Date.now(),actualError:String(e),switchTo:"direct-CDP-full-compositor"});save();captureBackend="direct-CDP";before=await expect();began=Date.now();}
  }
  if(captureBackend==="direct-CDP")original=await directCapture();
  const time=Date.now(),after=await expect(boxSpec?{...boxSpec,capturedAtMs:time}:null);
  assert.deepEqual(before.viewport,after.viewport);assert.deepEqual(before.canvas,after.canvas);assert.deepEqual(before.host,after.host);assert.equal(before.dpr,after.dpr);assert.equal(before.snapshot.session,after.snapshot.session);
  assert.equal(before.actualBackend,backend);assert.equal(after.actualBackend,backend);assert(after.snapshot.sequence>=before.snapshot.sequence);
  const actual=cssActual(original,after),raw=actual.css,im=PNG.sync.read(raw);assert.deepEqual([im.width,im.height],after.viewport);
  const f=String(++serial).padStart(3,"0")+"-"+label+".png";fs.writeFileSync(path.join(out,f),raw,{flag:"wx"});
  let originalFile=f;if(actual.conversion!=="actual-css-identity"){originalFile=f.replace(/\.png$/,".original-compositor.png");fs.writeFileSync(path.join(out,originalFile),original,{flag:"wx"});}
  const shot={file:f,sha256:H(raw),bytes:raw.length,width:im.width,height:im.height,beganAtMs:began,capturedAtMs:time,actualBackend:backend,captureBackend:captureBackend==="playwright"?"Playwright.page.screenshot":"Page.captureScreenshot",geometry:{viewport:after.viewport,dpr:after.dpr,canvas:after.canvas,host:after.host},beforeSequence:before.snapshot.sequence,afterSequence:after.snapshot.sequence,session:after.snapshot.session,tick:after.snapshot.tick,actualOriginalPng:actual.conversion==="actual-css-identity",actualOriginalCompositorPng:true,originalFile,originalSha256:H(original),originalBytes:original.length,originalDimensions:actual.originalDimensions,conversion:actual.conversion};
  receipt.actualRawScreenEvidence.push(shot);receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({screen:shot.file,before:before.snapshot,after:after.snapshot,render:after.render});save();return {shot,before,after};
 };
 const replyAfter=async(row,beforeCount)=>{
  const r=await page.waitForFunction(({hostName,row,beforeCount})=>{const q=window[hostName],rs=q.requests.slice(beforeCount);const got=rs.filter(x=>x.type===row.type&&(row.action===undefined||x.action===row.action)&&(row.token===undefined||x.token===row.token));return got.find(x=>q.replies.some(p=>p.request_id===x.request_id&&p.accepted&&(p.session===row.session||row.allowInactiveAfter===true&&p.session===0)))||false;},{hostName,row,beforeCount},{timeout:30000});
  const req=await r.jsonValue(),p=await page.evaluate(({hostName,id})=>window[hostName].replies.find(x=>x.request_id===id),{hostName,id:req.request_id});
  assert(p?.accepted&&(p.session===row.session||row.allowInactiveAfter===true&&p.session===0));return {request:req,reply:p};
 };
 const requestCount=()=>page.evaluate(h=>window[h].requests.length,hostName);
 async function tapButton(domain,action,label=domain+"-"+action,allowInactiveAfter=false){
  assert(!allowInactiveAfter||domain==="lifecycle"&&["confirm_title","return_finished_title"].includes(action));
  assert(["command","lifecycle"].includes(domain));session??=await context.newCDPSession(page);
  receipt.actualBoundedControlFreshnessAttempts??=[];
  for(let attempt=1;attempt<=3;attempt++){
   const before=await expect(),tentative=await page.evaluate(({hostName,domain,action})=>{
    const q=window[hostName],g=q.game,attribute=domain==="lifecycle"?"data-actual-lifecycle-action":"data-actual-action";
    const read=()=>{const s=q.client.snapshot,shown=g.displayedSnapshot,rows=domain==="lifecycle"?s.hud.lifecycle_commands:s.hud.commands,matches=[...g.host.querySelectorAll("button["+attribute+"]")].filter(b=>b.getAttribute(attribute)===action&&!b.disabled&&b.getClientRects().length&&getComputedStyle(b).visibility==="visible");
     if(matches.length!==1)return null;const b=matches[0],a=rows.filter(x=>x.action===action&&x.label===b.getAttribute("aria-label"));if(a.length!==1)return null;const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,h=document.elementFromPoint(x,y);if(b!==h&&!b.contains(h))return null;
     return {session:s.session,sequence:s.sequence,shownSequence:shown?.sequence,state:s.hud.lifecycle_state,action,token:a[0].token,label:a[0].label,cssRect:[r.x,r.y,r.width,r.height],nativeRect:a[0].rect,p:[x,y],requestCount:q.requests.length,view:s.view,shownView:shown?.view,context:{selected:s.hud.selected.slice(),pending:s.hud.pending,facility:s.hud.facility,bank:s.hud.bank.slice(),deck_category:s.hud.deck_category??null}};};
    const plan=read();if(!plan||plan.cssRect[2]<43.9||plan.cssRect[3]<43.9||plan.sequence!==plan.shownSequence||JSON.stringify(plan.view)!==JSON.stringify(plan.shownView))throw Error("Actual current 44px control/authority unavailable");
    const prior=window.__vcActualControlGuard;if(prior?.listener)for(const type of ["pointerdown","pointerup","pointercancel","click","keydown","wheel"])document.removeEventListener(type,prior.listener,true);
    const observedAtMs=Date.now();plan.actualBrowserTentativeMs=observedAtMs;const guard={anchor:null,refresh:null,gesture:[],delivery:null,blocked:false,plan,pointerId:null,physicalUpAt:null,interleaved:false};const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    // Real live observation executed on the same CDP queue immediately before
    // physical Down/Up. Initial coordinates alone cannot authorize a touch.
    guard.refreshAnchor=()=>{const n=read(),ok=!!n&&guard.anchor===null&&!guard.blocked&&!guard.gesture.length&&n.session===plan.session&&n.state===plan.state&&n.action===plan.action&&n.token===plan.token&&n.label===plan.label&&eq(n.cssRect,plan.cssRect)&&eq(n.nativeRect,plan.nativeRect)&&eq(n.p,plan.p)&&n.requestCount===plan.requestCount&&eq(n.context,plan.context)&&n.sequence===n.shownSequence&&eq(n.view,n.shownView)&&eq(n.view,plan.view)&&n.cssRect[2]>=43.9&&n.cssRect[3]>=43.9;
     if(!ok){guard.blocked=true;guard.refresh={ok:false,actualBrowserRefreshMs:Date.now(),current:n};return guard.refresh;}
     const now=Date.now();Object.assign(plan,n,{actualBrowserAnchorMs:now});guard.anchor=now;guard.refresh={ok:true,actualBrowserRefreshMs:now,current:{...plan}};return guard.refresh;
    };guard.listener=e=>{const now=Date.now(),cur=read(),age=guard.anchor===null?null:now-guard.anchor;
     const same=!!cur&&cur.session===plan.session&&cur.state===plan.state&&cur.token===plan.token&&cur.label===plan.label&&JSON.stringify(cur.cssRect)===JSON.stringify(plan.cssRect)&&JSON.stringify(cur.nativeRect)===JSON.stringify(plan.nativeRect)&&cur.requestCount===plan.requestCount&&JSON.stringify(cur.context)===JSON.stringify(plan.context)&&cur.sequence===cur.shownSequence&&JSON.stringify(cur.view)===JSON.stringify(cur.shownView)&&JSON.stringify(cur.view)===JSON.stringify(plan.view)&&cur.cssRect[2]>=43.9&&cur.cssRect[3]>=43.9&&Math.hypot(e.clientX-plan.p[0],e.clientY-plan.p[1])<=2;
     const physical=e.isTrusted&&e.pointerType==="touch"&&same&&age!==null&&age>=0&&age<=10000;
     // Actual same trusted physical tap remains <=10s. Compatibility click
     // may arrive a few seconds later under actual software browser load.
     // It is not a new touch or stale control: exact same pointer, unchanged
     // current native/displayed context and zero interleaved input/requests.
     let good=false,delay=null;
     if(e.type==="pointerdown"&&guard.gesture.length===0){guard.pointerId=e.pointerId;good=physical;guard.delivery={ok:good,trusted:e.isTrusted,pointerType:e.pointerType,pointerId:e.pointerId,actualAnchor:guard.anchor,actualBrowserWallMs:now,maxAgeMs:age,same,current:cur};}
     else if(e.type==="pointerup"&&guard.gesture.length===1&&e.pointerId===guard.pointerId){good=physical&&!guard.blocked;if(good)guard.physicalUpAt=now;}
     else if(e.type==="click"&&guard.gesture.length===2&&e.pointerId===guard.pointerId&&guard.physicalUpAt!==null){delay=now-guard.physicalUpAt;good=e.isTrusted&&e.pointerType==="touch"&&same&&!guard.blocked&&!guard.interleaved&&delay>=0&&delay<=4000&&age!==null&&age>=0&&age<=14000;}
     else {guard.interleaved=true;}
     if(!good)guard.blocked=true;
     guard.gesture.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,pointerId:e.pointerId??null,maxAgeMs:age,actualCompatibilityDelayMs:delay,same,current:cur,interleaved:guard.interleaved,blocked:guard.blocked});
     if(guard.blocked){e.preventDefault();e.stopImmediatePropagation();}
     if(e.type==="click"||e.type==="pointercancel")for(const type of ["pointerdown","pointerup","pointercancel","click","keydown","wheel"])document.removeEventListener(type,guard.listener,true);
    };window.__vcActualControlGuard=guard;for(const type of ["pointerdown","pointerup","pointercancel","click","keydown","wheel"])document.addEventListener(type,guard.listener,true);return plan;
   },{hostName,domain,action});
   assert(tentative.session===before.snapshot.session);const touch=[{x:tentative.p[0],y:tentative.p[1],id:1,radiusX:1,radiusY:1,force:1}],tapTime=Date.now();
   // Actual exact current row refresh and genuine raw physical Down/Up are
   // queued on a single CDP connection with no host roundtrip between them.
   // Missing/changed refresh is fail-closed at physical listener.
   const [anchorResult]=await Promise.all([session.send("Runtime.evaluate",{expression:"window.__vcActualControlGuard.refreshAnchor()",returnByValue:true}),session.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:touch}),session.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);
   const refresh=anchorResult.result?.value??null,current=refresh?.ok?refresh.current:tentative,time=refresh?.ok?refresh.actualBrowserRefreshMs:null;
   // Always preserve actual event journal and accepted/native requests even
   // when Playwright's independent observer times out under software GPU load.
   // A successful native reply is NOT a substitute for the physical proof.
   let observerError=null;
   try{await page.waitForFunction(()=>window.__vcActualControlGuard?.gesture?.some(z=>z.type==="click"||z.type==="pointercancel"),null,{timeout:15000,polling:50});}catch(e){observerError=String(e);}
   const checkpoint=await page.evaluate(({hostName,requestCount})=>{const q=window[hostName],v=window.__vcActualControlGuard,s=q.client.snapshot;return {guard:{delivery:v?.delivery??null,gesture:v?.gesture??[],blocked:v?.blocked??null,anchor:v?.anchor??null,refresh:v?.refresh??null},requests:q.requests.slice(requestCount),replies:q.replies.slice(),current:{session:s.session,sequence:s.sequence,tick:s.tick,lifecycle:s.hud.lifecycle_state,selected:s.hud.selected,bank:s.hud.bank},local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),sessionKeys:Object.keys(sessionStorage).sort()};},{hostName,requestCount:current.requestCount});
   const guard=checkpoint.guard;
   const actualDomAnchor={kind:"actual-current-displayed-native-dom-row",actualBrowserAnchorMs:time,session:current.session,nativeSequence:current.sequence,displayedSequence:current.shownSequence,token:current.token,label:current.label,action:current.action,cssRect:current.cssRect,nativeRect:current.nativeRect,point:current.p,context:current.context,view:current.view,actualNoPreControlCompositor:true};
   const storageHashes=Object.fromEntries(Object.entries(checkpoint.local).map(([k,v])=>[k,{sha256:H(v),bytes:Buffer.byteLength(v)}]));
   const item={attempt,current,tentative,actualQueuedRefresh:refresh,actualQueuedRefreshException:anchorResult.exceptionDetails??null,actualDomAnchor,guard,tapTime,actualObserverError:observerError,actualPostDispatch:{requests:checkpoint.requests,replies:checkpoint.replies.filter(p=>checkpoint.requests.some(r=>r.request_id===p.request_id)),current:checkpoint.current,storageHashes,sessionKeys:checkpoint.sessionKeys}};receipt.actualBoundedControlFreshnessAttempts.push(item);save();
   // Preserve real disposable test slot bytes on an already accepted save
   // even if the physical event journal is incomplete. Never resend Confirm.
   if(domain==="lifecycle"&&action==="confirm_save"&&item.actualPostDispatch.replies.some(p=>p.accepted)&&receipt.actualSaveCycle?.key){
    const key=receipt.actualSaveCycle.key,raw=checkpoint.local[key];if(typeof raw==="string"&&raw.length){const name="actual-confirm-dispatch-observed-"+current.requestCount+".transport.json";fs.writeFileSync(path.join(out,name),raw,{flag:"wx"});item.actualPostDispatch.observedSave={key,file:name,sha256:H(raw),bytes:Buffer.byteLength(raw),diagnosticOnly:true};save();}
   }
   const g=guard.gesture,d=guard.delivery;
   if(!refresh?.ok||anchorResult.exceptionDetails){const count=await requestCount();item.nativeRequestCountAfterGuard=count;save();assert(count===tentative.requestCount&&guard.blocked&&g.length>=2&&g[0].type==="pointerdown"&&["click","pointercancel"].includes(g.at(-1).type)&&g.every(z=>z.blocked&&z.trusted),"Missing/changed queued refresh generated possible action; HOLD no retry");continue;}
   assert(JSON.stringify(guard.refresh)===JSON.stringify(refresh)&&guard.anchor===time&&current.actualBrowserAnchorMs===time&&time>=tentative.actualBrowserTentativeMs,"Actual queued refresh witness mismatch; HOLD no retry");
   if(observerError&&g.map(z=>z.type).join(",")!=="pointerdown,pointerup,click")throw Error("HOLD actual event observer timeout and incomplete physical witness; native requests retained; no retry");assert(d?.trusted&&d.pointerType==="touch"&&d.actualAnchor===time&&g[0]?.type==="pointerdown"&&g.some(z=>z.type==="pointerup")&&g.every(z=>z.trusted),"Actual control raw touch witness absent");
   if(!d.ok||g.some(z=>z.blocked)){const count=await requestCount();item.nativeRequestCountAfterGuard=count;save();assert(count===current.requestCount,"Blocked actual control sent native request; no retry");continue;}
   assert(g.map(z=>z.type).join(",")==="pointerdown,pointerup,click"&&g.every(z=>z.same&&!z.blocked&&!z.interleaved&&z.pointerId===d.pointerId&&z.maxAgeMs>=0)&&g[0].maxAgeMs<=10000&&g[1].maxAgeMs<=10000&&g[2].maxAgeMs<=14000&&g[2].actualCompatibilityDelayMs===g[2].maxAgeMs-g[1].maxAgeMs&&g[2].actualCompatibilityDelayMs>=0&&g[2].actualCompatibilityDelayMs<=4000&&d.maxAgeMs===d.actualBrowserWallMs-time);
   receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({actualDomAnchor,before:before.snapshot,actualDelivery:d});save();
   const result=await replyAfter({type:domain,action,token:current.token,session:current.session,allowInactiveAfter},current.requestCount);const all=await page.evaluate(({hostName,count})=>window[hostName].requests.slice(count),{hostName,count:current.requestCount});assert(all.length===1&&all[0].request_id===result.request.request_id,"HOLD actual duplicate/interleaving native request; no retry");let after;
   if(allowInactiveAfter){await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===false&&window[h]?.game?.nativeFallback===true,hostName,{timeout:30000});after={snapshot:await page.evaluate(h=>window[h].client.snapshot,hostName)};assert.equal(after.snapshot.active,false);}
   else{await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===true,hostName,{timeout:30000});after=await expect();}
   const proof={kind:"actual-dom-touch",label,domain,current,actualDomAnchor,tapTimeMs:tapTime,request:result.request,reply:result.reply,afterSequence:after.snapshot.sequence,afterLifecycle:after.snapshot.active===false?"inactive":after.snapshot.hud.lifecycle_state,actualDeliveredFreshness:d,actualQueuedGesture:g};receipt.actualRawTouchEvidence.push(proof);save();return {proof,before,after};
  }
  throw Error("HOLD all actual current 44px control freshness attempts stale/blocked native no-op; no accepted action");
 }
 function currentActorRect(s,ids){
  const rows=s.actors.filter(a=>ids.includes(a.id));assert(rows.length===ids.length&&rows.every(a=>a.seat===s.seat));
  const v=s.view,project=p=>{const d=p.map((n,i)=>n-v.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0),[x,y,w,h]=v.logical_rect,H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;return [x+w*(.5+dot(v.basis[0])/W),y+h*(.5-dot(v.basis[1])/H)]};
  const pts=rows.map(a=>project([a.world[0],a.world[1]+.45,a.world[2]]));
  return [[Math.min(...pts.map(p=>p[0]))-12,Math.min(...pts.map(p=>p[1]))-12],[Math.max(...pts.map(p=>p[0]))+12,Math.max(...pts.map(p=>p[1]))+12]];
 }
 async function cssPoints(logical,s){
  return page.evaluate(({hostName,logical,s})=>{const q=window[hostName],g=q.game,v=q.client.snapshot.view,[vx,vy,vw,vh]=v.logical_rect,r=g.canvas.getBoundingClientRect(),blocked=p=>[...q.client.snapshot.hud.commands.map(c=>c.rect),...q.client.snapshot.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);if(q.client.snapshot.session!==s)throw Error("Stale actual scene");
   return logical.map(p=>{const x=r.left+(p[0]-vx)*r.width/vw,y=r.top+(p[1]-vy)*r.height/vh;if(blocked(p)||document.elementFromPoint(x,y)!==g.canvas)throw Error("Actual canvas exclusion/intercept");return [x,y]});
  },{hostName,logical,s});
 }
 const dispatch=async(type,points)=>{session??=await context.newCDPSession(page);const touchPoints=points.map((p,i)=>({x:p[0],y:p[1],id:i+1,radiusX:1,radiusY:1,force:1}));await session.send("Input.dispatchTouchEvent",{type,touchPoints});};
 async function boxSelect(ids,stablePlan){
  assert(ids.length>=2&&stablePlan&&stablePlan.ids.join(",")===ids.join(","));session??=await context.newCDPSession(page);captureSession??=await context.newCDPSession(page);
  receipt.actualBoundedBoxFreshnessAttempts??=[];
  for(let attempt=1;attempt<=3;attempt++){
   // Install current actor/geometry guard BEFORE capturing. No slow renderer
   // roundtrip after screenshot: queue exact actual anchor + real touchStart
   // on same CDP session; absent/stale anchor blocks at document capture.
   let before=await expect({ids,stablePlan}),plan=before.boxPlan,began=Date.now(),original;
   if(captureBackend==="playwright"){
    try{original=await page.screenshot({scale:"css",animations:"allow",timeout:45000});}
    catch(e){if(!/TimeoutError|Timeout .* exceeded/.test(String(e)))throw e;receipt.actualRawCaptureAttempts??=[];receipt.actualRawCaptureAttempts.push({label:"actual-box-pre-"+attempt,backend:"Playwright.page.screenshot",beganAtMs:began,endedAtMs:Date.now(),actualError:String(e),switchTo:"direct-CDP-full-compositor"});save();captureBackend="direct-CDP";before=await expect({ids,stablePlan});plan=before.boxPlan;began=Date.now();}
   }
   if(captureBackend==="direct-CDP")original=await directCapture();
   const time=Date.now(),actual=cssActual(original,before),raw=actual.css,f=String(++serial).padStart(3,"0")+"-actual-box-pre-"+attempt+".png";fs.writeFileSync(path.join(out,f),raw,{flag:"wx"});
   let originalFile=f;if(actual.conversion!=="actual-css-identity"){originalFile=f.replace(/\.png$/,".original-compositor.png");fs.writeFileSync(path.join(out,originalFile),original,{flag:"wx"});}
   const shot={file:f,sha256:H(raw),bytes:raw.length,width:before.viewport[0],height:before.viewport[1],beganAtMs:began,capturedAtMs:time,actualBackend:backend,captureBackend:captureBackend==="playwright"?"Playwright.page.screenshot":"Page.captureScreenshot",geometry:{viewport:before.viewport,dpr:before.dpr,canvas:before.canvas,host:before.host},beforeSequence:before.snapshot.sequence,session:before.snapshot.session,actualOriginalPng:actual.conversion==="actual-css-identity",actualOriginalCompositorPng:true,originalFile,originalSha256:H(original),originalBytes:original.length,originalDimensions:actual.originalDimensions,conversion:actual.conversion};
   const tapTime=Date.now(),age=tapTime-time,item={attempt,shot,plan,nodeDispatchAgeMs:age,actualNoTouch:false};receipt.actualBoundedBoxFreshnessAttempts.push(item);save();
   if(age>10000){item.actualNoTouch=true;item.reason="stale-before-raw-dispatch";save();continue;}
   const set=session.send("Runtime.evaluate",{expression:"window.__vcActualBoxGuard.anchor="+JSON.stringify(time),returnByValue:true}),touch=p=>[{x:p[0],y:p[1],id:1,radiusX:1,radiusY:1,force:1}];
   // Same connection queues anchor + start + all real drag steps + end
   // promptly, no slow renderer roundtrip between actual points. A blocked
   // first event causes document guard to suppress its whole gesture.
   const queued=[set,session.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:touch(plan.css[0])}),...plan.css.slice(1).map(p=>session.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:touch(p)})),session.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})];
   const [anchorResponse]=await Promise.all(queued);
   const actualGuard=await page.evaluate(()=>({delivery:window.__vcActualBoxGuard?.delivery??null,gesture:window.__vcActualBoxGuard?.gesture??[]})),delivery=actualGuard.delivery;item.delivery=delivery;item.actualQueuedGesture=actualGuard.gesture;save();
   assert(!anchorResponse.exceptionDetails&&anchorResponse.result?.value===time,"HOLD actual queued anchor installation failed");
   assert(actualGuard.gesture[0]?.type==="pointerdown"&&actualGuard.gesture.at(-1)?.type==="pointerup"&&actualGuard.gesture.every(z=>z.trusted&&z.pointerType==="touch"&&z.session===plan.session),"HOLD exact real queued touch drag event trace unavailable");
   if(!delivery?.ok){const count=await requestCount();item.nativeRequestCountAfterGuard=count;item.reason="actual-browser-guard-blocked-whole-gesture";save();assert(delivery&&delivery.trusted&&delivery.actualAnchor===time&&count===plan.requestCount&&actualGuard.gesture.every(z=>z.blocked),"HOLD actual blocked gesture not proven native no-op");continue;}
   assert(delivery.actualAnchor===time&&delivery.maxAgeMs===delivery.actualBrowserWallMs-time&&delivery.maxAgeMs>=0&&delivery.maxAgeMs<=10000&&delivery.requestCount===plan.requestCount&&delivery.session===plan.session&&delivery.sequence===delivery.shownSequence&&JSON.stringify(delivery.nativeView)===JSON.stringify(plan.view)&&JSON.stringify(delivery.displayedView)===JSON.stringify(plan.view));assert.deepEqual(delivery.geometry,shot.geometry);
   assert(actualGuard.gesture.every(z=>!z.blocked&&z.group.length===ids.length&&z.group.every(a=>a.mode==="idle"&&stablePlan.actors.some(y=>y.id===a.id&&Math.hypot(...y.world.map((n,i)=>n-a.world[i]))<=.025))),"HOLD actual stable group moved during queued drag");
   shot.afterSequence=delivery.sequence;shot.tick=delivery.tick;receipt.actualRawScreenEvidence.push(shot);receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({screen:shot.file,before:before.snapshot,actualDelivery:delivery});save();
   const reply=await replyAfter({type:"box",session:plan.session},plan.requestCount),after=await expect();assert(ids.every(id=>after.snapshot.hud.selected.includes(id)),"Actual desired naturally idle units absent from resulting native selection");assert.deepEqual(after.snapshot.view,plan.view);assert(Math.hypot(...reply.request.a.map((v,i)=>v-plan.steps[0][i]))<=2&&Math.hypot(...reply.request.b.map((v,i)=>v-plan.steps.at(-1)[i]))<=2,"Actual native box endpoints differ from planned raw drag");
   const proof={kind:"actual-single-finger-box",preScreenshot:shot,tapTimeMs:tapTime,logical:plan.steps,css:plan.css,ids,request:reply.request,reply:reply.reply,selected:after.snapshot.hud.selected,oldView:plan.view,newView:after.snapshot.view,actualDeliveredFreshness:delivery,actualQueuedAnchorEpoch:time,actualQueuedGesture:actualGuard.gesture,actualNaturalIdleStablePlan:stablePlan};receipt.actualRawTouchEvidence.push(proof);save();return {proof,after};
  }
  throw Error("HOLD all 3 actual guard attempts stale or blocked native no-op; no accepted box");
 }
 async function pinchPan(logicalSteps){
  assert(Array.isArray(logicalSteps)&&logicalSteps.length>=4&&logicalSteps.every(x=>x.length===2));
  const cap=await capture("actual-pinch-pre");const s=cap.after.snapshot;assert(s.input_allowed&&s.hud.lifecycle_state==="battle"&&!s.hud.pending);
  const css=await cssPoints(logicalSteps.flat(),s.session);const pairs=logicalSteps.map((_,i)=>css.slice(i*2,i*2+2));assert(Date.now()-cap.shot.capturedAtMs<=10000);
  const beforeCount=await requestCount(),tapTime=Date.now();await dispatch("touchStart",pairs[0]);for(const pair of pairs.slice(1))await dispatch("touchMove",pair);await dispatch("touchEnd",[]);
  const actual=await replyAfter({type:"pinch-pan",session:s.session},beforeCount),after=await expect();assert(after.snapshot.view.orthographic_size!==s.view.orthographic_size||JSON.stringify(after.snapshot.view.focus)!==JSON.stringify(s.view.focus));
  assert.deepEqual(after.snapshot.hud.selected,s.hud.selected);
  const routed=await page.evaluate(({hostName,beforeCount})=>{const q=window[hostName],requests=q.requests.slice(beforeCount);return {requests,replies:requests.map(r=>q.replies.find(p=>p.request_id===r.request_id))};},{hostName,beforeCount});
  assert(routed.requests.length>0&&routed.requests.every(x=>x.type==="pinch-pan")&&routed.replies.every(p=>p?.accepted&&p.session===s.session));
  let size=s.view.orthographic_size;for(const x of routed.requests)size=Math.min(145,Math.max(12,size*x.zoom));assert(Math.abs(size-after.snapshot.view.orthographic_size)<.0001);
  const proof={kind:"actual-two-finger-pinch-pan",preScreenshot:cap.shot,tapTimeMs:tapTime,logical:logicalSteps,css:pairs,request:actual.request,reply:actual.reply,routed,oldView:s.view,newView:after.snapshot.view,selected:after.snapshot.hud.selected};receipt.actualRawTouchEvidence.push(proof);save();return {proof,after};
 }
 async function dispose(){if(session){await session.detach();session=null;}if(captureSession){await captureSession.detach();captureSession=null;}}
 return {capture,tapButton,boxSelect,pinchPan,expect,dispose};
}
module.exports={makeLiveRawProof};
