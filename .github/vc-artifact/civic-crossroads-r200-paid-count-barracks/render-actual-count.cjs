"use strict";
// Actual native engine snapshot visual diagnostic only. No fake state,
// no live or product claim; exact authenticated actual native current packet.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const count=Number(process.argv[9]),tick=Number(process.argv[10]);assert([2,6].includes(count)&&tick===601);
const [source,assets,three,pkt,packetManifest,chrome,out]=process.argv.slice(2,9).map(p=>path.resolve(p));
const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex");assert(!fs.existsSync(out));fs.mkdirSync(out);
const raw=fs.readFileSync(pkt),M=J(packetManifest),sourceRow=M.rows.find(r=>r.count===count&&r.tick===tick),s=JSON.parse(raw);
assert(sourceRow&&sourceRow.bytes===raw.length&&sourceRow.sha256===H(raw)&&M.artifact_id===17892985945&&M.artifact_sha256==='5e9dfc30244e88a8aa4009ac280d609647a00e092560b6a72d19689b81b9a1e2'&&s.active&&s.lineage===3&&s.seat===0&&s.terrain_art_current.actual_map_count===count&&s.terrain.hex===(count===6)&&s.tick===tick);
const catalog=J(path.join(assets,"assembled-catalog.json")),pins=J(path.join(assets,"verified-assets.json"));
assert(pins.tevy_licensed_cc0_actual_cpu_decode&&!pins.public&&catalog.schema==="vc-r181-live-assembled-catalog-v1"&&!catalog.public_admission);
const receipt={schema:"vc-r200-actual-matched-frozen-paid-count-three-visual-v1",count,tick,private:true,public:false,live_gameplay:false,playable:false,requested_backend:"webgl2",actual_backend:null,actual_frozen_diagnostic_rendered:false,full_art_admission:false,source_packet_sha256:H(raw),source_packet_bytes:raw.length,native_receipt_sha256:sourceRow.original_native_receipt_sha256,source_artifact_sha256:M.artifact_sha256,actual_native_tick:s.tick,actual_native_sequence:s.sequence,actual_native_session:s.session,source_view:s.view,errors:[],served:[],screenshots:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const moduleNames=["dynamic-battle-scene.mjs","bridge-client.mjs","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","current-woods-pilot.mjs","tevy-pilot-count.mjs","current-woods-pilot-count.mjs","keep-envelope-candidate.mjs","opening-composition.mjs","actual-topology.mjs","actual-footprint-fit.mjs","count-aware-scene-authority.mjs","current-terrain-authority.mjs","current-terrain-pbr-r199.mjs","current-fog-physical.mjs","physical-fog-distance.mjs","same-cell-detail.mjs","complete-barracks-loader-count.mjs","current-barracks-pilot-count.mjs"];
const sourcePins=Object.fromEntries(moduleNames.map(f=>[f,H(fs.readFileSync(path.join(source,f)))]));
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
 const res=await page.evaluate(async ({expected,count})=>{
  const {validateSnapshot}=await import("/__new/bridge-client.mjs"),{createDynamicBattle}=await import("/__new/dynamic-battle-scene.mjs");
  const b=await (await fetch("/actual-native-packet.json",{cache:"no-store"})).arrayBuffer();const h=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),n=>n.toString(16).padStart(2,"0")).join("");if(h!==expected)throw Error("actual native packet digest");
  const s=validateSnapshot(JSON.parse(new TextDecoder().decode(b))),c=await (await fetch("/assembled-catalog.json",{cache:"no-store"})).json(),base=location.origin+"/__assets/";
  const {createTevySettlementPilot:createSettlement}=await import("/__new/tevy-pilot-count.mjs"),{createCurrentWoodsPilot:createWoods}=await import("/__new/current-woods-pilot-count.mjs");
  const bm=await (await fetch("/__assets/barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer();const bh=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bm)),n=>n.toString(16).padStart(2,"0")).join("");if(bh!=="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9")throw Error("actual complete barracks source manifest");const ba=await (await fetch("/__assets/barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  const scene=await createDynamicBattle({barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:bh},barracksIndependentAudit:ba,canvas:document.querySelector("#field"),catalog:c,assetBase:base,pixelRatio:1,expectedBackend:"webgl2",artProfile:"r190-current-map-webgl2-complete-barracks",mapCount:count,countAwarePilots:{createSettlement,createWoods},tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/"});
  window.__R191Scene=scene;const evidence=scene.sync(s,1000),firstFrame=await scene.firstFrameEvidence();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return {actual:evidence,firstFrame,source_sha256:h,source_session:s.session,source_tick:s.tick,source_sequence:s.sequence,source_view:s.view,secure:isSecureContext};
 },{expected:receipt.source_packet_sha256,count});
 receipt.actual_backend=res.firstFrame.actual_backend;receipt.actual=res;save();
 const shot=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-three-frozen-native-count.png"),shot,{flag:"wx"});receipt.screenshots.push({file:"actual-three-frozen-native-count.png",sha256:H(shot),bytes:shot.length,unmodified:true,actual_pixels:pixels(shot)});save();
 const e=res.actual,d=res.firstFrame;assert(res.source_sha256===receipt.source_packet_sha256&&res.source_session===s.session&&res.source_tick===s.tick&&res.source_sequence===s.sequence&&JSON.stringify(res.source_view)===JSON.stringify(s.view));
 assert(e.actual_backend==="webgl2"&&d.actual_backend==="webgl2"&&d.webgl2_context_confirmed&&!d.device_lost&&!d.uncaptured_errors.length);
 assert(e.actual_world_geometry_loaded===false&&e.session===s.session&&e.sequence===s.sequence&&e.tick===s.tick&&res.secure);
 const knownExpected={2:{1:[2813,2813,5626],601:[2813,2813,5626]},6:{1:[9837,9837,59022],601:[10915,10653,65490]}}[count][tick];
 assert.deepEqual([e.terrain.knownCells,e.terrain.currentCells,e.terrain.triangles],knownExpected);
 assert(e.explicitMapCount===count&&e.actualHex===(count===6)&&e.terrain.actualHex===(count===6)&&!e.terrain.unknownRendered);
 assert(e.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&e.currentTerrainArt.explicit_map_count===count&&e.currentTerrainArt.actual_hex===(count===6)&&e.currentTerrainArt.per_cell_detail_nearest===false&&e.currentTerrainArt.per_cell_weighted_source_detail&&e.currentTerrainArt.weighted_source_samples===(count===6?7:9)&&e.currentTerrainArt.all_hidden_payload_zero);
 const fog=e.currentPhysicalFog;assert(fog?.status==='PRIVATE_ACTUAL_COUNT_PHYSICAL_NEUTRAL_FOG'&&fog.count===count&&fog.unknown_alpha_exact_one&&fog.unknown_geography_rendered===false&&fog.source_visibility_unchanged&&fog.opacity_fades_inward_only&&fog.physical_shared_vertices&&fog.boundaryVertices>0);
 const normals=['terrain-pbr/stone-keep-compound_grass_normal.jpg','terrain-pbr/stone-keep-compound_earth_normal.jpg'];assert(pins.r193_exact_embedded_normals.no_new_geometry&&normals.every(n=>receipt.served.some(r=>r.name==='__assets/'+n&&r.sha256===pins.files[n].sha256&&r.bytes===pins.files[n].bytes)));
 receipt.actual_count_weighted_source_detail=true;receipt.actual_physical_inward_fog=true;receipt.actual_original_normals_used=true;
 const siteId=count===2?'site:1':'site:5',paid=e.actualCurrentBarracks?.rendered?.find(x=>x.id===siteId&&x.triangles===4856&&x.actual_full_triangle_sat&&x.actual_count_aware_physical_sat&&x.explicitMapCount===count&&x.actualHex===(count===6)&&x.actual_source_sha==='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'&&x.actual_current_occupied_cells===(count===2?21:19)&&x.actual_materials===16&&x.actual_unique_textures===9);receipt.actual_complete_count_barracks=!!paid;
 const own=e.tevy?.rendered?.find(x=>x.id==="keep:0");receipt.actual_new_keep_present=!!own;receipt.actual_current_pbr=true;
 receipt.actual_frozen_diagnostic_rendered=receipt.screenshots[0].actual_pixels.nonblank&&!receipt.errors.length&&e.actual_backend==="webgl2";
 receipt.full_art_admission=!!own&&!!paid&&receipt.actual_frozen_diagnostic_rendered&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!e.missing.length&&e.currentWoodsArt?.status==="PRIVATE_CURRENT_WOODS"&&e.currentWoodsArt.rendered.length>0;
 receipt.live_gameplay=false;receipt.playable=false;receipt.public=false;save();
 if(!receipt.actual_frozen_diagnostic_rendered||!receipt.actual_complete_count_barracks||!receipt.full_art_admission)throw Error("actual renderer frozen diagnostic HOLD; preserve screenshot");
 // Deliberately don't conflate actual diagnostic pixels with full asset
 // admission. Missing or physically held real assets remain explicit HOLD.
 console.log("R200 ACTUAL MATCHED PAID COUNT DIAGNOSTIC",JSON.stringify({count,tick,actual_rendered:true,full_art_admission:receipt.full_art_admission,actual_asset_missing:e.missing,actual_art_status:e.status}));
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}})();
