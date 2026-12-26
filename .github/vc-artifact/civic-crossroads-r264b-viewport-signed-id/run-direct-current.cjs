"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),http=require("node:http");
const {chromium}=require("playwright"),{PNG}=require("pngjs");
const H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=f=>JSON.parse(fs.readFileSync(f)),read=f=>fs.readFileSync(f);
// Godot RefCounted object identity is a signed 64-bit integer and may be
// negative or outside JS safe integer range. Preserve exact raw console
// decimal, not the rounded JSON.parse numeric representation.
const exactNativeModelIdentity=row=>{
 const raw=row?.raw;if(typeof raw!=="string")return null;
 const found=[...raw.matchAll(/"model_id":(-?(?:0|[1-9][0-9]*))(?=[,}])/g)];
 if(found.length!==1)return null;const n=BigInt(found[0][1]);
 return n!==0n&&n>=-(1n<<63n)&&n<=(1n<<63n)-1n?n.toString():null;
};

const mode=process.env.VC_R206_MODE;assert(mode==="direct"&&!process.env.VC_R196_LIFECYCLE&&!process.env.VC_R196_ARM_CANCEL,"private current art/direct scope only; namespace cold and paid not admitted");const backend=process.argv[7],viewport=process.argv[8];assert(backend==="webgpu"&&viewport==="844x390");const [W,VH]=viewport.split("x").map(Number);
const [site,assets,threeRoot,chrome,out]=process.argv.slice(2,7).map(p=>path.resolve(p));assert(!fs.existsSync(out));fs.mkdirSync(out);
const D=__dirname,official=J(path.join(D,"actual-private-candidate-pin.json")),pin=J(path.join(D,"independent-actual-candidate-byte-audit.json")),asset=J(path.join(assets,"verified-assets.json")),catalog=J(path.join(assets,"assembled-catalog.json"));
assert(pin.actual_independent_candidate_byte_proof_pass&&pin.actual_prior_native_authority_admitted&&pin.actual_before_camera_candidate_only&&official.schema==="vc-r264-viewport-disable3d-private-actual-candidate-pin-v1"&&official.actualViewportDisable3DOptInCompiled===true&&!official.actualViewportDisable3DBrowserObserved&&!pin.actual_official_or_release_admitted&&!pin.publish&&!pin.release_ready&&pin.pack.sha256===official.pckSha256&&pin.source_commit===official.sourceCommit&&pin.source_tree===official.sourceTree&&official.actualNativeLifecycleBridgeVerified===true&&official.actualNativeCurrentTevyAuthorityVerified===true);
assert(asset.schema==="vc-r185-actual-assets-materialized-v1"&&asset.catalog_sha256===H(read(path.join(assets,"assembled-catalog.json")))&&!asset.public);
assert.equal(J(path.join(threeRoot,"package.json")).version,"0.188.0");assert.equal(require("playwright/package.json").version,"1.58.0");assert.equal(require("pngjs/package.json").version,"7.0.0");
assert(official.actualNativeGrandSlotWireVerified===true&&official.actualNativeGrandSlotOptOutParityVerified===true&&official.actualNativeGrandSlotAuditSha256==="25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91");
assert(asset.actual_command_portrait_manifest_sha256==="6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff"&&asset.actual_command_portrait_studio_asset_count===7&&asset.actual_command_portrait_license_count===16);
assert(asset.actual_r196b_barracks_source_manifest_sha256==="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"&&asset.actual_r196e_envelope_pair_verified===true);
// R218c requires a new actual official candidate PCK, never a frozen or original R204 packet.
const nativeWholeArt=J(path.join(D,"actual-native-whole-art-pre-admission.json"));
assert(nativeWholeArt.schema==="vc-r264-viewport-disable3d-actual-byte-candidate-v1"&&nativeWholeArt.actual_prior_r236_native_authority_admitted===true&&nativeWholeArt.actual_prior_r253_current_exact_dual_verified===true&&nativeWholeArt.actual_new_combined_native_parity_pending===true&&nativeWholeArt.actual_before_camera_web_pending===true&&nativeWholeArt.actual_current_namespace_browser_pending===true&&nativeWholeArt.pck_sha256===official.pckSha256&&nativeWholeArt.actual_candidate_byte_audit_sha256===H(read(path.join(D,"independent-actual-candidate-byte-audit.json")))&&!nativeWholeArt.public);


