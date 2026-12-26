"use strict";
const A=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'), C=require('node:crypto'), http=require('node:http'), {pathToFileURL}=require('node:url');
const {chromium}=require('playwright'),{PNG}=require('pngjs');
const [packagePath,manifestPath,gatePath,chrome,out,countArg,anchorPath]=process.argv.slice(2), count=Number(countArg), D=__dirname, root=path.resolve(packagePath);
A([2,6].includes(count)); A.equal(process.platform,'win32'); A(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});
const H=b=>C.createHash('sha256').update(b).digest('hex'),R=f=>fs.readFileSync(f),J=f=>JSON.parse(R(f));
const M=J(manifestPath), G=J(gatePath), PCK='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d';
A.equal(H(R(manifestPath)),'fecde45e468e47bc70bb48952c7fa2a0bc06bd7584fdfc229867809545d4e32a');
A(!M.public&&!M.publish); A.equal(M.actual_native_stage_transport_pck_sha256,PCK);
A.equal(H(R(path.join(root,'index.pck'))),PCK);
A.equal(require('playwright/package.json').version,'1.58.0');A.equal(require('pngjs/package.json').version,'7.0.0');
A(G.actual_same_tab_backend_admission&&G.actual_three_webgpu_compositor_pass&&G.actual_dual_compositor_pass&&G.stock_signed_chrome&&G.headless===true&&!G.public&&!G.physical_hardware_claim);
A.equal(G.chrome_sha256,H(R(chrome)));A.equal(G.chrome_version,process.env.VC_ACTUAL_CHROME_VERSION);A(G.actual_arm==='win-headless-d3d11-warp-d3d12'&&!G.mesa_icd_requested&&Array.isArray(G.args));
const rec={schema:'vc-r724-private-native-count-probe/1',private:true,public:false,playable:false,actual_three_renderer:false,actual_webgpu_game:false,actual_native_opening:false,qualified_count:false,complete:false,count,pck_sha256:PCK,manifest_sha256:H(R(manifestPath)),screenshots:[],checks:[],errors:[],markers:[],served:[],actual_saves_unmodified:false,namespace:'vc-three-v1',native_profile:'r274-viewport-safe-count-two-six-v1',actual_physical_iphone_unverified:true};
function save(){fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(rec,null,2)+'\n')}
function check(v,name){rec.checks.push({name,ok:!!v});save();A(v,name);}
const shell=R(path.join(root,'index.html')).toString(), pair='<script src="vc-static-config.js"></script>\n<script src="vc-launch.js"></script>';
A(shell.includes(pair)&&shell.indexOf(pair)===shell.lastIndexOf(pair));A(shell.includes('const GODOT_CONFIG = {"args":[]'));
const derived=Buffer.from(shell.replace(pair,'<!-- Private native-only diagnostic: integrated 4P JS presentation bypassed -->'));
A(derived.toString().includes('const GODOT_CONFIG = {"args":[]'));
rec.shell={original:H(Buffer.from(shell)),derived:H(derived),only_removed_static_4p_host_scripts:true,no_args:true};
const bridgeP='runtime/bridge-client.mjs', leaseP='runtime/host-external-draw-lease.mjs';
for(const f of [bridgeP,leaseP,'index.html']){const b=R(path.join(root,f)),p=M.files[f];A(p&&p.sha256===H(b)&&p.bytes===b.length,f);}
const early=[bridgeP,leaseP].map(f=>R(path.join(root,f)).toString().replace(/^export /gm,'')).join('\n')+`
const q={errors:[],latest:null,attached:0,replies:[],sampleCount:0,activeCount:0};
q.client=installBridge(window,{artDelta:true,nonwoodArt:true,placementPreview:false,onSnapshot:s=>{q.latest=s;q.sampleCount++;if(s?.active)q.activeCount++},onReply:r=>q.replies.push(r),onError:e=>q.errors.push(String(e))});
const h=window.ValleyCrownRenderBridge,attach=h.attach;h.attach=cb=>{q.attached++;attach(cb)};
h.art_profile="r190-current-map-art";h.nonwood_stock_art="r211b-current-nonwood-v1";h.grand_slot_commands="r198-current-grand-v1";
Object.defineProperty(window,"ValleyCrownNewEngineSaveNamespace",{value:"vc-three-v1",writable:false,configurable:false});
Object.defineProperty(h,"save_namespace",{value:"vc-three-v1",writable:false,configurable:false});
h.native_viewport_3d_profile="r274-viewport-safe-count-two-six-v1";
q.drawLease=createNativeDrawLease(h);h.native_draw_profile="";
window.__NativeCountProbe=q;
`;
const types={html:'text/html',js:'text/javascript',mjs:'text/javascript',wasm:'application/wasm',png:'image/png',json:'application/json'};
const server=http.createServer((req,res)=>{try{const name=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname.slice(1));A(name&&!name.split('/').includes('..')&&!name.includes('\\'));const f=name==='favicon.ico'?'index.icon.png':name,p=M.files[f];A(p);const raw=R(path.join(root,f));A.equal(raw.length,p.bytes);A.equal(H(raw),p.sha256);const b=f==='index.html'?derived:raw;if(!rec.served.some(x=>x.name===name))rec.served.push({name,bytes:b.length,sha256:H(b)});
res.writeHead(200,{'content-type':types[f.split('.').at(-1)]??'application/octet-stream','content-length':b.length,'cache-control':'no-store','cross-origin-opener-policy':'same-origin','cross-origin-embedder-policy':'require-corp','cross-origin-resource-policy':'same-origin'});res.end(b);}catch(e){rec.errors.push('HTTP denied '+req.url+' '+e.message);save();res.writeHead(404);res.end('denied')}});
const anchorFile=anchorPath??path.join(D,'count-anchors-844.json');A.equal(H(R(anchorFile)),'d2e86b167beb2f855faa164d9eef459132ac20fa1f3d5423fe5a824c8ed5f940');const anchors=J(anchorFile).anchors;
function cssPng(raw){const src=PNG.sync.read(raw);if(src.width===844&&src.height===390)return src;A.deepEqual([src.width,src.height],[2532,1170]);const im=new PNG({width:844,height:390});for(let y=0;y<390;y++)for(let x=0;x<844;x++)for(let k=0;k<4;k++){let n=0;for(let j=0;j<3;j++)for(let i=0;i<3;i++)n+=src.data[((3*y+j)*src.width+3*x+i)*4+k];im.data[(y*844+x)*4+k]=Math.floor((n+4)/9)}return im}
function matches(img,a){return a.crops.every(c=>{const b=Buffer.from(c.pngBase64,'base64');A.equal(H(b),c.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=c.rect;A.deepEqual([ref.width,ref.height],[r-l,bt-t]);let sum=0,big=0,n=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*img.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(img.data[i+k]-ref.data[j+k]);sum+=d;n++;big+=d/3>22?1:0;}return sum/(n*3)<=(a.kind==='web'?6:12)&&big/n<=(a.kind==='web'?.08:.18);});}
let ctx;
(async()=>{try{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
 const env={...process.env};delete env.VK_DRIVER_FILES;delete env.VK_ICD_FILENAMES;
 ctx=await chromium.launchPersistentContext(path.join(out,'isolated-profile'),{executablePath:chrome,channel:'chrome',chromiumSandbox:true,headless:G.headless,viewport:{width:844,height:390},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:G.args,env,serviceWorkers:'block'});
 await ctx.addInitScript({content:early});const page=ctx.pages()[0]??await ctx.newPage();
 page.on('pageerror',e=>{rec.errors.push('page '+String(e));save()});
 page.on('request',r=>{if(!r.url().startsWith(origin+'/')&&!/^(blob|data):/.test(r.url())){rec.errors.push('external '+r.url());save()}});
 page.on('requestfailed',r=>{rec.errors.push('request '+r.url()+' '+r.failure()?.errorText);save()});
 page.on('console',e=>{const x=e.text();if(x.startsWith('VC_VIEWPORT_3D_PROBE ')||x.startsWith('VC_SAFE_VIEWPORT_RECOVERY ')||x.startsWith('VC_NATIVE_PRE_CAMERA_')){rec.markers.push({stage:rec.stage,raw:x});save()}if(e.type()==='error'){rec.errors.push('console '+x);save()}});
 await page.goto(origin+'/index.html',{waitUntil:'domcontentloaded'});
 const stores=()=>page.evaluate(async()=>({ls:Object.fromEntries(Object.keys(localStorage).sort().map(k=>[k,localStorage.getItem(k)])),ss:Object.fromEntries(Object.keys(sessionStorage).sort().map(k=>[k,sessionStorage.getItem(k)])),db:typeof indexedDB.databases==='function'?(await indexedDB.databases()).map(x=>({name:x.name,version:x.version})).sort((a,b)=>a.name.localeCompare(b.name)):null}));
 let prior=null;
 const cdp=await ctx.newCDPSession(page);const expected={viewport:[844,390],dpr:3,canvas:[2532,1170],rect:[0,0,844,390],visible:'visible'};
 const geom=async()=>{const r=await cdp.send('Runtime.evaluate',{expression:"(()=>{const q=document.querySelector('#canvas'),r=q?.getBoundingClientRect();return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:document.visibilityState};})()",returnByValue:true});A(!r.exceptionDetails);return r.result.value};
 const eq=g=>JSON.stringify(g)===JSON.stringify(expected);
 const grab=async()=>Buffer.from((await cdp.send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false})).data,'base64');
 function capture(name,raw,kind){fs.writeFileSync(path.join(out,name+'.png'),raw,{flag:'wx'});rec.screenshots.push({file:name+'.png',sha256:H(raw),bytes:raw.length,kind,unmodified:true});save()}
 for(const id of ['primary','civic','crossroads','new'+count,'variantTimber'+count]){const a=anchors.find(x=>x.id===id);A(a);rec.stage=id;save();let did=false,last=null;
  const deadline=Date.now()+120000;while(Date.now()<deadline&&!did){const before=await geom();if(!eq(before)){await page.waitForTimeout(500);continue}const raw=await grab(),at=Date.now(),after=await geom();last=raw;if(!eq(after)||!matches(cssPng(raw),a)){await page.waitForTimeout(450);continue}
   if(id==='primary'&&prior===null){prior=await stores();rec.initialStorage=prior;check(Object.keys(prior.ls).length===0&&Object.keys(prior.ss).length===0,'actual fresh disposable origin no save opened');continue}
   const age=Date.now()-at;if(age<0||age>10000){await page.waitForTimeout(300);continue}
   const [x,y]=a.point;await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,radiusX:1,radiusY:1,force:1,id:0}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});capture('anchor-'+id,raw,'actual exact prior visual witness before real raw touch');rec.checks.push({name:'actual matched anchor '+id,ok:true,age_ms:age,point:[x,y]});save();did=true;
  }if(!did){if(last)capture('HOLD-anchor-'+id,last,'genuine unresolved label; no tap');throw Error('HOLD exact old visual anchor '+id)}
 }
 rec.stage='first-active-snapshot';save();
 await page.waitForFunction(()=>window.__NativeCountProbe?.latest?.active,null,{timeout:120000});
 const raw=await page.evaluate(()=>{const q=window.__NativeCountProbe,s=q.latest;return {state:{...s,terrain:Object.fromEntries(Object.entries(s.terrain).filter(([k])=>!['current','known','explored'].includes(k)))},attached:q.attached,errors:q.errors,replies:q.replies.length,samples:q.sampleCount,hostProfile:ValleyCrownRenderBridge.native_viewport_3d_profile};});
 const s=raw.state;const bytes=Buffer.from(JSON.stringify(s)+'\n');fs.writeFileSync(path.join(out,'actual-native-snapshot.json'),bytes);rec.snapshot={sha256:H(bytes),bytes:bytes.length,session:s.session,tick:s.tick,sequence:s.sequence,attached:raw.attached,errors:raw.errors,replies:raw.replies};save();capture('actual-native-opening',await grab(),'actual native-only count viewport (may be blank 3D pre-load; no new-engine image claim)');
 const end=await stores();rec.finalStorage=end;rec.actual_saves_unmodified=JSON.stringify(prior.ls)===JSON.stringify(end.ls)&&JSON.stringify(prior.ss)===JSON.stringify(end.ss)&&JSON.stringify(prior.db)===JSON.stringify(end.db);save();
 // Raw state captured first even if current PCK does not contain explicit count profile.
 check(raw.attached===1&&!raw.errors.length&&raw.replies===0&&s.active&&s.lineage===3&&s.seat===0&&s.hud.lifecycle_state==='battle'&&s.input_allowed,'actual typed opening and passive bridge, no model requests');
 rec.actual_native_opening=true;save();
 const T=await import(pathToFileURL(path.join(D,'actual-topology.mjs'))),U=await import(pathToFileURL(path.join(D,'current-terrain-authority.mjs')));
 const terrain=T.actualTerrain(s,count),a=U.validateCountAwareArt(s,count);
 const geo=T.buildKnownGeometry(terrain);rec.authority={count,inside:terrain.known.reduce((n,k)=>n+(k!==255),0),known:terrain.knownCells,current:terrain.currentCells,triangles:geo.triangles,shader:s.terrain_art_current.source_shader_sha,artCounts:a.counts,noncurrent:a.noncurrent,hex_rejected3:a.rejected3,hex_rejected6:a.rejected6};save();
 const current=c=>Array.isArray(c)&&c.length===2&&(()=>{let i=T.cellIndex(terrain,...c);return i>=0&&terrain.current[i]&&terrain.explored[i]&&[1,2,3].includes(terrain.known[i])})();
 check(['actors','sites','stocks','keeps','flags'].every(k=>s[k].every(e=>current(e.cell))),'visible actual entity anchors only');
 check(s.settlement_authority?.eligible&&s.nonwood_stock_art_current?.schema==='vc-r210-current-nonwood-stock-art/1'&&Array.isArray(s.nonwood_stock_art_current.rows)&&s.nonwood_stock_art_current.rows.length>0&&s.nonwood_stock_art_current.rows.every(r=>r.cells.every(current)),'actual native nonwood sprite-source rows and current masks (no sprite render claim)');
 rec.nonwood={rows:s.nonwood_stock_art_current.rows.length,kinds:[...new Set(s.nonwood_stock_art_current.rows.map(r=>r.kind))],cells:s.nonwood_stock_art_current.rows.reduce((n,r)=>n+r.cells.length,0)};save();
 const n=s.native_viewport_recovery, markers=rec.markers.filter(x=>x.raw.startsWith('VC_VIEWPORT_3D_PROBE ')).map(x=>({...x,event:JSON.parse(x.raw.slice('VC_VIEWPORT_3D_PROBE '.length))})).filter(x=>x.event.stage==='before_native_world_rebuild');
 const m=markers[0], identity=m?.raw.match(/"model_id":(-?(?:0|[1-9][0-9]*))(?=[,}])/g);
 check(markers.length===1&&m.stage==='variantTimber'+count&&m.event.actual_disable_3d===true&&m.event.saved_disable_3d===false&&identity?.length===1&&n?.profile===raw.hostProfile&&n.profile===rec.native_profile&&n.actual_viewport_disable_3d===true&&n.hold===false&&n.actual_model_identity===identity[0].split(':')[1]&&!s.native_draw_budget,'actual native count safe pre-world viewport lease and exact signed model, no late cull');
 check(rec.actual_saves_unmodified&&prior.db!==null,'actual observed isolated web storage keys/values and IndexedDB catalogue unchanged; no save action (not full IDB byte audit)');check(!rec.errors.length,'no browser or network errors');
 rec.complete=true;rec.qualified_count=true;rec.actual_published=false;save();
 }catch(e){rec.errors.push(String(e));rec.complete=false;try{const page=ctx?.pages()[0];if(page&&!page.isClosed()){const b=await page.screenshot({scale:'css',timeout:45000});fs.writeFileSync(path.join(out,'HOLD-terminal-actual.png'),b,{flag:'wx'});rec.screenshots.push({file:'HOLD-terminal-actual.png',sha256:H(b),bytes:b.length,kind:'actual terminal diagnostic not count qualification',unmodified:true})}}catch(x){rec.errors.push('terminal '+String(x))}save();console.error(e);process.exitCode=1;}
 finally{if(ctx)await ctx.close();await new Promise(r=>server.close(r));}})();
