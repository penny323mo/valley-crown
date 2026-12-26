"use strict";
// Exact actual browser native-title raw touch navigation for the hybrid new
// renderer's authority entry only. No product publication, no bridge writes.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
const catalogRaw=fs.readFileSync(path.join(__dirname,"actual-native-title-anchor-catalog.json"));
assert.equal(H(catalogRaw),"4c6dcaf1a65af7d820ae37c8c7ef3534c1674c7ea5697efff45dea63b1809b75");
const catalog=JSON.parse(catalogRaw);
const EXPECT={2:{radius:98,width:197},4:{radius:128,width:257},6:{radius:168,width:337}};
function makeActualNativeRoute({page,context,out,receipt,save,viewport,hostName}){
 assert(["844x390","568x320"].includes(viewport));const [W,HT]=viewport.split("x").map(Number),geometry={viewport:[W,HT],dpr:3,canvas:[W*3,HT*3],rect:[0,0,W,HT],visible:"visible"};
 const anchors=new Map(catalog.anchors[viewport].map(a=>[a.id,a]));let cdp=null,serial=0;
 receipt.actualOriginalTitleRaw??=[];receipt.actualNativeTitleScreens??=[];receipt.actualTitleCaptureAttempts??=[];
 const getGeometry=()=>page.evaluate(()=>{const q=document.querySelector("canvas#canvas"),r=q?.getBoundingClientRect(),s=q?getComputedStyle(q):null;return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:s?.visibility};});
 function match(im,a){return a.crops.map(c=>{const b=Buffer.from(c.pngBase64,"base64");assert.equal(H(b),c.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;assert.deepEqual([ref.width,ref.height],[r-l,bt-t]);let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0;const i=(y*im.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(im.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return {rect:c.rect,meanAbs:sum/(n*3),fractionOver22:big/n,pass:sum/(n*3)<=6&&big/n<=.08};});}
 async function cap(label){
  // Genuine native Web canvas initializes asynchronously from the HTML default
  // backing size. Wait for the exact already-pinned geometry before capture;
  // the original actual reference crop and every tap safety gate stay unchanged.
  const start=await getGeometry(),beganAtMs=Date.now();
  await page.waitForFunction(g=>{const q=document.querySelector("canvas#canvas"),r=q?.getBoundingClientRect(),s=q?getComputedStyle(q):null;return innerWidth===g.viewport[0]&&innerHeight===g.viewport[1]&&devicePixelRatio===g.dpr&&q?.width===g.canvas[0]&&q?.height===g.canvas[1]&&r?.x===g.rect[0]&&r?.y===g.rect[1]&&r?.width===g.rect[2]&&r?.height===g.rect[3]&&s?.visibility===g.visible;},geometry,{timeout:90000,polling:100});
  const before=await getGeometry();assert.deepEqual(before,geometry);
  receipt.actualNativeGeometryReadiness??=[];receipt.actualNativeGeometryReadiness.push({label,start,before,beganAtMs,readyAtMs:Date.now()});save();
  let bytes,raw,backend="Playwright-actual-css",attempt={label,beganAtMs:Date.now(),geometryBefore:before};receipt.actualTitleCaptureAttempts.push(attempt);save();
  try{bytes=await page.screenshot({scale:"css",animations:"allow",timeout:45000});raw=bytes;}
  catch(e){
   assert(e.name==="TimeoutError"&&String(e).includes("page.screenshot"),"Non-timeout capture failure must HOLD");
   Object.assign(attempt,{timeout:String(e),endedAtMs:Date.now()});save();
   cdp??=await context.newCDPSession(page);assert.deepEqual(await getGeometry(),geometry);
   const params={format:"png",fromSurface:true,captureBeyondViewport:false,optimizeForSpeed:true};let timer;
   const response=await Promise.race([cdp.send("Page.captureScreenshot",params),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error("actual direct CDP bounded timeout")),90000))]).finally(()=>clearTimeout(timer));
   raw=Buffer.from(response.data,"base64");const im=PNG.sync.read(raw);
   if(im.width===W&&im.height===HT){bytes=raw;backend="CDP-actual-css-identity";}
   else{assert.deepEqual([im.width,im.height],[W*3,HT*3],"HOLD actual capture backing differs");const p=new PNG({width:W,height:HT});for(let y=0;y<HT;y++)for(let x=0;x<W;x++)for(let k=0;k<4;k++){let sum=0;for(let v=0;v<3;v++)for(let u=0;u<3;u++)sum+=im.data[((y*3+v)*im.width+x*3+u)*4+k];p.data[(y*W+x)*4+k]=Math.floor((sum+4)/9);}bytes=PNG.sync.write(p);backend="CDP-actual-backing-box3x3";}
  }
  const capturedAtMs=Date.now(),after=await getGeometry();assert.deepEqual(after,geometry);
  const im=PNG.sync.read(bytes);assert.deepEqual([im.width,im.height],[W,HT]);const name=String(++serial).padStart(3,"0")+"-"+label+".png";fs.writeFileSync(path.join(out,name),bytes,{flag:"wx"});let rawFile=null;
  if(backend==="CDP-actual-backing-box3x3"){rawFile=name.replace(/\.png$/,"-backing.png");fs.writeFileSync(path.join(out,rawFile),raw,{flag:"wx"});}
  const shot={file:name,sha256:H(bytes),rawSha256:H(raw),rawFile,bytes:bytes.length,backend,geometryBefore:before,geometryAfter:after,capturedAtMs,actualOriginalPng:true,measurements:[]};
  receipt.actualNativeTitleScreens.push(shot);Object.assign(attempt,{completed:true,endedAtMs:Date.now(),file:name,backend});save();return {shot,im};
 }
 async function raw(id){
  const a=anchors.get(id);
  if(!a){const c=await cap("HOLD-unreviewed-"+id);receipt.actualTitleDiscoveryHold={id,actualScreenshot:c.shot.file,sha256:c.shot.sha256,reason:"No proven current same-viewport anchor; no raw touch executed"};save();throw Error("HOLD actual original native title anchor "+id);}
  assert.equal(a.kind,"web");const deadline=Date.now()+300000;
  for(let retry=0;Date.now()<deadline&&retry<8;retry++){
   const c=await cap(id+"-pre-"+(retry+1)),m=match(c.im,a);c.shot.measurements=m;save();
   if(!m.every(x=>x.pass)){await page.waitForTimeout(500);continue;}
   const [l,t,r,b]=a.buttonRect,[x,y]=a.point;
   assert(r-l>=44&&b-t>=44&&0<=l&&r<=W&&0<=t&&b<=HT&&x>=l&&x<r&&y>=t&&y<b);
   const actualHit=await page.evaluate(({x,y})=>document.elementFromPoint(x,y)?.id==="canvas",{x,y});
   if(!actualHit)throw Error("HOLD actual original native canvas touch intercepted");
   const tappedAtMs=Date.now();if(tappedAtMs-c.shot.capturedAtMs>10000){c.shot.staleNeverTapped=true;save();continue;}
   assert(tappedAtMs>=c.shot.capturedAtMs);
   await page.touchscreen.tap(x,y);
   receipt.actualOriginalTitleRaw.push({id,point:a.point,rect:a.buttonRect,sourceReferenceSha256:a.sourceSha256,screen:c.shot.file,screenSha256:c.shot.sha256,capturedAtMs:c.shot.capturedAtMs,tappedAtMs,touchReturnedAtMs:Date.now(),actualCssViewport:[W,HT]});save();return;
  }
  receipt.actualTitleDiscoveryHold={id,reason:"Strict actual reference crop not matched; no raw touch",actualScreenshot:receipt.actualNativeTitleScreens.at(-1)?.file};save();throw Error("HOLD current original title crop "+id);
 }
 async function enterMap({count,version,mode,typedPriorCount=0}){
  assert([2,4,6].includes(count)&&[2,3].includes(version)&&["new","continue"].includes(mode));
  // Native UI must be genuinely original/inactive, not a silent old renderer fallback while battle active.
  const title=await page.evaluate(h=>({inactive:!window[h]?.client?.snapshot?.active,canvasVisible:getComputedStyle(document.querySelector("canvas#canvas")).visibility==="visible"}),hostName);assert(title.inactive&&title.canvasVisible);
  for(const id of ["primary","civic","crossroads"])await raw(id);
  if(mode==="new"){
    await raw("new"+count);
    const variant=version===3?"variantTimber":"variantStandard";
    await raw(viewport==="568x320"&&count===4&&version===3?variant:variant+count);
  }else{
    // Only a genuine exact three-slot prior profile corresponds to these existing
    // picker references. Single/dual slot layout needs fresh actual review.
    if(typedPriorCount!==3){await raw("unreviewed-continue-"+count+"-slot-count-"+typedPriorCount);}
    await raw("continueThree"+count);await raw("pickerVersion"+version+count);
  }
  return {actualRawOriginalTitleComplete:true,count,version,mode,viewport};
 }
 async function inspectAuthority(count,version){
  assert(EXPECT[count]);await page.waitForFunction(({hostName,version})=>{const s=window[hostName]?.client?.snapshot;return s?.active&&s.lineage===version;},{hostName,version},{timeout:180000});
  const s=await page.evaluate(h=>{const s=window[h].client.snapshot;return JSON.parse(JSON.stringify(s,(k,v)=>["current","explored","known"].includes(k)&&ArrayBuffer.isView(v)?undefined:v));},hostName);
  const t=s.terrain,v=s.view;assert.equal(s.lineage,version);assert.deepEqual({radius:t.radius,width:t.width},EXPECT[count]);assert.equal(t.hex,count===6);assert(Math.abs(t.cell_m-.85)<1e-6);if(count!==4){const a=s.terrain_art_current;assert(a?.eligible&&a.actual_map_count===count&&a.actual_map_radius===EXPECT[count].radius&&a.actual_map_width===EXPECT[count].width&&a.hex===(count===6));}
  assert(v.basis.length===3&&v.basis.every(x=>x.length===3&&x.every(Number.isFinite)));
  const dot=(a,b)=>a.reduce((n,k,i)=>n+k*b[i],0);
  for(let i=0;i<3;i++)for(let j=0;j<3;j++)assert(Math.abs(dot(v.basis[i],v.basis[j])-(i===j?1:0))<1e-4);
  const forward=v.basis[2],elevation=Math.asin(Math.abs(forward[1]))*180/Math.PI,heading=Math.atan2(Math.abs(forward[0]),Math.abs(forward[2]))*180/Math.PI;
  assert(Math.abs(elevation-45)<.005&&Math.abs(heading-45)<.005);
  receipt.actualNativeMapAuthority={count,version,session:s.session,sequence:s.sequence,tick:s.tick,terrain:{radius:t.radius,width:t.width,cell_m:t.cell_m,hex:t.hex},camera45:{elevation,heading,basis:v.basis},mapCountSource:"radius/width exact native map identity; explicit count and roster proof separately required",newRendererAdmitted:false};save();
  return s;
 }
 async function dispose(){if(cdp){await cdp.detach();cdp=null;}}
 return {raw,enterMap,inspectAuthority,dispose};
}
module.exports={makeActualNativeRoute,EXPECTED_NATIVE_MAPS:EXPECT};
