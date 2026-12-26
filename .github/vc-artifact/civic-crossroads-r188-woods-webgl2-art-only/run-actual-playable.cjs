"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f)),read=f=>fs.readFileSync(f);
const backend=process.argv[7],viewport=process.argv[8];assert(backend==="webgl2"&&["568x320","844x390"].includes(viewport));const [W,VH]=viewport.split("x").map(Number);
const [site,assets,threeRoot,chrome,out]=process.argv.slice(2,7).map(p=>path.resolve(p));assert(!fs.existsSync(out));fs.mkdirSync(out);
const D=__dirname,official=J(path.join(D,"actual-official-pin.json")),priorOfficial=J(path.join(D,"prior-r186-actual-official-pin.json")),pin=J(path.join(D,"independent-actual-audit.json")),asset=J(path.join(assets,"verified-assets.json")),catalog=J(path.join(assets,"assembled-catalog.json"));
assert(pin.actual_independent_artifact_pass&&!pin.publish&&!pin.release_ready&&pin.pack.sha256===official.pckSha256&&pin.source_commit===official.sourceCommit&&pin.source_tree===official.sourceTree&&official.actualNativeCurrentStockAuthorityVerified===true&&official.actualNativeCurrentStockAuthorityChecks===3723&&official.entryCount===1749&&official.uidCount===843&&official.oldOtherPayloadsExact===1745&&priorOfficial.actualNativeLifecycleBridgeVerified===true&&priorOfficial.actualNativeCurrentTevyAuthorityVerified===true&&H(read(path.join(D,"prior-r186-actual-official-pin.json")))==="bf7d82c0b1607b15f2b8c37d2908ba2e45fbb54f9389e3e1d702d9349491e710");
assert(asset.schema==="vc-r185-actual-assets-materialized-v1"&&asset.catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&!asset.public&&asset.current_woods_source_verified===true);
assert.equal(J(path.join(threeRoot,"package.json")).version,"0.188.0");assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
const sourceList=["bridge-client.mjs","hosted-integrate.mjs","dynamic-battle-scene.mjs","console-contract.mjs","battle-console.mjs","battle-console.css","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","current-woods-pilot.mjs"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,H(read(path.join(D,f)))]));
const receipt={schema:"vc-r188-actual-private-current-woods-art-only/1",private:true,public:false,complete:false,actual_game_rendered:false,actual_opening_art_only:true,actual_opening_and_direct_move_verified:false,actual_camera_pan_zoom_verified:false,actual_new_renderer_touch_tested:false,requested_backend:backend,actual_backend:null,full_game_release:false,scope:"4P Timber "+viewport+" actual current mature woodland opening art only; no direct controls tested",viewport:[W,VH],pck_sha256:pin.pack.sha256,sourcePins,catalog_sha256:asset.catalog_sha256,hosted_chromium_sha256:H(read(chrome)),screenshots:[],anchors:[],checks:[],requests:[],errors:[],snapshots:[],served:[],software_browser_renderer:true,physical_iphone_unverified:true};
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
const ctype=f=>f==="favicon.ico"?"image/png":f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".css")?"text/css":f.endsWith(".png")?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
let server=http.createServer((req,res)=>{try{
 const name=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!name.split("/").includes(".."));let b,hash;
 if(name==="__canary.html"){b=Buffer.from("<!doctype html><html><body><canvas id=probe width=64 height=64></canvas></body></html>");hash=H(b);}
 else if(name==="favicon.ico"){const actual=pin.files["index.icon.png"];assert(actual.bytes===5702&&actual.sha256==="08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5");b=read(path.join(site,"index.icon.png"));assert.equal(b.length,actual.bytes);hash=actual.sha256;}
 else if(name===shell){b=shellDerived;hash=receipt.private_shell_derivation.derived_sha256;}
 else if(name.startsWith("__three/")){const q=modules.get(name.slice(8));assert(q);b=read(q.file);hash=q.sha256;}
 else if(name.startsWith("__new/")){const f=name.slice(6);assert(sourcePins[f]);b=read(path.join(D,f));hash=sourcePins[f];}
 else if(name.startsWith("__assets/")){const f=name.slice(9),q=asset.files[f];assert(q);b=read(path.join(assets,f));assert.equal(b.length,q.bytes);hash=q.sha256;}
 else{assert(pin.files[name]);b=read(path.join(site,name));hash=pin.files[name].sha256;assert.equal(b.length,pin.files[name].bytes);}
 assert.equal(H(b),hash);if(!receipt.served.some(r=>r.name===name))receipt.served.push({name,bytes:b.length,sha256:hash});
 res.writeHead(200,{"content-type":ctype(name),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
}catch(e){res.writeHead(404);res.end("denied");receipt.errors.push("denied resource "+req.url);save();}});
const sourceClient=read(path.join(D,"bridge-client.mjs")).toString().replace(/^export /gm,"");
const early=sourceClient+`
const q={errors:[],received:0,attached:0,replies:[],requests:[],latest:null,game:null};
q.client=installBridge(window,{onSnapshot:s=>{q.latest=s;q.received++},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;host.attach=cb=>{q.attached++;attach(cb)};
host.art_profile="r188-current-stock";q.project=worldToLogical;window.__R185=q;`;
const anchors=J(path.join(D,viewport==="568x320"?"anchors-568-actual.json":"anchors-subset.json"));
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,"base64");assert.equal(H(b),c.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;assert.deepEqual([ref.width,ref.height],[r-l,bt-t]);let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==="web"?6:12)&&big/n<=(a.kind==="web"?.08:.18);});}
let context;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 context=await chromium.launchPersistentContext(path.join(out,"isolated-profile"),{executablePath:chrome,channel:"chromium",headless:true,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:["--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox","--disable-dev-shm-usage"],serviceWorkers:"block"});
 await context.addInitScript({content:early});
 if(backend==="webgpu"){
  const probe=await context.newPage();await probe.goto(origin+"/__canary.html");
  receipt.actual_gpu_canary=await probe.evaluate(async()=>{
   if(!navigator.gpu)throw Error("navigator.gpu absent");const adapter=await navigator.gpu.requestAdapter({powerPreference:"low-power"});if(!adapter)throw Error("no actual adapter");const device=await adapter.requestDevice();
   let lost=null;device.lost.then(x=>{lost={reason:x.reason,message:x.message}});const errors=[];device.addEventListener("uncapturederror",x=>errors.push(x.error.message));device.pushErrorScope("validation");
   const canvas=document.querySelector("#probe"),ctx=canvas.getContext("webgpu"),format=navigator.gpu.getPreferredCanvasFormat();ctx.configure({device,format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC,alphaMode:"opaque"});
   const shader=device.createShaderModule({code:"@vertex fn vs(@builtin(vertex_index) i:u32)->@builtin(position) vec4f { var p=array<vec2f,3>(vec2f(-0.8,-0.8),vec2f(0.8,-0.8),vec2f(0.0,0.8)); return vec4f(p[i],0.0,1.0); } @fragment fn fs()->@location(0) vec4f { return vec4f(0.2,0.9,0.35,1.0); }"});
   const pipe=await device.createRenderPipelineAsync({layout:"auto",vertex:{module:shader,entryPoint:"vs"},fragment:{module:shader,entryPoint:"fs",targets:[{format}]}});
   const tex=ctx.getCurrentTexture(),buf=device.createBuffer({size:64*256,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}),enc=device.createCommandEncoder(),pass=enc.beginRenderPass({colorAttachments:[{view:tex.createView(),clearValue:{r:.07,g:.20,b:.30,a:1},loadOp:"clear",storeOp:"store"}]});pass.setPipeline(pipe);pass.draw(3);pass.end();enc.copyTextureToBuffer({texture:tex},{buffer:buf,bytesPerRow:256,rowsPerImage:64},{width:64,height:64,depthOrArrayLayers:1});device.queue.submit([enc.finish()]);await device.queue.onSubmittedWorkDone();await buf.mapAsync(GPUMapMode.READ);const data=new Uint8Array(buf.getMappedRange()),pixel=(x,y)=>{const i=y*256+x*4;return format.startsWith("bgra")?[data[i+2],data[i+1],data[i],data[i+3]]:[...data.slice(i,i+4)];};const center=pixel(32,32),corner=pixel(1,1);buf.unmap();buf.destroy();
   const validation=await device.popErrorScope();const approx=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<4);return {ok:!lost&&!validation&&!errors.length&&approx(center,[51,230,89,255])&&approx(corner,[18,51,77,255]),format,center,corner,device_lost:lost,validation_error:validation?.message??null,uncaptured:errors,actual_render_readback:true,timestamps_requested:false};
  });save();await probe.close();ck(receipt.actual_gpu_canary.ok,"real new-headless WebGPU direct render/readback canary, not game art");
 }
 const page=context.pages()[0]??await context.newPage();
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
 await page.waitForFunction(()=>{const q=window.__R185;const s=q.client.snapshot;return s?.active&&s.input_allowed&&s.lineage===3&&!s.terrain.hex&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority?.schema==="vc-r183-settlement-authority/1"&&s.settlement_authority.eligible===true&&s.stock_art_current?.schema==="vc-r188-current-stock-art/1"&&s.stock_art_current.rows?.length>0;},null,{timeout:120000});
 ck(await page.evaluate(()=>window.__R185.attached===1&&!window.__R185.errors.length),"actual original Godot bridge attached, Timber V3");
 // Original game shown before. Private new renderer intentionally covers it.
 const canvasWitness=()=>page.evaluate(()=>{
 const q=window.__R185,g=q.game,s=g?.displayedSnapshot;if(!g||!s?.active||g.nativeFallback||g.host.hidden)return null;
 const c=g.canvas,r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,points=[],keepPoints=[];
 const treePoints=[];const toCSS=xyz=>{const p=q.project(s.view,xyz);return [r.left+(p[0]-vx)/vw*r.width,r.top+(p[1]-vy)/vh*r.height];};
 const woodRows=g.evidence?.currentWoodsArt?.rendered??[];
 for(const row of woodRows){for(const tree of row.trees){const [x,y,z]=tree.matrix.slice(12,15),center=toCSS([x,y+tree.height*.57,z]),top=toCSS([x,y+tree.height*.85,z]),half=Math.max(3,Math.min(14,Math.abs(center[1]-top[1])*1.5));const pts=[];
  for(let yy=Math.ceil(center[1]-half);yy<=Math.floor(center[1]+half);yy+=3)for(let xx=Math.ceil(center[0]-half);xx<=Math.floor(center[0]+half);xx+=3){if(xx<0||yy<0||xx>=innerWidth||yy>=innerHeight||document.elementFromPoint(xx+.5,yy+.5)!==c)continue;pts.push([xx,yy]);}
  if(pts.length>=6)treePoints.push({stock:row.stock,species:tree.species,center,points:pts});}}
 const own=s.keeps.find(k=>k.id===0),p=own?q.project(s.view,own.world):null;
 const kx=p?r.left+(p[0]-vx)/vw*r.width:null,ky=p?r.top+(p[1]-vy)/vh*r.height:null;
 for(let y=Math.ceil(r.top+.22*r.height);y<r.top+.72*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4){
  if(document.elementFromPoint(x+.5,y+.5)!==c)continue;
  points.push([x,y]);if(kx!==null&&Math.abs(x-kx)<=.12*r.width&&y>=ky-.21*r.height&&y<=ky+.04*r.height)keepPoints.push([x,y]);
 }
 return {points,keepPoints,treePoints,source_sequence:s.sequence,source_tick:s.tick,ownKeepProjected:p?[kx,ky]:null,actualCanvasRect:[r.left,r.top,r.width,r.height]};
});
 const sampleCanvasPixels=(im,witness)=>{
  if(!witness)return null;const evalPoints=pts=>{let bins=new Set(),dark=0,light=0,min=255,max=0,n=0;for(const [x,y] of pts){if(x<0||y<0||x>=W||y>=VH)continue;const i=(y*W+x)*4,r=im.data[i],g=im.data[i+1],b=im.data[i+2],l=.2126*r+.7152*g+.0722*b;bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));if(l<8)dark++;if(l>247)light++;min=Math.min(min,l);max=Math.max(max,l);n++;}return {pixels:n,bins:bins.size,near_black:n?dark/n:1,near_white:n?light/n:1,luma_range:max-min};};
  const f=evalPoints(witness.points),k=evalPoints(witness.keepPoints),woodland=witness.treePoints.map(({points,...q})=>({...q,pixels:evalPoints(points)}));
  return {field:f,own_keep_projected:k,woodland_projected:woodland,source_sequence:witness.source_sequence,source_tick:witness.source_tick,woodland_nonblank:woodland.some(x=>x.pixels.bins>=5&&x.pixels.near_black<.90&&x.pixels.luma_range>=12),actual_canvas_rect:witness.actualCanvasRect,own_keep_center:witness.ownKeepProjected,nonblank:f.pixels>=100&&f.bins>=32&&f.near_black<.90&&f.near_white<.90&&f.luma_range>=24&&k.pixels>=15&&k.bins>=10&&k.luma_range>=16};
 };
 const capture=async(label,kind)=>{const witness=label.startsWith("02-")?await canvasWitness():null;const b=await page.screenshot({scale:"css",timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);const f=label+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});let colors=new Set(),dark=0,light=0,n=0;for(let y=Math.ceil(.28*VH);y<Math.floor(.66*VH);y++)for(let x=Math.ceil(.12*W);x<Math.floor(.88*W);x++){const i=(y*W+x)*4,a=im.data[i],c=im.data[i+1],d=im.data[i+2],l=.2126*a+.7152*c+.0722*d;n++;colors.add(((a>>4)<<8)|((c>>4)<<4)|(d>>4));if(l<8)dark++;if(l>247)light++;}const pixel={colors:colors.size,dark_fraction:dark/n,light_fraction:light/n,nonblank:colors.size>=32&&dark/n<.95&&light/n<.95,canvas_only:sampleCanvasPixels(im,witness)};receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,dimensions:[W,VH],kind,unmodified:true,actual_field_pixels:pixel});save();return pixel;};
 receipt.original_before_state=await page.evaluate(()=>{const s=window.__R185.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,actors:s.actors};});save();
 await capture("01-before-actual-native","original-actual-godot-opening");
 await page.addStyleTag({url:origin+"/__new/battle-console.css"});
 await page.evaluate(async({c,base,backend})=>{const q=window.__R185,m=await import("/__new/hosted-integrate.mjs"),native=document.querySelector("canvas#canvas");if(!native)throw Error("Original native canvas absent");
  q.game=await m.openActualHostedGame({client:q.client,catalog:c,assetBase:base,nativeCanvas:native,expectedBackend:backend,artProfile:"tevy-current-woods-webgl2",tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",onEvidence:e=>{if(e.kind==="ui-routed-request")q.requests.push(e);else if(e.kind==="scene-snapshot")q.latestScene=e;},onError:e=>q.errors.push(String(e))});
 },{c:catalog,base:origin+"/__assets/",backend});
 await page.waitForFunction(b=>{const q=window.__R185;return q.game?.evidence?.actual_backend===b||q.errors.length;},backend,{timeout:150000});
 const scope=await page.evaluate(()=>({scene:window.__R185.game?.evidence,errors:window.__R185.errors}));receipt.initial_scene=scope;save();
 receipt.actual_backend=scope.scene?.actual_backend??null;receipt.first_frame_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());save();
 ck(scope.scene?.actual_backend===backend&&scope.scene.actual_world_geometry_loaded===false&&receipt.first_frame_device.actual_backend===backend&&!receipt.first_frame_device.device_lost&&!receipt.first_frame_device.uncaptured_errors.length&&(backend==="webgpu"?receipt.first_frame_device.actual_gpu_queue_completed:receipt.first_frame_device.webgl2_context_confirmed),"real requested dynamic Three backend completed render, no fixed GLB world");
 // For missing visible assets evidence retain actual screenshot; do not pass or tap.
 if(scope.scene.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||scope.scene.missing.length){const partial=await capture("02-actual-three-hold","actual integrated partial Three "+backend+" HOLD, not playable");receipt.actual_partial_dynamic_render=partial.nonblank;save();throw Error("Actual visible scene coverage HOLD");}
 await page.waitForFunction(()=>{const g=window.__R185.game;return g&&g.host.querySelector(".vc-hold").hidden===true&&!g.nativeFallback;},null,{timeout:30000});
 ck(scope.scene.tevy?.rendered?.some(x=>x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f")&&scope.scene.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&!!scope.scene.lighting,"actual Tevy own keep/current-authorized terrain PBR and directed light, no guessed art");
 const state=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=g.displayedSnapshot;if(!s)throw Error("actual displayed source snapshot absent");const r=g.canvas.getBoundingClientRect();return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,cell_m:s.terrain.cell_m,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_terrain_b64:s.terrain.known_terrain_b64},actors:s.actors,sites:s.sites,stocks:s.stocks,stock_art_current:s.stock_art_current,flags:s.flags,keeps:s.keeps,render:g.evidence,rect:{left:r.left,top:r.top,width:r.width,height:r.height},ui:{hold:g.host.querySelector(".vc-hold").hidden===false,visible:!g.host.hidden,nativeFallback:g.nativeFallback}};});
 const initial=await state();receipt.snapshots.push({label:"actual-three-opening",sample:initial});save();
 // Actual displayed source packet (not separately timed latest bridge frame).
 // New tree receipt describes source world matrices; no synthetic stock IDs.
 const wa=initial.render.currentWoodsArt,sa=initial.stock_art_current;
 const real=new Map(initial.stocks.map(x=>[x.id,x]));
 const authorized=new Map(sa?.rows?.map(x=>[x.id,x])??[]);
 ck(sa?.schema==="vc-r188-current-stock-art/1"&&wa?.status==="PRIVATE_CURRENT_WOODS"&&wa.rendered.length>0&&wa.held.length===0,"actual newly rendered mature woodland from current finite masks");
 ck(wa.rendered.every(x=>{const src=authorized.get(x.stock),p=real.get(x.stock);return src&&p&&src.kind===1&&p.kind===1&&p.left===x.wood_left&&src.cells.length===x.cells&&x.all_source_geometry_inside_actual_mask===true&&x.trees.length===3&&x.trees.every(t=>t.height>=3.15&&t.height<=4.15&&["pine","spruce","beech"].includes(t.species));}),"all rendered three-tree groves match actual authority current positive timber");
 ck(initial.render.staticRows.every(x=>x.kind!=="actual-tevy-current-woods"||real.get(Number(x.id.split(":")[1]))?.kind===1),"never replace existing food or iron");
 receipt.actual_current_woods_opening=true;receipt.actual_current_woods_evidence=wa;save();

 ck(!initial.ui.hold&&initial.ui.visible&&!initial.ui.nativeFallback&&initial.render.actors.length>0&&initial.render.actual_backend===backend,"actual visible R186 Three canvas, current actors, no original renderer fallback");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"real CSS visible command targets >=44");
 const visibleFrame=await capture("02-after-actual-three-opening","actual Tevy current woods integrated Three WebGL2 battle opening");ck(visibleFrame.nonblank&&visibleFrame.canvas_only?.nonblank&&visibleFrame.canvas_only.woodland_nonblank,"actual original screenshot nonblank in DOM hit-tested Three canvas and projected real own keep; HUD-only pixels cannot pass");
 receipt.actual_game_rendered=true;save();
 // Stop here intentionally: earlier R187 direct selection is not qualified.
 receipt.requests=await page.evaluate(()=>window.__R185.requests);receipt.replies=await page.evaluate(()=>window.__R185.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason})));
 const after=await page.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),errors:window.__R185.errors,secure:isSecureContext}));assert.deepEqual(after.local,prior);
 ck(after.secure&&!after.errors.length&&!receipt.errors.length&&receipt.requests.length===0,"actual isolated storage untouched; no new renderer touch or test commands");
 const files=["woodland/scots-pine-lod2.glb","woodland/norway-spruce-lod2.glb","woodland/european-beech-lod2.glb","tevy-decoders/basis_transcoder.js","tevy-decoders/basis_transcoder.wasm","terrain-pbr/meadow_photo.jpg","terrain-pbr/track_photo.jpg","terrain-pbr/court_diff.png","terrain-pbr/court_normal.png","terrain-pbr/court_arm.png"];
 ck(receipt.served.some(r=>r.name==="index.pck"&&r.sha256===pin.pack.sha256)&&receipt.served.some(r=>r.name==="__three/build/three.webgpu.js")&&files.every(f=>receipt.served.some(s=>s.name==="__assets/"+f&&s.sha256===asset.files[f].sha256)),"actual official PCK, Three, three exact original licensed tree files and terrain PBR bytes served");
 receipt.complete=true;receipt.actual_art_only_visible_canvas_verified=true;receipt.original_before_tick=receipt.original_before_state.tick;receipt.new_after_tick=initial.tick;receipt.same_tick_as_native_before=receipt.original_before_tick===receipt.new_after_tick;save();
}catch(e){receipt.errors.push(String(e));receipt.complete=false;try{const p=context?.pages()[0];if(p&&!p.isClosed()){const b=await p.screenshot({scale:"css",timeout:30000});const f="actual-terminal-failure.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,kind:"actual terminal failure, not qualification",unmodified:true});}}catch(e2){receipt.errors.push("failure screenshot: "+String(e2));}save();console.error(e);process.exitCode=1;}finally{if(context)await context.close();await new Promise(r=>server.close(r));}})();
