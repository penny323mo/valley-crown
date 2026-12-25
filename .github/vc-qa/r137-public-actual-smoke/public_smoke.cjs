'use strict';
// Actual immutable production HTTPS route only; fresh disposable browser. No user data, save, game hooks, or mocks.
const fs=require('node:fs'),p=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),os=require('node:os'),{chromium}=require('playwright'),{PNG}=require('pngjs');
const H=b=>crypto.createHash('sha256').update(b).digest('hex'),J=f=>JSON.parse(fs.readFileSync(f,'utf8')),eq=assert.deepEqual,wait=ms=>new Promise(r=>setTimeout(r,ms));
assert(process.argv.length===4);const pinPath=p.resolve(process.argv[2]),out=p.resolve(process.argv[3]),expected=J(p.join(__dirname,'expected.json')),pin=J(pinPath),anchorProof=J(p.join(__dirname,'fresh-anchors.json')),anchors=new Map(anchorProof.anchors.map(x=>[x.id,x]));
assert(H(fs.readFileSync(p.join(__dirname,'expected.json')))==='a55f5bc5cb0217d7022264457a8d591384ab9ed628b8b822b2fc9318aecd4f15');
assert(H(fs.readFileSync(p.join(__dirname,'fresh-anchors.json')))==='11187709bed3f6d8c4cf39d1ef82997124bac367f45683c5e9ab51644386b3e4');
for(const [k,v] of Object.entries(expected))eq(pin[k],v);
assert(pin.actual_publication_verified===true&&pin.browser_verified===false&&pin.exact_prior387_preserved===true);
assert(pin.pages_run>0&&pin.pages_public_readback_job>0&&pin.pages_artifact>0);
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true,mode:0o700});
const chrome=p.resolve(process.env.VC_CHROME);assert.equal(H(fs.readFileSync(chrome)),'051958040909e20447c5eecd2309516b6004ff2581da5827a8d5d0024f26ce1a');
for(const [name,ver] of Object.entries({playwright:'1.62.1','playwright-core':'1.62.1',pngjs:'7.0.0'}))assert.equal(require(name+'/package.json').version,ver);
const W=844,T=390,DPR=3,O=pin.origin,route=pin.public_url,raw=pin.raw_url,loader=pin.loader_url,manifest=pin.manifest.url,wasm=O+pin.engine_base+'.wasm';
assert.equal(loader,O+'/valley-crown/shared/'+pin.loader_sha256.slice(0,16)+'.js');
const allowed=new Map([[route,{bytes:pin.launcher_bytes,sha256:pin.launcher_sha256,content:'text/html'}],[loader,{bytes:pin.loader_bytes,sha256:pin.loader_sha256,content:'application/javascript'}],[raw,{...pin.pack,content:'application/octet-stream'}],[manifest,{...pin.manifest,content:'text/plain'}],...Object.entries(pin.engine).map(([k,v])=>[O+pin.engine_base+k,{...v,content:k==='.wasm'?'application/wasm':'application/javascript'}])]);
const temp=fs.mkdtempSync(p.join(os.tmpdir(),'vc-r137-public-fresh-')),profile=p.join(temp,'profile');fs.mkdirSync(profile,{mode:0o700});
const env={...process.env};for(const k of ['HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR','TMPDIR']){env[k]=p.join(temp,k);fs.mkdirSync(env[k],{mode:0o700})}
const R={scope:'R137 actual public immutable fresh 4P Crossroads New/Pause/Resume raw smoke, no save/cold/paid/physical claim',sourceCommit:pin.source_commit,sourceTree:pin.source_tree,route,pack:pin.pack,tag:pin.tag,actualDeploymentPinSha256:H(fs.readFileSync(pinPath)),anchorsSha256:H(fs.readFileSync(p.join(__dirname,'fresh-anchors.json'))),profileMode:'fresh-disposable-no-seed',environment:{node:process.version,platform:process.platform,arch:process.arch,viewport:[W,T],dpr:DPR,chromiumBinarySha256:H(fs.readFileSync(chrome))},errors:[],requests:[],responses:[],expectedAbortReports:[],browserNativeReadback:[],actions:[],shots:[],storage:[],captureAttempts:[],networkVerified:false,openingPauseVerified:false,resumeVerified:false,coreComplete:false,publicSaveClaim:false,paidUIClaim:false,physicalIphoneClaim:false};
const save=()=>fs.writeFileSync(p.join(out,'receipt.json'),JSON.stringify(R,null,2)+'\n');save();
let c,page,serial=0,capId=0,pending=[];
const fail=(type,text,url)=>{R.errors.push({type,text:String(text),url});save();};
function contentOK(url,ct){const v=allowed.get(url);return ct===v.content||(v.content==='application/javascript'&&ct==='text/javascript')||(url===raw&&ct==='application/x-godot-pack')||(url===manifest&&ct==='application/json')}
function response(r){
 const u=r.url();if(!allowed.has(u))return;const v=allowed.get(u),row={url:u,status:r.status(),headers:r.headers(),fromServiceWorker:r.fromServiceWorker(),method:r.request().method()};R.responses.push(row);save();
 pending.push((async()=>{try{
  assert.equal(row.status,200);assert(!row.fromServiceWorker&&!r.request().redirectedFrom()&&row.method==='GET');assert(contentOK(u,row.headers['content-type']?.split(';')[0]));
  if([raw,manifest].includes(u)){assert.equal(row.headers['access-control-allow-origin'],'*');const h=await r.request().allHeaders();assert.equal(h.origin,O);assert(!h.cookie&&!h.referer&&!h.authorization);row.anonymousCors=true;}
  if([raw,wasm].includes(u)){row.originalMetadataVerified=true;}
  else{const b=await r.body();assert.equal(b.length,v.bytes);assert.equal(H(b),v.sha256);row.bytes=b.length;row.sha256=H(b);row.verified=true;}
 }catch(e){row.verificationError=String(e);fail('response-integrity',e,u);}finally{save()}})());
}
async function verifyNetwork(){
 await Promise.all(pending);eq(R.errors,[]);
 for(const u of allowed.keys()){if(u===manifest)continue;assert(R.responses.some(x=>x.url===u&&(x.verified||x.originalMetadataVerified)),u);}
 // Browser's real read-only anonymous HTTPS bytes while idle title. No hook or game method.
 for(const url of [raw,wasm,manifest]){
  const actual=await page.evaluate(async({url,cors})=>{const r=await fetch(url,{mode:cors?'cors':'same-origin',credentials:cors?'omit':'same-origin',redirect:'error',cache:'no-store',referrerPolicy:cors?'no-referrer':'same-origin'});const b=await r.arrayBuffer();const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');return {url:r.url,status:r.status,type:r.type,contentType:r.headers.get('content-type')?.split(';')[0],bytes:b.byteLength,sha256:hash,secure:isSecureContext};},{url,cors:url!==wasm});
  const v=allowed.get(url);assert(actual.url===url&&actual.status===200&&actual.secure&&actual.type===(url===wasm?'basic':'cors')&&actual.bytes===v.bytes&&actual.sha256===v.sha256&&contentOK(url,actual.contentType),url);R.browserNativeReadback.push(actual);save();
 }
 await Promise.all(pending);assert(R.responses.some(x=>x.url===raw&&x.anonymousCors));assert(R.responses.some(x=>x.url===manifest&&x.anonymousCors&&x.verified));eq(R.errors,[]);R.networkVerified=true;save();
}
async function state(label){
 const s=await page.evaluate(async()=>{const q=document.querySelector('#canvas'),r=q?.getBoundingClientRect(),b=document.querySelector('#valley-team-status');return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:document.visibilityState,hidden:document.hidden,secure:isSecureContext,local:Object.keys(localStorage).sort(),session:Object.keys(sessionStorage).sort(),idb:(await indexedDB.databases()).map(x=>x.name).sort(),observers:Object.keys(window).filter(k=>/webqa|observer/i.test(k)&&/valley|realm|team|campaign/i.test(k)),phase:b?.dataset.phase??null,text:b?.textContent??null};});
 eq(s.viewport,[W,T]);eq(s.canvas,[W*DPR,T*DPR]);eq(s.rect,[0,0,W,T]);assert(s.dpr===DPR&&s.visible==='visible'&&!s.hidden&&s.secure);for(const k of ['local','session','idb','observers'])eq(s[k],[]);
 R.storage.push({label,local:s.local,session:s.session,indexedDB:s.idb,observers:s.observers});save();return s;
}
function match(im,a){return a.crops.map(v=>{const b=Buffer.from(v.pngBase64,'base64');assert.equal(H(b),v.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=v.rect;eq([ref.width,ref.height],[r-l,bt-t]);let s=0,n=0,big=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*im.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(im.data[i+k]-ref.data[j+k]);s+=d;n++;big+=d/3>22?1:0;}return {rect:v.rect,meanAbs:s/(n*3),fractionOver22:big/n,pass:s/(n*3)<=6&&big/n<=.08};});}
const end=Date.now()+30*60000;
async function capture(id,timeout=180000,label=id){
 const a=anchors.get(id);assert(a);let retained,m;const deadline=Math.min(end,Date.now()+timeout);
 while(Date.now()<deadline){
  eq(R.errors,[]);let b,cap=++capId,at;
  for(let attempt=1;attempt<=3;attempt++){
   const budget=Math.min(45000,deadline-Date.now());assert(budget>=1000);const item={captureId:cap,id,attempt,timeoutMs:budget,beganMs:Date.now()};R.captureAttempts.push(item);save();
   try{b=await page.screenshot({scale:'css',animations:'allow',timeout:budget});at=Date.now();item.endedMs=at;item.status='captured';item.sha256=H(b);save();break;}catch(e){item.endedMs=Date.now();item.status='timeout';item.error=String(e);save();if(e.name!=='TimeoutError'||!String(e).includes('page.screenshot')||attempt===3||Date.now()+1000>=deadline)throw e;await wait(750);}
  }
  const im=PNG.sync.read(b);eq([im.width,im.height],[W,T]);m=match(im,a);retained={b,m,cap,at};
  if(m.every(x=>x.pass)){const file=String(++serial).padStart(2,'0')+'-'+label+'.png';fs.writeFileSync(p.join(out,file),b,{flag:'wx'});const q={id,label,file,sha256:H(b),captureId:cap,capturedAtMs:at,measurements:m,state:await state(label)};R.shots.push(q);save();return q;}await wait(750);
 }
 if(retained){const file=String(++serial).padStart(2,'0')+'-HOLD-'+label+'.png';fs.writeFileSync(p.join(out,file),retained.b,{flag:'wx'});R.shots.push({id,label,file,sha256:H(retained.b),captureId:retained.cap,capturedAtMs:retained.at,measurements:retained.m});save();}
 throw Error('HOLD exact public control raster mismatch '+id);
}
async function touch(id,q=null){
 const a=anchors.get(id);q=q||await capture(id);assert(q.id===id&&q===R.shots.at(-1)&&q.measurements.every(x=>x.pass));
 const [l,t,r,b]=a.buttonRect,[x,y]=a.point;assert(r-l>=44&&b-t>=44&&0<=l&&r<=W&&0<=t&&b<=T&&l<=x&&x<r&&t<=y&&y<b);
 const at=Date.now();assert(at>=q.capturedAtMs&&at-q.capturedAtMs<=10000,'stale pre-touch screenshot');
 R.actions.push({id,file:q.file,sha256:q.sha256,captureId:q.captureId,capturedAtMs:q.capturedAtMs,tappedAtMs:at,point:a.point,rect:a.buttonRect,referenceScreenshotSha256:a.sourceSha256});save();
 await page.touchscreen.tap(...a.point);await wait(150);
}
(async()=>{try{
 c=await chromium.launchPersistentContext(profile,{executablePath:chrome,timeout:90000,headless:true,env,viewport:{width:W,height:T},isMobile:true,hasTouch:true,deviceScaleFactor:DPR,serviceWorkers:'block',args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disk-cache-size=1048576','--media-cache-size=1048576']});
 page=c.pages()[0]||await c.newPage();const cdp=await c.newCDPSession(page);await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
 page.on('pageerror',e=>fail('pageerror',e));page.on('crash',()=>fail('crash','browser crashed'));page.on('dialog',d=>{fail('dialog','unexpected dialog');void d.dismiss()});page.on('console',m=>{if(m.type()==='error'||/SCRIPT ERROR|SHADER ERROR|shader compilation failed|webgl.*invalid/i.test(m.text()))fail('console',m.text())});
 page.on('request',r=>{const u=r.url();R.requests.push({url:u,method:r.method(),resource:r.resourceType()});if(!allowed.has(u)&&!u.startsWith('blob:')&&!u.startsWith('data:')&&u!==O+'/favicon.ico')fail('unexpected-request','unapproved public URL',u);save();});
 page.on('response',response);page.on('requestfailed',r=>{if(allowed.has(r.url())){const q={url:r.url(),error:r.failure()?.errorText};if(q.error==='net::ERR_ABORTED'&&[raw,wasm].includes(q.url)){R.expectedAbortReports.push(q);save();}else fail('requestfailed',q.error,q.url);}});
 await page.goto(route,{waitUntil:'domcontentloaded',timeout:120000});assert.equal(page.url(),route);await page.waitForFunction(()=>!document.querySelector('#status'),null,{timeout:300000,polling:500});
 R.environment.browserUA=await page.evaluate(()=>navigator.userAgent);await state('initial fresh empty storage');await verifyNetwork();
 await touch('primary');await touch('civic');await touch('crossroads');await touch('new4');
 const opening=await capture('pause',300000,'fresh-opening-pause');await touch('pause',opening);const paused=await capture('resume',300000,'actual-paused-menu');
 R.openingPauseVerified=true;save();await touch('resume',paused);await capture('pause',300000,'actual-resumed-field');R.resumeVerified=true;await state('actual final fresh no-save storage');await Promise.all(pending);eq(R.errors,[]);R.coreComplete=true;
 }catch(e){R.failure=String(e);R.coreComplete=false;process.exitCode=1;}finally{try{if(c)await c.close();}catch(e){fail('close',e);R.coreComplete=false;process.exitCode=1;}fs.rmSync(temp,{recursive:true,force:true});R.endedUtc=new Date().toISOString();R.actualPublicBrowserVerified=R.coreComplete&&R.resumeVerified&&R.openingPauseVerified&&R.networkVerified&&!R.errors.length;save();}
})().catch(e=>{console.error(e);process.exitCode=1});
