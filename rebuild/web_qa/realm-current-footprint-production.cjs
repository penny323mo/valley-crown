'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const {readFileSync,writeFileSync}=require('node:fs');
const {join}=require('node:path');
const [out]=process.argv.slice(2);
const json=n=>JSON.parse(readFileSync(join(out,n)));
const sha=b=>createHash('sha256').update(b).digest('hex');
const refs=s=>join(out,'frontier-footprint-'+s+'.png');
const viewport={width:844,height:390};
const SITE='http://127.0.0.1:8080/production-exact/';
const critical=['index.html','index.js','index.pck','index.wasm'];
const measure=`from PIL import Image
import json,sys
a,b=[Image.open(p).convert("RGB") for p in sys.argv[1:3]]
box=tuple(map(int,sys.argv[3:]))
assert a.size==b.size==(844,390)
r,s=a.crop(box),b.crop(box)
print(json.dumps(sum(max(abs(x-y) for x,y in zip(p,q))>22 for p,q in zip(r.getdata(),s.getdata()))/(r.width*r.height)))
`;
const readyMask=`from PIL import Image
import json,sys
a,b=[Image.open(p).convert("RGB") for p in sys.argv[1:3]]
assert a.size==b.size==(844,390)
def delta(dx):
 # Mostly color-insensitive stable ink mask; include 木材 plus its digits.
 points=[(sum(a.getpixel((x,y)))>220,sum(b.getpixel((x+dx,y)))>220) for y in range(24,36) for x in range(260,307)]
 union=sum(p or q for p,q in points)
 return sum(p!=q for p,q in points)/max(1,union) if union>=65 else 1
print(json.dumps(min(delta(dx) for dx in range(-9,10))))
`;
const woodMaskDelta=(a,b)=>Number(execFileSync('python3',['-c',readyMask,a,b],{encoding:'utf8',timeout:8000}));
function difference(a,b,box){return Number(execFileSync('python3',['-c',measure,a,b,...box.map(String)],{encoding:'utf8',timeout:8000}));}
const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function main(){
 const guide=json('frontier-footprint-guide.json'), smoke=json('production-smoke-receipt.json'),diag=json('frontier-footprint-proof.json');
 assert.match(process.env.GITHUB_SHA||'',/^[0-9a-f]{40}$/);
 assert.equal(guide.sourceCommit,process.env.GITHUB_SHA);assert.equal(smoke.sourceCommit,guide.sourceCommit);assert.equal(diag.sourceCommit,guide.sourceCommit);
 assert.equal(smoke.observer,false);assert.deepEqual(diag.debits,[70,0,70]);
 const loc=guide.coords;
 assert.deepEqual(Object.keys(loc).sort(),['begin','buildAgain','buildInitial','first','near','wide']);
 for(const p of Object.values(loc))assert(p.length===2&&p.every(Number.isFinite)&&p[0]>8&&p[0]<836&&p[1]>8&&p[1]<382);
 // On the 844×390 opening the score/status HUD ends at y=81.
 // The two legitimate taps land immediately below it at y≈85. Judge
 // only the exposed wall/roof band, never the HUD covering the roof.
 const world=p=>[p[0]-30,Math.max(82,p[1]-39),p[0]+30,p[1]+17].map(Math.round);
 const firstBox=world(loc.first), wideBox=world(loc.wide), toast=[103,354,253,375], armed=[16,324,91,375];
 for(const box of [firstBox,wideBox])assert(box[0]>4&&box[1]>=82&&box[2]<678&&box[3]<319&&box[3]-box[1]>=12,'Plot evidence crop overlaps HUD or has no usable world band');
 const firstRef=refs('02-overlap-230-rejected'), wideRef=refs('04-clear-285-complete'), unbuiltRef=refs('01-first-armed');
 const firstSeparation=difference(firstRef,unbuiltRef,firstBox), wideSeparation=difference(wideRef,firstRef,wideBox);
 assert(firstSeparation>.10&&wideSeparation>.10,'Diagnostic frame has no distinct formation in plot crop');
 let browser,page;
 try {
  browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const ctx=await browser.newContext({viewport,isMobile:true,hasTouch:true,deviceScaleFactor:1});
  await ctx.addInitScript(()=>{
   const idb=IDBFactory.prototype.open;
   const ledger={idb:[],loss:0};
   Object.defineProperty(window,'__currentRealmBrowserTrace',{value:ledger});
   IDBFactory.prototype.open=function(name,...args){ledger.idb.push(String(name));return idb.call(this,name,...args);};
   window.addEventListener('webglcontextlost',()=>{ledger.loss++;},true);
  });
  page=await ctx.newPage();
  const errors=[],response=new Map();
  let nav=0;
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('crash',()=>errors.push('Chromium page crashed'));
  page.on('dialog',d=>{errors.push(d.type());void d.dismiss().catch(()=>{});});
  page.on('framenavigated',f=>{if(f===page.mainFrame())nav++;});
  page.on('console',m=>{if(/SCRIPT ERROR|Parse Error|CONTEXT_LOST_WEBGL|shader compilation/i.test(m.text()))errors.push(m.text());});
  // Confirm Chromium loaded each critical resource. Verify bytes in a
  // fresh GET from the same isolated static origin, as in the terminal replay;
  // the inspector is not a reliable store for 36 MiB navigation responses.
  page.on('response',r=>{
   const n=r.url()===SITE?'index.html':r.url().slice(SITE.length);
   if(r.url().startsWith(SITE)&&critical.includes(n)&&r.ok()&&!response.has(n))
     response.set(n,r.url());
  });
  await page.goto(SITE,{waitUntil:'domcontentloaded',timeout:60_000});
  await page.waitForFunction(()=>document.querySelector('canvas')?.getBoundingClientRect().width===844,undefined,{timeout:85_000});
  const snap=async name=>{
    const file=join(out,'realm-clean-footprint-'+name+'.png');
    await page.screenshot({path:file,timeout:10_000});
    return file;
  };
  const waitVisual=async (name,expected,box,threshold,limit)=>{
   const stop=Date.now()+limit;
   let delta=1,file;
   do{file=await snap(name);delta=difference(file,expected,box);if(delta<threshold)return {file,delta};await delay(1200);}
   while(Date.now()<stop);
   throw Error(name+' did not match its visible acceptance (difference '+delta+')');
  };
  const observer=()=>page.evaluate(()=>[typeof window.__frontierQA,typeof window.__realmFootprintQA,typeof window.__teamWebQA]);
  const deadline=Date.now()+60000;
  const waitForCritical=async k=>{
   while(!response.has(k)&&Date.now()<deadline)await delay(100);
   assert(response.has(k),'missing navigation response '+k);
  };
  const servedSha256={};
  for(const k of critical){
   await waitForCritical(k);
   const reread=await page.request.get(response.get(k),{timeout:25000});
   assert(reread.ok(),k+' could not be reread after Chromium loaded it');
   try{
    const bytes=await reread.body();
    assert.equal(bytes.length,smoke.productionFiles[k].bytes,k+' served response length');
    servedSha256[k]=sha(bytes);
   }finally{await reread.dispose();}
  }
  assert.deepEqual(servedSha256,smoke.servedSha256);
  assert.deepEqual(await observer(),['undefined','undefined','undefined']);
  // Clean production smoke briefing image is from the same fresh bytes.
  await waitVisual('briefing',''+join(out,'frontier-production-844x390-briefing.png'),[178,95,680,303],.20,90_000);
  await page.touchscreen.tap(...loc.begin);
  await waitVisual('opening',''+join(out,'frontier-production-844x390-play.png'),[12,325,185,378],.30,35_000);
  await page.touchscreen.tap(...loc.buildInitial);
  await waitVisual('armed',unbuiltRef,armed,.24,25_000);
  await page.touchscreen.tap(...loc.first);
  const built=await waitVisual('first-built',firstRef,firstBox,.22,180_000);
  assert(difference(built.file,unbuiltRef,firstBox)>built.delta+.04,'First build patch never visibly changed toward completed structure');
  assert(Number.isInteger(guide.rejectedMinWood)&&guide.rejectedMinWood>=70,'Diagnostic wood reference lacks a safe minimum');
  // The same-run reference is an actual rendered post-denial HUD; its
  // unmutated diagnostic ledger already proved >=70 wood. Require the
  // clean HUD's wood label+digits to match twice before a second order.
  const readyDeadline=Date.now()+165000;
  let streak=0,woodDelta=1;
  do{
    const f=await snap('wood-ready');
    woodDelta=woodMaskDelta(firstRef,f);
    streak=woodDelta<.09?streak+1:0;
    if(streak>=2)break;
    await delay(900);
  }while(Date.now()<readyDeadline);
  assert(streak>=2,'Clean HUD did not show the same naturally funded wood as the diagnostic receipt');
  // Old-valid overlap must expose genuine rejection toast while comparison
  // crops cover the unchanged nearest plot and completed first foundation.
  // Re-tap only when still outside placement mode, never tap the world twice.
  await page.touchscreen.tap(...loc.buildAgain);
  const beforeNear=await waitVisual('again-armed',unbuiltRef,armed,.24,25000);
  const noRejectBefore=difference(beforeNear.file,firstRef,toast);
  assert(noRejectBefore>.025,'Rejection toast was already present or visual oracle is insensitive');
  await page.touchscreen.tap(...loc.near);
  const denied=await waitVisual('near-refused',firstRef,toast,Math.min(.075,noRejectBefore*.55),18000);
  assert(difference(denied.file,beforeNear.file,toast)>.025,'No visible toast transition after real overlap touch');
  assert(difference(denied.file,firstRef,wideBox)<.29,'Refusal frame did not retain unbuilt wider plot');
  await page.touchscreen.tap(...loc.wide);
  const wide=await waitVisual('wider-built',wideRef,wideBox,.22,180000);
  assert(difference(wide.file,denied.file,wideBox)>wide.delta+.05,'Wider building did not visibly appear');
  assert(difference(wide.file,firstRef,firstBox)<.32,'First built structure disappeared');
  assert.equal(nav,1);assert.deepEqual(await observer(),['undefined','undefined','undefined']);
  assert.deepEqual(await page.evaluate(()=>window.__currentRealmBrowserTrace),{idb:[],loss:0});
  assert.deepEqual(errors,[]);
  const frames={first:sha(readFileSync(built.file)),refusal:sha(readFileSync(denied.file)),wider:sha(readFileSync(wide.file))};
  const proof={sourceCommit:guide.sourceCommit,viewport:[844,390],servedSha256,idbOpens:0,frames,
     realObservedActions:['first built','2.30m refused','2.85m built'],
     limits:'Clean visible production touch checks; 70/0/70 exact ledger verified only in companion current-source diagnostic replay.',
     readiness:{diagnosticMinimumWood:guide.rejectedMinWood,matchedCleanGlyphDelta:woodDelta},
     differences:{built:built.delta,denial:denied.delta,wider:wide.delta}};
  writeFileSync(join(out,'realm-current-clean-footprint-receipt.json'),JSON.stringify(proof,null,2)+'\n');
  console.log(JSON.stringify(proof));
 }catch(e){if(page)await page.screenshot({path:join(out,'realm-clean-footprint-failed.png'),timeout:5000}).catch(()=>{});throw e;}
 finally {if(browser)await browser.close();}
}
main().catch(e=>{console.error(e);process.exit(1);});
