"use strict";
const assert=require("node:assert/strict");
const delay=ms=>new Promise(r=>setTimeout(r,ms)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
// Existing read-only current own iron logistics scope. No native/model/storage mutation.
const readPlan=({id,wanted=null})=>{
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,t=s.terrain,v=s.view,g=document.querySelector("canvas.vc-world"),r=g?.getBoundingClientRect();
  if(!g||!q.started||q.loading||q.fatal||q.actualNativeFallback||!s.active||s.paused||!s.input_allowed||s.lineage!==3||t.radius!==128||t.width!==257||s.seat!==0||s.sequence!==d?.sequence||s.sequence!==e?.sequence||e.actual_backend!=="webgpu"||e.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.missing?.length||s.hud.selected.join()!==String(id)||s.hud.pending||s.hud.facility!==-1)return null;
  const a=s.actors.find(x=>x.id===id),ad=d.actors.find(x=>x.id===id);if(!eq(a,ad))return null;
  if(!a||a.kind!=="worker"||a.seat!==s.seat||a.cargo_amount!==0||a.has_cargo||!["idle","gather"].includes(a.mode))return null;
  const logistics=s.own_logistics_current,own=logistics?.workers?.find(x=>x.worker===id);
  const shownOwn=d.own_logistics_current?.workers?.find(x=>x.worker===id);if(!eq(own,shownOwn))return null;
  if(logistics?.schema!=="vc-r272-current-own-iron-logistics/1"||logistics.session!==s.session||logistics.tick!==s.tick||!own||own.cargo!==0||own.material!==-1||!Array.isArray(own.entry))return null;
  const [vx,vy,vw,vh]=v.logical_rect,m=t.cell_m,j=c=>(c[1]+t.radius)*t.width+c[0]+t.radius;
  const project=p=>{const y=p.map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*y[i],0),h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;return[vx+vw*(.5+dot(v.basis[0])/w),vy+vh*(.5-dot(v.basis[1])/h)];};
  const near=(u,w)=>Math.max(...u.map((x,i)=>Math.abs(x-w[i]))),dist2=(u,w)=>Math.hypot(...u.map((x,i)=>x-w[i]));
  const blocked=p=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(c=>p[0]>=c[0]&&p[0]<c[0]+c[2]&&p[1]>=c[1]&&p[1]<c[1]+c[3]);
  const structures=s.settlement_authority?.rows;if(!s.settlement_authority?.eligible||!Array.isArray(structures))return null;
  function prism(c,pad,height){const xs=c.map(z=>z[0]),zs=c.map(z=>z[1]),p=[];for(const x of [Math.min(...xs)-pad,Math.max(...xs)+pad])for(const z of [Math.min(...zs)-pad,Math.max(...zs)+pad])for(const y of [0,height])p.push(project([x*m,y,z*m]));return[Math.min(...p.map(z=>z[0]))-24,Math.min(...p.map(z=>z[1]))-24,Math.max(...p.map(z=>z[0]))+24,Math.max(...p.map(z=>z[1]))+24];}
  const footprints=[...structures.filter(x=>x.cells?.length).map(x=>x.cells),...s.sites.filter(x=>x.footprint?.length).map(x=>x.footprint)];
  const structureBounds=footprints.map(c=>prism(c,2.5,8));
  const candidates=[];
  for(const stock of s.stocks.filter(x=>x.kind===2&&x.owner===s.seat&&x.left>0&&t.current[j(x.cell)])){
   if(wanted&&stock.id!==wanted.stock.id||!eq(stock,d.stocks.find(x=>x.id===stock.id)))continue;
   const art=e.currentNonwoodArt?.rendered?.find(x=>x.stock===stock.id&&x.kind===2&&x.actual_left===stock.left&&x.actual_full_triangle_sat&&x.actual_owner===stock.owner);
   const mask=s.nonwood_stock_art_current?.rows?.find(x=>x.id===stock.id);
   if(!art||!mask||!mask.cells?.length||!mask.cells.every(c=>t.current[j(c)]&&t.explored[j(c)]&&t.known[j(c)]===1&&d.terrain.current[j(c)]&&d.terrain.explored[j(c)]&&d.terrain.known[j(c)]===1))continue;
   // Native nearest initial stock priority: require no other positive own
   // current stock inside the radius3 of this exact center.
   if(s.stocks.some(x=>x.id!==stock.id&&x.owner===s.seat&&x.left>0&&near(x.cell,stock.cell)<3))continue;
   if(s.flags.some(x=>near(x.cell,stock.cell)<=2))continue;
   const p=project(stock.world),css=[Math.round(r.x+(p[0]-vx)*r.width/vw),Math.round(r.y+(p[1]-vy)*r.height/vh)],logical=[vx+(css[0]-r.x)*vw/r.width,vy+(css[1]-r.y)*vh/r.height];
   if(dist2(p,logical)>1.5||document.elementFromPoint(...css)!==g||blocked(logical)||structureBounds.some(b=>logical[0]>=b[0]&&logical[0]<=b[2]&&logical[1]>=b[1]&&logical[1]<=b[3]))continue;
   if(s.actors.some(x=>dist2(project([x.world[0],x.world[1]+.52,x.world[2]]),logical)<22))continue;
   if(wanted&&(!eq(css,wanted.css)||!eq(logical,wanted.logical)))continue;
   candidates.push({stock,art,maskCells:mask.cells,css,logical});
  }
  if(!candidates.length)return null;
  candidates.sort((x,y)=>Number(x.stock.id===own.stock)-Number(y.stock.id===own.stock)||near(x.stock.cell,a.cell)-near(y.stock.cell,a.cell)||x.stock.id-y.stock.id);
  return {...candidates[0],worker:id,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,bank:s.hud.bank,actor:a,actualOwnLogistics:own,priorEventId:Math.max(0,...logistics.events.map(x=>x.id)),requestCount:q.requests.length,passiveCount:q.passive.length,anchor:Date.now()};
 };
