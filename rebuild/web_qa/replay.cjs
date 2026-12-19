const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try {
 for(const [width,height,mobile] of [[844,390,true],[568,320,true],[960,540,false]]){
  const page=await browser.newPage({viewport:{width,height},hasTouch:mobile,isMobile:mobile,deviceScaleFactor:1});
  const errs=[]; page.on('pageerror',e=>errs.push(String(e)));
  await page.goto('http://127.0.0.1:8080',{waitUntil:'domcontentloaded',timeout:60000});
  await page.waitForFunction(()=>window.__frontierQA?.buttons,null,{timeout:90000});
  const state=()=>page.evaluate(()=>window.__frontierQA);
  async function browserPoint(pt){
   assert(pt,'expected target');
   const canvas=page.locator('canvas'); const bb=await canvas.boundingBox();
   const pixels=await canvas.evaluate(c=>[c.width,c.height]);
   const [x,y]=pt.map((q,i)=>q/pixels[i]*(i?bb.height:bb.width)+(i?bb.y:bb.x));
   assert(x>=0&&y>=0&&x<width&&y<height, 'target outside viewport '+[x,y]);
   return {x,y,bb,pixels};
  }
  async function click(pt){
   const {x,y,bb,pixels}=await browserPoint(pt);
   console.log(JSON.stringify({phase:"tap",width,height,mobile,pointer:[x,y],requested:pt,canvasRect:bb,pixels}));
   if(mobile) await page.touchscreen.tap(x,y); else await page.mouse.click(x,y);
  }
  const opened=await state();
  const surface=await page.locator('canvas').evaluate(c=>[c.width,c.height]);
  const [ox,oy,aw,ah]=opened.active_rect;
  assert(Math.abs(ox)<=2 && Math.abs(oy)<=2 && Math.abs(aw-surface[0])<=2 && Math.abs(ah-surface[1])<=2,
    'Godot active area must fill canvas: '+JSON.stringify({surface,active:opened.active_rect}));
  console.log(JSON.stringify({phase:'active-viewport',width,height,canvasPixels:surface,active:opened.active_rect}));
  const start=opened.buttons;
  await click(start.begin_wardens || start[Object.keys(start).find(k=>/March with Stoneward/i.test(k))]);
  await page.waitForFunction(()=>window.__frontierQA.deployed&&window.__frontierQA.units.length>=2);
  await page.waitForFunction(()=>window.__frontierQA.units.every(u=>Math.hypot(u.pos[0]-u.goal[0],u.pos[1]-u.goal[1])<1.5));
  const idle=await state();
  assert(idle.plots.length>0 && idle.selected.length===0);
  await click(idle.plots[0]);
  await page.waitForFunction(()=>window.__frontierQA.hint==='先選取部隊，再下達命令。',null,{timeout:7000});
  const afterIdleTap=await state();
  assert.deepEqual(afterIdleTap.rally,idle.rally,'an unselected ground tap cannot reset the rally point');
  assert.deepEqual(afterIdleTap.units.map(u=>u.goal),idle.units.map(u=>u.goal),'an unselected ground tap cannot move the whole army');
  console.log(JSON.stringify({phase:'no-global-move-without-selection',width,height}));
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
  let group=[];
  const cdp=mobile?await page.context().newCDPSession(page):null;
  if(cdp){
   // Select both already settled opening troops with one continuous contact.
   // This changes the one-unit selection established by the previous tap.
   assert.equal(pre.selected.length,1);
   group=pre.units.slice(0,2);
   const pts=await Promise.all(group.map(u=>browserPoint(u.screen)));
   const low={x:Math.floor(Math.min(...pts.map(p=>p.x))-12),y:Math.floor(Math.min(...pts.map(p=>p.y))-13)};
   const high={x:Math.ceil(Math.max(...pts.map(p=>p.x))+12),y:Math.ceil(Math.max(...pts.map(p=>p.y))+13)};
   assert(low.x>=0&&low.y>=0&&high.x<width&&high.y<height,'drag box outside the canvas');
   const send=(type,p)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:p?[{...p,id:19}]:[]});
   await send('touchStart',low);
   try {
    await send('touchMove',{x:Math.round((low.x+high.x)/2),y:Math.round((low.y+high.y)/2)});
    await send('touchMove',high);
    await page.screenshot({path:'frontier-drag-active-'+width+'x'+height+'.png'});
   } finally {await send('touchEnd',null);}
   try{
    await page.waitForFunction(ids=>ids.every(id=>window.__frontierQA.selected.includes(id)),group.map(u=>u.id),{timeout:12000});
   }catch(err){
    console.error(JSON.stringify({phase:'drag-box-failure',width,low,high,expected:group.map(u=>u.id),observed:await state()}));throw err;
   }
   pre=await state();
   console.log(JSON.stringify({phase:'one-finger-drag-box',width,height,low,high,selected:pre.selected}));
  }
  assert(pre.plots.length>=2);
  await click(pre.plots[0]);
  await page.waitForFunction(({id,pos})=>{let u=window.__frontierQA.units.find(i=>i.id===id);return u&&Math.hypot(...u.pos.map((x,i)=>x-pos[i]))>8;},chosen);
  if(cdp){
   const changed=({before,after})=>Math.hypot(before[0]-after[0],before[1]-after[1]);
   await page.waitForFunction(group=>group.every(old=>{
    const current=window.__frontierQA.units.find(u=>u.id===old.id);
    return current && Math.hypot(current.goal[0]-old.goal[0],current.goal[1]-old.goal[1])>12 && Math.hypot(current.pos[0]-old.pos[0],current.pos[1]-old.pos[1])>8;
   }),group,{timeout:20000});
   const post=await state();
   assert(group.every(old=>post.selected.includes(old.id)));
   console.log(JSON.stringify({phase:'move-after-box',width,height,group:group.map(old=>{const u=post.units.find(x=>x.id===old.id);return {id:u.id,goalDelta:changed({before:old.goal,after:u.goal}),displacement:changed({before:old.pos,after:u.pos})};})}));
   await page.screenshot({path:'frontier-box-move-'+width+'x'+height+'.png'});
  }
  if(!(await state()).buttons.cottage)await click((await state()).buttons.tab_build);
  await page.waitForFunction(()=>window.__frontierQA.buttons.cottage);
  const actions=(await state()).buttons;
  const build=actions.cottage || actions[Object.keys(actions).find(k=>/(cottage|house)/i.test(k))];
  if(mobile){
   for(const key of ['cottage','barracks','stable','tab_build','tab_army','tab_labor']){
    const box=(await state()).hitboxes[key];
    assert(box&&box[2]*width/surface[0]>=44&&box[3]*height/surface[1]>=44,'touch target too small: '+JSON.stringify({width,key,box}));
   }
   const initial=await state();
   await click(build);
   await page.waitForFunction(()=>window.__frontierQA.placement&&window.__frontierQA.buttons.cancel_build);
   const placing=await state();
   const cancelTarget=placing.hitboxes.cancel_build;
   assert(cancelTarget && cancelTarget[2]*width/surface[0]>=44 && cancelTarget[3]*height/surface[1]>=44,'cancel touch target too small');
   assert(!placing.buttons.tab_build&&!placing.buttons.cottage,'other commands still occupy the placement screen');
   await page.screenshot({path:'frontier-compact-placement-'+width+'x'+height+'.png'});
   await click(placing.buttons.cancel_build);
   await page.waitForFunction(()=>!window.__frontierQA.placement);
   const cancelled=await state();
   assert.equal(cancelled.player_foundations,initial.player_foundations,'cancel did not create a player construction job');
   assert.equal(cancelled.player_cottages,initial.player_cottages,'cancel did not advance player cottage construction');
   assert(cancelled.bank[1]>=initial.bank[1],'cancel did not spend wood');
   console.log(JSON.stringify({phase:'build-cancel-safe',width,height,targets:cancelled.hitboxes}));
  }
  const beforeCottage=(await state()).player_cottages;
  await click(build);
  await page.waitForFunction(()=>window.__frontierQA.placement);
  await click((await state()).plots.at(-1));
  await page.waitForFunction(n=>window.__frontierQA.player_cottages===n+1,beforeCottage);
  console.log(JSON.stringify({phase:'paid-player-cottage',width,height,playerCottages:(await state()).player_cottages}));
  await page.screenshot({path:'frontier-'+width+'x'+height+'.png'});
  if(process.env.FRONTIER_FULL_MATCH==='1' && !mobile){
   // Keep playing by real input: finish the cottage, save timber, add a barracks, then train.
   try {
    await page.waitForFunction(()=>window.__frontierQA.results_visible ||
      (window.__frontierQA.bank[1]>=70&&window.__frontierQA.plots.length>0),null,{timeout:160000});
    let battle=await state();
    if(!battle.results_visible){
     await click(battle.buttons.barracks);await click(battle.plots[0]);
     await page.waitForFunction(()=>window.__frontierQA.results_visible ||
       window.__frontierQA.construction.some(([kind,team])=>kind==='barracks'&&team===0) ||
       window.__frontierQA.production.includes('barracks'),null,{timeout:15000});
     console.log(JSON.stringify({phase:'paid-barracks',construction:(await state()).construction}));
     await page.waitForFunction(()=>window.__frontierQA.results_visible ||
       (window.__frontierQA.production.includes('barracks')&&window.__frontierQA.bank[0]>=30&&window.__frontierQA.bank[1]>=20),null,{timeout:140000});
     battle=await state();
     if(!battle.results_visible){
    if(!(await state()).buttons.spear)await click((await state()).buttons.tab_army);
    await page.waitForFunction(()=>window.__frontierQA.buttons.spear);
      await click((await state()).buttons.spear);
      console.log(JSON.stringify({phase:'recruit-from-barracks',production:battle.production,bank:battle.bank}));
      await page.screenshot({path:'frontier-full-barracks.png'});
     }
    }
   } catch (err) {
    console.error(JSON.stringify({phase:'active-match-actions-failure',state:await state()}));
    throw err;
   }
   // No time changes or internal model mutations. Play the normal real-time match.
   // A legitimate AI defeat is sufficient; if the AI is passive, await dusk.
   const early=await state();
   const start=Date.now();
   let ended=early;
   let lastProgressAt=start, lastReportAt=start, lastSession=early.session_time;
   const budget=Number(process.env.FRONTIER_MATCH_WALL_MS ?? 30*60*1000);
   assert(Number.isFinite(budget)&&budget>0,'invalid full match wall budget');
   while(Date.now()-start<budget){
    ended=await state();
    if(ended.results_visible)break;
    const sampled=Date.now();
    if(ended.session_time>=lastSession+0.05){
     lastProgressAt=sampled;
     lastSession=ended.session_time;
    }
    if(sampled-lastReportAt>=30000){
     console.log(JSON.stringify({phase:'full-match-progress',seconds:ended.session_time,wallMs:sampled-start}));
     lastReportAt=sampled;
    }
    assert(sampled-lastProgressAt<90000,'Match simulation stopped for 90 seconds; latest state '+JSON.stringify(ended));
    await page.waitForTimeout(2500);
   }
   assert(ended.results_visible,'Match wall budget exhausted before result; latest state '+JSON.stringify(ended));
   assert([0,1,2].includes(ended.outcome) && ['territory','keep','time_camps','time_draw'].includes(ended.outcome_reason));
   assert(ended.session_time>0&&ended.session_time<=721,'normal simulation bounds');
   console.log(JSON.stringify({phase:'full-match',seconds:ended.session_time,wallMs:Date.now()-start,outcome:ended.outcome,reason:ended.outcome_reason,title:ended.result_title}));
   await page.screenshot({path:'frontier-full-result.png'});
   await click(ended.buttons['再戰一場']);
   await page.waitForFunction(f=>{const n=window.__frontierQA;return n&&n.deployed&&!n.results_visible&&n.faction===f&&n.session_time<30&&n.construction.every(([,team])=>team!==0)&&n.production.length===0&&n.units.length===2&&n.selected.length===0},ended.faction,{timeout:15000});
   const fresh=await state();
   assert.equal(fresh.outcome,-1);
   await page.screenshot({path:'frontier-full-rematch.png'});
   console.log(JSON.stringify({phase:'full-rematch',after:fresh.session_time,faction:fresh.faction,outcome:fresh.outcome}));
  }
  if(mobile){
   for(const x of [24,width-24]){
    const y=Math.round(height*0.48);
    const expected=[x*surface[0]/width,y*surface[1]/height];
    await page.touchscreen.tap(x,y);
    await page.waitForFunction(pt=>window.__frontierQA.last_touch?.every((n,i)=>Math.abs(n-pt[i])<=2),expected,{timeout:7000});
    console.log(JSON.stringify({phase:'edge-touch',width,height,expected,seen:(await state()).last_touch}));
   }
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
  const chartBefore=await state();
  assert(chartBefore.overview && chartBefore.overview.friendly_units===chartBefore.units.length);
  const [mx,my,mw,mh]=chartBefore.overview.rect;
  assert(mw>=72 && mh>=38 && mx+mw<=surface[0] && my+mh<=surface[1],
    'tactical overview not inside the playable canvas: '+JSON.stringify(chartBefore.overview));
  const side=chartBefore.pan[0]>0 ? 0.22 : 0.81;
  await click([mx+mw*side,my+mh*0.47]);
  await page.waitForFunction(({pan,frame})=>{
    const next=window.__frontierQA;
    return next.overview && Math.abs(next.pan[0]-pan[0])>1 &&
      next.overview.frame.some((v,i)=>Math.abs(v-frame[i])>0.03);
  },{pan:chartBefore.pan,frame:chartBefore.overview.frame},{timeout:9000});
  const chartAfter=await state();
  assert.deepEqual(chartAfter.selected,chartBefore.selected,'overview tap changed combat selection');
  assert.deepEqual(chartAfter.rally,chartBefore.rally,'overview tap changed rally');
  const beforeGoals=new Map(chartBefore.units.map(u=>[u.id,u.goal]));
  for (const u of chartAfter.units) if(beforeGoals.has(u.id))assert.deepEqual(u.goal,beforeGoals.get(u.id),'overview tap ordered troops');
  console.log(JSON.stringify({phase:'overview-camera-only',width,height,rect:chartBefore.overview.rect,from:chartBefore.pan,to:chartAfter.pan}));
  await page.screenshot({path:'frontier-overview-'+width+'x'+height+'.png'});
  assert.deepEqual(errs,[]);
  console.log(JSON.stringify({width,height,syntheticTouch:mobile,faction:true,move:true,construction:true}));
  await page.close();
 }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
