"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http"),assert=require("node:assert/strict"),{chromium}=require("playwright"),{PNG}=require("pngjs");
const [source,assets,three,pkt,chrome,out]=process.argv.slice(2).map(p=>path.resolve(p));const J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex"),read=p=>fs.readFileSync(p);
assert(!fs.existsSync(out));fs.mkdirSync(out);fs.mkdirSync(path.join(out,"icons"));fs.mkdirSync(path.join(out,"licenses"));
const p=J(path.join(source,"portrait-source-pins.json")),a=J(path.join(assets,"verified-assets.json")),cat=J(path.join(assets,"assembled-catalog.json")),native=read(pkt);
assert(!p.public&&!a.public&&p.role_catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&a.catalog_sha256===p.role_catalog_sha256&&a.tevy_licensed_cc0_actual_cpu_decode&&H(native)===p.barracks.actual_paid_source_packet_sha256&&a.actual_r196b_barracks_source_manifest_sha256===p.barracks.source_asset_sha256);
const sourceList=["portrait-studio.mjs","role-gear-port.mjs","tevy-catalog-loader.mjs","complete-barracks-loader.mjs","bridge-client.mjs","portrait-source-pins.json"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,{file:path.join(source,f),sha256:H(read(path.join(source,f)))}]));assert(sourcePins["tevy-catalog-loader.mjs"].sha256===p.actual_tevy_loader_sha256);
const mods=new Map();function list(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const f=path.join(d,e.name);if(e.isDirectory())list(f);else if(e.isFile()&&f.endsWith(".js"))mods.set(path.relative(three,f).split(path.sep).join("/"),{file:f,sha256:H(read(f))});}}list(path.join(three,"build"));list(path.join(three,"examples/jsm"));
assert(J(path.join(three,"package.json")).version==="0.188.0"&&require("playwright/package.json").version==="1.58.0"&&require("pngjs/package.json").version==="7.0.0");
const receipt={schema:"vc-r204-actual-command-portrait-studio-receipt-v1",private:true,public:false,gameplay_screenshot:false,actual_native_world_rendered:false,actual_backend:null,source_packet_sha256:H(native),source_pins_sha256:sourcePins["portrait-source-pins.json"].sha256,source_modules:Object.fromEntries(Object.entries(sourcePins).map(([k,v])=>[k,v.sha256])),actual_browser_sha256:H(read(chrome)),entries:{},errors:[],served:[],complete:false};
const save=()=>fs.writeFileSync(path.join(out,"studio-receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const types=f=>f.endsWith(".wasm")?"application/wasm":/.(mjs|js)$/.test(f)?"text/javascript":f.endsWith(".json")?"application/json":f.endsWith(".png")||f==="favicon.ico"?"image/png":f.endsWith(".glb")?"model/gltf-binary":f.endsWith(".html")?"text/html":"application/octet-stream";
const html=Buffer.from('<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private actual source model icon studio (not gameplay)</title><link rel="icon" href="/favicon.ico"><script type="importmap">'+JSON.stringify({imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}})+'</script></head><body style="margin:0;background:transparent"><canvas id="studio" width="256" height="256" style="display:block;width:256px;height:256px;background:transparent"></canvas></body></html>');
const server=http.createServer((req,res)=>{try{
 const f=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!f.split("/").includes(".."));let b,h;
 if(f==="index.html"){b=html;h=H(b);}
 else if(f==="favicon.ico"){b=read(path.join(source,"actual-r191-icon.png"));h="08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5";assert.equal(b.length,5702);}
 else if(f==="actual-native-packet.json"){b=native;h=p.barracks.actual_paid_source_packet_sha256;}
 else if(f==="assembled-catalog.json"){b=read(path.join(assets,f));h=p.role_catalog_sha256;}
 else if(f.startsWith("__three/")){const m=mods.get(f.slice(8));assert(m);b=read(m.file);h=m.sha256;}
 else if(f.startsWith("__new/")){const m=sourcePins[f.slice(6)];assert(m);b=read(m.file);h=m.sha256;}
 else if(f.startsWith("__assets/")){const k=f.slice(9),m=a.files[k];assert(m);b=read(path.join(assets,k));h=m.sha256;assert.equal(b.length,m.bytes);}
 else throw Error("unapproved path");
 assert.equal(H(b),h);if(!receipt.served.some(q=>q.name===f))receipt.served.push({name:f,bytes:b.length,sha256:h});
 res.writeHead(200,{"content-type":types(f),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
 }catch(e){receipt.errors.push("denied actual source "+req.url);save();res.writeHead(404);res.end("denied");}});
function alpha(b){
 assert(b.readUInt32BE(16)===256&&b.readUInt32BE(20)===256&&b[24]===8&&b[25]===6,"actual PNG RGBA8 only");
 const x=PNG.sync.read(b);let bg=0,fg=0,partial=0,l=256,t=256,r=-1,bot=-1,colors=new Set(),edge=0;
 for(let y=0;y<256;y++)for(let z=0;z<256;z++){const i=(y*256+z)*4,q=x.data[i+3];if(q===0)bg++;else{l=Math.min(l,z);t=Math.min(t,y);r=Math.max(r,z);bot=Math.max(bot,y);if(y<3||z<3||y>=253||z>=253)edge++;if(q<255)partial++;}if(q>=128){fg++;colors.add(((x.data[i]>>4)<<8)|((x.data[i+1]>>4)<<4)|(x.data[i+2]>>4));}}
 return {transparent_pixels:bg,foreground_pixels:fg,partial_alpha_pixels:partial,actual_alpha_bounds:[l,t,r+1,bot+1],actual_rgb_bins:colors.size,edge_nontransparent_pixels:edge,pass:bg>=8000&&fg>=1500&&colors.size>=24&&edge===0&&l>=5&&t>=5&&r<=250&&bot<=250};
}
function copyLicense(ref){
 const f=ref.file;assert(f.startsWith("licenses/")&&!f.split("/").includes(".."));let b;
 if(f.startsWith("licenses/tevy/"))b=read(path.join(source,"portrait-licenses",path.basename(f)));else b=read(path.join(assets,f));
 assert(b.length===ref.bytes&&H(b)===ref.sha256,"actual source license identity "+f);
 const d=path.join(out,f);if(!fs.existsSync(d)){fs.mkdirSync(path.dirname(d),{recursive:true});fs.writeFileSync(d,b,{flag:"wx"});}else assert(H(read(d))===ref.sha256);
}
let browser;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 browser=await chromium.launch({executablePath:chrome,channel:"chromium",headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader","--no-sandbox","--disable-dev-shm-usage"]});
 const ctx=await browser.newContext({viewport:{width:256,height:256},deviceScaleFactor:1,serviceWorkers:"block"}),page=await ctx.newPage();
 page.on("pageerror",e=>{receipt.errors.push(String(e));save();});page.on("console",e=>{const s=e.text();if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(s)){receipt.errors.push(s);save();}});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("external request");save();}});page.on("response",r=>{if(r.status()>=400){receipt.errors.push("actual HTTP "+r.status()+" "+r.url());save();}});
 await page.goto(origin+"/index.html");
 await page.evaluate(async()=>{
  const {createPortraitStudio}=await import("/__new/portrait-studio.mjs"),{validateSnapshot}=await import("/__new/bridge-client.mjs"),base=location.origin+"/__assets/";
  const p=await(await fetch("/__new/portrait-source-pins.json",{cache:"no-store"})).json(),c=await(await fetch("/assembled-catalog.json",{cache:"no-store"})).json(),packet=await(await fetch("/actual-native-packet.json",{cache:"no-store"})).arrayBuffer(),ba=await(await fetch(base+"barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  window.__portraitStudio=await createPortraitStudio({canvas:document.querySelector("#studio"),base,pins:p,catalog:c,validateSnapshot,packetBytes:packet,barracksAudit:ba});
 });
 const names=["worker-team0","spear-team0","bow-team0","tevy-housing","tevy-market","tevy-keep","complete-barracks"];
 for(const name of names){
  const r=await page.evaluate(async key=>await window.__portraitStudio.render(key),name),proof=r.proof;assert(proof.backend==="webgl2"&&proof.actual_source_render&&proof.actual_canvas_direct_png&&proof.actual_alpha_context&&proof.gameplay_screenshot===false&&proof.native_world_capture===false);
  const expected=p.roles[name]??p.tevy[name]??p.barracks;assert(proof.source_asset_sha256===(expected.sha256??expected.source_asset_sha256)&&proof.source_triangles===expected.source_triangles);assert.deepEqual(proof.license_refs,expected.license_refs);
  for(const ref of proof.license_refs)copyLicense(ref);
  const b=Buffer.from(r.png.slice("data:image/png;base64,".length),"base64"),file="icons/"+name+".png";
  assert(b.length>256&&b.length<512000);fs.writeFileSync(path.join(out,file),b,{flag:"wx"});const pixels=alpha(b);
  receipt.entries[name]={file,bytes:b.length,sha256:H(b),source_asset_sha256:proof.source_asset_sha256,source_triangles:proof.source_triangles,backend:"webgl2",license_refs:proof.license_refs,actual_source_render:true,alpha:pixels,actual_studio_proof:proof};receipt.actual_backend="webgl2";save();
  assert(pixels.pass,"actual transparent/full padded portrait silhouette "+name);
 }
 assert(!receipt.errors.length&&Object.keys(receipt.entries).length===7);
 const manifest={schema:"vc-actual-command-portraits-v1",private:true,public:false,gameplay_screenshot:false,actual_source_render:true,backend:"webgl2",size:[256,256],entries:Object.fromEntries(Object.entries(receipt.entries).map(([k,r])=>[k,{file:r.file,bytes:r.bytes,sha256:r.sha256,source_asset_sha256:r.source_asset_sha256,source_triangles:r.source_triangles,backend:r.backend,license_refs:r.license_refs,actual_source_render:true}]))};
 fs.writeFileSync(path.join(out,"command-portraits.json"),JSON.stringify(manifest,null,2)+"\n",{flag:"wx"});receipt.manifest_sha256=H(read(path.join(out,"command-portraits.json")));receipt.complete=true;save();
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}})();
