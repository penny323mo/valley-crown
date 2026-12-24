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
  return page.evaluate(()=>{
    const state=window.__teamWebQA, optional=window.__teamFifthQA;
    return state&&optional ? {...state,fifth:optional.marker,fifth_setup:optional.setup} : state;
  });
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
// The model advances by ticks while SwiftShader rendering consumes wall time.
const MAX_BUILD_TICKS = 360; // 36 game seconds incl. travel, never wall seconds.
const WALL_BUILD_WATCHDOG_MS = 360000;
const ownBarracks = (state,padIndex) => state?.sites.find(s=>s.kind==='barracks'&&s.pad_index===padIndex);
const pointIn = ([x,y],[left,top,w,h]) => x>=left && x<left+w && y>=top && y<top+h;
const canvasWorkPoint = (point,state) => pointIn(point,state.active) &&
  !state.blocked_rects.some(rect=>pointIn(point,rect)) &&
  point[0]>14 && point[0]<830 && point[1]>14 && point[1]<376;

// The calibrated *world* yard identity is retained. If its projected
// center now falls under the actual HUD, reframe using the real shipping
// two-finger gesture. Never tap through the HUD, select an easier yard,
// alter the observer/model, or waive any payment/completion assertion.
const targetHasMargin=(p,state)=>[-8,0,8].every(dx=>[-8,0,8].every(dy=>canvasWorkPoint([p[0]+dx,p[1]+dy],state)));
function planCalibratedReframe(state,padIndex) {
  const pad=state.pads[padIndex];
  assert(pad&&pad.length===2);
  // Deterministic candidate translation, largest useful central clearance
  // first. All gesture coordinates come from the actual observed HUD mask.
  const shifts=[[0,-96],[0,-72],[0,-120],[0,-48],[0,96],[0,72],[0,120],[0,48],
    [-96,0],[96,0],[-72,-72],[72,-72],[-72,72],[72,72],[-144,0],[144,0]];
  for(const [dx,dy] of shifts) {
    if(!targetHasMargin([pad[0]+dx,pad[1]+dy],state))continue;
    for(const x of [420,360,480,300,540,240,600])for(const y of [230,200,260,170,140,290]) {
      const from=[[x-32,y],[x+32,y]];
      const steps=Array.from({length:7},(_,i)=>from.map(([a,b])=>[Math.round(a+dx*i/6),Math.round(b+dy*i/6)]));
      if(steps.every(pair=>pair.every(p=>targetHasMargin(p,state))))return {dx,dy,steps};
    }
  }
  return null;
}
async function reframeCalibratedPad(page,state,n,padIndex,selected) {
  const events=[];
  if(canvasWorkPoint(state.pads[padIndex],state))return {state,events};
  await page.screenshot({path:save('diagnostic-team-'+n+'-calibrated-pad-obstructed')});
  for(let attempt=1;attempt<=3;attempt++) {
    const before=state,plan=planCalibratedReframe(before,padIndex);
    if(!plan)break;
    assert.equal(before.pending,'barracks');assert.equal(before.selected,selected);
    assert.equal(before.players,n);assert.equal(before.sites.length,0);
    const cdp=await page.context().newCDPSession(page);
    const send=(type,pair)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pair.map(([x,y],i)=>({x,y,id:41+i}))});
    try {
      await send('touchStart',plan.steps[0]);
      for(const points of plan.steps.slice(1)){
        await send('touchMove',points);
        await new Promise(resolve=>setTimeout(resolve,70));
      }
    } finally { await send('touchEnd',[]);await cdp.detach(); }
    await wait(page,serial=>window.__teamWebQA.serial>=serial+2,before.serial,16000);
    state=await observe(page);
    // A real two-finger pan is not an implicit placement or command.
    assert.equal(state.players,n);assert.equal(state.winner,-1);
    assert.equal(state.pending,'barracks');assert.equal(state.selected,selected);
    assert.equal(state.sites.length,before.sites.length);
    const deposited=state.deposited_wood-before.deposited_wood;
    assert(Number.isInteger(deposited)&&deposited>=0);
    assert.equal(before.bank[1]+deposited-state.bank[1],0,'camera reframe must not charge for construction');
    assert(state.focus.some((v,i)=>Math.abs(v-before.focus[i])>0.15),'real camera did not move');
    assert(Math.abs(state.zoom-before.zoom)<0.05,'constant-separation reframe unexpectedly changed zoom');
    const target=state.pads[padIndex];
    assert(Math.hypot(target[0]-before.pads[padIndex][0],target[1]-before.pads[padIndex][1])>14,
      'calibrated world pad did not move on screen');
    const event={attempt,padIndex,gesture:plan.steps,from:before.pads[padIndex],to:target,
      focus:[before.focus,state.focus],zoom:[before.zoom,state.zoom],blockedRects:state.blocked_rects,
      beforeTick:before.ticks,afterTick:state.ticks,charged:0,selected,statePending:state.pending};
    events.push(event);
    console.log(JSON.stringify({phase:'team-calibrated-pad-reframe',n,...event}));
    await page.screenshot({path:save('diagnostic-team-'+n+'-calibrated-pad-reframe-'+attempt)});
    if(targetHasMargin(target,state))return {state,events};
  }
  console.error(JSON.stringify({phase:'team-calibrated-pad-still-obstructed',n,padIndex,events,final:state}));
  await page.screenshot({path:save('diagnostic-team-'+n+'-calibrated-pad-hold'),timeout:10000}).catch(()=>{});
  throw Error('same calibrated yard could not be reached by bounded real two-finger reframe');
}

