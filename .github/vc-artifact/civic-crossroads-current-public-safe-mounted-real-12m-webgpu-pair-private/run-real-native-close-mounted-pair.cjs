"use strict";
// Genuine exact native packet research, NO live game or public admission.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),http=require('node:http'),assert=require('node:assert/strict'),{chromium}=require('playwright'),{PNG}=require('pngjs');
const [base0,manifestFile,prepared0,gateFile,chrome,out]=process.argv.slice(2),base=path.resolve(base0),prepared=path.resolve(prepared0),src=__dirname,W=844,H=390;
const read=f=>fs.readFileSync(f),sha=b=>crypto.createHash('sha256').update(b).digest('hex'),J=f=>JSON.parse(read(f)),manifest=J(manifestFile),gate=J(gateFile),config=J(path.join(prepared,'pair-config.json'));
assert.equal(sha(read(path.join(base,'runtime/dynamic-battle-scene.mjs'))),'61d829ce720b8eb48049fefdb059f07dcfb5f0b838dd3ea8391180c9f5a4f2f7');
assert(config.actual_stable_independently_qualified&&config.private&&!config.public&&!config.native_game_stream&&manifest.actual_combined_browser_test_pending&&!manifest.public&&sha(read(chrome))===gate.chrome_sha256&&gate.actual_independent_scope_sha256&&gate.chrome_version&&Array.isArray(gate.args));
assert.equal(process.platform,'win32');assert.equal(gate.actual_arm,'win-headless-d3d11-warp-d3d12');assert(gate.headless===true);
for(const [f,p] of Object.entries(manifest.files)){const b=read(path.join(base,f));assert.equal(b.length,p.bytes,f);assert.equal(sha(b),p.sha256,f);}
const preparedFiles=config.files;for(const [f,p] of Object.entries(preparedFiles)){const b=read(path.join(prepared,f));assert.equal(b.length,p.bytes,f);assert.equal(sha(b),p.sha256,f);}
assert.equal(sha(read(path.join(src,'runtime/dynamic-battle-scene.mjs'))),'90e9b3aa3f768bde1b9c4cfdddcb8ef5308305d7f00a8d45f92e080016a31333');
assert.equal(sha(read(path.join(src,'runtime/current-public-safe-mounted-role.mjs'))),'cf551a88fe69a0036aa78985c33e45cbe2a8a897e2417a599ec22f07d8ff2321');
const errors=[],served=[],checks=[],arms=[],pairs=[];
fs.mkdirSync(out,{recursive:true});const receipt={schema:'vc-actual-frozen-native-public-safe-mounted-webgpu-pair/1',private:true,public:false,actual_game_stream:false,actual_playable_admission:false,actual_same_camera:true,checks,arms,pairs,errors,served};
const save=()=>fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(receipt,null,2)+'\n'),ck=(v,m)=>{checks.push({ok:!!v,msg:m});save();assert(v,m)};
const mime={'.mjs':'text/javascript','.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.glb':'model/gltf-binary','.ktx2':'image/ktx2','.wasm':'application/wasm','.jpg':'image/jpeg','.webp':'image/webp'};
const server=http.createServer((req,res)=>{try{const p=decodeURIComponent(new URL(req.url,'http://local').pathname).replace(/^\//,'');if(!p||['index.html','pair.mjs','source-studio-stable-portrait.mjs','runtime/current-public-safe-mounted-role.mjs','runtime/dynamic-battle-scene.mjs'].includes(p)){const f=path.join(src,p||'index.html');const b=read(f);served.push({p,sha:sha(b)});res.writeHead(200,{'Content-Type':mime[path.extname(f)],'Cache-Control':'no-store'});res.end(b);return;}
 if(p==='pair-config.json'||Object.hasOwn(preparedFiles,p)){const f=path.join(prepared,p),b=read(f);served.push({p,sha:sha(b)});res.writeHead(200,{'Content-Type':mime[path.extname(f)]??'application/octet-stream','Cache-Control':'no-store'});res.end(b);return;}
 if(Object.hasOwn(manifest.files,p)){const f=path.join(base,p),b=read(f);served.push({p,sha:sha(b)});res.writeHead(200,{'Content-Type':mime[path.extname(f)]??'application/octet-stream','Cache-Control':'no-store'});res.end(b);return;}
 errors.push('denied '+p);res.writeHead(404);res.end('not in exact fixture');}catch(e){errors.push(String(e));res.writeHead(500);res.end('HOLD')}});
function projected(bounds,v){const [,,w,h]=v.logical_rect,aspect=w/h,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/aspect,ww=hh*aspect,project=p=>{const q=p.map((x,i)=>x-v.position[i]),dot=b=>q.reduce((r,x,i)=>r+x*b[i],0);return [W*(.5+dot(v.basis[0])/ww),H*(.5-dot(v.basis[1])/hh)]};const p=[];for(const x of [bounds.worldMin[0],bounds.worldMax[0]])for(const y of [bounds.worldMin[1],bounds.worldMax[1]])for(const z of [bounds.worldMin[2],bounds.worldMax[2]])p.push(project([x,y,z]));return [Math.floor(Math.min(...p.map(x=>x[0]))),Math.floor(Math.min(...p.map(x=>x[1]))),Math.ceil(Math.max(...p.map(x=>x[0]))),Math.ceil(Math.max(...p.map(x=>x[1])))];}
function projectedPhysicalShadow(bounds,v,lighting){
 assert.equal(lighting.lighting.solar_altitude_deg,42);
 // Same exact current live-directed-daylight source sun azimuth(-28,+19),
 // altitude42 degrees. Conservative projected shadow bounds from actual
 // source role world AABB corners projected to terrain y=0, no invented
 // screen change. Preserve separate body-only meaningful-change gate.
 const az=Math.hypot(-28,19),t=Math.tan(42*Math.PI/180),sx=(-28/az)/t,sz=(19/az)/t;
 const corners=[];for(const x of [bounds.worldMin[0],bounds.worldMax[0]])for(const y of [bounds.worldMin[1],bounds.worldMax[1]])for(const z of [bounds.worldMin[2],bounds.worldMax[2]])corners.push([x-sx*y,0,z-sz*y]);
 return projected({worldMin:[0,1,2].map(i=>Math.min(...corners.map(p=>p[i]))),worldMax:[0,1,2].map(i=>Math.max(...corners.map(p=>p[i])))},v);
}
function actualCasterSourceDelta(A,B){
 const v=A.actual_native_camera,[,,w,h]=v.logical_rect,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),ww=hh*w/h,floorMin=[Infinity,Infinity,Infinity],floorMax=[-Infinity,-Infinity,-Infinity];
 for(const x of [-1,1])for(const y of [-1,1]){const p=v.position.map((z,i)=>z+v.basis[0][i]*x*ww/2+v.basis[1][i]*y*hh/2),dir=v.basis[2].map(z=>-z);const t=-p[1]/dir[1],q=p.map((z,i)=>z+t*dir[i]);for(let i=0;i<3;i++){floorMin[i]=Math.min(floorMin[i],q[i]);floorMax[i]=Math.max(floorMax[i],q[i]);}}
 const low=[floorMin[0]-8,-1,floorMin[2]-8],high=[floorMax[0]+8,15,floorMax[2]+8];
 function ids(x){const result=[];for(const r of x.actualMountedBounds){const inside=r.worldMin.every((m,i)=>m>low[i]+.25&&r.worldMax[i]<high[i]-.25),outside=r.worldMax.some((m,i)=>m<low[i]-.25||r.worldMin[i]>high[i]+.25);assert(inside||outside,'actual mounted caster volume partial ambiguous');if(inside)result.push(r.id);}return result.sort((a,b)=>a-b);}
 const ai=ids(A),bi=ids(B);assert.deepEqual(ai,bi);assert.deepEqual(ai,[37]);
 const old=A.initial.lighting,neu=B.initial.lighting,tri=ai.length*(16717-4178),mesh=ai.length*(8-30);
 assert.equal(neu.actual_caster_triangles-old.actual_caster_triangles,tri);assert.equal(neu.actual_caster_meshes-old.actual_caster_meshes,mesh);
 const a={...old},b={...neu};for(const k of ['actual_caster_triangles','actual_caster_meshes']){delete a[k];delete b[k];}assert.deepEqual(a,b,'all other actual light/shadow/camera evidence exact');
 return{actual_mounted_actor_ids_inside_source_caster_volume:ai,actual_expected_triangle_delta:tri,actual_observed_triangle_delta:neu.actual_caster_triangles-old.actual_caster_triangles,actual_expected_mesh_delta:mesh,actual_observed_mesh_delta:neu.actual_caster_meshes-old.actual_caster_meshes,actual_every_other_light_setting_unchanged:true};
}

