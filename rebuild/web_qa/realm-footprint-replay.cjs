'use strict';
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {writeFileSync}=require('node:fs');
const sourceCommit=process.env.GITHUB_SHA;
const close=(a,b,e)=>Math.hypot(a[0]-b[0],a[1]-b[1])<=e;
const cost=(before,after)=>before.wood+after.deposited_wood-before.deposited_wood-after.wood;
const log=p=>console.log(JSON.stringify(p));
const viewport={width:844,height:390};
(async()=>{
  assert.match(sourceCommit||'',/^[0-9a-f]{40}$/);
  const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  let page;
  try {
    const context=await browser.newContext({viewport,isMobile:true,hasTouch:true,deviceScaleFactor:1});
    await context.addInitScript(()=>{
      const names=[];
      Object.defineProperty(window,'__realmIdbOpens',{value:names});
      const open=IDBFactory.prototype.open;
      IDBFactory.prototype.open=function(name,...args){names.push(String(name));return open.call(this,name,...args);};
    });
    page=await context.newPage();
    const errors=[];
    page.on('pageerror',error=>errors.push(String(error)));
    page.on('console',msg=>{if(/SCRIPT ERROR|Parse Error|CONTEXT_LOST_WEBGL|shader compilation/i.test(msg.text()))errors.push(msg.text());});
    page.on('dialog',dialog=>{errors.push('Unexpected dialog '+dialog.type());void dialog.dismiss().catch(()=>{});});
    await page.goto('http://127.0.0.1:8080/',{waitUntil:'domcontentloaded',timeout:60000});
    const wait=async (f,arg,timeout=20000)=>page.waitForFunction(f,arg,{timeout,polling:180});
    const read=()=>page.evaluate(()=>window.__realmFootprintQA);
    async function css(pt){
      assert(pt&&pt.length===2,'Missing touch coordinate');
      const canvas=page.locator('canvas'), [w,h]=await canvas.evaluate(c=>[c.width,c.height]);
      const box=await canvas.boundingBox(), [x,y]=pt;
      const actual=[box.x+x/w*box.width,box.y+y/h*box.height];
      assert(actual[0]>8&&actual[0]<836&&actual[1]>8&&actual[1]<382,'tap off active mobile viewport');
      return actual;
    }
    async function tap(pt){await page.touchscreen.tap(...await css(pt));}
    const guided=process.env.VC_REALM_CURRENT_CLEAN==='1', coords={};
    const screenshot=(tag)=>page.screenshot({path:'frontier-footprint-'+tag+'.png',timeout:10000});
    await wait(()=>window.__realmFootprintQA?.buttons?.begin_wardens,undefined,85000);
    if(guided)coords.begin=await css((await read()).buttons.begin_wardens);
    await tap((await read()).buttons.begin_wardens);
    await wait(()=>{const s=window.__realmFootprintQA;return s.deployed&&s.faction==='wardens'&&s.buttons.barracks&&!s.placing;});
    const round=await read();
    assert.equal(round.home_only,true);
    assert.equal(round.own.length,0);
    if(guided)coords.buildInitial=await css(round.buttons.barracks);
    await tap(round.buttons.barracks);
    await wait(()=>{const s=window.__realmFootprintQA;return s.placing&&s.kind==='barracks'&&s.plots.length===1&&s.wood>=70;});
    const armed=await read(), plot=armed.plots[0];
    assert.equal(armed.own.length,0);
    assert(plot.first.clear&&plot.first.visible&&plot.first.on_canvas);
    await screenshot('01-first-armed');
    if(guided)coords.first=await css(plot.first.at);
    await tap(plot.first.at);
    await wait(()=>{const s=window.__realmFootprintQA;return s.own.length===1&&!s.placing;});
    const first=await read();
    assert(close(first.own[0],plot.first.ground,1.8),'first tap did not create a foundation at selected plot');
    assert(Math.abs(cost(armed,first)-70)<0.001,'first foundation did not charge exactly 70 real wood');
    log({phase:'realm-footprint-first-paid',time:first.sim_time,wood:first.wood,deposited:first.deposited_wood,anchor:first.own[0]});
    await wait(()=>{const s=window.__realmFootprintQA;return s.completed_count===1&&s.wood>=70&&s.buttons.barracks;},undefined,200000);
    const woodReady=await read();
    assert(woodReady.deposited_wood>=65,'second barracks must be funded by actual home timber');
    if(guided)coords.buildAgain=await css(woodReady.buttons.barracks);
    await tap(woodReady.buttons.barracks);
    await wait(()=>{const s=window.__realmFootprintQA;return s.placing&&s.plots.length===2;});
    const gap=await read(), pair=gap.plots.find(p=>p.side===plot.side);
    assert(pair&&gap.own.length===1&&gap.wood>=70&&gap.home_only);
    assert(pair.near.visible&&pair.near.on_canvas&&pair.near.old_valid&&!pair.near.clear,
      '2.30 old-valid plot is not an actionable overlap witness '+JSON.stringify(pair));
    assert(pair.wide.visible&&pair.wide.on_canvas&&pair.wide.old_valid&&pair.wide.clear,
      '2.85m plot is not eligible '+JSON.stringify(pair));
    if(guided){coords.near=await css(pair.near.at);coords.wide=await css(pair.wide.at);}
    await tap(pair.near.at);
    await wait(pageInputs=>{
      const s=window.__realmFootprintQA;
      return s.serial>pageInputs.serial&&s.touch.length===2&&
        Math.hypot(s.touch[0]-pageInputs.at[0],s.touch[1]-pageInputs.at[1])<3&&
        s.hint==='此處有地形、樹木或建築阻擋。';
    },{serial:gap.serial,at:pair.near.at});
    const denied=await read();
    assert(denied.placing&&denied.kind==='barracks');
    assert.deepEqual(denied.own,first.own);
    assert.deepEqual(denied.camera,gap.camera);
    assert(Math.abs(cost(gap,denied))<0.001,'refused footprint caused debit');
    await screenshot('02-overlap-230-rejected');
    await tap(pair.wide.at);
    await wait(()=>{const s=window.__realmFootprintQA;return s.own.length===2&&!s.placing;});
    const paid=await read();
    assert.deepEqual(paid.own[0],first.own[0]);
    assert(close(paid.own[1],pair.wide.ground,1.8),'accepted touch did not create chosen wider footprint');
    assert(Math.abs(Math.hypot(paid.own[1][0]-paid.own[0][0],paid.own[1][1]-paid.own[0][1])/33-2.85)<0.055,
      'newly recorded paid ground differs from 2.85m target');
    assert(Math.abs(cost(denied,paid)-70)<0.001,'wider placement did not charge exactly once');
    assert.equal(paid.home_only,true);
    await screenshot('03-clear-285-paid');
    await wait(()=>window.__realmFootprintQA.completed_count===2,undefined,160000);
    const done=await read();
    assert.deepEqual(done.own,paid.own);
    assert(Math.abs(cost(paid,done))<0.001,'completion caused second debit');
    assert.deepEqual(await page.evaluate(()=>window.__realmIdbOpens),[],'isolated replay should not open IndexedDB');
    assert.deepEqual(errors,[]);
    await screenshot('04-clear-285-complete');
    const result={sourceCommit,scope:'local isolated Realm diagnostic export; observer reads only; real mobile touch at 844×390; Chromium SwiftShader, not device or public',viewport,
      faction:done.faction,camera:gap.camera,provenance:{first:armed.sim_time,refusal:denied.sim_time,paid:paid.sim_time,complete:done.sim_time},
      first:done.own[0],near:pair.near.ground,wider:done.own[1],depositedWood:done.deposited_wood,debits:[70,0,70],ownedBarracks:done.completed_count};
    writeFileSync('frontier-footprint-proof.json',JSON.stringify(result,null,2)+'\n');
    if(guided)writeFileSync('frontier-footprint-guide.json',JSON.stringify({sourceCommit,coords,rejectedMinWood:denied.wood},null,2)+'\n');
    log(result);
  } catch(error){
    if(page){
      const last=await page.evaluate(()=>window.__realmFootprintQA).catch(()=>null);
      console.error(JSON.stringify({phase:'realm-footprint-failure',error:String(error),last}));
      await page.screenshot({path:'frontier-footprint-failed.png',timeout:5000}).catch(()=>{});
    }
    throw error;
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
