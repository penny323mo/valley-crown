// Local developer-only actual 800+V281 packet replay, exact asset-only server.
'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{chromium}=require('playwright'),{PNG}=require('pngjs');
const [root0,manifest0,overlay0,pilot0,authority0,assets0,packets0,probe0,chrome,gate0,out0]=process.argv.slice(2);
const root=path.resolve(root0),out=path.resolve(out0),sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>fs.readFileSync(f),J=f=>JSON.parse(read(f)),pins=J(manifest0).files;
assert.equal(sha(read(manifest0)),'4ed968dc40cc015e146c7192f249884b539c507e6f226bf40c13d2e57355c1db');
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});
const overlay=path.resolve(overlay0),over=new Map(),served=[],denied=[],errors=[],shots=[];
const exact=(n,p,h=null)=>{const b=read(p);if(h)assert.equal(sha(b),h);over.set(n,{p,bytes:b.length,sha256:sha(b)});};
exact('runtime/dynamic-battle-scene.mjs',path.join(overlay,'runtime/dynamic-battle-scene.mjs'),'6cab086694a19157bc0d0d01c7747d195b5f13865c19746cd4569aa8723de27a');
exact('runtime/current-outpost-stock-pilot.mjs',pilot0);exact('runtime/current-outpost-stock-authority.mjs',authority0);exact('probe.mjs',probe0);
const catalog=J(path.join(assets0,'catalog.json'));exact('assets/outpost-stock/catalog.json',path.join(assets0,'catalog.json'),'3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6');
for(const r of [catalog.source_decor_shader,...Object.values(catalog.rows).map(x=>x.geometry)])exact('assets/outpost-stock/'+r.file,path.join(assets0,r.file),r.sha256);
const packetPin=J(path.join(packets0,'packet-pins.json'));assert(packetPin.schema==='vc-r281-compiled-native-detached-packet-pins/1'&&packetPin.actual_compiled_native_packet_pass===true&&!packetPin.public);
exact('fixture/packet-pins.json',path.join(packets0,'packet-pins.json'));
for(const [label,r] of Object.entries(packetPin.packet_rows)){assert(/^[0-9]+(?:-camera)?$/.test(label)&&/^[A-Za-z0-9.-]+\.json$/.test(r.file)&&Number.isSafeInteger(r.bytes));exact('fixture/'+r.file,path.join(packets0,r.file),r.sha256);assert.equal(over.get('fixture/'+r.file).bytes,r.bytes);}
const html=Buffer.from('<!doctype html><meta charset="utf-8"><title>Private detached actual R281</title><style>html,body{margin:0;width:100%;height:100%;overflow:hidden}canvas{width:100%;height:100%;display:block}</style><script type="importmap">{"imports":{"three":"./vendor/three/build/three.module.js","three/webgpu":"./vendor/three/build/three.webgpu.js","three/tsl":"./vendor/three/build/three.tsl.js","three/addons/":"./vendor/three/examples/jsm/"}}</script><canvas></canvas><script type="module" src="./probe.mjs"></script>');
const MIME={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.json':'application/json','.png':'image/png','.jpeg':'image/jpeg','.jpg':'image/jpeg','.webp':'image/webp','.glb':'model/gltf-binary','.wasm':'application/wasm','.ktx2':'image/ktx2'};
const server=http.createServer((req,res)=>{try{const u=new URL(req.url,'http://127.0.0.1'),n=decodeURIComponent(u.pathname.slice(1));if(req.method!=='GET'||u.search||n.includes('..')||n.includes('\\'))throw Error('denied path');
 if(n==='favicon.ico'){res.writeHead(204);res.end();return;}
 let b,p;if(n==='probe.html'){b=html;p={bytes:b.length,sha256:sha(b)};}else{p=over.get(n)??pins[n];if(!p)throw Error('unknown file');b=read(p.p??path.join(root,n));assert.equal(b.length,p.bytes);assert.equal(sha(b),p.sha256);}
 served.push({path:n,bytes:b.length,sha256:sha(b)});res.writeHead(200,{'Content-Type':MIME[path.extname(n)]??'application/octet-stream','Cache-Control':'no-store','Cross-Origin-Resource-Policy':'same-origin'});res.end(b);
 }catch(e){denied.push({path:req.url,error:String(e)});res.writeHead(404);res.end();}});
let context,page,closing=false;
const gate=J(gate0),receipt={schema:'vc-r281-actual-detached-signed-hosted-webgpu/1',actual_live:false,physical_iphone:false,signed_windows:true,public:false,complete:false,served,denied,errors,shots,packet_pin:packetPin,actual_source_overlays:[...over].map(([n,p])=>({path:n,bytes:p.bytes,sha256:p.sha256}))};
const save=()=>fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(receipt,null,2)+'\n');
(async()=>{
 assert.equal(sha(read(chrome)),gate.chrome_sha256);assert(gate.chrome_version&&gate.args&&gate.actual_independent_scope_sha256);
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
 const profile=path.join(path.dirname(out),'actual-r281-signed-detached-disposable');assert(!fs.existsSync(profile));
 context=await chromium.launchPersistentContext(profile,{executablePath:chrome,channel:'chrome',chromiumSandbox:true,args:gate.args,headless:gate.headless,viewport:{width:844,height:390},deviceScaleFactor:1,isMobile:false,hasTouch:true});
 page=context.pages()[0]??await context.newPage();const cdp=await context.newCDPSession(page),version=await cdp.send('Browser.getVersion');assert(['Chrome/'+gate.chrome_version,'HeadlessChrome/'+gate.chrome_version].includes(version.product));await cdp.detach();receipt.actualBrowserVersion=version;
 page.on('console',m=>{const raw=m.text();if(m.type()==='error'||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(raw))errors.push(raw);});
 page.on('pageerror',e=>errors.push(String(e)));page.on('requestfailed',r=>{if(!closing||r.failure()?.errorText!=='net::ERR_ABORTED')errors.push(r.url()+' '+JSON.stringify(r.failure()));});page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('blob:'+origin)&&!r.url().startsWith('data:'))errors.push('External request '+r.url());});
 await page.goto(origin+'/probe.html',{waitUntil:'domcontentloaded',timeout:120000});await page.waitForFunction(()=>!!window.VC_R281_DETACHED,{},{timeout:120000});await page.evaluate(()=>window.VC_R281_DETACHED.begin());
 for(const label of packetPin.order){if(String(label)==='181-camera')await page.evaluate(()=>window.VC_R281_DETACHED.begin());const x=await page.evaluate(label=>window.VC_R281_DETACHED.arm(label),String(label)),b=await page.screenshot({scale:'css',timeout:90000}),im=PNG.sync.read(b),file='actual-signed-outpost-'+label+'.png';assert.deepEqual([im.width,im.height],[844,390]);const colors=new Set();for(let i=0;i<im.data.length;i+=64){const [r,g,b]=im.data.subarray(i,i+3);colors.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));}assert(colors.size>=32,'actual nonblank render');fs.writeFileSync(path.join(out,file),b);shots.push({label,file,bytes:b.length,sha256:sha(b),actualScope:x,actualOriginalPng:true,colors:colors.size});save();}
 receipt.result=await page.evaluate(()=>window.VC_R281_DETACHED.finish());receipt.complete=shots.length===packetPin.order.length&&!errors.length&&!denied.length&&!receipt.result.errors.length;save();assert(receipt.complete,'actual signed detached source HOLD');
})().catch(e=>{errors.push(String(e.stack??e));save();process.exitCode=1;}).finally(async()=>{try{closing=true;await context?.close();}finally{server.close();save();}});
