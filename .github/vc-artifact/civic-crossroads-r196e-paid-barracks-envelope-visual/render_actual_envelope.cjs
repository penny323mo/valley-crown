"use strict";
// Actual native engine snapshot visual diagnostic only. No fake state,
// no live or product claim; exact same actual native current packet.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const [source,assets,three,pkt,nativePng,nativeReceipt,chrome,out]=process.argv.slice(2,10).map(p=>path.resolve(p));
const arm=process.argv[10];assert(["baseline","enlarged"].includes(arm));const scale=arm==="enlarged"?1.15:1;
const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex");assert(!fs.existsSync(out));fs.mkdirSync(out);
const raw=fs.readFileSync(pkt),original=fs.readFileSync(nativePng),nr=J(nativeReceipt),s=JSON.parse(raw);
assert(nr.checks>=1090&&nr.lineage===3&&!nr.failures.length&&nr.arm==="native"&&nr.extra.paid.id===3&&nr.extra.final_tick===601&&s.active&&s.lineage===3&&s.seat===0&&!s.terrain.hex&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority.eligible&&s.terrain_art_current.eligible);
const origImage=PNG.sync.read(original);assert.deepEqual([origImage.width,origImage.height],[844,390]);
const catalog=J(path.join(assets,"assembled-catalog.json")),pins=J(path.join(assets,"verified-assets.json"));
assert(pins.tevy_licensed_cc0_actual_cpu_decode&&!pins.public&&catalog.schema==="vc-r181-live-assembled-catalog-v1"&&!catalog.public_admission);
const receipt={schema:"vc-r196e-actual-archived-paid-barracks-envelope-private-v1",arm,requested_barracks_scale:scale,private:true,public:false,live_gameplay:false,playable:false,requested_backend:"webgl2",actual_backend:null,actual_game_renderer_pass:false,source_packet_sha256:H(raw),source_packet_bytes:raw.length,native_receipt_sha256:H(fs.readFileSync(nativeReceipt)),native_png_sha256:H(original),actual_native_tick:s.tick,actual_native_sequence:s.sequence,actual_native_session:s.session,source_view:s.view,errors:[],served:[],screenshots:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const moduleNames=["dynamic-battle-scene.mjs","bridge-client.mjs","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","current-barracks-pilot.mjs","complete-barracks-loader.mjs"];
const sourcePins=Object.fromEntries(moduleNames.map(f=>[f,H(fs.readFileSync(path.join(source,f)))]));
const mods=new Map();function list(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())list(p);else if(e.isFile()&&p.endsWith(".js"))mods.set(path.relative(three,p).split(path.sep).join("/"),{path:p,sha:H(fs.readFileSync(p))});}}list(path.join(three,"build"));list(path.join(three,"examples/jsm"));
const typ=f=>f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".png")||f==="favicon.ico"?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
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
  const bm=await (await fetch("/__assets/barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer();const bh=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bm)),n=>n.toString(16).padStart(2,"0")).join("");if(bh!=="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9")throw Error("actual complete barracks source manifest");const ba=await (await fetch("/__assets/barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  const scene=await createDynamicBattle({canvas:document.querySelector("#field"),catalog:c,assetBase:base,pixelRatio:1,expectedBackend:"webgl2",artProfile:arm==="enlarged"?"tevy-current-webgl2-enlarged-barracks":"tevy-current-webgl2-complete-barracks",barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:bh},barracksIndependentAudit:ba,tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/"});
  window.__R191Scene=scene;const evidence=scene.sync(s,1000),firstFrame=await scene.firstFrameEvidence();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return {actual:evidence,firstFrame,source_sha256:h,source_session:s.session,source_tick:s.tick,source_sequence:s.sequence,source_view:s.view,secure:isSecureContext};
 },{expected:receipt.source_packet_sha256,arm});
 receipt.actual_backend=res.actual.actual_backend;receipt.actual=res;save();
 const shot=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"actual-three-new-same-native-state.png"),shot,{flag:"wx"});receipt.screenshots.push({file:"actual-three-new-same-native-state.png",sha256:H(shot),bytes:shot.length,unmodified:true,actual_pixels:pixels(shot)});save();
 const e=res.actual,d=res.firstFrame;assert(res.source_sha256===receipt.source_packet_sha256&&res.source_session===s.session&&res.source_tick===s.tick&&res.source_sequence===s.sequence&&JSON.stringify(res.source_view)===JSON.stringify(s.view));
 assert(e.actual_backend==="webgl2"&&d.actual_backend==="webgl2"&&d.webgl2_context_confirmed&&!d.device_lost&&!d.uncaptured_errors.length);
 assert(e.actual_world_geometry_loaded===false&&e.session===s.session&&e.sequence===s.sequence&&e.tick===s.tick&&res.secure);
 const own=e.tevy?.rendered?.find(x=>x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f");
 const paid=e.actualCurrentBarracks?.rendered?.find(x=>x.id==="site:3"&&x.triangles===4856&&x.actual_full_triangle_sat&&x.actual_source_sha==="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"&&x.actual_current_occupied_cells===21);
 receipt.actual_paid_completed_barracks_present=!!paid;
 receipt.actual_barracks_envelope_verified=!!paid&&(arm==="enlarged"?paid.actual_candidate_uniform_scale===1.15&&paid.actual_candidate_full_current_triangle_sat===true:paid.actual_candidate_uniform_scale===undefined);
 // Actual source mesh bounds from exact binary streams and actual paid pose.
 const manifest=J(path.join(assets,"barracks/barracks-source.json")),binary=fs.readFileSync(path.join(assets,"barracks/geometry.bin"));assert.equal(H(binary),manifest.geometry_sha256);
 const row=s.settlement_authority.rows.find(q=>q.key==="site:3"&&q.kind==="barracks"&&q.complete);assert(row&&JSON.stringify(row.cell)===JSON.stringify(manifest.source_cell)&&Math.abs(row.pose.yaw-manifest.source_yaw)<1e-5);
 const [bx,by,bz]=row.pose.world,cy=Math.cos(row.pose.yaw),sy=Math.sin(row.pose.yaw),v=s.view,aspect=v.logical_rect[2]/v.logical_rect[3],height=v.orthographic_size;let lo=[Infinity,Infinity],hi=[-Infinity,-Infinity];
 for(const r of manifest.surfaces){const q=r.streams.position,m=r.local_matrix;for(let i=0;i<q.count;i++){const p=[binary.readFloatLE(q.offset+i*12),binary.readFloatLE(q.offset+i*12+4),binary.readFloatLE(q.offset+i*12+8)];const t=[0,1,2].map(k=>p[0]*m[k]+p[1]*m[4+k]+p[2]*m[8+k]+m[12+k]);const world=[bx+scale*(t[0]*cy+t[2]*sy),by+scale*t[1],bz+scale*(-t[0]*sy+t[2]*cy)],d=world.map((x,i)=>x-v.position[i]),dot=a=>a.reduce((sum,x,i)=>sum+x*d[i],0),pixel=[844*(.5+dot(v.basis[0])/(height*aspect)),390*(.5-dot(v.basis[1])/height)];for(let k=0;k<2;k++){lo[k]=Math.min(lo[k],pixel[k]);hi[k]=Math.max(hi[k],pixel[k]);}}}
 const roi=[Math.max(0,Math.floor(lo[0])),Math.max(0,Math.floor(lo[1])),Math.min(844,Math.ceil(hi[0])),Math.min(390,Math.ceil(hi[1]))];
 function roiPixels(png){const x=PNG.sync.read(png),bins=new Set();let mn=255,mx=0,n=0;for(let y=roi[1];y<roi[3];y++)for(let z=roi[0];z<roi[2];z++){const i=(y*844+z)*4,r=x.data[i],g=x.data[i+1],b=x.data[i+2],l=.2126*r+.7152*g+.0722*b;bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));mn=Math.min(mn,l);mx=Math.max(mx,l);n++;}return {pixels:n,bins:bins.size,luma_range:mx-mn,nonblank:n>=100&&bins.size>=8&&mx-mn>=12};}
 receipt.actual_paid_site_projected_source_roi=roi;receipt.actual_paid_site_original_native_roi=roiPixels(original);receipt.actual_paid_site_new_three_roi=roiPixels(shot);
 receipt.actual_new_keep_present=!!own;receipt.actual_current_pbr=e.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN";
 receipt.actual_game_renderer_pass=!!own&&!!paid&&receipt.actual_barracks_envelope_verified&&receipt.actual_paid_site_new_three_roi.nonblank&&receipt.actual_current_pbr&&!!e.lighting&&receipt.screenshots[0].actual_pixels.nonblank&&!receipt.errors.length&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!e.missing.length;
 receipt.actual_native_same_tick_visual_comparison=true;save();
 if(!receipt.actual_game_renderer_pass)throw Error("actual renderer visual/current coverage HOLD, preserve real screenshot");
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}})();