assert(asset.nonwood_apple_actual_source_verified?.source_asset_sha256==="d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100");
const sourceList=["bridge-client.mjs","hosted-integrate.mjs","dynamic-battle-scene.mjs","console-contract.mjs","battle-console-portraits.mjs","battle-console.css","portrait-command-deck.css","verified-command-portraits.mjs","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs","current-woods-pilot.mjs","current-terrain-pbr-r193.mjs","current-fog-veil.mjs","current-terrain-tufts.mjs","keep-envelope-candidate.mjs","opening-composition.mjs","complete-barracks-loader.mjs","current-barracks-pilot.mjs","keep-court-architecture.mjs","fortified-keep-court.mjs","masonry-court-geometry.mjs","current-architecture-contact.mjs","ground-contact-raster.mjs","physical-camera-basis.mjs","host-external-draw-lease.mjs","paid-settlement-architectural-mass.mjs","current-nonwood-stock-pilot.mjs","actual-topology.mjs","actual-footprint-fit.mjs"];
const sourcePins=Object.fromEntries(sourceList.map(f=>[f,H(read(path.join(D,f)))]));
// A real selected R208 arm must be admitted independently, using its
// actual artifact/receipt/visible screenshots. Never invent this file.
assert(process.env.VC_R208_ACTUAL_ADMISSION_FILE);
const gpuGate=J(process.env.VC_R208_ACTUAL_ADMISSION_FILE);
assert(gpuGate.schema==="vc-r208-actual-admitted-same-tab-backend-gate-v1"&&gpuGate.actual_same_tab_backend_admission===true&&gpuGate.actual_dual_compositor_pass===true&&gpuGate.actual_three_webgpu_compositor_pass===true&&!gpuGate.public&&!gpuGate.gameplay&&!gpuGate.physical_hardware_claim);
assert(gpuGate.chrome_sha256===H(read(chrome))&&Array.isArray(gpuGate.args)&&typeof gpuGate.headless==="boolean"&&/^[a-f0-9]{64}$/.test(gpuGate.actual_independent_scope_sha256)&&/^[a-f0-9]{64}$/.test(gpuGate.actual_arm_receipt_sha256)&&/^[a-f0-9]{64}$/.test(gpuGate.actual_artifact_sha256));
const gpuEnv={...process.env};delete gpuEnv.VK_DRIVER_FILES;delete gpuEnv.VK_ICD_FILENAMES;if(gpuGate.mesa_icd_requested){assert(process.env.VC_R208_ACTUAL_MESA_ICD&&gpuGate.mesa_icd_sha256===H(read(process.env.VC_R208_ACTUAL_MESA_ICD)));gpuEnv.VK_DRIVER_FILES=process.env.VC_R208_ACTUAL_MESA_ICD;gpuEnv.VK_ICD_FILENAMES=process.env.VC_R208_ACTUAL_MESA_ICD;gpuEnv.LIBGL_ALWAYS_SOFTWARE="1";}
const receipt={schema:"vc-r264-viewport-disable3d-actual-private-whole-direct-webgpu-v1",arm:process.env.VC_R206_MODE,private:true,public:false,complete:false,actual_game_rendered:false,requested_backend:backend,actual_backend:null,full_game_release:false,scope:"4P Timber actual combined new current food/ore, court architecture, layered pasture and mature forest plus genuine direct raw; no paid or namespace cold claim",actual_namespace_web_isolation_pending:true,actual_older_r213_namespace_scope_admitted:true,actual_stable_idle_military_selection_fixture:true,actual_native_model_cold_admission_pending:true,actual_before_camera_candidate_only:true,actual_private_pre_admission_candidate_only:true,actual_paid_not_tested:true,viewport:[W,VH],pck_sha256:pin.pack.sha256,sourcePins,catalog_sha256:asset.catalog_sha256,hosted_chromium_sha256:H(read(chrome)),screenshots:[],anchors:[],checks:[],requests:[],errors:[],snapshots:[],served:[],software_browser_renderer:true,physical_iphone_unverified:true};
assert(process.platform==="win32"&&gpuGate.actual_arm==="win-headless-d3d11-warp-d3d12"&&gpuGate.headless===true&&gpuGate.chrome_version===process.env.VC_ACTUAL_CHROME_VERSION&&gpuGate.stock_signed_chrome);
receipt.actual_prior_same_tab_backend_admission=gpuGate;
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
const ck=(ok,msg)=>{receipt.checks.push({ok:!!ok,msg});save();assert(ok,msg);};
const shell="index-regional-royal.html",html=read(path.join(site,shell));assert.equal(H(html),pin.files[shell].sha256);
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
 else{assert(pin.files[name]);b=read(path.join(site,name));hash=pin.files[name].sha256;assert.equal(b.length,pin.files[name].bytes);}
 assert.equal(H(b),hash);if(!receipt.served.some(r=>r.name===name))receipt.served.push({name,bytes:b.length,sha256:hash});
 res.writeHead(200,{"content-type":ctype(name),"content-length":b.length,"cache-control":"no-store","cross-origin-opener-policy":"same-origin","cross-origin-embedder-policy":"require-corp","cross-origin-resource-policy":"same-origin"});res.end(b);
}catch(e){res.writeHead(404);res.end("denied");receipt.errors.push("denied resource "+req.url);save();}});
const sourceClient=read(path.join(D,"bridge-client.mjs")).toString().replace(/^export /gm,"");
const sourceDraw=read(path.join(D,"host-external-draw-lease.mjs")).toString().replace(/^export /gm,"");
const early=sourceClient+"\n"+sourceDraw+`
const q={errors:[],received:0,attached:0,replies:[],requests:[],latest:null,game:null};
q.client=installBridge(window,{artDelta:true,nonwoodArt:true,onSnapshot:s=>{q.latest=s;q.received++;if(s?.active){q.workerHistory??=[];q.workerHistory.push({session:s.session,tick:s.tick,sequence:s.sequence,workers:s.actors.filter(a=>a.seat===s.seat&&["spear","bow"].includes(a.kind)).map(a=>({id:a.id,kind:a.kind,world:a.world,mode:a.mode}))});if(q.workerHistory.length>100)q.workerHistory.shift();}},onReply:p=>{q.replies.push(p);if(q.replies.length>200)q.replies.shift();q.game?.reply(p)},onError:e=>q.errors.push(String(e))});
const host=window.ValleyCrownRenderBridge,attach=host.attach;host.attach=cb=>{q.attached++;attach(cb)};
host.art_profile="r190-current-map-art";host.nonwood_stock_art="r211b-current-nonwood-v1";Object.defineProperty(window,"ValleyCrownNewEngineSaveNamespace",{value:"vc-three-v1",writable:false,configurable:false});Object.defineProperty(host,"save_namespace",{value:"vc-three-v1",writable:false,configurable:false});host.grand_slot_commands="r198-current-grand-v1";host.native_viewport_3d_profile="r264-viewport-3d-authority-probe-v1";q.drawLease=createNativeDrawLease(host);host.native_draw_profile="";const priorPresent=q.drawLease.present;q.drawLease.present=(...args)=>q.stopViewportLease?false:priorPresent(...args);q.project=worldToLogical;window.__R185=q;`;
const anchors=J(path.join(D,viewport==="568x320"?"anchors-568-actual.json":"anchors-subset.json"));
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
 page.on("pageerror",e=>{receipt.errors.push(String(e));save();});
 page.on("console",e=>{const x=e.text();if(x.startsWith("VC_VIEWPORT_3D_PROBE ")){receipt.actualViewport3DProbe??=[];try{receipt.actualViewport3DProbe.push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice("VC_VIEWPORT_3D_PROBE ".length)),raw:x});}catch(err){receipt.errors.push("invalid actual viewport probe "+String(err));}save();}if(x.startsWith("VC_NATIVE_PRE_CAMERA_PROBE ")||x.startsWith("VC_NATIVE_PRE_CAMERA_HANDOFF ")){const handoff=x.startsWith("VC_NATIVE_PRE_CAMERA_HANDOFF "),prefix=handoff?"VC_NATIVE_PRE_CAMERA_HANDOFF ":"VC_NATIVE_PRE_CAMERA_PROBE ";const key=handoff?"actualNativePreCameraHandoffs":"actualNativePreCameraProbes";receipt[key]??=[];try{receipt[key].push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice(prefix.length)),raw:x});}catch(err){receipt.errors.push("invalid actual native startup marker "+String(err));}save();}if(x.startsWith("VC_NATIVE_PRE_CAMERA_CULL ")){receipt.actualNativeBeforeCameraEvents??=[];try{receipt.actualNativeBeforeCameraEvents.push({atMs:Date.now(),stage:receipt.actualDiagnosticStage,event:JSON.parse(x.slice("VC_NATIVE_PRE_CAMERA_CULL ".length)),raw:x});}catch(err){receipt.errors.push("invalid actual native before-camera marker "+String(err));}save();}if(e.type()==="error"||/Instance dropped|WebGPUTimestampQueryPool|Vertex attribute .* not found/.test(x)){receipt.errors.push("console "+e.type()+": "+x);receipt.actualConsoleErrorChronology??=[];receipt.actualConsoleErrorChronology.push({atMs:Date.now(),stage:receipt.actualDiagnosticStage??"before_native_bootstrap",lastCheck:receipt.checks.at(-1)?.msg,text:x});save();}});
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!r.url().startsWith("blob:")&&!r.url().startsWith("data:")){receipt.errors.push("external request");save();}});
 receipt.actual_http_failures=[];receipt.actual_request_failures=[];
 page.on("response",r=>{if(r.status()>=400){const x={url:r.url(),status:r.status(),resource_type:r.request().resourceType()};receipt.actual_http_failures.push(x);receipt.errors.push("actual HTTP "+x.status+" "+x.url);save();}});
 page.on("requestfailed",r=>{const x={url:r.url(),resource_type:r.resourceType(),error:r.failure()?.errorText??"unknown"};receipt.actual_request_failures.push(x);receipt.errors.push("actual request failed "+x.url+" "+x.error);save();});

 await page.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});const prior=await page.evaluate(()=>Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])));ck(Object.keys(prior).length===0,"fresh isolated actual profile, no user saves");
 for(const id of ["primary","civic","crossroads","new4","variantTimber4"]){receipt.actualDiagnosticStage="native_raw_"+id;save();
  const a=anchors.find(x=>x.id===id);assert(a,id);let b=null;for(let i=0;i<60;i++){const candidate=await page.screenshot({scale:"css",timeout:45000}),im=PNG.sync.read(candidate);assert.deepEqual([im.width,im.height],[W,VH]);if(matches(im,a)){b=candidate;break;}await page.waitForTimeout(500);}
  ck(!!b,"genuine original native raw anchor "+id);const f="native-anchor-"+id+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.anchors.push({id,file:f,sha256:H(b),point:a.point});save();await page.touchscreen.tap(...a.point);
 }
 await page.waitForFunction(()=>{const q=window.__R185;const s=q.client.snapshot;return s?.active&&s.input_allowed&&s.lineage===3&&!s.terrain.hex&&s.terrain.width===257&&s.terrain.radius===128&&s.settlement_authority?.schema==="vc-r183-settlement-authority/1"&&s.settlement_authority.eligible===true;},null,{timeout:120000});
 ck(await page.evaluate(()=>window.__R185.attached===1&&!window.__R185.errors.length),"actual original Godot bridge attached, Timber V3");
 receipt.actual_native_viewport_first_snapshot=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,h=window.ValleyCrownRenderBridge;return {session:s.session,sequence:s.sequence,tick:s.tick,profile:h.native_viewport_3d_profile,oldDrawProfile:h.native_draw_profile,oldStartupProfile:h.native_draw_startup_profile??null,oldDraw:s.native_draw_budget??null};});
 const pre=(receipt.actualViewport3DProbe??[]).filter(x=>x.event.stage==="before_native_world_rebuild"),first=receipt.actual_native_viewport_first_snapshot;save();
 ck(pre.length===1&&pre[0].stage==="native_raw_variantTimber4"&&pre[0].event.actual_disable_3d===true&&pre[0].event.saved_disable_3d===false&&exactNativeModelIdentity(pre[0])!==null&&first.session>0&&first.profile==="r264-viewport-3d-authority-probe-v1"&&first.oldDrawProfile===""&&first.oldStartupProfile===null&&first.oldDraw===null&&!(receipt.actualNativeBeforeCameraEvents?.length),"actual native viewport disabled before world reconstruction, no old camera mask/startup lease used");
 receipt.actual_before_camera_no_errors_before_three=receipt.errors.length===0;save();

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
 await capture("01-native-authority-only-preload","actual native viewport-disabled UI-only preload; not full old visual comparator");
 // Genuine original native Pause before loading the heavy Three art. Never
 // modify simulator time scale, actor position, economy, save, or native input.
 const pauseTarget=await page.evaluate(()=>{const q=window.__R185,s=q.client.snapshot,c=document.querySelector("canvas#canvas"),row=s.hud.lifecycle_commands.find(x=>x.action==="pause");if(!s.active||s.hud.lifecycle_state!=="battle"||!row||row.label!=="暫停"||!c)throw Error("Actual original native Pause not available");const r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,[x,y,w,h]=row.rect,p=[Math.round(r.left+(x+w/2-vx)*r.width/vw),Math.round(r.top+(y+h/2-vy)*r.height/vh)];if(document.elementFromPoint(...p)!==c)throw Error("Actual original native Pause obscured");return {point:p,session:s.session,tick:s.tick,sequence:s.sequence,row,actualNativeCanvas:[r.left,r.top,r.width,r.height]};});
 receipt.actual_preload_native_pause={target:pauseTarget,preScreenshot:receipt.screenshots.find(x=>x.file==="01-native-authority-only-preload.png")};save();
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
 await page.addStyleTag({url:origin+"/__new/portrait-command-deck.css"});
 await page.evaluate(async({c,base,backend})=>{const q=window.__R185,m=await import("/__new/hosted-integrate.mjs"),native=document.querySelector("canvas#canvas");if(!native)throw Error("Original native canvas absent");
  const bm=await(await fetch(base+"barracks/barracks-source.json",{cache:"no-store"})).arrayBuffer(),ba=await(await fetch(base+"barracks/independent-barracks-source-audit.json",{cache:"no-store"})).json();
  q.game=await m.openActualHostedGame({client:q.client,catalog:c,assetBase:base,nativeCanvas:native,expectedBackend:backend,artProfile:"tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu",barracksBase:base+"barracks/",barracksManifestPin:{file:"barracks-source.json",bytes:bm.byteLength,sha256:"ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"},barracksIndependentAudit:ba,portraitBase:base+"portraits/",portraitManifestPin:{file:"command-portraits.json",bytes:18225,sha256:"6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff"},tevyBase:base+"tevy/",decoderBase:base+"tevy-decoders/",terrainAssetBase:base+"terrain-pbr/",woodlandAssetBase:base+"woodland/",candidateKeepCourt:true,candidateFortifiedCourt:true,candidateArchitectureContact:true,drawLease:q.drawLease,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:base+"nonwood/",onEvidence:e=>{if(e.kind==="ui-routed-request")q.requests.push(e);else if(e.kind==="scene-snapshot")q.latestScene=e;},onError:e=>q.errors.push(String(e))});
 },{c:catalog,base:origin+"/__assets/",backend});
 await page.waitForFunction(b=>{const q=window.__R185;return q.game?.evidence?.actual_backend===b||q.errors.length;},backend,{timeout:150000});
 receipt.actualDiagnosticStage="actual_three_presented_paused";save();
 const scope=await page.evaluate(()=>({scene:window.__R185.game?.evidence,errors:window.__R185.errors}));receipt.initial_scene=scope;save();
 receipt.actual_backend=scope.scene?.actual_backend??null;receipt.first_frame_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());save();
 ck(scope.scene?.actual_backend===backend&&scope.scene.actual_world_geometry_loaded===false&&receipt.first_frame_device.actual_backend===backend&&!receipt.first_frame_device.device_lost&&!receipt.first_frame_device.uncaptured_errors.length&&(backend==="webgpu"?receipt.first_frame_device.actual_gpu_queue_completed:receipt.first_frame_device.webgl2_context_confirmed),"real requested dynamic Three backend completed render, no fixed GLB world");
 // For missing visible assets evidence retain actual screenshot; do not pass or tap.
 if(scope.scene.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||scope.scene.missing.length){const partial=await capture("02-actual-three-hold","actual integrated partial Three "+backend+" HOLD, not playable");receipt.actual_partial_dynamic_render=partial.nonblank;save();throw Error("Actual visible scene coverage HOLD");}
 await page.waitForFunction(()=>{const g=window.__R185.game;return g&&g.host.querySelector(".vc-hold").hidden===true&&!g.nativeFallback;},null,{timeout:30000});
 ck(scope.scene.tevy?.rendered?.some(x=>x.id==="keep:0"&&x.triangles===19606&&x.actual_keep_court?.fortified_court?.authored_wall_triangles===788&&x.actual_keep_court.fortified_court.gate_clear_m===1.98&&x.actual_keep_court.fortified_court.original_keep_xz_unchanged===true&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f"&&x.actual_full_triangle_sat===true&&x.actual_current_occupied_cells===81&&x.actual_keep_court?.actual_parts===3&&x.actual_keep_court.selectable_entities_added===0&&x.actual_keep_court.keep_authority_unchanged===true)&&scope.scene.currentTerrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&!!scope.scene.lighting,"actual Tevy own keep/current-authorized terrain PBR and directed light, no guessed art");
 // Confirm the actual native game stayed paused throughout the real renderer
 // load, then resume via the newly visible native-token-owned DOM command.

 const pausePng=await page.screenshot({scale:"css",timeout:45000}),pauseFile="actual-preload-paused-three.png";fs.writeFileSync(path.join(out,pauseFile),pausePng,{flag:"wx"});receipt.actual_preload_native_pause.pausedThreeScreenshot={file:pauseFile,sha256:H(pausePng),bytes:pausePng.length,actualOriginalPng:true};save();
 const frozenThree=await pausedState();
 if(receipt.actual_paused_native_pair){try{assert.deepEqual(frozenThree,frozenNative);receipt.actual_paused_native_pair.after=receipt.actual_preload_native_pause.pausedThreeScreenshot;receipt.actual_paused_native_pair.actual_pair_verified=true;receipt.actual_paused_native_pair.actual_old_vs_new_visual_comparison_claim=false;receipt.actual_paused_native_pair.afterStateSha256=H(Buffer.from(JSON.stringify(frozenThree)));}catch(e){receipt.actual_paused_native_pair_optional_hold="Actual paired authoritative state differs; no matched claim: "+String(e).slice(0,240);}save();}
 receipt.actualDiagnosticStage="actual_three_raw_resume";save();
 const resumeTarget=await page.evaluate(p=>{const q=window.__R185,s=q.client.snapshot,g=q.game,row=s.hud.lifecycle_commands.find(x=>x.action==="resume"),b=g.host.querySelector('button[data-actual-lifecycle-action="resume"]');if(!s.active||s.session!==p.session||s.tick!==p.tick||s.hud.lifecycle_state!=="paused"||s.input_allowed||!row||!b||b.disabled||b.getAttribute("aria-label")!==row.label||!g.displayedSnapshot||g.displayedSnapshot.session!==s.session||g.displayedSnapshot.tick!==s.tick||g.nativeFallback)throw Error("Actual paused native lifecycle not preserved during renderer load");const r=b.getBoundingClientRect(),point=[Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)],hit=document.elementFromPoint(...point);if(r.width<43.9||r.height<43.9||!(hit===b||b.contains(hit)))throw Error("Actual native token Resume not visible/hittable");return {session:s.session,tick:s.tick,sequence:s.sequence,row,point,rect:[r.x,r.y,r.width,r.height],requestCount:q.requests.length,replyCount:q.replies.length};},genuinelyPaused);
 receipt.actual_preload_native_pause.resumeTarget=resumeTarget;save();
 await page.touchscreen.tap(...resumeTarget.point);
 await page.waitForFunction(p=>{const q=window.__R185,s=q.client.snapshot,g=q.game,rows=q.requests.slice(p.requestCount),r=rows.find(x=>x.type==="lifecycle"&&x.action==="resume"&&x.token===p.row.token),reply=q.replies.slice(p.replyCount).find(x=>x.request_id===r?.request_id);return s.active&&s.session===p.session&&s.sequence>p.sequence&&s.hud.lifecycle_state==="battle"&&s.input_allowed&&s.tick>p.tick&&g.displayedSnapshot?.session===s.session&&g.displayedSnapshot.hud.lifecycle_state==="battle"&&reply?.accepted===true;},resumeTarget,{timeout:45000});
 receipt.actual_preload_native_pause.resumeProof=await page.evaluate(p=>{const q=window.__R185,s=q.client.snapshot,g=q.game,request=q.requests.slice(p.requestCount).find(x=>x.type==="lifecycle"&&x.action==="resume"&&x.token===p.row.token),reply=q.replies.slice(p.replyCount).find(x=>x.request_id===request?.request_id);return {request,reply,session:s.session,tick:s.tick,sequence:s.sequence,shownSequence:g.displayedSnapshot.sequence,shownLifecycle:g.displayedSnapshot.hud.lifecycle_state,lifecycle:s.hud.lifecycle_state,input:s.input_allowed};},resumeTarget);
 save();ck(receipt.actual_preload_native_pause.resumeProof.reply?.accepted===true&&receipt.actual_preload_native_pause.resumeProof.tick>genuinelyPaused.tick,"actual paused native tick frozen across heavy load then real Resume accepted and game advanced");

 const state=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=g.displayedSnapshot;if(!s)throw Error("actual displayed source snapshot absent");const r=g.canvas.getBoundingClientRect();return {session:s.session,sequence:s.sequence,tick:s.tick,lineage:s.lineage,view:s.view,hud:s.hud,terrain:{width:s.terrain.width,radius:s.terrain.radius,hex:s.terrain.hex,cell_m:s.terrain.cell_m,current_b64:s.terrain.current_b64,explored_b64:s.terrain.explored_b64,known_terrain_b64:s.terrain.known_terrain_b64},actors:s.actors,sites:s.sites,stocks:s.stocks,stock_art_current:s.stock_art_current,nonwood_stock_art_current:s.nonwood_stock_art_current,native_draw_budget:s.native_draw_budget,settlement_authority:s.settlement_authority,flags:s.flags,keeps:s.keeps,render:g.evidence,rect:{left:r.left,top:r.top,width:r.width,height:r.height},ui:{hold:g.host.querySelector(".vc-hold").hidden===false,visible:!g.host.hidden,nativeFallback:g.nativeFallback}};});
 const initial=await state();receipt.snapshots.push({label:"actual-three-opening",sample:initial});save();
 const wa=initial.render.currentWoodsArt,sa=initial.stock_art_current,auth=new Map(sa?.rows?.map(r=>[r.id,r])??[]),actual=new Map(initial.stocks.map(r=>[r.id,r]));
 ck(initial.render.combinedCurrentArt&&initial.render.oldWoodFallback===false&&initial.render.currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG"&&initial.render.currentFogVeil.unknown_geography_rendered===false&&initial.render.currentFogVeil.source_visibility_unchanged&&initial.render.currentTufts?.status==="PRIVATE_ACTUAL_CURRENT_TUFTS"&&initial.render.currentTufts.actualTufts>0&&initial.render.currentTufts.allGeometryWithinOwnCurrentCell,"actual layered fog/tufts complete and no hidden geometry");
 ck(wa?.status==="PRIVATE_CURRENT_WOODS"&&wa.rendered.length>0&&wa.held.length===0&&wa.canopyBudgetFallback.length===0&&wa.rendered.every(x=>{const a=auth.get(x.stock),b=actual.get(x.stock);return a&&b&&a.kind===1&&b.kind===1&&b.left===x.wood_left&&a.cells.length===x.cells&&x.all_source_geometry_inside_actual_mask===true&&x.trees.length===5}),"actual new mature woodland only from real finite authorized full current stock");
 ck(await page.evaluate(()=>{const q=window.__R185,h=q.game.host,s=q.client.snapshot,d=h.querySelector(".vc-deck").getBoundingClientRect(),b=h.querySelector(".vc-native-deck-toggle"),rows=s.hud.commands;const r=b.getBoundingClientRect();if(s.hud.selected.length||s.hud.facility!==-1||s.hud.pending||d.width!==0||d.height!==0)return false;if(rows.length===0)return b.hidden&&r.width===0&&r.height===0;if(rows.length!==1||rows[0].method!=="presentation_control"||rows[0].action!=="deck_open")return false;const c=rows[0],hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !b.hidden&&!b.disabled&&r.width>=44&&r.width<=56.1&&r.height>=44&&r.height<=44.1&&r.x>=0&&r.y>=0&&r.right<=innerWidth+.1&&r.bottom<=innerHeight+.1&&b.dataset.actualAction===c.action&&b.dataset.actualToken===c.token&&b.getAttribute("aria-label")===c.label&&(hit===b||b.contains(hit))&&h.querySelectorAll('button[data-actual-action="deck_open"]').length===1;}),"actual compact opening standalone native deck toggle or truly empty deck, no field cover");
 const nw=initial.render.currentNonwoodArt,na=initial.nonwood_stock_art_current?.rows??[],nx=new Map(na.map(r=>[r.id,r]));
 ck(initial.render.actualExplicitWebGPUKeepCourtCandidate&&initial.render.actualExplicitWebGPUPaidMassCandidate&&nw?.actual_backend==="webgpu"&&nw.actual_no_backend_fallback===true&&nw.status==="PRIVATE_CURRENT_NONWOOD_ART"&&nw.held.length===0&&initial.render.actualNonwoodBaselineFallbackIds.length===0&&nw.rendered.some(r=>r.kind===0)&&nw.rendered.some(r=>r.kind===2)&&nw.rendered.every(r=>{const a=nx.get(r.stock),b=actual.get(r.stock);return a&&b&&a.kind===r.kind&&a.left===r.actual_left&&b.left===r.actual_left&&a.cells.length===r.actual_current_mask_cells&&r.actual_full_triangle_sat===true&&r.triangles===(r.kind===0?3950:2040);}),"actual live WebGPU full-current food/iron source masks and full triangle SAT; no baseline fallback");
 const contact=initial.render.currentArchitectureContact;ck(initial.render.actualExplicitWebGPUFortifiedCourtCandidate&&contact?.status==="PRIVATE_ACTUAL_ARCHITECTURE_CONTACT"&&contact.actual_current_samples>0&&contact.noncurrent_changed===0&&contact.actual_scene_roots.some(r=>r.id==="keep:0"&&r.complete_geometry_triangles===19606&&r.source_ground_polygons>0)&&!contact.actual_model_or_camera_mutation,"actual current geometry-derived ground contact and exact fortified keep WebGPU no extra geometry outside current mask");
 await page.waitForFunction(()=>window.ValleyCrownRenderBridge.native_draw_state==="presented",{},{timeout:15000});
 for(let i=0;i<150&&!(receipt.actualViewport3DProbe??[]).some(x=>x.event.stage==="presented_native_session");i++)await new Promise(r=>setTimeout(r,100));
 const presented=(receipt.actualViewport3DProbe??[]).filter(x=>x.event.stage==="presented_native_session");
 ck(presented.length===1&&presented[0].event.session===initial.session&&presented[0].event.actual_disable_3d===true&&exactNativeModelIdentity(presented[0])===exactNativeModelIdentity(pre[0])&&!(receipt.actualViewport3DProbe??[]).some(x=>x.event.stage==="restore")&&initial.native_draw_budget==null,"actual viewport-only suppression retained while genuine same session Three render presented");
 receipt.actual_viewport_exact_model_identity=exactNativeModelIdentity(pre[0]);receipt.actual_viewport_native_opening=presented[0];receipt.actual_combined_opening_verified=true;receipt.actual_live_whole_art_opening={native_authority_schema:initial.nonwood_stock_art_current.schema,actual_stock_ids:nw.rendered.map(r=>r.id),actual_same_packet_sequence:initial.sequence,actual_same_packet_tick:initial.tick,actual_webgpu:true,court_triangles:19606,actual_current_contact:contact,paid_mass_profile_enabled:true,public:false};save();
 ck(!initial.ui.hold&&initial.ui.visible&&!initial.ui.nativeFallback&&initial.render.actors.length>0&&initial.render.actual_backend===backend,"actual visible R186 Three canvas, current actors, no original renderer fallback");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"real CSS visible command targets >=44");
 const gpuOpening=await capture("02-after-actual-three-opening","actual Tevy current art integrated Three "+backend+" battle opening");ck(gpuOpening.nonblank&&gpuOpening.canvas_only?.nonblank,"actual visible WebGPU game canvas field and projected real keep pixels; UI-only blank cannot pass");
 receipt.actual_same_tab_native_webgl2_after=await page.evaluate(()=>{const c=document.querySelector("canvas#canvas"),gl=c?.getContext("webgl2");return {available:!!gl,lost:gl?.isContextLost()??true};});save();ck(receipt.actual_same_tab_native_webgl2_after.available&&!receipt.actual_same_tab_native_webgl2_after.lost,"actual original native WebGL2 remains live while integrated game WebGPU is visible");
 ck(receipt.served.filter(x=>x.name.startsWith("__assets/portraits/icons/")&&x.name.endsWith(".png")).length===7&&receipt.served.some(x=>x.name==="__assets/portraits/command-portraits.json"&&x.sha256===asset.actual_command_portrait_manifest_sha256),"actual seven model-derived portrait source assets loaded, unchanged command authority");receipt.actual_game_rendered=true;save();
 if(viewport==="568x320"){receipt.actual_narrow_group_before_direct_move=true;save();
 // Select naturally stable idle own units, not moving gatherers. Never
 // change their simulator mode, position, orders, time scale, or economy.
 const stablePlan=await page.waitForFunction(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  if(!s.active||!s.input_allowed||s.hud.lifecycle_state!=="battle"||s.hud.pending||g.nativeFallback||d?.session!==s.session||d.sequence!==s.sequence||JSON.stringify(d.view)!==JSON.stringify(v))return false;
  const rows=s.actors.filter(a=>a.seat===s.seat&&a.mode==="idle"&&g.evidence.actors.some(z=>z.id===a.id)).map(a=>({id:a.id,kind:a.kind,world:a.world,mode:a.mode,position:q.project(v,[a.world[0],a.world[1]+.45,a.world[2]])}));
  const h=q.boxNaturalIdleHistory??=[];if(!h.length||h.at(-1).sequence!==s.sequence){h.push({session:s.session,tick:s.tick,sequence:s.sequence,view:v,rows});if(h.length>64)h.shift();}
  const dist=(a,b)=>Math.hypot(...a.map((n,i)=>n-b[i])),stable=rows.map(a=>{const samples=[];for(let i=h.length-1;i>=0;i--){const frame=h[i],z=frame.rows.find(x=>x.id===a.id);if(frame.session!==s.session||JSON.stringify(frame.view)!==JSON.stringify(v)||!z||z.mode!=="idle"||dist(z.world,a.world)>.025)break;samples.push({tick:frame.tick,sequence:frame.sequence,world:z.world,mode:z.mode});}return {...a,samples,heldTicks:samples.length?s.tick-samples.at(-1).tick:0};}).filter(a=>a.heldTicks>=8&&new Set(a.samples.map(z=>z.tick)).size>=3);
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  for(let i=0;i<stable.length;i++)for(let j=i+1;j<stable.length;j++){const u=stable[i],z=stable[j],a=[Math.min(u.position[0],z.position[0])-12,Math.min(u.position[1],z.position[1])-12],b=[Math.max(u.position[0],z.position[0])+12,Math.max(u.position[1],z.position[1])+12],steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b];if(steps.every(p=>!blocked(p)&&document.elementFromPoint(r.left+(p[0]-vx)*r.width/vw,r.top+(p[1]-vy)*r.height/vh)===g.canvas))return {ids:[u.id,z.id],actors:[u,z],session:s.session,tick:s.tick,sequence:s.sequence,view:v,steps};}
  return false;
 },{},{timeout:45000,polling:250}).then(h=>h.jsonValue());
 receipt.actual_natural_idle_box_group=stablePlan;save();const pair=stablePlan.ids;
 const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
 try{const box=await rawProof.boxSelect(pair,stablePlan);ck(pair.every(id=>box.after.snapshot.hud.selected.includes(id)),"actual raw single-finger range selection includes both naturally idle current own units");receipt.actual_box_selection_verified=true;save();await capture("06-actual-three-box-selected","actual new renderer native rectangle group selection");}finally{await rawProof.dispose();}
}
 // Exact current rendered worker selection, preserving the native nearest actor rule.
 // Keep actual raw DOM touch/accepted native request and actor id strict.
 receipt.actualDiagnosticStage="current_three_stable_idle_direct";save();
 const planTarget=()=>page.evaluate(()=>{const q=window.__R185,g=q.game,s=q.client.snapshot,d=g.displayedSnapshot,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  if(!d||d.session!==s.session||JSON.stringify(d.view)!==JSON.stringify(v)||!s.input_allowed||s.hud.selected.length)throw Error("No current unselected displayed native view");
  const project=(m,a)=>q.project(m.view,[a.world[0],a.world[1]+.52,a.world[2]]);
  const screen=p=>[Math.round(r.left+(p[0]-vx)*r.width/vw),Math.round(r.top+(p[1]-vy)*r.height/vh)];
  const logical=p=>[vx+(p[0]-r.left)*vw/r.width,vy+(p[1]-r.top)*vh/r.height];
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const distance=(a,b)=>Math.hypot(...a.map((n,i)=>n-b[i]));
  const rows=[];const history=q.workerHistory??[];
  for(const a of s.actors){if(a.seat!==s.seat||!["spear","bow"].includes(a.kind)||a.mode!=="idle"||!g.evidence.actors.some(z=>z.id===a.id))continue;
   const prev=d.actors.find(z=>z.id===a.id);if(!prev)continue;
   const native=project(s,a),display=project(d,prev),p=screen(native),at=logical(p),drift=distance(native,display),margin=Math.min(...s.actors.filter(z=>z.id!==a.id).map(z=>distance(project(s,z),at)),...d.actors.filter(z=>z.id!==a.id).map(z=>distance(project(d,z),at)));
   if(drift>2||distance(native,at)>2||margin<12||blocked(at)||document.elementFromPoint(...p)!==g.canvas)continue;
   const stable=[];for(let i=history.length-1;i>=0;i--){const sample=history[i],w=sample.workers.find(w=>w.id===a.id);if(sample.session!==s.session||!w||w.kind!==a.kind||w.mode!=="idle"||distance(w.world,a.world)>.025)break;stable.push({tick:sample.tick,sequence:sample.sequence,world:w.world,mode:w.mode});}
   const heldTicks=stable.length?s.tick-stable[stable.length-1].tick:0;
   const stationary=a.mode==="idle"&&heldTicks>=8&&new Set(stable.map(w=>w.tick)).size>=3;if(!stationary)continue;
   rows.push({id:a.id,kind:a.kind,p,logical:at,native,display,drift,margin,mode:a.mode,stationary,heldTicks,stableSamples:[...stable.slice(0,11),...stable.slice(-1)],session:s.session,sequence:s.sequence,displayedSequence:d.sequence,tick:s.tick,requestCount:q.requests.length,replyCount:q.replies.length,eventCount:q.inputTrace?.length??0});}
  rows.sort((a,b)=>Number(b.stationary)-Number(a.stationary)||b.heldTicks-a.heldTicks||b.margin-a.margin||a.drift-b.drift||a.id-b.id);
  if(!rows.length)throw Error("No unambiguous naturally idle current-rendered military; never tap overlapping actors");
  // Observe native/traced selection at the actual pointer events, not a simulated input.
  if(!q.inputTrace){q.inputTrace=[];
  const observed=e=>{const fresh=q.client.snapshot,shown=g.displayedSnapshot,css=[e.clientX,e.clientY],at=[fresh.view.logical_rect[0]+(css[0]-g.canvas.getBoundingClientRect().left)*fresh.view.logical_rect[2]/g.canvas.getBoundingClientRect().width,fresh.view.logical_rect[1]+(css[1]-g.canvas.getBoundingClientRect().top)*fresh.view.logical_rect[3]/g.canvas.getBoundingClientRect().height];q.inputTrace.push({event:e.type,trusted:e.isTrusted,pointerType:e.pointerType,css,at,canvasHit:e.target===g.canvas,session:fresh.session,sequence:fresh.sequence,shownSequence:shown?.sequence,tick:fresh.tick,selected:fresh.hud.selected.slice(),actors:fresh.actors.map(a=>({id:a.id,seat:a.seat,kind:a.kind,mode:a.mode,distance:distance(project(fresh,a),at),world:a.world})).sort((a,b)=>a.distance-b.distance).slice(0,4)});if(q.inputTrace.length>50)q.inputTrace.shift();};
  for(const type of ["pointerdown","pointerup","pointercancel"])g.canvas.addEventListener(type,observed,{capture:true});}
  return {...rows[0],candidateCount:rows.length};
 });
 let target=null;receipt.actual_selection_attempts=[];let picked=false;
 for(let attempt=0;attempt<3;attempt++){
  await page.waitForFunction(()=>{const q=window.__R185,s=q.client.snapshot,d=q.game.displayedSnapshot;return s?.active&&s.input_allowed&&d?.sequence===s.sequence&&s.actors.some(a=>a.seat===s.seat&&["spear","bow"].includes(a.kind)&&a.mode==="idle"&&(q.workerHistory??[]).some(h=>h.session===s.session&&s.tick-h.tick>=8&&h.workers.some(x=>x.id===a.id&&x.kind===a.kind&&x.mode==="idle"&&Math.hypot(...x.world.map((v,i)=>v-a.world[i]))<=.025)));},null,{timeout:45000,polling:100});
  target=await planTarget();receipt.actual_selection_target=target;const record={attempt:attempt+1,target};receipt.actual_selection_attempts.push(record);save();
  await page.touchscreen.tap(...target.p);
  // Wait for exact accepted raw request reply, not merely selection. A native
  // accepted empty-ground no-op can be retried from a new actual snapshot.
  await page.waitForFunction(t=>{const q=window.__R185;return q.requests.slice(t.requestCount).some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-t.logical[i]))<2&&q.replies.slice(t.replyCount).some(p=>p.request_id===r.request_id&&p.session===t.session));},target,{timeout:30000,polling:100});
  record.trace=await page.evaluate(t=>{const q=window.__R185,r=q.requests.slice(t.requestCount).find(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-t.logical[i]))<2),p=q.replies.slice(t.replyCount).find(p=>p.request_id===r?.request_id&&p.session===t.session),events=q.inputTrace.slice(t.eventCount).filter(e=>e.trusted&&e.pointerType==="touch"&&e.canvasHit&&Math.hypot(...e.at.map((v,i)=>v-t.logical[i]))<2),e=events.find(e=>e.event==="pointerup"),down=events.find(e=>e.event==="pointerdown");return {request:r,down,reply:p&&{request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot.hud.selected,sequence:p.snapshot.sequence,tick:p.snapshot.tick,facility:p.snapshot.hud.facility,pending:p.snapshot.hud.pending},event:e,current:{selected:q.client.snapshot.hud.selected,session:q.client.snapshot.session,facility:q.client.snapshot.hud.facility,pending:q.client.snapshot.hud.pending}}},target);save();
  const t=record.trace;ck(t.request?.request_id===t.reply?.request_id&&t.reply?.accepted&&t.event?.trusted&&t.event.pointerType==="touch"&&t.event.canvasHit,"actual adaptive trusted raw native routed attempt "+(attempt+1));
  // Actual physical point selects whoever is truly visible at that point
  // on both trusted pointer events. If a moving worker enters the point,
  // retain original planned identity separately; never claim it was selected.
  const d=t.down,u=t.event,down=d?.actors?.[0],up=u?.actors?.[0];
  const exactCurrent=!!(d?.trusted&&u?.trusted&&d.pointerType==="touch"&&u.pointerType==="touch"&&d.canvasHit&&u.canvasHit&&d.shownSequence===d.sequence&&u.shownSequence===u.sequence&&d.session===target.session&&u.session===target.session&&down?.id===up?.id&&up?.seat===0&&up?.kind===target.kind&&["spear","bow"].includes(up?.kind)&&up.id===target.id&&down.id===target.id&&down.mode==="idle"&&up.mode==="idle"&&Math.hypot(...down.world.map((v,i)=>v-up.world[i]))<=.025&&down.distance<=2&&up.distance<=2&&(d.actors[1]?.distance??Infinity)>=12&&(u.actors[1]?.distance??Infinity)>=12&&t.reply.selected.length===1&&t.reply.selected[0]===up.id&&t.current.selected.length===1&&t.current.selected[0]===up.id&&t.current.session===target.session);
  if(exactCurrent){const chosen=up.id;record.actualContemporaneousTarget={id:chosen,originalPlannedId:target.id,changedFromPlan:chosen!==target.id,downSequence:d.sequence,upSequence:u.sequence,downDistance:down.distance,upDistance:up.distance,nearestRunnersUp:[d.actors[1]?.distance??null,u.actors[1]?.distance??null]};target={...target,id:chosen,originalPlannedId:target.id,actualContemporaneousTarget:record.actualContemporaneousTarget};receipt.actual_selection_target=target;picked=true;save();break;}
  // Only a proven accepted empty selection no-op may permit another real tap.
  // Never retry a different selected actor, facility, pending paid command,
  // stale session/rejected bridge, or uncertain input.
  if(t.reply.selected.length||t.current.selected.length||t.reply.facility!==-1||t.current.facility!==-1||t.reply.pending||t.current.pending||t.current.session!==target.session)throw Error("Actual non-empty or stale unexpected selection; no retry");
  if(!t.down?.trusted||t.down.shownSequence!==t.down.sequence||t.event.shownSequence!==t.event.sequence||t.down.session!==target.session||t.event.session!==target.session||t.down.actors.some(a=>a.distance<=22)||t.event.actors.some(a=>a.distance<=22)||!t.down.actors.some(a=>a.id===target.id&&a.distance>22)||!t.event.actors.some(a=>a.id===target.id&&a.distance>22))throw Error("Actual empty no-op not proven at both current pointer frames; no retry");
  ck(true,"actual moving worker left native hit radius; proven empty no-op only");
 }
 ck(picked,"actual exact contemporaneous naturally idle military selected by accepted trusted native touch");
 receipt.actual_selection_trace=await page.evaluate(()=>{const q=window.__R185;return {events:q.inputTrace,requests:q.requests,replies:q.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence})),errors:q.errors,selected:q.client.snapshot.hud.selected};});save();
 await page.waitForFunction(t=>{const q=window.__R185,g=q.game,d=g.displayedSnapshot;return d?.session===t.session&&d.hud.selected.includes(t.id)&&g.evidence?.sequence===d.sequence&&!g.nativeFallback;},target,{timeout:30000,polling:100});
 const selected=await state();receipt.snapshots.push({label:"actual-three-selected",target,sample:selected});save();ck(selected.hud.selected.includes(target.id),"real DOM Three touchscreen selects actual native actor");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host,s=window.__R185.client.snapshot;return h.classList.contains("vc-actual-portraits")&&[...h.querySelectorAll("button[data-actual-action]")].every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9&&r.top>=0&&r.left>=0&&r.right<=innerWidth+.1&&r.bottom<=innerHeight+.1&&s.hud.commands.some(c=>c.action===b.dataset.actualAction&&c.label===b.getAttribute("aria-label"));});}),"actual portrait HUD visible buttons safe and original labels");
 await capture("03-actual-three-selected","actual native selection via new touchscreen canvas");
 if(mode==="paid"){
  const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
  let paid;try{paid=await require("./paid-build-train-save.cjs").runPaid({page,hostName:"__R185",proof:rawProof,out,receipt,save,worker:target.id});}finally{await rawProof.dispose();}
  // Verify actual paid site in the real current displayed packet, never a captured
  // benchmark housing/barracks packet pasted into live gameplay.
  await page.waitForFunction(()=>{const g=window.__R185.game,d=g.displayedSnapshot,e=g.evidence;return d?.active&&e?.actual_backend==="webgpu"&&e.sequence===d.sequence&&e.actualCurrentBarracks?.rendered?.some(x=>x.actual_paid_barracks_mass?.actual_paid_sat===true&&d.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.kind==="barracks"&&s.owner===d.seat));},null,{timeout:30000});
  const paidVisual=await state();const actualPaidRows=paidVisual.render.actualCurrentBarracks.rendered.filter(x=>paidVisual.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.kind==="barracks"&&s.owner===0));ck(actualPaidRows.length>0&&actualPaidRows.every(x=>x.actual_full_triangle_sat===true&&x.triangles===4856&&x.actual_paid_barracks_mass?.actual_same_xz_projection&&x.actual_paid_barracks_mass?.actual_source_materials_unchanged),"actual own fully completed paid barracks full WebGPU mass source and no footprint change");
  receipt.actual_live_paid_art={tick:paidVisual.tick,session:paidVisual.session,sequence:paidVisual.sequence,barracks:actualPaidRows,housing:paidVisual.render.tevy.rendered.filter(x=>x.kind==="housing"&&x.actual_paid_house_mass&&paidVisual.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.owner===0)),native_paid_sites:paidVisual.sites.filter(s=>s.done&&s.owner===0),public:false};save();
  await capture("actual-live-paid-whole-art","actual current paid WebGPU built village, source native current packet");
  // Genuine cold browser restart of same isolated profile, unchanged save.
  // First three original reviewed anchors only; no guessed Continue tap.
  receipt.requests=await page.evaluate(()=>window.__R185.requests);receipt.replies=await page.evaluate(()=>window.__R185.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason})));assert.equal(receipt.errors.length,0);
  await context.close();context=null;
  context=await chromium.launchPersistentContext(path.join(out,"isolated-profile"),{executablePath:chrome,channel:"chrome",chromiumSandbox:true,headless:gpuGate.headless,viewport:{width:W,height:VH},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:gpuGate.args,env:gpuEnv,serviceWorkers:"block"});
  await context.addInitScript({content:early});const cold=context.pages()[0]??await context.newPage();await cold.goto(origin+"/"+shell,{waitUntil:"domcontentloaded"});
  const storage=()=>cold.evaluate(async()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage).sort(),idb:(await indexedDB.databases()).map(x=>x.name).sort()}));
  assert.deepEqual(await storage(),paid.storage);
  for(const id of ["primary","civic","crossroads"]){const a=anchors.find(x=>x.id===id);assert(a);let b=null;for(let i=0;i<60;i++){const x=await cold.screenshot({scale:"css",timeout:45000});if(matches(PNG.sync.read(x),a)){b=x;break;}await cold.waitForTimeout(500);}ck(!!b,"actual cold original reviewed title "+id);const f="cold-native-"+id+".png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.anchors.push({id:"cold-"+id,file:f,sha256:H(b),point:a.point});save();await cold.touchscreen.tap(...a.point);}
  await cold.waitForTimeout(3000);
  const b=await cold.screenshot({scale:"css",timeout:45000}),im=PNG.sync.read(b);assert.deepEqual([im.width,im.height],[W,VH]);const f="actual-cold-single-slot-discovery-unreviewed.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,dimensions:[W,VH],kind:"actual cold unreviewed original Continue layout only, not resumed",unmodified:true});
  assert.deepEqual(await storage(),paid.storage);receipt.actualPaidLifecycle.actualColdDiscoveryOnly=true;receipt.actualPaidLifecycle.actualColdResume=false;receipt.complete=true;save();return;
 }
 const planMove=id=>page.evaluate(id=>{
  const q=window.__R185,g=q.game,s=q.client.snapshot,shown=g.displayedSnapshot,v=s.view,t=s.terrain,r=g.canvas.getBoundingClientRect(),a=s.actors.find(a=>a.id===id),[vx,vy,vw,vh]=v.logical_rect,m=t.cell_m;
  if(!a||a.seat!==s.seat||!["spear","bow"].includes(a.kind)||!s.hud.selected.includes(id)||!shown?.hud.selected.includes(id)||shown.session!==s.session||JSON.stringify(shown.view)!==JSON.stringify(v)||s.hud.pending||s.hud.facility!==-1)throw Error("actual selected worker/current visual unavailable");
  const j=c=>(c[1]+t.radius)*t.width+c[0]+t.radius,key=c=>c.join(","),distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i])),cheb=(a,b)=>Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
  const authority=s.settlement_authority;
  if(!authority?.eligible||!Array.isArray(authority.rows))throw Error("actual current full settlement authority unavailable");
  const rows=authority.rows.filter(x=>x.complete&&Array.isArray(x.cells)&&x.cells.length&&x.cells.every(c=>t.current[j(c)]));
  const keepRows=s.keeps.filter(k=>k.alive).map(k=>{const row=rows.find(x=>x.key==="keep:"+k.id);if(!row)throw Error("visible keep has no full current footprint authority");return {id:"keep:"+k.id,cell:k.cell,cells:row.cells};});
  const siteRows=s.sites.map(x=>({id:"site:"+x.id,cell:x.cell,cells:x.footprint}));
  if(siteRows.some(x=>!Array.isArray(x.cells)||!x.cells.length))throw Error("actual site footprint missing");
  // Fixture-only conservative no-touch margins, NOT gameplay placement rules.
  // Native keep ray_hit uses a segment ground-ray*8m -> ground. Exclude
  // projected full current footprint prism y=0..8m, pad by two cells and
  // 24 logical px; also keep center ≥12 cells away. No roof/anchor-only tap.
  const prism=(cells,pad,height)=>{const xs=cells.map(c=>c[0]),zs=cells.map(c=>c[1]),x0=Math.min(...xs)-pad,x1=Math.max(...xs)+pad,z0=Math.min(...zs)-pad,z1=Math.max(...zs)+pad,pts=[];
   for(const x of [x0,x1])for(const z of [z0,z1])for(const y of [0,height])pts.push(q.project(v,[x*m,y,z*m]));
   return [Math.min(...pts.map(p=>p[0]))-24,Math.min(...pts.map(p=>p[1]))-24,Math.max(...pts.map(p=>p[0]))+24,Math.max(...pts.map(p=>p[1]))+24];};
  const structures=[...keepRows,...siteRows].map(x=>({...x,bounds:prism(x.cells,2.5,8)}));
  const stockArt=s.stock_art_current?.rows??[],stockRows=s.stocks.filter(x=>x.left>0).map(x=>{const wood=stockArt.find(y=>y.id===x.id&&y.kind===1);const cells=wood?.cells?.length?wood.cells:[x.cell];return {id:"stock:"+x.id,cell:x.cell,cells,bounds:prism(cells,wood?1.5:3.5,6),true_current_wood_mask:!!wood};});
  const occupied=new Set([...structures,...stockRows].flatMap(x=>x.cells.map(key)).concat([...s.actors,...s.flags].map(x=>key(x.cell))));
  const pointIn=(p,b)=>p[0]>=b[0]&&p[0]<=b[2]&&p[1]>=b[1]&&p[1]<=b[3];
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const candidates=[],worldCandidates=[],counts={currentDry:0,worldClear:0,screenClear:0,prismClear:0,actorClear:0};
  for(let dz=-28;dz<=28;dz++)for(let dx=-28;dx<=28;dx++){
   const rad=Math.hypot(dx,dz);if(rad<3||rad>28)continue;
   const cell=[a.cell[0]+dx,a.cell[1]+dz],i=j(cell);if(Math.abs(cell[0])>=t.radius||Math.abs(cell[1])>=t.radius||occupied.has(key(cell))||!t.current[i]||!t.explored[i]||t.known[i]!==1)continue;
   counts.currentDry++;
   if(keepRows.some(k=>cheb(cell,k.cell)<12)||structures.some(x=>x.cells.some(c=>cheb(c,cell)<3))||stockRows.some(x=>x.cells.some(c=>cheb(c,cell)<4)))continue;
   counts.worldClear++;worldCandidates.push({cell,distanceCells:rad});
   const logical0=q.project(v,[cell[0]*m,0,cell[1]*m]),css=[Math.round(r.left+(logical0[0]-vx)*r.width/vw),Math.round(r.top+(logical0[1]-vy)*r.height/vh)],logical=[vx+(css[0]-r.left)*vw/r.width,vy+(css[1]-r.top)*vh/r.height];
   if(distance(logical,logical0)>2||document.elementFromPoint(...css)!==g.canvas||blocked(logical)||logical[1]>vy+vh*.75)continue;
   counts.screenClear++;
   if([...structures,...stockRows].some(x=>pointIn(logical,x.bounds)))continue;
   counts.prismClear++;
   const actorMargin=Math.min(...s.actors.map(z=>distance(q.project(v,[z.world[0],z.world[1]+.52,z.world[2]]),logical)));
   if(actorMargin<22)continue;counts.actorClear++;
   const structureMargin=Math.min(...structures.map(x=>Math.min(...x.cells.map(c=>cheb(c,cell))))),stockMargin=Math.min(...stockRows.map(x=>Math.min(...x.cells.map(c=>cheb(c,cell)))));
   candidates.push({id,cell,p:css,logical,oldWorld:a.world,session:s.session,sequence:s.sequence,tick:s.tick,actorMargin,structureMargin,stockMargin,distanceCells:rad,requestCount:q.requests.length,replyCount:q.replies.length,eventCount:q.inputTrace?.length??0});
  }
  // Prefer reachable near points first; all excluded conservative shells remain fixed. Native owns pathfinding.
  candidates.sort((a,b)=>a.distanceCells-b.distanceCells||b.actorMargin-a.actorMargin||b.structureMargin-a.structureMargin);
  worldCandidates.sort((a,b)=>a.distanceCells-b.distanceCells);
  if(!candidates.length)return {hold:true,session:s.session,tick:s.tick,sequence:s.sequence,counts,worldCandidates:worldCandidates.slice(0,12),actor:{id,cell:a.cell,world:a.world},view:v};
  return {...candidates[0],candidateCount:candidates.length,searchRadiusCells:28,counts,structureGuards:structures.map(x=>({id:x.id,cell:x.cell,cells:x.cells,bounds:x.bounds})),stockGuards:stockRows.map(x=>({id:x.id,cell:x.cell,cells:x.cells,bounds:x.bounds,true_current_wood_mask:x.true_current_wood_mask}))};
 },id);
 // No old unsafe candidate retry. Preserve exact current full guards and
 // search progressively farther current dry ground, then use only genuine
 // two-finger camera input to bring a possible clear cell into view.
 receipt.actual_move_search_attempts=[];
 let move=null;
 for(let searchAttempt=0;searchAttempt<4;searchAttempt++){
  const probe=await planMove(target.id);receipt.actual_move_search_attempts.push({attempt:searchAttempt+1,probe});save();
  if(!probe.hold){move=probe;break;}
  if(searchAttempt===3||!probe.worldCandidates.length)break;
  const reframe=await page.evaluate(({id,attempt,wanted})=>{const q=window.__R185,g=q.game,s=q.client.snapshot,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect,v=s.view,m=s.terrain.cell_m;
   if(!s.input_allowed||s.hud.selected.length!==1||s.hud.selected[0]!==id||g.nativeFallback||!g.displayedSnapshot?.hud.selected.includes(id))throw Error("Actual selected world reframe unavailable");
   const d=Math.max(26,r.width*.045),cx=r.left+r.width*.50,cy=r.top+r.height*.44,point=q.project(v,[wanted[0]*m,0,wanted[1]*m]),screen=[r.left+(point[0]-vx)*r.width/vw,r.top+(point[1]-vy)*r.height/vh];
   // Pan the world toward current visible center; wider pinch on first try,
   // then limited zoom-out+shift based on actual candidate projection.
   const sx=Math.max(-r.width*.19,Math.min(r.width*.19,cx-screen[0])),sy=Math.max(-r.height*.13,Math.min(r.height*.13,cy-screen[1]));
   const dx=Math.abs(sx)<4?(attempt%2?18:-18):sx,dy=Math.abs(sy)<4?8:sy,scale=attempt===0?.64:.80;
   const pts=[[cx-d,cy],[cx+d,cy],[cx-d*(1+scale)/2+dx/2,cy+dy/2],[cx+d*(1+scale)/2+dx/2,cy+dy/2],[cx-d*scale+dx,cy+dy],[cx+d*scale+dx,cy+dy]];
   if(pts.some(p=>document.elementFromPoint(...p)!==g.canvas))throw Error("Actual bounded two-finger reframe path occluded");
   return {points:pts,wanted,actualWantedScreen:screen,oldFocus:v.focus,oldSize:v.orthographic_size,basis:v.basis,session:s.session,selected:s.hud.selected,requestCount:q.requests.length,replyCount:q.replies.length};},{id:target.id,attempt:searchAttempt,wanted:probe.worldCandidates[0].cell});
  const cdp2=await context.newCDPSession(page),pts=i=>reframe.points.slice(i,i+2).map((p,j)=>({x:p[0],y:p[1],id:j+1,radiusX:2,radiusY:2,force:1}));
  await cdp2.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:pts(0)});await page.waitForTimeout(180);
  await cdp2.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:pts(2)});await page.waitForTimeout(180);
  await cdp2.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:pts(4)});await page.waitForTimeout(180);
  await cdp2.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});await cdp2.detach();
  await page.waitForFunction(o=>{const q=window.__R185,s=q.client.snapshot,g=q.game,rows=q.requests.slice(o.requestCount),rs=q.replies.slice(o.replyCount);return s.session===o.session&&s.hud.selected.length===1&&s.hud.selected[0]===o.selected[0]&&s.view.orthographic_size>o.oldSize+.01&&Math.hypot(...s.view.focus.map((n,i)=>n-o.oldFocus[i]))>.05&&JSON.stringify(s.view.basis)===JSON.stringify(o.basis)&&rows.some(r=>r.type==="pinch-pan"&&rs.some(p=>p.request_id===r.request_id&&p.accepted))&&!rows.some(r=>r.type==="box"||r.type==="tap")&&g.displayedSnapshot?.session===s.session&&JSON.stringify(g.displayedSnapshot.view)===JSON.stringify(s.view)&&!g.nativeFallback;},reframe,{timeout:45000});
  const proof=await page.evaluate(o=>{const q=window.__R185,s=q.client.snapshot,g=q.game;return {view:s.view,shownView:g.displayedSnapshot.view,selected:s.hud.selected,session:s.session,requests:q.requests.slice(o.requestCount),replies:q.replies.slice(o.replyCount)};},reframe);
  receipt.actual_move_search_attempts.at(-1).reframe={target:reframe,actualRawAccepted:proof};save();
 }
 ck(!!move,"actual bounded search found legal current clear dry destination under all prior structure, stock, actor, UI and projection guards");

 receipt.actual_move_target=move;save();
 await page.touchscreen.tap(...move.p);
 // Actual native movement acceptance must be observed before waiting for its
 // final destination. A slow hosted software renderer is not an input fault.
 await page.waitForFunction(m=>{const q=window.__R185;return q.requests.slice(m.requestCount).some(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-m.logical[i]))<2&&q.replies.slice(m.replyCount).some(p=>p.request_id===r.request_id&&p.session===m.session));},move,{timeout:30000,polling:100});
 receipt.actual_move_acceptance=await page.evaluate(m=>{const q=window.__R185,r=q.requests.slice(m.requestCount).find(r=>r.type==="tap"&&Math.hypot(...r.at.map((v,i)=>v-m.logical[i]))<2),p=q.replies.slice(m.replyCount).find(p=>p.request_id===r?.request_id&&p.session===m.session),e=q.inputTrace.slice(m.eventCount).find(e=>e.event==="pointerup"&&e.trusted&&e.pointerType==="touch"&&e.canvasHit&&Math.hypot(...e.at.map((v,i)=>v-m.logical[i]))<2),a=p?.snapshot?.actors?.find(a=>a.id===m.id);return {request:r,reply:p&&{request_id:p.request_id,accepted:p.accepted,reason:p.reason,session:p.session,selected:p.snapshot.hud.selected,status:p.snapshot.hud.status,tick:p.snapshot.tick,sequence:p.snapshot.sequence,actor:a},event:e};},move);save();
 const ma=receipt.actual_move_acceptance;ck(ma.request?.request_id===ma.reply?.request_id&&ma.reply?.accepted&&ma.reply.reason==="routed_native_input"&&ma.reply.selected.includes(move.id)&&ma.reply.status==="已落移動指令。"&&ma.reply.actor?.mode==="move"&&ma.event?.trusted&&ma.event.pointerType==="touch"&&ma.event.canvasHit,"actual trusted direct move routed and native actor acknowledged ordinary move");
 // Host may run far below real-time. Bound the wall time and also require
 // actual observable progress; no arbitrary pass from status, screenshot,
 // an unfinished movement, or a changed/coerced game simulation.
 const started=Date.now(),deadline=started+180000;
 receipt.actual_move_progress=[];let closest=Infinity,lastProgress=started,lastTick=ma.reply.tick,arrived=false;
 while(Date.now()<deadline){
  const remaining=deadline-Date.now();let timer;
  const q0=await Promise.race([page.evaluate(m=>{const q=window.__R185,s=q.client.snapshot,g=q.game,shown=g.displayedSnapshot,a=s.actors.find(a=>a.id===m.id),z=g.evidence?.actors.find(a=>a.id===m.id),b=shown?.actors?.find(a=>a.id===m.id);return {session:s.session,active:s.active,tick:s.tick,sequence:s.sequence,selected:s.hud.selected,status:s.hud.status,actor:a&&{id:a.id,cell:a.cell,world:a.world,mode:a.mode},shown:shown&&{session:shown.session,sequence:shown.sequence,selected:shown.hud.selected,cell:b?.cell,world:b?.world,mode:b?.mode},render:g.evidence&&{sequence:g.evidence.sequence,position:z?.position,status:g.evidence.status,missing:g.evidence.missing,backend:g.evidence.actual_backend,nativeFallback:g.nativeFallback}};},move),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error("Actual current move evaluation exceeded hard 180s deadline")),remaining))]).finally(()=>clearTimeout(timer));
  q0.atMs=Date.now();const a=q0.actor;receipt.actual_move_progress.push(q0);save();
  if(!q0.active||q0.session!==move.session||!a||!q0.selected.includes(move.id)||q0.render?.nativeFallback||q0.render?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||q0.render?.missing?.length)throw Error("Actual selected mover/current rendered authority changed");
  const dist=Math.hypot(...a.cell.map((n,i)=>n-move.cell[i]));
  if(dist<closest-.01){closest=dist;lastProgress=q0.atMs;lastTick=q0.tick;}
  const actualArrival=dist===0&&Math.hypot(...a.world.map((n,i)=>n-move.oldWorld[i]))>.4;
  const shownArrival=q0.shown?.session===move.session&&q0.shown.selected.includes(move.id)&&q0.shown.cell?.join(",")===move.cell.join(",")&&q0.render?.sequence===q0.shown.sequence&&q0.render.position?.every((n,i)=>Math.abs(n-a.world[i])<.08);
  if(actualArrival&&shownArrival){arrived=true;break;}
  if(!actualArrival&&a.mode!=="move")throw Error("Actual mover stopped before intended destination");
  if(!actualArrival&&(q0.atMs-lastProgress>75000||q0.tick-lastTick>50))throw Error("Actual mover ceased measured progress; no indefinite wait");
  await new Promise(r=>setTimeout(r,Math.min(1000,Math.max(0,deadline-Date.now()))));
 }
 ck(arrived,"actual exact requested destination reached in native model and aligned displayed Three actor; bounded progress-only wait");
 const moved=await state();receipt.snapshots.push({label:"actual-three-direct-moved",move,sample:moved});save();ck(true,"actual touch destination physically moves native model and actual Three role transform");
 await capture("04-actual-three-direct-moved","actual directly moved role and game field");receipt.actual_opening_and_direct_move_verified=true;save();
 const pinchStart=await page.evaluate(()=>{const q=window.__R185,g=q.game,r=g.canvas.getBoundingClientRect(),s=q.client.snapshot;const x=r.left+r.width*.50,y=r.top+r.height*.44,d=Math.max(22,r.width*.038);const points=[[x-d,y],[x+d,y],[x-d*1.15+5,y+5],[x+d*1.15+5,y+5],[x-d*1.5+12,y+10],[x+d*1.5+12,y+10]];if(points.some(p=>document.elementFromPoint(...p)!==g.canvas))throw Error("Actual central two-finger canvas hit unavailable");return {points,oldFocus:s.view.focus,oldSize:s.view.orthographic_size,basis:s.view.basis,requestCount:q.requests.length};});
 const cdp=await context.newCDPSession(page);const points=(i)=>pinchStart.points.slice(i,i+2).map((p,j)=>({x:p[0],y:p[1],id:j+1,radiusX:2,radiusY:2,force:1}));
 await cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:points(0)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(2)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchMove",touchPoints:points(4)});await page.waitForTimeout(180);
 await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});await cdp.detach();
 await page.waitForFunction(async o=>{const {physicalCameraBasisInvariant}=await import("/__new/physical-camera-basis.mjs");const q=window.__R185,s=q.client.snapshot,g=q.game,rows=q.requests.slice(o.requestCount);return s.view.orthographic_size<o.oldSize-.01&&Math.hypot(...s.view.focus.map((n,i)=>n-o.oldFocus[i]))>.05&&physicalCameraBasisInvariant(o.basis,s.view.basis).pass===true&&rows.some(r=>r.type==="pinch-pan"&&q.replies.some(p=>p.request_id===r.request_id&&p.accepted))&&!rows.some(r=>r.type==="box"||r.type==="tap")&&g.displayedSnapshot?.session===s.session&&g.displayedSnapshot?.sequence===s.sequence&&JSON.stringify(g.displayedSnapshot?.view)===JSON.stringify(s.view)&&!g.nativeFallback;},pinchStart,{timeout:30000});
 const cameraState=await state();const physicalBasisProof=await page.evaluate(async prior=>{const {physicalCameraBasisInvariant}=await import("/__new/physical-camera-basis.mjs");const q=window.__R185,s=q.client.snapshot,g=q.game;return {physical:physicalCameraBasisInvariant(prior,s.view.basis),native:s.view,displayed:g.displayedSnapshot?.view,nativeSequence:s.sequence,displayedSequence:g.displayedSnapshot?.sequence};},pinchStart.basis);ck(physicalBasisProof.physical.pass&&physicalBasisProof.nativeSequence===physicalBasisProof.displayedSequence&&JSON.stringify(physicalBasisProof.native)===JSON.stringify(physicalBasisProof.displayed),"actual independently current authored45 basis and exact native/displayed final camera");receipt.snapshots.push({label:"actual-three-pinch-pan-zoom",pinchStart,sample:cameraState,physicalBasisProof});save();ck(cameraState.render.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!cameraState.ui.hold&&cameraState.ui.visible,"actual two-finger pan/zoom keeps real scene and UI available");
 ck(await page.evaluate(()=>{const h=window.__R185.game.host;return [...h.querySelectorAll("button")].filter(b=>b.getBoundingClientRect().width>0&&b.getBoundingClientRect().height>0).every(b=>{const r=b.getBoundingClientRect();return r.width>=43.9&&r.height>=43.9;});}),"after actual pan/zoom visible controls retain 44 CSS pixels");
 await capture("05-actual-three-camera-pan-zoom","actual two-finger pan/zoom new field");receipt.actual_camera_pan_zoom_verified=true;save();

 // Optional arm/cancel only, before one-finger group selection while actual
 // R192 worker remains selected. No ground placement or paid building claim.
 if(process.env.VC_R196_ARM_CANCEL==="1"){
  const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
  try{await require("./raw-paid-arm-cancel.cjs").armCancel({page,hostName:"__R185",proof:rawProof,out,receipt,save});}finally{await rawProof.dispose();}
 }
 if(viewport==="844x390"){
 // Select naturally stable idle own units, not moving gatherers. Never
 // change their simulator mode, position, orders, time scale, or economy.
 const stablePlan=await page.waitForFunction(()=>{const q=window.__R185,s=q.client.snapshot,g=q.game,d=g.displayedSnapshot,v=s.view,r=g.canvas.getBoundingClientRect(),[vx,vy,vw,vh]=v.logical_rect;
  if(!s.active||!s.input_allowed||s.hud.lifecycle_state!=="battle"||s.hud.pending||g.nativeFallback||d?.session!==s.session||d.sequence!==s.sequence||JSON.stringify(d.view)!==JSON.stringify(v))return false;
  const rows=s.actors.filter(a=>a.seat===s.seat&&a.mode==="idle"&&g.evidence.actors.some(z=>z.id===a.id)).map(a=>({id:a.id,kind:a.kind,world:a.world,mode:a.mode,position:q.project(v,[a.world[0],a.world[1]+.45,a.world[2]])}));
  const h=q.boxNaturalIdleHistory??=[];if(!h.length||h.at(-1).sequence!==s.sequence){h.push({session:s.session,tick:s.tick,sequence:s.sequence,view:v,rows});if(h.length>64)h.shift();}
  const dist=(a,b)=>Math.hypot(...a.map((n,i)=>n-b[i])),stable=rows.map(a=>{const samples=[];for(let i=h.length-1;i>=0;i--){const frame=h[i],z=frame.rows.find(x=>x.id===a.id);if(frame.session!==s.session||JSON.stringify(frame.view)!==JSON.stringify(v)||!z||z.mode!=="idle"||dist(z.world,a.world)>.025)break;samples.push({tick:frame.tick,sequence:frame.sequence,world:z.world,mode:z.mode});}return {...a,samples,heldTicks:samples.length?s.tick-samples.at(-1).tick:0};}).filter(a=>a.heldTicks>=8&&new Set(a.samples.map(z=>z.tick)).size>=3);
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  for(let i=0;i<stable.length;i++)for(let j=i+1;j<stable.length;j++){const u=stable[i],z=stable[j],a=[Math.min(u.position[0],z.position[0])-12,Math.min(u.position[1],z.position[1])-12],b=[Math.max(u.position[0],z.position[0])+12,Math.max(u.position[1],z.position[1])+12],steps=[a,[a[0]+(b[0]-a[0])/3,a[1]+(b[1]-a[1])/3],[a[0]+2*(b[0]-a[0])/3,a[1]+2*(b[1]-a[1])/3],b];if(steps.every(p=>!blocked(p)&&document.elementFromPoint(r.left+(p[0]-vx)*r.width/vw,r.top+(p[1]-vy)*r.height/vh)===g.canvas))return {ids:[u.id,z.id],actors:[u,z],session:s.session,tick:s.tick,sequence:s.sequence,view:v,steps};}
  return false;
 },{},{timeout:45000,polling:250}).then(h=>h.jsonValue());
 receipt.actual_natural_idle_box_group=stablePlan;save();const pair=stablePlan.ids;
 const rawProof=require("./live-raw-input-proof.cjs").makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
 try{const box=await rawProof.boxSelect(pair,stablePlan);ck(pair.every(id=>box.after.snapshot.hud.selected.includes(id)),"actual raw single-finger range selection includes both naturally idle current own units");receipt.actual_box_selection_verified=true;save();await capture("06-actual-three-box-selected","actual new renderer native rectangle group selection");}finally{await rawProof.dispose();}
}
 // Optional independent paid-save fixture only after admitted opening/raw input.
 if(process.env.VC_R196_LIFECYCLE==="1"){
  const {makeLiveRawProof}=require("./live-raw-input-proof.cjs"),{runActualSaveCycle}=require("./live-save-cycle.cjs"),{inspectVersion}=require("./crossroads-slot-inspect.cjs");
  const proof=makeLiveRawProof({page,context,hostName:"__R185",backend,out,receipt,save});
  try{await runActualSaveCycle({page,hostName:"__R185",proof,n:4,version:3,inspectVersion,out,receipt,save});}finally{await proof.dispose();}
 }
 receipt.requests=await page.evaluate(()=>window.__R185.requests);receipt.replies=await page.evaluate(()=>window.__R185.replies.map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason})));
 const after=await page.evaluate(()=>({local:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),errors:window.__R185.errors,secure:isSecureContext}));if(process.env.VC_R196_LIFECYCLE!=="1"&&process.env.VC_R196_ARM_CANCEL!=="1")assert.deepEqual(after.local,prior);else assert(receipt.actualSaveCycle?.confirmed&&receipt.actualSaveCycle?.cancelNoWrite&&receipt.actualSaveCycle?.unsavedResumeNoRewrite);ck(after.secure&&!after.errors.length&&!receipt.errors.length,"actual disposable storage unchanged except explicit actual typed Save lifecycle; secure and no page/bridge errors");
 ck(receipt.served.some(r=>r.name==="index.pck"&&r.sha256===pin.pack.sha256)&&receipt.served.some(r=>r.name==="__three/build/three.webgpu.js")&&catalog.roles.every(r=>receipt.served.some(s=>s.name==="__assets/"+r.file&&s.sha256===r.sha256))&&["tevy/castle-keep-lod1.glb","tevy/timber-frame-house-lod1.glb","tevy/bakers-awning-stall-lod1.glb","tevy-decoders/basis_transcoder.js","tevy-decoders/basis_transcoder.wasm","terrain-pbr/meadow_photo.jpg","terrain-pbr/track_photo.jpg","terrain-pbr/court_diff.png","terrain-pbr/court_normal.png","terrain-pbr/court_arm.png","terrain-pbr/stone-keep-compound_grass_normal.jpg","terrain-pbr/stone-keep-compound_earth_normal.jpg","woodland/scots-pine-lod2.glb","woodland/norway-spruce-lod2.glb","woodland/european-beech-lod2.glb"].every(f=>receipt.served.some(s=>s.name==="__assets/"+f&&s.sha256===asset.files[f].sha256)),"actual official PCK, Three modules, exact real roles/Tevy PBR source bytes served");

 receipt.actual_gpu_final_device=await page.evaluate(()=>window.__R185.game.firstFrameEvidence());
 receipt.actual_same_tab_native_webgl2_final=await page.evaluate(()=>{const c=document.querySelector("canvas#canvas"),gl=c?.getContext("webgl2");return {available:!!gl,lost:gl?.isContextLost()??true};});save();
 ck(receipt.actual_gpu_final_device.actual_backend==="webgpu"&&receipt.actual_gpu_final_device.actual_gpu_queue_completed&&!receipt.actual_gpu_final_device.device_lost&&!receipt.actual_gpu_final_device.uncaptured_errors.length&&receipt.actual_same_tab_native_webgl2_final.available&&!receipt.actual_same_tab_native_webgl2_final.lost,"actual final real GPU queue and original native WebGL2 still healthy");
 receipt.actual_viewport_native_final=await page.evaluate(()=>{const q=window.__R185,h=window.ValleyCrownRenderBridge;return {session:q.client.snapshot.session,hostSession:h.native_draw_session,hostState:h.native_draw_state,heartbeat:h.native_draw_heartbeat,oldDraw:q.client.snapshot.native_draw_budget??null};});
 ck(receipt.actual_before_camera_no_errors_before_three===true&&receipt.actual_viewport_native_final.hostState==="presented"&&receipt.actual_viewport_native_final.session===receipt.actual_viewport_native_final.hostSession&&receipt.actual_viewport_native_final.oldDraw===null&&!(receipt.actualViewport3DProbe??[]).some(x=>x.event.stage==="restore"),"actual viewport-only lease held through real current raw movement/camera/group, zero shader errors");
 // Explicit presentation fallback signal only, not a simulated gameplay action.
 receipt.actualDiagnosticStage="actual_explicit_viewport_restore";save();await page.evaluate(()=>{const q=window.__R185;q.stopViewportLease=true;q.drawLease.native();});
 for(let i=0;i<80&&!(receipt.actualViewport3DProbe??[]).some(x=>x.event.stage==="restore");i++)await new Promise(r=>setTimeout(r,100));
 const restores=(receipt.actualViewport3DProbe??[]).filter(x=>x.event.stage==="restore");
 ck(restores.length===1&&restores[0].event.reason==="native_fallback_or_invalid_lease"&&restores[0].event.actual_disable_3d===false&&restores[0].event.saved_disable_3d===false&&exactNativeModelIdentity(restores[0])===exactNativeModelIdentity(pre[0]),"actual explicit native fallback restores exact viewport flag, not a claim whole native UI restored");
 receipt.actual_viewport_restore=restores[0];save();
 // Keep observed fallback-shader errors too; never hide or relabel them.
 await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 ck(!receipt.errors.length&&await page.evaluate(()=>!window.__R185.errors.length),"actual complete viewport probe including observed native fallback has no console/bridge errors");receipt.complete=true;receipt.actual_opening_and_direct_move_verified=true;save();
}catch(e){receipt.errors.push(String(e));receipt.complete=false;try{const p=context?.pages()[0];if(p&&!p.isClosed()){try{receipt.actual_terminal_input_trace=await p.evaluate(()=>{const q=window.__R185;if(!q)return null;const s=q.client?.snapshot;return {events:q.inputTrace??[],requests:q.requests??[],replies:(q.replies??[]).map(p=>({request_id:p.request_id,session:p.session,accepted:p.accepted,reason:p.reason,selected:p.snapshot?.hud?.selected,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence})),errors:q.errors??[],current:s?{session:s.session,sequence:s.sequence,tick:s.tick,selected:s.hud?.selected,status:s.hud?.status,input_allowed:s.input_allowed,actors:s.actors}:null};});save();}catch(traceError){receipt.actual_terminal_trace_error=String(traceError);save();}const b=await p.screenshot({scale:"css",timeout:30000});const f="actual-terminal-failure.png";fs.writeFileSync(path.join(out,f),b,{flag:"wx"});receipt.screenshots.push({file:f,sha256:H(b),bytes:b.length,kind:"actual terminal failure, not qualification",unmodified:true});}}catch(e2){receipt.errors.push("failure screenshot: "+String(e2));}save();console.error(e);process.exitCode=1;}finally{if(context)await context.close();await new Promise(r=>server.close(r));}})();
