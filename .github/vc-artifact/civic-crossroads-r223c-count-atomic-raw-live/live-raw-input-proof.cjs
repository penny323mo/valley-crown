"use strict";
// Browser helper for the actual integrated live Three scene only. Reads
// native bridge snapshots but never calls bridge commands/direct game hooks.
// All actions are actual touchscreen / CDP touch input. Caller must pin
// official source, actual Three assets, host name, Chromium and exact backend.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
const provenActualContextCanary=new WeakMap();
function makeLiveRawProof({page,context,hostName,backend,out,receipt,save}){
 assert(["webgpu","webgl2"].includes(backend)&&typeof hostName==="string");
 let serial=0,session=null,timestampCanary=null;
 receipt.actualRawTouchEvidence??=[];receipt.actualRawScreenEvidence??=[];
 const expect=async()=>{
 await page.waitForFunction(({hostName,backend})=>{const q=window[hostName],s=q?.client?.snapshot,g=q?.game,e=g?.evidence;return s?.active&&g&&!g.nativeFallback&&e?.actual_backend===backend&&e?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e?.missing?.length===0&&e?.session===s.session&&e?.sequence===s.sequence;},{hostName,backend},{timeout:30000});
 return page.evaluate(({hostName,backend})=>{
  const q=window[hostName],s=q?.client?.snapshot,g=q?.game;if(!s?.active||!g||!g.host||!g.canvas)throw Error("No actual live integrated authority");
  const r=g.canvas.getBoundingClientRect(),u=g.host.getBoundingClientRect(),cs=getComputedStyle(g.canvas),e=g.evidence??{};
  if(g.nativeFallback||e.actual_backend!==backend||e.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.missing?.length!==0||e.session!==s.session||e.sequence!==s.sequence||cs.visibility!=="visible"||cs.display==="none"||g.host.hidden||r.width<=0||r.height<=0)throw Error("Actual new renderer not ready; no input");
  const qSnapshot=JSON.stringify(s,(k,v)=>{if(["current","explored","known"].includes(k)&&ArrayBuffer.isView(v))return undefined;return ArrayBuffer.isView(v)?Array.from(v):v;});
  return {snapshot:JSON.parse(qSnapshot),render:JSON.parse(JSON.stringify(e)),viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[r.x,r.y,r.width,r.height],host:[u.x,u.y,u.width,u.height],actualBackend:backend};
 },{hostName,backend});};
 const capture=async(label)=>{
  const before=await expect(),began=Date.now();let raw=await page.screenshot({scale:"css",animations:"allow",timeout:45000}),time=Date.now(),after=await expect();
  const im=PNG.sync.read(raw);assert.deepEqual([im.width,im.height],after.viewport);assert.deepEqual(before.viewport,after.viewport);assert.deepEqual(before.canvas,after.canvas);assert.equal(before.dpr,after.dpr);assert.equal(before.snapshot.session,after.snapshot.session);
  assert.equal(before.actualBackend,backend);assert.equal(after.actualBackend,backend);assert(after.snapshot.sequence>=before.snapshot.sequence);
  const f=String(++serial).padStart(3,"0")+"-"+label+".png";fs.writeFileSync(path.join(out,f),raw,{flag:"wx"});
  const shot={file:f,sha256:H(raw),bytes:raw.length,width:im.width,height:im.height,beganAtMs:began,capturedAtMs:time,actualBackend:backend,geometry:{viewport:after.viewport,dpr:after.dpr,canvas:after.canvas,host:after.host},beforeSequence:before.snapshot.sequence,afterSequence:after.snapshot.sequence,session:after.snapshot.session,tick:after.snapshot.tick,actualOriginalPng:true};
  receipt.actualRawScreenEvidence.push(shot);receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({screen:shot.file,before:before.snapshot,after:after.snapshot,render:after.render});save();return {shot,before,after};
 };
 const replyAfter=async(row,beforeCount)=>{
  const r=await page.waitForFunction(({hostName,row,beforeCount})=>{const q=window[hostName],rs=q.requests.slice(beforeCount);const got=rs.filter(x=>x.type===row.type&&(row.action===undefined||x.action===row.action)&&(row.token===undefined||x.token===row.token));return got.find(x=>q.replies.some(p=>p.request_id===x.request_id&&p.accepted&&(p.session===row.session||row.allowInactiveAfter===true&&p.session===0)))||false;},{hostName,row,beforeCount},{timeout:30000});
  const req=await r.jsonValue(),p=await page.evaluate(({hostName,id})=>window[hostName].replies.find(x=>x.request_id===id),{hostName,id:req.request_id});
  assert(p?.accepted&&(p.session===row.session||row.allowInactiveAfter===true&&p.session===0));return {request:req,reply:p};
 };
 const requestCount=()=>page.evaluate(h=>window[h].requests.length,hostName);
 async function actualTimestampCanary(){
  if(timestampCanary)return timestampCanary;
  if(provenActualContextCanary.has(context)){timestampCanary=provenActualContextCanary.get(context);receipt.actualRawTimestampCanary=timestampCanary;save();return timestampCanary;}
  const probe=await context.newPage();let cdp;
  try{
   await probe.setContent('<!doctype html><meta name="viewport" content="width=device-width"><button id="probe" style="position:fixed;left:8px;top:8px;width:80px;height:80px">scope</button><script>window.state={trace:[],anchor:null,clicks:0,down:false,up:false,blocked:false};const b=document.getElementById("probe");for(const type of ["pointerdown","pointerup","click"])document.addEventListener(type,e=>{const g=window.state,now=Date.now(),age=now-g.anchor,ok=!g.blocked&&e.isTrusted&&e.target===b&&Number.isFinite(g.anchor)&&age>=-50&&age<=10000&&(e.type==="pointerdown"?!g.down:e.type==="pointerup"?g.down&&!g.up:g.down&&g.up);g.trace.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType??null,anchor:g.anchor,actualDelivered:now,age,ok});if(!ok){g.blocked=true;e.preventDefault();e.stopImmediatePropagation();return;}if(e.type==="pointerdown")g.down=true;if(e.type==="pointerup")g.up=true;},true);b.addEventListener("click",()=>window.state.clicks++);</script>');
   cdp=await context.newCDPSession(probe);const cases=[];
   for(const [offset,want]of [[2300,1],[11000,0],[null,0]]){
    await probe.evaluate(()=>window.state={trace:[],anchor:null,clicks:0,down:false,up:false,blocked:false});
    const anchor=offset===null?null:Date.now()-offset;
    const set=offset===null?Promise.resolve(null):cdp.send("Runtime.evaluate",{expression:"window.state.anchor="+JSON.stringify(anchor),returnByValue:true});
    const down=cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:40,y:40,id:1,radiusX:1,radiusY:1,force:1}]});
    await Promise.all([set,down]);await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});
    const state=await probe.evaluate(()=>window.state);cases.push({anchor,want,state});receipt.actualRawTimestampCanary={cases,notGameInput:true};save();
    assert(state.trace[0]?.trusted&&state.trace[0]?.pointerType==="touch"&&state.trace[0]?.anchor===anchor&&state.clicks===want,"Actual explicit anchor ordering unavailable; HOLD no game input");
    assert(want?state.trace.every(e=>e.ok)&&state.trace.some(e=>e.type==="click"):state.blocked&&!state.trace[0].ok);
   }
   timestampCanary={cases,actualExplicitAnchorOrder:true,notGameInput:true};provenActualContextCanary.set(context,timestampCanary);receipt.actualRawTimestampCanary=timestampCanary;save();return timestampCanary;
  }finally{if(cdp)await cdp.detach();await probe.close();}
 }
 async function tapButton(domain,action,label=domain+"-"+action,allowInactiveAfter=false){
  assert(!allowInactiveAfter||domain==="lifecycle"&&["confirm_title","return_finished_title"].includes(action));
  assert(["command","lifecycle"].includes(domain));
  // Prior actual slow software host spent 13-20s in post-screenshot DOM
  // evaluate/expect. Plan and install a fail-closed trusted pointer guard
  // BEFORE capture. No native or bridge action invoked by the guard.
  await actualTimestampCanary();
  const before=await expect();
  const guardKey="__vcAtomicRawGuard"+(++serial),file=String(serial).padStart(3,"0")+"-"+label+"-atomic-pre-touch.png";
  const planned=await page.evaluate(({hostName,domain,action,guardKey})=>{
   const q=window[hostName],s=q.client.snapshot,rows=domain==="lifecycle"?s.hud.lifecycle_commands:s.hud.commands;
   const attribute=domain==="lifecycle"?"data-actual-lifecycle-action":"data-actual-action";
   const find=()=>{const els=[...q.game.host.querySelectorAll("button["+attribute+"]")].filter(b=>b.getAttribute(attribute)===action&&!b.disabled&&b.getClientRects().length&&getComputedStyle(b).visibility==="visible");if(els.length!==1)return null;return els[0];};
   const b=find();if(!b)throw Error("No unique actual current visible control "+action);
   const actualRow=rows.filter(x=>x.action===action&&x.label===b.getAttribute("aria-label"));if(actualRow.length!==1)throw Error("Actual button token ambiguity");
   const r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2],rect=[r.x,r.y,r.width,r.height];
   if(rect[2]<43.9||rect[3]<43.9||!(b===document.elementFromPoint(...p)||b.contains(document.elementFromPoint(...p))))throw Error("Actual target min44 or pointer intercepted");
   if(!s.active||q.game.nativeFallback||q.game.evidence?.session!==s.session||q.game.evidence?.sequence!==s.sequence||q.game.evidence?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||q.game.evidence?.missing?.length)throw Error("Actual current visible renderer/authority not synchronized");
   const planned={session:s.session,sequence:s.sequence,state:s.hud.lifecycle_state,domain,action,token:actualRow[0].token,label:actualRow[0].label,cssRect:rect,nativeRect:actualRow[0].rect,p,requestCount:q.requests.length};
   const guard={planned,trace:[],blocked:false,down:false,up:false,click:false,captureAnchorMs:null,preTouch:null,handlers:[]};
   const stop=e=>{guard.blocked=true;e.preventDefault();e.stopImmediatePropagation();};
   const snapshotCopy=x=>JSON.parse(JSON.stringify(x,(k,v)=>["current","explored","known"].includes(k)&&ArrayBuffer.isView(v)?undefined:ArrayBuffer.isView(v)?Array.from(v):v));
   const handle=e=>{
    if(!["pointerdown","pointerup","click"].includes(e.type))return;
    const now=Date.now(),ts=performance.timeOrigin+e.timeStamp,live=q.client.snapshot,el=find(),rr=el?.getBoundingClientRect(),sameRect=rr&&[rr.x,rr.y,rr.width,rr.height].every((v,i)=>Math.abs(v-planned.cssRect[i])<.1);
    const rr0=(domain==="lifecycle"?live?.hud?.lifecycle_commands:live?.hud?.commands)??[],row=rr0.find(x=>x.token===planned.token&&x.action===action&&x.label===planned.label);
    const correctEl=!!el&&el===b&&(e.target===el||el.contains(e.target))&&(el===document.elementFromPoint(...planned.p)||el.contains(document.elementFromPoint(...planned.p)));
    const matched=live?.active&&live.session===planned.session&&live.hud.lifecycle_state===planned.state&&row&&sameRect&&correctEl&&rr.width>=43.9&&rr.height>=43.9&&q.game.evidence?.session===live.session&&q.game.evidence?.sequence===live.sequence&&q.game.evidence?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&q.game.evidence?.missing?.length===0&&!q.game.nativeFallback;
    const anchor=guard.captureAnchorMs,age=now-anchor,actualPoint=Math.hypot(e.clientX-planned.p[0],e.clientY-planned.p[1])<3;
    const trusted=!!e.isTrusted&&(e.type==="click"||e.pointerType==="touch");
    const anchored=Number.isFinite(anchor);
    const ok=!guard.blocked&&trusted&&matched&&actualPoint&&anchored&&Number.isFinite(age)&&age>=-50&&age<=10000&&(e.type==="pointerdown"?!guard.down:e.type==="pointerup"?guard.down&&!guard.up:guard.down&&guard.up&&!guard.click);
    guard.trace.push({event:e.type,actualTrusted:trusted,isTrusted:e.isTrusted,pointerType:e.pointerType??null,actualCss:[e.clientX,e.clientY],eventEpochMs:ts,deliveredAtMs:now,captureAnchorMs:anchor,captureAgeMs:age,currentSession:live?.session,currentSequence:live?.sequence,currentState:live?.hud?.lifecycle_state,actualToken:row?.token??null,actualCssRect:rr&&[rr.x,rr.y,rr.width,rr.height],allowed:!!ok});
    if(!ok){stop(e);return;}
    if(e.type==="pointerdown"){guard.down=true;}
    if(e.type==="pointerup")guard.up=true;
    if(e.type==="click"){guard.click=true;guard.preTouch={snapshot:snapshotCopy(live),render:snapshotCopy(q.game.evidence)};}
   };
   for(const name of ["pointerdown","pointerup","click"]){document.addEventListener(name,handle,true);guard.handlers.push([name,handle]);}
   window[guardKey]=guard;return planned;
  },{hostName,domain,action,guardKey});
  assert(planned.session===before.snapshot.session&&planned.cssRect[2]>=43.9&&planned.cssRect[3]>=43.9);
  let shot,guardResult,tapTimeMs,raw,actual;
  try{
   session??=await context.newCDPSession(page);
   const beganAtMs=Date.now();raw=await page.screenshot({scale:"css",animations:"allow",timeout:45000});const capturedAtMs=Date.now();
   const im=PNG.sync.read(raw);assert.deepEqual([im.width,im.height],before.viewport);
   fs.writeFileSync(path.join(out,file),raw,{flag:"wx"});
   shot={file,sha256:H(raw),bytes:raw.length,width:im.width,height:im.height,beganAtMs,capturedAtMs,actualBackend:backend,geometry:{viewport:before.viewport,dpr:before.dpr,canvas:before.canvas,host:before.host},beforeSequence:before.snapshot.sequence,afterSequence:null,session:before.snapshot.session,tick:before.snapshot.tick,actualOriginalPng:true,atomicGuard:true};receipt.actualRawScreenEvidence.push(shot);save();
   // NO browser DOM/state roundtrip between this raw screenshot and dispatch.
   // A queued QA-only CDP evaluate stores actual screenshot-return wall time;
   // raw trusted event dispatch follows immediately without an awaited roundtrip.
   // Actual event delivery and Node dispatch are recorded separately.
   // Isolated actual canary proves explicit anchor ordering before game touch; guard
   // rejects stale delivery, wrong session/target/geometry/visible renderer.
   const points=[{x:planned.p[0],y:planned.p[1],id:1,radiusX:1,radiusY:1,force:1}];
   tapTimeMs=Date.now();assert(tapTimeMs-capturedAtMs<=10000,"Atomic screenshot stale before dispatch; no tap");
   const install=session.send("Runtime.evaluate",{expression:"window["+JSON.stringify(guardKey)+"].captureAnchorMs="+JSON.stringify(capturedAtMs),returnByValue:true});
   const down=session.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:points});await Promise.all([install,down]);
   const upTime=Date.now();
   if(upTime-capturedAtMs>10000){await session.send("Input.dispatchTouchEvent",{type:"touchCancel",touchPoints:[]});throw Error("Atomic screenshot stale before up; actual gesture cancelled");}
   await session.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});
   guardResult=await page.evaluate(k=>{const g=window[k];return {planned:g.planned,trace:g.trace,blocked:g.blocked,down:g.down,up:g.up,click:g.click,captureAnchorMs:g.captureAnchorMs,preTouch:g.preTouch};},guardKey);
   shot.afterSequence=guardResult.preTouch?.snapshot?.sequence??null;shot.tick=guardResult.preTouch?.snapshot?.tick??before.snapshot.tick;
   receipt.actualRawControlReadiness??=[];receipt.actualRawControlReadiness.push({domain,action,screen:file,actualAtomicGuard:guardResult,tapTimeMs,ageMs:tapTimeMs-capturedAtMs});save();
   assert(!guardResult.blocked&&guardResult.down&&guardResult.up&&guardResult.click&&guardResult.preTouch,"Actual atomic guard denied stale/wrong touch; HOLD");
   assert(guardResult.captureAnchorMs===capturedAtMs&&guardResult.trace.every(e=>e.allowed&&e.deliveredAtMs-capturedAtMs<=10000&&e.deliveredAtMs>=capturedAtMs-50),"Actual capture anchor/delivery exceeded strict screenshot freshness");
   receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({screen:file,before:before.snapshot,after:guardResult.preTouch.snapshot,render:guardResult.preTouch.render,actualGuardedPreClick:true});save();
   actual=await replyAfter({type:domain,action,token:planned.token,session:planned.session,allowInactiveAfter},planned.requestCount);
  }finally{
   // Never invoke a game action for failed/stale attempts. Remove this QA-only guard.
   try{await page.evaluate(k=>{const g=window[k];if(g){for(const [n,f]of g.handlers)document.removeEventListener(n,f,true);delete window[k];}},guardKey);}catch{}
  }
  let after;
  if(allowInactiveAfter){await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===false&&window[h]?.game?.nativeFallback===true,hostName,{timeout:30000});after={snapshot:await page.evaluate(h=>window[h].client.snapshot,hostName)};assert.equal(after.snapshot.active,false);}
  else{await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===true,hostName,{timeout:30000});after=await expect();}
  const proof={kind:"actual-dom-touch",label,domain,current:planned,preScreenshot:shot,tapTimeMs,request:actual.request,reply:actual.reply,afterSequence:after.snapshot.sequence,afterLifecycle:after.snapshot.active===false?"inactive":after.snapshot.hud.lifecycle_state,actualAtomicGuard:guardResult};
  receipt.actualRawTouchEvidence.push(proof);save();return {proof,before:{snapshot:guardResult.preTouch.snapshot,render:guardResult.preTouch.render},after};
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
 async function boxSelect(ids){
  assert(ids.length>=2);await actualTimestampCanary();
  const before=await expect(),s=before.snapshot;assert(s.input_allowed&&s.hud.lifecycle_state==="battle"&&!s.hud.pending);
  const [a,b]=currentActorRect(s,ids),steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b],guardKey="__vcAtomicBoxGuard"+(++serial),file=String(serial).padStart(3,"0")+"-actual-box-atomic-pre-touch.png";
  const planned=await page.evaluate(({hostName,ids,steps,view,sid,guardKey})=>{
   const q=window[hostName],g=q.game,c=g.canvas,live=q.client.snapshot,r=c.getBoundingClientRect(),[vx,vy,vw,vh]=live.view.logical_rect,rect=[r.left,r.top,r.width,r.height];
   const sameView=v=>JSON.stringify(v)===JSON.stringify(view);
   const blocked=(s,p)=>[...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(x=>p[0]>=x[0]&&p[0]<x[0]+x[2]&&p[1]>=x[1]&&p[1]<x[1]+x[3]);
   const css=steps.map(p=>[r.left+(p[0]-vx)*r.width/vw,r.top+(p[1]-vy)*r.height/vh]);
   const actualProjection=(s,a)=>{const v=s.view,d=[a.world[0]-v.position[0],a.world[1]+.45-v.position[1],a.world[2]-v.position[2]],dot=x=>x.reduce((n,z,i)=>n+z*d[i],0),[x,y,w,h]=v.logical_rect,H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*h/w,W=H*w/h;return [x+w*(.5+dot(v.basis[0])/W),y+h*(.5-dot(v.basis[1])/H)]};
   const groupInside=s=>ids.every(id=>{const a=s.actors.find(a=>a.id===id&&a.seat===s.seat);if(!a||!g.evidence.actors.some(z=>z.id===id))return false;const p=actualProjection(s,a);return p[0]>=steps[0][0]&&p[0]<=steps[3][0]&&p[1]>=steps[0][1]&&p[1]<=steps[3][1]});
   const ready=s=>s?.active&&s.session===sid&&s.input_allowed&&s.hud.lifecycle_state==="battle"&&!s.hud.pending&&sameView(s.view)&&!g.nativeFallback&&g.evidence?.session===sid&&g.evidence?.sequence===s.sequence&&g.evidence?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&g.evidence?.missing?.length===0&&groupInside(s);
   if(!ready(live)||steps.some(p=>blocked(live,p))||css.some(p=>document.elementFromPoint(...p)!==c)||Math.hypot(css[3][0]-css[0][0],css[3][1]-css[0][1])<9)throw Error("Actual box contemporaneous actor/camera/exclusions not ready");
   const guard={captureAnchorMs:null,trace:[],handlers:[],blocked:false,down:false,up:false,moves:0,lastStep:0,preTouch:null};
   const copy=x=>JSON.parse(JSON.stringify(x,(k,v)=>["current","explored","known"].includes(k)&&ArrayBuffer.isView(v)?undefined:ArrayBuffer.isView(v)?Array.from(v):v));
   const stop=e=>{guard.blocked=true;e.preventDefault();e.stopImmediatePropagation();};
   const handle=e=>{
    const now=Date.now(),s=q.client.snapshot,r=c.getBoundingClientRect(),matchingRect=[r.left,r.top,r.width,r.height].every((x,i)=>Math.abs(x-rect[i])<.1),j=e.type==="pointerdown"?0:e.type==="pointerup"?3:css.findIndex((p,i)=>i>guard.lastStep&&Math.hypot(e.clientX-p[0],e.clientY-p[1])<3),expected=css[j];
    const actualCss=[e.clientX,e.clientY],logical=[vx+(e.clientX-r.left)*vw/r.width,vy+(e.clientY-r.top)*vh/r.height],age=now-guard.captureAnchorMs,validTarget=e.target===c&&document.elementFromPoint(...actualCss)===c&&!blocked(s,logical);
    const ok=!guard.blocked&&e.isTrusted&&e.pointerType==="touch"&&Number.isFinite(guard.captureAnchorMs)&&age>=-50&&age<=10000&&matchingRect&&ready(s)&&validTarget&&expected&&Math.hypot(actualCss[0]-expected[0],actualCss[1]-expected[1])<3&&(e.type==="pointerdown"?!guard.down:e.type==="pointermove"?guard.down&&!guard.up&&j>guard.lastStep&&j<4:guard.down&&!guard.up&&guard.moves>=1);
    guard.trace.push({type:e.type,actualTrusted:e.isTrusted,pointerType:e.pointerType,actualCss,logical,actualDelivered:now,anchor:guard.captureAnchorMs,age,actualSession:s?.session,actualSequence:s?.sequence,actualActorGroupInside:s?.active?groupInside(s):false,allowed:!!ok});
    if(!ok){stop(e);return;}
    if(e.type==="pointerdown")guard.down=true;
    if(e.type==="pointermove"){guard.moves++;guard.lastStep=j;}
    if(e.type==="pointerup"){guard.up=true;guard.preTouch={snapshot:copy(s),render:copy(g.evidence)};}
   };
   for(const n of ["pointerdown","pointermove","pointerup"]){document.addEventListener(n,handle,true);guard.handlers.push([n,handle]);}
   window[guardKey]=guard;return {css,requestCount:q.requests.length,session:sid,sequence:live.sequence};
  },{hostName,ids,steps,view:s.view,sid:s.session,guardKey});
  let shot,actual,guardResult,tapTime;
  try{
   session??=await context.newCDPSession(page);
   const beganAtMs=Date.now(),raw=await page.screenshot({scale:"css",animations:"allow",timeout:45000}),capturedAtMs=Date.now(),im=PNG.sync.read(raw);assert.deepEqual([im.width,im.height],before.viewport);
   fs.writeFileSync(path.join(out,file),raw,{flag:"wx"});
   shot={file,sha256:H(raw),bytes:raw.length,width:im.width,height:im.height,beganAtMs,capturedAtMs,actualBackend:backend,geometry:{viewport:before.viewport,dpr:before.dpr,canvas:before.canvas,host:before.host},beforeSequence:s.sequence,afterSequence:null,session:s.session,tick:s.tick,actualOriginalPng:true,atomicGuard:true};receipt.actualRawScreenEvidence.push(shot);save();
   tapTime=Date.now();assert(tapTime-capturedAtMs<=10000);
   const pts=p=>[{x:p[0],y:p[1],id:1,radiusX:1,radiusY:1,force:1}];
   const set=session.send("Runtime.evaluate",{expression:"window["+JSON.stringify(guardKey)+"].captureAnchorMs="+JSON.stringify(capturedAtMs),returnByValue:true});
   const start=session.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:pts(planned.css[0])});await Promise.all([set,start]);
   for(const p of planned.css.slice(1)){if(Date.now()-capturedAtMs>10000){await session.send("Input.dispatchTouchEvent",{type:"touchCancel",touchPoints:[]});throw Error("Actual raw box stale during drag; native gesture cancelled");}await session.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:pts(p)});}
   if(Date.now()-capturedAtMs>10000){await session.send("Input.dispatchTouchEvent",{type:"touchCancel",touchPoints:[]});throw Error("Actual raw box stale before release; native gesture cancelled");}
   await session.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});
   guardResult=await page.evaluate(k=>{const g=window[k];return {trace:g.trace,blocked:g.blocked,down:g.down,up:g.up,moves:g.moves,preTouch:g.preTouch,captureAnchorMs:g.captureAnchorMs};},guardKey);
   shot.afterSequence=guardResult.preTouch?.snapshot?.sequence??null;shot.tick=guardResult.preTouch?.snapshot?.tick??s.tick;
   receipt.actualRawControlReadiness??=[];receipt.actualRawControlReadiness.push({domain:"world-box",screen:file,actualAtomicGuard:guardResult,tapTimeMs:tapTime});save();
   assert(!guardResult.blocked&&guardResult.down&&guardResult.up&&guardResult.moves>=1&&guardResult.moves<=3&&guardResult.preTouch&&guardResult.captureAnchorMs===capturedAtMs&&guardResult.trace.every(e=>e.allowed&&e.age<=10000&&e.age>=-50));
   receipt.actualSemanticSnapshots??=[];receipt.actualSemanticSnapshots.push({screen:file,before:s,after:guardResult.preTouch.snapshot,render:guardResult.preTouch.render,actualGuardedPreBox:true});save();
   actual=await replyAfter({type:"box",session:s.session},planned.requestCount);
  }finally{try{await page.evaluate(k=>{const g=window[k];if(g){for(const [n,f]of g.handlers)document.removeEventListener(n,f,true);delete window[k];}},guardKey);}catch{}}
  const after=await expect();assert(ids.every(id=>after.snapshot.hud.selected.includes(id)),"Actual desired units absent from resulting native selection");assert.deepEqual(after.snapshot.view,s.view);
  const proof={kind:"actual-single-finger-box",preScreenshot:shot,tapTimeMs:tapTime,logical:steps,css:planned.css,ids,request:actual.request,reply:actual.reply,selected:after.snapshot.hud.selected,oldView:s.view,newView:after.snapshot.view,actualAtomicGuard:guardResult};receipt.actualRawTouchEvidence.push(proof);save();return {proof,after};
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
 async function dispose(){if(session){await session.detach();session=null;}}
 return {capture,tapButton,boxSelect,pinchPan,expect,dispose};
}
module.exports={makeLiveRawProof};