let browser;
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));browser=await chromium.launch({executablePath:chrome,channel:'chrome',chromiumSandbox:true,args:gate.args,headless:true});ck(await browser.version()===gate.chrome_version,'actual prior qualified Chrome executable');
const origin='http://127.0.0.1:'+server.address().port;
 const studio=await browser.newContext({viewport:{width:256,height:256},deviceScaleFactor:1,isMobile:false}),sp=await studio.newPage();
 try{await sp.goto(origin+'/?studio=stable',{waitUntil:'load'});await sp.waitForFunction(()=>!!window.__actualStablePortrait,null,{timeout:120000});const p=await sp.evaluate(()=>window.__actualStablePortrait);assert(p.proof?.actual_source_render===true&&p.proof.actual_gpu_queue_completed&&p.proof.backend==='webgpu'&&p.proof.source_asset_sha256===config.stable.catalog_row.sha256);const png=Buffer.from(p.png.replace(/^data:image\/png;base64,/,''),'base64'),im=PNG.sync.read(png);assert.equal(im.width,256);assert.equal(im.height,256);fs.writeFileSync(path.join(out,'actual-stable-source-portrait.png'),png);receipt.actualStablePortrait={status:'ACTUAL_SOURCE_PORTRAIT_PRIVATE',file:'actual-stable-source-portrait.png',bytes:png.length,sha256:sha(png),proof:p.proof};}
 catch(e){receipt.actualStablePortrait={status:'HOLD_SOURCE_PORTRAIT_ONLY',error:String(e)};}
 finally{await studio.close();save();}

