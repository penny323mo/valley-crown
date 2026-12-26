"use strict";
// Actual native engine snapshot visual diagnostic only. No fake state,
// no live or product claim; exact authenticated actual native current packet.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const count=Number(process.argv[11]),arm=process.argv[12];assert([2,4,6].includes(count)&&['old','new'].includes(arm));
const [source,assets,three,pkt,nativeReceipt,packetManifest,sourceManifest,chrome,out]=process.argv.slice(2,11).map(p=>path.resolve(p));
const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex");assert(!fs.existsSync(out));fs.mkdirSync(out);
const raw=fs.readFileSync(pkt),M=J(packetManifest),native=J(nativeReceipt),sourceRow=M.rows.find(r=>r.count===count),s=JSON.parse(raw),tick=s.tick;
assert(sourceRow&&sourceRow.packet_bytes===raw.length&&sourceRow.packet_sha256===H(raw)&&sourceRow.native_receipt_sha256===H(fs.readFileSync(nativeReceipt))&&M.actual_terminal_native_success===true&&typeof M.artifact_sha256==='string'&&/^[a-f0-9]{64}$/.test(M.artifact_sha256));
assert(native.native_only&&native.native_stock_art_only&&!native.failures.length&&native.count===count&&native.lineage===3&&native.actual_stock_rows===s.nonwood_stock_art_current.rows.length&&native.actual_masks.length===2&&native.actual_masks[1].tag==='tick20'&&native.actual_masks[1].tick===tick&&tick===20);assert.deepEqual(native.actual_masks[1].current,s.nonwood_stock_art_current.rows);
assert(s.active&&s.lineage===3&&s.seat===0&&s.terrain.hex===(count===6)&&s.terrain.width===({2:197,4:257,6:337})[count]&&s.nonwood_stock_art_current.schema==='vc-r210-current-nonwood-stock-art/1');
const catalog=J(path.join(assets,"assembled-catalog.json")),pins=J(path.join(assets,"verified-assets.json"));
assert(pins.tevy_licensed_cc0_actual_cpu_decode&&!pins.public&&catalog.schema==="vc-r181-live-assembled-catalog-v1"&&!catalog.public_admission);
const receipt={schema:"vc-r210-actual-current-nonwood-matched-render-v1",count,tick,arm,private:true,public:false,live_gameplay:false,playable:false,requested_backend:"webgl2",actual_backend:null,actual_frozen_diagnostic_rendered:false,full_art_admission:false,source_packet_sha256:H(raw),source_packet_bytes:raw.length,native_receipt_sha256:sourceRow.native_receipt_sha256,source_artifact_sha256:M.artifact_sha256,actual_native_tick:s.tick,actual_native_sequence:s.sequence,actual_native_session:s.session,source_view:s.view,errors:[],served:[],screenshots:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const sourcePins=J(sourceManifest);assert(sourcePins['dynamic-battle-scene.mjs']&&sourcePins['current-nonwood-stock-pilot.mjs']&&sourcePins['actual-topology.mjs']&&sourcePins['actual-footprint-fit.mjs']);for(const [n,h]of Object.entries(sourcePins)){assert(/^[a-z0-9_-]+\.mjs$/.test(n)&&H(fs.readFileSync(path.join(source,n)))===h);}
receipt.module_sha256=sourcePins;
const mods=new Map();function list(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())list(p);else if(e.isFile()&&p.endsWith(".js"))mods.set(path.relative(three,p).split(path.sep).join("/"),{path:p,sha:H(fs.readFileSync(p))});}}list(path.join(three,"build"));list(path.join(three,"examples/jsm"));
const typ=f=>f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".png")||f==="favicon.ico"?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
const html=Buffer.from('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private actual R190 frozen native packet Three visual (not playable)</title><link rel="icon" href="/favicon.ico"><script type="importmap">'+JSON.stringify({imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}})+'</script></head><body style="margin:0;background:#202621"><canvas id="field" style="display:block;width:844px;height:390px"></canvas></body></html>');
const officialIcon=path.join(source,"../reference/site/index.icon.png"); // actual icon passed below by exact verified host path
let server=http.createServer((req,res)=>{try{
 const f=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!f.split("/").includes(".."));let b,h;
 if(f==="index.html"){b=html;h=H(b);}
 else if(f==="favicon.ico"){b=fs.readFileSync(path.join(source,"actual-r191-icon.png"));assert.equal(b.length,5702);h="08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5";}
 else if(f==="actual-native-packet.json"){b=raw;h=receipt.source_packet_sha256;}
 else if(f==="assembled-catalog.json"){b=fs.readFileSync(path.join(assets,f));h=pins.catalog_sha256;}
 else if(f.startsWith("__three/")){const m=mods.get(f.slice(8));assert(m);b=fs.readFileSync(m.path);h=m.sha;}
 else if(f.startsWith("__new/")){const q=f.slice(6);assert(sourcePins[q]);b=fs.readFileSync(path.join(source,q));h=sourcePins[q];}
 else if(f.startsWith("__assets/")){const q=f.slice(9),p=pins.files[q];assert(p);b=fs.readFileSync(path.join(assets,q));assert.equal(b.length,p.bytes);h=p.sha256;}
 else throw Error("asset not admitted");
 assert.equal(H(b),h);if(!receipt.served.some(r=>r.name===f))receipt.served.push({name:f,bytes:b.length,sha256:h});res.writeHead(200,{"content-type":typ(f),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
}catch(e){receipt.errors.push("denied resource "+req.url);save();res.writeHead(404);res.end("denied");}});
function pixels(png){const x=PNG.sync.read(png);assert.deepEqual([x.width,x.height],[844,390]);let q=new Set(),dark=0,light=0,n=0;for(let y=20;y<370;y++)for(let i=20;i<824;i++){const k=(y*x.width+i)*4,r=x.data[k],g=x.data[k+1],b=x.data[k+2],l=.2126*r+.7152*g+.0722*b;q.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));n++;dark+=l<8;light+=l>247;}return {actual_color_bins:q.size,dark_fraction:dark/n,light_fraction:light/n,nonblank:q.size>=64&&dark/n<.95&&light/n<.95};}
let browser;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 browser=await chromium.launch({executablePath:chrome,channel:"chromium",headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox","--disable-dev-shm-usage"]});
 const ctx=await browser.newContext({viewport:{width:844,height:390},deviceScaleFactor:1,serviceWorkers:"block"}),page=await ctx.newPage();
 page.on("pageerror",e=>{receipt.errors.push(String(e));save();});page.on("console",e=>{const x=e.text();if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(x)){receipt.errors.push(x);save();}});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("external request");save();}});page.on("response",r=>{if(r.status()>=400){receipt.errors.push("actual HTTP "+r.status()+" "+r.url());save();}});
 await page.goto(origin+"/index.html");
 const res=await page.evaluate(async ({expected,count,arm})=>{
  const {validateSnapshot}=await import("/__new/bridge-client.mjs"),{createDynamicBattle}=await import("/__new/dynamic-battle-scene.mjs");
  const b=await (await fetch("/actual-native-packet.json",{cache:"no-store"})).arrayBuffer();const h=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),n=>n.toString(16).padStart(2,"0")).join("");if(h!==expected)throw Error("actual native packet digest");
  const s=validateSnapshot(JSON.parse(new TextDecoder().decode(b))),c=await (await fetch("/assembled-catalog.json",{cache:"no-store"})).json(),base=location.origin+"/__assets/";
  const countAware=count!==4;let pilots=null;if(countAware){const {createTevySettlementPilot:createSettlement}=await import("/__new/tevy-pilot-count.mjs"),{createCurrentWoodsPilot:createWoods}=await import("/__new/current-woods-pilot-count.mjs");pilots={createSettlement,createWoods};}
  const scene=await createDynamicBattle({canvas:document.querySelector("#field"),catalog:c,assetBase:base,pixelRatio:1,expectedBackend:"webgl2",artProfile:countAware?"r190-current-map-webgl2":"tevy-current-woods-layered-keep-canopy-webgl2",mapCount:count,countAwarePilots:pilots,tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",candidateNonwood:arm==="new",nonwoodAssetBase:base+"nonwood/"});
  window.__R191Scene=scene;const evidence=scene.sync(s,1000),firstFrame=await scene.firstFrameEvidence();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return {actual:evidence,firstFrame,source_sha256:h,source_session:s.session,source_tick:s.tick,source_sequence:s.sequence,source_view:s.view,secure:isSecureContext};
 },{expected:receipt.source_packet_sha256,count,arm});
 receipt.actual_backend=res.firstFrame.actual_backend;receipt.actual=res;save();
 const shot=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-three-frozen-native-count.png"),shot,{flag:"wx"});receipt.screenshots.push({file:"actual-three-frozen-native-count.png",sha256:H(shot),bytes:shot.length,unmodified:true,actual_pixels:pixels(shot)});save();
 const e=res.actual,d=res.firstFrame;assert(res.source_sha256===receipt.source_packet_sha256&&res.source_session===s.session&&res.source_tick===s.tick&&res.source_sequence===s.sequence&&JSON.stringify(res.source_view)===JSON.stringify(s.view));
 assert(e.actual_backend==="webgl2"&&d.actual_backend==="webgl2"&&d.webgl2_context_confirmed&&!d.device_lost&&!d.uncaptured_errors.length);
 assert(e.actual_world_geometry_loaded===false&&e.session===s.session&&e.sequence===s.sequence&&e.tick===s.tick&&res.secure);
 assert(e.terrain.unknownRendered===false&&e.currentTerrainArt?.status==='PRIVATE_LIVE_CURRENT_PBR_TERRAIN'&&e.currentWoodsArt?.status==='PRIVATE_CURRENT_WOODS'&&e.tevy?.rendered?.some(x=>x.id==='keep:0'));
 if(count!==4){assert(e.explicitMapCount===count&&e.actualHex===(count===6)&&e.currentPhysicalFog?.source_visibility_unchanged&&e.currentPhysicalFog?.unknown_geography_rendered===false);}else assert(e.currentFogVeil?.source_visibility_unchanged&&e.currentFogVeil?.unknown_geography_rendered===false);
 receipt.actual_frozen_diagnostic_rendered=receipt.screenshots[0].actual_pixels.nonblank&&!receipt.errors.length&&e.actual_backend==='webgl2';save();
 assert(receipt.actual_frozen_diagnostic_rendered&&e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&!e.missing.length);
 if(arm==='new'){const a=e.currentNonwoodArt;assert(a?.status==='PRIVATE_CURRENT_NONWOOD_ART'&&!a.held.length&&a.actual_finite_visibility&&!a.source_model_mutation&&!a.actual_stock_count_changed&&a.rendered.some(x=>x.kind===0)&&a.rendered.some(x=>x.kind===2));const seen=new Set();for(const r of a.rendered){const q=s.nonwood_stock_art_current.rows.find(x=>x.id===r.stock);assert(q&&q.kind===r.kind&&q.left===r.actual_left&&q.owner===r.actual_owner&&q.cells.length===r.actual_current_mask_cells&&r.actual_full_triangle_sat&&!seen.has(r.stock));seen.add(r.stock);assert.deepEqual(q.world,r.actual_center);if(r.kind===0){assert(r.triangles===3950&&r.parts.length===2&&r.parts[0].source_sha256==='d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100'&&r.parts[0].actual_source_zero_face_repair.exact_zero_removed===1032&&r.parts[0].actual_source_zero_face_repair.nonzero_triangles_retained===3366&&r.parts[1].source_sha256==='93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767');}else assert(r.triangles===2040&&r.parts.length===1&&r.parts[0].source_sha256==='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db');}
 assert(receipt.served.some(r=>r.name==='__assets/nonwood/apple-tree-lod2.glb'&&r.sha256==='d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100'));}else assert(!e.currentNonwoodArt);
 receipt.full_art_admission=true;receipt.live_gameplay=false;receipt.playable=false;receipt.public=false;save();
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}})();
