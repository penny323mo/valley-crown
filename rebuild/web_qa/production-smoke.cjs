const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { readFileSync, writeFileSync } = require('node:fs');
const { join } = require('node:path');
const path = process.argv[2];
const host = 'http://127.0.0.1:8080/production-exact/';
const critical = ['index.html', 'index.js', 'index.pck', 'index.wasm'];
const sha = bytes => createHash('sha256').update(bytes).digest('hex');

(async () => {
  const browser = await chromium.launch({ executablePath:process.env.VC_PRODUCTION_CHROMIUM || undefined,args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  try {
    const page = await browser.newPage({ viewport:{width:844,height:390}, isMobile:true, hasTouch:true, deviceScaleFactor:1 });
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
      assert.equal(sha(await response.body()),digest,'served production bytes differ: '+name);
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
print(json.dumps([delta((285,100,550,250)),delta((530,322,830,376))]))`;
    let changes;
    for (let i=0;i<24;i++) {
      await page.waitForTimeout(300);
      await page.screenshot({path:after});
      changes=JSON.parse(execFileSync('python3',['-c',check,before,after],{encoding:'utf8'}));
      if (changes[0]>0.18 && changes[1]>0.15) break;
    }
    assert(changes[0]>0.18 && changes[1]>0.15,'production tap did not visibly dismiss briefing and open the command dock: '+changes);
    assert.deepEqual(errors,[]);
    const result={phase:'unmodified-production-boot-and-touch',viewport:[844,390],observer:false,servedSha256:fileDigests,regionsChanged:changes};
    writeFileSync(join(path,'..','production-smoke-receipt.json'),JSON.stringify(result,null,2)+'\n');
    console.log(JSON.stringify(result));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exit(1); });
