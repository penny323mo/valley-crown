"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto"),http=require("http"),assert=require("node:assert/strict"),{chromium}=require("playwright");
const [root0,manifestPath,gatePath,chrome,out,countArg,size]=process.argv.slice(2),root=path.resolve(root0),count=+countArg,[W,H]=size.split("x").map(Number);
const sha=b=>crypto.createHash("sha256").update(b).digest("hex"),read=p=>fs.readFileSync(p),M=JSON.parse(read(manifestPath)),gate=JSON.parse(read(gatePath));
assert.equal(process.platform,"win32");assert([2,6].includes(count)&&size==="844x390");assert.equal(sha(read(manifestPath)),"b0804d858b5e6b8504937851ec33d467b0b07e15c4a9e7b93b83269afc88a447");assert(M.public===false&&M.publish===false&&M.file_count===844&&M.actual_browser_tally_pending===true);
assert(require("playwright/package.json").version==="1.58.0");
assert(gate.actual_same_tab_backend_admission&&gate.actual_three_webgpu_compositor_pass&&gate.actual_dual_compositor_pass&&gate.stock_signed_chrome&&gate.headless===true&&!gate.public&&!gate.physical_hardware_claim);
assert.equal(gate.chrome_sha256,sha(read(chrome)));assert.equal(gate.chrome_version,process.env.VC_ACTUAL_CHROME_VERSION);assert(gate.actual_arm==="win-headless-d3d11-warp-d3d12"&&!gate.mesa_icd_requested&&Array.isArray(gate.args));
assert.equal(sha(read(path.join(root,"index.pck"))),"35b171843fdbb5cf117702e9bc93ffd74fe3f53349ed105594b0391ed646a422");
for(const [n,p] of Object.entries(M.files)){const b=read(path.join(root,n));assert(b.length===p.bytes&&sha(b)===p.sha256,n)}
assert(read(path.join(root,"index.html")).includes('const GODOT_CONFIG = {"args":[]'));
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});const rec={schema:"vc-count2-6-verified-decoder-pool-844-opening-actual/1",private:true,public:false,publish:false,actualNoInjectedProductHost:true,actualNoArgs:true,fullRelease:false,paid:false,cold:false,physicalIphone:false,count,viewport:[W,H],complete:false,checks:[],screens:[],errors:[],served:[],titleActions:[],markers:[],stale:[]};
const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(rec,null,2)+"\n");
function check(v,name){rec.checks.push({ok:!!v,name});save();assert(v,name)}
const mime={html:"text/html; charset=utf-8",js:"text/javascript; charset=utf-8",mjs:"text/javascript; charset=utf-8",css:"text/css; charset=utf-8",wasm:"application/wasm",pck:"application/octet-stream",png:"image/png",jpg:"image/jpeg",json:"application/json",glb:"model/gltf-binary"};
const server=http.createServer((req,res)=>{try{const u=new URL(req.url,"http://127.0.0.1"),name=decodeURIComponent(u.pathname.slice(1));if(!name||!Object.hasOwn(M.files,name)||name.includes("\\")||name.split("/").includes("..")||u.search||req.method!=="GET")throw Error("Unadmitted "+req.url);const b=read(path.join(root,name)),p=M.files[name];assert(b.length===p.bytes&&sha(b)===p.sha256);rec.served.push({name,sha256:p.sha256,bytes:p.bytes});res.writeHead(200,{"Content-Type":mime[path.extname(name).slice(1)]??"application/octet-stream","Content-Length":b.length,"Cache-Control":"no-store","Cross-Origin-Opener-Policy":"same-origin","Cross-Origin-Embedder-Policy":"require-corp","Cross-Origin-Resource-Policy":"same-origin"});res.end(b)}catch(e){rec.errors.push(String(e));save();res.writeHead(404);res.end()}});
let context,page,cdp,closing=false;const profile=path.join(out,"isolated-profile");
(async()=>{try{
 await new Promise(r=>server.listen(0,"127.0.0.1",r));const origin="http://127.0.0.1:"+server.address().port,env={...process.env};delete env.VK_DRIVER_FILES;delete env.VK_ICD_FILENAMES;
 async function openPersistent(){
 context=await chromium.launchPersistentContext(profile,{executablePath:chrome,channel:"chrome",chromiumSandbox:true,args:gate.args,headless:gate.headless,viewport:{width:W,height:H},deviceScaleFactor:3,isMobile:true,hasTouch:true,serviceWorkers:"block",env});page=context.pages()[0]??await context.newPage();
 cdp=await context.newCDPSession(page);const ver=await cdp.send("Browser.getVersion");check(["Chrome/"+gate.chrome_version,"HeadlessChrome/"+gate.chrome_version].includes(ver.product),"actual signed Chrome identity");
 page.on("pageerror",e=>{rec.errors.push(String(e));save()});
 page.on("request",r=>{if(r.url().startsWith(origin+"/assets/tevy-decoders/")){rec.actualDecoderBrowserRequests??=[];rec.actualDecoderBrowserRequests.push({file:r.url().slice(origin.length+1),method:r.method(),resourceType:r.resourceType()});save()}if(!r.url().startsWith(origin+"/")&&!/^(blob|data):/.test(r.url())){rec.errors.push("external "+r.url());save()}});
 page.on("requestfailed",r=>{if(!closing){rec.errors.push("request "+r.url()+" "+r.failure()?.errorText);save()}});
 page.on("console",m=>{const x=m.text();if(x.startsWith("VC_VIEWPORT_3D_PROBE ")||x.startsWith("VC_SAFE_VIEWPORT_RECOVERY ")||x.startsWith("VC_NATIVE_PRE_CAMERA_")){rec.markers.push(x);save()}if(m.type()==="error"){rec.errors.push(x);save()}});

 }
 await openPersistent();
 await page.goto(origin+"/index.html",{waitUntil:"domcontentloaded",timeout:120000});
 const store=()=>page.evaluate(async()=>({ls:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),ss:Object.fromEntries(Object.keys(sessionStorage).sort().map(k=>[k,sessionStorage.getItem(k)])),db:typeof indexedDB.databases==="function"?(await indexedDB.databases()).map(x=>({name:x.name,version:x.version})).sort((a,b)=>String(a.name).localeCompare(String(b.name))):null}));
 await page.waitForFunction(()=>window.ValleyCrownEntryTitleStatus?.read()?.visible===true,null,{timeout:120000});
 const before=await store();check(Object.keys(before.ls).length===0&&Object.keys(before.ss).length===0,"fresh isolated origin");
 const raw=async()=>Buffer.from((await cdp.send("Page.captureScreenshot",{format:"png",fromSurface:true,captureBeyondViewport:false})).data,"base64");
 function shot(name,b){fs.writeFileSync(path.join(out,name+".png"),b,{flag:"wx"});rec.screens.push({file:name+".png",sha256:sha(b),bytes:b.length,unmodified:true});save()}
 async function title(domain,action,count=null,lineage=null){
  let plan=null;for(let attempt=1;attempt<=4;attempt++){
   const observe=()=>page.waitForFunction(({domain,action,count,lineage})=>{const q=(domain==="entry"?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus)?.read(),s=q?.snapshot;if(!q?.visible||q.pending||!s?.active)return false;const rows=s.rows.filter(r=>r.enabled&&r.action===action&&(count===null||r.count===count)&&(lineage===null||r.lineage===lineage));if(rows.length!==1)return false;const row=rows[0],attr=domain==="entry"?"data-actual-entry-token":"data-actual-title-token",bs=[...document.querySelectorAll("button["+attr+"]")].filter(b=>!b.disabled&&b.getAttribute(attr)===row.token&&b.getClientRects().length);if(bs.length!==1)return false;const b=bs[0],r=b.getBoundingClientRect(),p=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...p);if(r.width<43.9||r.height<43.9||(!b.contains(hit)&&b!==hit))return false;return {domain,action,count,lineage,token:row.token,label:row.label,lease:s.lease,state:s.state,generation:s.generation,sequence:s.sequence,nativeRow:row,viewport:s.viewport??null,rect:[r.x,r.y,r.width,r.height],p,requestCount:q.requests.length,anchor:Date.now()}},{domain,action,count,lineage},{timeout:120000,polling:100}).then(h=>h.jsonValue());
   const p=await observe(),captureStarted=Date.now(),img=await raw(),captureFinished=Date.now(),fresh=await observe(),age=Date.now()-fresh.anchor;
   // Native entry/title packet sequence is a ~100ms heartbeat, even when
   // exact row/generation/lease is unchanged. Native dispatch requires the
   // same generation, current visible enabled token, no future sequence.
   // Compare all semantic authority, allow monotonic heartbeat only and
   // use the latest fresh sequence from the genuine post-capture witness.
   const keys=["domain","action","count","lineage","token","label","lease","state","generation","nativeRow","viewport","rect","p","requestCount"];
   const diff=(x,y)=>keys.filter(k=>JSON.stringify(x[k])!==JSON.stringify(y[k]));
   const monotonic=Number.isSafeInteger(p.sequence)&&Number.isSafeInteger(fresh.sequence)&&fresh.sequence>=p.sequence;
   const same=(x,y)=>diff(x,y).length===0&&monotonic;
   if(same(p,fresh)&&age>=0&&age<=10000){plan={...fresh,age,captureMs:captureFinished-captureStarted,priorWitness:p,actualOnePhysical:true,actualHeartbeatAdvanced:fresh.sequence-p.sequence,currentSemanticDiff:diff(p,fresh)};await page.touchscreen.tap(...fresh.p);shot((rec.actualPhysicalContextClosed?"cold-":"")+"title-"+action,img);break}
   rec.stale.push({stage:"title",action,count,attempt,age,actualNoPhysical:true,captureMs:captureFinished-captureStarted,sameExactRow:same(p,fresh),semanticDiff:diff(p,fresh),monotonic,sequenceBefore:p.sequence,sequenceAfter:fresh.sequence,preWitness:p,postWitness:fresh});save();
  }assert(plan,"actual fresh native title witness; no repeated touch");
  const actual=await page.waitForFunction(t=>{const q=(t.domain==="entry"?window.ValleyCrownEntryTitleStatus:window.ValleyCrownTitleStatus)?.read(),r=q?.requests.slice(t.requestCount).find(r=>r.token===t.token&&r.generation===t.generation),p=q?.replies.find(x=>x.request_id===r?.request_id&&x.accepted&&x.token===t.token);return r&&p?{request:r,reply:p}:false},plan,{timeout:45000,polling:100}).then(h=>h.jsonValue());
  rec.titleActions.push({plan,actual});check(actual.reply.accepted,"actual native title "+action);
 }
 await title("entry","open_maps");await title("entry","open_civic");await title("entry","open_crossroads");await title("title","new",count);await title("title","new_variant",count,3);
 const state=()=>page.evaluate(()=>window.ValleyCrownRenderStatus.read());
 const ready=()=>page.waitForFunction(()=>{const q=window.ValleyCrownRenderStatus?.read(),s=q?.native,d=q?.displayed,e=q?.evidence;return q?.started&&!q.loading&&!q.fatal&&!q.actualNativeFallback&&s?.active&&s.input_allowed&&s.hud.lifecycle_state==="battle"&&d?.session===s.session&&d.sequence===s.sequence&&e?.sequence===s.sequence&&e.actual_backend==="webgpu"&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e.missing.length===0},null,{timeout:300000,polling:100});
 await ready();let q=await state(),s=q.native,e=q.evidence,ev=q.events;const pa=ev.find(z=>z.kind==="actual-owned-pause"),fr=ev.find(z=>z.kind==="actual-matched-visible-frame"),re=ev.find(z=>z.kind==="actual-owned-resume"),intent=ev.find(z=>z.kind==="actual-coherent-native-opening-lifecycle");
 check(intent?.actual_title_intent?.kind==="new"&&intent.actual_title_intent.count===count&&intent.actual_title_intent.accepted&&intent.actual_title_intent.consumed&&intent.actual_title_intent.token===rec.titleActions.at(-1).actual.request.token&&pa&&fr?.actual_gpu_queue_completed&&re&&pa.session===fr.session&&fr.session===re.session&&pa.tick===fr.tick&&re.tick>=fr.tick,"actual owned Pause, exact GPU frame, owned Resume");
 check(s.lineage===3&&s.seat===0&&s.terrain.hex===(count===6)&&s.terrain.radius===(count===6?168:98)&&s.terrain.width===(count===6?337:197)&&s.native_viewport_recovery.profile==="r274-viewport-safe-count-two-six-v1"&&s.native_viewport_recovery.actual_viewport_disable_3d===true&&!s.native_viewport_recovery.hold&&!Object.hasOwn(s,"ash_settlement_authority")&&!Object.hasOwn(s,"own_logistics_current"),"actual typed count native authority, no 4-only leakage");
 check(e.explicitMapCount===count&&e.actualCandidateMatureCountCanopy===true&&e.actualNewOrganicRoadCountArt===true&&e.actualCandidateMatureCountCanopyFallback===false&&e.terrain.unknownRendered===false&&e.actual_backend==="webgpu","actual integrated mature canopy, connected roads and current fog");
 const countCSS=await page.evaluate(()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio,styles:[...document.querySelectorAll('link[rel="stylesheet"]')].filter(x=>/\/(map-large|count-console-v2)\.css$/.test(x.href)&&x.sheet).length}));check(countCSS.width===W&&countCSS.height===H&&countCSS.dpr===3&&countCSS.styles===2,"actual real mobile CSS and framebuffer viewport");
 rec.opening={session:s.session,tick:s.tick,view:s.view,nativeViewport:s.native_viewport_recovery,actualArt:e,owned:{pa,fr,re,intent}};shot("actual-count-static-live-opening",await raw());

 check((count===6?e.actualPrivateHex6PaidBarracksV3:e.actualPrivateSquare2PaidBarracksV3)===true,"actual typed count stage renderer admitted");
 const expected=["basis_transcoder.js","basis_transcoder.wasm","meshopt_decoder.module.js"].map(x=>"assets/tevy-decoders/"+x),counts=Object.fromEntries(expected.map(x=>[x,rec.served.filter(y=>y.name===x).length])),browserCounts=Object.fromEntries(expected.map(x=>[x,(rec.actualDecoderBrowserRequests??[]).filter(y=>y.file===x).length]));
 rec.actualDecoderTransport={priorSignedExactCountRequests:[5,5,3],actualServerCounts:counts,actualPageBrowserCounts:browserCounts,exactBytes:rec.served.filter(x=>expected.includes(x.name)).reduce((n,x)=>n+x.bytes,0),actualPageNoStoreHttp:true,actualBackend:e.actual_backend,actualNoAssetSubstitution:true,actualDevicePerformanceUnverified:true};save();
 check(expected.every(x=>counts[x]===1)&&rec.actualDecoderTransport.exactBytes===613851&&rec.served.filter(x=>x.name.startsWith("assets/tevy-decoders/")).length===3,"actual exact server one HTTP each decoder and no duplicate loads");
 check(expected.every(x=>browserCounts[x]===1)&&(rec.actualDecoderBrowserRequests??[]).length===3&&rec.actualDecoderBrowserRequests.every(x=>x.method==="GET"),"actual browser-request tally exact one each decoder");
 const after=await store();check(JSON.stringify(after)===JSON.stringify(before),"actual storage unchanged; no save action");
 check(rec.errors.length===0&&q.errors.length===0,"actual no browser or product errors");rec.complete=true;save();
 }catch(e){rec.errors.push(String(e));try{if(page&&!page.isClosed()){const b=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"HOLD-terminal-actual.png"),b,{flag:"wx"});rec.screens.push({file:"HOLD-terminal-actual.png",bytes:b.length,sha256:sha(b),unmodified:true})}}catch{}save();console.error(e);process.exitCode=1}finally{closing=true;await context?.close();server.close();save()}})();
