"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto"),http=require("http"),assert=require("node:assert/strict"),{chromium}=require("playwright");
const [root0,manifestPath,gatePath,chrome,out,countArg,size]=process.argv.slice(2),root=path.resolve(root0),count=+countArg,[W,H]=size.split("x").map(Number);
const sha=b=>crypto.createHash("sha256").update(b).digest("hex"),read=p=>fs.readFileSync(p),M=JSON.parse(read(manifestPath)),gate=JSON.parse(read(gatePath));
assert.equal(process.platform,"win32");assert(count===6&&size==="844x390");assert.equal(sha(read(manifestPath)),"c05bdf4eef9f835a75f589ba78b3e76d12f918d75917d2c6b2792e09471cfeb3");assert(M.public===false&&M.publish===false&&M.file_count===845&&M.actual_paid_cold_pending===true);
assert(require("playwright/package.json").version==="1.58.0");
assert(gate.actual_same_tab_backend_admission&&gate.actual_three_webgpu_compositor_pass&&gate.actual_dual_compositor_pass&&gate.stock_signed_chrome&&gate.headless===true&&!gate.public&&!gate.physical_hardware_claim);
assert.equal(gate.chrome_sha256,sha(read(chrome)));assert.equal(gate.chrome_version,process.env.VC_ACTUAL_CHROME_VERSION);assert(gate.actual_arm==="win-headless-d3d11-warp-d3d12"&&!gate.mesa_icd_requested&&Array.isArray(gate.args));
assert.equal(sha(read(path.join(root,"index.pck"))),"35b171843fdbb5cf117702e9bc93ffd74fe3f53349ed105594b0391ed646a422");
for(const [n,p] of Object.entries(M.files)){const b=read(path.join(root,n));assert(b.length===p.bytes&&sha(b)===p.sha256,n)}
assert(read(path.join(root,"index.html")).includes('const GODOT_CONFIG = {"args":[]'));
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});const rec={schema:"vc-hex6-grouped-decoder-native-paid-v3-warm-only-actual/1",private:true,public:false,publish:false,actualNoInjectedProductHost:true,actualNoArgs:true,fullRelease:false,paid:false,cold:false,physicalIphone:false,count,viewport:[W,H],complete:false,checks:[],screens:[],errors:[],served:[],titleActions:[],markers:[],stale:[]};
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
 check(e.actualPrivateHex6PaidBarracksV3===true,"actual new hex6 stage renderer admitted");
 // Exact native square2 run, actual product UI only. No bridge method calls.
 const inspectVersion=require("./crossroads-slot-inspect.cjs").inspectVersion;
 const proof=await require("./actual-integrated-native-controls-6p.cjs").makeActualCurrentControlProof({page,cdp,receipt:rec,save,out,inspectVersion});
 const initial=await proof.archive("before-paid",{resume:true});check(initial.typed.count===6&&initial.typed.ownSites.length===0,"actual typed 6P baseline Save, no owned paid sites");
 check(initial.typed.mapRadius===168,"actual typed axial hex6 map radius 168");
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),key=c=>c.join(","),mask=c=>{const a=[];for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)if(Math.max(Math.abs(x),Math.abs(z),Math.abs(x+z))<=2)a.push([c[0]+x,c[1]+z]);return a;},debit=(a,b)=>a.player0Bank.map((x,i)=>x+b.deposited[i]-a.deposited[i]-b.player0Bank[i]);
 function observer({mode,id,cell,fixedPoint=null,intent=null}) {
  function exactPaidTrustedDownGate(p,x,ev,down,elapsed){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),identity=z=>[z.mode,z.id,z.session,z.model,z.view,z.point,z.logical,z.world,z.cell,z.footprint,z.selected,z.pending,z.facility,z.knownSiteIds,z.requestCount,z.paidAuthority];
 if(!p||!x||!ev.trusted||ev.pointerType!=="touch"||!ev.primary||!ev.canvas||!Number.isFinite(ev.distance)||ev.distance>2||!eq(identity(x),identity(p))||x.paidAuthority?.fee?.join()!=="0,70,0"||x.paidAuthority.nativeDisplayedExact!==true||x.paidAuthority.drawCurrentExact!==true||!Array.isArray(x.bank)||x.bank.length!==3||!x.bank.every(Number.isSafeInteger)||x.bank[1]<70||x.sequence<p.sequence||x.tick<p.tick)return false;
 if(ev.type==="pointerdown")return !down&&elapsed>=0&&elapsed<=20000;
 if(ev.type==="pointerup")return !!down&&down.pointerId===ev.pointerId&&elapsed>=0&&elapsed<=1000&&eq(identity(x),identity(down.current))&&eq(x.bank,down.current.bank)&&eq(x.paidWorker,down.current.paidWorker)&&x.sequence>=down.current.sequence&&x.tick>=down.current.tick;
 return false;
}
  let lockedId=id,lockedPoint=fixedPoint;
  const read=()=>{const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,g=document.querySelector("canvas.vc-world"),r=g?.getBoundingClientRect();if(!r||!s?.active||s.paused||!s.input_allowed||s.session!==d?.session||s.sequence!==d.sequence||e?.sequence!==s.sequence||e.actual_backend!=="webgpu"||e.missing.length||q.fatal||q.actualNativeFallback)return null;
   const t=s.terrain,v=s.view,[vx,vy,vw,vh]=v.logical_rect,proj=(p)=>{const delta=p.map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*delta[i],0),h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;return[vx+vw*(.5+dot(v.basis[0])/w),vy+vh*(.5-dot(v.basis[1])/h)];};
   const j=c=>(c[1]+t.radius)*t.width+c[0]+t.radius,now=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger)&&Math.max(Math.abs(c[0]),Math.abs(c[1]),Math.abs(c[0]+c[1]))<t.radius&&t.current[j(c)]>0&&t.explored[j(c)]>0;
   const point=p=>[Math.round(r.x+(p[0]-vx)*r.width/vw),Math.round(r.y+(p[1]-vy)*r.height/vh)];
   const at=p=>[vx+(p[0]-r.x)*vw/r.width,vy+(p[1]-r.y)*vh/r.height];
   const hit=p=>document.elementFromPoint(...p)===g&&![...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(c=>at(p)[0]>=c[0]&&at(p)[0]<c[0]+c[2]&&at(p)[1]>=c[1]&&at(p)[1]<c[1]+c[3]);
   let a=null,world=null,footprint=null;
   let nearest=null,paidAuthority=null,paidWorker=null;
   if(mode==="worker"){
    // Actual retained tick22 Save proved all seven workers gathering, and
    // worker1+2 physically coincident. A worker need not be idle to be selected.
    // Hold the physical point after arming; at refresh/down/up require same
    // actual current owner/actor remains nearest, with bounded separation.
    const choices=s.actors.filter(x=>x.kind==="worker"&&x.seat===0&&x.hp>0&&!x.has_cargo&&x.cargo_amount===0&&x.cargo_material===-1&&x.mode!=="build"&&now(x.cell)&&e.actors.some(y=>y.id===x.id)&&(!lockedId||x.id===lockedId));
    const rows=choices.map(x=>{const world=[x.world[0],x.world[1]+.52,x.world[2]],p=lockedPoint??point(proj(world)),distance=Math.hypot(...proj(world).map((n,i)=>n-at(p)[i])),margin=Math.min(...s.actors.filter(y=>y.id!==x.id).map(y=>Math.hypot(...proj([y.world[0],y.world[1]+.52,y.world[2]]).map((n,i)=>n-at(p)[i]))));return{x,world,p,distance,margin};}).filter(x=>x.distance<=6&&x.margin>=12&&x.margin>x.distance&&hit(x.p));
    rows.sort((a,b)=>a.distance-b.distance||b.margin-a.margin||a.x.id-b.x.id);if(!rows.length)return null;
    const best=rows[0];a=best.x;world=best.world;nearest={distance:best.distance,runnerUpDistance:best.margin,mode:a.mode,cargo:a.cargo_amount,cargoMaterial:a.cargo_material};
   }else if(mode==="paid"){
    a=s.actors.find(x=>x.id===id&&x.kind==="worker"&&x.seat===0&&x.hp>0&&!x.has_cargo&&x.cargo_amount===0);if(!a||a.cargo_material!==-1||s.hud.selected.join()!==String(id)||s.hud.pending!=="barracks"||s.hud.facility!==-1||s.hud.bank[1]<70||d.hud.pending!=="barracks"||d.hud.selected.join()!==String(id)||!Array.isArray(cell))return null;
    footprint=[];for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)if(Math.max(Math.abs(x),Math.abs(z),Math.abs(x+z))<=2)footprint.push([cell[0]+x,cell[1]+z]);
    const occ=new Set([...(s.settlement_authority?.rows??[]).flatMap(x=>x.cells??[]),...s.sites.flatMap(x=>x.footprint??[]),...s.actors.map(x=>x.cell),...s.stocks.map(x=>x.cell),...s.flags.map(x=>x.cell),...(s.stock_art_current?.rows??[]).flatMap(x=>x.cells??[])].map(x=>x.join(",")));
    if(footprint.some(c=>!now(c)||t.known[j(c)]!==1||occ.has(c.join(","))))return null;
    const samev=(x,y)=>JSON.stringify(x)===JSON.stringify(y),row=s.hud.commands.filter(r=>r.action==="barracks"),shown=d.hud.commands.filter(r=>r.action==="barracks"),dw=d.actors.find(y=>y.id===a.id);
    if(!intent||intent.action!=="barracks"||intent.method!=="command"||!samev(intent.fee,[0,70,0])||row.length!==1||shown.length!==1||row[0].token!==intent.token||row[0].label!=="取消"||row[0].method!=="command"||row[0].display_cost!=null||!samev(row,shown)||!samev(s.hud.bank,d.hud.bank)||!samev(s.hud.selected,d.hud.selected)||!samev(s.hud.facility,d.hud.facility)||!samev(s.view,d.view)||!dw||!samev([a.id,a.kind,a.seat,a.hp,a.cell,a.world,a.has_cargo,a.cargo_amount,a.cargo_material],[dw.id,dw.kind,dw.seat,dw.hp,dw.cell,dw.world,dw.has_cargo,dw.cargo_amount,dw.cargo_material])||!e.actors.some(y=>y.id===a.id&&samev(y.position,a.world))||e.terrain?.unknownRendered!==false||e.terrain?.actualHex!==true||e.terrain?.explicitMapCount!==6)return null;
    if(d.terrain.hex!==true||d.terrain.radius!==168||d.terrain.width!==337||s.terrain.hex!==true||s.terrain.radius!==168||s.terrain.width!==337||footprint.some(c=>!d.terrain.current[j(c)]||!d.terrain.explored[j(c)]||d.terrain.known[j(c)]!==1))return null;
    const occD=new Set([...(d.settlement_authority?.rows??[]).flatMap(x=>x.cells??[]),...d.sites.flatMap(x=>x.footprint??[]),...d.actors.map(x=>x.cell),...d.stocks.map(x=>x.cell),...d.flags.map(x=>x.cell),...(d.stock_art_current?.rows??[]).flatMap(x=>x.cells??[])].map(x=>x.join(",")));
    if(footprint.some(c=>occD.has(c.join(",")))||!samev(s.sites.filter(x=>x.owner===0).map(x=>x.id),d.sites.filter(x=>x.owner===0).map(x=>x.id)))return null;
    paidWorker={id:a.id,world:a.world,cell:a.cell,hp:a.hp,kind:a.kind,seat:a.seat,has_cargo:a.has_cargo,cargo_amount:a.cargo_amount,cargo_material:a.cargo_material};
    paidAuthority={action:intent.action,fee:intent.fee,token:intent.token,pendingRow:row[0],actualCurrent19Cells:footprint.map(c=>[c,t.current[j(c)],t.explored[j(c)],t.known[j(c)]]),nativeDisplayedExact:true,drawCurrentExact:true};
    world=[(cell[0]+.5*cell[1])*t.cell_m,0,cell[1]*t.cell_m*Math.sqrt(3)/2];
   }else if(mode==="facility"){a=s.sites.find(x=>x.id===id&&x.owner===0&&x.kind==="barracks"&&x.done);if(!a||!a.footprint.every(now))return null;world=a.world;}
   else return null;
   const p=mode==="worker"&&lockedPoint?lockedPoint:point(proj(world));if(!hit(p))return null;
   return{mode,id:a.id,session:s.session,model:s.native_viewport_recovery.actual_model_identity,tick:s.tick,sequence:s.sequence,view:v,point:p,logical:at(p),nearest,world,cell:mode==="paid"?cell:a.cell,footprint,selected:s.hud.selected,pending:s.hud.pending,facility:s.hud.facility,bank:s.hud.bank,knownSiteIds:s.sites.filter(x=>x.owner===0).map(x=>x.id),paidAuthority,paidWorker,requestCount:q.requests.length,passiveCount:q.passive.length};
  };
  const prior=window.__hex6Raw;if(prior?.listener)for(const k of ["pointerdown","pointerup","pointercancel"])window.removeEventListener(k,prior.listener,true);
  const tentative=read();if(!tentative)return null;if(mode==="worker"){lockedId=tentative.id;lockedPoint=tentative.point;}const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),same=(a,b)=>!!a&&!!b&&eq([a.mode,a.id,a.session,a.model,a.view,a.point,a.logical,...(a.mode==="worker"?[]:[a.world,a.cell]),a.footprint,a.selected,a.pending,a.facility,a.knownSiteIds,a.requestCount,...(a.mode==="paid"?[a.bank,a.paidAuthority]:[])],[b.mode,b.id,b.session,b.model,b.view,b.point,b.logical,...(b.mode==="worker"?[]:[b.world,b.cell]),b.footprint,b.selected,b.pending,b.facility,b.knownSiteIds,b.requestCount,...(b.mode==="paid"?[b.bank,b.paidAuthority]:[])]);
  const o={tentative,plan:null,events:[],blocked:false};o.refresh=()=>{const x=read();if(!same(x,tentative))return{ok:false,current:x};o.plan={...x,anchor:Date.now()};return{ok:true,current:o.plan}};
  o.listener=e=>{const p=o.plan,x=read(),now=Date.now(),age=p?now-p.anchor:null,first=o.events[0],ev={type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,pointerId:e.pointerId,primary:e.isPrimary,canvas:e.target===document.querySelector("canvas.vc-world"),distance:p?Math.hypot(e.clientX-p.point[0],e.clientY-p.point[1]):Infinity};
  const valid=mode==="paid"?exactPaidTrustedDownGate(p,x,ev,first,e.type==="pointerup"&&first?now-first.actualMs:age):!!p&&same(x,p)&&e.isTrusted&&e.pointerType==="touch"&&e.isPrimary&&ev.canvas&&ev.distance<=2&&age>=0&&age<=10000&&(e.type==="pointerdown"&&o.events.length===0||e.type==="pointerup"&&o.events.length===1&&first.pointerId===e.pointerId);
  o.blocked||=!valid;o.events.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,pointerId:e.pointerId,primary:e.isPrimary,age,actualMs:now,actualDownToUpMs:e.type==="pointerup"&&first?now-first.actualMs:null,current:x,blocked:o.blocked});if(o.blocked){e.preventDefault();e.stopImmediatePropagation()}if(e.type!=="pointerdown")for(const k of ["pointerdown","pointerup","pointercancel"])window.removeEventListener(k,o.listener,true);};window.__hex6Raw=o;for(const k of ["pointerdown","pointerup","pointercancel"])window.addEventListener(k,o.listener,true);return tentative;
 }
 async function rawWorld(mode,id=null,cell=null,intent=null){
  let p=null,fresh=null,b=null;const until=Date.now()+(mode==="worker"?120000:30000);rec.preDispatchHolds??=[];
  for(let i=0;i<48&&Date.now()<until;i++){
   p=await page.evaluate(observer,{mode,id,cell,intent});if(!p){if(i%8===0)rec.preDispatchHolds.push({mode,attempt:i,actualNoPhysical:true,reason:"no current physically distinct candidate"});await page.waitForTimeout(250);continue;}
   b=await raw();fresh=await page.evaluate(observer,{mode,id:p.id,cell,intent,fixedPoint:mode==="worker"?p.point:null});
   if(fresh&&eq(fresh.point,p.point)&&fresh.id===p.id&&fresh.session===p.session&&fresh.model===p.model)break;
   rec.preDispatchHolds.push({mode,attempt:i,actualNoPhysical:true,reason:"current candidate changed during capture",before:p,fresh});p=fresh=b=null;save();
   if(mode!=="worker")break;
  }
  if(!p||!fresh||!b){rec.actualTerminalWorkerInventory=await page.evaluate(()=>{const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,g=document.querySelector("canvas.vc-world"),r=g?.getBoundingClientRect();if(!s||!r)return{native:!!s,canvas:!!r,fatal:q.fatal,actualNativeFallback:q.actualNativeFallback};const v=s.view,[vx,vy,vw,vh]=v.logical_rect,proj=a=>{const d=[a.world[0],a.world[1]+.52,a.world[2]].map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0),h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;return[vx+vw*(.5+dot(v.basis[0])/w),vy+vh*(.5-dot(v.basis[1])/h)];};return{session:s.session,tick:s.tick,sequence:s.sequence,shownSequence:d?.sequence,renderSequence:e?.sequence,selected:s.hud.selected,pending:s.hud.pending,facility:s.hud.facility,actors:s.actors.filter(x=>x.seat===0&&x.kind==="worker").map(a=>{const l=proj(a),p=[Math.round(r.x+(l[0]-vx)*r.width/vw),Math.round(r.y+(l[1]-vy)*r.height/vh)],near=Math.min(...s.actors.filter(b=>b.id!==a.id).map(b=>Math.hypot(...proj(b).map((n,i)=>n-l[i]))));return{id:a.id,mode:a.mode,cargo:a.cargo_amount,cargoMaterial:a.cargo_material,world:a.world,cell:a.cell,point:p,nearestOtherLogical:near,canvasHit:document.elementFromPoint(...p)===g,excluded:[...s.hud.commands.map(x=>x.rect),...s.hud.world_input_exclusions].some(c=>l[0]>=c[0]&&l[0]<c[0]+c[2]&&l[1]>=c[1]&&l[1]<c[1]+c[3])}})};});save();throw Error("HOLD actual safe current "+mode+" projected point unavailable before physical dispatch");}
  // Do not serialize receipt or screenshot after fresh witness and before input.
  const contact={x:fresh.point[0],y:fresh.point[1],id:1,radiusX:1,radiusY:1,force:1};
  let refresh;
  if(mode==="paid"){
   // Before ANY physical event only: if fresh full bank witness drifted
   // during command transport, re-arm same actual target and worker. Do
   // not dispatch until refresh has succeeded; never repeat after touch.
   const initial=fresh,identity=x=>[x.mode,x.id,x.session,x.model,x.view,x.point,x.logical,x.world,x.cell,x.footprint,x.selected,x.pending,x.facility,x.knownSiteIds,x.requestCount,x.paidAuthority];
   for(let attempt=0;attempt<4;attempt++){
    refresh=await cdp.send("Runtime.evaluate",{expression:"window.__hex6Raw.refresh()",returnByValue:true});
    if(!refresh.exceptionDetails&&refresh.result.value?.ok)break;
    const x=refresh.result?.value?.current;
    const beforePhysical=await page.evaluate(()=>{const q=window.ValleyCrownRenderStatus.read(),o=window.__hex6Raw;return {events:o.events.length,requests:q.requests.length}});
    rec.preDispatchHolds.push({mode,attempt,actualNoPhysical:true,reason:"exact full paid witness changed before any touch",before:fresh,current:x,actualBeforePhysical:beforePhysical});save();
    assert(!refresh.exceptionDetails&&x&&beforePhysical.events===0&&beforePhysical.requests===initial.requestCount&&eq(identity(x),identity(initial))&&x.bank[1]>=70,"HOLD actual paid predispatch identity changed");
    if(attempt===3)break;
    fresh=await page.evaluate(observer,{mode,id:initial.id,cell,intent});
    assert(fresh&&eq(identity(fresh),identity(initial))&&fresh.bank[1]>=70,"HOLD actual paid predispatch rearm not exact");
   }
   assert(!refresh.exceptionDetails&&refresh.result.value?.ok,"HOLD no exact paid witness before physical dispatch");
   await Promise.all([cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[contact]}),cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);
  }else{
   [refresh]=await Promise.all([cdp.send("Runtime.evaluate",{expression:"window.__hex6Raw.refresh()",returnByValue:true}),cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[contact]}),cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);
  }
  let waitError=null;try{await page.waitForFunction(n=>{const q=window.ValleyCrownRenderStatus.read(),r=q.requests.slice(n).find(x=>x.type==="tap");return r&&q.replies.some(p=>p.request_id===r.request_id)},{...fresh,requestCount:fresh.requestCount}.requestCount,{timeout:45000,polling:100})}catch(e){waitError=String(e)}
  const a=await page.evaluate(n=>{const q=window.ValleyCrownRenderStatus.read(),o=window.__hex6Raw,rs=q.requests.slice(n);return{plan:o.plan,events:o.events,blocked:o.blocked,requests:rs,replies:q.replies.filter(x=>rs.some(y=>y.request_id===x.request_id))}},fresh.requestCount);
  rec.rawWorld??=[];rec.rawWorld.push({mode,plan:fresh,refresh:refresh.result?.value??null,actual:a,waitError});shot("actual-"+mode+"-before",b);save();
  check(!waitError&&!refresh.exceptionDetails&&refresh.result.value?.ok&&!a.blocked&&a.events.length===2&&a.events[0].type==="pointerdown"&&a.events[1].type==="pointerup"&&a.events.every(x=>x.trusted&&x.pointerType==="touch"&&!x.blocked&&x.age>=0&&(mode==="paid"?x.type==="pointerdown"?x.age<=20000:x.actualDownToUpMs>=0&&x.actualDownToUpMs<=1000:x.age<=10000))&&a.requests.length===1&&a.replies.length===1&&a.replies[0].accepted===true&&a.requests[0].request_id===a.replies[0].request_id&&a.replies[0].session===fresh.session,"actual "+mode+" one trusted touch one native accepted tap");
  if(mode==="paid"){const down=a.events[0].current,up=a.events[1].current,reply=a.replies[0],e=reply.currentBuildEvidence,expect=[down.bank[0],down.bank[1]-70,down.bank[2]];check(eq(down.bank,up.bank)&&eq(down.paidAuthority,up.paidAuthority)&&e?.actual_count===6&&e.session===down.session&&e.actual_native_model_identity===down.model&&eq(e.bank,expect)&&e.ownVisibleSites.length===1&&eq(e.selected,down.selected)&&e.pending===""&&reply.tick>=up.tick,"actual native reply exact trusted-down bank minus70, one new own site, no duplicate");}
  return{p:fresh,reply:a.replies[0],request:a.requests[0]};
 }
 const worker=await rawWorld("worker");await ready();q=await state();check(eq(q.native.hud.selected,[worker.p.id])&&eq(q.displayed.hud.selected,[worker.p.id]),"actual exact own worker selected after raw touch");shot("actual-worker-selected",await raw());await page.waitForFunction(id=>{const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,a=s.actors.find(x=>x.id===id&&x.seat===0&&x.kind==="worker");return s.active&&s.input_allowed&&s.hud.selected.join()===String(id)&&d?.sequence===s.sequence&&d.hud.selected.join()===String(id)&&a?.hp>0&&!a.has_cargo&&a.cargo_amount===0&&a.cargo_material===-1&&a.mode!=="build"},worker.p.id,{timeout:120000,polling:100});
 // Read only actual coherent command rows before any request. The native
 // command deck and browser-local visual carousel are independent.
 function inventoryObserver({arm=null,phase=""}={}){
  const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence;
  if(!s?.active||!s.input_allowed||s.paused||s.session!==d?.session||s.sequence!==d.sequence||e?.sequence!==s.sequence||e?.actual_backend!=="webgpu"||e.missing.length)return null;
  const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),rows=s.hud.commands;
  if(!eq(rows,d.hud.commands)||!eq([s.hud.selected,s.hud.facility,s.hud.pending],[d.hud.selected,d.hud.facility,d.hud.pending]))return null;
  const row=el=>{const r=el.getBoundingClientRect(),point=[r.x+r.width/2,r.y+r.height/2],hit=document.elementFromPoint(...point);return{action:el.dataset.actualAction??null,token:el.dataset.actualToken??null,label:el.getAttribute("aria-label"),rect:[r.x,r.y,r.width,r.height],point,enabled:!el.disabled&&r.width>=43.9&&r.height>=43.9&&el.getClientRects().length>0&&el.contains(hit)}};
  const dom=[...document.querySelectorAll(".vc-battle button[data-actual-action]")].map(row);
  const local=[...document.querySelectorAll(".vc-battle .vc-pages button")].filter(x=>x.getClientRects().length>0).map(row);
  if(dom.some(x=>!rows.some(y=>y.action===x.action&&y.token===x.token&&y.label===x.label)))return null;
  const data={phase,session:s.session,model:s.native_viewport_recovery.actual_model_identity,tick:s.tick,sequence:s.sequence,selected:s.hud.selected,pending:s.hud.pending,facility:s.hud.facility,bank:s.hud.bank,view:s.view,rows,dom,local,requestCount:q.requests.length,ownSites:s.sites.filter(x=>x.owner===0).map(x=>x.id)};
  if(!arm)return data;
  const btn=[...document.querySelectorAll(".vc-battle .vc-pages button")].find(x=>x.getAttribute("aria-label")===arm),control=local.find(x=>x.label===arm&&x.enabled);if(!btn||!control)return null;
  const old=window.__hex6LocalDeck;if(old?.listen)for(const k of ["pointerdown","pointerup","pointercancel"])window.removeEventListener(k,old.listen,true);
  const ob={data,control,events:[],blocked:false};
  const same=z=>z&&eq([z.session,z.model,z.selected,z.pending,z.facility,z.view,z.rows,z.dom,z.local,z.requestCount,z.ownSites],[data.session,data.model,data.selected,data.pending,data.facility,data.view,data.rows,data.dom,data.local,data.requestCount,data.ownSites]);
  ob.listen=ev=>{const current=inventoryObserver(),age=Date.now()-ob.anchor,valid=same(current)&&ev.isTrusted&&ev.isPrimary&&ev.pointerType==="touch"&&btn.contains(ev.target)&&Math.hypot(ev.clientX-control.point[0],ev.clientY-control.point[1])<=2&&age>=0&&age<=10000&&((ev.type==="pointerdown"&&ob.events.length===0)||(ev.type==="pointerup"&&ob.events.length===1&&ob.events[0].pointerId===ev.pointerId));ob.blocked||=!valid;ob.events.push({type:ev.type,pointerId:ev.pointerId,trusted:ev.isTrusted,pointerType:ev.pointerType,age,blocked:ob.blocked,current});if(ob.blocked){ev.preventDefault();ev.stopImmediatePropagation()}if(ev.type!=="pointerdown")for(const k of ["pointerdown","pointerup","pointercancel"])window.removeEventListener(k,ob.listen,true)};
  ob.anchor=Date.now();window.__hex6LocalDeck=ob;for(const k of ["pointerdown","pointerup","pointercancel"])window.addEventListener(k,ob.listen,true);return data;
 }
 async function inventory(phase){
  const z=await page.waitForFunction(inventoryObserver,{phase},{timeout:45000,polling:100}).then(h=>h.jsonValue());rec.deckInventories??=[];rec.deckInventories.push(z);save();return z;
 }
 async function row(action){
  const z=await inventory("seek-"+action),a=z.rows.filter(x=>x.action===action);if(!a.length)return null;assert(a.length===1,"actual exact native action ambiguous "+action);
  const b=z.dom.find(x=>x.action===action&&x.token===a[0].token&&x.enabled);assert(b,"HOLD actual native authorized action hidden from qualified grouped console: "+action+"; no local pager replay");
  if(action==="barracks"&&!z.pending){const g=await page.evaluate(()=>{const d=document.querySelector(".vc-deck");return{grouped:d?.classList.contains("vc-count-native-rails"),local:[...d.querySelectorAll(".vc-pages button")].filter(b=>b.getClientRects().length>0).length,buttons:[...d.querySelectorAll("button[data-actual-action]")].filter(b=>!b.disabled).map(b=>({a:b.dataset.actualAction,t:b.dataset.actualToken}))}});assert(g.grouped&&g.local===0&&g.buttons.length===z.rows.length&&z.rows.every(r=>g.buttons.some(b=>b.a===r.action&&b.t===r.token)),"actual qualified native grouped paid card inventory, no hidden authorized native rows");rec.actualGroupedPaidCardInventory=g;save();}
  return a[0];
 }
 async function clickRow(action){const r=await row(action);assert(r,"actual current action absent "+action);const c=await proof.control("command",action,"touch",null,r.label),reply=c.actual.replies[0];assert(reply.accepted);await page.waitForFunction(p=>{const q=window.ValleyCrownRenderStatus.read();return q.native?.session===p.session&&q.native.sequence>=p.sequence&&q.displayed?.sequence===q.native.sequence&&q.evidence?.sequence===q.native.sequence},reply,{timeout:45000,polling:100});await ready();await inventory("after-native-"+action);return c;}
 async function reveal(action,category){
  let r=await row(action);if(r)return r;
  if(await row("deck_open"))await clickRow("deck_open");
  r=await row(action);if(r)return r;
  if(await row(category))await clickRow(category);
  r=await row(action);if(r)return r;
  // Search each actual native page from earliest, never skip browser-local
  // authorized action and never dispatch same native page token twice.
  for(const pager of ["deck_prev","deck_next"]){
   const seen=new Set();for(let k=0;k<8&&!r;k++){const x=await row(pager);if(!x||seen.has(x.token))break;seen.add(x.token);await clickRow(pager);r=await row(action)}if(r)return r;
  }
  assert(r,"HOLD exact current authorized action unavailable after inventoried native/local pages "+action);return r;
 }
 const build=await reveal("barracks","build");check(eq(build.display_cost,[0,70,0])&&build.method==="command","actual native authorized barracks price 70 wood");shot("actual-priced-barracks-card",await raw());
 const armed=await clickRow("barracks");await ready();q=await state();check(q.native.hud.pending==="barracks"&&q.displayed.hud.pending==="barracks"&&q.native.sites.filter(x=>x.owner===0).length===0,"actual no debit/site yet, exact native pending barracks");
 // Exact independent native proof established this candidate center. Must be
 // physically current, unoccupied and outside all native/UI exclusions now.
 const center=[84,-8],paid=await rawWorld("paid",worker.p.id,center,{action:build.action,method:build.method,token:build.token,fee:build.display_cost}),ev2=paid.reply.currentBuildEvidence;
 check(ev2?.actual_count===6&&ev2.actual_native_model_identity===paid.p.model&&ev2.ownVisibleSites.length===1&&ev2.ownVisibleSites[0].kind==="barracks"&&eq(ev2.ownVisibleSites[0].cell,center)&&eq(ev2.ownVisibleSites[0].footprint.map(key).sort(),mask(center).map(key).sort()),"actual native count6 exactly one paid current barracks and19-cell axial footprint");
 const site=ev2.ownVisibleSites[0],initialPaidTick=paid.reply.tick;rec.actualPaid={raw:paid,phases:[],completed:false};save();
 const terminalObserver=require("./terminal-observer.cjs").createPassiveTerminalObserver({page,out,siteId:site.id,session:paid.p.session,receipt:rec,save});
 let terminal=null,phaseCapture=null,phaseCaptureBusy=false;const until=Date.now()+600000;
 while(Date.now()<until){
  const z=await state(),n=z.native,d=z.displayed,e=z.evidence;terminalObserver.observe(z);if(z.fatal||z.actualNativeFallback||n?.session!==paid.p.session){await terminalObserver.fault(z);throw Error("HOLD actual native/render session fault; exact terminal diagnostic saved, paid action not repeated");}
  const a=n.sites.find(x=>x.id===site.id),b=d?.sites.find(x=>x.id===site.id),r=e?.staticRows?.find(x=>x.id==="site:"+site.id),same=n.sequence===d?.sequence&&d.sequence===e?.sequence&&a&&b&&eq(a.footprint,b.footprint)&&a.done===b.done;
  if(same&&a.done===false&&r?.kind==="actual-hex6-paid-barracks-v3"){
   const phase=a.construction_art_pose?.construction_progress?.phase,tri=[474,1258,2126,2882][phase];assert(Number.isInteger(phase)&&phase>=0&&phase<=3&&r.actual_progress_art_v3?.phase===phase&&r.actual_total_stage_triangles===tri&&r.actual_native_footprint_cells===19);
   if(rec.actualPaid.phases.at(-1)?.phase!==phase){const item={phase,tick:n.tick,sequence:n.sequence,view:n.view,nativeBank:n.hud.bank,stage:r};rec.actualPaid.phases.push(item);save();if(!phaseCaptureBusy){phaseCaptureBusy=true;phaseCapture=(async()=>{try{const png=await raw(),after=await state(),y=after.native.sites.find(x=>x.id===site.id);item.screenshotSamePhase=eq(after.native.view,item.view)&&!!y&&y.done===false&&y.construction_art_pose?.construction_progress?.phase===phase&&after.evidence?.staticRows?.some(x=>x.id==="site:"+site.id&&x.actual_progress_art_v3?.phase===phase);shot("actual-paid-stage-"+phase+(item.screenshotSamePhase?"":"-unmatched"),png);}catch(e){item.screenshotHold=String(e);save()}finally{phaseCaptureBusy=false}})();}else{item.screenshotNotClaimed="previous genuine capture still in flight";save();}}
  }
  if(same&&a.done===true&&r&&r.kind!=="actual-hex6-paid-barracks-v3"&&e.missing.length===0){terminal={tick:n.tick,sequence:n.sequence,site:a,render:r};break}
  await page.waitForTimeout(100);
 }
 if(phaseCapture)await phaseCapture;
 check(terminal&&terminal.tick>initialPaidTick,"actual completed native barracks and actual current completed renderer");rec.actualPaid.completed=true;rec.actualPaid.terminal=terminal;shot("actual-paid-completed-barracks",await raw());save();
 check(eq(rec.actualPaid.phases.map(x=>x.phase),[0,1,2,3]),"actual observed all four real earned construction phases");
 const finished=await proof.archive("paid-barracks-completed",{resume:true});check(eq(debit(initial.typed,finished.typed),[0,70,0])&&finished.typed.ownSites.length===1&&finished.typed.ownSites[0].done&&finished.typed.ownSites[0].index===site.id,"actual typed ledger exact 70W once after deposit reconciliation");
 const selectedSite=await rawWorld("facility",site.id);await ready();q=await state();check(q.native.hud.facility===site.id&&q.displayed.hud.facility===site.id,"actual paid barracks selected using raw world touch");
 const train=await reveal("spear","train");check(train.method==="command"&&(train.display_cost==null||eq(train.display_cost,[30,20,0])),"actual native spear action and authoritative price when present");const trainedBefore=q.native.actors.filter(x=>x.seat===0&&x.kind==="spear").map(x=>x.id);shot("actual-native-train-card",await raw());await clickRow(train.action);
 await page.waitForFunction(ids=>{const q=window.ValleyCrownRenderStatus.read();return q.native.actors.some(x=>x.seat===0&&x.kind==="spear"&&!ids.includes(x.id)&&q.displayed?.actors.some(y=>y.id===x.id)&&q.evidence?.actors.some(y=>y.id===x.id))},trainedBefore,{timeout:420000,polling:100});await ready();
 const final=await proof.archive("paid-barracks-trained-spear",{resume:false});check(eq(debit(initial.typed,final.typed),[30,90,0])&&eq(debit(finished.typed,final.typed),[30,20,0])&&final.typed.ownSites.length===1&&final.typed.ownSites[0].done&&final.typed.ownTroops.some(x=>x.kind==="spear"&&!trainedBefore.includes(x.id)),"actual native trained one spear and paid exact 30F20W after deposit reconciliation");
 shot("actual-warm-trained-paused-saved",await raw());const warm=await proof.storage();check(Object.keys(warm.local).length===1&&Object.keys(warm.local)[0]===final.key&&sha(warm.local[final.key])===final.sha256&&warm.session.length===0&&warm.idb.length===0,"actual isolated typed 6P save key only");
 rec.paid=true;rec.actualWarm={initial,finished,final};await proof.disarm();await cdp.detach();closing=true;await context.close();context=null;rec.actualPhysicalContextClosed=true;save();
 const expectedDecoder=["basis_transcoder.js","basis_transcoder.wasm","meshopt_decoder.module.js"].map(x=>"assets/tevy-decoders/"+x);rec.actualDecoderRequests=Object.fromEntries(expectedDecoder.map(x=>[x,rec.served.filter(y=>y.name===x).length]));check(expectedDecoder.every(x=>rec.actualDecoderRequests[x]===1),"actual decoder source each once per warm page");check(rec.errors.length===0&&q.errors.length===0,"actual no browser or product errors");rec.complete=true;save();
 }catch(e){rec.errors.push(String(e));try{if(page&&!page.isClosed()){const b=await page.screenshot({scale:"css",timeout:45000});fs.writeFileSync(path.join(out,"HOLD-terminal-actual.png"),b,{flag:"wx"});rec.screens.push({file:"HOLD-terminal-actual.png",bytes:b.length,sha256:sha(b),unmodified:true})}}catch{}save();console.error(e);process.exitCode=1}finally{closing=true;await context?.close();server.close();save()}})();
