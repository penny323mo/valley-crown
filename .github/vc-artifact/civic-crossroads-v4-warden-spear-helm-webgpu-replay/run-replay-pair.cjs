"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {createRequire}=require("node:module");
const [M,P,O,chrome]=process.argv.slice(2,6).map(x=>path.resolve(x));const arm=process.argv[6];assert(["old","new"].includes(arm));
const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex"),row=b=>({bytes:b.length,sha256:H(b)});
assert(!fs.existsSync(O));fs.mkdirSync(O,{recursive:true});
const T=path.join(M,"transfer"),R=createRequire(path.join(T,"package.json")),{chromium}=R("playwright"),{PNG}=R("pngjs"),assets=path.join(T,"assets"),source=path.join(M,"replay-"+arm),three=path.join(T,"node_modules/three");
const raw=fs.readFileSync(path.join(P,"actual-v4-native-paid-spear-close-packet.json")),aud=fs.readFileSync(path.join(P,"independent-native-close-audit.json")),a=JSON.parse(aud),s=JSON.parse(raw);
const pin=J(path.join(M,"actual-native-replay-pins.json")),manifest=J(path.join(M,"pair-runtime-manifest.json"));
assert(pin.actual_native_full_packet_sha256===H(raw)&&pin.actual_native_full_packet_bytes===raw.length&&pin.independent_native_audit_sha256===H(aud)&&a.actual_native_stage_pass===true&&a.actual_native_camera_not_synthetic===true&&a.actual_native_raw_browser_touch===false&&a.actual_webgpu_rendered===false&&!a.public);
assert(s.paused&&!s.input_allowed&&s.lineage===4&&s.tick===a.actual_native_frozen_tick&&s.sequence===a.actual_native_frozen_sequence&&s.view.orthographic_size===12);
const actor=s.actors.find(x=>x.id===a.actual_native_current_paid_spear_id&&x.kind==="spear"&&x.team===0&&x.seat===0);assert(actor&&actor.mode==="idle"&&actor.visual.clip==="idle"&&actor.id!==8&&JSON.stringify(a.actual_native_paid_fee)==="[30,20,0]");
const originalCat=fs.readFileSync(path.join(assets,"assembled-catalog.json")),pins=J(path.join(assets,"verified-assets.json"));assert(H(originalCat)===pins.catalog_sha256&&pins.tevy_licensed_cc0_actual_cpu_decode&&pins.current_woods_source_verified&&!pins.public);
const roleProof=J(path.join(M,"private-warden-role-materialization.json")),candidateCat=fs.readFileSync(path.join(M,"candidate-assembled-catalog.json")),candidateGLB=fs.readFileSync(path.join(M,"candidate-warden-spear.glb"));
assert.deepEqual(row(originalCat),roleProof.original_catalog);assert.deepEqual(row(candidateCat),roleProof.candidate_catalog);assert.deepEqual(row(candidateGLB),roleProof.candidate_glb);assert(roleProof.source_role_sha256==="10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293"&&roleProof.candidate_glb.sha256==="6bf2b4d3dc0a4346f74b9b9a13031dd8cf4ab2cc8124e7a150b804a4938871bb"&&roleProof.only_exact_role_row_changed&&!roleProof.public);
const catRaw=arm==="new"?candidateCat:originalCat;
const receipt={schema:"vc-private-native-v4-paid-spear-close-webgpu-visual/1",arm,private:true,public:false,playable:false,live_gameplay:false,actual_native_camera:true,actual_native_replay_only:true,actual_native_raw_browser_touch:false,actual_renderer_pass:false,packet:row(raw),audit:row(aud),tick:s.tick,sequence:s.sequence,session:s.session,view:s.view,native_actor:actor,private_role_materialization:roleProof,errors:[],served:[],screenshots:[]};const save=()=>fs.writeFileSync(path.join(O,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const sourcePins=manifest[arm];for(const [f,p] of Object.entries(sourcePins)){assert(!f.includes("/")&&f.endsWith(".mjs"));assert.deepEqual(row(fs.readFileSync(path.join(source,f))),p)}receipt.runtime=sourcePins;
const mods=new Map();function list(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())list(p);else if(e.isFile()&&p.endsWith(".js"))mods.set(path.relative(three,p).split(path.sep).join("/"),{path:p,...row(fs.readFileSync(p))})}}list(path.join(three,"build"));list(path.join(three,"examples/jsm"));
const html=Buffer.from('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private actual native same-state paid Warden spear visual only</title><link rel="icon" href="/favicon.ico"><script type="importmap">'+JSON.stringify({imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}})+'</script></head><body style="margin:0;background:#202621"><canvas id="field" style="display:block;width:844px;height:390px"></canvas></body></html>');
const MIME=f=>f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".png")||f==="favicon.ico"?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
const icon=fs.readFileSync(path.join(M,"site-v4/index.icon.png"));assert.deepEqual(row(icon),J(path.join(M,"site-v4-manifest.json"))["index.icon.png"]);
const server=http.createServer((req,res)=>{try{
 const f=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!f.split("/").includes(".."));let b,p;
 if(f==="index.html"){b=html;p=row(b)}
 else if(f==="favicon.ico"){b=icon;p=row(icon)}
 else if(f==="actual-native-packet.json"){b=raw;p=receipt.packet}
 else if(f==="actual-native-audit.json"){b=aud;p=receipt.audit}
 else if(f==="assembled-catalog.json"){b=catRaw;p=row(catRaw)}
 else if(f.startsWith("__three/")){const m=mods.get(f.slice(8));assert(m);b=fs.readFileSync(m.path);p={bytes:m.bytes,sha256:m.sha256}}
 else if(f.startsWith("__new/")){const q=f.slice(6);p=sourcePins[q];assert(p);b=fs.readFileSync(path.join(source,q))}
 else if(f==="__assets/roles/spear-team0-warden-kettle-helm-private.glb"&&arm==="new"){b=candidateGLB;p=roleProof.candidate_glb}else if(f.startsWith("__assets/")){const q=f.slice(9);p=pins.files[q];assert(p);b=fs.readFileSync(path.join(assets,q))}
 else throw Error("asset not admitted");
 assert.deepEqual(row(b),p);if(!receipt.served.some(x=>x.name===f))receipt.served.push({name:f,...p});res.writeHead(200,{"content-type":MIME(f),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b)
 }catch(e){receipt.errors.push("denied resource "+req.url+" "+String(e));save();res.writeHead(404);res.end("denied")}})
