const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { readdirSync, readFileSync, writeFileSync } = require('node:fs');
const { join } = require('node:path');
const path = process.argv[2];
const host = 'http://127.0.0.1:8080/production-exact/';
const critical = ['index.html', 'index.js', 'index.pck', 'index.wasm'];
const sha = bytes => createHash('sha256').update(bytes).digest('hex');

(async () => {
  const browser = await chromium.launch({ executablePath:process.env.VC_PRODUCTION_CHROMIUM || undefined,args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  try {
    const page = await browser.newPage({ viewport:{width:844,height:390}, isMobile:true, hasTouch:true, deviceScaleFactor:1 });
    const marker = '/userfs/qa-legacy-only-canary';
    const seed = new URL('qa-legacy-canary',host).href;
    await page.route(seed, route => route.fulfill({status:200,contentType:'text/html',body:'<!doctype html><title>Seeded save isolation QA</title>'}));
    await page.goto(seed);
    const canary = ({marker,write}) => new Promise((resolve,reject)=>{
      // Use the real default IDBFS database name and store, but only create synthetic QA data.
      const request=indexedDB.open('/userfs',21);
      request.onupgradeneeded=()=>request.result.createObjectStore('FILE_DATA');
      request.onerror=()=>reject(request.error);
      request.onsuccess=()=>{
        const db=request.result;
        const tx=db.transaction('FILE_DATA',write?'readwrite':'readonly');
        const op=write?tx.objectStore('FILE_DATA').put({contents:new Uint8Array([2,7,31])},marker):tx.objectStore('FILE_DATA').get(marker);
        tx.oncomplete=()=>{db.close();resolve(write?true:Array.from(op.result.contents));};
        tx.onerror=()=>{db.close();reject(tx.error);};
      };
    });
    assert(await page.evaluate(canary,{marker,write:true}));
    await page.addInitScript(() => {
      window.__qaStorageOpens=[];
      const old=IDBFactory.prototype.open;
      IDBFactory.prototype.open=function(name,...args){window.__qaStorageOpens.push(String(name));return old.call(this,name,...args);};
    });
    const errors = [], received = new Map();
    page.on('pageerror', error => errors.push(String(error)));
    page.on('response', response => {
      const url = response.url();
      if (url === host) received.set('index.html',response);
      else if (url.startsWith(host) && critical.includes(url.slice(host.length))) received.set(url.slice(host.length),response);
    });
    await page.goto(host,{waitUntil:'domcontentloaded',timeout:60000});
    await page.waitForFunction(() => !document.getElementById('status') || document.getElementById('status-notice')?.textContent.trim(),null,{timeout:90000});
    if (await page.locator('#status').count()) assert.fail('Godot loader did not complete: '+await page.locator('#status').textContent());
    assert.equal(await page.evaluate(() => typeof window.__frontierQA),'undefined','production exposes a test observer');
    const fileDigests = {};
    for (const name of critical) {
      const response = received.get(name);
      assert(response?.ok(), 'boot did not receive '+name);
      const digest = fileDigests[name] = sha(readFileSync(join(path,name)));
      // Chromium may evict a whole Wasm body from DevTools cache. Confirm the
      // actual browser load above and reread its exact URL via the isolated HTTP server.
      const verified=await page.request.get(response.url());
      assert(verified.ok(),'re-read failed: '+name);
      assert.equal(sha(await verified.body()),digest,'served production bytes differ: '+name);
      await verified.dispose();
    }
    const canvas = await page.locator('#canvas').boundingBox();
    assert.deepEqual(canvas,{x:0,y:0,width:844,height:390});
    const before = 'frontier-production-844x390-briefing.png';
    const after = 'frontier-production-844x390-play.png';
    await page.screenshot({path:before});
    // Ordinary visible Stoneward launch button, calibrated from actual 844×390 briefing.
    await page.touchscreen.tap(323,260);
    const check = `from PIL import Image
import sys
a,b=[Image.open(p).convert('RGB') for p in sys.argv[1:3]]
assert a.size == b.size == (844,390)
# Middle of briefing dialog changes to terrain; bottom dock goes from
# overlay-dimmed to clickable. Require both, not a spinner or single flash.
def delta(box):
 return sum(max(abs(x-y) for x,y in zip(p,q))>14 for p,q in zip(a.crop(box).getdata(),b.crop(box).getdata()))/((box[2]-box[0])*(box[3]-box[1]))
import json
print(json.dumps([delta((285,100,550,250)),delta((24,330,195,379))]))`;
    let changes;
    for (let i=0;i<24;i++) {
      await page.waitForTimeout(300);
      await page.screenshot({path:after});
      changes=JSON.parse(execFileSync('python3',['-c',check,before,after],{encoding:'utf8'}));
      if (changes[0]>0.18 && changes[1]>0.15) break;
    }
    assert(changes[0]>0.18 && changes[1]>0.15,'production tap did not visibly dismiss briefing and open the command dock: '+changes);
    assert.deepEqual(errors,[]);
    assert.deepEqual(await page.evaluate(()=>window.__qaStorageOpens),[],'preview opened IndexedDB');
    await page.reload({waitUntil:'domcontentloaded',timeout:60000});
    await page.waitForFunction(() => !document.getElementById('status'),null,{timeout:90000});
    assert.deepEqual(await page.evaluate(()=>window.__qaStorageOpens),[],'preview reload opened IndexedDB');
    await page.goto(seed);
    assert.deepEqual(await page.evaluate(canary,{marker,write:false}),[2,7,31]);
    const sourceCommit=process.env.GITHUB_SHA;
    assert(/^[0-9a-f]{40}$/.test(sourceCommit||''),'missing exact Git source commit');
    const productionFiles={};
    const inventory=(dir,rel='')=>{
      for (const entry of readdirSync(dir,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){
        const name=rel+entry.name;
        if(entry.isDirectory()) inventory(join(dir,entry.name),name+'/');
        else{
          assert(entry.isFile(),'nonregular production export member '+name);
          const file=readFileSync(join(dir,entry.name));
          productionFiles[name]={bytes:file.length,sha256:sha(file)};
        }
      }
    };
    inventory(path);
    const result={phase:'production-preview-boot-and-touch',sourceCommit,viewport:[844,390],observer:false,legacySaveCanary:'unchanged; no database opened',servedSha256:fileDigests,regionsChanged:changes,productionFiles};
    writeFileSync(join(path,'..','production-smoke-receipt.json'),JSON.stringify(result,null,2)+'\n');
    console.log(JSON.stringify(result));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exit(1); });
