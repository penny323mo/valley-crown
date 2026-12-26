'use strict';
const {makeLiveRawProof}=require('./live-raw-input-proof.cjs');const {selectRealStableActor}=require('./actual-v4-stable-actor-selection.cjs');
const {actualV4VisualGates,actualCanvasWitness,visibleOriginalPng}=require('./actual-current-v4-visual-gates.cjs');
const {isDeepStrictEqual}=require('node:util');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{createRequire}=require('node:module');
const [mat,chrome,out,reviewPath,countReviewPath]=process.argv.slice(2).map(x=>path.resolve(x));assert(mat&&chrome&&out&&!fs.existsSync(out));fs.mkdirSync(out);
const transfer=path.join(mat,'transfer'),site=path.join(mat,'site-v4'),D=path.join(transfer,'runtime'),A=path.join(transfer,'assets');
const R=createRequire(path.join(transfer,'package.json')),{chromium}=R('playwright'),{PNG}=R('pngjs');
const read=f=>fs.readFileSync(f),J=f=>JSON.parse(read(f)),H=b=>crypto.createHash('sha256').update(b).digest('hex'),row=b=>({bytes:b.length,sha256:H(b)});
const siteFiles=J(path.join(mat,'site-v4-manifest.json')),asset=J(path.join(A,'verified-assets.json')),catalog=J(path.join(A,'assembled-catalog.json'));const actualNew=J(path.join(mat,'actual-new-v4-official-pin.json')),eq=J(path.join(mat,'actual-prior-v4-two-gdc-comparison-proof.json'));assert(actualNew.actual_independent_artifact_pass&&!actualNew.actual_browser_qualified&&!actualNew.public&&siteFiles['index.pck'].sha256===actualNew.pack.sha256&&eq.actual_private_v4_native_and_import_proof===true&&eq.new_pack.sha256===actualNew.pack.sha256&&eq.prior_pack.sha256==='97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22'&&eq.actual_r252k_prior_pack.sha256==='2b8176dbdba5b251f87103d8898d44c69a1cd9d8abafcb05fec2e9c0d36763fe'&&eq.actual_r268d_safe_viewport_proof_sha256&&eq.actual_title_and_save_source_unchanged===true&&eq.changed_only.length===2&&eq.changed_only.includes('frontier_v21_crossroads_webgpu_bridge.gdc')&&eq.changed_only.includes('frontier_v15_civic_crossroads_product_landscape_view.gdc')&&eq.exact_other_prior_raw_entries===1775);assert.equal(H(read(path.join(A,'assembled-catalog.json'))),asset.catalog_sha256);assert.equal(catalog.statics.filter(x=>x.key.startsWith('flag:')&&x.key.includes(':team:')).length,6);
const gate=J(path.join(transfer,'actual-windows-webgpu-gate.json'));assert(process.platform==='win32'&&gate.actual_same_tab_backend_admission===true&&gate.actual_three_webgpu_compositor_pass===true&&H(read(chrome))===gate.chrome_sha256);
const W=844,VH=390,shell='index-regional-royal.html',importmap='<script type="importmap">'+JSON.stringify({imports:{three:'/__three/build/three.module.js','three/webgpu':'/__three/build/three.webgpu.js','three/tsl':'/__three/build/three.tsl.js','three/addons/':'/__three/examples/jsm/'}})+'</script>';
const html=read(path.join(site,shell));assert.deepEqual(row(html),siteFiles[shell]);assert.equal((html.toString().match(/<head>/g)||[]).length,1);
const shellDerived=Buffer.from(html.toString().replace('<head>','<head>'+importmap));
const seeds=J(path.join(mat,'exact-disposable-native-seeds.json'));assert.equal(Object.keys(seeds).length,7);
const receipt={schema:'vc-r252o-actual-private-v4-safe-paused-render/1',actual_browser:true,actual_rendered_live:false,actual_gameplay_qualified:false,public:false,viewport:[W,VH],status:'HOLD_PENDING',source_pck:siteFiles['index.pck'],actual_reviewed_anchor_prior_pck:eq.prior_pack,actual_title_and_save_source_unchanged:true,actual_shell_source:row(html),derived_shell:row(shellDerived),seed_hashes:Object.fromEntries(Object.entries(seeds).map(([k,v])=>[k,H(Buffer.from(v))])),checks:[],screenshots:[],served:[],errors:[]};
const save=()=>fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(receipt,null,2)+'\n'),ck=(c,m)=>{receipt.checks.push({ok:!!c,msg:m});save();assert(c,m)};
const runtimePins=new Map(),assetPins=asset.files,three=path.join(transfer,'node_modules','three');assert.equal(J(path.join(three,'package.json')).version,'0.188.0');
for(const k of fs.readdirSync(D))if(/\.(mjs|js|css|json|png)$/.test(k))runtimePins.set(k,row(read(path.join(D,k))));
function mime(f){return f.endsWith('.wasm')?'application/wasm':/\.(js|mjs)$/.test(f)?'text/javascript':f.endsWith('.html')?'text/html':f.endsWith('.css')?'text/css':f.endsWith('.png')?'image/png':/\.jpe?g$/.test(f)?'image/jpeg':f.endsWith('.json')?'application/json':'application/octet-stream'}
const server=http.createServer((req,res)=>{try{
 let name=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname.slice(1));assert(!name.split('/').includes('..')&&!name.includes('\\'));let b;
 if(name==='__seed.html')b=Buffer.from('<!doctype html><title>isolated fixture only</title>');
 else if(name===shell)b=shellDerived;
 else if(name==='favicon.ico'){b=read(path.join(site,'index.icon.png'));assert.deepEqual(row(b),siteFiles['index.icon.png']);}
 else if(name.startsWith('__new/')){let k=name.slice(6);assert(runtimePins.has(k));b=read(path.join(D,k));assert.deepEqual(row(b),runtimePins.get(k));}
 else if(name.startsWith('__assets/')){let k=name.slice(9);assert(assetPins[k]);b=read(path.join(A,k));assert.deepEqual(row(b),assetPins[k]);}
 else if(name.startsWith('__three/')){let k=name.slice(8);assert((k.startsWith('build/')||k.startsWith('examples/jsm/'))&&k.endsWith('.js'));b=read(path.join(three,k));}
 else{assert(siteFiles[name]);b=read(path.join(site,name));assert.deepEqual(row(b),siteFiles[name]);}
 if(!receipt.served.some(x=>x.name===name))receipt.served.push({name,...row(b)});
 res.writeHead(200,{'content-type':name==='favicon.ico'?'image/png':mime(name),'content-length':b.length,'cache-control':'no-store','cross-origin-opener-policy':'same-origin','cross-origin-embedder-policy':'require-corp','cross-origin-resource-policy':'same-origin'});res.end(b);
}catch(e){receipt.errors.push('denied '+req.url);save();res.writeHead(404);res.end('denied');}});
const inline=f=>read(path.join(D,f)).toString().replace(/^import .*;\r?$/gm,'').replace(/^export /gm,'');
const early=inline('riverwood-authority.mjs')+'\n'+inline('bridge-client.mjs')+'\n'+inline('host-external-draw-lease.mjs')+`
const q={errors:[],received:0,attached:0,detached:0,replies:[],requests:[],latest:null,game:null,rawCount:0,rawRows:[],rawLast:null,attachTimes:[],detachTimes:[]};
q.client=installBridge(window,{riverwoodLive:true,artDelta:false,nonwoodArt:false,onSnapshot:s=>{q.received++;q.latest=s},onReply:p=>{q.replies.push(p);q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach,detach=host.detach,receive=host.receive;
host.attach=cb=>{q.attached++;q.attachTimes.push(performance.now());return attach.call(host,cb)};
host.detach=()=>{q.detached++;q.detachTimes.push(performance.now());return detach.call(host)};
host.receive=encoded=>{q.rawCount++;try{const wire=JSON.parse(encoded),s=wire?.snapshot;q.rawLast=encoded;const r={at:performance.now(),type:wire.type??null,active:s?.active??null,lineage:s?.lineage??null,tick:s?.tick??null,paused:s?.paused??null,input:s?.input_allowed??null,session:s?.session??null,sequence:s?.sequence??null,riverwood_live:s?.riverwood_live??null,lifecycle:s?.hud?.lifecycle_state??null,native_draw_budget:s?.native_draw_budget??null};q.rawRows.push(r);if(q.rawRows.length>32)q.rawRows.shift();}catch(e){q.errors.push("diagnostic wire parse "+String(e))}return receive.call(host,encoded)};
host.art_profile="r188-current-stock";host.grand_slot_commands="r198-current-grand-v1";q.drawLease=createNativeDrawLease(host);host.native_viewport_3d_profile="r252o-riverwood-viewport-safe-title-v1";host.native_draw_profile="";q.project=worldToLogical;window.__R252d=q;`;
const known=J(path.join(mat,'known-native-anchors-844.json'));
assert(reviewPath&&countReviewPath&&H(read(countReviewPath))==='363a8681fd0f9ba01d0de23899767009a5d049b5ec490e33f640a5e678439686');const picked=J(reviewPath),countReviewed=J(countReviewPath);
for(const r of [picked,countReviewed])assert(r.scope==='actual-v4-844-web-reviewed-exact-labels'&&r.source_pck===eq.prior_pack.sha256&&Array.isArray(r.anchors)&&r.anchors.length===1);
assert(picked.anchors[0].id==='continueRiverwood4-v4-picker'&&countReviewed.anchors[0].id==='continue4-v4-count');const reviewed={...picked,anchors:[countReviewed.anchors[0],picked.anchors[0]]};
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,'base64');assert.equal(H(b),c.sha256);const r=PNG.sync.read(b),[l,t,x2,y2]=c.rect;assert.deepEqual([r.width,r.height],[x2-l,y2-t]);let sum=0,big=0,n=0;for(let y=t;y<y2;y++)for(let x=l;x<x2;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*r.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-r.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==='web'?6:12)&&big/n<=(a.kind==='web'?.08:.18);});}
let context;
(async()=>{try{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
 context=await chromium.launchPersistentContext(path.join(out,'isolated-profile'),{executablePath:chrome,channel:'chrome',chromiumSandbox:true,headless:gate.headless,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:gate.args,serviceWorkers:'block'});
 await context.addInitScript({content:early});const page=context.pages()[0]??await context.newPage();page.on('pageerror',e=>{receipt.errors.push(String(e));save()});page.on('console',e=>{if(e.type()==='error'||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(e.text())){receipt.errors.push('console '+e.type()+': '+e.text());(receipt.consoleChronology??=[]).push({at:Date.now(),stage:receipt.diagnosticStage??'before-pick',message:e.text()});save()}});page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!r.url().startsWith('blob:')&&!r.url().startsWith('data:')){receipt.errors.push('external request '+r.url());save()}});
 const storage=()=>page.evaluate(()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])));
 await page.goto(origin+'/__seed.html');ck(Object.keys(await storage()).length===0,'fresh isolated test origin, no user storage');
 await page.evaluate(s=>{for(const [k,v]of Object.entries(s))localStorage.setItem(k,v)},seeds);ck(JSON.stringify(await storage())===JSON.stringify(seeds),'exact disposable R252b native bytes copied into isolated namespace, no generated saves');
 await page.goto(origin+'/'+shell,{waitUntil:'domcontentloaded'});
 const capture=async name=>{const b=await page.screenshot({scale:'css',timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);fs.writeFileSync(path.join(out,name+'.png'),b,{flag:'wx'});receipt.screenshots.push({name:name+'.png',...row(b),actual_original_png:true});save();return {b,im}};
 const cdp=await context.newCDPSession(page);
 const REQUIRED_GEOMETRY={viewport:[844,390],dpr:3,canvas:[2532,1170],rect:[0,0,844,390],visible:'visible'};
 const GEOM_EXPR="(()=>{const q=document.querySelector('#canvas'),r=q?.getBoundingClientRect();return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:document.visibilityState};})()";
 async function geometryRaw(){const r=await cdp.send('Runtime.evaluate',{expression:GEOM_EXPR,returnByValue:true});assert(!r.exceptionDetails);return r.result.value;}
 function exactGeometry(g){assert.deepEqual(g,REQUIRED_GEOMETRY,'HOLD exact DPR/CSS/backing canvas geometry changed');return g;}
 function cssImage(raw){
  const src=PNG.sync.read(raw);
  if(src.width===W&&src.height===VH)return {bytes:raw,method:'CDP-direct-css-identity',dimensions:[src.width,src.height]};
  assert.deepEqual([src.width,src.height],[W*3,VH*3],'HOLD unexpected actual backing PNG size');
  const out=new PNG({width:W,height:VH});
  for(let y=0;y<VH;y++)for(let x=0;x<W;x++){const t=(y*W+x)*4;for(let k=0;k<4;k++){let sum=0;for(let v=0;v<3;v++)for(let u=0;u<3;u++)sum+=src.data[((y*3+v)*src.width+x*3+u)*4+k];out.data[t+k]=Math.floor((sum+4)/9);}}
  return {bytes:PNG.sync.write(out),method:'CDP-backing-3x3-box-average-round-nearest',dimensions:[src.width,src.height]};
 }
 async function timedCapture(){let timer;try{return await Promise.race([cdp.send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false,optimizeForSpeed:true}),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error('HOLD actual bounded CDP screenshot timeout')),45000))]);}finally{clearTimeout(timer);}}
 const reviewedRects={'continue4-v4-count':{source:'4d2168919f466ba4d27ef2b55665366c0f1f5c127937ff3aba1690f59c52dac7',rect:[384,199,493,253]},'continueRiverwood4-v4-picker':{source:'8ec8f2ca4a84d6bfe86347c6d9f1ad041ca37158750249ca504cde8c50e9bced',rect:[252,251,592,317]}};
 async function tapAnchor(a){
  ck(!!a,'exact reviewed genuine raw anchor exists');
  const reviewedRect=reviewedRects[a.id];
  if(reviewedRect)assert(a.actual_original_png_sha256===reviewedRect.source);
  const [l,t,r,bt]=reviewedRect?.rect??a.buttonRect,[x,y]=a.point;
  assert(r-l>=44&&bt-t>=44&&x>=l&&x<r&&y>=t&&y<bt&&l>=0&&r<=W&&t>=0&&bt<=VH,'exact reviewed actual native button bounds');
  let stale=0,last=null;
  function retain(prefix,raw,c,timing,used){
   const filename=prefix+'.png',backing=prefix+'-actual-backing.png';
   fs.writeFileSync(path.join(out,filename),c.bytes,{flag:'wx'});
   let rawFile=null;if(c.method!=='CDP-direct-css-identity'){fs.writeFileSync(path.join(out,backing),raw,{flag:'wx'});rawFile=backing;}
   receipt.screenshots.push({name:filename,...row(c.bytes),actual_original_png:c.method==='CDP-direct-css-identity',actual_backing_original_png:rawFile,actual_backing_sha256:H(raw),actual_backing_bytes:raw.length,actual_backing_dimensions:c.dimensions,conversion:c.method,actual_verified_crop:timing.matched,point:a.point,buttonRect:[l,t,r,bt],superseded_no_tap:!used,...timing});save();
  }
  const deadline=Date.now()+240000;
  for(let i=0;i<50&&Date.now()<deadline;i++){
   const geometryBeforeBeganMs=Date.now(),before=await geometryRaw(),geometryBeforeEndedMs=Date.now();
   try{exactGeometry(before)}catch(e){(receipt.actualGeometryHolds??=[]).push({anchor:a.id,before,at:geometryBeforeEndedMs,noTap:true});save();throw e;}
   const captureStartedMs=Date.now(),response=await timedCapture(),capturedAtMs=Date.now(),raw=Buffer.from(response.data,'base64');
   const geometryAfterBeganMs=Date.now(),after=await geometryRaw(),geometryAfterEndedMs=Date.now();
   let c;
   try{exactGeometry(after);c=cssImage(raw);}catch(e){const name='HOLD-actual-backing-'+a.id+'-'+i+'.png';fs.writeFileSync(path.join(out,name),raw,{flag:'wx'});receipt.screenshots.push({name,...row(raw),actual_original_png:true,superseded_no_tap:true,geometryBefore:before,geometryAfter:after,capturedAtMs,geometryAfterEndedMs,actual_geometry_or_size_HOLD:String(e)});save();throw e;}
   const im=PNG.sync.read(c.bytes),matched=matches(im,a);
   let timing={matched,geometryBefore:before,geometryAfter:after,geometryBeforeBeganMs,geometryBeforeEndedMs,captureStartedMs,capturedAtMs,geometryAfterBeganMs,geometryAfterEndedMs,geometrySource:'same-CDP-queue-exact-before-after',captureBackend:'CDP.Page.captureScreenshot-persistent-no-clip'};
   last={raw,c,timing};
   if(!matched){await page.waitForTimeout(400);continue;}
   // Original QA age starts at the genuine screenshot-completion timestamp.
   // No disk/receipt write, no geometry RPC, between exact post-RPC and touch.
   const tapStarted=Date.now(),age=tapStarted-capturedAtMs;
   if(age<0||age>10000){retain('superseded-'+a.id+'-'+(++stale),raw,c,{...timing,age_ms:age},false);if(stale>=3)throw Error('HOLD strict 10s actual same-anchor completion age, no raw touch: '+a.id);continue;}
   await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,radiusX:1,radiusY:1,force:1,id:0}]});
   await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
   const tapCompleted=Date.now();
   retain('anchor-'+a.id,raw,c,{...timing,age_ms:age,actual_raw_send_ms:tapStarted,actual_raw_completed_ms:tapCompleted,actual_raw_transport:'CDP.Input.dispatchTouchEvent-real-touchStart-touchEnd'},true);return;
  }
  if(last)retain('HOLD-last-anchor-'+a.id,last.raw,last.c,last.timing,false);
  throw Error('HOLD genuine label or geometry not matched: '+a.id);
 }
 // The initial shell HTML canvas can still be 300x150 while Godot is
 // starting. This readiness poll has no input. Only the exact prior admitted
 // DPR/CSS/backing geometry unlocks the first reviewed screenshot.
 function geometryReady(actual){try{exactGeometry(actual);return true;}catch{return false;}}
 receipt.actualInitialGeometrySamples=[];let initialReady=false,lastGeometry=null;
 const readyDeadline=Date.now()+120000;
 for(let i=0;Date.now()<readyDeadline;i++){
  const g=await geometryRaw(),at=Date.now(),same=JSON.stringify(g)===JSON.stringify(lastGeometry);
  if(!same||i%10===0)receipt.actualInitialGeometrySamples.push({at,geometry:g,exactReady:geometryReady(g),noTouch:true});
  lastGeometry=g;
  if(geometryReady(g)){initialReady=true;receipt.actualInitialGeometryReady={at,actual:g};save();break;}
  await page.waitForTimeout(500);
 }
 if(!initialReady){
  const response=await timedCapture(),raw=Buffer.from(response.data,'base64'),name='HOLD-initial-actual-canvas-not-ready.png';
  fs.writeFileSync(path.join(out,name),raw,{flag:'wx'});receipt.screenshots.push({name,...row(raw),actual_original_png:true,superseded_no_tap:true,actual_geometry_or_size_HOLD:'initial exact geometry never became ready',geometry:lastGeometry});save();throw Error('HOLD bounded actual initial canvas readiness; no raw touch');
 }
 for(const id of ['primary','civic','crossroads'])await tapAnchor(known.find(a=>a.id===id));
 // Separate actual current Web discovery at the previously unreviewed 4-choice UI.
 // No coordinates are guessed by source. A subsequent exact review file may
 // contain count Continue and v4 row; each still passes live screenshot crop.
 if(!reviewed?.anchors.some(a=>a.id==='continue4-v4-count')){await page.waitForTimeout(1200);await capture('HOLD-unreviewed-current-four-lineage-count-menu');ck(JSON.stringify(await storage())===JSON.stringify(seeds),'all seven exact slots unchanged');receipt.status='HOLD_ACTUAL_COUNT_MENU_REVIEW';save();return;}
 await tapAnchor(reviewed.anchors.find(a=>a.id==='continue4-v4-count'));
 if(!reviewed.anchors.some(a=>a.id==='continueRiverwood4-v4-picker')){await page.waitForTimeout(1200);await capture('HOLD-unreviewed-current-four-lineage-picker');ck(JSON.stringify(await storage())===JSON.stringify(seeds),'all seven exact slots unchanged');receipt.status='HOLD_ACTUAL_V4_PICKER_REVIEW';save();return;}
 await tapAnchor(reviewed.anchors.find(a=>a.id==='continueRiverwood4-v4-picker'));

 // Native cold state must be genuinely active and exact, no frozen replay.
 await page.waitForFunction(()=>{const q=window.__R252d,s=q?.client.snapshot,n=s?.native_viewport_recovery;return s?.active===true&&s.lineage===4&&s.tick===479&&s.paused===true&&!s.input_allowed&&s.riverwood_live?.actual_product_scope===true&&n?.profile==='r252o-riverwood-viewport-safe-title-v1'&&n.actual_viewport_disable_3d===true&&n.hold===false&&n.actual_native_battle_attached===true;},null,{timeout:120000});
 receipt.actual_cold_restored=await page.evaluate(()=>window.__R252d.client.snapshot);save();
 const priorPath=path.join(mat,'actual-prior-v4-native-authority-packet.json');assert.equal(H(read(priorPath)),'17e25d344c16514aafd7c77e838a158ba43a82ecb072f0d9a2191458ac4b97bb');const prior=J(priorPath),restored=receipt.actual_cold_restored;const exact={};for(const k of ['sites','stocks','flags','keeps','settlement_authority','stock_art_current','view'])exact[k]=isDeepStrictEqual(restored[k],prior[k]);exact.bank=isDeepStrictEqual(restored.hud.bank,prior.hud.bank);for(const k of ['current_b64','explored_b64','known_terrain_b64'])exact[k]=restored.terrain[k]===prior.terrain[k];receipt.actual_prior_native_authority_exact=exact;save();ck(Object.values(exact).every(Boolean),'actual prior legal paid/native current authority and camera/fog exact');
 ck(JSON.stringify(await storage())===JSON.stringify(seeds),'actual cold seven exact raw slots before new GPU');
 ck(receipt.actual_cold_restored.hud.bank.join(',')==='203,139,104'&&receipt.actual_cold_restored.sites.some(x=>x.kind==='housing'&&x.done&&x.owner===0)&&receipt.actual_cold_restored.sites.some(x=>x.kind==='barracks'&&x.done&&x.owner===0),'actual paid village and exact prior bank');
 const priorNativePng=await capture('actual-v4-native-cold-authority-only');
 await page.addStyleTag({url:origin+'/__new/battle-console.css'});await page.addStyleTag({url:origin+'/__new/portrait-command-deck.css'});
 await page.evaluate(async({c,base})=>{const q=window.__R252d,m=await import('/__new/hosted-integrate.mjs'),bm=await(await fetch(base+'barracks/barracks-source.json')).arrayBuffer(),ba=await(await fetch(base+'barracks/independent-barracks-source-audit.json')).json();
 q.game=await m.openActualHostedGame({client:q.client,catalog:c,assetBase:base,nativeCanvas:document.querySelector('canvas#canvas'),expectedBackend:'webgpu',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu',barracksBase:base+'barracks/',barracksManifestPin:{file:'barracks-source.json',bytes:bm.byteLength,sha256:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'},barracksIndependentAudit:ba,portraitBase:base+'portraits/',portraitManifestPin:{file:'command-portraits.json',bytes:18225,sha256:'6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff'},tevyBase:base+'tevy/',decoderBase:base+'tevy-decoders/',terrainAssetBase:base+'terrain-pbr/',woodlandAssetBase:base+'woodland/',candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,drawLease:q.drawLease,safeViewportRecovery:true,privateStockBatchReview:true,candidatePaidMass:true,candidateNonwood:false,onEvidence:e=>{if(e.kind==='ui-routed-request')q.requests.push(e)},onError:e=>q.errors.push(String(e))});
 },{c:catalog,base:origin+'/__assets/'});
 const pair=await page.evaluate(()=>window.__R252d.game.actualStockBatchPreloaderPair);
 assert(pair?.schema==="vc-r252y-actual-same-native-paused-warmed-abab-stock-batch/1"&&pair.actualSameCapturedNativePacket&&pair.actualUnchangedCurrentPausedAuthority&&pair.actualNoLeaseRenewedForStalePacket&&pair.actualNoNativeInput&&pair.actualCapturedTick===479&&pair.baseline.actualSourceSequence===pair.candidate.actualSourceSequence&&pair.baseline.actualSourceSequence===pair.actualCapturedSequence&&pair.baseline.actualSameSceneNoAnimationAdvance&&pair.candidate.actualSameSceneNoAnimationAdvance&&[pair.baselineReplay,pair.candidateRestore].every(q=>q.actualSourceSequence===pair.actualCapturedSequence&&q.actualSourceTick===pair.actualCapturedTick&&q.actualSameCurrentModel&&q.actualSameSceneNoAnimationAdvance&&q.actualSameFog));
 const images=[];for(const k of ["baseline","candidate","baselineReplay","candidateRestore"]){const x=pair[k],b=Buffer.from(x.canvas.png,"base64"),im=PNG.sync.read(b),f="actual-stock-batch-"+k+"-same-current-canvas.png";assert(b.length===x.canvas.bytes&&im.width===x.canvas.width&&im.height===x.canvas.height);fs.writeFileSync(path.join(out,f),b,{flag:"wx"});images.push(im);x.actualOriginalCanvasPng={file:f,sha256:H(b),bytes:b.length,dimensions:[im.width,im.height],actualNativeCurrentCanvasReadback:true};delete x.canvas.png;}
 receipt.actual_stock_batch_pair=pair;save();const [old,newer]=images;assert.deepEqual([old.width,old.height],[newer.width,newer.height]);let changed=0,bins=new Set();for(let i=0;i<old.data.length;i+=4){const r=old.data[i],g=old.data[i+1],b=old.data[i+2];bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));if(old.data[i]!==newer.data[i]||old.data[i+1]!==newer.data[i+1]||old.data[i+2]!==newer.data[i+2]||old.data[i+3]!==newer.data[i+3])changed++}
 const actualAllFourIdentical=changed===0&&images.slice(2).every(im=>im.width===old.width&&im.height===old.height&&Buffer.from(im.data).equals(Buffer.from(old.data)));receipt.actual_stock_batch_pixel_proof={pixel_count:old.width*old.height,changed_pixels:changed,actual_rgb_bins:bins.size,actual_original_canvas_packets:true,actual_all_four_identical:actualAllFourIdentical};save();
 const L=pair.baseline.lighting,M=pair.candidate.lighting,e=pair.candidate.actualCurrentStaticStockBatch;
 const arms=[pair.baseline,pair.candidate,pair.baselineReplay,pair.candidateRestore];const actualWarmABAB=arms.every((q,i)=>Number.isSafeInteger(q.actualSampleFrame)&&q.actualSampleFrame===q.actualSampleFrameAfter&&q.actualSampleFrame>q.warmFrame&&q.warmDraws===q.draws&&(!i||q.warmFrame>arms[i-1].actualSampleFrame)&&q.actualSourceSequence===pair.actualCapturedSequence&&q.actualSameSceneNoAnimationAdvance&&!q.actualDeviceHealth.lost&&!q.actualDeviceHealth.uncaptured.length&&JSON.stringify(q.lighting.actual_shadow_fit)===JSON.stringify(L.actual_shadow_fit)&&q.lighting.actual_caster_meshes===L.actual_caster_meshes&&q.lighting.actual_caster_triangles===L.actual_caster_triangles&&q.lighting.shadow_world_units_per_texel===L.shadow_world_units_per_texel)&&arms[0].draws===arms[2].draws&&arms[1].draws===arms[3].draws;receipt.actual_stock_batch_pixel_proof.actual_warmed_abab=actualWarmABAB;save();
 ck(actualWarmABAB&&actualAllFourIdentical&&changed===0&&bins.size>=32&&Number.isSafeInteger(pair.baseline.draws)&&pair.baseline.draws>0&&Number.isSafeInteger(pair.candidate.draws)&&pair.candidate.draws>0&&pair.candidate.draws<pair.baseline.draws&&pair.candidate.draws<=284&&e.actual_original_draw_units_replaced>e.actual_batched_draw_units&&e.actual_max_world_matrix_delta<=2e-6&&e.actual_same_original_geometry_material&&e.actual_source_entities_added===0&&L.actual_caster_meshes===M.actual_caster_meshes&&L.actual_caster_triangles===M.actual_caster_triangles&&JSON.stringify(L.actual_shadow_fit)===JSON.stringify(M.actual_shadow_fit)&&L.shadow_world_units_per_texel===M.shadow_world_units_per_texel&&M.shadow_world_units_per_texel<=.04&&!pair.baseline.actualDeviceHealth.lost&&!pair.candidate.actualDeviceHealth.lost&&!pair.baseline.actualDeviceHealth.uncaptured.length&&!pair.candidate.actualDeviceHealth.uncaptured.length,"actual same current paused source exact pixel parity, real draw reduction and original shadow/caster fit retained");
 await page.waitForFunction(()=>{const q=window.__R252d;return q.game?.evidence?.actual_backend==='webgpu'||q.errors.length},null,{timeout:150000});
 const proof=await page.evaluate(async()=>{const q=window.__R252d;return {evidence:q.game?.evidence,displayed:q.game?.displayedSnapshot,device:await q.game?.firstFrameEvidence(),errors:q.errors,nativeFallback:q.game?.nativeFallback}});receipt.actual_render=proof;save();
 const visibleWitness=await actualCanvasWitness(page);receipt.actual_paused_paint_stack_witness=visibleWitness;save();const actualPng=await capture('actual-current-v4-paid-river-webgpu');
 // Preserve actual PNG before exact qualification checks, including a HOLD.
 receipt.actual_wide_visual_gates=actualV4VisualGates(proof);
 receipt.actual_visible_canvas_pixels=visibleOriginalPng(actualPng.im,visibleWitness,priorNativePng.im);ck(receipt.actual_visible_canvas_pixels.currentWaterScreenSamples>0,'actual current wet cells projected in visible new canvas, original PNG retained');save();
 const qproof=receipt.actual_render;
 ck(qproof.device.actual_gpu_queue_completed&&!qproof.device.device_lost&&!qproof.device.uncaptured_errors.length&&receipt.errors.length===0,'actual healthy GPU queue and no native/Three errors');
 ck(JSON.stringify(await storage())===JSON.stringify(seeds),'actual GPU display preserves exact seven raw slots');
 await page.waitForFunction(()=>{const q=window.__R252d,s=q.client.snapshot,n=s?.native_viewport_recovery,h=window.ValleyCrownRenderBridge;return s?.active&&s.lineage===4&&s.tick===479&&s.paused&&!s.input_allowed&&n?.profile==='r252o-riverwood-viewport-safe-title-v1'&&n.actual_viewport_disable_3d===true&&n.hold===false&&h.native_draw_state==='presented'&&h.native_draw_session===s.session&&h.native_draw_heartbeat>0},null,{timeout:30000});
 receipt.actual_safe_viewport_lease=await page.evaluate(()=>{const q=window.__R252d,h=window.ValleyCrownRenderBridge;return {authority:q.client.snapshot.native_viewport_recovery,state:h.native_draw_state,session:h.native_draw_session,heartbeat:h.native_draw_heartbeat};});
 ck(receipt.actual_safe_viewport_lease.authority.actual_tick===479,'actual still paused unchanged tick; no Resume');
 receipt.actual_rendered_live=true;receipt.status='PRIVATE_ACTUAL_CURRENT_V4_SAFE_PAUSED_RENDER_PASS_CONTROL_PENDING';receipt.actual_gameplay_qualified=false;receipt.resume_touched=false;save();
 const raw=makeLiveRawProof({page,context,hostName:'__R252d',backend:'webgpu',out,receipt,save});
 receipt.actual_resume_attempt_started=true;save();
 const resumed=await raw.tapButton('lifecycle','resume','actual-riverwood-current-native-resume');
 receipt.actual_v4_resume=resumed.proof;receipt.resume_touched=true;save();
 ck(resumed.proof.reply?.accepted===true&&resumed.after.snapshot.session===1&&resumed.after.snapshot.lineage===4&&resumed.after.snapshot.tick>=479&&resumed.after.snapshot.input_allowed&&!resumed.after.snapshot.paused&&resumed.after.snapshot.native_viewport_recovery.actual_model_identity===receipt.actual_safe_viewport_lease.authority.actual_model_identity,'actual exact native Resume accepted same model; actual advanced tick separately awaited');
 await page.waitForFunction(()=>{const q=window.__R252d,s=q.client.snapshot,g=q.game,n=s?.native_viewport_recovery;return s?.active&&s.lineage===4&&s.session===1&&s.tick>479&&s.hud.lifecycle_state==='battle'&&s.input_allowed&&!s.paused&&g.displayedSnapshot?.sequence===s.sequence&&g.evidence?.sequence===s.sequence&&!g.nativeFallback&&n?.actual_viewport_disable_3d&&!n.hold&&n.actual_native_battle_attached;},null,{timeout:30000});
 const current=await page.evaluate(async()=>{const q=window.__R252d;return {evidence:q.game.evidence,displayed:q.game.displayedSnapshot,device:await q.game.firstFrameEvidence(),errors:q.errors,nativeFallback:q.game.nativeFallback}});receipt.actual_v4_resumed_frame=current;save();
 const activeWitness=await page.evaluate(()=>{const q=window.__R252d,g=q.game,s=g.displayedSnapshot,c=g.canvas,r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect;const on=(x,y)=>document.elementFromPoint(x+.5,y+.5)===c&&x>=0&&y>=0&&x<innerWidth&&y<innerHeight;const pixels=[];for(let y=Math.ceil(r.top+.15*r.height);y<r.top+.86*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4)if(on(x,y))pixels.push([x,y]);const waters=[],cur=Uint8Array.from(atob(s.terrain.current_b64),x=>x.charCodeAt(0)),kn=Uint8Array.from(atob(s.terrain.known_terrain_b64),x=>x.charCodeAt(0));for(let i=0;i<cur.length;i++)if(cur[i]>0&&kn[i]===2){const p=q.project(s.view,[(i%257-128)*.85,0,(Math.floor(i/257)-128)*.85]),x=Math.round(r.left+(p[0]-vx)/vw*r.width),y=Math.round(r.top+(p[1]-vy)/vh*r.height);if(on(x,y))waters.push([x,y]);}return {pixels,waters,source:{session:s.session,sequence:s.sequence,tick:s.tick},actualElementHitCanvas:true,paused:s.paused};});receipt.actual_v4_resumed_active_canvas_witness=activeWitness;save();
 const activePng=await capture('actual-current-v4-paid-river-webgpu-resumed');
 receipt.actual_v4_resumed_wide_gates=actualV4VisualGates(current);
 const activeColors=new Set();let lo=255,hi=0,black=0,white=0;for(const [x,y]of activeWitness.pixels){const i=(y*activePng.im.width+x)*4,r=activePng.im.data[i],g=activePng.im.data[i+1],b=activePng.im.data[i+2],l=.2126*r+.7152*g+.0722*b;activeColors.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));lo=Math.min(lo,l);hi=Math.max(hi,l);black+=l<8;white+=l>247;}const activeN=activeWitness.pixels.length;
 receipt.actual_v4_active_original_pixels={count:activeN,colors:activeColors.size,range:hi-lo,actualWaterSamples:activeWitness.waters.length};save();
 ck(!activeWitness.paused&&activeN>=100&&activeWitness.waters.length>0&&activeColors.size>=32&&hi-lo>=24&&black/activeN<.9&&white/activeN<.9,'actual unpaused original visible WebGPU current river pixels and active world pointer coverage');
 const target=await selectRealStableActor({page,context,save,receipt});
 await page.waitForFunction(t=>{const q=window.__R252d,g=q.game,s=q.client.snapshot;return s.session===t.session&&s.hud.selected.join(',')===String(t.id)&&g.displayedSnapshot?.sequence===s.sequence&&g.evidence?.sequence===s.sequence&&!g.nativeFallback;},target,{timeout:30000});
 const selected=await raw.expect();receipt.actual_v4_selected_current=selected;save();await capture('actual-current-v4-paid-river-webgpu-resumed-selected');
 ck(selected.snapshot.hud.selected.join(',')===String(target.id)&&selected.snapshot.tick>479&&selected.snapshot.native_viewport_recovery.actual_viewport_disable_3d&&!selected.snapshot.native_viewport_recovery.hold&&selected.snapshot.native_viewport_recovery.actual_model_identity===receipt.actual_safe_viewport_lease.authority.actual_model_identity&&JSON.stringify(await storage())===JSON.stringify(seeds),'actual same-model current selection and exact seven disposable slots unchanged');
 ck(await page.evaluate(()=>{const q=window.__R252d,g=q.game,s=q.client.snapshot,h=window.ValleyCrownRenderBridge;return !g.nativeFallback&&!q.errors.length&&q.requests.length===2&&q.requests[0].type==='lifecycle'&&q.requests[0].action==='resume'&&q.requests[1].type==='tap'&&h.native_draw_state==='presented'&&h.native_draw_session===s.session&&h.native_draw_heartbeat>0;}),'exact two real controls only and actual ongoing viewport heartbeat');
 receipt.actual_gameplay_qualified=false;receipt.actual_scoped_resume_and_selection=true;receipt.status='PRIVATE_ACTUAL_CURRENT_V4_RESUME_AND_SELECTION_PASS_NO_PAID_OR_SAVE';save();await raw.dispose();


}catch(e){receipt.error=String(e);receipt.status='HOLD_ACTUAL_BROWSER';save();process.exitCode=1;}finally{await context?.close();server.close();save();}})();