for(const phase of ['close-arrived']){for(const arm of ['core','cc0']){const context=await browser.newContext({viewport:{width:W,height:H},deviceScaleFactor:3,isMobile:true,hasTouch:true}),page=await context.newPage();page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error'||/Instance dropped|Vertex attribute .* not found|WebGPUTimestampQueryPool/.test(m.text()))errors.push(m.text())});page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('blob:'+origin)&&!r.url().startsWith('data:'))errors.push('external '+r.url())});
 try{await page.goto(origin+'/?arm='+arm+'&phase='+phase,{waitUntil:'load'});await page.waitForFunction(()=>!!window.__actualMountedPair,null,{timeout:150000});const proof=await page.evaluate(()=>window.__actualMountedPair);const f=path.join(out,phase+'-'+arm+'.png');await page.screenshot({path:f,scale:'css'});const png=PNG.sync.read(read(f));const e={phase,arm,proof,png:path.basename(f),png_sha256:sha(read(f)),bytes:read(f).length};arms.push(e);save();ck(proof.status==='ACTUAL_FROZEN_NATIVE_PACKET_WEBGPU_RENDERED'&&png.width===W&&png.height===H,'actual complete genuine canvas '+phase+' '+arm);ck(!errors.length,'actual browser error-free '+phase+' '+arm);}finally{await context.close()}}
 const [a,b]=arms.filter(x=>x.phase===phase);const A=a.proof,B=b.proof;ck(A.actual_native_packet_sha256===B.actual_native_packet_sha256&&JSON.stringify(A.actual_native_camera)===JSON.stringify(B.actual_native_camera)&&A.actual_stable_source_sha256===B.actual_stable_source_sha256,'actual same packet camera stable source '+phase);
 for(const k of ['terrain','staticRows','tevy','actualCurrentBarracks','currentWoodsArt','actualCurrentWoodlandProjectionCoverage','currentTerrainArt','currentNonwoodArt','currentArchitectureContact','currentFogVeil','currentTufts'])ck(JSON.stringify(A.initial[k])===JSON.stringify(B.initial[k]),'actual identical combined scene '+k+' '+phase);
 const lightingDelta=actualCasterSourceDelta(A,B);ck(lightingDelta.actual_every_other_light_setting_unchanged,'actual exact expected one-current-mount caster source delta '+phase);ck(B.initial.draws<=A.initial.draws,'actual no draw-call increase '+phase);
 ck(JSON.stringify(A.initial.actors.filter(x=>x.kind!=='horse'))===JSON.stringify(B.initial.actors.filter(x=>x.kind!=='horse')),'actual other actors identical '+phase);
 const ab=A.actualMountedBounds.find(x=>x.id===37),bb=B.actualMountedBounds.find(x=>x.id===37),roi0=projected(ab,A.actual_native_camera),roi1=projected(bb,B.actual_native_camera),sh0=projectedPhysicalShadow(ab,A.actual_native_camera,A.initial.lighting),sh1=projectedPhysicalShadow(bb,B.actual_native_camera,B.initial.lighting);
 const union=(a,m)=>[Math.max(0,Math.min(...a.map(x=>x[0]))-m),Math.max(0,Math.min(...a.map(x=>x[1]))-m),Math.min(W,Math.max(...a.map(x=>x[2]))+m),Math.min(H,Math.max(...a.map(x=>x[3]))+m)],bodyROI=union([roi0,roi1],14),shadowROI=union([roi0,roi1,sh0,sh1],14),inROI=(r,x,y)=>x>=r[0]&&x<r[2]&&y>=r[1]&&y<r[3];
 const p0=PNG.sync.read(read(path.join(out,a.png))),p1=PNG.sync.read(read(path.join(out,b.png)));let inside=0,shadowOnly=0,outside=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(Math.max(...[0,1,2].map(c=>Math.abs(p0.data[i+c]-p1.data[i+c])))>=18){if(inROI(bodyROI,x,y))inside++;else if(inROI(shadowROI,x,y))shadowOnly++;else outside++;}}
 pairs.push({phase,actual_expected_mount_caster_delta:lightingDelta,actual_old_projected_bounds:roi0,actual_new_projected_bounds:roi1,actual_same_body_roi_xyxy:bodyROI,actual_conservative_body_plus_physical_shadow_roi_xyxy:shadowROI,actual_meaningful_pixels_body:inside,actual_meaningful_pixels_shadow_only:shadowOnly,actual_meaningful_pixels_outside:outside,actual_source_armor_shape_changed:true,actual_image_original_only:true});save();ck(inside>=100&&outside<=Math.max(25,Math.ceil(inside*.4)),'actual localized meaningful horse body change and bounded physically expected shadow/outside '+phase);
}
receipt.complete=true;save();
} )().catch(e=>{errors.push(String(e));receipt.complete=false;save();console.error(e);process.exitCode=1}).finally(async()=>{if(browser)await browser.close();server.close()});