exports.gather829=async ({page,cdp,receipt,save,capture,workerId})=>{
 const r=receipt.actualDirectGather={schema:"vc-actual-829-ordinary-visible-iron-context-tap/1",complete:false,actualNoPaidOrStorageActions:true,raw:[],samples:[]};save();
 const read=()=>page.evaluate(id=>{const q=window.ValleyCrownRenderStatus.read(),n=q.native,d=q.displayed,e=q.evidence,a=n?.actors.find(x=>x.id===id),b=d?.actors.find(x=>x.id===id);return {session:n?.session,tick:n?.tick,sequence:n?.sequence,shownSequence:d?.sequence,evidenceSequence:e?.sequence,backend:e?.actual_backend,missing:e?.missing,fatal:q.fatal,fallback:q.actualNativeFallback,hold:n?.native_viewport_recovery?.hold,paused:n?.paused,selected:n?.hud.selected,shownSelected:d?.hud.selected,status:n?.hud.status,bank:n?.hud.bank,own:a,shownOwn:b,render:e?.actors.find(x=>x.id===id),logistics:n?.own_logistics_current,shownLogistics:d?.own_logistics_current,stocks:n?.stocks,shownStocks:d?.stocks,stockArt:e?.currentNonwoodArt?.rendered,requests:q.requests,passive:q.passive,replies:q.replies};},workerId);
 async function tap(p){
 const config=({p,id},plan)=>{const g={p,ready:false,anchor:0,events:[],blocked:false,pointer:null};g.refresh=()=>{const f=plan({id,wanted:p});g.ready=!!f&&f.session===p.session&&f.requestCount===p.requestCount&&JSON.stringify(f.view)===JSON.stringify(p.view);g.anchor=Date.now();return {ok:g.ready,actual:f,anchor:g.anchor};};g.fn=e=>{if(!["pointerdown","pointerup","pointercancel"].includes(e.type)||g.events.length>=6)return;const now=plan({id,wanted:p}),age=Date.now()-g.anchor,point=[e.clientX,e.clientY],canvas=document.querySelector("canvas.vc-world");let ok=g.ready&&!g.blocked&&!!now&&now.session===p.session&&now.requestCount===p.requestCount&&age>=0&&age<=10000&&e.isTrusted&&e.pointerType==="touch"&&e.isPrimary&&Math.hypot(...point.map((x,i)=>x-p.css[i]))<=2&&document.elementFromPoint(...point)===canvas&&e.composedPath().includes(canvas);if(e.type==="pointerdown"){ok=ok&&g.pointer===null;g.pointer=e.pointerId;}else ok=ok&&e.type==="pointerup"&&e.pointerId===g.pointer;if(!ok){g.blocked=true;e.preventDefault();e.stopImmediatePropagation();}g.events.push({type:e.type,trusted:e.isTrusted,pointerType:e.pointerType,primary:e.isPrimary,pointerId:e.pointerId,point,age,blocked:!ok,current:now});};for(const k of ["pointerdown","pointerup","pointercancel"])window.addEventListener(k,g.fn,true);window.__vcQAGatherGuard=g;};
 await page.evaluate(({p,id,source,configSource})=>(0,eval)("("+configSource+")")({p,id},(0,eval)("("+source+")")),{p,id:workerId,source:readPlan.toString(),configSource:config.toString()});
 const rec={plan:p};r.raw.push(rec);save();
 try{const [rr]=await Promise.all([cdp.send("Runtime.evaluate",{expression:"window.__vcQAGatherGuard.refresh()",returnByValue:true}),cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:p.css[0],y:p.css[1],id:1,radiusX:1,radiusY:1,force:1}]}),cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);rec.refresh=rr.result?.value??null;rec.refreshException=rr.exceptionDetails??null;save();let w=null;try{w=await page.waitForFunction(p=>{const q=window.ValleyCrownRenderStatus.read(),g=window.__vcQAGatherGuard,n=q.native,d=q.displayed,e=q.evidence,req=q.requests.slice(p.requestCount),rep=q.replies.filter(x=>req.some(y=>y.request_id===x.request_id));if(!g||g.events.length<2||!(g.blocked||req.length&&rep.length>=req.length)||d?.sequence!==n?.sequence||e?.sequence!==n.sequence)return false;return {events:g.events,blocked:g.blocked,requests:req,replies:rep,passive:q.passive.slice(p.passiveCount),session:n.session,sequence:n.sequence,tick:n.tick,status:n.hud.status,selected:n.hud.selected,shownSelected:d.hud.selected,actor:n.actors.find(x=>x.id===p.worker),shownActor:d.actors.find(x=>x.id===p.worker),logistics:n.own_logistics_current,shownLogistics:d.own_logistics_current,backend:e.actual_backend,missing:e.missing,hold:n.native_viewport_recovery?.hold,fatal:q.fatal,fallback:q.actualNativeFallback};},p,{timeout:45000,polling:100}).then(x=>x.jsonValue());}catch(e){rec.waitError=String(e);}rec.actual=w;save();assert(w&&!rec.waitError,"HOLD possible raw stock tap unresolved, no repeat");
 if(!rec.refresh?.ok||rec.refreshException||w.blocked){assert(!w.requests.length&&!w.replies.length,"HOLD stale guarded gather routed unexpectedly; no repeat");rec.actualGuardedNativeNoop=true;save();return null;}
 const [down,up]=w.events;assert(w.events.length===2&&down.type==="pointerdown"&&up.type==="pointerup"&&down.pointerId===up.pointerId&&w.events.every(e=>e.trusted&&e.primary&&e.pointerType==="touch"&&!e.blocked&&e.age>=0&&e.age<=10000&&e.current?.stock.id===p.stock.id&&e.current.requestCount===p.requestCount));
 assert(w.requests.length===1&&w.replies.length===1&&w.requests[0].type==="tap"&&w.replies[0].request_id===w.requests[0].request_id&&w.replies[0].session===p.session&&w.replies[0].accepted&&dist(w.requests[0].at,p.logical)<2&&w.session===p.session&&w.backend==="webgpu"&&!w.missing.length&&!w.hold&&!w.fatal&&!w.fallback);
 const own=w.logistics?.workers.find(x=>x.worker===p.worker),shown=w.shownLogistics?.workers.find(x=>x.worker===p.worker);assert(w.status==="村民已出發採集鐵礦。"&&w.selected.join()===String(p.worker)&&eq(w.selected,w.shownSelected)&&w.actor?.mode==="gather"&&w.shownActor?.mode==="gather"&&own?.stock===p.stock.id&&eq(own,shown),"HOLD exact native current iron job not established; no repeat");
 rec.actualTrustedNativeGatherOnce=true;save();return rec;
 }finally{await page.evaluate(()=>{const g=window.__vcQAGatherGuard;if(g)for(const k of ["pointerdown","pointerup","pointercancel"])window.removeEventListener(k,g.fn,true);delete window.__vcQAGatherGuard;});}
 }
 let accepted=null;const limit=Date.now()+180000;
 while(Date.now()<limit&&!accepted){const p=await page.evaluate(readPlan,{id:workerId});if(p)accepted=await tap(p);if(!accepted)await delay(350);}
 assert(accepted,"HOLD no legal visible exact native current iron stock and unloaded selected worker; no blind tap");r.actualOrder=accepted;save();
 const p=accepted.actual.events[1].current;let loaded=null,returned=null,last=-1;
 for(const stop=Date.now()+360000;Date.now()<stop&&!returned;){const q=await read();assert(q.session===p.session&&!q.fatal&&!q.fallback&&!q.hold&&!q.paused,"HOLD actual gather renderer/native failure");if(q.sequence!==q.shownSequence||q.sequence!==q.evidenceSequence){await delay(200);continue;}assert(q.backend==="webgpu"&&!q.missing.length&&q.own?.hp>0&&q.own.kind==="worker"&&q.own.id===p.worker&&eq(q.own,q.shownOwn)&&q.selected.join()===String(p.worker)&&eq(q.selected,q.shownSelected)&&q.render&&dist(q.render.position,q.own.world)<.08&&q.requests.slice(p.requestCount).length===1);
  const own=q.logistics?.workers.find(x=>x.worker===p.worker),shown=q.shownLogistics?.workers.find(x=>x.worker===p.worker),stock=q.stocks.find(x=>x.id===p.stock.id);assert(q.logistics?.schema==="vc-r272-current-own-iron-logistics/1"&&q.logistics.tick===q.tick&&own&&eq(own,shown)&&eq(own.entry,p.actualOwnLogistics.entry)&&own.cargo===q.own.cargo_amount&&own.material===q.own.cargo_material&&(own.stock===p.stock.id||own.stock===-1));
  const row={tick:q.tick,sequence:q.sequence,actor:q.own,shownActor:q.shownOwn,render:q.render,stock:stock??null,bank:q.bank,own,events:q.logistics.events};if(q.tick!==last){r.samples.push(row);last=q.tick;save();}
  if(!loaded&&q.own.has_cargo&&q.own.cargo_amount>0&&q.own.cargo_material===2&&own.stock===p.stock.id&&own.phase==="deliver"&&stock&&stock.left<p.stock.left){loaded=row;r.actualPositiveCargo=row;save();}
  const event=q.logistics.events.find(x=>x.id>p.priorEventId&&x.worker===p.worker&&x.stock===p.stock.id&&x.session===p.session&&x.kind===2&&x.amount>0&&x.crop_origin===-1&&eq(x.entry,p.actualOwnLogistics.entry)&&eq(x.stock_cell,p.stock.cell)&&x.iron_deposited_after>=p.actualOwnLogistics.iron_deposited+x.amount&&own.iron_deposited>=x.iron_deposited_after);
  if(event){r.actualNativeDepositEvent={event,observedAfter:row};save();if(loaded&&event.tick>loaded.tick&&event.amount===loaded.actor.cargo_amount){returned=r.actualNativeDepositEvent;break;}}
  await delay(250);
 }
 assert(loaded&&returned,"HOLD actual positive cargo and exact selected-worker native iron deposit not both observed; preserve scoped actual");
 r.actualExactSelectedWorkerNativeDeposit=true;r.actualNoExtraTap=true;r.complete=true;save();try{r.actualReturnOriginal=await capture("02-actual-selected-worker-iron-return");}catch(e){r.actualOriginalCaptureHold=String(e);}save();return r;
};
