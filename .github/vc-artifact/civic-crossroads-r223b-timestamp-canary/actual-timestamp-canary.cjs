"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),{chromium}=require("playwright");
const [chrome,out]=process.argv.slice(2).map(x=>path.resolve(x));assert(!fs.existsSync(out));fs.mkdirSync(out);const H=b=>crypto.createHash("sha256").update(b).digest("hex");
const receipt={schema:"vc-r223b-actual-browser-anchor-order-canary-v1",actual_game:false,public:false,complete:false,hosted_chromium_sha256:H(fs.readFileSync(chrome)),cases:[],errors:[]};const save=()=>fs.writeFileSync(path.join(out,"receipt.json"),JSON.stringify(receipt,null,2)+"\n");
(async()=>{let context;try{
 assert.equal(require("playwright/package.json").version,"1.58.0");
 context=await chromium.launchPersistentContext(path.join(out,"profile"),{executablePath:chrome,channel:"chromium",headless:true,viewport:{width:568,height:320},deviceScaleFactor:3,isMobile:true,hasTouch:true,args:["--no-sandbox","--disable-dev-shm-usage"],serviceWorkers:"block"});
 const page=context.pages()[0]||await context.newPage();await page.setContent('<!doctype html><meta name="viewport" content="width=device-width"><button id="probe" style="position:fixed;left:8px;top:8px;width:80px;height:80px">scope</button><script>window.state={trace:[],clicks:0,anchor:null,down:false,up:false,blocked:false};const button=document.getElementById("probe");for(const type of ["pointerdown","pointerup","click"]){document.addEventListener(type,e=>{const g=window.state;const now=Date.now(),ts=performance.timeOrigin+e.timeStamp,anchor=g.anchor,age=now-anchor,correct=e.target===button&&document.elementFromPoint(40,40)===button&&button.getBoundingClientRect().width>=44&&button.getBoundingClientRect().height>=44;const ok=!g.blocked&&e.isTrusted&&correct&&Number.isFinite(anchor)&&Number.isFinite(age)&&age>=-50&&age<=10000&&(e.type==="pointerdown"?!g.down:e.type==="pointerup"?g.down&&!g.up:g.down&&g.up);g.trace.push({type:e.type,epoch:ts,anchor,actualDelivered:now,age,isTrusted:e.isTrusted,pointerType:e.pointerType??null,ok:!!ok});if(!ok){g.blocked=true;e.preventDefault();e.stopImmediatePropagation();return;}if(e.type==="pointerdown"){g.down=true;}if(e.type==="pointerup")g.up=true;},true);}button.addEventListener("click",()=>window.state.clicks++);</script>');
 const cdp=await context.newCDPSession(page);
 for(const [label,offset,expected] of [["actual explicit fresh anchor",2300,1],["actual explicit stale anchor",11000,0],["actual missing anchor",null,0]]){
  await page.evaluate(()=>window.state={trace:[],clicks:0,anchor:null,down:false,up:false,blocked:false});
  const anchor=offset===null?null:Date.now()-offset,actualDispatch=Date.now();
  // Same actual CDP transport: queue a QA-only anchor install, then trusted
  // raw touch, without awaiting the evaluation response. No command calls.
  // The capture guard fails closed when delivery races or anchor is absent.
  const set=offset===null?Promise.resolve(null):cdp.send("Runtime.evaluate",{expression:"window.state.anchor="+JSON.stringify(anchor),returnByValue:true});
  const down=cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:40,y:40,id:1,radiusX:1,radiusY:1,force:1}]});
  await Promise.all([set,down]);
  await cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]});
  const s=await page.evaluate(()=>window.state);
  receipt.cases.push({label,anchor,actualDispatch,state:s,expected});save();
  assert(s.trace[0]?.type==="pointerdown"&&s.trace[0].isTrusted&&s.trace[0].pointerType==="touch"&&s.trace[0].anchor===anchor);
  assert.equal(s.clicks,expected);
  if(expected)assert(s.trace.every(x=>x.ok)&&s.trace.some(x=>x.type==="click"));
  else assert(s.blocked&&!s.trace[0].ok&&(anchor===null||s.trace[0].age>10000));
 }
 await cdp.detach();receipt.complete=true;receipt.actual_anchor_order_validated=true;receipt.actual_stale_and_missing_click_prevented=true;save();
}catch(e){receipt.errors.push(String(e));save();process.exitCode=1;}finally{if(context)await context.close();}})();
