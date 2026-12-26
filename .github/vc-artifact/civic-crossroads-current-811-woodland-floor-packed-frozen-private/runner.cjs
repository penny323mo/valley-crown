// Local developer-only actual 800+V281 packet replay, exact asset-only server.
'use strict';
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{chromium}=require('playwright'),{PNG}=require('pngjs');
const [root0,manifest0,overlay0,authority0,packets0,probe0,chrome,gate0,out0,forest0]=process.argv.slice(2);
const root=path.resolve(root0),out=path.resolve(out0),sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>fs.readFileSync(f),J=f=>JSON.parse(read(f)),pins=J(manifest0).files;
assert.equal(sha(read(manifest0)),'74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873');
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});
const overlay=path.resolve(overlay0),over=new Map(),served=[],denied=[],errors=[],shots=[];
const exact=(n,p,h=null)=>{const b=read(p);if(h)assert.equal(sha(b),h);over.set(n,{p,bytes:b.length,sha256:sha(b)});};
exact('runtime/dynamic-battle-scene.mjs',path.join(overlay,'dynamic-battle-scene.mjs'),'f53fa570b886b129c8c2cf75a3d9ab8107f623aaab8c16f4ac10e7ed20cfb922');
exact('runtime/current-terrain-pbr-r193.mjs',path.join(overlay,'current-terrain-pbr-r193.mjs'),'5ed318fe165e67ee3ec6fe5e577d99e43b552a3f397105f7200d64abf235ff59');
exact('runtime/current-woodland-forest-floor.mjs',path.join(overlay,'current-woodland-forest-floor.mjs'),'de133d69647c3164d9f66c93490d98f31c0166d10b19f5553a67e025f37d9c1b');exact('assets/forest-floor/forest.jpg',forest0,'31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d');exact('runtime/current-outpost-stock-authority.mjs',authority0,'b8202f3adb765c9db6175e50816fa31aee298e0d06af74100fe7308b2e96b041');exact('probe.mjs',probe0);
const packetPin={schema:'vc-rts-actual-V281-native-four-headless-ridge/1',actual_native_headless:true,actual_live:false,public:false,order:['A0','B','A1'],packet_sha256:'0690d4b2d192badeb03b087f8047dea7cc378ee69d343013d6fcdba89fe87c56'};
exact('fixture/ridge-home-native-packet.json',path.join(packets0,'ridge-home-native-packet.json'),packetPin.packet_sha256);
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
 await page.goto(origin+'/probe.html',{waitUntil:'domcontentloaded',timeout:120000});await page.waitForFunction(()=>!!window.VC_R281_DETACHED,{},{timeout:120000});
 for(const label of packetPin.order){await page.evaluate(label=>window.VC_R281_DETACHED.begin(label),label);const x=await page.evaluate(label=>window.VC_R281_DETACHED.arm(label),String(label)),b=await page.screenshot({scale:'css',timeout:90000}),im=PNG.sync.read(b),file='actual-signed-forest-floor-'+label+'.png';assert.deepEqual([im.width,im.height],[844,390]);const colors=new Set();for(let i=0;i<im.data.length;i+=64){const [r,g,b]=im.data.subarray(i,i+3);colors.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));}assert(colors.size>=32,'actual nonblank render');if(label==="A0")assert.equal(sha(b),"6256a79bb0061ef34036b83fef901e97aeff6ace24bbb31c0e624cd4025f901e","same actual original baseline");fs.writeFileSync(path.join(out,file),b);shots.push({label,file,bytes:b.length,sha256:sha(b),actualScope:x,actualOriginalPng:true,colors:colors.size});save();}
 const [A,B,C]=shots.map(r=>PNG.sync.read(read(path.join(out,r.file)))),[a,b,c]=shots.map(r=>r.actualScope),raw=J(path.join(packets0,'ridge-home-native-packet.json'));
 assert(b.actualFloor.actualPackedNearestSupport&&b.actualFloor.actualSingleCoverageBinding,"exact packed nearest support source");
 const actualCells=new Set(b.actualFloor.actualRows.flatMap(r=>r.actualSupportCells.map(c=>c.join(','))));
 const nativeRows=new Map(raw.stock_art_current.rows.map(r=>[r.id,r]));
 for(const r of b.actualFloor.actualRows){const w=nativeRows.get(r.stock);assert(w&&r.left===w.left);const allowed=new Set(w.cells.map(c=>c.join(',')));for(const z of r.actualSupportCells)assert(allowed.has(z.join(',')));}
 const project=(x,z)=>{const d=[x-raw.view.position[0],-raw.view.position[1],z-raw.view.position[2]],u=raw.view.basis[0].reduce((n,x,i)=>n+x*d[i],0),v=raw.view.basis[1].reduce((n,x,i)=>n+x*d[i],0);return [422+390*u/29,195-390*v/29]};
 const quads=[...actualCells].map(k=>{const [x,z]=k.split(',').map(Number),m=raw.terrain.cell_m;return [[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]].map(([dx,dz])=>project((x+dx)*m,(z+dz)*m))});
 // Strict support projected from native cells; a 2px raster/AA tolerance only.
 function within(quad,x,y){let plus=true,minus=true;for(let i=0;i<4;i++){const a=quad[i],b=quad[(i+1)%4],dx=b[0]-a[0],dy=b[1]-a[1],v=(dx*(y-a[1])-dy*(x-a[0]))/Math.hypot(dx,dy);plus&&=v>=-2;minus&&=v<=2;}return plus||minus;}
 let changed=0,outside=0;for(let y=0;y<390;y++)for(let x=0;x<844;x++){const i=(y*844+x)*4;assert(A.data.subarray(i,i+4).equals(C.data.subarray(i,i+4)),'actual A0/A1 exact pixels');if(!A.data.subarray(i,i+4).equals(B.data.subarray(i,i+4))){changed++;if(!quads.some(q=>within(q,x+.5,y+.5)))outside++;}}
 assert.equal(a.draws,c.draws);assert.equal(b.draws,a.draws,'no new draw');for(const f of ['actualWood','actualNonwood','actualWithheldNonwood','actualActors','actualStaticRows','camera','packetSha256']){assert.deepEqual(a[f],b[f],f);assert.deepEqual(a[f],c[f],f);}
 receipt.pixels={actualA0A1PixelExact:true,changed,outside,actualProjectedFullCurrentCells:actualCells.size,rasterTolerancePx:2};save();assert(changed>=600&&outside===0,'strict actual woodland floor local pixel change');
 receipt.result=await page.evaluate(()=>window.VC_R281_DETACHED.finish());receipt.complete=shots.length===packetPin.order.length&&!errors.length&&!denied.length&&!receipt.result.errors.length;save();assert(receipt.complete,'actual signed detached source HOLD');
})().catch(e=>{errors.push(String(e.stack??e));save();process.exitCode=1;}).finally(async()=>{try{closing=true;await context?.close();}finally{server.close();save();}});
