"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f)),read=f=>fs.readFileSync(f);
const count=Number(process.argv[9]);assert([2,6].includes(count));const mode=process.env.VC_R206_MODE;assert(mode==="paid"&&!process.env.VC_R196_LIFECYCLE&&!process.env.VC_R196_ARM_CANCEL,"private current actual paid/typed namespace cold scope only");const backend=process.argv[7],viewport=process.argv[8];assert(backend==="webgpu"&&viewport==="844x390");const [W,VH]=viewport.split("x").map(Number);
const exactNativeModelIdentity=row=>{
 const raw=row?.raw;if(typeof raw!=="string")return null;
 const found=[...raw.matchAll(/"model_id":(-?(?:0|[1-9][0-9]*))(?=[,}])/g)];
 if(found.length!==1)return null;const n=BigInt(found[0][1]);
 return n!==0n&&n>=-(1n<<63n)&&n<=(1n<<63n)-1n?n.toString():null;
};
const [site,assets,threeRoot,chrome,out]=process.argv.slice(2,7).map(p=>path.resolve(p));assert(!fs.existsSync(out));fs.mkdirSync(out);
const D=__dirname,official=J(path.join(D,"actual-private-candidate-pin.json")),pin=J(path.join(D,"independent-actual-candidate-byte-audit.json")),asset=J(path.join(assets,"verified-assets.json")),catalog=J(path.join(assets,"assembled-catalog.json"));
assert(pin.actual_independent_candidate_byte_proof_pass&&pin.actual_prior_native_authority_admitted&&pin.actual_before_camera_candidate_only&&official.schema==="vc-r268b-r265-safe-title-private-actual-candidate-pin-v1"&&official.actualNativeSafeTitleRecoveryInternalControlVerified&&!official.actualBrowserRealWebGPUDeviceLossRecoveryVerified&&!pin.actual_official_or_release_admitted&&!pin.publish&&!pin.release_ready&&pin.pack.sha256===official.pckSha256&&pin.source_commit===official.sourceCommit&&pin.source_tree===official.sourceTree&&official.actualNativeLifecycleBridgeVerified===true&&official.actualNativeCurrentTevyAuthorityVerified===true);
const countPin=J(path.join(D,"independent-actual-count-official-pin.json")),countRef=J(path.join(D,"actual-count-reference-audit.json"));
assert(countPin.actual_independent_artifact_pass&&countPin.actual_workflow_completed_success&&countPin.actual_only_changed_gdc==="frontier_v15_civic_crossroads_product_landscape_view.gdc"&&countPin.actual_other_raw_entries_exact===1756&&countPin.prior_pack.sha256===pin.pack.sha256&&countPin.pack.sha256===countRef.pack.sha256&&countPin.actual_reference_audit_sha256===H(read(path.join(D,"actual-count-reference-audit.json")))&&!countPin.public&&!countPin.actual_browser_qualified);
assert(asset.schema==="vc-r185-actual-assets-materialized-v1"&&asset.catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&!asset.public);
assert.equal(J(path.join(threeRoot,"package.json")).version,"0.188.0");assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
assert(official.actualNativeGrandSlotWireVerified===true&&official.actualNativeGrandSlotOptOutParityVerified===true&&official.actualNativeGrandSlotAuditSha256==="25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91");
assert(asset.actual_command_portrait_manifest_sha256==="6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff"&&asset.actual_command_portrait_studio_asset_count===7&&asset.actual_command_portrait_license_count===16);
assert(asset.actual_r196b_barracks_source_manifest_sha256==="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"&&asset.actual_r196e_envelope_pair_verified===true);
// R218c requires a new actual official candidate PCK, never a frozen or original R204 packet.
const nativeWholeArt=J(path.join(D,"actual-native-whole-art-pre-admission.json"));
assert(nativeWholeArt.schema==="vc-r268b-r265-safe-title-actual-byte-candidate-v1"&&nativeWholeArt.actual_prior_r236_native_authority_admitted===true&&nativeWholeArt.actual_prior_r253_current_exact_dual_verified===true&&nativeWholeArt.actual_new_combined_native_parity_pending===true&&nativeWholeArt.actual_before_camera_web_pending===true&&nativeWholeArt.actual_current_namespace_browser_pending===true&&nativeWholeArt.pck_sha256===official.pckSha256&&nativeWholeArt.actual_candidate_byte_audit_sha256===H(read(path.join(D,"independent-actual-candidate-byte-audit.json")))&&!nativeWholeArt.public);


