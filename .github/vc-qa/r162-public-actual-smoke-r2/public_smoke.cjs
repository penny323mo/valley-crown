'use strict';
// Exact live immutable Pages route only. Fresh disposable QA profile, actual raw touch. No user save, no game hooks or mocks.
const fs=require('node:fs'),p=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),os=require('node:os'),{PNG}=require('pngjs'),{chromium}=require('playwright'),{inspectVersion}=require('./crossroads-slot-inspect.cjs');
const H=b=>crypto.createHash('sha256').update(b).digest('hex'),J=f=>JSON.parse(fs.readFileSync(f,'utf8')),eq=assert.deepEqual,wait=ms=>new Promise(r=>setTimeout(r,ms));
assert(process.argv.length===5);const pinPath=p.resolve(process.argv[2]),out=p.resolve(process.argv[3]),pin=J(pinPath),expected=J(p.join(__dirname,'expected.json')),anchors=J(p.join(__dirname,'anchors.json')),W=844,Ht=390,DPR=3,n=+process.argv[4];assert([2,4,6].includes(n));
assert(H(fs.readFileSync(p.join(__dirname,'expected.json')))==='e1cf005827a572d771ed56badc6b71ae9840b2e4068032eccbf893a8c78a4455');assert(H(fs.readFileSync(p.join(__dirname,'anchors.json')))==='319090eaa1030555eec45e2b203b4da5e43507f85e732e7e43219c530afd17ee');
for(const [k,v] of Object.entries(expected))eq(pin[k],v);
assert(pin.actual_publication_verified===true&&pin.browser_verified===false&&pin.exact_prior389_preserved===true&&pin.pages_run>0&&pin.pages_public_readback_job>0&&pin.pages_artifact>0);
assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true,mode:0o700});
const chrome=p.resolve(process.env.VC_CHROME);assert.equal(H(fs.readFileSync(chrome)),'051958040909e20447c5eecd2309516b6004ff2581da5827a8d5d0024f26ce1a');
for(const [name,ver] of Object.entries({playwright:'1.62.1','playwright-core':'1.62.1',pngjs:'7.0.0'}))assert.equal(require(name+'/package.json').version,ver);
const O=pin.origin,route=pin.public_url,raw=pin.raw_url,loader=pin.loader_url,manifest=pin.manifest.url,wasm=O+pin.engine_base+'.wasm',keys={3:'valley-crown.realm.session.civic-crossroads-timber.v1.'+n};
assert.equal(loader,O+'/valley-crown/shared/'+pin.loader_sha256.slice(0,16)+'.js');
const allowed=new Map([[route,{bytes:pin.launcher_bytes,sha256:pin.launcher_sha256,content:'text/html'}],[loader,{bytes:pin.loader_bytes,sha256:pin.loader_sha256,content:'application/javascript'}],[raw,{...pin.pack,content:'application/octet-stream'}],[manifest,{...pin.manifest,content:'text/plain'}],...Object.entries(pin.engine).map(([k,v])=>[O+pin.engine_base+k,{...v,content:k==='.wasm'?'application/wasm':'application/javascript'}])]);
const temp=fs.mkdtempSync(p.join(os.tmpdir(),'vc-r162-public-fresh-')),profile=p.join(temp,'profile');fs.mkdirSync(profile,{mode:0o700});
const env={...process.env};for(const k of ['HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR','TMPDIR']){env[k]=p.join(temp,k);fs.mkdirSync(env[k],{mode:0o700})}
const rr={scope:'R162 exact live public immutable fresh Timber V3 selected count 2/4/6 New Cancel Save cold Continue Resume second Save. No paid/physical/full match claim.',count:n,mode:'public-single',sourceCommit:pin.source_commit,sourceTree:pin.source_tree,route,pack:pin.pack,tag:pin.tag,actualDeploymentPinSha256:H(fs.readFileSync(pinPath)),anchorsSha256:H(fs.readFileSync(p.join(__dirname,'anchors.json'))),profileMode:'fresh-disposable-no-seed',environment:{node:process.version,platform:process.platform,arch:process.arch,viewport:[W,Ht],dpr:DPR,chromiumBinarySha256:H(fs.readFileSync(chrome))},errors:[],requests:[],responses:[],expectedAbortReports:[],browserNativeReadback:[],actions:[],shots:[],storage:[],captureAttempts:[],fieldCaptures:[],coldClosures:[],activeArtifacts:[],networkVerifiedGenerations:[],coreComplete:false,publicSaveClaim:false,paidUIClaim:false,physicalIphoneClaim:false};
const save=()=>fs.writeFileSync(p.join(out,'receipt.json'),JSON.stringify(rr,null,2)+'\n');save();
let context,page,cdpSession=null,generation=0,seq=0,pending=[];
const fail=(type,text,url)=>{rr.errors.push({type,text:String(text),url});save();};
function contentOK(url,ct){const v=allowed.get(url);return ct===v.content||(v.content==='application/javascript'&&ct==='text/javascript')||(url===raw&&ct==='application/x-godot-pack')||(url===manifest&&ct==='application/json')}
function response(r,g){
 const u=r.url();if(!allowed.has(u))return;const v=allowed.get(u),row={generation:g,url:u,status:r.status(),headers:r.headers(),fromServiceWorker:r.fromServiceWorker(),method:r.request().method()};rr.responses.push(row);save();
 pending.push((async()=>{try{
  assert.equal(row.status,200);assert(!row.fromServiceWorker&&!r.request().redirectedFrom()&&row.method==='GET');assert(contentOK(u,row.headers['content-type']?.split(';')[0]));
  if([raw,manifest].includes(u)){assert.equal(row.headers['access-control-allow-origin'],'*');const h=await r.request().allHeaders();assert.equal(h.origin,O);assert(!h.cookie&&!h.referer&&!h.authorization);row.anonymousCors=true;}
  if([raw,wasm].includes(u)){row.originalMetadataVerified=true;}
  else{const b=await r.body();assert.equal(b.length,v.bytes);assert.equal(H(b),v.sha256);row.bytes=b.length;row.sha256=H(b);row.verified=true;}
 }catch(e){row.verificationError=String(e);fail('response-integrity',e,u);}finally{save()}})());
}
async function verifyNetwork(g){
 await Promise.all(pending);eq(rr.errors,[]);
 for(const u of allowed.keys()){if(u===manifest)continue;assert(rr.responses.some(x=>x.generation===g&&x.url===u&&(x.verified||x.originalMetadataVerified)),u);}
 for(const url of [raw,wasm,manifest]){
  const actual=await page.evaluate(async({url,cors})=>{const r=await fetch(url,{mode:cors?'cors':'same-origin',credentials:cors?'omit':'same-origin',redirect:'error',cache:'no-store',referrerPolicy:cors?'no-referrer':'same-origin'});const b=await r.arrayBuffer();const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');return {url:r.url,status:r.status,type:r.type,contentType:r.headers.get('content-type')?.split(';')[0],bytes:b.byteLength,sha256:hash,secure:isSecureContext};},{url,cors:url!==wasm});
  const v=allowed.get(url);assert(actual.url===url&&actual.status===200&&actual.secure&&actual.type===(url===wasm?'basic':'cors')&&actual.bytes===v.bytes&&actual.sha256===v.sha256&&contentOK(url,actual.contentType),url);rr.browserNativeReadback.push({generation:g,...actual});save();
 }
 await Promise.all(pending);assert(rr.responses.some(x=>x.generation===g&&x.url===raw&&x.anonymousCors));assert(rr.responses.some(x=>x.generation===g&&x.url===manifest&&x.anonymousCors&&x.verified));eq(rr.errors,[]);rr.networkVerifiedGenerations.push(g);save();
}
async function storage(label,want=null,hasSlot=false){const state=await page.evaluate(async()=>({secure:isSecureContext,local:Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage),idb:(await indexedDB.databases()).map(x=>x.name),observer:Object.keys(window).filter(k=>/webqa|observer/i.test(k)&&/valley|realm|team|campaign/i.test(k))}));assert(state.secure);eq(Object.keys(state.local).sort(),hasSlot?[keys[3]]:[]);eq(state.session,[]);eq(state.idb,[]);eq(state.observer,[]);
 const actual={};if(hasSlot){const text=state.local[keys[3]];actual[3]=inspectVersion(text,n,3);assert.throws(()=>inspectVersion(text,n,2));assert.throws(()=>inspectVersion(text,n,1),'mutual version rejection');if(want!==null)assert.equal(H(text),want,'exact version bytes preserved');}
 rr.storage.push({label,versions:actual,sessionEmpty:true,indexedDBEmpty:true,otherKeys:[],observerEmpty:true,secure:true,generation});save();return actual;
}
async function retainActualTransport(label,typed){const raw=await page.evaluate(k=>localStorage.getItem(k),keys[3]);assert.equal(H(raw),typed.storageSha256);assert.equal(Buffer.byteLength(raw),typed.storageBytes);const name='actual-fresh-v3-'+label+'.transport.json';fs.writeFileSync(p.join(out,name),raw,{flag:'wx'});rr.actualTransport??=[];rr.actualTransport.push({label,file:name,bytes:Buffer.byteLength(raw),sha256:H(raw),ticks:typed.ticks});save();}
async function geometryRaw(){return page.evaluate(()=>{const q=document.querySelector('#canvas'),r=q?.getBoundingClientRect();return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:document.visibilityState};});}
const REQUIRED_GEOMETRY={viewport:[844,390],dpr:3,canvas:[2532,1170],rect:[0,0,844,390],visible:'visible'};
function exactGeometry(d){eq(d,REQUIRED_GEOMETRY,'HOLD actual DPR/CSS/backing geometry changed');return d;}
async function geometry(){return exactGeometry(await geometryRaw());}
function match(im,a){return a.crops.map(v=>{const b=Buffer.from(v.pngBase64,'base64');assert.equal(H(b),v.sha256);const ref=PNG.sync.read(b),[l,t,r,bt]=v.rect;eq([ref.width,ref.height],[r-l,bt-t]);let s=0,n=0,big=0;for(let y=t;y<bt;y++)for(let x=l;x<r;x++){let d=0,i=(y*im.width+x)*4,j=((y-t)*ref.width+x-l)*4;for(let k=0;k<3;k++)d+=Math.abs(im.data[i+k]-ref.data[j+k]);s+=d;n++;big+=d/3>22?1:0;}let mean=s/(n*3),large=big/n;return {rect:v.rect,meanAbs:mean,fractionOver22:large,pass:mean<=(a.kind==='web'?6:12)&&large<=(a.kind==='web'?.08:.18)};});}
const PLAYWRIGHT_CAPTURE_TIMEOUT_MS=45000,DIRECT_CAPTURE_TIMEOUT_MS=90000;
let captureSequence=0;
const cdpCaptureParameters={format:'png',fromSurface:true,captureBeyondViewport:false,optimizeForSpeed:true};
// No clip, no temporary viewport or scale, no emulation override. Persistent session
// attached only once upon first true Playwright timeout. Do not detach until browser
// context closes. If actual DPR or backing changes, fail closed immediately.
function cssImage(raw){
 const src=PNG.sync.read(raw);
 if(src.width===W&&src.height===Ht)return {bytes:raw,method:'CDP-direct-css-identity',dimensions:[src.width,src.height]};
 eq([src.width,src.height],[W*3,Ht*3],'HOLD unexpected actual compositor PNG size');
 const out=new PNG({width:W,height:Ht});
 for(let y=0;y<Ht;y++)for(let x=0;x<W;x++){const t=(y*W+x)*4;for(let k=0;k<4;k++){let sum=0;for(let v=0;v<3;v++)for(let u=0;u<3;u++)sum+=src.data[((y*3+v)*src.width+x*3+u)*4+k];out.data[t+k]=Math.floor((sum+4)/9);}}
 return {bytes:PNG.sync.write(out),method:'CDP-backing-3x3-box-average-round-nearest',dimensions:[src.width,src.height]};
}
async function timed(fn,budget){
 let timer;try{return await Promise.race([fn(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Object.assign(Error('bounded direct CDP screenshot timeout'),{name:'CaptureTimeout'})),budget)})]);}finally{clearTimeout(timer)}
}
function preserveHold(row,raw){
 if(!raw)return;const name='geometry-or-capture-HOLD-'+row.generation+'-'+row.captureId+'-'+row.attempt+'.png';
 fs.writeFileSync(p.join(out,name),raw,{flag:'wx'});const im=PNG.sync.read(raw);Object.assign(row,{rawFile:name,rawSha256:H(raw),rawBytes:raw.length,rawDimensions:[im.width,im.height],notUsedForTouch:true});save();
}
async function capture(id,deadline){
 const serial=++captureSequence;
 for(let attempt=1;attempt<=2;attempt++){
  assert.equal(rr.errors.length,0);const backend=attempt===1?'Playwright.page.screenshot':'CDP.Page.captureScreenshot-persistent-no-clip';
  const budget=Math.min(attempt===1?PLAYWRIGHT_CAPTURE_TIMEOUT_MS:DIRECT_CAPTURE_TIMEOUT_MS,deadline-Date.now());assert(budget>=1000,'HOLD capture deadline exhausted: '+id);
  const params=attempt===1?{scale:'css',animations:'allow',timeout:budget}:cdpCaptureParameters;
  const row={captureId:serial,id,generation,attempt,timeoutMs:budget,beganMs:Date.now(),backend,parameters:params};rr.captureAttempts.push(row);save();let raw=null;
  try{
   row.geometryBeforeBeganMs=Date.now();row.geometryBefore=await geometryRaw();row.geometryBeforeEndedMs=Date.now();save();exactGeometry(row.geometryBefore);
   if(attempt===1){raw=await page.screenshot(params);}
   else{
    const response=await timed(async()=>{
     if(!cdpSession){cdpSession=await context.newCDPSession(page);row.geometryAfterSessionAttach=await geometryRaw();save();exactGeometry(row.geometryAfterSessionAttach);}
     else{row.geometryExistingSession=await geometryRaw();save();exactGeometry(row.geometryExistingSession);}
     return cdpSession.send('Page.captureScreenshot',cdpCaptureParameters);
    },budget);
    raw=Buffer.from(response.data,'base64');
   }
   const capturedAtMs=Date.now();row.geometryAfterBeganMs=Date.now();row.geometryAfter=await geometryRaw();row.geometryAfterEndedMs=Date.now();save();exactGeometry(row.geometryAfter);
   let c;
   if(attempt===1){
    const png=PNG.sync.read(raw);eq([png.width,png.height],[W,Ht]);c={bytes:raw,method:'Playwright-actual-css-identity',dimensions:[png.width,png.height]};
   }else{c=cssImage(raw);}
   let rawFile=null;
   if(c.method==='CDP-backing-3x3-box-average-round-nearest'){rawFile='backing-'+generation+'-'+serial+'-'+attempt+'.png';fs.writeFileSync(p.join(out,rawFile),raw,{flag:'wx'});}
   Object.assign(row,{endedMs:Date.now(),capturedAtMs,status:'captured',sha256:H(c.bytes),rawSha256:H(raw),rawBytes:raw.length,rawFile,rawDimensions:c.dimensions,outputDimensions:[W,Ht],conversion:c.method});save();
   return {bytes:c.bytes,captureId:serial,capturedAtMs,backend,rawSha256:H(raw),rawFile,rawDimensions:c.dimensions,conversion:c.method,geometryAfter:row.geometryAfter,geometryAfterBeganMs:row.geometryAfterBeganMs,geometryAfterEndedMs:row.geometryAfterEndedMs,captureEndedMs:row.endedMs};
  }catch(e){
   const isTimeout=e.name==='CaptureTimeout'||(e.name==='TimeoutError'&&String(e).includes('page.screenshot'));
   row.endedMs=Date.now();row.status=isTimeout?'timeout':'error';row.error=String(e);preserveHold(row,raw);save();
   if(!isTimeout||attempt===2||Date.now()+1000>=deadline)throw e;
   // A genuine timeout is the only reason to try direct CDP. Geometry is read
   // again before attaching, after attachment and after capture. No auto-repair.
   await wait(750);
  }
 }
 throw Error('HOLD bounded capture exhausted: '+id);
}
async function shot(label,c,m,anchorId){
 const b=c.bytes,im=PNG.sync.read(b);eq([im.width,im.height],[W,Ht]);const name=String(++seq).padStart(2,'0')+'-'+label+'.png';fs.writeFileSync(p.join(out,name),b,{flag:'wx'});
 const row={file:name,sha256:H(b),geometry:exactGeometry(c.geometryAfter),geometrySource:"same-capture-exact-post-RPC",geometryAfterBeganMs:c.geometryAfterBeganMs,geometryAfterEndedMs:c.geometryAfterEndedMs,captureEndedMs:c.captureEndedMs,shotPreparedAtMs:Date.now(),measurements:m,generation,anchorId,captureId:c.captureId,capturedAtMs:c.capturedAtMs,backend:c.backend,rawSha256:c.rawSha256,rawFile:c.rawFile,rawDimensions:c.rawDimensions,conversion:c.conversion};rr.shots.push(row);save();return row;
}
async function anchor(id,timeout=300000,label=id){
 const a=anchors.find(x=>x.id===id);let c,m;const deadline=Date.now()+timeout;
 if(!a){c=await capture('unreviewed-'+id,deadline);await shot('HOLD-unreviewed-'+label,c,[],null);throw Error('HOLD actual screenshot retained for independently reviewed '+id+' anchor; no raw tap');}
 for(;Date.now()<deadline;){
  assert.equal(rr.errors.length,0);c=await capture(id,deadline);m=match(PNG.sync.read(c.bytes),a);
  if(m.every(q=>q.pass))return shot(label,c,m,id);await wait(750);
 }
 if(c)await shot('HOLD-'+label,c,m,id);throw Error('HOLD actual visual anchors failed: '+id);
}
async function touch(id,verifiedCapture=null){
 const a=anchors.find(x=>x.id===id);let q=verifiedCapture||await anchor(id);
 const current=()=>{assert(q.anchorId===id&&q.generation===generation&&q.measurements.every(x=>x.pass));assert(q===rr.shots[rr.shots.length-1]);};current();
 const [l,t,r,bt]=a.buttonRect,[x,y]=a.point;assert(r-l>=44&&bt-t>=44&&x>=l&&x<r&&y>=t&&y<bt&&l>=0&&r<=W&&t>=0&&bt<=Ht);
 // Never tap an old capture. At most two fresh genuine replacement captures.
 for(let retry=0;;retry++){
  const age=Date.now()-q.capturedAtMs;assert(age>=0,'HOLD invalid capture timestamp');
  if(age<=10000)break;
  assert(retry<2,'HOLD stale pre-click capture after two bounded fresh re-anchors');
  const stale=q;rr.staleCaptureSuperseded??=[];
  const row={id,generation,ordinal:retry+1,staleFile:stale.file,staleSha256:stale.sha256,staleCaptureId:stale.captureId,observedAgeMs:age,staleNeverTapped:true};
  rr.staleCaptureSuperseded.push(row);save();
  q=await anchor(id,300000,id+'-fresh-recapture-'+(retry+1));current();
  row.replacementFile=q.file;row.replacementSha256=q.sha256;row.replacementCaptureId=q.captureId;row.replacementCapturedAtMs=q.capturedAtMs;
  assert(q.captureId>stale.captureId&&q.capturedAtMs>stale.capturedAtMs);
  // Field evidence points to fresh actual frame; stale opening remains in shots and supersession chain.
  const f=rr.fieldCaptures.find(v=>v.file===stale.file);
  if(f){f.file=q.file;f.sha256=q.sha256;f.captureId=q.captureId;f.capturedAtMs=q.capturedAtMs;f.generation=q.generation;}
  save();
 }
 const action={id,point:a.point,rect:a.buttonRect,currentActualScreenshot:q.file,currentActualSha256:q.sha256,reference:a.source,referenceScreenshotSha256:a.sourceSha256,captureId:q.captureId,capturedAtMs:q.capturedAtMs,tappedAtMs:Date.now()};
 assert(action.tappedAtMs>=q.capturedAtMs&&action.tappedAtMs-q.capturedAtMs<=10000,'HOLD stale pre-click capture');
 await page.touchscreen.tap(...a.point);action.rawTouchReturnedAtMs=Date.now();rr.actions.push(action);save();await wait(150);
}
async function launch(){
 generation++;const g=generation;pending=[];rr.activeArtifacts.push({generation:g,sourceCommit:pin.source_commit,pckSha256:pin.pack.sha256});save();
 context=await chromium.launchPersistentContext(profile,{executablePath:chrome,timeout:90000,headless:true,env,viewport:{width:W,height:Ht},isMobile:true,hasTouch:true,deviceScaleFactor:DPR,serviceWorkers:'block',args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disk-cache-size=1048576','--media-cache-size=1048576']});
 page=context.pages()[0]||await context.newPage();cdpSession=null;const networkCDP=await context.newCDPSession(page);await networkCDP.send('Network.enable');await networkCDP.send('Network.setCacheDisabled',{cacheDisabled:true});
 page.on('pageerror',e=>fail('pageerror',e));page.on('crash',()=>fail('crash','browser crashed'));page.on('dialog',d=>{fail('dialog','unexpected dialog');void d.dismiss()});page.on('console',m=>{if(m.type()==='error'||/SCRIPT ERROR|SHADER ERROR|shader compilation failed|webgl.*invalid/i.test(m.text()))fail('console',m.text())});
 page.on('request',r=>{const u=r.url();rr.requests.push({generation:g,url:u,method:r.method(),resource:r.resourceType()});if(!allowed.has(u)&&!u.startsWith('blob:')&&!u.startsWith('data:')&&u!==O+'/favicon.ico')fail('unexpected-request','unapproved public URL',u);save();});
 page.on('response',r=>response(r,g));page.on('requestfailed',r=>{if(allowed.has(r.url())){const q={generation:g,url:r.url(),error:r.failure()?.errorText};if(q.error==='net::ERR_ABORTED'&&[raw,wasm].includes(q.url)){rr.expectedAbortReports.push(q);save();}else fail('requestfailed',q.error,q.url);}});
 await page.goto(route,{waitUntil:'domcontentloaded',timeout:120000});assert.equal(page.url(),route);await page.waitForFunction(()=>!document.querySelector('#status'),null,{timeout:300000,polling:500});
 rr.environment.browserUA=await page.evaluate(()=>navigator.userAgent);await geometry();await verifyNetwork(g);
}
async function field(label){const q=await anchor('pause'+n,300000,label);rr.fieldCaptures.push({label,file:q.file,sha256:q.sha256,captureId:q.captureId,capturedAtMs:q.capturedAtMs,generation});save();return q;}
async function awaitNew(){await page.waitForFunction(k=>!!localStorage.getItem(k),keys[3],{timeout:300000,polling:1000});}
async function navigation(mode){await touch('primary');await touch('civic');await touch('crossroads');await touch(mode+n);}
async function closeCold(){await Promise.all(pending);eq(rr.errors,[]);await context.close();context=null;cdpSession=null;rr.coldClosures.push({generation});save();}
(async()=>{try{
 await launch();await storage('before actual public V3 New');await navigation('new');await touch('variantTimber'+n);const opening=await field('fresh-v3-opening-pause');
 await touch('pause'+n,opening);await touch('saveFresh'+n);await touch('cancel'+n);await anchor('resume'+n);await storage('actual public Cancel preserved empty slot');
 await touch('saveFresh'+n);await touch('confirm'+n);await awaitNew();await anchor('resume'+n,300000);const v3=(await storage('first actual public V3 confirmed save',null,true))[3];assert(v3.ticks>0&&v3.version===3&&v3.layoutVariant==='crossroads_timber_frontier');await retainActualTransport('first',v3);
 await closeCold();await launch();await storage('cold public before Continue',v3.storageSha256,true);
 await navigation('continueSingle');await anchor('resume'+n,300000);await storage('cold actual public V3 Continue paused exact',v3.storageSha256,true);
 await touch('resume'+n);await field('actual-v3-resumed-field');await wait(2500);await touch('pause'+n);await touch('save'+n);await touch('confirm'+n);
 const until=Date.now()+300000;let second;while(Date.now()<until){try{second=(await storage('actual public V3 second save observation',null,true))[3];if(second.ticks>v3.ticks)break;}catch(e){if(Date.now()+1000>=until)throw e;}await wait(1000);}
 assert(second&&second.version===3&&second.layoutVariant==='crossroads_timber_frontier'&&second.ticks>v3.ticks&&second.storageSha256!==v3.storageSha256,'resumed v3 ticks must advance');await retainActualTransport('second',second);await anchor('resume'+n);await Promise.all(pending);eq(rr.errors,[]);eq(rr.networkVerifiedGenerations,[1,2]);rr.publicSaveClaim=true;rr.coreComplete=true;
 }catch(e){rr.failure=String(e);rr.coreComplete=false;process.exitCode=1;console.error(e);}finally{try{if(context)await context.close();}catch(e){fail('close',e);rr.coreComplete=false;process.exitCode=1;}fs.rmSync(temp,{recursive:true,force:true});rr.endedUtc=new Date().toISOString();rr.actualPublicBrowserVerified=rr.coreComplete&&rr.publicSaveClaim&&rr.networkVerifiedGenerations.length===2&&!rr.errors.length;save();}
})().catch(e=>{console.error(e);process.exitCode=1});
