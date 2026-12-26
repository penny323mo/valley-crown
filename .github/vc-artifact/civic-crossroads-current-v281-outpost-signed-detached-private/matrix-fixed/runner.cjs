// Local developer-only actual 800+V281 packet replay, exact asset-only server.
'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{chromium}=require('playwright'),{PNG}=require('pngjs');
const [root0,manifest0,overlay0,pilot0,authority0,assets0,packets0,probe0,chrome,gate0,out0]=process.argv.slice(2);
const root=path.resolve(root0),out=path.resolve(out0),sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>fs.readFileSync(f),J=f=>JSON.parse(read(f)),pins=J(manifest0).files;
assert.equal(sha(read(manifest0)),'4ed968dc40cc015e146c7192f249884b539c507e6f226bf40c13d2e57355c1db');
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});
const overlay=path.resolve(overlay0),over=new Map(),served=[],denied=[],errors=[],shots=[];
const exact=(n,p,h=null)=>{const b=read(p);if(h)assert.equal(sha(b),h);over.set(n,{p,bytes:b.length,sha256:sha(b)});};
exact('runtime/dynamic-battle-scene.mjs',path.join(overlay,'runtime/dynamic-battle-scene.mjs'),'4e76d6be8a295c7d685d22a5ab36c5c4edb81e5e706bae78b121f9cec2eaf98d');
exact('runtime/current-outpost-stock-pilot.mjs',pilot0,'c571dbca3a624927a5f349e7a8655031fe449b78f7c6fa68e1b9b31aa6848ca1');exact('runtime/current-outpost-stock-authority.mjs',authority0);exact('probe.mjs',probe0);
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
const gate=J(gate0),receipt={schema:'vc-r281-actual-same-native-packet-source-pixel-diagnostic/1',actual_live:false,physical_iphone:false,signed_windows:true,public:false,complete:false,served,denied,errors,shots,packet_pin:packetPin,actual_source_overlays:[...over].map(([n,p])=>({path:n,bytes:p.bytes,sha256:p.sha256}))};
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
 const neutral=await page.evaluate(()=>window.VC_R281_DETACHED.arm('181-camera'));assert.equal(neutral.packetSha256,'58b739c35f7acf704982504564d710f86531a855a984d13d57468be72abe9611');assert.equal(neutral.camera.orthographic_size,12);assert.deepEqual(neutral.actualNativeScope.actualMountedIds,[]);receipt.actualNeutralNative=neutral;await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));const neutralPng=await page.screenshot({scale:'css',timeout:90000});assert.deepEqual([PNG.sync.read(neutralPng).width,PNG.sync.read(neutralPng).height],[844,390]);const neutralFile='actual-r281-source-pixel-neutral-181-camera.png';fs.writeFileSync(path.join(out,neutralFile),neutralPng);receipt.neutralCameraShot={file:neutralFile,bytes:neutralPng.length,sha256:sha(neutralPng),actualOriginalPng:true};save();
 const native=await page.evaluate(()=>window.VC_R281_DETACHED.arm('183-camera'));assert.equal(native.packetSha256,'9b3af593fb735ac133e6fc2003573b5ee3a427f1bef163341081aadf566ad169');assert.equal(native.camera.orthographic_size,12);assert.deepEqual(native.camera,neutral.camera);receipt.actualFrozenNative=native;
 const cases=[['show-all',null],['hide-40',40],['restore-40',null],['hide-43',43],['restore-43',null],['hide-44',44],['restore-44',null]],pixels=new Map();
 for(const [label,hidden] of cases){
  const fact=await page.evaluate(id=>window.VC_R281_DETACHED.diagnostic(id),hidden);await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
  const b=await page.screenshot({scale:'css',timeout:90000}),im=PNG.sync.read(b),file='actual-r281-source-pixel-'+label+'.png';assert.deepEqual([im.width,im.height],[844,390]);fs.writeFileSync(path.join(out,file),b);pixels.set(label,im.data);shots.push({label,file,bytes:b.length,sha256:sha(b),actualOriginalPng:true,actualDiagnostic:fact});save();
 }
 const base=shots[0].actualDiagnostic,A=pixels.get('show-all'),control=[];
 const by=(q,id)=>q.rows.find(r=>r.id===id),expected={40:[319.846,225.994,369.975,263.733],43:[406.425,162.490,436.333,201.092],44:[320.845,251.841,362.565,293.253]};
 function diff(x,y,rect=null){let changed=0,significant=0,inside=0,outside=0;for(let i=0;i<x.length;i+=4){const k=i/4,p=k%844,q=Math.floor(k/844);const d=Math.max(...[0,1,2,3].map(j=>Math.abs(x[i+j]-y[i+j])));if(d>0)changed++;if(d>=8){significant++;if(rect&&p>=rect[0]&&p<=rect[2]&&q>=rect[1]&&q<=rect[3])inside++;else outside++;}}return{changed,significant,inside,outside};}
 function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 for(const id of [40,43,44]){
  const h=shots.find(q=>q.label==='hide-'+id).actualDiagnostic,r=shots.find(q=>q.label==='restore-'+id).actualDiagnostic,b0=by(base,id),h0=by(h,id),r0=by(r,id),rect=b0.actualCSSPixelBounds.map((x,i)=>i<2?Math.floor(x)-2:Math.ceil(x)+2);
  const delta=diff(A,pixels.get('hide-'+id),rect),restoration=diff(A,pixels.get('restore-'+id)),projectionMaxError=Math.max(...b0.actualCSSPixelBounds.map((x,i)=>Math.abs(x-expected[id][i])));
  const exactPose=[h,r].every(z=>equal(z.cameraMatrixWorld,base.cameraMatrixWorld)&&equal(z.cameraProjectionMatrix,base.cameraProjectionMatrix)&&z.rows.every(w=>{const x=by(base,w.id);return equal(w.matrixWorld,x.matrixWorld)&&equal(w.actualVertexWorldBounds,x.actualVertexWorldBounds)&&equal(w.actualCSSPixelBounds,x.actualCSSPixelBounds)&&w.sourceIndices===x.sourceIndices&&w.sourceVertices===x.sourceVertices;}));
  const actualMainCallbacks=base.rows.every(x=>x.mainCameraCallbacks>0)&&h.rows.every(x=>x.mainCameraCallbacks>=(x.id===id?0:1)&&(x.id!==id||x.mainCameraCallbacks===0))&&r.rows.every(x=>x.mainCameraCallbacks>0);
  control.push({id,rect,projectionMaxError,actualSameSourceWorldMatricesAndCamera:exactPose,actualMainCameraCallbacks:actualMainCallbacks,actualVisibleBaseline:delta.inside>=(id===43?40:20),actualWoodNoShadowOutsideGeometryExact:id!==43||delta.outside===0,delta,restoration,actualRestoredExactPixels:restoration.changed===0,shown:b0,hidden:h0,restored:r0});
 }
 receipt.result=await page.evaluate(()=>window.VC_R281_DETACHED.finish());receipt.control=control;receipt.actualPixelDiagnostic=true;receipt.complete=false;
 // Explicit gate is assessed only after every actual screenshot is stored.
 const allActual=shots.every(x=>{const q=x.actualDiagnostic;return q.actualGPUQueueCompleted&&!q.deviceLost&&!q.uncapturedErrors.length&&q.actualBackend==='webgpu'&&q.nativeTick===183&&q.sequence===native.sequence&&q.session===base.session&&!q.actualNativeMutation&&!q.actualOtherSourceMutation&&q.actualNoUnknownGeometry;});
 receipt.complete=!!receipt.neutralCameraShot&&shots.length===7&&allActual&&!errors.length&&!denied.length&&!receipt.result.errors.length&&control.every(x=>x.actualSameSourceWorldMatricesAndCamera&&x.projectionMaxError<=1&&x.actualMainCameraCallbacks&&x.actualVisibleBaseline&&x.actualWoodNoShadowOutsideGeometryExact&&x.actualRestoredExactPixels);save();assert(receipt.complete,'actual signed same-packet source pixel diagnostic HOLD, preserve all seven originals');
})().catch(e=>{errors.push(String(e.stack??e));save();process.exitCode=1;}).finally(async()=>{try{closing=true;await context?.close();}finally{server.close();save();}});
