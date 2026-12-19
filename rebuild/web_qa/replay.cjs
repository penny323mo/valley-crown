const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try {
 for(const [width,height,mobile] of [[960,540,false],[844,390,true],[568,320,true]]){
  const page=await browser.newPage({viewport:{width,height},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1});
  const errs=[]; page.on('pageerror',e=>errs.push(String(e)));
  await page.goto('http://127.0.0.1:8080',{waitUntil:'domcontentloaded',timeout:60000});
  await page.waitForFunction(()=>window.__frontierQA?.buttons,null,{timeout:90000});
  const state=()=>page.evaluate(()=>window.__frontierQA);
  async function click(pt){
   assert(pt,'expected target');
   const canvas=page.locator('canvas'); const bb=await canvas.boundingBox();
   const pixels=await canvas.evaluate(c=>[c.width,c.height]);
   const [x,y]=pt.map((q,i)=>q/pixels[i]*(i?bb.height:bb.width)+(i?bb.y:bb.x));
   assert(x>=0&&y>=0&&x<width&&y<height, 'target outside viewport '+[x,y]);
   console.log(JSON.stringify({phase:"tap",width,height,mobile,pointer:[x,y],requested:pt,canvasRect:bb,pixels}));
   if(mobile) await page.touchscreen.tap(x,y); else await page.mouse.click(x,y);
  }
  const start=(await state()).buttons;
  await click(start.begin_wardens || start[Object.keys(start).find(k=>/March with Stoneward/i.test(k))]);
  await page.waitForFunction(()=>window.__frontierQA.deployed&&window.__frontierQA.units.length>=2);
  await page.waitForFunction(()=>window.__frontierQA.units.every(u=>Math.hypot(u.pos[0]-u.goal[0],u.pos[1]-u.goal[1])<1.5));
  let pre=await state();
  const first=pre.units[0];
  await click(first.screen);
  try {
   await page.waitForFunction(()=>window.__frontierQA.selected.length>0,null,{timeout:7000});
  } catch (err) {
   console.error(JSON.stringify({phase:"selection-failure",width,height,first,observed:await state(),errors:errs}));
   throw err;
  }
  pre=await state();
  const chosen=pre.units.find(u=>pre.selected.includes(u.id));
  assert(chosen,'selected unit was not a current friendly');
  assert(pre.plots.length>=2);
  await click(pre.plots[0]);
  await page.waitForFunction(({id,pos})=>{let u=window.__frontierQA.units.find(i=>i.id===id);return u&&Math.hypot(...u.pos.map((x,i)=>x-pos[i]))>8;},chosen);
  const actions=(await state()).buttons;
  const build=actions.cottage || actions[Object.keys(actions).find(k=>/(cottage|house)/i.test(k))];
  await click(build);await click((await state()).plots.at(-1));
  await page.waitForFunction(()=>window.__frontierQA.jobs+window.__frontierQA.cottages>=1);
  await page.screenshot({path:'frontier-'+width+'x'+height+'.png'});
  if(mobile){
   const cdp=await page.context().newCDPSession(page);
   const old=await state(), px=Math.floor(width*0.5), py=Math.floor(height*0.43);
   const pair=(dist,shift=0)=>[{x:px-dist+shift,y:py,id:1},{x:px+dist+shift,y:py,id:2}];
   await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:pair(30)});
   await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:pair(48,16)});
   await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:pair(67,24)});
   await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
   await page.waitForFunction(z=>Math.abs(window.__frontierQA.zoom-z)>0.1,old.zoom,{timeout:10000});
   const after=await state();
   assert.deepEqual(after.selected,old.selected,'two fingers do not replace unit selection');
   assert.deepEqual(after.units.find(u=>u.id===chosen.id).goal,old.units.find(u=>u.id===chosen.id).goal,'camera gestures never issue a move order');
   console.log(JSON.stringify({phase:'two-finger-zoom',width,oldZoom:old.zoom,newZoom:after.zoom,selected:after.selected}));
  }
  assert.deepEqual(errs,[]);
  console.log(JSON.stringify({width,height,syntheticTouch:mobile,faction:true,move:true,construction:true}));
  await page.close();
 }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
