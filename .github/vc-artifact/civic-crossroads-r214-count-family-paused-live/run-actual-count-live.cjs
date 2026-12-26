"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f)),read=f=>fs.readFileSync(f);
const backend=process.argv[7],viewport=process.argv[8],count=Number(process.argv[9]);assert(backend==="webgl2"&&["568x320","844x390"].includes(viewport)&&[2,6].includes(count));const [W,VH]=viewport.split("x").map(Number);
const [site,assets,threeRoot,chrome,out]=process.argv.slice(2,7).map(p=>path.resolve(p));assert(!fs.existsSync(out));fs.mkdirSync(out);
const D=__dirname,official=J(path.join(D,"actual-official-pin.json")),pin=J(path.join(D,"independent-actual-audit.json")),asset=J(path.join(assets,"verified-assets.json")),catalog=J(path.join(assets,"assembled-catalog.json"));
assert(pin.actual_independent_artifact_pass&&!pin.publish&&!pin.release_ready&&pin.pack.sha256===official.pckSha256&&pin.source_commit===official.sourceCommit&&pin.source_tree===official.sourceTree&&official.actualNativeLifecycleBridgeVerified===true&&official.actualNativeCurrentTevyAuthorityVerified===true&&official.actualNativeCountAware2P6PVerified===true&&!official.actualCountAwareBrowserRendererVerified);
assert(asset.actual_flag_family_source_factory_manifest_sha256==="cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a"&&catalog.actual_flag_family_source_factory_audited===true&&asset.schema==="vc-r185-actual-assets-materialized-v1"&&asset.catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&!asset.public);
assert.equal(J(path.join(threeRoot,"package.json")).version,"0.188.0");assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
const sourceList=["actual-footprint-fit.mjs","actual-topology.mjs","battle-console-count.mjs","bridge-client.mjs","complete-barracks-loader-count.mjs","console-contract-count.mjs","count-aware-scene-authority.mjs","current-barracks-pilot-count.mjs","current-fog-physical.mjs","current-flag-family.mjs","current-terrain-authority.mjs","current-terrain-pbr-r199.mjs","current-terrain-pbr.mjs","current-woods-pilot-count.mjs","current-woods-pilot.mjs","dynamic-battle-scene.mjs","hosted-integrate-count.mjs","keep-envelope-candidate.mjs","live-directed-daylight.mjs","opening-composition.mjs","physical-fog-distance.mjs","same-cell-detail.mjs","tevy-catalog-loader.mjs","tevy-pilot-count.mjs","tevy-pilot.mjs","battle-console.css"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,H(read(path.join(D,f)))]));
const receipt={schema:"vc-r203-actual-private-count-live-v1",private:true,public:false,complete:false,actual_game_rendered:false,requested_backend:backend,actual_backend:null,full_game_release:false,scope:count+"P Timber "+viewport+" actual noArgs current terrain, physical fog, paid-complete model source, true native raw controls",map_count:count,viewport:[W,VH],pck_sha256:pin.pack.sha256,sourcePins,catalog_sha256:asset.catalog_sha256,hosted_chromium_sha256:H(read(chrome)),screenshots:[],anchors:[],checks:[],requests:[],errors:[],snapshots:[],served:[],software_browser_renderer:true,physical_iphone_unverified:true};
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
q.client=installBridge(window,{artDelta:true,onSnapshot:s=>{q.latest=s;q.received++;if(s?.active){q.workerHistory??=[];q.workerHistory.push({session:s.session,tick:s.tick,sequence:s.sequence,workers:s.actors.filter(a=>a.seat===s.seat&&a.kind==="worker").map(a=>({id:a.id,world:a.world,mode:a.mode}))});if(q.workerHistory.length>100)q.workerHistory.shift();}},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;host.attach=cb=>{q.attached++;attach(cb)};
host.art_profile="r190-current-map-art";q.project=worldToLogical;window.__R185=q;`;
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
 const title=require("./raw-original-title-navigation.cjs").makeActualNativeRoute({page,context,out,receipt,save,viewport,hostName:"__R185"});
 try{await title.enterMap({count,version:3,mode:"new"});await title.inspectAuthority(count,3);}finally{await title.dispose();}
 await page.waitForFunction(n=>{const s=window.__R185.client.snapshot;return s?.active&&s.input_allowed&&s.lineage===3&&s.terrain.hex===(n===6)&&s.terrain.width===(n===6?337:197)&&s.terrain.radius===(n===6?168:98)&&s.terrain_art_current?.actual_map_count===n&&s.settlement_authority?.eligible;},count,{timeout:120000});
 ck(await page.evaluate(()=>window.__R185.attached===1&&!window.__R185.errors.length),"actual original Godot bridge attached, Timber V3");
 // Original game shown before. Private new renderer intentionally covers it.
 const capture=async(label,kind)=>{const b=await page.screenshot({scale:"css",timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);const f=label+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});let colors=new Set(),dark=0,light=0,n=0;for(let y=Math.ceil(.28*VH);y<Math.floor(.66*VH);y++)for(let x=Math.ceil(.12*W);x<Math.floor(.88*W);x++){const i=(y*W+x)*4,a=im.data[i],c=im.data[i+1],d=im.data[i+2],l=.2126*a+.7152*c+.0722*d;n++;colors.add(((a>>4)<<8)|((c>>4)<<4)|(d>>4));if(l<8)dark++;if(l>247)light++;}const pixel={colors:colors.size,dark_fraction:dark/n,light_fraction:light/n,nonblank:colors.size>=32&&dark/n<.95&&light/n<.95};receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,dimensions:[W,VH],kind,unmodified:true,actual_field_pixels:pixel});save();return pixel;};
 receipt.original_before_state=await page.evaluate(()=>{const s=window.__R185.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,actors:s.actors};});save();
 await capture("01-before-actual-native","original-actual-godot-opening, before actual native pause");
 const pausedSource=()=>page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,paused:s.paused,input_allowed:s.input_allowed,lifecycle:s.hud.lifecycle_state,view:s.view,actors:s.actors,flags:s.flags,stocks:s.stocks,sites:s.sites,keeps:s.keeps,bank:s.hud.bank,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_b64:s.terrain.known_terrain_b64};});
 const pauseFresh=Date.now();
 const p0=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,v=s.view,c=document.querySelector("canvas#canvas"),r=c.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;const row=s.hud.lifecycle_commands.filter(x=>x.action==="pause"&&x.label==="暫停");if(row.length!==1||!s.input_allowed||s.hud.lifecycle_state!=="battle"||s.paused)throw Error("No exact current original pause control");const [x,y,w,h]=row[0].rect,css=[r.left+(x-vx)*r.width/vw,r.top+(y-vy)*r.height/vh,w*r.width/vw,h*r.height/vh],p=[css[0]+css[2]/2,css[1]+css[3]/2];if(css[2]<=0||css[3]<=0||document.elementFromPoint(...p)!==c)throw Error("Actual original pause hit intercepted");
  window.__R185.originalPauseInput=[];for(const type of ["pointerdown","pointerup"]){c.addEventListener(type,e=>window.__R185.originalPauseInput.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,css:[e.clientX,e.clientY],canvasHit:e.target===c}),{once:true,capture:true});}
 return {session:s.session,sequence:s.sequence,tick:s.tick,row:row[0],css,p};});
 assert(Date.now()-pauseFresh<=10000);
 const originalTapTime=Date.now();await page.touchscreen.tap(...p0.p);
 await page.waitForFunction(o=>{const s=window.__R185.client.snapshot;return s?.session===o.session&&s.active&&s.paused&&!s.input_allowed&&s.hud.lifecycle_state==="paused"&&s.sequence>o.sequence;},p0,{timeout:30000});
 const paused0=await pausedSource(),events=await page.evaluate(()=>window.__R185.originalPauseInput);
 ck(events.length===2&&events.every(e=>e.trusted&&e.pointerType==="touch"&&e.canvasHit&&Math.hypot(...e.css.map((x,i)=>x-p0.p[i]))<2)&&events[0].type==="pointerdown"&&events[1].type==="pointerup","actual original native pause via real trusted touch, no direct bridge command");
 receipt.actual_original_pause={target:p0,actualTapTimeMs:originalTapTime,preScreenshot:receipt.screenshots.at(-1),events,paused0,legacyNativeTarget44css:p0.css[2]>=44&&p0.css[3]>=44};save();
 await capture("01b-before-actual-native-paused","original native actual paused world and native pause modal, matched authoritative tick");
 await page.waitForTimeout(650);
 const frozen=await pausedSource();
 // Native match pause freezes game model/update tick, not necessarily Godot's
 // local AnimationPlayer presentation clock. Retain ALL true visual telemetry
 // in each sampled packet; compare identities, pose roots and authority fields
 // exactly, with only local animation playback telemetry separate.
 const authorityOnly=s=>({...s,sequence:0,actors:s.actors.map(a=>{const {visual,...authority}=a;return authority;})}),frozenKey=s=>JSON.stringify(authorityOnly(s));
 receipt.actual_original_pause.frozenBeforeLoad=frozen;
 receipt.actual_original_pause.visualTelemetrySeparate={source:"actual native AnimationPlayer telemetry, not authoritative model tick",before:paused0.actors.map(a=>({id:a.id,visual:a.visual??null})),frozenBeforeLoad:frozen.actors.map(a=>({id:a.id,visual:a.visual??null}))};save();
 ck(frozenKey(paused0)===frozenKey(frozen),"actual native pause holds model, actor roots, camera, fog, bank and tick before loading");
 await page.addStyleTag({url:origin+"/__new/battle-console.css"});
 await page.evaluate(async({c,base,backend,count})=>{const q=window.__R185,m=await import("/__new/hosted-integrate-count.mjs"),native=document.querySelector("canvas#canvas");if(!native)throw Error("Original native canvas absent");
  const bm=await (await fetch(base+"barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer(),bh=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bm)),v=>v.toString(16).padStart(2,"0")).join("");if(bh!=="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9")throw Error("actual complete barracks source SHA");const ba=await (await fetch(base+"barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  q.game=await m.openActualHostedGame({mapCount:count,barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:bh},barracksIndependentAudit:ba,client:q.client,catalog:c,assetBase:base,nativeCanvas:native,expectedBackend:backend,artProfile:"r190-current-map-webgl2-complete-barracks",tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",onEvidence:e=>{if(e.kind==="ui-routed-request")q.requests.push(e);else if(e.kind==="scene-snapshot")q.latestScene=e;},onError:e=>q.errors.push(String(e))});
 },{c:catalog,base:origin+"/__assets/",backend,count});
 await page.waitForFunction(b=>{const q=window.__R185;return q.game?.evidence?.actual_backend===b||q.errors.length;},backend,{timeout:150000});
 const scope=await page.evaluate(()=>({scene:window.__R185.game?.evidence,errors:window.__R185.errors}));receipt.initial_scene=scope;save();
 receipt.actual_backend=scope.scene?.actual_backend??null;receipt.first_frame_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());save();
 ck(scope.scene?.actual_backend===backend&&scope.scene.actual_world_geometry_loaded===false&&receipt.first_frame_device.actual_backend===backend&&!receipt.first_frame_device.device_lost&&!receipt.first_frame_device.uncaptured_errors.length&&(backend==="webgpu"?receipt.first_frame_device.actual_gpu_queue_completed:receipt.first_frame_device.webgl2_context_confirmed),"real requested dynamic Three backend completed render, no fixed GLB world");
 // For missing visible assets evidence retain actual screenshot; do not pass or tap.
 if(scope.scene.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||scope.scene.missing.length){const partial=await capture("02-actual-three-hold","actual integrated partial Three "+backend+" HOLD, not playable");receipt.actual_partial_dynamic_render=partial.nonblank;save();throw Error("Actual visible scene coverage HOLD");}
 await page.waitForFunction(()=>{const g=window.__R185.game;return g&&g.host.querySelector(".vc-hold").hidden===true&&!g.nativeFallback;},null,{timeout:30000});
 const pausedAfter=await pausedSource();
 ck(frozenKey(paused0)===frozenKey(pausedAfter)&&scope.scene.tick===paused0.tick,"exact same native paused authority survives real Three asset preload");
 receipt.actual_original_pause.pausedAfter=pausedAfter;receipt.actual_original_pause.visualTelemetrySeparate.afterPreload=pausedAfter.actors.map(a=>({id:a.id,visual:a.visual??null}));receipt.actual_original_pause.visualTelemetrySeparate.exactSameVisualPhase=JSON.stringify(receipt.actual_original_pause.visualTelemetrySeparate.before)===JSON.stringify(receipt.actual_original_pause.visualTelemetrySeparate.afterPreload);
 receipt.actual_original_pause.sameStatePreload=true;save();
 await capture("01c-after-actual-three-paused","new actual Three field with pause modal, same authoritative tick; local animation phase separately recorded");
 const resumeProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
 try{const r=await resumeProof.tapButton("lifecycle","resume","actual-preload-resume");
  ck(r.proof.reply.accepted&&r.proof.afterLifecycle==="battle"&&r.after.snapshot.session===paused0.session&&!r.after.snapshot.paused&&r.after.snapshot.input_allowed,"actual new visible resume lifecycle token via real trusted touch");
  receipt.actual_original_pause.resume=r.proof;save();}finally{await resumeProof.dispose();}
 await page.waitForFunction(o=>{const q=window.__R185,s=q.client.snapshot,g=q.game;return s?.active&&s.session===o.session&&!s.paused&&s.input_allowed&&s.tick>o.tick&&g?.displayedSnapshot?.tick>=o.tick&&g.evidence?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!g.nativeFallback;},paused0,{timeout:45000});
 ck(scope.scene.explicitMapCount===count&&scope.scene.actualHex===(count===6)&&scope.scene.tevy?.rendered?.some(x=>x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f"&&x.actual_current_occupied_cells===(count===6?60:81))&&scope.scene.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&scope.scene.currentTerrainArt.per_cell_weighted_source_detail&&scope.scene.currentTerrainArt.weighted_source_samples===(count===6?7:9)&&!!scope.scene.lighting,"actual count-qualified source keep and current terrain PBR, no guessed art");
 const state=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=g.displayedSnapshot;if(!s)throw Error("actual displayed source snapshot absent");const r=g.canvas.getBoundingClientRect();return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,cell_m:s.terrain.cell_m,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_terrain_b64:s.terrain.known_terrain_b64},actors:s.actors,sites:s.sites,stocks:s.stocks,stock_art_current:s.stock_art_current,flags:s.flags,keeps:s.keeps,render:g.evidence,rect:{left:r.left,top:r.top,width:r.width,height:r.height},ui:{hold:g.host.querySelector(".vc-hold").hidden===false,visible:!g.host.hidden,nativeFallback:g.nativeFallback}};});
 const initial=await state();receipt.snapshots.push({label:"actual-three-opening",sample:initial});save();
 const wa=initial.render.currentWoodsArt,sa=initial.stock_art_current,auth=new Map(sa?.rows?.map(r=>[r.id,r])??[]),actual=new Map(initial.stocks.map(r=>[r.id,r]));
 ck(initial.render.currentPhysicalFog?.status==="PRIVATE_ACTUAL_COUNT_PHYSICAL_NEUTRAL_FOG"&&initial.render.currentPhysicalFog.unknown_geography_rendered===false&&initial.render.currentPhysicalFog.source_visibility_unchanged,"actual layered physical inward fog and no hidden geometry");
 ck(wa?.status==="PRIVATE_CURRENT_WOODS"&&wa.rendered.length>0&&wa.held.length===0&&wa.rendered.every(x=>{const a=auth.get(x.stock),b=actual.get(x.stock);return a&&b&&a.kind===1&&b.kind===1&&b.left===x.wood_left&&a.cells.length===x.cells&&x.all_source_geometry_inside_actual_mask===true&&x.trees.length===(count===6?2:3)}),"actual new mature woodland only from true finite authorized full current stock");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host,d=h.querySelector(".vc-deck").getBoundingClientRect();return d.width===0&&d.height===0;}),"actual compact HUD empty deck no field cover");
 receipt.actual_combined_opening_verified=true;save();
 ck(!initial.ui.hold&&initial.ui.visible&&!initial.ui.nativeFallback&&initial.render.actors.length>0&&initial.render.actual_backend===backend,"actual visible R186 Three canvas, current actors, no original renderer fallback");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"real CSS visible command targets >=44");
 ck((await capture("02-after-actual-three-opening","actual Tevy current art integrated Three "+backend+" battle opening")).nonblank,"actual central gameplay screenshot nonblank");
 receipt.actual_game_rendered=true;save();
 // Exact current rendered worker selection, preserving the native nearest actor rule.
 // Keep actual raw DOM touch/accepted native request and actor id strict.
 const planTarget=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=q.client.snapshot,d=g.displayedSnapshot,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  if(!d||d.session!==s.session||JSON.stringify(d.view)!==JSON.stringify(v)||!s.input_allowed||s.hud.selected.length)throw Error("No current unselected displayed native view");
  const project=(m,a)=>q.project(m.view,[a.world[0],a.world[1]+.52,a.world[2]]);
  const screen=p=>[Math.round(r.left+(p[0]-vx)*r.width/vw),Math.round(r.top+(p[1]-vy)*r.height/vh)];
  const logical=p=>[vx+(p[0]-r.left)*vw/r.width,vy+(p[1]-r.top)*vh/r.height];
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const distance=(a,b)=>Math.hypot(...a.map((n,i)=>n-b[i]));
  const rows=[];const history=q.workerHistory??[];
  for(const a of s.actors){if(a.seat!==s.seat||a.kind!=="worker"||!g.evidence.actors.some(z=>z.id===a.id))continue;
   const prev=d.actors.find(z=>z.id===a.id);if(!prev)continue;
   const native=project(s,a),display=project(d,prev),p=screen(native),at=logical(p),drift=distance(native,display),margin=Math.min(...s.actors.filter(z=>z.id!==a.id).map(z=>distance(project(s,z),at)),...d.actors.filter(z=>z.id!==a.id).map(z=>distance(project(d,z),at)));
   if(drift>2||distance(native,at)>2||margin<12||blocked(at)||document.elementFromPoint(...p)!==g.canvas)continue;
   const stable=[];for(let i=history.length-1;i>=0;i--){const sample=history[i],w=sample.workers.find(w=>w.id===a.id);if(sample.session!==s.session||!w||distance(w.world,a.world)>.025)break;stable.push({tick:sample.tick,sequence:sample.sequence,world:w.world,mode:w.mode});}
   const heldTicks=stable.length?s.tick-stable[stable.length-1].tick:0;
   const stationary=a.mode==="idle"||heldTicks>=8&&new Set(stable.map(w=>w.tick)).size>=3;
   rows.push({id:a.id,p,logical:at,native,display,drift,margin,mode:a.mode,stationary,heldTicks,stableSamples:[...stable.slice(0,11),...stable.slice(-1)],session:s.session,sequence:s.sequence,displayedSequence:d.sequence,tick:s.tick,requestCount:q.requests.length,replyCount:q.replies.length,eventCount:q.inputTrace?.length??0});}
  rows.sort((a,b)=>Number(b.stationary)-Number(a.stationary)||b.heldTicks-a.heldTicks||b.margin-a.margin||a.drift-b.drift||a.id-b.id);
  if(!rows.length)throw Error("No unambiguous current-rendered worker; never tap overlapping actors");
  // Observe native/traced selection at the actual pointer events, not a simulated input.
  if(!q.inputTrace){q.inputTrace=[];
  const observed=e=>{const fresh=q.client.snapshot,shown=g.displayedSnapshot,css=[e.clientX,e.clientY],at=[fresh.view.logical_rect[0]+(css[0]-g.canvas.getBoundingClientRect().left)*fresh.view.logical_rect[2]/g.canvas.getBoundingClientRect().width,fresh.view.logical_rect[1]+(css[1]-g.canvas.getBoundingClientRect().top)*fresh.view.logical_rect[3]/g.canvas.getBoundingClientRect().height];q.inputTrace.push({event:e.type,trusted:e.isTrusted,pointerType:e.pointerType,css,at,canvasHit:e.target===g.canvas,session:fresh.session,sequence:fresh.sequence,shownSequence:shown?.sequence,tick:fresh.tick,selected:fresh.hud.selected.slice(),actors:fresh.actors.map(a=>({id:a.id,seat:a.seat,kind:a.kind,distance:distance(project(fresh,a),at),world:a.world})).sort((a,b)=>a.distance-b.distance).slice(0,4)});if(q.inputTrace.length>50)q.inputTrace.shift();};
  for(const type of ["pointerdown","pointerup","pointercancel"])g.canvas.addEventListener(type,observed,{capture:true});}
  return {...rows[0],candidateCount:rows.length};
 });
 let target=null;receipt.actual_selection_attempts=[];let picked=false;
 for(let attempt=0;attempt<3;attempt++){
  const preTime=Date.now();await capture("selection-pre-"+(attempt+1),"actual current rendered pre-selection");const captured=Date.now();target=await planTarget();assert(Date.now()-captured<=10000);receipt.actual_selection_target=target;const record={attempt:attempt+1,target};receipt.actual_selection_attempts.push(record);save();
  await page.touchscreen.tap(...target.p);
  // Wait for exact accepted raw request reply, not merely selection. A native
  // accepted empty-ground no-op can be retried from a new actual snapshot.
  await page.waitForFunction(t=>{const q=window.__R185;return q.requests.slice(t.requestCount).some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-t.logical[i]))<2&&q.replies.slice(t.replyCount).some(p=>p.request_id===r.request_id&&p.session===t.session));},target,{timeout:30000,polling:100});
  record.trace=await page.evaluate(t=>{const q=window.__R185,r=q.requests.slice(t.requestCount).find(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-t.logical[i]))<2),p=q.replies.slice(t.replyCount).find(p=>p.request_id===r?.request_id&&p.session===t.session),events=q.inputTrace.slice(t.eventCount).filter(e=>e.trusted&&e.pointerType==="touch"&&e.canvasHit&&Math.hypot(...e.at.map((v,i)=>v-t.logical[i]))<2),e=events.find(e=>e.event==="pointerup"),down=events.find(e=>e.event==="pointerdown");return {request:r,down,reply:p&&{request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot.hud.selected,sequence:p.snapshot.sequence,tick:p.snapshot.tick,facility:p.snapshot.hud.facility,pending:p.snapshot.hud.pending},event:e,current:{selected:q.client.snapshot.hud.selected,session:q.client.snapshot.session,facility:q.client.snapshot.hud.facility,pending:q.client.snapshot.hud.pending}}},target);save();
  const t=record.trace;ck(t.request?.request_id===t.reply?.request_id&&t.reply?.accepted&&t.event?.trusted&&t.event.pointerType==="touch"&&t.event.canvasHit,"actual adaptive trusted raw native routed attempt "+(attempt+1));
  // Actual physical point selects whoever is truly visible at that point
  // on both trusted pointer events. If a moving worker enters the point,
  // retain original planned identity separately; never claim it was selected.
  const d=t.down,u=t.event,down=d?.actors?.[0],up=u?.actors?.[0];
  const exactCurrent=!!(d?.trusted&&u?.trusted&&d.pointerType==="touch"&&u.pointerType==="touch"&&d.canvasHit&&u.canvasHit&&d.shownSequence===d.sequence&&u.shownSequence===u.sequence&&d.session===target.session&&u.session===target.session&&down?.id===up?.id&&up?.seat===0&&up?.kind==="worker"&&down.distance<=2&&up.distance<=2&&(d.actors[1]?.distance??Infinity)>=12&&(u.actors[1]?.distance??Infinity)>=12&&t.reply.selected.length===1&&t.reply.selected[0]===up.id&&t.current.selected.length===1&&t.current.selected[0]===up.id&&t.current.session===target.session);
  if(exactCurrent){const chosen=up.id;record.actualContemporaneousTarget={id:chosen,originalPlannedId:target.id,changedFromPlan:chosen!==target.id,downSequence:d.sequence,upSequence:u.sequence,downDistance:down.distance,upDistance:up.distance,nearestRunnersUp:[d.actors[1]?.distance??null,u.actors[1]?.distance??null]};target={...target,id:chosen,originalPlannedId:target.id,actualContemporaneousTarget:record.actualContemporaneousTarget};receipt.actual_selection_target=target;picked=true;save();break;}
  // Only a proven accepted empty selection no-op may permit another real tap.
  // Never retry a different selected actor, facility, pending paid command,
  // stale session/rejected bridge, or uncertain input.
  if(t.reply.selected.length||t.current.selected.length||t.reply.facility!==-1||t.current.facility!==-1||t.reply.pending||t.current.pending||t.current.session!==target.session)throw Error("Actual non-empty or stale unexpected selection; no retry");
  if(t.event.actors[0]?.id!==target.id||t.event.actors[0].distance<=22)throw Error("Actual target miss not explained by proven moving actor outside native nearest 22px");
  ck(true,"actual moving worker left native hit radius; proven empty no-op only");
 }
 ck(picked,"actual exact contemporaneous worker selected by accepted trusted native touch");
 receipt.actual_selection_trace=await page.evaluate(()=>{const q=window.__R185;return {events:q.inputTrace,requests:q.requests,replies:q.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence})),errors:q.errors,selected:q.client.snapshot.hud.selected};});save();
 await page.waitForFunction(t=>{const q=window.__R185,g=q.game,d=g.displayedSnapshot;return d?.session===t.session&&d.hud.selected.includes(t.id)&&g.evidence?.sequence===d.sequence&&!g.nativeFallback;},target,{timeout:30000,polling:100});
 const selected=await state();receipt.snapshots.push({label:"actual-three-selected",target,sample:selected});save();ck(selected.hud.selected.includes(target.id),"real DOM Three touchscreen selects actual native actor");
 await capture("03-actual-three-selected","actual native selection via new touchscreen canvas");
 await capture("move-pre-actual","actual current rendered pre-move");const moveCaptureTime=Date.now();
 const move=await page.evaluate(id=>{
  const q=window.__R185,g=q.game,s=q.client.snapshot,shown=g.displayedSnapshot,v=s.view,t=s.terrain,r=g.canvas.getBoundingClientRect(),a=s.actors.find(a=>a.id===id),[vx,vy,vw,vh]=v.logical_rect,m=t.cell_m;
  if(!a||a.seat!==s.seat||a.kind!=="worker"||!s.hud.selected.includes(id)||!shown?.hud.selected.includes(id)||shown.session!==s.session||JSON.stringify(shown.view)!==JSON.stringify(v)||s.hud.pending||s.hud.facility!==-1)throw Error("actual selected worker/current visual unavailable");
  const j=c=>(c[1]+t.radius)*t.width+c[0]+t.radius,key=c=>c.join(","),distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),cheb=(a,b)=>{const x=a[0]-b[0],z=a[1]-b[1];return Math.max(Math.abs(x),Math.abs(z),t.hex?Math.abs(x+z):0);},world=(x,z,y=0)=>[m*(x+(t.hex?.5*z:0)),y,m*(t.hex?Math.sqrt(3)*.5*z:z)];
  const authority=s.settlement_authority;
  if(!authority?.eligible||!Array.isArray(authority.rows))throw Error("actual current full settlement authority unavailable");
  const rows=authority.rows.filter(x=>x.complete&&Array.isArray(x.cells)&&x.cells.length&&x.cells.every(c=>t.current[j(c)]));
  const keepRows=s.keeps.filter(k=>k.alive).map(k=>{const row=rows.find(x=>x.key==="keep:"+k.id);if(!row)throw Error("visible keep has no full current footprint authority");return {id:"keep:"+k.id,cell:k.cell,cells:row.cells};});
  const siteRows=s.sites.map(x=>({id:"site:"+x.id,cell:x.cell,cells:x.footprint}));
  if(siteRows.some(x=>!Array.isArray(x.cells)||!x.cells.length))throw Error("actual site footprint missing");
  // Fixture-only conservative no-touch margins, NOT gameplay placement rules.
  // Native keep ray_hit uses a segment ground-ray*8m -> ground. Exclude
  // projected full current footprint prism y=0..8m, pad by two cells and
  // 24 logical px; also keep center ≥12 cells away. No roof/anchor-only tap.
  const prism=(cells,pad,height)=>{const xs=cells.map(c=>c[0]),zs=cells.map(c=>c[1]),x0=Math.min(...xs)-pad,x1=Math.max(...xs)+pad,z0=Math.min(...zs)-pad,z1=Math.max(...zs)+pad,pts=[];
   for(const x of [x0,x1])for(const z of [z0,z1])for(const y of [0,height])pts.push(q.project(v,world(x,z,y)));
   return [Math.min(...pts.map(p=>p[0]))-24,Math.min(...pts.map(p=>p[1]))-24,Math.max(...pts.map(p=>p[0]))+24,Math.max(...pts.map(p=>p[1]))+24];};
  const structures=[...keepRows,...siteRows].map(x=>({...x,bounds:prism(x.cells,2.5,8)}));
  const stockArt=s.stock_art_current?.rows??[],stockRows=s.stocks.filter(x=>x.left>0).map(x=>{const wood=stockArt.find(y=>y.id===x.id&&y.kind===1);const cells=wood?.cells?.length?wood.cells:[x.cell];return {id:"stock:"+x.id,cell:x.cell,cells,bounds:prism(cells,wood?1.5:3.5,6),true_current_wood_mask:!!wood};});
  const occupied=new Set([...structures,...stockRows].flatMap(x=>x.cells.map(key)).concat([...s.actors,...s.flags].map(x=>key(x.cell))));
  const pointIn=(p,b)=>p[0]>=b[0]&&p[0]<=b[2]&&p[1]>=b[1]&&p[1]<=b[3];
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const candidates=[];
  for(let dz=-14;dz<=14;dz++)for(let dx=-14;dx<=14;dx++){
   const rad=t.hex?Math.max(Math.abs(dx),Math.abs(dz),Math.abs(dx+dz)):Math.hypot(dx,dz);if(rad<3||rad>14)continue;
   const cell=[a.cell[0]+dx,a.cell[1]+dz],i=j(cell);if(cheb(cell,[0,0])>=t.radius||occupied.has(key(cell))||!t.current[i]||!t.explored[i]||t.known[i]!==1)continue;
   if(keepRows.some(k=>cheb(cell,k.cell)<12)||structures.some(x=>x.cells.some(c=>cheb(c,cell)<3))||stockRows.some(x=>x.cells.some(c=>cheb(c,cell)<4)))continue;
   const logical0=q.project(v,world(...cell)),css=[Math.round(r.left+(logical0[0]-vx)*r.width/vw),Math.round(r.top+(logical0[1]-vy)*r.height/vh)],logical=[vx+(css[0]-r.left)*vw/r.width,vy+(css[1]-r.top)*vh/r.height];
   if(distance(logical,logical0)>2||document.elementFromPoint(...css)!==g.canvas||blocked(logical)||logical[1]>vy+vh*.75)continue;
   if([...structures,...stockRows].some(x=>pointIn(logical,x.bounds)))continue;
   const actorMargin=Math.min(...s.actors.map(z=>distance(q.project(v,[z.world[0],z.world[1]+.52,z.world[2]]),logical)));
   if(actorMargin<22)continue;
   const structureMargin=Math.min(...structures.map(x=>Math.min(...x.cells.map(c=>cheb(c,cell))))),stockMargin=Math.min(...stockRows.map(x=>Math.min(...x.cells.map(c=>cheb(c,cell)))));
   candidates.push({id,cell,p:css,logical,oldWorld:a.world,session:s.session,sequence:s.sequence,tick:s.tick,actorMargin,structureMargin,stockMargin,distanceCells:rad,requestCount:q.requests.length,replyCount:q.replies.length,eventCount:q.inputTrace?.length??0});
  }
  // Prefer reachable near points first; all excluded conservative shells remain fixed. Native owns pathfinding.
  candidates.sort((a,b)=>a.distanceCells-b.distanceCells||b.actorMargin-a.actorMargin||b.structureMargin-a.structureMargin);
  if(!candidates.length)throw Error("No actual current clear destination outside all true structure footprints, roof pick prisms, resource masks and actor halos; never tap a keep/stock as a move");
  return {...candidates[0],candidateCount:candidates.length,structureGuards:structures.map(x=>({id:x.id,cell:x.cell,cells:x.cells,bounds:x.bounds})),stockGuards:stockRows.map(x=>({id:x.id,cell:x.cell,cells:x.cells,bounds:x.bounds,true_current_wood_mask:x.true_current_wood_mask}))};
 },target.id);
 receipt.actual_move_target=move;save();assert(Date.now()-moveCaptureTime<=10000);
 await page.touchscreen.tap(...move.p);
 // Actual native movement acceptance must be observed before waiting for its
 // final destination. A slow hosted software renderer is not an input fault.
 await page.waitForFunction(m=>{const q=window.__R185;return q.requests.slice(m.requestCount).some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-m.logical[i]))<2&&q.replies.slice(m.replyCount).some(p=>p.request_id===r.request_id&&p.session===m.session));},move,{timeout:30000,polling:100});
 receipt.actual_move_acceptance=await page.evaluate(m=>{const q=window.__R185,r=q.requests.slice(m.requestCount).find(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-m.logical[i]))<2),p=q.replies.slice(m.replyCount).find(p=>p.request_id===r?.request_id&&p.session===m.session),e=q.inputTrace.slice(m.eventCount).find(e=>e.event==="pointerup"&&e.trusted&&e.pointerType==="touch"&&e.canvasHit&&Math.hypot(...e.at.map((v,i)=>v-m.logical[i]))<2),a=p?.snapshot?.actors?.find(a=>a.id===m.id);return {request:r,reply:p&&{request_id:p.request_id,accepted:p.accepted,reason:p.reason,session:p.session,selected:p.snapshot.hud.selected,status:p.snapshot.hud.status,tick:p.snapshot.tick,sequence:p.snapshot.sequence,actor:a},event:e};},move);save();
 const ma=receipt.actual_move_acceptance;ck(ma.request?.request_id===ma.reply?.request_id&&ma.reply?.accepted&&ma.reply.reason==="routed_native_input"&&ma.reply.selected.includes(move.id)&&ma.reply.status==="已落移動指令。"&&ma.reply.actor?.mode==="move"&&ma.event?.trusted&&ma.event.pointerType==="touch"&&ma.event.canvasHit,"actual trusted direct move routed and native actor acknowledged ordinary move");
 // Host may run far below real-time. Bound the wall time and also require
 // actual observable progress; no arbitrary pass from status, screenshot,
 // an unfinished movement, or a changed/coerced game simulation.
 const started=Date.now(),deadline=started+180000;
 receipt.actual_move_progress=[];let closest=Infinity,lastProgress=started,lastTick=ma.reply.tick,arrived=false;
 while(Date.now()<deadline){
  const remaining=deadline-Date.now();let timer;
  const q0=await Promise.race([page.evaluate(m=>{const q=window.__R185,s=q.client.snapshot,g=q.game,shown=g.displayedSnapshot,a=s.actors.find(a=>a.id===m.id),z=g.evidence?.actors.find(a=>a.id===m.id),b=shown?.actors?.find(a=>a.id===m.id);return {session:s.session,active:s.active,tick:s.tick,sequence:s.sequence,selected:s.hud.selected,status:s.hud.status,actor:a&&{id:a.id,cell:a.cell,world:a.world,mode:a.mode},shown:shown&&{session:shown.session,sequence:shown.sequence,selected:shown.hud.selected,cell:b?.cell,world:b?.world,mode:b?.mode},render:g.evidence&&{sequence:g.evidence.sequence,position:z?.position,status:g.evidence.status,missing:g.evidence.missing,backend:g.evidence.actual_backend,nativeFallback:g.nativeFallback}};},move),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error("Actual current move evaluation exceeded hard 180s deadline")),remaining))]).finally(()=>clearTimeout(timer));
  q0.atMs=Date.now();const a=q0.actor;receipt.actual_move_progress.push(q0);save();
  if(!q0.active||q0.session!==move.session||!a||!q0.selected.includes(move.id)||q0.render?.nativeFallback||q0.render?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||q0.render?.missing?.length)throw Error("Actual selected mover/current rendered authority changed");
  const dx=a.cell[0]-move.cell[0],dz=a.cell[1]-move.cell[1],dist=count===6?Math.hypot(dx+.5*dz,Math.sqrt(3)*.5*dz):Math.hypot(dx,dz);
  if(dist<closest-.01){closest=dist;lastProgress=q0.atMs;lastTick=q0.tick;}
  const actualArrival=dist===0&&Math.hypot(...a.world.map((n,i)=>n-move.oldWorld[i]))>.4;
  const shownArrival=q0.shown?.session===move.session&&q0.shown.selected.includes(move.id)&&q0.shown.cell?.join(",")===move.cell.join(",")&&q0.render?.sequence===q0.shown.sequence&&q0.render.position?.every((n,i)=>Math.abs(n-a.world[i])<.08);
  if(actualArrival&&shownArrival){arrived=true;break;}
  if(!actualArrival&&a.mode!=="move")throw Error("Actual mover stopped before intended destination");
  if(!actualArrival&&(q0.atMs-lastProgress>75000||q0.tick-lastTick>50))throw Error("Actual mover ceased measured progress; no indefinite wait");
  await new Promise(r=>setTimeout(r,Math.min(1000,Math.max(0,deadline-Date.now()))));
 }
 ck(arrived,"actual exact requested destination reached in native model and aligned displayed Three actor; bounded progress-only wait");
 const moved=await state();receipt.snapshots.push({label:"actual-three-direct-moved",move,sample:moved});save();ck(true,"actual touch destination physically moves native model and actual Three role transform");
 await capture("04-actual-three-direct-moved","actual directly moved role and game field");receipt.actual_opening_and_direct_move_verified=true;save();
 await capture("pinch-pre-actual","actual current rendered pre-pinch");const pinchCaptureTime=Date.now();
 const pinchStart=await page.evaluate(()=>{const q=window.__R185,g=q.game,r=g.canvas.getBoundingClientRect(),s=q.client.snapshot;const x=r.left+r.width*.50,y=r.top+r.height*.44,d=Math.max(22,r.width*.038);const points=[[x-d,y],[x+d,y],[x-d*1.15+5,y+5],[x+d*1.15+5,y+5],[x-d*1.5+12,y+10],[x+d*1.5+12,y+10]];if(points.some(p=>document.elementFromPoint(...p)!==g.canvas))throw Error("Actual central two-finger canvas hit unavailable");return {points,oldFocus:s.view.focus,oldSize:s.view.orthographic_size,basis:s.view.basis,requestCount:q.requests.length};});
 assert(Date.now()-pinchCaptureTime<=10000);const cdp=await context.newCDPSession(page);const points=(i)=>pinchStart.points.slice(i,i+2).map((p,j)=>({x:p[0],y:p[1],id:j+1,radiusX:2,radiusY:2,force:1}));
 await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:points(0)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(2)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(4)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});await cdp.detach();
 await page.waitForFunction(o=>{const q=window.__R185,s=q.client.snapshot,g=q.game,rows=q.requests.slice(o.requestCount);return s.view.orthographic_size<o.oldSize-.01&&Math.hypot(...s.view.focus.map((n,i)=>n-o.oldFocus[i]))>.05&&JSON.stringify(s.view.basis)===JSON.stringify(o.basis)&&rows.some(r=>r.type==="pinch-pan"&&q.replies.some(p=>p.request_id===r.request_id&&p.accepted))&&!rows.some(r=>r.type==="box"||r.type==="tap")&&g.displayedSnapshot?.view.orthographic_size===s.view.orthographic_size&&!g.nativeFallback;},pinchStart,{timeout:30000});
 const cameraState=await state();receipt.snapshots.push({label:"actual-three-pinch-pan-zoom",pinchStart,sample:cameraState});save();ck(cameraState.render.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!cameraState.ui.hold&&cameraState.ui.visible,"actual two-finger pan/zoom keeps real scene and UI available");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"after actual pan/zoom visible controls retain 44 CSS pixels");
 await capture("05-actual-three-camera-pan-zoom","actual two-finger pan/zoom new field");receipt.actual_camera_pan_zoom_verified=true;save();

 // Optional arm/cancel only, before one-finger group selection while actual
 // R192 worker remains selected. No ground placement or paid building claim.
 if(process.env.VC_R203_ARM_CANCEL==="1"){
  const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
  try{await require("./raw-paid-arm-cancel.cjs").armCancel({page,hostName:"__R185",proof:rawProof,out,receipt,save,mapCount:count});}finally{await rawProof.dispose();}
 }
 // Single finger range selection uses actual current worker projections and actual
 // DOM canvas hit-tests. No fixed screen coordinates or direct bridge command.
 const pair=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  const actors=s.actors.filter(a=>a.seat===s.seat&&a.kind==="worker"&&g.evidence.actors.some(z=>z.id===a.id));
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const rows=actors.map(a=>({id:a.id,p:q.project(v,[a.world[0],a.world[1]+.45,a.world[2]])}));
  for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
   const u=rows[i],z=rows[j],a=[Math.min(u.p[0],z.p[0])-12,Math.min(u.p[1],z.p[1])-12],b=[Math.max(u.p[0],z.p[0])+12,Math.max(u.p[1],z.p[1])+12];
   const steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b];
   if(steps.every(p=>!blocked(p)&&document.elementFromPoint(r.left+(p[0]-vx)*r.width/vw,r.top+(p[1]-vy)*r.height/vh)===g.canvas))return [u.id,z.id];
  }throw Error("No lawful current two-worker range rectangle; preserve actual screenshot HOLD");
 });
 const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
 try{const box=await rawProof.boxSelect(pair);ck(pair.every(id=>box.after.snapshot.hud.selected.includes(id)),"actual raw single-finger range selection includes actual own workers");receipt.actual_box_selection_verified=true;save();await capture("06-actual-three-box-selected","actual new renderer native rectangle group selection");}finally{await rawProof.dispose();}
 // Optional independent paid-save fixture only after admitted opening/raw input.
 if(process.env.VC_R203_LIFECYCLE==="1"){
  const {makeLiveRawProof}=require("./live-raw-input-proof.cjs"),{runActualSaveCycle}=require("./live-save-cycle.cjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
  const proof=makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
  try{await runActualSaveCycle({page,hostName:"__R185",proof,n:count,version:3,inspectVersion,out,receipt,save});}finally{await proof.dispose();}
 }
 receipt.requests=await page.evaluate(()=>window.__R185.requests);receipt.replies=await page.evaluate(()=>window.__R185.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason})));
 const after=await page.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),errors:window.__R185.errors,secure:isSecureContext}));if(process.env.VC_R203_LIFECYCLE!=="1"&&process.env.VC_R203_ARM_CANCEL!=="1")assert.deepEqual(after.local,prior);else assert(receipt.actualSaveCycle?.confirmed&&receipt.actualSaveCycle?.cancelNoWrite&&receipt.actualSaveCycle?.unsavedResumeNoRewrite);ck(after.secure&&!after.errors.length&&!receipt.errors.length,"actual disposable storage unchanged except explicit actual typed Save lifecycle; secure and no page/bridge errors");
 ck(receipt.served.some(r=>r.name==="index.pck"&&r.sha256===pin.pack.sha256)&&receipt.served.some(r=>r.name==="__three/build/three.webgpu.js")&&catalog.roles.every(r=>receipt.served.some(s=>s.name==="__assets/"+r.file&&s.sha256===r.sha256))&&["tevy/castle-keep-lod1.glb","tevy/timber-frame-house-lod1.glb","tevy/bakers-awning-stall-lod1.glb","tevy-decoders/basis_transcoder.js","tevy-decoders/basis_transcoder.wasm","terrain-pbr/meadow_photo.jpg","terrain-pbr/track_photo.jpg","terrain-pbr/court_diff.png","terrain-pbr/court_normal.png","terrain-pbr/court_arm.png","terrain-pbr/stone-keep-compound_grass_normal.jpg","terrain-pbr/stone-keep-compound_earth_normal.jpg","woodland/scots-pine-lod2.glb","woodland/norway-spruce-lod2.glb","woodland/european-beech-lod2.glb"].every(f=>receipt.served.some(s=>s.name==="__assets/"+f&&s.sha256===asset.files[f].sha256)),"actual official PCK, Three modules, exact real roles/Tevy PBR source bytes served");
 receipt.complete=true;receipt.actual_opening_and_direct_move_verified=true;receipt.actual_live_count_scope=true;receipt.actual_live_paid_build_complete=false;receipt.actual_live_paid_training_complete=false;receipt.actual_cold_continue_complete=false;save();
}catch(e){receipt.errors.push(String(e));receipt.complete=false;try{const p=context?.pages()[0];if(p&&!p.isClosed()){try{receipt.actual_terminal_input_trace=await p.evaluate(()=>{const q=window.__R185;if(!q)return null;const s=q.client?.snapshot;return {events:q.inputTrace??[],requests:q.requests??[],replies:(q.replies??[]).map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence})),errors:q.errors??[],current:s?{session:s.session,sequence:s.sequence,tick:s.tick,selected:s.hud?.selected,status:s.hud?.status,input_allowed:s.input_allowed,actors:s.actors}:null};});save();}catch(traceError){receipt.actual_terminal_trace_error=String(traceError);save();}const b=await p.screenshot({scale:"css",timeout:30000});const f="actual-terminal-failure.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,kind:"actual terminal failure, not qualification",unmodified:true});}}catch(e2){receipt.errors.push("failure screenshot: "+String(e2));}save();console.error(e);process.exitCode=1;}finally{
 const deadline=(p,ms,label)=>{let t;return Promise.race([p,new Promise((_,reject)=>t=setTimeout(()=>reject(Error(label)),ms))]).finally(()=>clearTimeout(t));};
 try{if(context)await deadline(context.close(),15000,"actual browser context close deadline");}
 catch(e){receipt.errors.push(String(e));receipt.complete=false;process.exitCode=1;save();}
 try{server.closeAllConnections?.();await deadline(new Promise(r=>server.close(()=>r())),5000,"actual server close deadline");}
 catch(e){receipt.errors.push(String(e));receipt.complete=false;process.exitCode=1;save();}
 if(process.exitCode===1)process.exit(1);
}})();
