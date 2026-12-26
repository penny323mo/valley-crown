"use strict";
// Actual isolated browser integration. Requires an actual pinned R180 Web
// candidate export, never use R164 donor/synthetic packet in its place.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f,"utf8"));
const source=__dirname;
const [manifestPath,site,out,arm,threeBuild,chrome]=process.argv.slice(2).map((x,i)=>i===3?x:path.resolve(x));
assert([2,3].includes(+arm));assert(!fs.existsSync(out));fs.mkdirSync(out);
const pin=J(manifestPath),src=J(path.join(source,"source-pins.json"));
assert.equal(pin.schema,"vc-r180-private-web-bridge-export-v1");
assert.equal(pin.base_source_commit,"07e9f68268e804a676dc1d8706f38f06ff0426d4");
assert.equal(pin.base_source_tree,"e4225a421a4ee5cb391f7ed6e2d83a29f7d6dbfe");
assert.equal(pin.actual_source_patch.landscape_sha256,src.patched_landscape_sha256);
assert.equal(pin.actual_source_patch.bridge_sha256,src.bridge_sha256);
assert.equal(pin.publication,false);assert.equal(pin.private_candidate,true);
assert.equal(pin.actual_pck_parse_proof,true); // supplied by actual export receipt; not generated here
assert.equal(H(fs.readFileSync(path.join(site,"index.pck"))),pin.files["index.pck"].sha256);
const shell="index-regional-royal.html";
assert(pin.files[shell]);assert.equal(H(fs.readFileSync(chrome)),pin.hosted_chromium_sha256);assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("playwright-core/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
const pkg=J(path.join(threeBuild,"../package.json"));assert.equal(pkg.version,"0.188.0");
const threeFiles=Object.fromEntries(Object.entries(pin.three_build_files).map(([f,h])=>{assert(/^[a-zA-Z0-9_.-]+\.js$/.test(f));assert.equal(H(fs.readFileSync(path.join(threeBuild,f))),h);return [f,h];}));
assert(threeFiles["three.webgpu.js"]&&threeFiles["three.core.js"]);
const anchors=J(path.join(source,"anchors-subset.json"));
const sourceClient=fs.readFileSync(path.join(source,"bridge-client.mjs"),"utf8");
const script=sourceClient.replace(/^export /gm,"")+ `
const __qa={attached:0,received:0,errors:[],lastReply:null,lastSnapshot:null};
const client=installBridge(window,{onSnapshot:s=>{__qa.received++;__qa.lastSnapshot=s;},onReply:p=>{__qa.lastReply=p;},onError:e=>__qa.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;
host.attach=cb=>{__qa.attached++;attach(cb);__qa.raw=cb;};
window.__R180QA={...__qa,state:()=>({attached:__qa.attached,received:__qa.received,errors:__qa.errors,lastReply:__qa.lastReply}),client,raw:p=>__qa.raw(JSON.stringify(p)),project:worldToLogical};
`;
let context,server;
const receipt={raw_anchors:[],actual_snapshot_samples:[],served_actual_files:[],schema:"vc-r180-actual-browser-proof-v1",private:true,lineage:+arm,candidate_pck:pin.files["index.pck"].sha256,publication:false,checks:[],errors:[],browser:null,three:[],native_screenshots:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2));
const ck=(b,msg)=>{receipt.checks.push({msg,ok:!!b});save();assert(b,msg);};
const contentType=f=>f.endsWith(".wasm")?"application/wasm":f.endsWith(".js")||f.endsWith(".mjs")?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".png")?"image/png":"application/octet-stream";
const served=new Set();
server=http.createServer((req,res)=>{
  try{
    const u=new URL(req.url,"http://127.0.0.1"),name=decodeURIComponent(u.pathname.slice(1));
    if(name==="__qa/seed.html"){res.writeHead(200,{"content-type":"text/html"});res.end("<!doctype html><title>Private genuine prior save fixture only</title>");return;}
    let file,expected;
    if(name==="__qa/live-camera-diagnostic.mjs"){file=path.join(__dirname,"live-camera-diagnostic.mjs");expected=H(fs.readFileSync(file));}
    else if(name.startsWith("__qa/three/")){const n=name.slice("__qa/three/".length);assert(threeFiles[n]);file=path.join(threeBuild,n);expected=threeFiles[n];}
    else{assert(Object.hasOwn(pin.files,name));assert(!name.split("/").includes(".."));file=path.resolve(site,name);assert(file.startsWith(site+"/"));expected=pin.files[name].sha256;}
    const bytes=fs.readFileSync(file);assert.equal(H(bytes),expected);served.add(name);if(!receipt.served_actual_files.some(x=>x.name===name))receipt.served_actual_files.push({name,bytes:bytes.length,sha256:expected});
    res.writeHead(200,{"content-type":contentType(file),"content-length":bytes.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(bytes);
  }catch(e){res.writeHead(404);res.end("denied");}
});
function matches(img,a){
  return a.crops.every(c=>{
    const b=Buffer.from(c.pngBase64,"base64");assert.equal(H(b),c.sha256);
    const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;assert.deepEqual([ref.width,ref.height],[r-l,bt-t]);
    let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0;const i=(y*img.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}
    return sum/(n*3)<=(a.kind==="web"?6:12)&&big/n<=(a.kind==="web"?.08:.18);
  });
}
(async()=>{try{
  await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
  async function launch(){context=await chromium.launchPersistentContext(path.join(out,"isolated-profile"),{executablePath:chrome,headless:true,viewport:{width:844,height:390},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:["--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-angle=swiftshader","--disable-vulkan-surface","--no-sandbox","--disable-dev-shm-usage"],serviceWorkers:"block"});
  const pg=context.pages()[0]??await context.newPage();await context.addInitScript({content:script});
  pg.on("pageerror",e=>{receipt.errors.push(String(e));save()});
  pg.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")){receipt.errors.push("external request");save()}});
  return pg;}
  let page=await launch();
  if(+arm===3){
   await page.goto(origin+"/__qa/seed.html");const priorPins=J(path.join(source,"prior-4p-genuine-save-pins.json"));
   for(const row of Object.values(priorPins)){const raw=fs.readFileSync(path.join(source,row.file),"utf8");assert.equal(H(raw),row.sha256);assert.equal(Buffer.byteLength(raw),row.bytes);assert.equal(inspectVersion(raw,4,row.version).ticks,row.ticks);await page.evaluate(([k,v])=>{if(localStorage.getItem(k)!==null)throw Error("prior fixture exists");localStorage.setItem(k,v)},[row.key,raw]);}
  }
  await page.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});
  async function raw(id){
    const a=anchors.find(x=>x.id===id);assert(a,id);
    let matched=null;for(let i=0;i<60;i++){const b=await page.screenshot({scale:"css",timeout:45000}),im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[844,390]);if(matches(im,a)){matched=b;break;}await page.waitForTimeout(500)}
    ck(!!matched,"real native raw anchor "+id);const file=String(receipt.raw_anchors.length+1).padStart(2,"0")+"-actual-pre-tap-"+id+".png";fs.writeFileSync(path.join(out,file),matched,{flag:"wx"});const row={id,file,sha256:H(matched),dimensions:[844,390],point:a.point,kind:a.kind,tapRequestedAt:Date.now()};receipt.raw_anchors.push(row);save();await page.touchscreen.tap(...a.point);row.tapReturnedAt=Date.now();save();
  }
  const storage=()=>page.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage).sort()}));
  const prior=await storage();
  const before=await page.evaluate(()=>window.__R180QA.state());
  ck(before.attached===0&&before.received===0,"no bridge title activation");
  for(const a of ["primary","civic","crossroads",+arm===2?"new2":"new4",+arm===2?"variantStandard2":"variantTimber4"])await raw(a);
  await page.waitForFunction(v=>window.__R180QA.client.snapshot?.active&&window.__R180QA.client.snapshot.input_allowed&&window.__R180QA.client.snapshot.lineage===v,+arm,{timeout:120000});
  const get=()=>page.evaluate(()=>{const s=window.__R180QA.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,actors:s.actors,terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,cell_m:s.terrain.cell_m,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_terrain_b64:s.terrain.known_terrain_b64},state:window.__R180QA.state()};});
  const ss=await get();receipt.actual_snapshot_samples.push({label:"opening",sample:ss});save();ck(ss.state.attached===1&&ss.state.received>0&&ss.state.errors.length===0,"actual JS callback attach and live decoded packet");
  ck(ss.lineage===+arm&&ss.hud.bank.length===3&&ss.actors.length>0,"actual typed scope and actors/bank");
  const sync=()=>page.evaluate(async()=>{const qa=window.__R180QA;window.__R180Three??=await (await import("/__qa/live-camera-diagnostic.mjs")).openLiveThree();const s=qa.client.snapshot,render=window.__R180Three.sync(s);let maxProjection=0;for(const row of render.rows){const ref=qa.project(s.view,row.world);maxProjection=Math.max(maxProjection,...ref.map((n,i)=>Math.abs(n-row.logical[i])));}return {...render,max_projection_px:maxProjection};});
  const r0=await sync();receipt.three.push(r0);save();ck(r0.backend==="webgpu"&&r0.revision==="188"&&r0.max_world_error<1e-6&&r0.max_projection_px<.01&&r0.actor_count>0&&Number.isFinite(r0.draws)&&r0.draws>0,"real Three WebGPU draw from live camera/actor transform; diagnostic only");
  const req=await page.evaluate(()=>{const q=window.__R180QA,s=q.client.snapshot,a=s.actors.find(a=>a.seat===0&&a.kind==="worker");if(!a)throw Error("actual worker absent");const p=q.project(s.view,[a.world[0],a.world[1]+.45,a.world[2]]);return {id:a.id,request:q.client.tap(p)};});
  await page.waitForFunction(x=>window.__R180QA.state().lastReply?.request_id===x.request&&window.__R180QA.state().lastReply?.accepted&&window.__R180QA.client.snapshot.hud.selected.includes(x.id),req,{timeout:30000});
  ck(true,"actual JS callback -> actual native context tap -> actual selected worker");
  const selected=await get();receipt.actual_snapshot_samples.push({label:"selected",sample:selected});save();
  const movement=await page.evaluate(id=>{
    const q=window.__R180QA,s=q.client.snapshot,a=s.actors.find(x=>x.id===id),t=s.terrain,r=t.radius,w=t.width,m=t.cell_m,[vx,vy,vw,vh]=s.view.logical_rect;
    const occupied=new Set([...s.actors,...s.stocks,...s.keeps,...s.flags,...s.sites.flatMap(x=>[{cell:x.cell},...x.footprint.map(cell=>({cell}))])].map(x=>x.cell.join(",")));
    const offsets=[[3,0],[-3,0],[3,1],[-3,1],[2,0],[-2,0],[3,-1],[-3,-1],[4,-2],[-4,-2],[4,2],[-4,2],[5,-3],[-5,-3]];
    for(const [dx,dz] of offsets){const cell=[a.cell[0]+dx,a.cell[1]+dz],i=(cell[1]+r)*w+cell[0]+r;
      if(occupied.has(cell.join(","))||t.current[i]===0||t.known[i]!==1)continue;
      const p=q.project(s.view,[cell[0]*m,0,cell[1]*m]);if(p[0]<vx+vw*.18||p[0]>vx+vw*.82||p[1]<vy+vh*.15||p[1]>vy+vh*.75||s.hud.commands.some(c=>p[0]>=c.rect[0]&&p[0]<=c.rect[0]+c.rect[2]&&p[1]>=c.rect[1]&&p[1]<=c.rect[1]+c.rect[3]))continue;
      return {id,cell,oldWorld:a.world,oldYaw:a.yaw,request:q.client.tap(p),logical:p};
    }throw Error("no real visible clear movement candidate");
  },req.id);
  await page.waitForFunction(x=>{const s=window.__R180QA.client.snapshot,a=s.actors.find(a=>a.id===x.id);return a&&a.cell.join(",")===x.cell.join(",")&&Math.hypot(...a.world.map((v,i)=>v-x.oldWorld[i]))>.4&&Math.abs(a.yaw-x.oldYaw)>.1},movement,{timeout:45000});
  const moved=await get();receipt.actual_snapshot_samples.push({label:"actual_moved",movement,sample:moved});save();ck(true,"actual bridge raw context destination physically moves worker and heading");

  const old=(await get()).view.orthographic_size;
  const cameraReq=await page.evaluate(()=>window.__R180QA.client.camera([0,0],1.1));
  await page.waitForFunction(id=>window.__R180QA.state().lastReply?.request_id===id&&window.__R180QA.state().lastReply?.accepted,cameraReq,{timeout:30000});
  const r1=await sync();receipt.three.push(r1);save();const newSize=(await get()).view.orthographic_size;
  ck(Math.abs(newSize-Math.min(145,Math.max(12,old*1.1)))<1e-5&&r1.sequence>r0.sequence&&r1.max_projection_px<.01,"live native zoom updates real Three WebGPU projection");
  const stale=await page.evaluate(()=>{const q=window.__R180QA,s=q.client.snapshot;const old=s.view.orthographic_size;q.raw({schema:"vc-crossroads-render/1",session:s.session+9,request_id:999,type:"camera",pan:[30,0],zoom:1.2});return old});
  await page.waitForFunction(()=>window.__R180QA.state().lastReply?.reason==="stale_session_or_sequence",null,{timeout:30000});
  ck((await get()).view.orthographic_size===stale,"stale JS session no hidden camera mutation");
  assert.deepEqual(await storage(),prior);ck(true,"browser local/session storage unchanged before explicit native Save");
  if(+arm===3){
   await raw("pause4");await page.waitForFunction(()=>window.__R180QA.client.snapshot?.paused===true,null,{timeout:30000});
   await raw("saveFresh4");await raw("confirm4");const key="valley-crown.realm.session.civic-crossroads-timber.v1.4";
   await page.waitForFunction(k=>!!localStorage.getItem(k),key,{timeout:90000});
   const rawSave=await page.evaluate(k=>localStorage.getItem(k),key),parsed=inspectVersion(rawSave,4,3);assert.equal(parsed.layoutVariant,"crossroads_timber_frontier");
   const saved=await storage();for(const [k,v] of Object.entries(prior.local))assert.equal(saved.local[k],v);
   assert.deepEqual(Object.keys(saved.local).sort(),[...Object.keys(prior.local),key].sort());assert.deepEqual(saved.session,prior.session);
   fs.writeFileSync(path.join(out,"actual-confirmed-timber4-save.transport.json"),rawSave,{flag:"wx"});receipt.actual_save={key,sha256:H(rawSave),bytes:Buffer.byteLength(rawSave),parsed,prior_keys_unchanged:true};save();ck(true,"actual native Pause/Save/Confirm real typed transport, prior genuine saves unchanged");
   await context.close();context=null;page=await launch();await page.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});
   assert.deepEqual(await storage(),saved);ck(true,"actual cold browser profile preserves exact genuine new save bytes");
   for(const a of ["primary","civic","crossroads","continueThree4","pickerVersion34"])await raw(a);
   await page.waitForFunction(()=>window.__R180QA.client.snapshot?.active&&window.__R180QA.client.snapshot.lineage===3,null,{timeout:120000});
   if((await get()).state.errors.length)throw Error("cold bridge error");
   await raw("resume4");await page.waitForFunction(()=>window.__R180QA.client.snapshot?.input_allowed===true,null,{timeout:30000});
   const resumed=await get();receipt.actual_snapshot_samples.push({label:"cold_resumed",sample:resumed});save();ck(resumed.tick>=parsed.ticks&&resumed.lineage===3,"actual cold Continue/Resume real prior saved typed model");
   assert.deepEqual(await storage(),saved);ck(true,"cold resumed exact save transport unchanged");
  }
  ck(served.has("index.pck")&&served.has("__qa/three/three.webgpu.js"),"actual site PCK and pinned Three module served");
  receipt.browser={secure_context:await page.evaluate(()=>isSecureContext),physical_gpu_unverified:true,chromium_sha256:pin.hosted_chromium_sha256,playwright:"1.58.0",hosted_software_webgpu:true};ck(receipt.browser.secure_context&&receipt.errors.length===0&&!(await get()).state.errors.length,"no browser/bridge errors");
  // Genuine actual Godot browser gameplay capture only. Diagnostic WebGPU canvas detached;
  // this is NOT a Three-renderer game screenshot. No fabrication or compositing.
  const bytes=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-godot-browser-frame.png"),bytes,{flag:"wx"});receipt.native_screenshots.push({file:"actual-godot-browser-frame.png",sha256:H(bytes),actual_godot_browser:true,three_rendered_game:false});
  receipt.complete=true;save();
}catch(e){receipt.errors.push(String(e));receipt.complete=false;save();process.exitCode=1;}finally{if(context)await context.close();await new Promise(r=>server.close(r));}})();
