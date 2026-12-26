'use strict';
const fs=require('node:fs'),p=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict'),os=require('node:os'),{PNG}=require('pngjs'),{chromium}=require('playwright'),{inspectSave}=require('./civic-pair-slot-inspect.cjs'),{inspectVersion}=require('./crossroads-slot-inspect.cjs');
const H=b=>crypto.createHash('sha256').update(b).digest('hex'),J=f=>JSON.parse(fs.readFileSync(f,'utf8')),eq=assert.deepEqual,wait=ms=>new Promise(r=>setTimeout(r,ms));
const seed=J(p.join(__dirname,'genuine-seed-state.json')),anchors=J(p.join(__dirname,'anchors.json')),config=J(process.argv[2]),sites=p.resolve(process.argv[3]),out=p.resolve(process.argv[4]),n=+process.argv[5],chrome=p.resolve(process.env.VC_CHROME);
const arm=process.argv[6],mode=process.argv[7],width=+process.argv[8];assert(config.matrix.some(r=>r[0]===arm&&r[1]===n&&r[2]===width&&r[3]===mode));assert.equal(config.mode,'fixed-command-table-warm-and-lineage');assert.equal(config.publish,false);assert.equal(config.releaseReady,false);assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});assert.equal(H(fs.readFileSync(chrome)),'051958040909e20447c5eecd2309516b6004ff2581da5827a8d5d0024f26ce1a');
for(const [name,v] of Object.entries({playwright:'1.62.1','playwright-core':'1.62.1',pngjs:'7.0.0'}))assert.equal(require(name+'/package.json').version,v);
assert.equal(config.priorActualReceiptSha256,'8cbef2a83a160e9abe95eae52aec80249e3d14214bee0cda2119e74dca7601fc');assert.equal(config.genuineBrowserPriorSaves.length,2);assert.equal(config.newPin.sourceCommit,'50ac3de6cc1485c355633e787e4d1943082251fa');assert.equal(config.newPin.sourceTree,'090764ff6eaf672d1fe42145887e2b05776671cc');assert(config.newPin.actualPrivateOfficialReferenceOnly && config.newPin.actualOfficialLogExit0Count===269 && config.newPin.candidateNoticeExactBoundedSemantics && /^[a-f0-9]{64}$/.test(config.newPin.pckSha256));
assert.equal(seed.origin,'http://127.0.0.1:46327');assert.equal(seed.slotSha256,'06ef361d633faccac5a66fab11906dec2471b450dd8be3b9232c0f9c57b027b5');
const origin=seed.origin,shell='index-regional-royal.html',keys={1:'valley-crown.realm.session.civic-crossroads-product.v1.'+n,2:'valley-crown.realm.session.civic-crossroads-product.v2.'+n,3:'valley-crown.realm.session.civic-crossroads-timber.v1.'+n},W=width,Ht=width===568?320:390;
let pin,site,audit,allowed,activeVersion;
function useArtifact(){activeVersion=3;assert.equal(arm,'new');pin=config.newPin;site=p.resolve(sites,arm+'/site');audit=J(p.join(site,'../reference-audit.json'));assert.equal(audit.pack.sha256,pin.pckSha256);assert.equal(audit.source_commit,pin.sourceCommit);assert.equal(audit.source_tree,pin.sourceTree);allowed=audit.files;}
const temp=fs.mkdtempSync(p.join(os.tmpdir(),'vc-r149c-discovery-')),profile=p.join(temp,'profile'),db=p.join(profile,'Default/Local Storage/leveldb');
fs.mkdirSync(db,{recursive:true,mode:0o700});
for(const [name,v] of Object.entries(seed.files)){assert(/^(000003\.log|CURRENT|LOCK|LOG|MANIFEST-000001)$/.test(name));const b=Buffer.from(v.base64,'base64');assert.equal(b.length,v.bytes);assert.equal(H(b),v.sha256);fs.writeFileSync(p.join(db,name),b,{flag:'wx'});}
const rr={scope:'Actual fixed R159b private Web warm lifecycle and exact three genuine prior lineage transport; prior anchors are geometry references only, not fixed-source results; no public deployment',arm,variant:mode,mode:config.mode,captureAttempts:[],fieldCaptures:[],count:n,seedReceipt:seed.receiptSha256,actualPins:{old:config.oldPin??null,new:config.newPin},actions:[],shots:[],storage:[],errors:[],network:[],streams:[],expectedAbortReports:[],coreComplete:false,paidUI:'NOT_TESTED: no independently verified actual Crossroads browser command anchor',environment:{node:process.version,platform:process.platform,arch:process.arch,release:os.release(),viewport:[W,Ht],dpr:3,chromiumBinarySha256:H(fs.readFileSync(chrome))}};
const save=()=>fs.writeFileSync(p.join(out,'receipt.json'),JSON.stringify(rr,null,2)+'\n');save();
let generation=0,seq=0,context,page,cdpSession=null;
const server=http.createServer((req,res)=>{const f=new URL(req.url,origin).pathname.slice(1);if(f==='favicon.ico'&&generation===1){res.writeHead(204,{'Cache-Control':'no-store'});res.end();return;}if(f==='__qa_native_seed'&&generation===1){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','Content-Security-Policy':"default-src 'none'"});res.end('<!doctype html><title>isolated native transport seed</title>');return;}if(!Object.hasOwn(allowed,f)){res.writeHead(404).end();return;}const ct={'.html':'text/html; charset=utf-8','.js':'application/javascript','.wasm':'application/wasm','.pck':'application/octet-stream','.png':'image/png'};res.writeHead(200,{'Content-Type':ct[p.extname(f)]||'application/octet-stream','Content-Length':allowed[f].bytes,'Cache-Control':'no-store'});const stream=fs.createReadStream(p.join(site,f));let bytes=0,d=crypto.createHash('sha256'),g=generation;stream.on('data',x=>{bytes+=x.length;d.update(x)});res.once('finish',()=>{rr.streams.push({generation:g,file:f,bytes,sha256:d.digest('hex'),complete:true});save()});stream.pipe(res);});
async function storage(label,expected={}){const state=await page.evaluate(async()=>({local:Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)])),session:Object.keys(sessionStorage),idb:(await indexedDB.databases()).map(x=>x.name),observer:Object.keys(window).filter(k=>/webqa|observer/i.test(k)&&/valley|realm|team|campaign/i.test(k))}));const presence=Object.keys(expected);eq(Object.keys(state.local).sort(),[seed.key,...presence.map(v=>keys[v])].sort());eq(state.session,[]);eq(state.idb,[]);eq(state.observer,[]);const old=state.local[seed.key];assert.equal(H(old),seed.slotSha256);eq(inspectSave(old,4),seed.exactSeed);if(Object.hasOwn(expected,'1'))assert.equal(H(state.local[keys[1]]),config.genuineNativeOldV1.sha256);
 const actual={};for(const ver of presence){const raw=state.local[keys[ver]];actual[ver]=inspectVersion(raw,n,+ver);for(const other of [1,2,3])if(other!==+ver)assert.throws(()=>inspectVersion(raw,n,other),'mutual version rejection');if(expected[ver]!==null)assert.equal(H(raw),expected[ver],'exact version bytes preserved');}
 rr.storage.push({label,oldCivicSha256:H(old),oldCivicBytes:Buffer.byteLength(old),versions:actual,sessionEmpty:true,indexedDBEmpty:true,otherKeys:[]});save();return actual;}
