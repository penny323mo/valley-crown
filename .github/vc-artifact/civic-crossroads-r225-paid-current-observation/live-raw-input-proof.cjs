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
 const expect=async()=>{
 await page.waitForFunction(({hostName,backend})=>{const q=window[hostName],s=q?.client?.snapshot,g=q?.game,e=g?.evidence;return s?.active&&g&&!g.nativeFallback&&e?.actual_backend===backend&&e?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e?.missing?.length===0&&e?.session===s.session&&e?.sequence===s.sequence;},{hostName,backend},{timeout:30000});
 return page.evaluate(({hostName,backend})=>{
  const q=window[hostName],s=q?.client?.snapshot,g=q?.game;if(!s?.active||!g||!g.host||!g.canvas)throw Error("No actual live integrated authority");
  const r=g.canvas.getBoundingClientRect(),u=g.host.getBoundingClientRect(),cs=getComputedStyle(g.canvas),e=g.evidence??{};
  if(g.nativeFallback||e.actual_backend!==backend||e.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.missing?.length!==0||e.session!==s.session||e.sequence!==s.sequence||cs.visibility!=="visible"||cs.display==="none"||g.host.hidden||r.width<=0||r.height<=0)throw Error("Actual new renderer not ready; no input");
  const qSnapshot=JSON.stringify(s,(k,v)=>{if(["current","explored","known"].includes(k)&&ArrayBuffer.isView(v))return undefined;return ArrayBuffer.isView(v)?Array.from(v):v;});
  return {snapshot:JSON.parse(qSnapshot),render:JSON.parse(JSON.stringify(e)),viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[r.x,r.y,r.width,r.height],host:[u.x,u.y,u.width,u.height],actualBackend:backend};
 },{hostName,backend});};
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
 const capture=async(label)=>{
  let before=await expect(),began=Date.now(),original;
  receipt.actualRawCaptureAttempts??=[];
  if(captureBackend==="playwright"){
   try{original=await page.screenshot({scale:"css",animations:"allow",timeout:45000});}
   catch(e){if(!/TimeoutError|Timeout .* exceeded/.test(String(e)))throw e;receipt.actualRawCaptureAttempts.push({label,backend:"Playwright.page.screenshot",beganAtMs:began,endedAtMs:Date.now(),actualError:String(e),switchTo:"direct-CDP-full-compositor"});save();captureBackend="direct-CDP";before=await expect();began=Date.now();}
  }
  if(captureBackend==="direct-CDP")original=await directCapture();
  const time=Date.now(),after=await expect();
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
  assert(["command","lifecycle"].includes(domain));
  // DOM control coordinates are computed from the unique currently rendered
  // button and exact current native token, NOT from an older screenshot.
  // A separate visual checkpoint may exist; no screenshot RPC in this
  // freshness window. Retain every attempted observation, no stale taps.
  let current=null,tapTime=null,beforeCount=null;
  receipt.actualCurrentDomObservations??=[];
  const observationGroup={domain,action,label,attempts:[]};receipt.actualCurrentDomObservations.push(observationGroup);
  for(let i=0;i<3;i++){
   await page.waitForFunction(({hostName,backend})=>{const q=window[hostName],s=q?.client?.snapshot,g=q?.game,d=g?.displayedSnapshot,e=g?.evidence;return s?.active&&!g.nativeFallback&&d?.session===s.session&&d.sequence===s.sequence&&e?.session===s.session&&e.sequence===s.sequence&&e.actual_backend===backend&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e.missing?.length===0;},{hostName,backend},{timeout:30000,polling:100});
   const observed=await page.evaluate(({hostName,domain,action,backend})=>{
    const q=window[hostName],s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,e=g.evidence,rows=domain==="lifecycle"?s.hud.lifecycle_commands:s.hud.commands,attribute=domain==="lifecycle"?"data-actual-lifecycle-action":"data-actual-action";
    if(!s.active||g.nativeFallback||!d||d.session!==s.session||d.sequence!==s.sequence||e?.session!==s.session||e?.sequence!==s.sequence||e?.actual_backend!==backend||e?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e?.missing?.length!==0)return {ready:false,reason:"actual displayed native sequence not current",session:s.session,sequence:s.sequence,shown:d?.sequence,render:e?.sequence,observedAtMs:Date.now()};
    const matches=[...g.host.querySelectorAll("button["+attribute+"]")].filter(b=>b.getAttribute(attribute)===action&&!b.disabled&&b.getClientRects().length&&getComputedStyle(b).visibility==="visible");
    if(matches.length!==1)return {ready:false,reason:"actual unique visible DOM control absent",count:matches.length,observedAtMs:Date.now()};
    const b=matches[0],a=rows.filter(x=>x.action===action&&x.label===b.getAttribute("aria-label"));
    if(a.length!==1)return {ready:false,reason:"actual native label/token ambiguity",count:a.length,observedAtMs:Date.now()};
    const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,hit=document.elementFromPoint(x,y),token=b.getAttribute("data-actual-token");
    return {ready:true,session:s.session,sequence:s.sequence,shownSequence:d.sequence,renderSequence:e.sequence,state:s.hud.lifecycle_state,action,token:a[0].token,domToken:token,label:a[0].label,cssRect:[r.x,r.y,r.width,r.height],nativeRect:a[0].rect,p:[x,y],hit:hit===b||b.contains(hit),viewport:[innerWidth,innerHeight],requestCount:q.requests.length,observedAtMs:Date.now()};
   },{hostName,domain,action,backend});
   const age=Date.now()-observed.observedAtMs;const attempt={...observed,ageAtNodeMs:age};observationGroup.attempts.push(attempt);
   if(!observed.ready||age<0||age>10000){save();if(i<2)await page.waitForTimeout(100);continue;}
   if(!observed.hit||observed.cssRect[2]<43.9||observed.cssRect[3]<43.9||observed.cssRect[0]<0||observed.cssRect[1]<0||observed.cssRect[0]+observed.cssRect[2]>observed.viewport[0]+.1||observed.cssRect[1]+observed.cssRect[3]>observed.viewport[1]+.1||observed.domToken!==null&&observed.domToken!==observed.token){save();throw Error("Actual current native DOM control geometry/token/hit rejected");}
   current=observed;beforeCount=observed.requestCount;tapTime=Date.now();if(tapTime-observed.observedAtMs>10000){current=null;save();continue;}
   await page.touchscreen.tap(...current.p);observationGroup.usedAttempt=i+1;observationGroup.tapTimeMs=tapTime;break;
  }
  if(!current){save();throw Error("HOLD no fresh actual current DOM control observation; no tap");}
  const actual=await replyAfter({type:domain,action,token:current.token,session:current.session,allowInactiveAfter},beforeCount);let after;
  if(allowInactiveAfter){await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===false&&window[h]?.game?.nativeFallback===true,hostName,{timeout:30000});after={snapshot:await page.evaluate(h=>window[h].client.snapshot,hostName)};assert.equal(after.snapshot.active,false);}
  else{await page.waitForFunction(h=>window[h]?.client?.snapshot?.active===true,hostName,{timeout:30000});after=await expect();}
  const proof={kind:"actual-dom-touch",label,domain,current,inputAuthority:"actual-current-visible-DOM-and-native-token",currentObservationAtMs:current.observedAtMs,preScreenshot:null,visualCheckpointNotInputAnchor:receipt.actualRawScreenEvidence.at(-1)?.file??null,tapTimeMs:tapTime,request:actual.request,reply:actual.reply,afterSequence:after.snapshot.sequence,afterLifecycle:after.snapshot.active===false?"inactive":after.snapshot.hud.lifecycle_state};
  receipt.actualRawTouchEvidence.push(proof);save();return {proof,before:null,after};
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
  assert(ids.length>=2);const cap=await capture("actual-box-pre");const s=cap.after.snapshot;assert(s.input_allowed&&s.hud.lifecycle_state==="battle"&&!s.hud.pending);
  const [a,b]=currentActorRect(s,ids),steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b],css=await cssPoints(steps,s.session);assert(Date.now()-cap.shot.capturedAtMs<=10000&&Math.hypot(css[3][0]-css[0][0],css[3][1]-css[0][1])>=9);
  const beforeCount=await requestCount(),tapTime=Date.now();await dispatch("touchStart",[css[0]]);for(const p of css.slice(1))await dispatch("touchMove",[p]);await dispatch("touchEnd",[]);
  const actual=await replyAfter({type:"box",session:s.session},beforeCount),after=await expect();assert(ids.every(id=>after.snapshot.hud.selected.includes(id)),"Actual desired units absent from resulting native selection");assert.deepEqual(after.snapshot.view,s.view);
  const proof={kind:"actual-single-finger-box",preScreenshot:cap.shot,tapTimeMs:tapTime,logical:steps,css,ids,request:actual.request,reply:actual.reply,selected:after.snapshot.hud.selected,oldView:s.view,newView:after.snapshot.view};receipt.actualRawTouchEvidence.push(proof);save();return {proof,after};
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
