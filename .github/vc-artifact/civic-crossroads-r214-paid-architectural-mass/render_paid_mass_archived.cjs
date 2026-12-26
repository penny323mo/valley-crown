"use strict";
// Actual native engine snapshot visual diagnostic only. No fake state,
// no live or product claim; exact same actual native current packet.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const arm=process.argv[10];assert(["old","new"].includes(arm));
const [source,assets,three,pkt,nativePng,nativeReceipt,chrome,out]=process.argv.slice(2,10).map(p=>path.resolve(p));
const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex");assert(!fs.existsSync(out));fs.mkdirSync(out);
const raw=fs.readFileSync(pkt),original=fs.readFileSync(nativePng),nr=J(nativeReceipt),s=JSON.parse(raw);
assert(nr.checks>190&&nr.actual_stock_rows>0&&nr.lineage===3&&!nr.failures.length&&nr.native_only&&!nr.webgpu_rendered&&s.active&&s.lineage===3&&s.seat===0&&!s.terrain.hex&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority.eligible&&s.terrain_art_current.eligible&&s.stock_art_current?.schema==="vc-r188-current-stock-art/1"&&s.stock_art_current.rows.length===nr.actual_stock_rows&&s.tick===350&&nr.paid_facts.ticks===350&&nr.paid_facts.orders.length===8&&nr.paid_facts.failure.length===0&&JSON.stringify(s.hud.bank)===JSON.stringify([219,115,64]));
const origImage=PNG.sync.read(original);assert.deepEqual([origImage.width,origImage.height],[844,390]);
const catalog=J(path.join(assets,"assembled-catalog.json")),pins=J(path.join(assets,"verified-assets.json"));
assert(pins.tevy_licensed_cc0_actual_cpu_decode&&pins.current_woods_source_verified&&!pins.public&&catalog.schema==="vc-r181-live-assembled-catalog-v1"&&!catalog.public_admission);
const receipt={schema:"vc-r214-real-paid-village-archived-full-current-packet-visual/1",arm,private:true,public:false,live_gameplay:false,playable:false,requested_backend:"webgl2",actual_backend:null,actual_game_renderer_pass:false,source_packet_sha256:H(raw),source_packet_bytes:raw.length,native_receipt_sha256:H(fs.readFileSync(nativeReceipt)),native_png_sha256:H(original),actual_native_tick:s.tick,actual_native_sequence:s.sequence,actual_native_session:s.session,source_view:s.view,errors:[],served:[],screenshots:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const moduleNames=["dynamic-battle-scene.mjs","bridge-client.mjs","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","current-woods-pilot.mjs","current-terrain-pbr-r193.mjs","current-fog-veil.mjs","current-terrain-tufts.mjs","keep-envelope-candidate.mjs","opening-composition.mjs","battle-console.mjs","battle-console.css","console-contract.mjs","complete-barracks-loader.mjs","current-barracks-pilot.mjs","paid-settlement-architectural-mass.mjs"];

const sourcePins=Object.fromEntries(moduleNames.map(f=>[f,H(fs.readFileSync(path.join(source,f)))]));
assert.equal(sourcePins["current-terrain-pbr-r193.mjs"],"80320143418d296be4c05d1f5a31685bd30a958d161e58a8513fd4bb87f7bd8c");receipt.module_sha256=sourcePins;
const mods=new Map();function list(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())list(p);else if(e.isFile()&&p.endsWith(".js"))mods.set(path.relative(three,p).split(path.sep).join("/"),{path:p,sha:H(fs.readFileSync(p))});}}list(path.join(three,"build"));list(path.join(three,"examples/jsm"));
const typ=f=>f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".css")?"text/css":f.endsWith(".png")||f==="favicon.ico"?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
const html=Buffer.from('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private actual native same-state Three visual (not playable)</title><link rel="icon" href="/favicon.ico"><script type="importmap">'+JSON.stringify({imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}})+'</script></head><body style="margin:0;background:#202621"><canvas id="field" style="display:block;width:844px;height:390px"></canvas></body></html>');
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
 const res=await page.evaluate(async ({expected,arm})=>{
  const {validateSnapshot}=await import("/__new/bridge-client.mjs"),{createDynamicBattle}=await import("/__new/dynamic-battle-scene.mjs");
  const b=await (await fetch("/actual-native-packet.json",{cache:"no-store"})).arrayBuffer();const h=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),n=>n.toString(16).padStart(2,"0")).join("");if(h!==expected)throw Error("actual native packet digest");
  const s=validateSnapshot(JSON.parse(new TextDecoder().decode(b))),c=await (await fetch("/assembled-catalog.json",{cache:"no-store"})).json(),base=location.origin+"/__assets/";
  const bm=await(await fetch(base+"barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer(),ba=await(await fetch(base+"barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  const scene=await createDynamicBattle({canvas:document.querySelector("#field"),catalog:c,assetBase:base,pixelRatio:1,expectedBackend:"webgl2",artProfile:"tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2",barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:"ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"},barracksIndependentAudit:ba,tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",candidatePaidMass:arm==="new"});
  window.__R191Scene=scene;const evidence=scene.sync(s,1000),firstFrame=await scene.firstFrameEvidence();window.__R201Frozen={s,evidence,scene};await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return {actual:evidence,firstFrame,source_sha256:h,source_session:s.session,source_tick:s.tick,source_sequence:s.sequence,source_view:s.view,secure:isSecureContext};
 },{expected:receipt.source_packet_sha256,arm});
 receipt.actual_backend=res.actual.actual_backend;receipt.actual=res;save();
 const shot=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-paid-village-three-same-state.png"),shot,{flag:"wx"});receipt.screenshots.push({file:"actual-paid-village-three-same-state.png",sha256:H(shot),bytes:shot.length,unmodified:true,actual_pixels:pixels(shot)});save();
 const e=res.actual,d=res.firstFrame;assert(res.source_sha256===receipt.source_packet_sha256&&res.source_session===s.session&&res.source_tick===s.tick&&res.source_sequence===s.sequence&&JSON.stringify(res.source_view)===JSON.stringify(s.view));
 assert(e.actual_backend==="webgl2"&&d.actual_backend==="webgl2"&&d.webgl2_context_confirmed&&!d.device_lost&&!d.uncaptured_errors.length);
 assert(e.actual_world_geometry_loaded===false&&e.session===s.session&&e.sequence===s.sequence&&e.tick===s.tick&&res.secure);
 const own=e.tevy?.rendered?.find(x=>x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f");
 const house=s.settlement_authority.rows.find(x=>x.key==="site:0"&&x.kind==="housing"&&x.complete&&x.cells.length===9),barr=s.settlement_authority.rows.find(x=>x.key==="site:4"&&x.kind==="barracks"&&x.complete&&x.cells.length===21);
 const actualHouse=e.tevy?.rendered?.find(x=>x.id==="site:0"&&x.kind==="housing"&&x.actual_current_occupied_cells===9),actualBarr=e.actualCurrentBarracks?.rendered?.find(x=>x.id==="site:4"&&x.kind==="barracks"&&x.actual_current_occupied_cells===21&&x.triangles===4856&&x.actual_full_triangle_sat===true&&x.actual_candidate_full_current_triangle_sat===true&&x.actual_candidate_uniform_scale===1.15);
 assert(house&&barr&&actualHouse&&actualBarr&&e.actualCurrentBarracks.held.length===0&&e.actualCurrentBarracks.status==="PRIVATE_R196_CURRENT_BARRACKS_PRESENTED");if(arm==='new'){assert(e.tevy.rendered.filter(x=>x.kind==='housing').length===2&&e.tevy.rendered.filter(x=>x.kind==='housing').every(x=>x.triangles===10982&&x.actual_current_occupied_cells===9&&x.actual_full_triangle_sat&&x.actual_paid_house_mass.source_sha256==='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'&&x.actual_paid_house_mass.actual_source_triangles===10946&&x.actual_paid_house_mass.authored_stone_triangles===36&&x.actual_paid_house_mass.footprint_authority_unchanged));assert(e.actualCurrentBarracks.rendered.length===2&&e.actualCurrentBarracks.rendered.every(x=>x.triangles===4856&&x.actual_full_triangle_sat&&x.actual_paid_barracks_mass.actual_same_xz_projection&&x.actual_paid_barracks_mass.actual_source_materials_unchanged&&x.actual_paid_barracks_mass.actual_surface_rows.length===18&&x.actual_paid_barracks_mass.actual_surface_rows.every(r=>r.maxUnchangedXZError<=2e-6)));}else assert(actualHouse.triangles===10946&&!actualHouse.actual_paid_house_mass&&!actualBarr.actual_paid_barracks_mass);
 assert.deepEqual(actualHouse.world,house.pose.world);assert.equal(actualHouse.yaw,house.pose.yaw);assert.deepEqual(actualBarr.world,barr.pose.world);assert.equal(actualBarr.yaw,barr.pose.yaw);
 assert(s.sites.some(x=>x.id===0&&x.kind==="housing"&&x.done&&x.owner===0)&&s.sites.some(x=>x.id===4&&x.kind==="barracks"&&x.done&&x.owner===0));
 receipt.actual_paid_house=actualHouse;receipt.actual_paid_barracks=actualBarr;receipt.actual_new_keep_present=!!own;receipt.actual_current_pbr=e.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN";
 receipt.actual_game_renderer_pass=!!own&&!!actualHouse&&!!actualBarr&&receipt.actual_current_pbr&&!!e.lighting&&receipt.screenshots[0].actual_pixels.nonblank&&!receipt.errors.length&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!e.missing.length;
 const woods=e.currentWoodsArt,rows=new Map(s.stock_art_current.rows.map(x=>[x.id,x]));assert(woods?.status==="PRIVATE_CURRENT_WOODS"&&woods.rendered.length>0&&!woods.held.length);
 const expectedTreeCount=5;assert(woods.rendered.every(x=>{const row=rows.get(x.stock);return row&&row.kind===1&&row.left===x.wood_left&&row.cells.length===25&&x.trees.length===expectedTreeCount&&x.all_source_geometry_inside_actual_mask;}));
 assert(woods.composition==="five-canopy"&&woods.canopyBudgetFallback.length===0&&e.lighting.quality==="tevy-current-canopy"&&e.lighting.source_material_unchanged&&e.lighting.lighting.hemisphere_intensity===2.1);

 const treeFiles=["woodland/scots-pine-lod2.glb","woodland/norway-spruce-lod2.glb","woodland/european-beech-lod2.glb"];assert(treeFiles.every(n=>receipt.served.some(r=>r.name==="__assets/"+n&&r.sha256===pins.files[n].sha256&&r.bytes===pins.files[n].bytes)));
 receipt.actual_stock_mask_geometry_verified=true;receipt.actual_woodland_count=woods.rendered.length;receipt.actual_tree_count=woods.rendered.reduce((n,x)=>n+x.trees.length,0);receipt.actual_woodland_source_triangles=woods.rendered.reduce((n,x)=>n+x.triangles,0);receipt.actual_current_stock_ids=woods.rendered.map(x=>x.stock);receipt.source_materials_unchanged=true;
 
 const fog=e.currentFogVeil,tufts=e.currentTufts,keep=e.tevy.rendered.find(x=>x.id==="keep:0");
 const normals=["terrain-pbr/stone-keep-compound_grass_normal.jpg","terrain-pbr/stone-keep-compound_earth_normal.jpg"];
 assert(pins.r193_exact_embedded_normals.no_new_geometry&&normals.every(n=>receipt.served.some(r=>r.name==="__assets/"+n&&r.sha256===pins.files[n].sha256)));
 assert(fog?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG"&&fog.unknown_alpha_exact_one&&fog.unknown_geography_rendered===false&&fog.source_visibility_unchanged&&fog.opacity_fades_inward_only&&fog.ground_only);
 assert(tufts?.status==="PRIVATE_ACTUAL_CURRENT_TUFTS"&&tufts.actualTufts>0&&tufts.actualTufts<=320&&tufts.actualTriangles===tufts.actualTufts*15&&tufts.allGeometryWithinOwnCurrentCell&&tufts.authoritativeTerrainUnchanged&&tufts.noHiddenData&&tufts.noGameplayObjects);
 assert(keep.candidate_keep_envelope?.scale===1.24&&keep.candidate_keep_envelope.footprintAuthorityUnchanged===true&&keep.actual_full_triangle_sat===true&&keep.actual_current_occupied_cells===81&&keep.actual_geometry_scale.every(x=>x===1.24));
 receipt.actual_integrated_terrain_fog_keep_canopy_verified=true;save();
 // Actual existing compact HUD derives every value from this same genuine
 // frozen snapshot. No live client/requests; no mock commands/actor state.
 await page.addStyleTag({url:origin+"/__new/battle-console.css"});
 const hud=await page.evaluate(async ()=>{
  const q=window.__R201Frozen,{mountBattleConsole}=await import("/__new/battle-console.mjs");let callbacks=0;
  const readOnly=Object.freeze({get snapshot(){return q.s}});
  const view=mountBattleConsole({parent:document.body,client:readOnly,canvas:document.querySelector("#field"),onNativeMenu:()=>{callbacks++;throw Error("frozen visual has no control authority")},onGesture:()=>{callbacks++;throw Error("frozen visual has no input")},onHold:()=>{callbacks++},expectedBackend:"webgl2"});
  view.sync(q.s,q.evidence);view.host.inert=true;view.host.style.pointerEvents="none";
  const badge=document.createElement("aside");badge.textContent="實際已建村落 · 定格非操作測試";badge.style.cssText="position:absolute;bottom:8px;right:8px;z-index:999;color:#e8ddbe;background:#18231bea;border:1px solid #82734e;border-radius:4px;padding:4px 7px;font:600 10px system-ui,sans-serif;pointer-events:none";document.body.append(badge);
  window.__R201FrozenHUD=view;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  const rect=x=>{const r=x.getBoundingClientRect();return [r.x,r.y,r.width,r.height]},h=view.host;
  return {same_source_tick:q.s.tick,same_source_sequence:q.s.sequence,same_source_session:q.s.session,bank:[...h.querySelectorAll(".vc-resource strong")].map(x=>Number(x.textContent)),age:h.querySelector(".vc-phase strong").textContent,time:h.querySelector(".vc-phase small").textContent,status:h.querySelector(".vc-message").textContent,actual_deck_hidden:h.querySelector(".vc-deck").hidden,actual_no_selection:h.classList.contains("vc-no-selection"),actual_minimap_rect:rect(h.querySelector(".vc-map")),actual_canvas_rect:rect(view.canvas),actual_visible_lifecycle:[...h.querySelectorAll(".vc-lifetop button")].map(x=>({action:x.dataset.actualLifecycleAction,label:x.textContent,rect:rect(x)})),hold_hidden:h.querySelector(".vc-hold").hidden,inert:h.inert,pointer_events:getComputedStyle(h).pointerEvents,callbacks,live_client:false,diagnostic_badge:badge.textContent};
 });
 receipt.actual_compact_frozen_hud=hud;save();
 assert(hud.same_source_tick===s.tick&&hud.same_source_sequence===s.sequence&&hud.same_source_session===s.session&&hud.inert&&hud.pointer_events==="none"&&!hud.callbacks&&!hud.live_client&&hud.hold_hidden);
 assert.deepEqual(hud.bank,s.hud.bank);assert(hud.age==="時代 "+s.hud.age&&hud.time==="戰況 "+s.tick&&hud.status===s.hud.status&&hud.actual_deck_hidden&&hud.actual_no_selection&&s.hud.commands.length===0&&s.hud.selected.length===0);
 assert.deepEqual(hud.actual_canvas_rect,[0,0,844,390]);assert(hud.actual_minimap_rect[2]>0&&hud.actual_minimap_rect[3]>0);
 assert(hud.actual_visible_lifecycle.length===s.hud.lifecycle_commands.length&&hud.actual_visible_lifecycle.every(x=>x.rect[2]>=43.9&&x.rect[3]>=43.9&&s.hud.lifecycle_commands.some(c=>c.action===x.action&&c.label===x.label)));
 const hudShot=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-paid-village-three-hud-frozen.png"),hudShot,{flag:"wx"});receipt.screenshots.push({file:"actual-paid-village-three-hud-frozen.png",sha256:H(hudShot),bytes:hudShot.length,unmodified:true,actual_pixels:pixels(hudShot),frozen_read_only:true,not_playable:true});assert(receipt.screenshots[1].actual_pixels.nonblank&&!receipt.errors.length);receipt.actual_frozen_compact_hud_verified=true;save();
 receipt.actual_native_same_tick_visual_comparison=true;save();
 if(!receipt.actual_game_renderer_pass)throw Error("actual renderer visual/current coverage HOLD, preserve real screenshot");
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}})();
