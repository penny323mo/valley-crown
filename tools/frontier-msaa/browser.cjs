const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

(async () => {
 const address=process.argv[2];
 const out=process.argv[3];
 assert(address && out,"Usage: node browser.cjs http://127.0.0.1:8080/ /absolute/results");
 fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
 try {
  const page=await browser.newPage({viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  const errors=[];
  page.on("pageerror",e=>errors.push(String(e)));
  page.on("console",c=>{if (c.type()==="error") errors.push(c.text());});
  await page.addInitScript(() => {
   const trail=[];
   window.__vcFboSamples=trail;
   const proto=WebGL2RenderingContext.prototype;
   const orig=proto.renderbufferStorageMultisample;
   proto.renderbufferStorageMultisample=function(target,requested,format,width,height) {
    const result=orig.apply(this,arguments);
    // Read allocation state, never mutate GL state or consume getError().
    const actual=this.getRenderbufferParameter(this.RENDERBUFFER,this.RENDERBUFFER_SAMPLES);
    if(trail.length<4096)trail.push({phase:window.__vcMsaaPhase||"startup",requested,actual,width,height});
    return result;
   };
  });
  await page.goto(address,{waitUntil:"domcontentloaded",timeout:90000});
  for(const phase of ["off1","aa1","aa2","off2"]){
   await page.waitForFunction(p=>window.__vcMsaa?.phase===p || window.__vcMsaa?.phase==="error",phase,{timeout:150000});
   const ready=await page.evaluate(()=>window.__vcMsaa);
   assert.equal(ready.phase,phase,ready.reason);
   assert.equal(ready.status,"capture-ready");
   const b=await page.locator("canvas").boundingBox();
   assert.equal(b.width,844);assert.equal(b.height,390);
   assert(Math.abs(b.x)<1&&Math.abs(b.y)<1);
   await page.screenshot({path:path.join(out,phase+".png"),animations:"allow",scale:"css"});
   await page.evaluate(p=>window.__vcMsaaAck=p,phase);
  }
  await page.waitForFunction(()=>["done","error"].includes(window.__vcMsaa?.phase),null,{timeout:90000});
  const final=await page.evaluate(()=>({snapshot:window.__vcMsaa,samples:window.__vcFboSamples,ua:navigator.userAgent,visibility:document.visibilityState,pixel_ratio:devicePixelRatio}));
  assert.equal(final.snapshot.phase,"done",final.snapshot.reason);
  assert.equal(final.visibility,"visible");
  assert.equal(final.pixel_ratio,1);
  assert.equal(errors.length,0,errors.join("\n"));
  assert(final.samples.some(v=>v.requested===2&&v.actual>=2),"WebGL never allocated a verified multisampled buffer");
  fs.writeFileSync(path.join(out,"timings.json"),JSON.stringify({...final.snapshot.study,web:{ua:final.ua,pixel_ratio:final.pixel_ratio,samples:final.samples}},null,2));
 } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