function pixels(b){const x=PNG.sync.read(b);assert.deepEqual([x.width,x.height],[844,390]);let q=new Set(),dark=0,bright=0,n=0;for(let y=20;y<370;y++)for(let i=20;i<824;i++){const k=(y*x.width+i)*4,r=x.data[k],g=x.data[k+1],b=x.data[k+2],l=.2126*r+.7152*g+.0722*b;q.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));n++;dark+=l<8;bright+=l>247}return {actual_color_bins:q.size,dark_fraction:dark/n,bright_fraction:bright/n,nonblank:q.size>=64&&dark/n<.95&&bright/n<.95}}
const gate=J(path.join(T,"actual-windows-webgpu-gate.json"));assert(process.platform==="win32"&&gate.schema==="vc-r208-actual-admitted-same-tab-backend-gate-v1"&&gate.actual_same_tab_backend_admission&&gate.actual_three_webgpu_compositor_pass&&gate.actual_arm==="win-headless-d3d11-warp-d3d12"&&gate.headless&&gate.stock_signed_chrome&&!gate.public&&!gate.physical_hardware_claim&&gate.chrome_sha256===H(fs.readFileSync(chrome))&&gate.chrome_version===process.env.VC_ACTUAL_CHROME_VERSION);receipt.actual_backend_gate=gate;
let browser;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 const env={...process.env};delete env.VK_DRIVER_FILES;delete env.VK_ICD_FILENAMES;
 browser=await chromium.launchPersistentContext(path.join(O,"isolated-profile"),{executablePath:chrome,channel:"chrome",chromiumSandbox:true,headless:gate.headless,args:gate.args,env,viewport:{width:844,height:390},deviceScaleFactor:1,serviceWorkers:"block"});
 const page=browser.pages()[0]??await browser.newPage();
 const fail=e=>{receipt.errors.push(String(e));save()};
 page.on("pageerror",fail);page.on("console",e=>{if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(e.text()))fail(e.text())});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:"))fail("external request "+r.url())});page.on("requestfailed",r=>fail("actual request failed "+r.url()));page.on("response",r=>{if(r.status()>=400)fail("actual HTTP "+r.status()+" "+r.url())});
 await page.goto(origin+"/index.html");
 const r=await page.evaluate(async ({arm})=>{
  const {readActualNativeReplay}=await import("/__new/riverwood-authority.mjs"),{validateSnapshot,worldToLogical}=await import("/__new/bridge-client.mjs"),{createDynamicBattle}=await import("/__new/dynamic-battle-scene.mjs");
  const raw=await(await fetch("/actual-native-packet.json")).arrayBuffer(),aud=await(await fetch("/actual-native-audit.json")).arrayBuffer(),s=validateSnapshot(await readActualNativeReplay(raw,aud),{riverwoodNativeReplay:true});
  const a=JSON.parse(new TextDecoder().decode(aud));const c=await(await fetch("/assembled-catalog.json")).json(),base=location.origin+"/__assets/",bm=await(await fetch(base+"barracks/barracks-source.json")).arrayBuffer(),ba=await(await fetch(base+"barracks/independent-barracks-source-audit.json")).json();
  const scene=await createDynamicBattle({canvas:document.querySelector("#field"),catalog:c,assetBase:base,pixelRatio:1,expectedBackend:"webgpu",artProfile:"tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu",barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:"ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"},barracksIndependentAudit:ba,tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",candidatePaidMass:true,candidateNonwood:false,riverwoodNativeReplay:true,candidateRiverwoodWaterRelief:true,smoothRiverwoodShore:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,candidateCourtBatch:true,candidateHouseBatch:true,candidateAdaptiveShadow:true,candidateNaturalRiverBank:true,candidateLandscapeDefinition:true,candidateClearWaterCore:true,candidateMatureHouse:true,candidateMatureGarrison:true});
  window.__privateBarracksScene=scene;const evidence=scene.sync(s,1000),device=await scene.firstFrameEvidence();
  const target=evidence.actors.find(z=>z.id===a.actual_native_current_paid_spear_id),[x,y,w,h]=s.view.logical_rect;
  if(!target?.pose?.private_actual_warden_pose)throw Error("HOLD actual Warden frozen pose evidence");
  const gear=target.pose.private_actual_warden_pose,local=[];
  for(const bounds of [gear.helmet_world_bounds,gear.shield_world_bounds])for(const a of [bounds[0][0],bounds[1][0]])for(const b of [bounds[0][1],bounds[1][1]])for(const c of [bounds[0][2],bounds[1][2]]){const p=worldToLogical(s.view,[a,b,c]);local.push([(p[0]-x)*844/w,(p[1]-y)*390/h])}
  const head=[];for(const a of [gear.helmet_world_bounds[0][0],gear.helmet_world_bounds[1][0]])for(const b of [gear.helmet_world_bounds[0][1],gear.helmet_world_bounds[1][1]])for(const c of [gear.helmet_world_bounds[0][2],gear.helmet_world_bounds[1][2]]){const p=worldToLogical(s.view,[a,b,c]);head.push([(p[0]-x)*844/w,(p[1]-y)*390/h])}
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  return {evidence,device,view:s.view,source_session:s.session,source_tick:s.tick,source_sequence:s.sequence,local,head,gear,secure:isSecureContext}
 },{arm});
 receipt.actual=r;save();
 const shot=await page.screenshot({scale:"css",timeout:45000}),file="actual-native-paid-spear-"+arm+".png";fs.writeFileSync(path.join(O,file),shot,{flag:"wx"});receipt.screenshots.push({file,...row(shot),actual_original_png:true,actual_pixels:pixels(shot)});save();
 const e=r.evidence,d=r.device,actual=e.actualCurrentBarracks.rendered.find(x=>x.id==="site:4"&&x.kind==="barracks"),role=e.actors.find(x=>x.id===actor.id);assert(r.source_session===s.session&&r.source_tick===s.tick&&r.source_sequence===s.sequence&&JSON.stringify(r.view)===JSON.stringify(s.view)&&r.secure);
 assert(e.actualRiverwoodNativeReplay===true&&e.actualRiverwoodLive===false&&e.actualRiverwoodFrozen===false&&e.actual_backend==="webgpu"&&e.actualNativeLayout===s.riverwood_live.layout&&!e.actual_world_geometry_loaded&&!e.missing.length&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e.currentTerrainArt.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN");
 assert(d.actual_gpu_queue_completed&&!d.device_lost&&!d.uncaptured_errors.length&&!d.webgl2_context_confirmed&&d.actual_backend==="webgpu");
 assert(actual&&actual.actual_full_triangle_sat===true&&actual.actual_current_occupied_cells===21&&actual.triangles===1330&&e.actualExplicitRiverwoodMatureGarrisonCandidate&&e.actualExplicitRiverwoodMaturePaidHouseCandidate);
 assert(role&&role.kind==="spear"&&role.team===0&&JSON.stringify(role.position)===JSON.stringify(actor.world)&&role.yaw===actor.yaw&&role.pose.name==="idle"&&role.pose.exact&&role.pose.private_actual_warden_pose.native_exact_phase_applied&&Math.abs(role.pose.private_actual_warden_pose.phase-actor.visual.phase)<1e-6);
 assert(r.gear.source_sha256===(arm==="old"?roleProof.source_role_sha256:roleProof.candidate_glb.sha256)&&r.gear.helmet_triangles===(arm==="old"?316:600));
 const servedRole=receipt.served.filter(x=>x.name===(arm==="old"?"__assets/roles/spear-team0.glb":"__assets/roles/spear-team0-warden-kettle-helm-private.glb"));assert(servedRole.length===1&&servedRole[0].sha256===r.gear.source_sha256);
 assert(e.currentFogVeil.unknown_alpha_exact_one&&!e.currentFogVeil.unknown_geography_rendered&&e.currentFogVeil.source_visibility_unchanged&&e.currentArchitectureContact.noncurrent_changed===0);
 const roi=p=>[Math.max(0,Math.floor(Math.min(...p.map(x=>x[0])))-4),Math.max(0,Math.floor(Math.min(...p.map(x=>x[1])))-4),Math.min(844,Math.ceil(Math.max(...p.map(x=>x[0])))+4),Math.min(390,Math.ceil(Math.max(...p.map(x=>x[1])))+4)];
 receipt.local_gear_roi=roi(r.local);receipt.local_helmet_roi=roi(r.head);assert(receipt.local_helmet_roi[2]-receipt.local_helmet_roi[0]>10&&receipt.local_helmet_roi[3]-receipt.local_helmet_roi[1]>10&&receipt.local_gear_roi[0]>0&&receipt.local_gear_roi[1]>0&&receipt.local_gear_roi[2]<844&&receipt.local_gear_roi[3]<390);
 const health=await page.evaluate(async()=>{const x=window.__privateBarracksScene,d=await x.firstFrameEvidence(),h=x.deviceHealth();x.dispose();delete window.__privateBarracksScene;return {d,h}});receipt.actual_final_health=health;assert(!health.h.lost&&!health.h.uncaptured.length&&health.d.actual_gpu_queue_completed&&!health.d.device_lost&&!health.d.uncaptured_errors.length);
 assert(receipt.screenshots[0].actual_pixels.nonblank&&!receipt.errors.length);receipt.actual_renderer_pass=true;save()
 }catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));save()}})();