// Archive only exact genuine disposable game transport bytes read from browser storage.
// No re-encoding, fabricated state, writeback or mutation; these are private QA evidence.
async function retainTransport(ver,row){
 const raw=await page.evaluate(k=>localStorage.getItem(k),keys[ver]);
 assert.equal(H(raw),row.storageSha256);assert.equal(Buffer.byteLength(raw),row.storageBytes);eq(inspectVersion(raw,n,ver),row);
 const file='actual-browser-v'+ver+'-resave.transport.json';fs.writeFileSync(p.join(out,file),raw,{flag:'wx'});
 rr.retainedBrowserSaveBytes??=[];rr.retainedBrowserSaveBytes.push({version:ver,file,sha256:H(raw),bytes:Buffer.byteLength(raw),genuineUiSave:true});save();
}

async function geometryRaw(){return page.evaluate(()=>{const q=document.querySelector('#canvas'),r=q?.getBoundingClientRect();return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,canvas:[q?.width,q?.height],rect:[r?.x,r?.y,r?.width,r?.height],visible:document.visibilityState};});}
const REQUIRED_GEOMETRY={viewport:[W,Ht],dpr:3,canvas:[W*3,Ht*3],rect:[0,0,W,Ht],visible:'visible'};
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
   row.geometryBefore=await geometryRaw();save();exactGeometry(row.geometryBefore);
   if(attempt===1){raw=await page.screenshot(params);}
   else{
    const response=await timed(async()=>{
     if(!cdpSession){cdpSession=await context.newCDPSession(page);row.geometryAfterSessionAttach=await geometryRaw();save();exactGeometry(row.geometryAfterSessionAttach);}
     else{row.geometryExistingSession=await geometryRaw();save();exactGeometry(row.geometryExistingSession);}
     return cdpSession.send('Page.captureScreenshot',cdpCaptureParameters);
    },budget);
    raw=Buffer.from(response.data,'base64');
   }
   const capturedAtMs=Date.now();row.geometryAfter=await geometryRaw();save();exactGeometry(row.geometryAfter);
   let c;
   if(attempt===1){
    const png=PNG.sync.read(raw);eq([png.width,png.height],[W,Ht]);c={bytes:raw,method:'Playwright-actual-css-identity',dimensions:[png.width,png.height]};
   }else{c=cssImage(raw);}
   let rawFile=null;
   if(c.method==='CDP-backing-3x3-box-average-round-nearest'){rawFile='backing-'+generation+'-'+serial+'-'+attempt+'.png';fs.writeFileSync(p.join(out,rawFile),raw,{flag:'wx'});}
   Object.assign(row,{endedMs:Date.now(),capturedAtMs,status:'captured',sha256:H(c.bytes),rawSha256:H(raw),rawBytes:raw.length,rawFile,rawDimensions:c.dimensions,outputDimensions:[W,Ht],conversion:c.method});save();
   return {bytes:c.bytes,captureId:serial,capturedAtMs,backend,rawSha256:H(raw),rawFile,rawDimensions:c.dimensions,conversion:c.method,verifiedGeometryAfter:row.geometryAfter};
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
 const row={file:name,sha256:H(b),geometry:exactGeometry(c.verifiedGeometryAfter),measurements:m,generation,anchorId,captureId:c.captureId,capturedAtMs:c.capturedAtMs,backend:c.backend,rawSha256:c.rawSha256,rawFile:c.rawFile,rawDimensions:c.rawDimensions,conversion:c.conversion};rr.shots.push(row);save();return row;
}
async function anchor(id,timeout=300000,label=id){
 const a=anchors.find(x=>x.id===id&&(x.viewport?x.viewport[0]===W:W===844));let c,m;const deadline=Date.now()+timeout;
 if(!a){c=await capture('unreviewed-'+id,deadline);await shot('HOLD-unreviewed-'+label,c,[],null);rr.discoveryHold={anchor:id,actualScreenshot:rr.shots[rr.shots.length-1].file};save();throw Error('HOLD actual screenshot retained for independently reviewed '+id+' anchor; no raw tap');}
 for(;Date.now()<deadline;){
  assert.equal(rr.errors.length,0);c=await capture(id,deadline);m=match(PNG.sync.read(c.bytes),a);
  if(m.every(q=>q.pass))return shot(label,c,m,id);
  await shot('mismatch-'+label+'-'+c.captureId,c,m,id);await wait(750);
 }
 if(c&&!rr.shots.some(x=>x.captureId===c.captureId))await shot('HOLD-'+label,c,m,id);throw Error('HOLD actual visual anchors failed: '+id);
}
async function touch(id,verifiedCapture=null){
 const a=anchors.find(x=>x.id===id&&(x.viewport?x.viewport[0]===W:W===844));let q=verifiedCapture||await anchor(id);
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
async function launch(seedOnly=false){generation++;rr.activeArtifacts??=[];rr.activeArtifacts.push({generation,version:activeVersion,pckSha256:pin.pckSha256,sourceCommit:pin.sourceCommit,fixtureAdmissionOnly:seedOnly,noGameplayLoad:seedOnly});save();const dirs={};for(const k of ['HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR','TMPDIR']){dirs[k]=p.join(temp,k);fs.mkdirSync(dirs[k],{mode:0o700,recursive:true});}
 context=await chromium.launchPersistentContext(profile,{executablePath:chrome,timeout:90000,headless:true,env:{...process.env,...dirs},viewport:{width:W,height:Ht},isMobile:true,hasTouch:true,deviceScaleFactor:3,serviceWorkers:'block',args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disk-cache-size=1048576','--media-cache-size=1048576']});
 page=context.pages()[0]||await context.newPage();cdpSession=null;const g=generation;
 page.on('pageerror',e=>{rr.errors.push(String(e));save()});page.on('crash',()=>{rr.errors.push('crash');save()});page.on('dialog',d=>{rr.errors.push('unexpected dialog');save();void d.dismiss()});page.on('console',m=>{if(m.type()==='error'||/SCRIPT ERROR|SHADER ERROR|shader compilation failed|webgl.*invalid/i.test(m.text()))rr.errors.push(m.text());save()});
 page.on('request',r=>{if(!r.url().startsWith(origin+'/')){rr.errors.push('unexpected request '+r.url());save()}});
 page.on('requestfailed',r=>{const u=r.url();if(u.startsWith(origin+'/')&&/\.(wasm|pck|js|html)$/.test(u)){rr.expectedAbortReports.push({generation:g,url:u,error:r.failure()?.errorText});save()}});
 page.on('response',r=>{const u=r.url();if(u.startsWith(origin+'/')&&/\.(wasm|pck|js|html)$/.test(u)){rr.network.push({generation:g,url:u,status:r.status()});if(r.status()!==200)rr.errors.push('bad response '+u);save()}});
 // Admit only prior exact genuine transports into a disposable same-origin profile once.
 // No later storage mutation except ordinary UI Confirm Save, no fabricated runtime state.
 if(generation===1&&seedOnly){
  assert.equal(mode,'continue');const priorSources=[{version:1,file:'genuine-native-v1-2.json',sha256:config.genuineNativeOldV1.sha256,bytes:config.genuineNativeOldV1.bytes,source:config.genuineNativeOldV1.source},...config.genuineBrowserPriorSaves];
  assert.deepEqual(priorSources.map(x=>x.version),[1,2,3]);
  assert.equal(priorSources[1].sha256,'93d89512aaad3df44a15a182aa3cd7602f0a5b370bab306d2c19236b338b623f');assert.equal(priorSources[2].sha256,'d4e9da21707b4c41ba863b22f21ec3d91d32bd3afd5e5220f9ef6ae9df38ae98');
  await page.goto(origin+'/__qa_native_seed',{waitUntil:'domcontentloaded'});const st=await page.evaluate(()=>Object.fromEntries(Object.entries(localStorage)));eq(Object.keys(st),[seed.key]);assert.equal(H(st[seed.key]),seed.slotSha256);
  rr.admittedPriorGenuineTransport=[];
  for(const v of priorSources){
   const raw=fs.readFileSync(p.join(__dirname,v.file),'utf8');assert.equal(Buffer.byteLength(raw),v.bytes);assert.equal(H(raw),v.sha256);const row=inspectVersion(raw,n,v.version);if(v.version!==1)assert.equal(row.ticks,17);
   for(const wrong of [1,2,3])if(wrong!==v.version)assert.throws(()=>inspectVersion(raw,n,wrong));
   await page.evaluate(([k,v])=>{if(localStorage.getItem(k)!==null)throw Error('slot already present');localStorage.setItem(k,v);},[keys[v.version],raw]);assert.equal(await page.evaluate(k=>localStorage.getItem(k),keys[v.version]),raw);
   rr.admittedPriorGenuineTransport.push({version:v.version,source:v.source,bytes:v.bytes,sha256:v.sha256,verbatim:true,ticks:row.ticks,notNewlyGeneratedInThisRun:true,wasOriginallyNative:v.version===1,priorBrowserGenuineConfirmedSave:v.version!==1});save();
  }
  assert.equal(rr.errors.length,0);return;
 }
 assert(!seedOnly);
 // Actual gameplay launch and all control operations below are read-only observation plus raw touch.
 await page.goto(origin+'/'+shell,{waitUntil:'domcontentloaded',timeout:90000});await page.waitForFunction(()=>!document.querySelector('#status'),null,{timeout:300000,polling:500});
 rr.environment.browserUA=await page.evaluate(()=>navigator.userAgent);
 const resources=await page.evaluate(()=>performance.getEntriesByType('resource').filter(e=>/\.(wasm|pck)$/.test(new URL(e.name).pathname)).map(e=>({url:e.name,encoded:e.encodedBodySize,decoded:e.decodedBodySize})));
 for(const f of ['index.wasm','index.pck','index.js',shell]){const e=allowed[f];assert(e);assert(rr.streams.some(x=>x.generation===g&&x.file===f&&x.complete&&x.bytes===e.bytes&&x.sha256===e.sha256),f);assert(rr.network.some(x=>x.generation===g&&x.url===origin+'/'+f&&x.status===200),f);if(/\.(wasm|pck)$/.test(f))assert(resources.some(x=>x.url===origin+'/'+f&&x.encoded===e.bytes&&x.decoded===e.bytes),f);}
 assert(rr.expectedAbortReports.every(x=>x.error==='net::ERR_ABORTED'&&['index.wasm','index.pck'].some(f=>x.url===origin+'/'+f)),'unexplained network failure');assert.equal(rr.errors.length,0);
}
async function field(label){const q=await anchor('pause',300000,label);rr.fieldCaptures.push({label,file:q.file,sha256:q.sha256,captureId:q.captureId,capturedAtMs:q.capturedAtMs,generation});save();return q;}
async function awaitNew(ver){await page.waitForFunction(k=>!!localStorage.getItem(k),keys[ver],{timeout:300000,polling:1000});}
async function navigation(mode){await touch('primary');await touch('civic');await touch('crossroads');await touch(mode+n);}
async function closeCold(){await context.close();context=null;cdpSession=null;rr.coldClosures??=[];rr.coldClosures.push({generation,version:activeVersion,fixtureAdmissionOnly:generation===1});save();}
(async()=>{try{
 await new Promise((ok,fail)=>server.listen(46327,'127.0.0.1',ok).once('error',fail));
 useArtifact();
 if(mode==='field-standard-discovery'||mode==='field-timber-discovery'){
  assert.equal(W,568);await launch(false);await storage('fresh old Civic sibling unchanged');
  await navigation('new');await touch(mode==='field-standard-discovery'?'variantStandard':'variantTimber');
  await anchor('unreviewed-568-field',300000,'actual-'+mode+'-opening');
  throw Error('HOLD discovery after exact ordinary 568 New; no unreviewed field action');
 }
 if(mode==='command-arm-cancel'){
  assert.equal(W,844);await launch(false);await storage('fresh old Civic sibling preserved');
  await navigation('new');await touch('variantStandard');await touch('commandExpand');await touch('barracksArm');
  await touch('cancelPlacement');
  const result=await anchor('normalDeckWood110',300000,'actual-arm-cancel-normal-deck-wood110');
  await storage('actual arm cancel no typed storage write');assert.equal(rr.errors.length,0);
  rr.actualArmCancelComplete=true;rr.armCancelObservation={actualScreenshot:result.file,wood110VisualGuard:true,groundTap:false,noFeeClaim:true,scope:'Actual visual wood110 remains after ordinary raw arm/cancel; no model-wide proof of all sites, no paid placement.'};rr.coreComplete=true;rr.endedUtc=new Date().toISOString();save();return;
 }
 if(mode==='warm-confirmed-reentry'){
  assert.equal(W,844);await launch(false);await storage('fresh old Civic sibling unchanged');
  await navigation('new');await touch('variantStandard');
  rr.warmFlows=[];save();
  for(const variant of ['standard','timber']){
   const opening=await field('actual-warm-new-'+variant);await touch('pause',opening);
   await anchor('resume',300000,'actual-warm-paused-'+variant);await storage('actual paused '+variant+' no typed storage write');
   await touch('returnTitle');await touch('confirmTitle');
   const returned=await anchor('new2',300000,'actual-returned-crossroads-'+variant);
   rr.warmFlows.push({variant,generation,actualOpening:opening.file,actualReturnedCrossroads:returned.file,returnedTitle:true,noWrite:true});save();
   if(variant==='standard'){
    // Actual same-generation Crossroads menu has the exact New2 control. No global menu traversal.
    await touch('new2',returned);await touch('variantTimber');
   }
  }
  await storage('actual after second confirmed warm return no typed storage write');
  assert.equal(generation,1);assert.equal(rr.warmFlows.length,2);assert.equal(rr.errors.length,0);
  rr.actualWarmTitleNewReturnComplete=true;rr.rematch='NOT_TESTED: ordinary terminal not observed; warm title/new is not rematch';rr.coreComplete=true;rr.endedUtc=new Date().toISOString();save();return;
 }
 if(mode==='warm-confirm-discovery'){
  assert.equal(W,844);await launch(false);await storage('fresh isolated old Civic sibling unchanged');
  await navigation('new');await touch('variantStandard');
  const opening=await field('actual-warm-opening-standard');await touch('pause',opening);
  await anchor('resume',300000,'actual-warm-paused-standard');
  await storage('actual paused Standard no typed storage write');
  await touch('returnTitle');
  // Exact product request_pocket_title opens a confirmation dialog, not global title.
  // No prior reviewed Web modal exists for this specific text. Capture actual first modal then HOLD.
  await anchor('unreviewed-return-title-confirm',300000,'actual-return-title-confirm-modal');
  throw Error('HOLD discovery must not bypass independent modal confirmation');
 }
 if(mode==='command-arm-discovery'){
  assert.equal(W,844);await launch(false);await storage('fresh old Civic sibling preserved');
  await navigation('new');await touch('variantStandard');await touch('commandExpand');
  await touch('barracksArm');
  // Arming only. No map or placement/confirmation action before actual independent review.
  await anchor('unreviewed-placement-preview',300000,'actual-barracks-placement-preview');
  throw Error('HOLD discovery must not bypass independent ground/placement decision');
 }
 if(mode==='command-discovery'){
  assert.equal(W,844);await launch(false);await storage('fresh old Civic sibling preserved');
  await navigation('new');await touch('variantStandard');
  await touch('commandExpand');
  // This is a real non-paid expand only. Record actual complete command table; never tap an unseen command.
  await anchor('unreviewed-paid-command-card',300000,'expanded-real-command-table');
  throw Error('HOLD discovery must not bypass independent command card decision');
 }
 if(mode==='warm'){
  assert.equal(n,2);
  await launch(false);await storage('fresh isolated old Civic sibling unchanged before ordinary menu');
  rr.warmFlows=[];save();
  for(const variant of ['standard','timber']){
   await navigation('new');await touch(variant==='standard'?'variantStandard':'variantTimber');
   const opening=await field('actual-warm-new-'+variant);
   // Exact current opening capture serves immediately as raw Pause pre-click proof.
   // Do not insert read-only storage round-trip on expensive running renderer.
   await touch('pause',opening);
   await anchor('resume',300000,'actual-warm-paused-state-'+variant);
   await storage('actual paused '+variant+' no typed storage write');
   const paused=await anchor('returnTitle',300000,'actual-warm-paused-'+variant);
   await touch('returnTitle',paused);
   await anchor('primary',300000,'actual-returned-title-'+variant);
   await storage('actual warm returned-title '+variant+' no typed storage write');
   assert.equal(rr.errors.length,0);rr.warmFlows.push({variant,generation,actualOpening:opening.file,actualPaused:paused.file,returnedTitle:true,noWrite:true});save();
  }
  assert.equal(generation,1);assert.equal(rr.warmFlows.length,2);
  rr.actualWarmTitleNewReturnComplete=true;rr.rematch='NOT_TESTED: ordinary terminal not observed; warm title/new is not rematch';rr.coreComplete=true;rr.endedUtc=new Date().toISOString();save();return;
 }
 assert.equal(arm,'new');assert.equal(n,2);assert.equal(W,844);let prior={1:config.genuineNativeOldV1.sha256,2:config.genuineBrowserPriorSaves[0].sha256,3:config.genuineBrowserPriorSaves[1].sha256};
 await launch(true);await storage('exact genuine prior native V1 and actual archived R155 browser V2/Timber admitted once; Civic sibling unchanged',prior);await closeCold();
 rr.strictVersionFlows=[];save();
 for(const ver of [1,2,3]){
  await launch();const initial=await storage('actual cold exact before Continue v'+ver,prior);
  await navigation('continueThree');
  if(ver===1){await touch('pickerCancelThree');await storage('actual picker Cancel no write',prior);await touch('continueThree2');}
  await touch('pickerVersion'+ver);
  await anchor('resume',300000,'actual-cold-paused-v'+ver);
  await storage('actual cold chosen v'+ver+' paused exact original siblings',prior);
  await touch('resume');await field('actual-resumed-v'+ver);
  await storage('actual unsaved Resume v'+ver+' does not rewrite storage',prior);
  const result={version:ver,generation,originalSha256:prior[ver],originalTick:initial[ver].ticks,rawPickerChoice:true,resumeNoRewrite:true,resave:null};
  if(ver!==1){
   await wait(3500);await touch('pause');
   await touch('save');await touch('cancel');await anchor('resume');
   await storage('actual overwrite Cancel v'+ver+' preserves exact all four storage keys',prior);
   await touch('save');await touch('confirm');
   const until=Date.now()+300000;let advanced;
   while(Date.now()<until){
    advanced=(await storage('actual explicit typed resave v'+ver,{...prior,[ver]:null}))[ver];
    if(advanced.ticks>initial[ver].ticks&&advanced.storageSha256!==prior[ver])break;
    await wait(1000);
   }
   assert(advanced&&advanced.ticks>initial[ver].ticks&&advanced.storageSha256!==prior[ver],'HOLD genuine explicit resave tick/bytes did not advance');
   assert.equal(advanced.layoutVariant,initial[ver].layoutVariant);assert.equal(advanced.controllerKind,initial[ver].controllerKind);
   await anchor('resume',300000,'actual-resave-paused-v'+ver);await retainTransport(ver,advanced);
   prior={...prior,[ver]:advanced.storageSha256};await storage('actual typed resave v'+ver+' exact new target and unchanged siblings',prior);
   result.resave={sha256:advanced.storageSha256,ticks:advanced.ticks,bytes:advanced.storageBytes,source:'actual separate confirmed user-facing Save control, no storage write fixture'};
  }
  rr.strictVersionFlows.push(result);save();await closeCold();
 }
 await launch();const post=await storage('final genuine cold browser exact three typed slots after both explicit resaves and Civic untouched',prior);
 rr.warmRestoreFlows=[];save();
 for(const ver of [1,2,3]){
  await navigation('continueThree');await touch('pickerVersion'+ver);
  const pause=await anchor('resume',300000,'actual-warm-restored-v'+ver);await storage('actual warm restored v'+ver+' exact all siblings',prior);
  const ret=await anchor('returnTitle',300000,'actual-warm-return-v'+ver);await touch('returnTitle',ret);
  await anchor('primary',300000,'actual-warm-returned-title-v'+ver);await storage('actual warm returned title v'+ver+' exact all siblings',prior);
  rr.warmRestoreFlows.push({version:ver,generation,actualPaused:pause.file,actualReturn:ret.file,exactBytes:true});save();
 }
 assert.equal(rr.warmRestoreFlows.length,3);rr.actualWarmRestoreComplete=true;rr.rematch='NOT_TESTED: ordinary terminal not observed';
 assert.equal(post[1].storageSha256,config.genuineNativeOldV1.sha256);
 assert(rr.strictVersionFlows.length===3&&rr.strictVersionFlows.every(x=>x.rawPickerChoice&&x.resumeNoRewrite));
 assert(rr.strictVersionFlows[0].resave===null&&rr.strictVersionFlows[1].resave.ticks>17&&rr.strictVersionFlows[2].resave.ticks>17);
 assert.equal(rr.errors.length,0);rr.coreComplete=true;rr.strictColdContinueComplete=true;rr.publication=false;rr.releaseReady=false;rr.endedUtc=new Date().toISOString();save();
 }catch(e){rr.failure=String(e);rr.coreComplete=false;save();throw e;}finally{if(context)await context.close();await new Promise(r=>server.close(r));fs.rmSync(temp,{recursive:true,force:true});save();}
})().catch(e=>{console.error(e);process.exitCode=1});
