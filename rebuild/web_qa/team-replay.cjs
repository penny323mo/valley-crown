'use strict';
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const {execFileSync} = require('node:child_process');
const {join} = require('node:path');
const [out, site] = process.argv.slice(2);
const BASE = 'http://127.0.0.1:8099';
const CRITICAL = ['index.html','index.js','index.pck','index.wasm'];
const sha = content => createHash('sha256').update(content).digest('hex');
const xy = (p) => ({x:Math.round(p[0]),y:Math.round(p[1])});
const center = (box) => [box[0]+box[2]/2,box[1]+box[3]/2];
const proof = {sourceCommit:process.env.GITHUB_SHA, scope:'isolated Godot team-scene Web exports; not public or iPhone hardware',viewport:[844,390], diagnostic:[], clean:{}};
const save = name => join(out,name+'.png');
const wait = (page, fn, data, timeout=90000) => page.waitForFunction(fn,data,{timeout,polling:250});
async function boot(page, path) {
  await page.goto(BASE+path,{waitUntil:'domcontentloaded',timeout:60000});
  await wait(page,()=>!document.querySelector('#status') || document.querySelector('#status-notice')?.textContent.trim());
  assert.equal(await page.locator('#status').count(),0,'Godot loader did not complete');
  const canvas=await page.locator('#canvas').boundingBox();
  assert.deepEqual(canvas,{x:0,y:0,width:844,height:390});
}
async function observe(page) {
  return page.evaluate(()=>window.__teamWebQA);
}
async function click(page, point) {
  const {x,y}=xy(point);
  assert(x>0&&x<844&&y>0&&y<390,'tap outside 844x390 canvas: '+JSON.stringify(point));
  await page.touchscreen.tap(x,y);
}
async function switchMap(page, count) {
  let state=await observe(page);
  const key=count===4?'四人':'六人';
  const chosen=center(state.buttons[key]);
  await click(page,chosen);
  await wait(page,n=>window.__teamWebQA?.players===n,count);
  state=await observe(page);
  assert.deepEqual(state.active.map(Math.round),[0,0,844,390],'unexpected presentation rect');
  return {state,chosen};
}
async function diagnostic(page) {
  await boot(page,'/diagnostic/');
  await wait(page,()=>window.__teamWebQA?.players===4);
  const controls={};
  for(const n of [6,4]){
    const {state,chosen}=await switchMap(page,n);
    controls[n]=chosen;
    if(n===4)controls.statusOrigin=state.status_origin;
    await page.screenshot({path:save('diagnostic-team-'+n+'-opening')});
    const cdp=await page.context().newCDPSession(page);
    const drag=(name,touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type:name,touchPoints});
    try {
      await drag('touchStart',[{x:400,y:190,id:11},{x:450,y:195,id:12}]);
      await drag('touchMove',[{x:372,y:196,id:11},{x:497,y:216,id:12}]);
      await drag('touchMove',[{x:362,y:208,id:11},{x:528,y:230,id:12}]);
    } finally {
      await drag('touchEnd',[]);
      await cdp.detach();
    }
    await wait(page,b=>window.__teamWebQA.zoom<b.zoom-0.5 && window.__teamWebQA.focus.some((v,i)=>Math.abs(v-b.focus[i])>0.15),state);
    const panned=await observe(page);
    assert.equal(panned.selected,state.selected,'two-finger gesture emitted selection');
    await page.screenshot({path:save('diagnostic-team-'+n+'-after-touch')});
    await click(page,center(panned.buttons['回主城']));
    // Home preserves zoom, so use the real 4/6 switches to reset zoom before build.
    await switchMap(page,n===6?4:6);
    await switchMap(page,n);
    let ready=await observe(page);
    let selected=-1;
    for(const w of ready.workers){
      if(w.at[0]<30||w.at[0]>814||w.at[1]<85||w.at[1]>365)continue;
      await click(page,w.at);
      try {
        await wait(page,()=>window.__teamWebQA.selected>=0,null,6000);
        const current=await observe(page);
        if(current.workers.some(x=>x.id===current.selected)){selected=current.selected;break;}
      } catch {}
    }
    assert(selected>=0,'could not select a visible villager with browser touch');
    ready=await observe(page);
    await click(page,center(ready.buttons['兵營']));
    await wait(page,()=>window.__teamWebQA.pending==='barracks');
    const armed=await observe(page);
    const padIndex=armed.pads.findIndex(p=>p[0]>38&&p[0]<806&&p[1]>85&&p[1]<350);
    assert(padIndex>=0,'no onscreen build plot');
    const before=armed.sites.length;
    assert.equal(before,0,'fresh player already owns a construction site');
    await click(page,armed.pads[padIndex]);
    await wait(page,()=>window.__teamWebQA.sites.length>0);
    const paid=await observe(page);
    assert.equal(paid.sites.length,before+1,'one touch must create exactly one owned site');
    const site=paid.sites[before];
    assert.equal(site.kind,'barracks'); assert.equal(site.pad_index,padIndex); assert.equal(site.builder,selected);
    const deposited=paid.deposited_wood-armed.deposited_wood;
    assert(Number.isInteger(deposited)&&deposited>=0,'invalid intervening wood deposits');
    const charged=armed.bank[1]+deposited-paid.bank[1];
    console.log(JSON.stringify({phase:'team-barracks-ledger',players:n,padIndex,woodBefore:armed.bank[1],woodAfter:paid.bank[1],deposited,charged}));
    assert.equal(charged,70,'starting wood + actual worker deposits − ending wood must equal the barracks cost');
    await wait(page,([pad,worker])=>window.__teamWebQA.sites.some(s=>s.kind==='barracks'&&s.pad_index===pad&&s.builder===worker&&s.done),[padIndex,selected],190000);
    await page.screenshot({path:save('diagnostic-team-'+n+'-barracks-complete')});
    proof.diagnostic.push({players:n,teamButton:chosen,selectedWorker:selected,pan:[state.focus,panned.focus],zoom:[state.zoom,panned.zoom],wood:[armed.bank[1],paid.bank[1]],deposited,charged,padIndex,paidBarracksCompleted:true});
  }
  return controls;
}
const CANARY={db:'/userfs',store:'FILE_DATA',key:'/userfs/qa-team-web-canary',content:[74,88,4,6]};
const canary=({db,store,key,content,write})=>new Promise((resolve,reject)=>{
  const req=indexedDB.open(db,21);
  req.onupgradeneeded=()=>req.result.createObjectStore(store);
  req.onerror=()=>reject(req.error);
  req.onsuccess=()=>{
    const handle=req.result;
    const tx=handle.transaction(store,write?'readwrite':'readonly');
    const op=write?tx.objectStore(store).put({contents:new Uint8Array(content)},key):tx.objectStore(store).get(key);
    tx.oncomplete=()=>{handle.close();resolve(write?true:Array.from(op.result.contents));};
    tx.onerror=()=>reject(tx.error);
  };
});
function badgePixels(a,b,origin){
  const py=`from PIL import Image
import sys
x,y=map(int,sys.argv[3:5])
a,b=[Image.open(p).convert('RGB').crop((x,y,x+9,y+19)) for p in sys.argv[1:3]]
print(sum(max(abs(x-y) for x,y in zip(p,q))>25 for p,q in zip(a.getdata(),b.getdata())))`;
  return Number(execFileSync('python3',['-c',py,a,b,...origin.map(Math.floor)],{encoding:'utf8'}));
}
async function clean(page, controls) {
  const seed=BASE+'/synthetic-save-canary';
  await page.route(seed,route=>route.fulfill({contentType:'text/html',body:'<!doctype html><title>Team preview synthetic save canary</title>'}));
  await page.goto(seed);
  assert.equal(await page.evaluate(canary,{...CANARY,write:true}),true);
  await page.addInitScript(()=>{
    window.__teamQaIdb=[];
    const original=IDBFactory.prototype.open;
    IDBFactory.prototype.open=function(name,...args){window.__teamQaIdb.push(String(name));return original.call(this,name,...args);};
  });
  const received=new Map();
  page.on('response',res=>{
    const tail=res.url().slice((BASE+'/clean/').length);
    if(res.url().startsWith(BASE+'/clean/') && (tail===''||CRITICAL.includes(tail)))received.set(tail||'index.html',res);
  });
  await boot(page,'/clean/');
  assert.equal(await page.evaluate(()=>typeof window.__teamWebQA),'undefined','clean export contains observer');
  const digests={};
  for(const name of CRITICAL){
    assert(received.get(name)?.ok(),'browser never loaded clean '+name);
    const verify=await page.request.get(received.get(name).url());
    assert(verify.ok());
    digests[name]=sha(fs.readFileSync(join(site,'clean',name)));
    assert.equal(sha(await verify.body()),digests[name],'served bytes differ '+name);
    await verify.dispose();
  }
  const pre=save('clean-team-four-before-tap'), post=save('clean-team-six-after-tap'), back=save('clean-team-four-after-return');
  await page.screenshot({path:pre});
  await click(page,controls[6]);
  let diff=0;
  for(let i=0;i<24 && diff<3;i++){
    await page.screenshot({path:post});
    diff=badgePixels(pre,post,controls.statusOrigin);
  }
  assert(diff>=3,'clean tap did not visibly update the seat-count badge: '+diff);
  await click(page,controls[4]);
  let returnDiff=0;
  for(let i=0;i<24 && returnDiff<3;i++){
    await page.screenshot({path:back});
    returnDiff=badgePixels(post,back,controls.statusOrigin);
  }
  assert(returnDiff>=3 && badgePixels(pre,back,controls.statusOrigin)<=2,'clean return did not restore the four-seat badge');
  assert.deepEqual(await page.evaluate(()=>window.__teamQaIdb),[],'clean team preview opened IndexedDB');
  await page.reload({waitUntil:'domcontentloaded',timeout:60000});
  await wait(page,()=>!document.querySelector('#status'));
  assert.deepEqual(await page.evaluate(()=>window.__teamQaIdb),[],'clean reload opened IndexedDB');
  await page.goto(seed);
  assert.deepEqual(await page.evaluate(canary,{...CANARY,write:false}),CANARY.content);
  proof.clean={observer:false,files:digests,seatBadgeChangedPixels:[diff,returnDiff],canary:'unchanged; no IndexedDB opened by Godot on boot/switch/reload'};
}
(async()=>{
  assert.match(proof.sourceCommit||'',/^[0-9a-f]{40}$/,'missing exact Git source commit');
  const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const context=await browser.newContext({viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1});
    const page=await context.newPage(), errors=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('console',e=>{
      if(e.type()==='error' && /SCRIPT ERROR|Parse Error|shader compilation/i.test(e.text()))errors.push(e.text());
    });
    const controls=await diagnostic(page);
    await clean(page,controls);
    assert.deepEqual(errors,[]);
    fs.writeFileSync(join(out,'team-web-receipt.json'),JSON.stringify(proof,null,2)+'\n');
    console.log(JSON.stringify(proof));
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exit(1);});
