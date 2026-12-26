"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f)),read=f=>fs.readFileSync(f);
const backend=process.argv[7],viewport=process.argv[8];assert(backend==="webgpu"&&["568x320","844x390"].includes(viewport));
assert(process.env.VC_R187_VULKAN_DEVICE_PROFILE==="actual-r166h-working-vulkan"&&/^\/usr\/share\/vulkan\/icd\.d\/lvp_icd(?:\.x86_64)?\.json$/.test(process.env.VK_DRIVER_FILES??"")&&process.env.VK_DRIVER_FILES===process.env.VK_ICD_FILENAMES);const [W,VH]=viewport.split("x").map(Number);
const [site,assets,threeRoot,chrome,out]=process.argv.slice(2,7).map(p=>path.resolve(p));assert(!fs.existsSync(out));fs.mkdirSync(out);
const D=__dirname,official=J(path.join(D,"actual-official-pin.json")),pin=J(path.join(D,"independent-actual-audit.json")),asset=J(path.join(assets,"verified-assets.json")),catalog=J(path.join(assets,"assembled-catalog.json"));
assert(pin.actual_independent_artifact_pass&&!pin.publish&&!pin.release_ready&&pin.pack.sha256===official.pckSha256&&pin.source_commit===official.sourceCommit&&pin.source_tree===official.sourceTree&&official.actualNativeLifecycleBridgeVerified===true&&official.actualNativeCurrentTevyAuthorityVerified===true);
assert(asset.schema==="vc-r185-actual-assets-materialized-v1"&&asset.catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&!asset.public);
assert.equal(J(path.join(threeRoot,"package.json")).version,"0.188.0");assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
const sourceList=["bridge-client.mjs","hosted-integrate.mjs","dynamic-battle-scene.mjs","console-contract.mjs","battle-console.mjs","battle-console.css","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","split-live-renderer.mjs"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,H(read(path.join(D,f)))]));
const receipt={schema:"vc-r185-actual-private-three-game-first-v1",private:true,public:false,complete:false,actual_game_rendered:false,requested_backend:backend,actual_backend:null,full_game_release:false,scope:"PRIVATE TWO-PROCESS actual Godot WebGL2 authority and live Three WebGPU 4P Timber "+viewport+" opening/direct touch/camera; not same-browser product",viewport:[W,VH],pck_sha256:pin.pack.sha256,sourcePins,catalog_sha256:asset.catalog_sha256,hosted_chromium_sha256:H(read(chrome)),screenshots:[],anchors:[],checks:[],requests:[],errors:[],snapshots:[],served:[],software_browser_renderer:true,physical_iphone_unverified:true,vulkan_device_profile:{prior_direct_probe_artifact_id:17890589410,prior_direct_probe_artifact_sha256:"a36d8f60075f6947554ee71cec3a18f0f8bcef8210c6fa412de0b7fd6662d3de",prior_readback_pass:true,prior_canary_screenshot_uniform_background:true,actual_icd:process.env.VK_DRIVER_FILES,no_physical_gpu_claim:true,actual_game_visible_screenshot_required:true},actual_dual_process_private:true,same_browser_product_qualified:false,physical_iphone_unverified:true};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const ck=(ok,msg)=>{receipt.checks.push({ok:!!ok,msg});save();assert(ok,msg);};
const shell="index-regional-royal.html",html=read(path.join(site,shell));assert.equal(H(html),pin.files[shell].sha256);
const imports={imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}};
const scriptTag='<script type="importmap">'+JSON.stringify(imports)+'</script>';
assert.equal((html.toString().match(/<head>/g)||[]).length,1);
const shellDerived=Buffer.from(html.toString().replace("<head>","<head>"+scriptTag));
receipt.private_shell_derivation={original_sha256:H(html),derived_sha256:H(shellDerived),only_inserted_importmap_sha256:H(Buffer.from(scriptTag)),source_shell_unchanged_on_disk:true};
const modules=new Map();function list(dir){for(const ent of fs.readdirSync(dir,{withFileTypes:true})){const p=path.join(dir,ent.name);if(ent.isDirectory())list(p);else if(ent.isFile()&&p.endsWith(".js"))modules.set(path.relative(threeRoot,p).split(path.sep).join("/"),{file:p,sha256:H(read(p))});}}
list(path.join(threeRoot,"build"));list(path.join(threeRoot,"examples/jsm"));
const ctype=f=>f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".css")?"text/css":f.endsWith(".png")?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
let server=http.createServer((req,res)=>{try{
 const name=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!name.split("/").includes(".."));let b,hash,contentName=name;
 if(name==="__split.html"){b=Buffer.from("<!doctype html><html><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no\">"+scriptTag+"</head><body style=\"margin:0;background:#202621\"></body></html>");hash=H(b);}
 else if(name==="__canary.html"){b=Buffer.from("<!doctype html><html><body><canvas id=probe width=64 height=64></canvas></body></html>");hash=H(b);}
 else if(name==="favicon.ico"){
  // Actual initial R187 WebGPU failures explicitly denied /favicon.ico.
  // Serve only exact official existing source PNG alias; every other
  // unexpected missing resource remains a strict error.
  const f="index.icon.png",expected="08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5";assert(pin.files[f]&&pin.files[f].sha256===expected&&pin.files[f].bytes===5702);b=read(path.join(site,f));assert.equal(b.length,5702);hash=expected;contentName=f;
 }
 else if(name===shell){b=shellDerived;hash=receipt.private_shell_derivation.derived_sha256;}
 else if(name.startsWith("__three/")){const q=modules.get(name.slice(8));assert(q);b=read(q.file);hash=q.sha256;}
 else if(name.startsWith("__new/")){const f=name.slice(6);assert(sourcePins[f]);b=read(path.join(D,f));hash=sourcePins[f];}
 else if(name.startsWith("__assets/")){const f=name.slice(9),q=asset.files[f];assert(q);b=read(path.join(assets,f));assert.equal(b.length,q.bytes);hash=q.sha256;}
 else{assert(pin.files[name]);b=read(path.join(site,name));hash=pin.files[name].sha256;assert.equal(b.length,pin.files[name].bytes);}
 assert.equal(H(b),hash);if(!receipt.served.some(r=>r.name===name))receipt.served.push({name,bytes:b.length,sha256:hash});
 res.writeHead(200,{"content-type":ctype(contentName),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
}catch(e){res.writeHead(404);res.end("denied");receipt.errors.push("denied resource "+req.url);save();}});
const sourceClient=read(path.join(D,"bridge-client.mjs")).toString().replace(/^export /gm,"");
const early=sourceClient+`
const q={errors:[],received:0,attached:0,replies:[],requests:[],latest:null,game:null};
q.client=installBridge(window,{onSnapshot:s=>{q.latest=s;q.received++},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;host.attach=cb=>{q.attached++;attach(cb)};
q.relayEnabled=false;q.relayPackets=[];const receive=host.receive;
host.receive=encoded=>{
 receive(encoded);if(!q.relayEnabled)return;
 try{const p=JSON.parse(encoded),s=q.client.snapshot;if(!s||p.snapshot?.session!==s.session||p.snapshot?.sequence!==s.sequence)return;
  // Keep all real accepted/rejected action receipts. Coalesce only adjacent
  // passive snapshots, never a real action reply and never alter raw bytes.
  const row={encoded,reply:"accepted" in p};const last=q.relayPackets.at(-1);
  if(!row.reply&&last&&!last.reply)q.relayPackets[q.relayPackets.length-1]=row;
  else q.relayPackets.push(row);
  if(q.relayPackets.length>64)throw Error("actual relay backlog exceeded; no silent packet loss");
 }catch(e){q.errors.push(String(e));}
};
host.art_profile="r186-current-tevy";q.project=worldToLogical;window.__R185=q;`;
const anchors=J(path.join(D,viewport==="568x320"?"anchors-568-actual.json":"anchors-subset.json"));
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,"base64");assert.equal(H(b),c.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;assert.deepEqual([ref.width,ref.height],[r-l,bt-t]);let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==="web"?6:12)&&big/n<=(a.kind==="web"?.08:.18);});}
let context,nativeContext,nativePage,rendererPage,pumpTimer,pumpRunning=false,pumpStopped=false;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 const vulkanArgs=["--enable-unsafe-webgpu","--use-angle=vulkan","--enable-features=Vulkan","--disable-vulkan-surface","--no-sandbox"];
 const nativeArgs=["--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox","--disable-dev-shm-usage"];
 const nativeEnv={...process.env};delete nativeEnv.VK_DRIVER_FILES;delete nativeEnv.VK_ICD_FILENAMES;delete nativeEnv.VC_R187_VULKAN_DEVICE_PROFILE;
 context=await chromium.launchPersistentContext(path.join(out,"isolated-vulkan-renderer-profile"),{executablePath:chrome,channel:"chromium",headless:true,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:vulkanArgs,env:{...process.env,VK_DRIVER_FILES:process.env.VK_DRIVER_FILES,VK_ICD_FILENAMES:process.env.VK_ICD_FILENAMES},serviceWorkers:"block"});
 nativeContext=await chromium.launchPersistentContext(path.join(out,"isolated-native-webgl2-authority-profile"),{executablePath:chrome,channel:"chromium",headless:true,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:nativeArgs,env:nativeEnv,serviceWorkers:"block"});
 await nativeContext.addInitScript({content:early});
 if(backend==="webgpu"){
  const probe=await context.newPage();await probe.goto(origin+"/__canary.html");
  receipt.actual_gpu_canary=await probe.evaluate(async()=>{
   if(!navigator.gpu)throw Error("navigator.gpu absent");const adapter=await navigator.gpu.requestAdapter({powerPreference:"low-power"});if(!adapter)throw Error("no actual adapter");const device=await adapter.requestDevice();
   let lost=null;device.lost.then(x=>{lost={reason:x.reason,message:x.message}});const errors=[];device.addEventListener("uncapturederror",x=>errors.push(x.error.message));device.pushErrorScope("validation");
   const canvas=document.querySelector("#probe"),ctx=canvas.getContext("webgpu"),format=navigator.gpu.getPreferredCanvasFormat();ctx.configure({device,format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC,alphaMode:"opaque"});
   const shader=device.createShaderModule({code:"@vertex fn vs(@builtin(vertex_index) i:u32)->@builtin(position) vec4f { var p=array<vec2f,3>(vec2f(-0.8,-0.8),vec2f(0.8,-0.8),vec2f(0.0,0.8)); return vec4f(p[i],0.0,1.0); } @fragment fn fs()->@location(0) vec4f { return vec4f(0.2,0.9,0.35,1.0); }"});
   const pipe=await device.createRenderPipelineAsync({layout:"auto",vertex:{module:shader,entryPoint:"vs"},fragment:{module:shader,entryPoint:"fs",targets:[{format}]}});
   const tex=ctx.getCurrentTexture(),buf=device.createBuffer({size:64*256,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}),enc=device.createCommandEncoder(),pass=enc.beginRenderPass({colorAttachments:[{view:tex.createView(),clearValue:{r:.07,g:.20,b:.30,a:1},loadOp:"clear",storeOp:"store"}]});pass.setPipeline(pipe);pass.draw(3);pass.end();enc.copyTextureToBuffer({texture:tex},{buffer:buf,bytesPerRow:256,rowsPerImage:64},{width:64,height:64,depthOrArrayLayers:1});device.queue.submit([enc.finish()]);await device.queue.onSubmittedWorkDone();await buf.mapAsync(GPUMapMode.READ);const data=new Uint8Array(buf.getMappedRange()),pixel=(x,y)=>{const i=y*256+x*4;return format.startsWith("bgra")?[data[i+2],data[i+1],data[i],data[i+3]]:[...data.slice(i,i+4)];};const center=pixel(32,32),corner=pixel(1,1);buf.unmap();buf.destroy();
   const validation=await device.popErrorScope();const approx=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<4);const i=adapter.info??{};await new Promise(r=>setTimeout(r,120));return {ok:!lost&&!validation&&!errors.length&&approx(center,[51,230,89,255])&&approx(corner,[18,51,77,255]),adapter:{vendor:i.vendor??null,architecture:i.architecture??null,device:i.device??null,description:i.description??null},format,center,corner,device_lost:lost,validation_error:validation?.message??null,uncaptured:errors,actual_render_readback:true,timestamps_requested:false,compositor_visible_game_frame_unverified:true};
  });save();await probe.close();ck(receipt.actual_gpu_canary.ok,"real new-headless WebGPU direct render/readback canary, not game art");
 }
 let page=nativePage=nativeContext.pages()[0]??await nativeContext.newPage();
 page.on("pageerror",e=>{receipt.errors.push(String(e));save();});
 page.on("console",e=>{const x=e.text();if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(x)){receipt.errors.push("console "+e.type()+": "+x);save();}});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("external request");save();}});
 receipt.actual_http_failures=[];receipt.actual_request_failures=[];
 page.on("response",r=>{if(r.status()>=400){const x={url:r.url(),status:r.status(),resource_type:r.request().resourceType()};receipt.actual_http_failures.push(x);receipt.errors.push("actual HTTP "+x.status+" "+x.url);save();}});
 page.on("requestfailed",r=>{const x={url:r.url(),resource_type:r.resourceType(),error:r.failure()?.errorText??"unknown"};receipt.actual_request_failures.push(x);receipt.errors.push("actual request failed "+x.url+" "+x.error);save();});

 await page.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});const prior=await page.evaluate(()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])));ck(Object.keys(prior).length===0,"fresh isolated actual profile, no user saves");
 for(const id of ["primary","civic","crossroads","new4","variantTimber4"]){
  const a=anchors.find(x=>x.id===id);assert(a,id);let b=null;for(let i=0;i<60;i++){const candidate=await page.screenshot({scale:"css",timeout:45000}),im=PNG.sync.read(candidate);assert.deepEqual([im.width,im.height],[W,VH]);if(matches(im,a)){b=candidate;break;}await page.waitForTimeout(500);}
  ck(!!b,"genuine original native raw anchor "+id);const f="native-anchor-"+id+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.anchors.push({id,file:f,sha256:H(b),point:a.point});save();await page.touchscreen.tap(...a.point);
 }
 await page.waitForFunction(()=>{const q=window.__R185;const s=q.client.snapshot;return s?.active&&s.input_allowed&&s.lineage===3&&!s.terrain.hex&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority?.schema==="vc-r183-settlement-authority/1"&&s.settlement_authority.eligible===true;},null,{timeout:120000});
 ck(await page.evaluate(()=>window.__R185.attached===1&&!window.__R185.errors.length),"actual original Godot bridge attached, Timber V3");
 // Original game shown before. Private new renderer intentionally covers it.
 const canvasWitness=()=>page.evaluate(()=>{
 const q=window.__R185,g=q.game,s=g?.displayedSnapshot;if(!g||!s?.active||g.nativeFallback||g.host.hidden)return null;
 const c=g.canvas,r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,points=[],keepPoints=[];
 const own=s.keeps.find(k=>k.id===0),p=own?q.project(s.view,own.world):null;
 const kx=p?r.left+(p[0]-vx)/vw*r.width:null,ky=p?r.top+(p[1]-vy)/vh*r.height:null;
 for(let y=Math.ceil(r.top+.22*r.height);y<r.top+.72*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4){
  if(document.elementFromPoint(x+.5,y+.5)!==c)continue;
  points.push([x,y]);if(kx!==null&&Math.abs(x-kx)<=.12*r.width&&y>=ky-.21*r.height&&y<=ky+.04*r.height)keepPoints.push([x,y]);
 }
 return {points,keepPoints,ownKeepProjected:p?[kx,ky]:null,actualCanvasRect:[r.left,r.top,r.width,r.height]};
});
 const sampleCanvasPixels=(im,witness)=>{
  if(!witness)return null;const evalPoints=pts=>{let bins=new Set(),dark=0,light=0,min=255,max=0,n=0;for(const [x,y] of pts){if(x<0||y<0||x>=W||y>=VH)continue;const i=(y*W+x)*4,r=im.data[i],g=im.data[i+1],b=im.data[i+2],l=.2126*r+.7152*g+.0722*b;bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));if(l<8)dark++;if(l>247)light++;min=Math.min(min,l);max=Math.max(max,l);n++;}return {pixels:n,bins:bins.size,near_black:n?dark/n:1,near_white:n?light/n:1,luma_range:max-min};};
  const f=evalPoints(witness.points),k=evalPoints(witness.keepPoints);
  return {field:f,own_keep_projected:k,actual_canvas_rect:witness.actualCanvasRect,own_keep_center:witness.ownKeepProjected,nonblank:f.pixels>=100&&f.bins>=32&&f.near_black<.90&&f.near_white<.90&&f.luma_range>=24&&k.pixels>=15&&k.bins>=10&&k.luma_range>=16};
 };
 const capture=async(label,kind)=>{const witness=label.startsWith("02-")?await canvasWitness():null;const b=await page.screenshot({scale:"css",timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);const f=label+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});let colors=new Set(),dark=0,light=0,n=0;for(let y=Math.ceil(.28*VH);y<Math.floor(.66*VH);y++)for(let x=Math.ceil(.12*W);x<Math.floor(.88*W);x++){const i=(y*W+x)*4,a=im.data[i],c=im.data[i+1],d=im.data[i+2],l=.2126*a+.7152*c+.0722*d;n++;colors.add(((a>>4)<<8)|((c>>4)<<4)|(d>>4));if(l<8)dark++;if(l>247)light++;}const pixel={colors:colors.size,dark_fraction:dark/n,light_fraction:light/n,nonblank:colors.size>=32&&dark/n<.95&&light/n<.95,canvas_only:sampleCanvasPixels(im,witness)};receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,dimensions:[W,VH],kind,unmodified:true,actual_field_pixels:pixel});save();return pixel;};
 receipt.original_before_state=await page.evaluate(()=>{const s=window.__R185.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,actors:s.actors};});save();
 await capture("01-before-actual-native","original-actual-godot-opening");
 // Separate private browser processes: native Godot actual WebGL2 remains
 // alive, untouched; the new WebGPU renderer has only a typed relay.
 rendererPage=context.pages()[0]??await context.newPage();page=rendererPage;
 const nonce=crypto.randomBytes(32).toString("hex");
 receipt.relay={scope:"private authenticated Node/Playwright process-bound transport; no shared storage, no HTTP action endpoint, no frozen world, no same-browser or phone claim",packet_count:0,packet_bytes:0,first_packet_sha:null,last_packet_sha:null,reply_packet_hashes:[],actual_requests:[]};save();
 rendererPage.on("pageerror",e=>{receipt.errors.push("renderer "+String(e));save();});
 rendererPage.on("console",e=>{const x=e.text();if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(x)){receipt.errors.push("renderer console "+e.type()+": "+x);save();}});
 rendererPage.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("renderer external request");save();}});
 rendererPage.on("response",r=>{if(r.status()>=400){const x={url:r.url(),status:r.status(),resource_type:r.request().resourceType()};receipt.actual_http_failures.push(x);receipt.errors.push("renderer HTTP "+x.status+" "+x.url);save();}});
 rendererPage.on("requestfailed",r=>{const x={url:r.url(),resource_type:r.resourceType(),error:r.failure()?.errorText??"unknown"};receipt.actual_request_failures.push(x);receipt.errors.push("renderer request failed "+x.url+" "+x.error);save();});
 let requestQueue=Promise.resolve(),lastRequest=0;
 await rendererPage.exposeBinding("__VC_SPLIT_REQUEST",(source,arg)=>{
  const dispatch=async()=>{
   assert(source.page===rendererPage&&source.frame===rendererPage.mainFrame()&&source.frame.url()===origin+"/__split.html"&&arg?.nonce===nonce,"actual authenticated renderer page nonce");
   assert(typeof arg.encoded==="string"&&arg.encoded.length<=2048,"bounded typed request");
   const p=JSON.parse(arg.encoded);assert(p.schema==="vc-crossroads-render/1"&&Number.isSafeInteger(p.session)&&Number.isSafeInteger(p.request_id),"typed envelope");
   assert(["snapshot","world_tap_px","world_box_px","camera"].includes(p.type),"relay first-game scope; no arbitrary actions");
   if(p.type!=="snapshot"){assert(p.request_id===lastRequest+1,"exact ordered renderer request ID");lastRequest=p.request_id;}else assert(p.request_id===0);
   const actual=await nativePage.evaluate(p=>{
    const q=window.__R185,s=q.client.snapshot;if(!s?.active||s.session!==p.session||!s.input_allowed)throw Error("actual native session/input guard");
    const v=s.view.logical_rect;const point=a=>Array.isArray(a)&&a.length===2&&a.every(Number.isFinite)&&a[0]>=v[0]&&a[0]<=v[0]+v[2]&&a[1]>=v[1]&&a[1]<=v[1]+v[3];
    let id;if(p.type==="snapshot")id=q.client.snapshotRequest();
    else if(p.type==="world_tap_px"){if(!point(p.at))throw Error("relay logical tap outside actual native viewport");id=q.client.worldTap(p.at);}
    else if(p.type==="world_box_px"){if(!point(p.a)||!point(p.b))throw Error("relay logical box outside actual native viewport");id=q.client.worldBox(p.a,p.b);}
    else if(p.type==="camera"){if(!Array.isArray(p.pan)||p.pan.length!==2||!p.pan.every(Number.isFinite)||!Number.isFinite(p.zoom)||p.zoom<.5||p.zoom>2)throw Error("relay bounded camera");id=q.client.camera(p.pan,p.zoom);}
    if(id!==p.request_id)throw Error("actual native bridge request ID parity");
    return {request_id:id,session:s.session,actual_native_sequence:s.sequence};
   },p);
   receipt.relay.actual_requests.push({request_sha256:H(Buffer.from(arg.encoded)),type:p.type,...actual});save();return actual;
  };
  const r=requestQueue.then(dispatch);requestQueue=r.catch(e=>{receipt.errors.push("actual relay request "+String(e));save()});return r;
 });
 await rendererPage.goto(origin+"/__split.html",{waitUntil:"domcontentloaded"});await rendererPage.addStyleTag({url:origin+"/__new/battle-console.css"});
 await rendererPage.evaluate(async nonce=>{const mod=await import("/__new/split-live-renderer.mjs");return mod.installSplitClient(nonce);},nonce);
 await nativePage.evaluate(()=>{window.__R185.relayEnabled=true;window.__R185.client.snapshotRequest();});
 const pump=async()=>{if(pumpStopped)return;pumpRunning=true;try{
  const packets=await nativePage.evaluate(()=>{const q=window.__R185;if(q.errors.length)throw Error(q.errors.join(";"));return q.relayPackets.splice(0).map(x=>x.encoded)});
  if(packets.length){
   for(const raw of packets){const p=JSON.parse(raw),h=H(Buffer.from(raw));receipt.relay.packet_count++;receipt.relay.packet_bytes+=Buffer.byteLength(raw);receipt.relay.first_packet_sha??=h;receipt.relay.last_packet_sha=h;if("accepted" in p)receipt.relay.reply_packet_hashes.push({request_id:p.request_id,session:p.session,accepted:p.accepted,sha256:h});}
   await rendererPage.evaluate(rows=>{for(const raw of rows)window.ValleyCrownRenderBridge.receive(raw);},packets);
  }
 }catch(e){receipt.errors.push("actual authorized packet relay "+String(e));save();pumpStopped=true;}finally{pumpRunning=false;if(!pumpStopped)pumpTimer=setTimeout(pump,50);}};
 await pump();
 await rendererPage.waitForFunction(()=>window.__R185.client.snapshot?.active&&window.__R185.client.snapshot.input_allowed,null,{timeout:60000});
 await rendererPage.evaluate(async({c,base})=>{const mod=await import("/__new/split-live-renderer.mjs");return mod.openSplitGame({catalog:c,assetBase:base});},{c:catalog,base:origin+"/__assets/"});
 await page.waitForFunction(b=>{const q=window.__R185;return q.game?.evidence?.actual_backend===b||q.errors.length;},backend,{timeout:150000});
 const scope=await page.evaluate(()=>({scene:window.__R185.game?.evidence,errors:window.__R185.errors}));receipt.initial_scene=scope;save();
 receipt.actual_backend=scope.scene?.actual_backend??null;receipt.first_frame_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());save();
 ck(scope.scene?.actual_backend===backend&&scope.scene.actual_world_geometry_loaded===false&&receipt.first_frame_device.actual_backend===backend&&!receipt.first_frame_device.device_lost&&!receipt.first_frame_device.uncaptured_errors.length&&(backend==="webgpu"?receipt.first_frame_device.actual_gpu_queue_completed:receipt.first_frame_device.webgl2_context_confirmed),"real requested dynamic Three backend completed render, no fixed GLB world");
 // For missing visible assets evidence retain actual screenshot; do not pass or tap.
 if(scope.scene.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||scope.scene.missing.length){const partial=await capture("02-actual-three-hold","actual integrated partial Three "+backend+" HOLD, not playable");receipt.actual_partial_dynamic_render=partial.nonblank;save();throw Error("Actual visible scene coverage HOLD");}
 await page.waitForFunction(()=>{const g=window.__R185.game;return g&&g.host.querySelector(".vc-hold").hidden===true&&!g.nativeFallback;},null,{timeout:30000});
 ck(scope.scene.tevy?.rendered?.some(x=>x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f")&&scope.scene.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&!!scope.scene.lighting,"actual Tevy own keep/current-authorized terrain PBR and directed light, no guessed art");
 const state=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=g.displayedSnapshot;if(!s)throw Error("actual displayed source snapshot absent");const r=g.canvas.getBoundingClientRect();return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,cell_m:s.terrain.cell_m,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_terrain_b64:s.terrain.known_terrain_b64},actors:s.actors,sites:s.sites,stocks:s.stocks,flags:s.flags,keeps:s.keeps,render:g.evidence,rect:{left:r.left,top:r.top,width:r.width,height:r.height},ui:{hold:g.host.querySelector(".vc-hold").hidden===false,visible:!g.host.hidden,nativeFallback:g.nativeFallback}};});
 const initial=await state();receipt.snapshots.push({label:"actual-three-opening",sample:initial});save();
 ck(!initial.ui.hold&&initial.ui.visible&&!initial.ui.nativeFallback&&initial.render.actors.length>0&&initial.render.actual_backend===backend,"actual visible R186 Three canvas, current actors, no original renderer fallback");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"real CSS visible command targets >=44");
 const visibleFrame=await capture("02-after-actual-three-opening","actual Tevy current art integrated Three "+backend+" battle opening");ck(visibleFrame.nonblank&&visibleFrame.canvas_only?.nonblank,"actual original screenshot nonblank in DOM hit-tested Three canvas and projected real own keep; HUD-only pixels cannot pass");
 receipt.actual_game_rendered=true;receipt.private_live_webgpu_first_visible_frame_verified=true;save();
 const target=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  for(const a of s.actors){if(a.seat!==0||a.kind!=="worker"||!g.evidence.actors.some(z=>z.id===a.id))continue;
   const p=q.project(v,[a.world[0],a.world[1]+.45,a.world[2]]),x=r.left+(p[0]-vx)*r.width/vw,y=r.top+(p[1]-vy)*r.height/vh;
   if(blocked(p)||document.elementFromPoint(x,y)!==g.canvas)continue;return {id:a.id,p:[x,y],logical:p};}
  throw Error("No actual current-rendered selectable own worker unobstructed by console/native controls");
 });
 await page.touchscreen.tap(...target.p);
 await page.waitForFunction(t=>{const q=window.__R185;return q.client.snapshot.hud.selected.includes(t.id)&&q.requests.some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-t.logical[i]))<2&&q.replies.some(p=>p.request_id===r.request_id&&p.accepted));},target,{timeout:30000});
 const selected=await state();receipt.snapshots.push({label:"actual-three-selected",target,sample:selected});save();ck(selected.hud.selected.includes(target.id),"real DOM Three touchscreen selects actual native actor");
 await capture("03-actual-three-selected","actual native selection via new touchscreen canvas");
 const move=await page.evaluate(id=>{const q=window.__R185,s=q.client.snapshot,g=q.game,v=s.view,t=s.terrain,r=g.canvas.getBoundingClientRect(),a=s.actors.find(a=>a.id===id),[vx,vy,vw,vh]=v.logical_rect;
  const occupied=new Set([...s.actors,...s.stocks,...s.keeps,...s.flags,...s.sites.flatMap(x=>[{cell:x.cell},...x.footprint.map(cell=>({cell}))])].map(x=>x.cell.join(",")));
  for(const [dx,dz] of [[3,0],[-3,0],[3,1],[-3,1],[2,0],[-2,0],[3,-1],[-3,-1],[4,-2],[-4,-2],[4,2],[-4,2],[5,-3],[-5,-3]]){const cell=[a.cell[0]+dx,a.cell[1]+dz],i=(cell[1]+t.radius)*t.width+cell[0]+t.radius;
   if(occupied.has(cell.join(","))||!t.current[i]||t.known[i]!==1)continue;const p=q.project(v,[cell[0]*t.cell_m,0,cell[1]*t.cell_m]),x=r.left+(p[0]-vx)*r.width/vw,y=r.top+(p[1]-vy)*r.height/vh;
   if(document.elementFromPoint(x,y)!==g.canvas||p[1]>vy+vh*.75||[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]))continue;return {id,cell,p:[x,y],logical:p,oldWorld:a.world};}
  throw Error("No actual current visible empty legal destination in field");},target.id);
 await page.touchscreen.tap(...move.p);
 await page.waitForFunction(m=>{const q=window.__R185,a=q.client.snapshot.actors.find(a=>a.id===m.id),z=q.game.evidence?.actors.find(a=>a.id===m.id);return a&&z&&a.cell.join(",")===m.cell.join(",")&&Math.hypot(...a.world.map((n,i)=>n-m.oldWorld[i]))>.4&&z.position.every((n,i)=>Math.abs(n-a.world[i])<.08)&&q.requests.some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-m.logical[i]))<2&&q.replies.some(p=>p.request_id===r.request_id&&p.accepted));},move,{timeout:45000});
 const moved=await state();receipt.snapshots.push({label:"actual-three-direct-moved",move,sample:moved});save();ck(true,"actual touch destination physically moves native model and actual Three role transform");
 await capture("04-actual-three-direct-moved","actual directly moved role and game field");receipt.actual_opening_and_direct_move_verified=true;save();
 const pinchStart=await page.evaluate(()=>{const q=window.__R185,g=q.game,r=g.canvas.getBoundingClientRect(),s=q.client.snapshot;const x=r.left+r.width*.50,y=r.top+r.height*.44,d=Math.max(22,r.width*.038);const points=[[x-d,y],[x+d,y],[x-d*1.15+5,y+5],[x+d*1.15+5,y+5],[x-d*1.5+12,y+10],[x+d*1.5+12,y+10]];if(points.some(p=>document.elementFromPoint(...p)!==g.canvas))throw Error("Actual central two-finger canvas hit unavailable");return {points,oldFocus:s.view.focus,oldSize:s.view.orthographic_size,basis:s.view.basis,requestCount:q.requests.length};});
 const cdp=await context.newCDPSession(page);const points=(i)=>pinchStart.points.slice(i,i+2).map((p,j)=>({x:p[0],y:p[1],id:j+1,radiusX:2,radiusY:2,force:1}));
 await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:points(0)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(2)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(4)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});await cdp.detach();
 await page.waitForFunction(o=>{const q=window.__R185,s=q.client.snapshot,g=q.game,rows=q.requests.slice(o.requestCount);return s.view.orthographic_size<o.oldSize-.01&&Math.hypot(...s.view.focus.map((n,i)=>n-o.oldFocus[i]))>.05&&JSON.stringify(s.view.basis)===JSON.stringify(o.basis)&&rows.some(r=>r.type==="pinch-pan"&&q.replies.some(p=>p.request_id===r.request_id&&p.accepted))&&!rows.some(r=>r.type==="box"||r.type==="tap")&&g.displayedSnapshot?.view.orthographic_size===s.view.orthographic_size&&!g.nativeFallback;},pinchStart,{timeout:30000});
 const cameraState=await state();receipt.snapshots.push({label:"actual-three-pinch-pan-zoom",pinchStart,sample:cameraState});save();ck(cameraState.render.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!cameraState.ui.hold&&cameraState.ui.visible,"actual two-finger pan/zoom keeps real scene and UI available");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"after actual pan/zoom visible controls retain 44 CSS pixels");
 await capture("05-actual-three-camera-pan-zoom","actual two-finger pan/zoom new field");receipt.actual_camera_pan_zoom_verified=true;save();

 receipt.requests=await page.evaluate(()=>window.__R185.requests);receipt.replies=await page.evaluate(()=>window.__R185.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason})));
 const after=await page.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),errors:window.__R185.errors,secure:isSecureContext}));assert.deepEqual(after.local,{});const nativeAfter=await nativePage.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),errors:window.__R185.errors}));assert.deepEqual(nativeAfter.local,prior);ck(!nativeAfter.errors.length&&receipt.relay.actual_requests.length>=3&&receipt.relay.reply_packet_hashes.some(p=>p.accepted),"actual original native storage unchanged and real accepted relay request IDs");ck(after.secure&&!after.errors.length&&!receipt.errors.length,"actual isolated storage untouched, secure and no page/bridge errors");
 ck(receipt.served.some(r=>r.name==="index.pck"&&r.sha256===pin.pack.sha256)&&receipt.served.some(r=>r.name==="__three/build/three.webgpu.js")&&catalog.roles.every(r=>receipt.served.some(s=>s.name==="__assets/"+r.file&&s.sha256===r.sha256))&&["tevy/castle-keep-lod1.glb","tevy/timber-frame-house-lod1.glb","tevy/bakers-awning-stall-lod1.glb","tevy-decoders/basis_transcoder.js","tevy-decoders/basis_transcoder.wasm","terrain-pbr/meadow_photo.jpg","terrain-pbr/track_photo.jpg","terrain-pbr/court_diff.png","terrain-pbr/court_normal.png","terrain-pbr/court_arm.png"].every(f=>receipt.served.some(s=>s.name==="__assets/"+f&&s.sha256===asset.files[f].sha256)),"actual official PCK, Three modules, exact real roles/Tevy PBR source bytes served");
 receipt.complete=true;receipt.actual_opening_and_direct_move_verified=true;save();
}catch(e){receipt.errors.push(String(e));receipt.complete=false;try{const p=context?.pages()[0];if(p&&!p.isClosed()){const b=await p.screenshot({scale:"css",timeout:30000});const f="actual-terminal-failure.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,kind:"actual terminal failure, not qualification",unmodified:true});}}catch(e2){receipt.errors.push("failure screenshot: "+String(e2));}save();console.error(e);process.exitCode=1;}finally{pumpStopped=true;clearTimeout(pumpTimer);if(context)await context.close();if(nativeContext)await nativeContext.close();await new Promise(r=>server.close(r));}})();