assert(asset.nonwood_apple_actual_source_verified?.source_asset_sha256==="d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100");
const sourceList=["bridge-client.mjs", "hosted-integrate-count-safe.mjs", "dynamic-battle-scene-count-safe.mjs", "count-aware-scene-authority.mjs", "actual-footprint-fit.mjs", "actual-topology.mjs", "battle-console-count.mjs", "console-contract-count.mjs", "complete-barracks-loader-count.mjs", "current-barracks-pilot-count.mjs", "current-flag-family.mjs", "current-fog-physical.mjs", "current-terrain-authority.mjs", "current-terrain-pbr-r199.mjs", "same-cell-detail.mjs", "current-woods-pilot-count.mjs", "physical-fog-distance.mjs", "tevy-pilot-count.mjs", "battle-console.css", "current-nonwood-stock-pilot.mjs", "tevy-pilot.mjs", "tevy-catalog-loader.mjs", "current-terrain-pbr.mjs", "current-woods-pilot.mjs", "live-directed-daylight.mjs", "host-external-draw-lease.mjs", "keep-envelope-candidate.mjs", "verified-decoder-byte-pool.mjs", "opening-composition.mjs", "paid-settlement-architectural-mass.mjs", "keep-court-architecture.mjs", "fortified-keep-court.mjs", "masonry-court-geometry.mjs"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,H(read(path.join(D,f)))]));
// A real selected R208 arm must be admitted independently, using its
// actual artifact/receipt/visible screenshots. Never invent this file.
assert(process.env.VC_R208_ACTUAL_ADMISSION_FILE);
const gpuGate=J(process.env.VC_R208_ACTUAL_ADMISSION_FILE);
assert(gpuGate.schema==="vc-r208-actual-admitted-same-tab-backend-gate-v1"&&gpuGate.actual_same_tab_backend_admission===true&&gpuGate.actual_dual_compositor_pass===true&&gpuGate.actual_three_webgpu_compositor_pass===true&&!gpuGate.public&&!gpuGate.gameplay&&!gpuGate.physical_hardware_claim);
assert(gpuGate.chrome_sha256===H(read(chrome))&&Array.isArray(gpuGate.args)&&typeof gpuGate.headless==="boolean"&&/^[a-f0-9]{64}$/.test(gpuGate.actual_independent_scope_sha256)&&/^[a-f0-9]{64}$/.test(gpuGate.actual_arm_receipt_sha256)&&/^[a-f0-9]{64}$/.test(gpuGate.actual_artifact_sha256));
const gpuEnv={...process.env};delete gpuEnv.VK_DRIVER_FILES;delete gpuEnv.VK_ICD_FILENAMES;if(gpuGate.mesa_icd_requested){assert(process.env.VC_R208_ACTUAL_MESA_ICD&&gpuGate.mesa_icd_sha256===H(read(process.env.VC_R208_ACTUAL_MESA_ICD)));gpuEnv.VK_DRIVER_FILES=process.env.VC_R208_ACTUAL_MESA_ICD;gpuEnv.VK_ICD_FILENAMES=process.env.VC_R208_ACTUAL_MESA_ICD;gpuEnv.LIBGL_ALWAYS_SOFTWARE="1";}
const receipt={schema:"vc-r275-actual-current-count-worker-open-deck-private/1",actualMapCount:count,arm:process.env.VC_R206_MODE,private:true,public:false,complete:false,actual_game_rendered:false,requested_backend:backend,actual_backend:null,full_game_release:false,scope:"actual 2/6P Timber safe current real worker and native presentation deck only; no paid or save",actual_namespace_web_isolation_pending:true,actual_older_r213_namespace_scope_admitted:true,actual_stable_idle_military_selection_fixture:false,actual_worker_selection_fixture:true,actual_native_model_cold_admission_pending:true,actual_before_camera_candidate_only:true,actual_private_pre_admission_candidate_only:true,actual_paid_not_tested:true,actual_paid_candidate_pending:true,viewport:[W,VH],pck_sha256:countPin.pack.sha256,sourcePins,catalog_sha256:asset.catalog_sha256,hosted_chromium_sha256:H(read(chrome)),screenshots:[],anchors:[],checks:[],requests:[],errors:[],snapshots:[],served:[],software_browser_renderer:true,physical_iphone_unverified:true};
assert(process.platform==="win32"&&gpuGate.actual_arm==="win-headless-d3d11-warp-d3d12"&&gpuGate.headless===true&&gpuGate.chrome_version===process.env.VC_ACTUAL_CHROME_VERSION&&gpuGate.stock_signed_chrome);
receipt.actual_prior_same_tab_backend_admission=gpuGate;
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const ck=(ok,msg)=>{receipt.checks.push({ok:!!ok,msg});save();assert(ok,msg);};
const shell="index-regional-royal.html",html=read(path.join(site,shell));assert.equal(H(html),countRef.files[shell].sha256);
const imports={imports:{three:"/__three/build/three.module.js","three/webgpu":"/__three/build/three.webgpu.js","three/tsl":"/__three/build/three.tsl.js","three/addons/":"/__three/examples/jsm/"}};
const scriptTag='<script type="importmap">'+JSON.stringify(imports)+'</script>';
assert.equal((html.toString().match(/<head>/g)||[]).length,1);
const shellDerived=Buffer.from(html.toString().replace("<head>","<head>"+scriptTag));
receipt.private_shell_derivation={original_sha256:H(html),derived_sha256:H(shellDerived),only_inserted_importmap_sha256:H(Buffer.from(scriptTag)),source_shell_unchanged_on_disk:true};
const modules=new Map();function list(dir){for(const ent of fs.readdirSync(dir,{withFileTypes:true})){const p=path.join(dir,ent.name);if(ent.isDirectory())list(p);else if(ent.isFile()&&p.endsWith(".js"))modules.set(path.relative(threeRoot,p).split(path.sep).join("/"),{file:p,sha256:H(read(p))});}}
list(path.join(threeRoot,"build"));list(path.join(threeRoot,"examples/jsm"));
const ctype=f=>f==="favicon.ico"?"image/png":f.endsWith(".wasm")?"application/wasm":/\.(js|mjs)$/.test(f)?"text/javascript":f.endsWith(".html")?"text/html":f.endsWith(".css")?"text/css":f.endsWith(".png")?"image/png":/\.jpe?g$/.test(f)?"image/jpeg":f.endsWith(".json")?"application/json":f.endsWith(".glb")?"model/gltf-binary":"application/octet-stream";
let server=http.createServer((req,res)=>{try{
 const name=decodeURIComponent(new URL(req.url,"http://127.0.0.1").pathname.slice(1));assert(!name.split("/").includes(".."));let b,hash;
 if(name==="__canary.html"){b=Buffer.from("<!doctype html><html><body><canvas id=probe width=64 height=64></canvas></body></html>");hash=H(b);}
 else if(name==="favicon.ico"){const actual=pin.files["index.icon.png"];assert(actual.bytes===5702&&actual.sha256==="08808dd5397e9a502cb3624944151f87a9705b5b66b5c365c5ca4c6ab51525f5");b=read(path.join(site,"index.icon.png"));assert.equal(b.length,actual.bytes);hash=actual.sha256;}
 else if(name===shell){b=shellDerived;hash=receipt.private_shell_derivation.derived_sha256;}
 else if(name.startsWith("__three/")){const q=modules.get(name.slice(8));assert(q);b=read(q.file);hash=q.sha256;}
 else if(name.startsWith("__new/")){const f=name.slice(6);assert(sourcePins[f]);b=read(path.join(D,f));hash=sourcePins[f];}
 else if(name.startsWith("__assets/")){const f=name.slice(9),q=asset.files[f];assert(q);b=read(path.join(assets,f));assert.equal(b.length,q.bytes);hash=q.sha256;}
 else{assert(countRef.files[name]);b=read(path.join(site,name));hash=countRef.files[name].sha256;assert.equal(b.length,countRef.files[name].bytes);}
 assert.equal(H(b),hash);if(!receipt.served.some(r=>r.name===name))receipt.served.push({name,bytes:b.length,sha256:hash});
 res.writeHead(200,{"content-type":ctype(name),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
}catch(e){res.writeHead(404);res.end("denied");receipt.errors.push("denied resource "+req.url);save();}});
const sourceClient=read(path.join(D,"bridge-client.mjs")).toString().replace(/^export /gm,"");
const sourceDraw=read(path.join(D,"host-external-draw-lease.mjs")).toString().replace(/^export /gm,"");
const early=sourceClient+"\n"+sourceDraw+`
const q={errors:[],received:0,attached:0,replies:[],requests:[],latest:null,game:null};
q.client=installBridge(window,{artDelta:true,nonwoodArt:true,placementPreview:false,onSnapshot:s=>{q.latest=s;q.received++;if(s?.active){q.workerHistory??=[];q.workerHistory.push({session:s.session,tick:s.tick,sequence:s.sequence,workers:s.actors.filter(a=>a.seat===s.seat&&a.kind==="worker").map(a=>({id:a.id,kind:a.kind,world:a.world,mode:a.mode}))});if(q.workerHistory.length>100)q.workerHistory.shift();}},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;host.attach=cb=>{q.attached++;attach(cb)};
host.art_profile="r190-current-map-art";host.nonwood_stock_art="r211b-current-nonwood-v1";Object.defineProperty(window,"ValleyCrownNewEngineSaveNamespace",{value:"vc-three-v1",writable:false,configurable:false});Object.defineProperty(host,"save_namespace",{value:"vc-three-v1",writable:false,configurable:false});host.grand_slot_commands="r198-current-grand-v1";host.native_viewport_3d_profile="r274-viewport-safe-count-two-six-v1";q.drawLease=createNativeDrawLease(host);host.native_draw_profile="";q.project=worldToLogical;window.__R185=q;`;
const anchors=J(path.join(D,"count-anchors-844.json")).anchors;
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,"base64");assert.equal(H(b),c.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;assert.deepEqual([ref.width,ref.height],[r-l,bt-t]);let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==="web"?6:12)&&big/n<=(a.kind==="web"?.08:.18);});}
let context;
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port;
 context=await chromium.launchPersistentContext(path.join(out,"isolated-profile"),{executablePath:chrome,channel:"chrome",chromiumSandbox:true,headless:gpuGate.headless,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:gpuGate.args,env:gpuEnv,serviceWorkers:"block"});
 await context.addInitScript({content:early});
 // The separately exact actual R208 same-tab probe was verified by
 // the hosted materializer; the actual game renderer must now independently
 // complete its own real GPU queue and visible compositor.
 const page=context.pages()[0]??await context.newPage();
 receipt.actualDecoderHTTPResponses=[];function trackDecoder(p,generation){const active=new Map();p.on("request",r=>{const u=new URL(r.url()),name=u.pathname.split("/").at(-1);if(u.origin===origin&&u.pathname.startsWith("/__assets/tevy-decoders/")&&["basis_transcoder.js","basis_transcoder.wasm","meshopt_decoder.module.js"].includes(name)){const row={generation,name,url:r.url(),finished:false};active.set(r,row);receipt.actualDecoderHTTPResponses.push(row);save();}});p.on("requestfinished",r=>{const row=active.get(r);if(row){row.finished=true;save();}});p.on("requestfailed",r=>{const row=active.get(r);if(row){row.error=r.failure()?.errorText??"unknown";receipt.errors.push("actual decoder request failed "+row.name);save();}});}trackDecoder(page,"warm");

 page.on("pageerror",e=>{receipt.errors.push(String(e));save();});
 page.on("console",e=>{const x=e.text();for(const [prefix,key] of [["VC_VIEWPORT_3D_PROBE ","actualViewport3DProbe"],["VC_SAFE_VIEWPORT_RECOVERY ","actualSafeViewportRecoveryMarkers"]])if(x.startsWith(prefix)){receipt[key]??=[];try{receipt[key].push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice(prefix.length)),raw:x});}catch(err){receipt.errors.push("invalid actual native viewport marker "+String(err));}save();}if(x.startsWith("VC_NATIVE_PRE_CAMERA_PROBE ")||x.startsWith("VC_NATIVE_PRE_CAMERA_HANDOFF ")){const handoff=x.startsWith("VC_NATIVE_PRE_CAMERA_HANDOFF "),prefix=handoff?"VC_NATIVE_PRE_CAMERA_HANDOFF ":"VC_NATIVE_PRE_CAMERA_PROBE ";const key=handoff?"actualNativePreCameraHandoffs":"actualNativePreCameraProbes";receipt[key]??=[];try{receipt[key].push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice(prefix.length)),raw:x});}catch(err){receipt.errors.push("invalid actual native startup marker "+String(err));}save();}if(x.startsWith("VC_NATIVE_PRE_CAMERA_CULL ")){receipt.actualNativeBeforeCameraEvents??=[];try{receipt.actualNativeBeforeCameraEvents.push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice("VC_NATIVE_PRE_CAMERA_CULL ".length)),raw:x});}catch(err){receipt.errors.push("invalid actual native before-camera marker "+String(err));}save();}if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(x)){receipt.errors.push("console "+e.type()+": "+x);receipt.actualConsoleErrorChronology??=[];receipt.actualConsoleErrorChronology.push({atMs:Date.now(),stage:receipt.actualDiagnosticStage??"before_native_bootstrap",lastCheck:receipt.checks.at(-1)?.msg,text:x});save();}});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("external request");save();}});
 receipt.actual_http_failures=[];receipt.actual_request_failures=[];
 page.on("response",r=>{if(r.status()>=400){const x={url:r.url(),status:r.status(),resource_type:r.request().resourceType()};receipt.actual_http_failures.push(x);receipt.errors.push("actual HTTP "+x.status+" "+x.url);save();}});
 page.on("requestfailed",r=>{const x={url:r.url(),resource_type:r.resourceType(),error:r.failure()?.errorText??"unknown"};receipt.actual_request_failures.push(x);receipt.errors.push("actual request failed "+x.url+" "+x.error);save();});


