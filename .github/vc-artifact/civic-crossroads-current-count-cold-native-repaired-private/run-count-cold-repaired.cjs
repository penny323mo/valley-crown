"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto"),http=require("http"),assert=require("node:assert/strict"),{chromium}=require("playwright");
const [root0,manifestPath,gatePath,chrome,out,countArg,size,seedPath,priorReceiptPath]=process.argv.slice(2),root=path.resolve(root0),count=+countArg,[W,H]=size.split("x").map(Number);
const sha=b=>crypto.createHash("sha256").update(b).digest("hex"),read=p=>fs.readFileSync(p),M=JSON.parse(read(manifestPath)),gate=JSON.parse(read(gatePath));
assert.equal(process.platform,"win32");assert([2,6].includes(count)&&size==="844x390");assert.equal(sha(read(manifestPath)),"232047d80c898256cf84e12b21d3b3fa770e237575dcc693e33f2bc3b2ed93e1");assert(M.public===false&&M.publish===false&&M.file_count===844&&M.actual_paid_cold_pending===true);
assert(require("playwright/package.json").version==="1.58.0");
assert(gate.actual_same_tab_backend_admission&&gate.actual_three_webgpu_compositor_pass&&gate.actual_dual_compositor_pass&&gate.stock_signed_chrome&&gate.headless===true&&!gate.public&&!gate.physical_hardware_claim);
assert.equal(gate.chrome_sha256,sha(read(chrome)));assert.equal(gate.chrome_version,process.env.VC_ACTUAL_CHROME_VERSION);assert(gate.actual_arm==="win-headless-d3d11-warp-d3d12"&&!gate.mesa_icd_requested&&Array.isArray(gate.args));
assert.equal(sha(read(path.join(root,"index.pck"))),"92f4d4a2b8c5ef6cd8fb2559630334a53bc88c682166fb94e57e4dde59ef6d2e");
for(const [n,p] of Object.entries(M.files)){const b=read(path.join(root,n));assert(b.length===p.bytes&&sha(b)===p.sha256,n)}
assert(read(path.join(root,"index.html")).includes('const GODOT_CONFIG = {"args":[]'));
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});const rec={schema:"vc-count-native-repaired-cold2-new6-actual/1",private:true,public:false,publish:false,actualNoInjectedProductHost:true,actualPriorPaidTraceOnly:count===2,actualDisposableQaArchivedStorageSeed:count===2,actualFullWarmColdSameRun:false,actualNoArgs:true,fullRelease:false,paid:false,cold:false,physicalIphone:false,count,viewport:[W,H],complete:false,checks:[],screens:[],errors:[],served:[],titleActions:[],markers:[],stale:[]};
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
 page.on("request",r=>{if(!r.url().startsWith(origin+"/")&&!/^(blob|data):/.test(r.url())){rec.errors.push("external "+r.url());save()}});
 page.on("requestfailed",r=>{if(!closing){rec.errors.push("request "+r.url()+" "+r.failure()?.errorText);save()}});
 page.on("console",m=>{const x=m.text();if(x.startsWith("VC_VIEWPORT_3D_PROBE ")||x.startsWith("VC_SAFE_VIEWPORT_RECOVERY ")||x.startsWith("VC_NATIVE_PRE_CAMERA_")||x.startsWith("VC_NATIVE_COUNT_COLD_POST_MOUNT")){rec.markers.push(x);save()}if(m.type()==="error"){rec.errors.push(x);save()}});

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

 if(count===6){
 await title("entry","open_maps");await title("entry","open_civic");await title("entry","open_crossroads");await title("title","new",count);await title("title","new_variant",count,3);
 const state=()=>page.evaluate(()=>window.ValleyCrownRenderStatus.read());
 const ready=()=>page.waitForFunction(()=>{const q=window.ValleyCrownRenderStatus?.read(),s=q?.native,d=q?.displayed,e=q?.evidence;return q?.started&&!q.loading&&!q.fatal&&!q.actualNativeFallback&&s?.active&&s.input_allowed&&s.hud.lifecycle_state==="battle"&&d?.session===s.session&&d.sequence===s.sequence&&e?.sequence===s.sequence&&e.actual_backend==="webgpu"&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e.missing.length===0},null,{timeout:300000,polling:100});
 await ready();let q=await state(),s=q.native,e=q.evidence,ev=q.events;const pa=ev.find(z=>z.kind==="actual-owned-pause"),fr=ev.find(z=>z.kind==="actual-matched-visible-frame"),re=ev.find(z=>z.kind==="actual-owned-resume"),intent=ev.find(z=>z.kind==="actual-coherent-native-opening-lifecycle");
 check(intent?.actual_title_intent?.kind==="new"&&intent.actual_title_intent.count===count&&intent.actual_title_intent.accepted&&intent.actual_title_intent.consumed&&intent.actual_title_intent.token===rec.titleActions.at(-1).actual.request.token&&pa&&fr?.actual_gpu_queue_completed&&re&&pa.session===fr.session&&fr.session===re.session&&pa.tick===fr.tick&&re.tick>=fr.tick,"actual owned Pause, exact GPU frame, owned Resume");
 check(s.lineage===3&&s.seat===0&&s.terrain.hex===(count===6)&&s.terrain.radius===(count===6?168:98)&&s.terrain.width===(count===6?337:197)&&s.native_viewport_recovery.profile==="r274-viewport-safe-count-two-six-v1"&&s.native_viewport_recovery.actual_viewport_disable_3d===true&&!s.native_viewport_recovery.hold&&!Object.hasOwn(s,"ash_settlement_authority")&&!Object.hasOwn(s,"own_logistics_current"),"actual typed count native authority, no 4-only leakage");
 check(e.explicitMapCount===count&&e.actualCandidateMatureCountCanopy===true&&e.actualNewOrganicRoadCountArt===true&&e.actualCandidateMatureCountCanopyFallback===false&&e.terrain.unknownRendered===false&&e.actual_backend==="webgpu","actual integrated mature canopy, connected roads and current fog");
 const countCSS=await page.evaluate(()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio,styles:[...document.querySelectorAll('link[rel="stylesheet"]')].filter(x=>/\/(map-large|count-console-v2)\.css$/.test(x.href)&&x.sheet).length}));check(countCSS.width===W&&countCSS.height===H&&countCSS.dpr===3&&countCSS.styles===2,"actual real mobile CSS and framebuffer viewport");
 rec.opening={session:s.session,tick:s.tick,view:s.view,nativeViewport:s.native_viewport_recovery,actualArt:e,owned:{pa,fr,re,intent}};shot("actual-count-static-live-opening",await raw());
 check(e.actualPrivateHex6PaidBarracksV3===true,"actual new hex6 stage renderer admitted");check(JSON.stringify(await store())===JSON.stringify(before),"actual New6 no storage mutation");check(rec.errors.length===0&&q.errors.length===0,"actual no browser or product errors");rec.actualNew6Qualified=true;rec.complete=true;save();return;

 }
 // Exact archived prior machine-generated QA save, never any user profile.
 const seed=read(seedPath),prior=JSON.parse(read(priorReceiptPath)),final=prior.actualWarm.final,key=final.key,typed=final.typed;
 assert(sha(seed)==="5d4b593622f6de46ce779a84cabd2f1fe4444278285d818902a17d91a0227695"&&seed.length===19971&&prior.paid===true&&prior.cold===false&&prior.actualPhysicalContextClosed===true&&final.sha256===sha(seed)&&typed.count===2&&typed.ticks===550&&typed.ownSites.length===1&&typed.ownSites[0].done&&key==="valley-crown.three.v1.realm.session.civic-crossroads-timber.v1.2");
 await page.evaluate(({key,value})=>{if(localStorage.length!==0||sessionStorage.length!==0)throw Error("Disposable origin not empty");localStorage.setItem(key,value)}, {key,value:seed.toString("utf8")});
 const seeded=await store();check(sha(seeded.ls[key])===final.sha256&&Object.keys(seeded.ls).length===1,"exact archived QA bytes only seeded in disposable origin");
 await cdp.detach();closing=true;await context.close();context=null;rec.actualPhysicalContextClosed=true;save();closing=false;
 await openPersistent();await page.goto(origin+"/index.html",{waitUntil:"domcontentloaded",timeout:120000});await page.waitForFunction(()=>window.ValleyCrownEntryTitleStatus?.read()?.visible===true,null,{timeout:120000});
 const persisted=await store();check(JSON.stringify(persisted.ls)===JSON.stringify(seeded.ls)&&Object.keys(persisted.ss).length===0,"actual physical cold browser exact archived QA bytes");
 await title("entry","open_maps");await title("entry","open_civic");await title("entry","open_crossroads");await title("title","continue",2);
 const until=Date.now()+300000;let last=null;rec.passiveCold=[];
 while(Date.now()<until){
   const x=await page.evaluate(()=>{const q=window.ValleyCrownRenderStatus?.read(),n=q?.native,d=q?.displayed,e=q?.evidence;return q&&{started:q.started,loading:q.loading,fatal:q.fatal,message:q.message,actualNativeFallback:q.actualNativeFallback,ownedPause:q.ownedPause,events:q.events,errors:q.errors,requests:q.requests,replies:q.replies,native:n&&{active:n.active,session:n.session,tick:n.tick,sequence:n.sequence,lineage:n.lineage,paused:n.paused,input_allowed:n.input_allowed,hud:{bank:n.hud?.bank,lifecycle_state:n.hud?.lifecycle_state,lifecycle_commands:n.hud?.lifecycle_commands},terrain:{width:n.terrain?.width,radius:n.terrain?.radius,hex:n.terrain?.hex},native_viewport_recovery:n.native_viewport_recovery,sites:n.sites?.filter(a=>a.owner===0),actors:n.actors?.filter(a=>a.seat===0).map(a=>({id:a.id,kind:a.kind}))},displayed:d&&{sequence:d.sequence,tick:d.tick,session:d.session},evidence:e&&{sequence:e.sequence,tick:e.tick,session:e.session,actual_backend:e.actual_backend,missing:e.missing,status:e.status}}});
   const signature=JSON.stringify([x?.started,x?.loading,x?.fatal,x?.message,x?.native?.tick,x?.native?.paused,x?.native?.hud?.lifecycle_state,x?.native?.native_viewport_recovery?.hold,x?.events?.map(e=>e.kind),x?.errors,x?.evidence?.missing]);
   if(signature!==last){rec.passiveCold.push({ms:Date.now(),status:x});last=signature;save()}
   if(x?.fatal||x?.started&&!x.loading&&x?.native?.paused&&x?.displayed?.sequence===x?.native?.sequence&&x?.evidence?.sequence===x?.native?.sequence){rec.actualTerminal=x;break}
   await page.waitForTimeout(500);
 }
 const q=rec.actualTerminal??rec.passiveCold.at(-1)?.status;check(!!q,"actual read-only cold status captured");shot("actual-cold-terminal",await raw());
 const st=await store();check(JSON.stringify(st.ls)===JSON.stringify(seeded.ls),"actual archived QA bytes unchanged");
 rec.actualColdRendererQualified=!!(q.started&&!q.loading&&!q.fatal&&!q.actualNativeFallback&&q.native?.active&&q.native.paused&&!q.native.input_allowed&&q.native.tick===typed.ticks&&q.native.terrain.width===197&&q.native.terrain.radius===98&&q.native.lineage===3&&JSON.stringify(q.native.hud.bank)===JSON.stringify(typed.player0Bank)&&q.displayed?.sequence===q.native.sequence&&q.evidence?.sequence===q.native.sequence&&q.evidence.actual_backend==="webgpu"&&!q.evidence.missing.length&&q.native.sites.length===1&&q.native.sites.some(x=>x.id===typed.ownSites[0].index&&x.done)&&typed.ownTroops.every(x=>q.native.actors.some(y=>y.id===x.id&&y.kind===x.kind)));
 check(rec.actualColdRendererQualified,"actual archived 2P cold exact restored state and WebGPU renderer");
 const state=()=>page.evaluate(()=>window.ValleyCrownRenderStatus.read());const live=await state();
 check(live.events.some(x=>x.kind==="actual-coherent-native-opening-lifecycle"&&x.actual_title_intent?.kind==="continue"&&x.actual_title_intent.count===2)&&live.events.some(x=>x.kind==="actual-matched-visible-frame"&&x.actual_gpu_queue_completed&&x.tick===typed.ticks)&&!live.events.some(x=>x.kind==="actual-owned-resume"),"actual cold paused, exact GPU frame, no auto Resume");
 check(rec.markers.some(x=>x.startsWith("VC_NATIVE_COUNT_COLD_POST_MOUNT")),"actual native count postmount publication marker");
 const inspectVersion=require("./crossroads-slot-inspect.cjs").inspectVersion;
 const cp=await require("./actual-integrated-native-controls-2p.cjs").makeActualCurrentControlProof({page,cdp,receipt:rec,save,out,inspectVersion,expectExistingSave:true});
 await cp.control("lifecycle","resume","touch","battle");
 await page.waitForFunction(t=>{const z=window.ValleyCrownRenderStatus.read();return z.native.tick>t&&z.native.input_allowed&&!z.native.paused&&!z.fatal&&!z.actualNativeFallback&&z.displayed?.sequence===z.native.sequence&&z.evidence?.sequence===z.native.sequence&&z.evidence.actual_backend==="webgpu"},typed.ticks,{timeout:45000,polling:100});
 const resumed=await state();check(resumed.native.sites.some(x=>x.id===typed.ownSites[0].index&&x.done)&&JSON.stringify((await store()).ls)===JSON.stringify(seeded.ls),"actual physical Resume restored barracks and exact unchanged archived bytes");
 shot("actual-cold-resumed-battle",await raw());await cp.disarm();check(rec.errors.length===0&&resumed.errors.length===0,"actual no browser or product errors");rec.cold=true;rec.complete=true;save();
 }catch(e){rec.errors.push(String(e));try{if(page&&!page.isClosed()){const b=await page.screenshot({scale:"css",timeout:45000});shot("HOLD-terminal-actual",b)}}catch{}save();console.error(e);process.exitCode=1}finally{closing=true;await context?.close();server.close();save()}})();
