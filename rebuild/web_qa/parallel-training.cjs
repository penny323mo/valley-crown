'use strict';
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const WIDTH=844, HEIGHT=390, N=1;
const log=(phase,data={})=>console.log(JSON.stringify({phase,...data}));
(async()=>{
 const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:WIDTH,height:HEIGHT},hasTouch:true,isMobile:true,deviceScaleFactor:1});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 const state=()=>page.evaluate(()=>window.__frontierQA);
 const wait=(f,arg=null,timeout=15000)=>page.waitForFunction(f,arg,{timeout,polling:120});
 async function tap(h){
   assert(h,'missing visible HUD or scene hit target');
   const c=page.locator('canvas'), box=await c.boundingBox();
   const size=await c.evaluate(el=>[el.width,el.height]);
   const p=[box.x+h[0]*box.width/size[0],box.y+h[1]*box.height/size[1]];
   assert(p[0]>=0&&p[1]>=0&&p[0]<WIDTH&&p[1]<HEIGHT,'target outside CSS viewport: '+JSON.stringify({h,p,size,box}));
   await page.touchscreen.tap(...p);
 }
 async function button(id){
   await wait(id=>window.__frontierQA?.buttons[id],id);
   await tap((await state()).buttons[id]);
 }
 function paid(before,after,cost,phase){
   assert.deepEqual(before.owners,after.owners,phase+' ownership changed during cost audit');
   const actual=before.holdings.map((v,i)=>v-after.holdings[i]);
   assert(actual.every((v,i)=>Math.abs(v-cost[i])<0.02),phase+' failed conserved-material cost check: '+JSON.stringify({actual,cost}));
   log(phase,{bankBefore:before.bank,bankAfter:after.bank,cost:actual});
 }
 async function build(kind,cost,from){
   await wait(cost=>window.__frontierQA.bank[1]>=cost,cost,180000);
   const s=await state();
   if(!s.buttons[kind])await button('tab_build');
   await button(kind);
   await wait(kind=>window.__frontierQA.placement&&window.__frontierQA.placement_kind===kind,kind);
   const before=await state();
   const legal=before.build_candidates.filter(v=>!from||dist(v.board,from)>65);
   // A nearby site gives the legitimate worker shortest access to the plot.
   assert(legal.length,'no separated cleared '+kind+' position in opening viewport');
   legal.sort((a,b)=>from?dist(b.board,from)-dist(a.board,from):dist(a.board,[210,294])-dist(b.board,[210,294]));
   await tap(legal[0].screen);
   await wait(kind=>window.__frontierQA.construction.some(x=>x[0]===kind&&x[1]===0),kind);
   paid(before,await state(),[0,cost,0],'paid-'+kind);
   await wait(kind=>window.__frontierQA.production_info[kind]?.length>0,kind,120000);
   return (await state()).production_info[kind].at(-1);
 }
 try {
   await page.goto('http://127.0.0.1:8080',{waitUntil:'domcontentloaded',timeout:60000});
   await wait(()=>window.__frontierQA?.buttons?.begin_riders,null,90000);
   await button('begin_riders');
   await wait(()=>window.__frontierQA.deployed&&window.__frontierQA.units.length>=2&&window.__frontierQA.camps?.length>=5);
   let initial=await state();
   assert.equal(initial.faction,'riders');
   const scout=initial.units.find(u=>u.kind==='spear');
   assert(scout,'missing opening spear');
   await tap(scout.screen);
   await wait(id=>window.__frontierQA.selected.includes(id),scout.id);
   await tap((await state()).camps[N].screen);
   await wait(({N,id})=>{
      const s=window.__frontierQA, u=s.units.find(x=>x.id===id), camp=s.camps[N];
      return u&&camp.visibility>0&&Math.hypot(u.pos[0]-camp.board[0],u.pos[1]-camp.board[1])<50;
   },{N,id:scout.id},30000);
   if((await state()).selected_site!==N){
     // The opening scout can cover the camp's centre after arriving. Choose a
     // real nearby land point inside the 48-unit selection radius, safely clear
     // of every friendly combatant (world_tap prioritizes troops over camp).
     const s=await state();
     const ground=s.camps[N].selection_anchors.filter(a=>s.units.every(u=>dist(u.pos,a.board)>24));
     assert(ground.length,'camp selection ring fully blocked by friendly units');
     await tap(ground[0].screen);
   }
   await wait(N=>window.__frontierQA.selected_site===N,N);
   await wait(()=>window.__frontierQA.bank[0]>=24&&window.__frontierQA.bank[1]>=55,null,45000);
   const beforeCamp=await state();
   assert.equal(beforeCamp.owners[N],-1,'North Wood already occupied before real tap');
   if(!beforeCamp.buttons.camp)await button('tab_army');
   await button('camp');
   await wait(N=>window.__frontierQA.owners[N]===0,N);
   log('player-captured-north-wood',{site:N,ownership:(await state()).owners});
   // Starting home wood alone cannot afford both facilities and all three units.
   // Two real labour settings keep the test within the normal match clock.
   await button('tab_labor');await button('labor_wood');
   const barracks=await build('barracks',70,null);
   const stable=await build('stable',84,barracks.site);
   assert(dist(barracks.exit,stable.exit)>65,'separate exits not established');
   await wait(()=>window.__frontierQA.bank[1]>=70&&window.__frontierQA.owners[1]===0,null,210000);
   if((await state()).bank[0]<93){await button('tab_labor');await button('labor_food');}
   await wait(()=>{const s=window.__frontierQA;return s.bank[0]>=93&&s.bank[1]>=70&&s.bank[2]>=15},null,150000);
   await button('tab_army');
   const old=await state();
   const orders={};
   for(const [kind,cost] of [['spear',[30,20,0]],['bow',[20,38,0]],['horse',[43,12,15]]]){
     const before=await state();
     await button(kind);
     await wait(kind=>window.__frontierQA.queue.some(j=>j.kind===kind),kind);
     const accepted=await state();
     paid(before,accepted,cost,'paid-recruit-'+kind);
     orders[kind]=accepted.queue.find(j=>j.kind===kind);
     if(kind==='bow'){
       assert(accepted.queue.some(j=>j.kind==='spear'),'browser did not enqueue bow while spear was pending');
       assert(!accepted.running.some(j=>j.kind==='bow'),'bow starts before spear finished');
     }
   }
   const start=await state();
   const route={spear:barracks.exit,bow:barracks.exit,horse:stable.exit};
   for(const [kind,order] of Object.entries(orders)){
     assert(dist(order.origin,route[kind])<0.02,'queued wrong facility exit for '+kind);
   }
   const infantry=start.running.find(j=>j.kind==='spear'||j.kind==='bow');
   const cavalry=start.running.find(j=>j.kind==='horse');
   assert(infantry&&cavalry&&start.running.length===2,'stable and barracks are not concurrently active');
   if(infantry.kind==='spear'){
     assert(Math.abs(start.queue.find(j=>j.kind==='bow').left-orders.bow.left)<0.002,'queued archer timer advanced before spear finished');
   }
   const name=infantry.kind==='spear'?'長矛兵':'弓兵';
   assert(new RegExp(name+'\\s+\\d+秒').test(start.feedback)&&/騎兵\s+\d+秒/.test(start.feedback),'HUD does not display both running facility timers: '+start.feedback);
   await page.screenshot({path:'frontier-parallel-training-hud.png'});
   const initialIds=Object.keys(old.troop_first);
   const recruit=a=>Object.values(a.troop_first).filter(u=>!initialIds.includes(String(u.id)));
   await wait(ids=>Object.values(window.__frontierQA.troop_first).filter(u=>!ids.includes(String(u.id))).length>=3,initialIds,45000);
   const final=await state();
   const born=recruit(final);
   assert.equal(born.length,3);
   assert.deepEqual(born.map(u=>u.kind).sort(),['bow','horse','spear']);
   const find=k=>born.find(u=>u.kind===k);
   assert(find('spear').at<find('bow').at,'spawn order breaks barracks FIFO');
   // Passive first snapshot is after that frame's movement. Exact origins were
   // proven above at the queue; first-observed recruits must be near that exit
   // and substantially farther from the other one.
   for(const unit of born){
     const other=unit.kind==='horse'?barracks.exit:stable.exit;
     const near=dist(unit.pos,route[unit.kind]), far=dist(unit.pos,other);
     assert(near<=29&&far>near+19,'wrong observed production exit: '+JSON.stringify({unit,near,far,route}));
   }
   assert.equal(final.running.length,0);
   assert.equal(final.queue.length,0);
   assert.equal(final.outcome,-1);
   assert.deepEqual(errors,[]);
   const proof={mobile:[WIDTH,HEIGHT],faction:final.faction,barracks,stable,queued:start.queue,concurrentHud:start.feedback,born};
   fs.writeFileSync('frontier-parallel-training-proof.json',JSON.stringify(proof,null,2)+'\n');
   log('parallel-production-ui-pass',proof);
 }catch(e){
   console.error('parallel-production-ui-failure',JSON.stringify(await state().catch(()=>null)),e);
   await page.screenshot({path:'frontier-parallel-training-failure.png'}).catch(()=>{});
   throw e;
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