const row=b=>({bytes:b.length,sha256:H(b)});
 await page.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});const prior=await page.evaluate(()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])));ck(Object.keys(prior).length===0,"fresh isolated actual profile, no user saves");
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
 const reviewedRects={};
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

 for(const id of ["primary","civic","crossroads","new"+count,"variantTimber"+count]){receipt.actualDiagnosticStage="native_raw_"+id;save();await tapAnchor(anchors.find(x=>x.id===id));}
 const expected={radius:count===2?98:168,width:count===2?197:337,hex:count===6};
 await page.waitForFunction(e=>{const s=window.__R185.client.snapshot;return s?.active&&s.input_allowed&&s.lineage===3&&s.terrain.width===e.width&&s.terrain.radius===e.radius&&s.terrain.hex===e.hex&&s.terrain_art_current?.actual_map_count===(e.hex?6:2)&&s.settlement_authority?.eligible&&s.native_viewport_recovery?.profile==='r274-viewport-safe-count-two-six-v1'&&s.native_viewport_recovery.actual_viewport_disable_3d&&!s.native_viewport_recovery.hold},expected,{timeout:120000});
 ck(await page.evaluate(()=>window.__R185.attached===1&&!window.__R185.errors.length),"actual native count typed bridge attached");
 receipt.actual_native_viewport_first_snapshot=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,h=window.ValleyCrownRenderBridge;return {session:s.session,sequence:s.sequence,tick:s.tick,profile:h.native_viewport_3d_profile,oldDrawProfile:h.native_draw_profile,oldStartupProfile:h.native_draw_startup_profile??null,oldDraw:s.native_draw_budget??null,recovery:s.native_viewport_recovery??null};});
 const pre=(receipt.actualViewport3DProbe??[]).filter(x=>x.event.stage==="before_native_world_rebuild"),first=receipt.actual_native_viewport_first_snapshot;save();
 ck(pre.length===1&&pre[0].stage==="native_raw_variantTimber"+count&&pre[0].event.actual_disable_3d===true&&pre[0].event.saved_disable_3d===false&&exactNativeModelIdentity(pre[0])!==null&&first.session>0&&first.profile==="r274-viewport-safe-count-two-six-v1"&&first.oldDrawProfile===""&&first.oldStartupProfile===null&&first.oldDraw===null&&first.recovery?.profile===first.profile&&first.recovery?.actual_viewport_disable_3d===true&&!first.recovery?.hold&&first.recovery.actual_model_identity===exactNativeModelIdentity(pre[0])&&!(receipt.actualNativeBeforeCameraEvents?.length),"actual count signed model native viewport disabled before world, no late fake mask");
 // Original game shown before. Private new renderer intentionally covers it.
 const canvasWitness=()=>page.evaluate(()=>{
 const q=window.__R185,g=q.game,s=g?.displayedSnapshot;if(!g||!s?.active||g.nativeFallback||g.host.hidden)return null;
 const c=g.canvas,r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,points=[],keepPoints=[];
 const own=s.keeps.find(k=>k.id===0),p=own?q.project(s.view,own.world):null;
 const kx=p?r.left+(p[0]-vx)/vw*r.width:null,ky=p?r.top+(p[1]-vy)/vh*r.height:null;
 for(let y=Math.ceil(r.top+.22*r.height);y<r.top+.72*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4){
  if(document.elementFromPoint(x+.5,y+.5)!==c)continue;
  points.push([x,y]);if(kx!==null&&Math.abs(x-kx)<=.12*r.width&&y>=ky-.21*r.height&&y<=ky+.04*r.height)keepPoints.push([x,y]);
 }
 return {points,keepPoints,ownKeepProjected:p?[kx,ky]:null,actualCanvasRect:[r.left,r.top,r.width,r.height]};
});
 const sampleCanvasPixels=(im,witness)=>{
  if(!witness)return null;const evalPoints=pts=>{let bins=new Set(),dark=0,light=0,min=255,max=0,n=0;for(const [x,y] of pts){if(x<0||y<0||x>=W||y>=VH)continue;const i=(y*W+x)*4,r=im.data[i],g=im.data[i+1],b=im.data[i+2],l=.2126*r+.7152*g+.0722*b;bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));if(l<8)dark++;if(l>247)light++;min=Math.min(min,l);max=Math.max(max,l);n++;}return {pixels:n,bins:bins.size,near_black:n?dark/n:1,near_white:n?light/n:1,luma_range:max-min};};
  const f=evalPoints(witness.points),k=evalPoints(witness.keepPoints);
  return {field:f,own_keep_projected:k,actual_canvas_rect:witness.actualCanvasRect,own_keep_center:witness.ownKeepProjected,nonblank:f.pixels>=100&&f.bins>=32&&f.near_black<.90&&f.near_white<.90&&f.luma_range>=24&&k.pixels>=15&&k.bins>=10&&k.luma_range>=16};
 };
 const capture=async(label,kind)=>{const witness=label.startsWith("02-")?await canvasWitness():null;const b=await page.screenshot({scale:"css",timeout:45000});const im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);const f=label+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});let colors=new Set(),dark=0,light=0,n=0;for(let y=Math.ceil(.28*VH);y<Math.floor(.66*VH);y++)for(let x=Math.ceil(.12*W);x<Math.floor(.88*W);x++){const i=(y*W+x)*4,a=im.data[i],c=im.data[i+1],d=im.data[i+2],l=.2126*a+.7152*c+.0722*d;n++;colors.add(((a>>4)<<8)|((c>>4)<<4)|(d>>4));if(l<8)dark++;if(l>247)light++;}const pixel={colors:colors.size,dark_fraction:dark/n,light_fraction:light/n,nonblank:colors.size>=32&&dark/n<.95&&light/n<.95,canvas_only:sampleCanvasPixels(im,witness),actual_canvas_witness:witness};receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,dimensions:[W,VH],kind,unmodified:true,actual_field_pixels:pixel});save();return pixel;};
 receipt.actualDiagnosticStage="native_bridge_attached_before_pause";save();
 receipt.original_before_state=await page.evaluate(()=>{const s=window.__R185.client.snapshot;return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,actors:s.actors};});save();
 await capture("01-native-authority-only-preload","actual native cull-mask preload; not full old visual comparator");
 // Genuine original native Pause before loading the heavy Three art. Never
 // modify simulator time scale, actor position, economy, save, or native input.
 const pauseTarget=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,c=document.querySelector("canvas#canvas"),row=s.hud.lifecycle_commands.find(x=>x.action==="pause");if(!s.active||s.hud.lifecycle_state!=="battle"||!row||row.label!=="暫停"||!c)throw Error("Actual original native Pause not available");const r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,[x,y,w,h]=row.rect,p=[Math.round(r.left+(x+w/2-vx)*r.width/vw),Math.round(r.top+(y+h/2-vy)*r.height/vh)];if(document.elementFromPoint(...p)!==c)throw Error("Actual original native Pause obscured");return {point:p,session:s.session,tick:s.tick,sequence:s.sequence,row,actualNativeCanvas:[r.left,r.top,r.width,r.height]};});
 receipt.actual_preload_native_pause={target:pauseTarget,preScreenshot:receipt.screenshots.find(x=>x.file==="01-before-actual-native.png")};save();
 await page.touchscreen.tap(...pauseTarget.point);
 await page.waitForFunction(p=>{const s=window.__R185.client.snapshot;return s.active&&s.session===p.session&&s.hud.lifecycle_state==="paused"&&!s.input_allowed&&s.sequence>p.sequence&&s.tick>=p.tick;},pauseTarget,{timeout:30000});
 const genuinelyPaused=await page.evaluate(()=>{const s=window.__R185.client.snapshot;return {session:s.session,tick:s.tick,sequence:s.sequence,active:s.active,input:s.input_allowed,lifecycle:s.hud.lifecycle_state,commands:s.hud.lifecycle_commands};});
 receipt.actualDiagnosticStage="actual_native_preload_paused";save();
 receipt.actual_preload_native_pause.after=genuinelyPaused;save();ck(genuinelyPaused.commands.some(x=>x.action==="resume"&&x.label?.trim()),"actual original native Pause raw touch reached paused lifecycle with real Resume action");
 // Same native paused authoritative model/camera comparator, optional visual
 // pair. No frame re-generation and no screenshot in an input freshness window.
 const pausedState=()=>page.evaluate(()=>{const s=window.__R185.client.snapshot,stable=a=>a.map(({id,kind,seat,owner,world,cell,left,hp,done,footprint})=>({id,kind,seat,owner,world,cell,left,hp,done,footprint}));return {session:s.session,tick:s.tick,paused:s.paused,input_allowed:s.input_allowed,lifecycle:s.hud.lifecycle_state,view:s.view,bank:s.hud.bank,selected:s.hud.selected,actors:stable(s.actors),stocks:stable(s.stocks),sites:stable(s.sites),keeps:stable(s.keeps),flags:stable(s.flags),current:s.terrain.current_b64,explored:s.terrain.explored_b64,known:s.terrain.known_terrain_b64,settlement:s.settlement_authority,nonwood:s.nonwood_stock_art_current};});
 const frozenNative=await pausedState();assert.equal(frozenNative.tick,genuinelyPaused.tick);assert.equal(frozenNative.lifecycle,"paused");
 try{await capture("actual-native-paused-before-three","actual native authority-only paused preload before Three assets; not full old visual comparator");const z=await pausedState();assert.deepEqual(z,frozenNative);receipt.actual_paused_native_pair={actual_visual_old_native_full_frame:false,authority_only_pair:true,stateSha256:H(Buffer.from(JSON.stringify(frozenNative))),session:frozenNative.session,tick:frozenNative.tick,before:receipt.screenshots.find(x=>x.file==="actual-native-paused-before-three.png"),actual_pair_verified:false};save();}catch(e){receipt.actual_paused_native_pair_optional_hold=String(e);save();}


 receipt.actual_same_tab_native_webgl2_before=await page.evaluate(()=>{const c=document.querySelector("canvas#canvas"),gl=c?.getContext("webgl2");return {available:!!gl,lost:gl?.isContextLost()??true};});save();ck(receipt.actual_same_tab_native_webgl2_before.available&&!receipt.actual_same_tab_native_webgl2_before.lost,"actual original live native WebGL2 available before new WebGPU canvas");

 await page.addStyleTag({url:origin+"/__new/battle-console.css"});
 receipt.actualDiagnosticStage="actual_three_heavy_load";save();

 await page.evaluate(async({c,base,backend,count})=>{const q=window.__R185,m=await import("/__new/hosted-integrate-count-safe.mjs"),native=document.querySelector("canvas#canvas");if(!native)throw Error("Original native canvas absent");
  const bm=await(await fetch(base+"barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer(),ba=await(await fetch(base+"barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  q.game=await m.openActualHostedGame({client:q.client,catalog:c,assetBase:base,nativeCanvas:native,expectedBackend:backend,artProfile:"r190-current-map-webgpu-complete-barracks",mapCount:count,barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:"ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"},barracksIndependentAudit:ba,portraitBase:base+"portraits/",portraitManifestPin:{file:"command-portraits.json",bytes:18225,sha256:"6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff"},tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,drawLease:q.drawLease,safeViewportRecovery:true,placementPreview:true,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:base+"nonwood/",onEvidence:e=>{if(e.kind==="ui-routed-request")q.requests.push(e);else if(e.kind==="scene-snapshot")q.latestScene=e;else if(e.kind.startsWith("actual-webgpu-")||e.kind.startsWith("actual-safe-native-"))(q.safeEvents??=[]).push(e);},onError:e=>q.errors.push(String(e))});
 },{c:catalog,base:origin+"/__assets/",backend,count});
 await page.waitForFunction(b=>{const q=window.__R185;return q.game?.evidence?.actual_backend===b||q.errors.length;},backend,{timeout:150000});
 receipt.actualDiagnosticStage="actual_three_presented_paused";save();
 const scope=await page.evaluate(()=>({scene:window.__R185.game?.evidence,errors:window.__R185.errors}));receipt.initial_scene=scope;save();
 receipt.actual_backend=scope.scene?.actual_backend??null;receipt.first_frame_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());save();
 ck(scope.scene?.actual_backend===backend&&scope.scene.actual_world_geometry_loaded===false&&receipt.first_frame_device.actual_backend===backend&&!receipt.first_frame_device.device_lost&&!receipt.first_frame_device.uncaptured_errors.length&&(backend==="webgpu"?receipt.first_frame_device.actual_gpu_queue_completed:receipt.first_frame_device.webgl2_context_confirmed),"real requested dynamic Three backend completed render, no fixed GLB world");
 // For missing visible assets evidence retain actual screenshot; do not pass or tap.
 if(scope.scene.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||scope.scene.missing.length){const partial=await capture("02-actual-three-hold","actual integrated partial Three "+backend+" HOLD, not playable");receipt.actual_partial_dynamic_render=partial.nonblank;save();throw Error("Actual visible scene coverage HOLD");}
 await page.waitForFunction(()=>{const g=window.__R185.game;return g&&g.host.querySelector(".vc-hold").hidden===true&&!g.nativeFallback;},null,{timeout:30000});

 ck(scope.scene.explicitMapCount===count&&scope.scene.actualHex===expected.hex&&scope.scene.currentPhysicalFog?.unknown_geography_rendered===false&&scope.scene.currentPhysicalFog?.source_visibility_unchanged===true&&scope.scene.currentTerrainArt?.all_hidden_payload_zero===true&&scope.scene.currentWoodsArt?.status==="PRIVATE_CURRENT_WOODS"&&scope.scene.currentNonwoodArt?.status==="PRIVATE_CURRENT_NONWOOD_ART"&&scope.scene.missing.length===0,"actual physical count terrain fog, finite current woods and nonwood source roles only");
 assert.deepEqual(await pausedState(),frozenNative,"same actual paused authority unchanged during Three attach");
 const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
 try{const resume=await rawProof.tapButton("lifecycle","resume","actual-count-safe-native-resume");
 ck(resume.proof.reply.accepted&&resume.after.snapshot.active&&resume.after.snapshot.input_allowed&&!resume.after.snapshot.paused&&resume.after.snapshot.native_viewport_recovery.actual_model_identity===first.recovery.actual_model_identity,"actual raw Resume to same signed native count model");
 const resumed=await rawProof.expect();receipt.actual_resumed_native=resumed;save();
 const gpuOpening=await capture("02-after-actual-three-opening","actual current count native resumed real GPU field");ck(gpuOpening.nonblank&&gpuOpening.canvas_only?.nonblank,"actual visible current count field and true projected own keep pixels");receipt.actual_game_rendered=true;save();
 const target=await require("./actual-count-stable-worker-selection.cjs").selectRealStableActor({page,context,save,receipt});
 const deck=await rawProof.tapButton("command","deck_open","actual-count-current-selected-worker-native-deck");
 ck(deck.proof.reply.accepted&&deck.after.snapshot.hud.selected.join(",")===String(target.id)&&deck.after.snapshot.hud.commands.some(x=>x.action==="deck_close"&&x.method==="presentation_control"),"actual native contextual deck opened current worker, no paid action");receipt.actualDeck=deck;save();
 await capture("03-actual-count-current-worker-deck","actual current native contextual command deck");
 const end=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game;return {requests:q.requests,errors:q.errors,selected:s.hud.selected,safe:s.native_viewport_recovery,oldDraw:s.native_draw_budget??null,host:window.ValleyCrownRenderBridge.native_draw_state,fallback:g.nativeFallback,device:g.deviceHealth(),slots:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)]))}});
 ck(end.requests.length===3&&end.requests[0].type==="lifecycle"&&end.requests[0].action==="resume"&&end.requests[1].type==="tap"&&end.requests[2].type==="command"&&end.requests[2].action==="deck_open"&&!end.errors.length&&!end.fallback&&end.safe.actual_model_identity===first.recovery.actual_model_identity&&end.safe.actual_viewport_disable_3d&&!end.safe.hold&&end.oldDraw===null&&end.host==="presented"&&!end.device.lost&&!end.device.uncaptured.length&&Object.keys(end.slots).length===0,"actual three native requests only, same count safe model, no paid or save");
 receipt.actual_scoped_count_contextual_pass=true;receipt.actual_final=end;save();
 await require("./actual-count-native-map-proof.cjs").actualCountNativeMapProof({page,rawProof,capture,out,receipt,save,count,modelIdentity:first.recovery.actual_model_identity,targetWorker:target.id});
 const mapEnd=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game;return {requests:q.requests,errors:q.errors,selected:s.hud.selected,safe:s.native_viewport_recovery,oldDraw:s.native_draw_budget??null,host:window.ValleyCrownRenderBridge.native_draw_state,fallback:g.nativeFallback,device:g.deviceHealth(),slots:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)]))}});
 ck(mapEnd.requests.length===5&&JSON.stringify(mapEnd.requests.slice(0,3))===JSON.stringify(end.requests)&&mapEnd.requests[3].type==="lifecycle"&&mapEnd.requests[3].action==="open_map"&&mapEnd.requests[4].type==="lifecycle"&&mapEnd.requests[4].action==="close_map"&&!mapEnd.errors.length&&!mapEnd.fallback&&mapEnd.safe.actual_model_identity===first.recovery.actual_model_identity&&mapEnd.safe.actual_viewport_disable_3d&&!mapEnd.safe.hold&&mapEnd.oldDraw===null&&mapEnd.host==="presented"&&!mapEnd.device.lost&&!mapEnd.device.uncaptured.length&&Object.keys(mapEnd.slots).length===0&&receipt.actual_count_visible_map_verified,"actual five native requests only, same current model and native map open/return, no paid or save"); receipt.actual_count_map_end=mapEnd;receipt.complete=true;save();
 }finally{await rawProof.dispose()}
}catch(e){receipt.errors.push(String(e));receipt.complete=false;try{const p=context?.pages()[0];if(p&&!p.isClosed()){try{receipt.actual_terminal_input_trace=await p.evaluate(()=>{const q=window.__R185;if(!q)return null;const s=q.client?.snapshot;return {events:q.inputTrace??[],requests:q.requests??[],replies:(q.replies??[]).map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence})),errors:q.errors??[],current:s?{session:s.session,sequence:s.sequence,tick:s.tick,selected:s.hud?.selected,status:s.hud?.status,input_allowed:s.input_allowed,actors:s.actors}:null};});save();}catch(traceError){receipt.actual_terminal_trace_error=String(traceError);save();}const b=await p.screenshot({scale:"css",timeout:30000});const f="actual-terminal-failure.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,kind:"actual terminal failure, not qualification",unmodified:true});}}catch(e2){receipt.errors.push("failure screenshot: "+String(e2));}save();console.error(e);process.exitCode=1;}finally{if(context)await context.close();await new Promise(r=>server.close(r));}})();
