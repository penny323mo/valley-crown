"use strict";
// Private QA helper for the already materialized current static route.
// No page hooks, injected JS listeners, direct model calls, DOM or storage
// mutation. Only existing read-only status and actual stock touchscreen.
const assert=require("node:assert/strict");
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
const ready=q=>q.started&&!q.loading&&!q.fatal&&!q.actualNativeFallback&&q.native?.active&&!q.native.paused&&q.native.input_allowed&&q.native.sequence===q.displayed?.sequence&&q.evidence?.sequence===q.native.sequence&&q.evidence.actual_backend==="webgpu"&&q.evidence.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&!q.evidence.missing?.length;
const physical=(e,p,t)=>e?.trusted&&e.pointerType==="touch"&&e.session===t.session&&e.sequence===e.shownSequence&&e.ms>=t.anchor&&e.ms-t.anchor<=10000&&dist(e.logical,p)<2;
// Caller enters actual new ordinary 4P Timber in the exact static page and
// physically selects one own worker beforehand (existing admitted fixture).
// Do not assume an actor ID or a frozen stock/tick; all candidates are read
// from the CURRENT authorized packet and actual visible DOM.
async function gatherStaticCurrent({page,receipt,save,capture,workerId,cdp,timeoutMs=240000}){
 const status=()=>page.evaluate(()=>window.ValleyCrownRenderStatus.read());
 const plan=await page.evaluate(id=>{
  const q=window.ValleyCrownRenderStatus.read(),s=q.native,d=q.displayed,e=q.evidence,t=s.terrain,v=s.view,g=document.querySelector("canvas.vc-world"),r=g?.getBoundingClientRect();
  if(!g||!q.started||q.loading||q.fatal||q.actualNativeFallback||!s.active||s.paused||!s.input_allowed||s.lineage!==3||t.radius!==128||t.width!==257||s.seat!==0||s.sequence!==d?.sequence||s.sequence!==e?.sequence||e.actual_backend!=="webgpu"||e.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.missing?.length||s.hud.selected.join()!==String(id)||s.hud.pending||s.hud.facility!==-1)return null;
  const a=s.actors.find(x=>x.id===id);
  if(!a||a.kind!=="worker"||a.seat!==s.seat||a.cargo_amount!==0||a.has_cargo||!["idle","gather"].includes(a.mode))return null;
  const logistics=s.own_logistics_current,own=logistics?.workers?.find(x=>x.worker===id);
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
   const art=e.currentNonwoodArt?.rendered?.find(x=>x.stock===stock.id&&x.kind===2&&x.actual_left===stock.left&&x.actual_full_triangle_sat&&x.actual_owner===stock.owner);
   const mask=s.nonwood_stock_art_current?.rows?.find(x=>x.id===stock.id);
   if(!art||!mask||!mask.cells?.length||!mask.cells.every(c=>t.current[j(c)]))continue;
   // Native nearest initial stock priority: require no other positive own
   // current stock inside the radius3 of this exact center.
   if(s.stocks.some(x=>x.id!==stock.id&&x.owner===s.seat&&x.left>0&&near(x.cell,stock.cell)<3))continue;
   if(s.flags.some(x=>near(x.cell,stock.cell)<=2))continue;
   const p=project(stock.world),css=[Math.round(r.x+(p[0]-vx)*r.width/vw),Math.round(r.y+(p[1]-vy)*r.height/vh)],logical=[vx+(css[0]-r.x)*vw/r.width,vy+(css[1]-r.y)*vh/r.height];
   if(dist2(p,logical)>1.5||document.elementFromPoint(...css)!==g||blocked(logical)||structureBounds.some(b=>logical[0]>=b[0]&&logical[0]<=b[2]&&logical[1]>=b[1]&&logical[1]<=b[3]))continue;
   if(s.actors.some(x=>dist2(project([x.world[0],x.world[1]+.52,x.world[2]]),logical)<22))continue;
   candidates.push({stock,art,maskCells:mask.cells,css,logical});
  }
  if(!candidates.length)return null;
  candidates.sort((x,y)=>near(x.stock.cell,a.cell)-near(y.stock.cell,a.cell)||x.stock.id-y.stock.id);
  return {...candidates[0],worker:id,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,bank:s.hud.bank,actor:a,actualOwnLogistics:own,priorEventId:Math.max(0,...logistics.events.map(x=>x.id)),requestCount:q.requests.length,passiveCount:q.passive.length,anchor:Date.now()};
 },workerId);
 assert(plan,"HOLD no currently visible real initial iron target/actual art/fresh selected unloaded worker; no blind tap");
 receipt.actual_live_gather_plan=plan;save();assert(cdp,"actual queued physical touch transport required");await Promise.all([cdp.send("Input.dispatchTouchEvent",{type:"touchStart",touchPoints:[{x:plan.css[0],y:plan.css[1],id:1,radiusX:1,radiusY:1,force:1}]}),cdp.send("Input.dispatchTouchEvent",{type:"touchEnd",touchPoints:[]})]);
 let accepted=null;
 for(let end=Date.now()+45000;Date.now()<end&&!accepted;){
  const q=await status(),req=q.requests.slice(plan.requestCount).find(x=>x.type==="tap"&&dist(x.at,plan.logical)<2),rep=q.replies.find(x=>x.request_id===req?.request_id&&x.accepted&&x.session===plan.session);
  if(req&&rep&&ready(q)&&q.native.session===plan.session&&q.native.hud.selected.join()===String(plan.worker)){
   const a=q.native.actors.find(x=>x.id===plan.worker);const logistics=q.native.own_logistics_current,own=logistics?.workers?.find(x=>x.worker===plan.worker);
   if(own?.stock===plan.stock.id&&own.phase==="seek")accepted={req,rep,passive:q.passive.slice(plan.passiveCount),actor:a,hud:q.native.hud,sequence:q.native.sequence,actualOwnLogistics:own};
  } else await delay(200);
 }
 const actualGatherAttempt=await status();receipt.actual_live_gather_raw_attempt={accepted,requests:actualGatherAttempt.requests.slice(plan.requestCount),passive:actualGatherAttempt.passive.slice(plan.passiveCount),replies:actualGatherAttempt.replies.filter(r=>actualGatherAttempt.requests.slice(plan.requestCount).some(x=>x.request_id===r.request_id)),selected:actualGatherAttempt.native?.hud?.selected,sequence:actualGatherAttempt.native?.sequence,shown:actualGatherAttempt.displayed?.sequence};save();
 assert(accepted&&accepted.rep.reason==="routed_native_input"&&accepted.actor?.mode==="gather"&&accepted.hud.status==="村民已出發採集鐵礦。","HOLD actual selected worker native iron order not proven");
 assert(accepted.passive.length===2&&accepted.passive[0].type==="pointerdown"&&accepted.passive[1].type==="pointerup"&&accepted.passive.every(e=>physical(e,plan.logical,plan)));
 receipt.actual_live_gather_order=accepted;save();
 // No more input. Original native model signal is directly observed
 // through the exact opt-in own/current logistics packet, not inferred
 // from an incidental global bank change or renderer-local clock.
 let loaded=null,returned=null,prior=null;const samples=[];
 for(const deadline=Date.now()+timeoutMs;Date.now()<deadline&&!returned;){
  const q=await status();assert(!q.fatal&&!q.actualNativeFallback&&q.native?.session===plan.session);
  if(!ready(q)){await delay(250);continue;}
  const s=q.native,a=s.actors.find(x=>x.id===plan.worker),b=q.displayed.actors.find(x=>x.id===plan.worker),render=q.evidence.actors.find(x=>x.id===plan.worker),stock=s.stocks.find(x=>x.id===plan.stock.id);
  assert(a&&b&&render&&a.seat===0&&a.kind==="worker"&&a.hp>0&&s.hud.selected.join()===String(plan.worker)&&eq(s.view,plan.view)&&eq(a.cell,b.cell)&&a.cargo_amount===b.cargo_amount&&a.cargo_material===b.cargo_material&&a.has_cargo===b.has_cargo&&dist(render.position,a.world)<.08);
  assert(q.requests.slice(plan.requestCount).filter(x=>x.type==="tap").length===1,"HOLD unexpected order during observed gather");
  const logistics=s.own_logistics_current,own=logistics?.workers?.find(x=>x.worker===plan.worker);
  assert(logistics?.schema==="vc-r272-current-own-iron-logistics/1"&&logistics.session===plan.session&&logistics.tick===s.tick&&own&&eq(own.entry,plan.actualOwnLogistics.entry)&&own.cargo===a.cargo_amount&&own.material===a.cargo_material);
  assert(own.stock===plan.stock.id||own.stock===-1,"HOLD exact current selected iron job changed");
  const row={tick:s.tick,sequence:s.sequence,actor:a,displayed:b,render,bank:s.hud.bank,stock:stock??null,stockArt:q.evidence.currentNonwoodArt?.rendered?.find(x=>x.stock===plan.stock.id)??null,actualOwnLogistics:own,actualDepositEvents:logistics.events};
  if(!prior||row.tick!==prior.tick)samples.push(row);
  if(!loaded&&a.has_cargo&&a.cargo_amount>0&&a.cargo_material===2&&own.stock===plan.stock.id&&own.phase==="deliver"&&stock&&stock.left<plan.stock.left){
   loaded=row;receipt.actual_live_iron_cargo=loaded;save();
   // Preserve actual original image near observed cargo. The capture
   // helper supplies its true displayed sequence. Only call it exact
   // cargo evidence if that sequence is sampled with positive cargo.
   receipt.actual_live_cargo_original=await capture("actual-live-iron-cargo-frame");save();
  }
  const events=logistics.events.filter(x=>x.id>plan.priorEventId&&x.worker===plan.worker&&x.stock===plan.stock.id);
  if(loaded&&events.length){
   const event=events[0];
   assert(event.kind===2&&event.amount===loaded.actor.cargo_amount&&event.crop_origin===-1&&event.session===plan.session&&event.tick>loaded.tick&&eq(event.entry,plan.actualOwnLogistics.entry)&&eq(event.stock_cell,plan.stock.cell)&&event.iron_deposited_after>=plan.actualOwnLogistics.iron_deposited+event.amount&&own.iron_deposited>=event.iron_deposited_after,"HOLD actual selected-worker deposit signal mismatch");
   returned={actualOriginalNativeEvent:event,observedAfter:row,actual_per_worker_signal_exposed:true,actual_home_entry_exact:true};receipt.actual_live_selected_worker_deposit=returned;save();
  }
  prior=row;await delay(250);
 }
 receipt.actual_live_gather_samples=samples;save();
 assert(loaded,"HOLD no actual positive selected-worker iron cargo witness");
 assert(returned,"HOLD no actual selected-worker native deposit event");
 receipt.actual_live_return_original=await capture("actual-live-iron-return-bank-frame");save();
 const cargoFrameSeq=receipt.actual_live_cargo_original?.witness?.sequence;
 const exactCargoFrame=receipt.actual_live_cargo_original?.exactSamePacket===true&&samples.some(x=>x.sequence===cargoFrameSeq&&x.actor.cargo_amount>0&&x.actor.cargo_material===2);
 receipt.actual_live_gather_scope={actual_order:true,actual_positive_cargo:true,actual_exact_worker_deposit_signal:true,actual_exact_worker_job_id:true,actual_exact_home_entry:true,actual_cargo_frame_exact_packet:exactCargoFrame,actual_visible_cargo_prop:false,public:false};save();
 return receipt.actual_live_gather_scope;
}
module.exports={gatherStaticCurrent};