// Taking over an already-paid site requires empty hands; paying for new
// construction may first deliver the selected worker's current bundle.
const eligibleWorker=(w,allowCargo)=>allowCargo ? w.mode!=='build' : w.can_resume;
async function pickWorker(page,state,near=null,timeout=26000,allowCargo=false) {
  const deadline=Date.now()+timeout, misses=[], attempted=new Map();
  while(Date.now()<deadline){
    state=await observe(page);
    const current=state.workers.find(w=>w.id===state.selected&&eligibleWorker(w,allowCargo));
    if(current)return {worker:current,state};
    const workers=state.workers.filter(w=>eligibleWorker(w,allowCargo)&&canvasWorkPoint(w.at,state));
    workers.sort((a,b)=>(attempted.get(a.id)||0)-(attempted.get(b.id)||0) ||
      (near ? Math.hypot(a.at[0]-near[0],a.at[1]-near[1])-Math.hypot(b.at[0]-near[0],b.at[1]-near[1]) : a.id-b.id));
    const tried=workers[0];
    if(!tried){
      await wait(page,serial=>window.__teamWebQA.serial>serial,state.serial,4000).catch(()=>{});
      continue;
    }
    attempted.set(tried.id,(attempted.get(tried.id)||0)+1);
    await click(page,tried.at);
    await wait(page,([serial,id])=>window.__teamWebQA.serial>serial&&window.__teamWebQA.selected===id,
      [state.serial,tried.id],2200).catch(()=>{});
    const live=await observe(page);
    const worker=live.workers.find(w=>w.id===live.selected&&eligibleWorker(w,allowCargo));
    if(live.serial>state.serial && worker && live.selected!==state.selected)return {worker,state:live};
    misses.push({candidate:tried,serial:state.serial,afterSerial:live.serial,tick:live.ticks,selected:live.selected,visible:live.workers});
  }
  console.error(JSON.stringify({phase:'team-worker-miss',players:state.players,misses,final:state}));
  return null;
}
async function touchReplacement(page,padIndex,site,state) {
  if(!canvasWorkPoint(site.at,state))throw Error('abandoned foundation outside action area');
  const picked=await pickWorker(page,state,site.at,11000);
  if(!picked)return null;
  const worker=picked.worker;
  {
    const before=await observe(page);
    const abandoned=ownBarracks(before,padIndex);
    if(!abandoned || abandoned.builder!==site.builder || abandoned.builder_health>0) return null;
    if(!before.workers.some(w=>w.id===worker.id&&w.can_resume))return null;
    await click(page,abandoned.at);
    try {
      await wait(page,([pad,id])=>window.__teamWebQA?.sites.some(s=>s.kind==='barracks'&&s.pad_index===pad&&s.builder===id),[padIndex,worker.id],5200);
    } catch { return null; }
    const after=await observe(page);
    const resumed=ownBarracks(after,padIndex);
    assert.equal(after.sites.length,before.sites.length,'touch recovery must not create a duplicate');
    assert(resumed.remaining<=abandoned.remaining,'touch recovery must preserve work already done');
    const deposit=after.deposited_wood-before.deposited_wood;
    assert(Number.isInteger(deposit)&&deposit>=0,'invalid intervening wood deposits on recovery');
    assert.equal(before.bank[1]+deposit-after.bank[1],0,'touch recovery must not charge again');
    const event={from:site.builder,to:worker.id,before:abandoned.remaining,after:resumed.remaining,charged:0,tick:after.ticks};
    console.log(JSON.stringify({phase:'team-barracks-resumed',...event}));
    return event;
  }
  return null;
}
async function completePaidSite(page,n,paid,padIndex,worker) {
  const begin=Date.now(), recovered=[];
  let lastTick=paid.ticks, lastTickAt=begin, lastReport=0, state=paid, expectedBuilder=worker, nextTryTick=0;
  try {
    for (;;) {
      state=await observe(page);
      const now=Date.now();
      const site=ownBarracks(state,padIndex);
      assert(site,'the exact paid site disappeared');
      assert.equal(state.sites.length,paid.sites.length,'same paid site count must survive the replay');
      assert.equal(site.builder,expectedBuilder,'builder can only change via the verified real resume tap');
      const elapsedTicks=state.ticks-paid.ticks;
      assert(elapsedTicks>=0&&elapsedTicks<=MAX_BUILD_TICKS,'paid barracks exceeded '+MAX_BUILD_TICKS+' simulation ticks');
      if(site.done && site.remaining<=0.00001)return {elapsedTicks,wallMs:now-begin,recovered};
      assert.equal(state.winner,-1,'match ended before the paid barracks completed');
      assert(now-begin<WALL_BUILD_WATCHDOG_MS,'runner wall watchdog expired without proven completion');
      if(state.ticks>lastTick){lastTick=state.ticks;lastTickAt=now;}
      assert(now-lastTickAt<45000,'render runner stopped advancing the match clock');
      if(site.builder_health>0){
        assert.equal(site.builder_mode,'build','live builder stopped the accepted work order');
      } else if(state.ticks>=nextTryTick){
        nextTryTick=state.ticks+8;
        const resumed=await touchReplacement(page,padIndex,site,state);
        if(resumed){
          recovered.push(resumed);
          expectedBuilder=resumed.to;
        }
      }
      if(now-lastReport>=15000){
        lastReport=now;
        console.log(JSON.stringify({phase:'team-barracks-progress',players:n,elapsedTicks,wallMs:now-begin,site}));
      }
      await new Promise(resolve=>setTimeout(resolve,1500));
    }
  } catch(error) {
    console.error(JSON.stringify({phase:'team-barracks-failed',players:n,startTick:paid.ticks,recovered,last:state}));
    await page.screenshot({path:save('diagnostic-team-'+n+'-barracks-failed'),timeout:10000}).catch(()=>{});
    throw error;
  }
}
// Keep the suggested-yard completion contract distinct from free placement.
async function freeGround(page,n) {
  await switchMap(page,n===6?4:6);
  await switchMap(page,n);
  const ready=await observe(page);
  const picked=await pickWorker(page,ready,ready.free_plot?.at,26000,true);
  if(!picked)await page.screenshot({path:save('diagnostic-team-'+n+'-open-ground-no-worker'),timeout:10000}).catch(()=>{});
  assert(picked,'could not select a worker for unrestricted building');
  await click(page,center(picked.state.buttons['兵營']));
  await wait(page,()=>window.__teamWebQA.pending==='barracks');
  let armed,paid,target;
  let rejected=0;
  const tried=new Set();
  // Keep the exact same control plot whenever its live terrain/occupancy
  // permits the action. If it is unsuitable, use a witnessed replacement.
  const eligible=(p,s)=>p.terrain_clear && p.visible && p.occupied===0 &&
    p.clearance>p.yard_radius && canvasWorkPoint(p.at,s);
  for(let i=0;i<4;i++){
    const begin=await observe(page);
    const deadline=Date.now()+35000;
    let last=begin;
    target=null;
    do {
      last=await observe(page);
      assert.equal(last.players,n,'placement setup changed active map');
      assert.equal(last.pending,'barracks','placement did not stay armed');
      assert.equal(last.selected,picked.worker.id,'placement changed selection before touch');
      assert.equal(last.sites.length,0,'free placement must begin with an empty site list');
      const candidates=(last.free_plots||[]).filter(p=>eligible(p,last));
      target=last.bank[1]>=70 ? candidates.find(p=>!tried.has(p.cell.join(','))) ||
        candidates.find(p=>p.control) || candidates[0] : null;
      if(target){armed=last;break;}
      if(last.ticks-begin.ticks>160)break;
      await new Promise(resolve=>setTimeout(resolve,250));
    } while(Date.now()<deadline);
    if(!target) {
      console.error(JSON.stringify({phase:'open-ground-no-eligible-plot',n,seenTicks:last.ticks-begin.ticks,
        control:last.free_plot,plots:last.free_plots,bank:last.bank,selected:last.selected,sites:last.sites}));
      await page.screenshot({path:save('diagnostic-team-'+n+'-open-ground-no-eligible'),timeout:10000}).catch(()=>{});
      throw Error('no visible, clear, affordable non-suggested plot before bounded setup deadline');
    }
    tried.add(target.cell.join(','));
    console.log(JSON.stringify({phase:'open-ground-target',n,cell:target.cell,control:target.control,
      tick:armed.ticks,setupTicks:armed.ticks-begin.ticks,controlPlot:armed.free_plot}));
    await page.screenshot({path:save('diagnostic-team-'+n+'-open-ground-before'+(i===0?'':'-attempt-'+(i+1)))});
    await click(page,target.at);
    await wait(page,serial=>window.__teamWebQA.serial>=serial+2&&
      (window.__teamWebQA.sites.length>0||window.__teamWebQA.hint.startsWith('未能建造')),armed.serial,12000);
    paid=await observe(page);
    if(paid.sites.length>0)break;
    assert.equal(paid.pending,'barracks','a rejected tap unexpectedly exited build mode');
    assert.equal(armed.bank[1]+paid.deposited_wood-armed.deposited_wood-paid.bank[1],0,
      'a rejected placement changed the bank beyond real wood deposits');
    rejected++;
    console.log(JSON.stringify({phase:'open-ground-no-debit',n,cell:target.cell,tick:paid.ticks,rejected}));
  }
  if(!paid || paid.sites.length===0) {
    console.error(JSON.stringify({phase:'open-ground-miss',n,target,after:await observe(page)}));
    await page.screenshot({path:save('diagnostic-team-'+n+'-open-ground-miss')}).catch(()=>{});
    throw Error('no paid open-ground foundation after four bounded real-touch attempts');
  }
  assert.equal(paid.sites.length,1);
  assert.equal(paid.players,n,'placement changed the active map');
  assert.deepEqual(paid.focus,armed.focus,'placement moved the camera');
  assert.equal(paid.zoom,armed.zoom,'placement changed camera zoom');
  assert.equal(paid.pending,'');
  const [site]=paid.sites;
  assert.equal(site.kind,'barracks');
  assert.equal(site.builder,picked.worker.id);
  assert.equal(site.pad_index,-1);
  assert.deepEqual(site.cell,target.cell,'tapped ground must not silently snap into another cell');
  const deposited=paid.deposited_wood-armed.deposited_wood;
  assert(Number.isInteger(deposited)&&deposited>=0);
  const charged=armed.bank[1]+deposited-paid.bank[1];
  assert.equal(charged,70);
  await page.screenshot({path:save('diagnostic-team-'+n+'-open-ground-foundation')});
  return {cell:site.cell,padIndex:site.pad_index,clearance:target.clearance,yardRadius:target.yard_radius,charged,rejected,foundation:true,controlPlot:target.control,controlCell:armed.free_plot.cell};
}
async function diagnostic(page) {
  await boot(page,'/diagnostic/');
  await wait(page,()=>window.__teamWebQA?.players===4);
  assert.equal(await page.evaluate(()=>typeof window.__teamFifthQA),'undefined','standard diagnostic must not run optional fixture');
  const controls={};
  for(const n of [6,4]){
    const {state,chosen}=await switchMap(page,n);
    controls[n]=chosen;
    if(n===4)controls.statusOrigin=state.status_origin;
    await page.screenshot({path:save('diagnostic-team-'+n+'-opening')});
    assert(state.tactical && canvasWorkPoint(state.tactical.at,
      {...state,blocked_rects:state.blocked_rects.slice(0,2)}),'minimap destination is not tappable');
    await click(page,state.tactical.at);
    await wait(page,goal=>window.__teamWebQA.focus.every((p,i)=>Math.abs(p-goal[i])<1.8),state.tactical.goal,12000);
    const mini=await observe(page);
    assert.equal(mini.selected,state.selected,'minimap unexpectedly emitted selection');
    assert.equal(mini.zoom,state.zoom,'minimap unexpectedly changed zoom');
    await page.screenshot({path:save('diagnostic-team-'+n+'-after-minimap')});
    await click(page,center(mini.buttons['回主城']));
    await wait(page,goal=>window.__teamWebQA.focus.every((p,i)=>Math.abs(p-goal[i])<0.05),state.focus,12000);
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
    const picked=await pickWorker(page,ready);
    if(!picked)await page.screenshot({path:save('diagnostic-team-'+n+'-worker-miss')});
    assert(picked,'could not select a visible, eligible villager with browser touch');
    const selected=picked.worker.id;
    ready=picked.state;
    await click(page,center(ready.buttons['兵營']));
    await wait(page,()=>window.__teamWebQA.pending==='barracks');
    let armed=await observe(page);
    // Keep the live-AI completion test on each map's calibrated plot.
    // In six-seat mode the former index 2 was on the approach used in
    // the captured worker casualty; index 5 is the less exposed back plot.
    // The separate casualty/resume contracts still cover interrupted sites.
    const padIndex=n===6?5:2;
    const calibrated=await reframeCalibratedPad(page,armed,n,padIndex,selected);
    armed=calibrated.state;
    assert(canvasWorkPoint(armed.pads[padIndex],armed),
      'calibrated build plot is outside the usable canvas: '+JSON.stringify({n,padIndex,at:armed.pads[padIndex],blocked:armed.blocked_rects}));
    const before=armed.sites.length;
    assert.equal(before,0,'fresh player already owns a construction site');
    await click(page,armed.pads[padIndex]);
    try {
      await wait(page,start=>window.__teamWebQA.serial>start&&
        (window.__teamWebQA.sites.length>0 || !window.__teamWebQA.pending ||
          window.__teamWebQA.hint.startsWith('未能建造')),armed.serial,12000);
      assert((await observe(page)).sites.length>0,'tap did not create a paid foundation');
    } catch(error) {
      console.error(JSON.stringify({phase:'team-placement-miss',players:n,padIndex,selected,
        point:armed.pads[padIndex],before:armed,after:await observe(page)}));
      await page.screenshot({path:save('diagnostic-team-'+n+'-placement-miss'),timeout:10000}).catch(()=>{});
      throw error;
    }
    const paid=await observe(page);
    assert.equal(paid.sites.length,before+1,'one touch must create exactly one owned site');
    const site=paid.sites[before];
    assert.equal(site.kind,'barracks'); assert.equal(site.pad_index,padIndex); assert.equal(site.builder,selected);
    const deposited=paid.deposited_wood-armed.deposited_wood;
    assert(Number.isInteger(deposited)&&deposited>=0,'invalid intervening wood deposits');
    const charged=armed.bank[1]+deposited-paid.bank[1];
    console.log(JSON.stringify({phase:'team-barracks-ledger',players:n,padIndex,woodBefore:armed.bank[1],woodAfter:paid.bank[1],deposited,charged}));
    assert.equal(charged,70,'starting wood + actual worker deposits − ending wood must equal the barracks cost');
    const completion=await completePaidSite(page,n,paid,padIndex,selected);
    await page.screenshot({path:save('diagnostic-team-'+n+'-barracks-complete')});
    proof.diagnostic.push({players:n,teamButton:chosen,minimapPan:[state.focus,mini.focus],selectedWorker:selected,pan:[state.focus,panned.focus],zoom:[state.zoom,panned.zoom],wood:[armed.bank[1],paid.bank[1]],deposited,charged,padIndex,calibratedReframe:calibrated.events,completion,paidBarracksCompleted:true,openGround:await freeGround(page,n)});
  }
  return controls;
}
async function sixthSeatFifth(page){
  await boot(page,'/fifth/');
  await wait(page,()=>window.__teamFifthQA?.setup?.error ||
    window.__teamFifthQA?.setup && window.__teamWebQA?.players===6,undefined,110000);
  let s=await observe(page);
  const setup=s.fifth_setup;
  assert(!setup.error,JSON.stringify(setup));
  assert.equal(s.players,6);
  assert.equal(setup.enemyAI,false);
  assert.equal(setup.sites,4);
  assert.deepEqual(setup.pledges,[0,1,2,3]);
  assert.equal(setup.visible,setup.mask);
  assert.equal(setup.stockLeft,0,'actual remote timber should have been exhausted by the naturally funded setup');
  assert(setup.wood>=314 && setup.wood<=330,'wood ledger outside verified fixture range');
  assert.equal(75+setup.wood-25-(70+84+70+70),setup.bank[1]);
  assert.equal(s.fifth.visible,false,'not armed: marker must be hidden');
  assert.equal(s.sites.filter(q=>q.done).length,4);
  const worker=s.workers.find(q=>q.id===setup.worker);
  assert(worker && canvasWorkPoint(worker.at,s),'expected prepared worker is not visible at the actual browser touchpoint');
  await click(page,worker.at);
  await wait(page,id=>window.__teamWebQA?.selected===id,worker.id,10000);
  s=await observe(page);
  // Legacy brackets appear for both orders. Compare against the stable
  // order, not an empty UI, so the different pixels evidence this marker.
  await click(page,center(s.buttons['馬廄']));
  await wait(page,()=>window.__teamWebQA?.pending==='stable' && !window.__teamFifthQA?.marker?.visible,undefined,12000);
  s=await observe(page);
  const u=save('fifth-team-six-stable-control');
  await page.screenshot({path:u,timeout:18000});
  await click(page,center(s.buttons['兵營']));
  await wait(page,()=>window.__teamWebQA?.pending==='barracks' && window.__teamFifthQA?.marker?.visible,undefined,12000);
  const armed=await observe(page);
  assert.deepEqual(armed.active.map(Math.round),[0,0,844,390],'fifth started outside the target canvas');
  const point=armed.fifth.at;
  assert(Array.isArray(point)&&point.length===2&&point.every(Number.isFinite)&&
    point[0]>=31&&point[0]<813&&point[1]>=31&&point[1]<359&&canvasWorkPoint(point,armed),
    'fifth marker is outside the playable 844x390 region: '+JSON.stringify(point));
  const a=save('fifth-team-six-marker');
  await page.screenshot({path:a,timeout:18000});
  const py=`from PIL import Image
import sys
a,b=[Image.open(p).convert('RGB') for p in sys.argv[1:3]]
x,y=map(int,sys.argv[3:])
assert a.size==b.size==(844,390)
gold=0
for j in range(y-30,y+31):
 for i in range(x-30,x+31):
  old=a.getpixel((i,j)); new=b.getpixel((i,j))
  if max(abs(a-b) for a,b in zip(new,(201,165,101)))<=5 and max(abs(a-b) for a,b in zip(old,new))>18: gold+=1
print(gold)`;
  const gold=Number(execFileSync('python3',['-c',py,u,a,...point.map(Math.round)],{encoding:'utf8'}));
  assert(gold>=15,'no recognizably rendered gold brackets in marker area: '+gold);
  await click(page,point);
  await wait(page,()=>window.__teamWebQA?.sites.length===5,undefined,14000);
  const paid=await observe(page);
  const last=paid.sites[4];
  assert.equal(paid.fifth.visible,false);
  assert.equal(paid.pending,'');
  assert.equal(last.kind,'barracks');
  assert.equal(last.pad_index,-1);
  assert.equal(last.builder,worker.id);
  assert.deepEqual(last.cell,setup.site);
  const deposits=paid.deposited_wood-armed.deposited_wood;
  assert(Number.isInteger(deposits)&&deposits>=0);
  const debit=armed.bank[1]+deposits-paid.bank[1];
  assert.equal(debit,70);
  await wait(page,()=>window.__teamWebQA?.sites[4]?.done,undefined,210000);
  const completed=await observe(page);
  assert.equal(completed.sites.length,5);
  assert.deepEqual(completed.sites[4].cell,setup.site);
  const completedFrame=save('fifth-team-six-completed');
  await page.screenshot({path:completedFrame,timeout:18000});
  assert.deepEqual(await page.evaluate(()=>window.__teamQaIdb),[],'fifth diagnostic unexpectedly opened saves');
  const received={control:sha(fs.readFileSync(u)),marker:sha(fs.readFileSync(a)),completed:sha(fs.readFileSync(completedFrame))};
  const result={scope:'QA diagnostic export; four prior sites and neutral timber naturally funded via normal model orders; opponents disabled; actual Chromium worker/button/ground touch for fifth; no live/iPhone claim',setup,debit,markerPixels:gold,afterTicks:completed.ticks,finalWood:completed.bank[1],received};
  console.log(JSON.stringify({phase:'team-six-fifth-touch-completed',...result}));
  return result;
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
  assert.deepEqual(await page.evaluate(()=>[typeof window.__teamWebQA,typeof window.__teamFifthQA]),
    ['undefined','undefined'],'clean export contains diagnostic instrumentation');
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
  const terminal=await require('./team-terminal-local.cjs').teamTerminal(page,{out,four:controls[4]});
  assert.deepEqual(await page.evaluate(()=>window.__teamQaIdb),[],'clean team preview opened IndexedDB');
  await page.reload({waitUntil:'domcontentloaded',timeout:60000});
  await wait(page,()=>!document.querySelector('#status'));
  assert.deepEqual(await page.evaluate(()=>window.__teamQaIdb),[],'clean reload opened IndexedDB');
  await page.goto(seed);
  assert.deepEqual(await page.evaluate(canary,{...CANARY,write:false}),CANARY.content);
  proof.clean={observer:false,terminal,files:digests,seatBadgeChangedPixels:[diff,returnDiff],canary:'unchanged; no IndexedDB opened by Godot on boot/switch/reload'};
}
(async()=>{
  assert.match(proof.sourceCommit||'',/^[0-9a-f]{40}$/,'missing exact Git source commit');
  const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try{
    const context=await browser.newContext({viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1});
    const page=await context.newPage(), errors=[], startup=[];
    let stage='standard-diagnostic';
    page.on('pageerror',e=>{errors.push(String(e));console.error('[pageerror] '+String(e));});
    page.on('console',e=>{
      const line=e.text();
      if(e.type()==='error' && /SCRIPT ERROR|Parse Error|shader compilation/i.test(line))errors.push(line);
      if(startup.length<40)startup.push([e.type(),line.slice(0,1400)]);
      if(e.type()==='error'||/script error|parse error|team_fifth_fixture_prepared/i.test(line))console.error('[browser '+e.type()+'] '+line);
    });
    try{
      const controls=await diagnostic(page);
      stage='clean';
      await clean(page,controls);
      if(process.env.VC_TEAM_FIFTH_HINT_QA==='1'){
        stage='fifth-diagnostic';
        proof.fifth=await sixthSeatFifth(page);
      }
      assert.deepEqual(errors,[]);
      fs.writeFileSync(join(out,'team-web-receipt.json'),JSON.stringify(proof,null,2)+'\n');
      console.log(JSON.stringify(proof));
    }catch(e){
      const state=await page.evaluate(()=>({status:document.querySelector('#status-notice')?.textContent,
        canvas:!!document.querySelector('#canvas'),gameStatus:document.getElementById('valley-team-status')?.textContent,
        observer:typeof window.__teamWebQA,fixture:typeof window.__teamFifthQA})).catch(()=>null);
      console.error(JSON.stringify({phase:'team-qa-failed',stage,url:page.url(),state,errors,startup}));
      await page.screenshot({path:save('team-'+stage+'-failure'),timeout:12000}).catch(()=>{});
      throw e;
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exit(1);});
