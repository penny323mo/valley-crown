// Explicit resource shortcut; native worldTap remains sole game authority.
// No JS job/target assignment, paths, income or command retries.
import {project} from './console-contract.mjs';
import {mapCapability,mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const materials=['糧食','木材','鐵礦'];
const int=Number.isSafeInteger;
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const near=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((v,i)=>Math.abs(v-b[i])<.0001);
const current=(s,c)=>Array.isArray(c)&&c.length===2&&c.every(int)&&mapCellCurrent(s.terrain,c);
const camera=s=>[s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect];
const liveOK=s=>s?.active===true&&!s.paused&&s.input_allowed===true&&int(s.session)&&int(s.sequence)&&int(s.tick)&&s.hud?.lifecycle_state==='battle'&&s.hud.facility===-1&&!s.hud.pending&&s.hud.rally!==true&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&[s.actors,s.stocks,s.keeps,s.sites,s.hud.selected,s.hud.commands,s.hud.world_input_exclusions].every(Array.isArray);
const actorCargo=a=>int(a.cargo_amount)&&a.cargo_amount>=0&&typeof a.has_cargo==='boolean'&&a.has_cargo===(a.cargo_amount>0)&&(!a.has_cargo||[0,1,2].includes(a.cargo_material));
function workers(s){
 if(!liveOK(s))return null;
 const ids=[...s.hud.selected].sort((a,b)=>a-b);
 if(!ids.length||ids.length>96||!ids.every(x=>int(x)&&x>0)||new Set(ids).size!==ids.length)return null;
 const rows=ids.map(id=>s.actors.filter(a=>a.id===id));
 if(rows.some(a=>a.length!==1))return null;
 const out=rows.map(a=>a[0]);
 if(out.some(a=>a.kind!=='worker'||a.seat!==s.seat||!a.selected||!Number.isFinite(a.hp)||a.hp<=0||!current(s,a.cell)||!pt(a.world,3)||!actorCargo(a)||typeof a.mode!=='string'))return null;
 // An explicit new gather order should never interrupt paid construction or repair.
 if(out.some(a=>['build','depot_build','repair'].includes(a.mode)))return null;
 return out;
}
function matched(shown,live,e){
 const a=workers(shown),b=workers(live);
 if(!a||!b||shown.session!==live.session||shown.seat!==live.seat||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>4||!eq(camera(shown),camera(live))||!eq(a.map(q=>q.id),b.map(q=>q.id))||!b.some((q,i)=>!q.has_cargo&&!a[i].has_cargo))return null;
 if(e?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.actual_backend!=='webgl2'||e.session!==shown.session||e.sequence!==shown.sequence||!Array.isArray(e.missing)||e.missing.length||!Array.isArray(e.actors)||!Array.isArray(e.staticRows))return null;
 for(const q of a){const r=e.actors.filter(x=>x.id===q.id);if(r.length!==1||r[0].kind!=='worker'||r[0].team!==q.team||!near(r[0].position,q.world))return null;}
 return {a,b};
}
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const footprintClose=(a,c)=>Array.isArray(a.footprint)&&a.footprint.some(q=>pt(q)&&dist(q,c)<2);
function safeTarget(s,k,p,ex){
 if(!pt(p)||ex.some(q=>p[0]>=q[0]-2&&p[0]<q[0]+q[2]+2&&p[1]>=q[1]-2&&p[1]<q[1]+q[3]+2))return false;
 // Native context prioritizes units, keeps, and facilities. Refuse even
 // slightly overlapping candidates, on both displayed and live authority.
 for(const a of s.actors){if(!(a.hp>0))continue;if(!pt(a.world,3)||dist(project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]),p)<25)return false;}
 for(const a of s.keeps){if(a.alive===false)continue;if(!pt(a.cell)||!pt(a.world,3)||dist(a.cell,k.cell)<=8||dist(project(s.view,[a.world[0],a.world[1]+2,a.world[2]]),p)<40)return false;}
 for(const a of s.sites){if(!pt(a.world,3)||footprintClose(a,k.cell)||dist(project(s.view,[a.world[0],a.world[1]+1,a.world[2]]),p)<29)return false;}
 // Native nearest stock is cell based. No competing own stock at exact cell.
 if(s.stocks.some(a=>a.id!==k.id&&a.owner===s.seat&&a.left>0&&eq(a.cell,k.cell)))return false;
 return true;
}
export function resourceOrderTarget(shown,live,e,rect,hit,kind,stockId=null){
 try{
  if(![0,1,2].includes(kind)||!rect||![rect.left,rect.top,rect.width,rect.height].every(Number.isFinite)||rect.width<=0||rect.height<=0||typeof hit!=='function')return null;
  const g=matched(shown,live,e);if(!g)return null;
  const ex=[...shown.hud.commands.map(x=>x.rect),...shown.hud.world_input_exclusions,...live.hud.commands.map(x=>x.rect),...live.hud.world_input_exclusions];if(ex.some(x=>!pt(x,4)||x[2]<0||x[3]<0))return null;
  const v=live.view.logical_rect;if(!pt(v,4)||v[2]<=0||v[3]<=0)return null;
  const c=[];
  for(const d of shown.stocks){
   if((stockId!==null&&d.id!==stockId)||d.owner!==shown.seat||d.kind!==kind||!int(d.id)||d.id<0||!int(d.left)||d.left<=0||!current(shown,d.cell)||!pt(d.world,3))continue;
   const rows=live.stocks.filter(x=>x.id===d.id),copies=shown.stocks.filter(x=>x.id===d.id);if(rows.length!==1||copies.length!==1)continue;const n=rows[0];
   if(n.owner!==live.seat||n.kind!==kind||!int(n.left)||n.left<=0||!eq(d.cell,n.cell)||!near(d.world,n.world)||!current(live,n.cell))continue;
   const id='stock:'+n.id,art=e.staticRows.filter(x=>x.id===id);if(art.length!==1||art[0].kind!==(kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood'))continue;
   const p=project(live.view,n.world);
   if(!pt(p)||p[0]<v[0]+6||p[0]>=v[0]+v[2]-6||p[1]<v[1]+6||p[1]>=v[1]+v[3]-6||!safeTarget(shown,d,p,ex)||!safeTarget(live,n,p,ex))continue;
   const xy=[rect.left+(p[0]-v[0])*rect.width/v[2],rect.top+(p[1]-v[1])*rect.height/v[3]];
   if(!hit(xy))continue;
   const empty=g.b.filter((q,i)=>!q.has_cargo&&!g.a[i].has_cargo);
   const distance=Math.min(...empty.map(q=>Math.hypot(q.world[0]-n.world[0],q.world[2]-n.world[2])));
   c.push({kind,stock_id:n.id,cell:[...n.cell],world:[...n.world],remaining:n.left,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,selected_ids:g.b.map(q=>q.id),worker_before:g.b.map(q=>({id:q.id,mode:q.mode,amount:q.cargo_amount,material:q.cargo_material})),eligible_empty_ids:empty.map(q=>q.id),at:p,xy,distance});
  }
  c.sort((a,b)=>a.distance-b.distance||a.stock_id-b.stock_id);return c[0]??null;
 }catch{return null;}
}
// One synchronous preview batch: no caching across frames, no authority changes.
// All three buttons share the native/render match, geometric candidates and
// obstacle projections. A click STILL uses resourceOrderTarget independently.
export function resourceOrderPreview(shown,live,e,rect,hit){
 const start=performance.now(),stats={profile:'r41-resource-preview/1',session:live?.session??null,live_sequence:live?.sequence??null,displayed_sequence:shown?.sequence??null,matched:false,match_ms:0,obstacle_ms:0,scan_ms:0,total_ms:0,projected_obstacles:0,stock_projections:0,hit_checks:0,stock_rows:0,eligible_candidates:0,shared_input_matches:1,preview_only:true,action_revalidated_fresh:true};
 const targets=[null,null,null],out=()=>{stats.total_ms=performance.now()-start;return {targets,stats};};
 try{
  if(!rect||![rect.left,rect.top,rect.width,rect.height].every(Number.isFinite)||rect.width<=0||rect.height<=0||typeof hit!=='function')return out();
  const g=matched(shown,live,e);stats.match_ms=performance.now()-start;if(!g)return out();stats.matched=true;
  const ex=[...shown.hud.commands.map(x=>x.rect),...shown.hud.world_input_exclusions,...live.hud.commands.map(x=>x.rect),...live.hud.world_input_exclusions];if(ex.some(x=>!pt(x,4)||x[2]<0||x[3]<0))return out();
  const v=live.view.logical_rect;if(!pt(v,4)||v[2]<=0||v[3]<=0)return out();
  // Index without concealing duplicate rows; the original exact uniqueness
  // requirement applies to displayed/live stock and admitted static art.
  const groups=(rows,key)=>{const m=new Map();for(const a of rows){const k=key(a);if(m.has(k))m.get(k).push(a);else m.set(k,[a]);}return m;};
  const old=groups(shown.stocks,a=>a.id),fresh=groups(live.stocks,a=>a.id),art=groups(e.staticRows,a=>a.id);
  const t0=performance.now();
  function prepare(s){
   const rows={actors:[],keeps:[],sites:[],invalid:false};
   for(const a of s.actors){if(!(a.hp>0))continue;if(!pt(a.world,3)){rows.invalid=true;return rows;}rows.actors.push(project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]));stats.projected_obstacles++;}
   for(const a of s.keeps){if(a.alive===false)continue;if(!pt(a.cell)||!pt(a.world,3)){rows.invalid=true;return rows;}rows.keeps.push([a.cell,project(s.view,[a.world[0],a.world[1]+2,a.world[2]])]);stats.projected_obstacles++;}
   for(const a of s.sites){if(!pt(a.world,3)){rows.invalid=true;return rows;}rows.sites.push([a,project(s.view,[a.world[0],a.world[1]+1,a.world[2]])]);stats.projected_obstacles++;}
   return rows;
  }
  const so=prepare(shown),lo=shown===live?so:prepare(live);stats.obstacle_ms=performance.now()-t0;
  if(so.invalid||lo.invalid)return out();
  const safe=(s,o,k,p)=>{
   if(!pt(p)||ex.some(q=>p[0]>=q[0]-2&&p[0]<q[0]+q[2]+2&&p[1]>=q[1]-2&&p[1]<q[1]+q[3]+2))return false;
   if(o.actors.some(a=>dist(a,p)<25)||o.keeps.some(([c,a])=>dist(c,k.cell)<=8||dist(a,p)<40)||o.sites.some(([site,a])=>footprintClose(site,k.cell)||dist(a,p)<29))return false;
   return !s.stocks.some(a=>a.id!==k.id&&a.owner===s.seat&&a.left>0&&eq(a.cell,k.cell));
  };
  const empty=g.b.filter((q,i)=>!q.has_cargo&&!g.a[i].has_cargo),selected_ids=g.b.map(q=>q.id),worker_before=g.b.map(q=>({id:q.id,mode:q.mode,amount:q.cargo_amount,material:q.cargo_material})),eligible_empty_ids=empty.map(q=>q.id),scanStart=performance.now();
  for(const d of shown.stocks){
   stats.stock_rows++;const kind=d.kind;
   if(![0,1,2].includes(kind)||d.owner!==shown.seat||!int(d.id)||d.id<0||!int(d.left)||d.left<=0||!current(shown,d.cell)||!pt(d.world,3))continue;
   const rows=fresh.get(d.id),copies=old.get(d.id);if(rows?.length!==1||copies?.length!==1)continue;const n=rows[0];
   if(n.owner!==live.seat||n.kind!==kind||!int(n.left)||n.left<=0||!eq(d.cell,n.cell)||!near(d.world,n.world)||!current(live,n.cell))continue;
   const a=art.get('stock:'+n.id);if(a?.length!==1||a[0].kind!==(kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood'))continue;
   const p=project(live.view,n.world);stats.stock_projections++;
   if(!pt(p)||p[0]<v[0]+6||p[0]>=v[0]+v[2]-6||p[1]<v[1]+6||p[1]>=v[1]+v[3]-6||!safe(shown,so,d,p)||!safe(live,lo,n,p))continue;
   const xy=[rect.left+(p[0]-v[0])*rect.width/v[2],rect.top+(p[1]-v[1])*rect.height/v[3]];
   stats.hit_checks++;if(!hit(xy))continue;
   const distance=Math.min(...empty.map(q=>Math.hypot(q.world[0]-n.world[0],q.world[2]-n.world[2])));stats.eligible_candidates++;
   const prior=targets[kind];if(prior&&(prior.distance<distance||(prior.distance===distance&&prior.stock_id<n.id)))continue;
   targets[kind]={kind,stock_id:n.id,cell:[...n.cell],world:[...n.world],remaining:n.left,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,selected_ids:[...selected_ids],worker_before:worker_before.map(x=>({...x})),eligible_empty_ids:[...eligible_empty_ids],at:p,xy,distance};
  }
  stats.scan_ms=performance.now()-scanStart;
  return out();
 }catch{targets.fill(null);stats.exception=true;return out();}
}
function sameIntent(a,b){return a&&b&&a.session===b.session&&a.kind===b.kind&&a.stock_id===b.stock_id&&eq(a.cell,b.cell)&&eq(a.selected_ids,b.selected_ids);}
// Event witness records only the actual clicked button and exact local
// source admission. It never grants authority or certifies native assignment.
const copyIntent=q=>q?{
 kind:q.kind,stock_id:q.stock_id,cell:[...q.cell],world:[...q.world],remaining:q.remaining,
 session:q.session,sequence:q.sequence,tick:q.tick,displayed_sequence:q.displayed_sequence,
 selected_ids:[...q.selected_ids],eligible_empty_ids:[...q.eligible_empty_ids],
 worker_before:q.worker_before.map(x=>({...x})),at:[...q.at],xy:[...q.xy]
}:null;
const copyStock=(s,id)=>{const rows=s?.stocks?.filter(x=>x.id===id)??[];if(rows.length!==1)return null;const q=rows[0];return {id:q.id,kind:q.kind,owner:q.owner,cell:[...q.cell],left:q.left,current:current(s,q.cell)};};
// Optional private native probe is already wire-validated in the launcher.
// Record only matching selected workers and their bounded actual events, never
// infer an assignment or change dispatch eligibility if this probe is absent.
const logisticsWitness=(s,selected)=>{const p=s?.own_logistics_current;if(p?.schema!=='vc-r272-current-own-iron-logistics/1'||p.session!==s.session||p.tick!==s.tick||!Array.isArray(p.workers)||!Array.isArray(p.events)||p.events.length>16)return null;const ids=new Set(selected),rows=p.workers.filter(x=>ids.has(x.worker));if(new Set(rows.map(x=>x.worker)).size!==rows.length)return null;return {schema:p.schema,session:p.session,tick:p.tick,sequence:s.sequence,workers:structuredClone(rows),events:structuredClone(p.events.filter(x=>ids.has(x.worker)))};};
export function resourceClickWitness({id,trusted,dataset,displayed,fresh,shown,live,evidence}){
 try{
  const d=copyIntent(displayed),f=copyIntent(fresh),target=dataset?.stock??null,kind=dataset?.kind??null;
  const base={schema:'vc-r42-resource-click/1',event_id:id,trusted:trusted===true,button_kind:kind,button_stock:target,displayed_candidate:d,fresh_candidate:f,local_intent_matched:false,native_assignment_verified:false};
  if(!base.trusted||!int(id)||id<=0)return {...base,reason:'untrusted-or-invalid-event'};
  if(!d||!f||!sameIntent(d,f))return {...base,reason:'candidate-changed'};
  if(kind!==String(d.kind)||target!==String(d.stock_id))return {...base,reason:'button-dataset-mismatch'};
  if(d.sequence>f.sequence||d.tick>f.tick||f.session!==shown?.session||f.session!==live?.session||f.sequence!==live?.sequence||f.tick!==live?.tick||f.displayed_sequence!==shown?.sequence||evidence?.session!==shown.session||evidence?.sequence!==shown.sequence||evidence?.tick!==shown.tick||evidence?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence?.actual_backend!=='webgl2'||evidence?.missing?.length!==0||!eq(camera(shown),camera(live)))return {...base,reason:'click-frame-mismatch'};
  const a=copyStock(shown,f.stock_id),b=copyStock(live,f.stock_id),art=evidence.staticRows?.filter(x=>x.id==='stock:'+f.stock_id)??[];
  const expectedArt=f.kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood';
  if(!a||!b||!a.current||!b.current||a.owner!==shown.seat||b.owner!==live.seat||a.kind!==f.kind||b.kind!==f.kind||a.left<=0||b.left<=0||!eq(a.cell,f.cell)||!eq(b.cell,f.cell)||art.length!==1||art[0].kind!==expectedArt)return {...base,reason:'click-stock-evidence-mismatch'};
  const sw=workers(shown),lw=workers(live);
  const context={shown:{session:shown.session,sequence:shown.sequence,tick:shown.tick,seat:shown.seat,stock:a},live:{session:live.session,sequence:live.sequence,tick:live.tick,seat:live.seat,stock:b},camera:structuredClone(camera(live)),renderer:{session:evidence.session,sequence:evidence.sequence,tick:evidence.tick,backend:evidence.actual_backend,status:evidence.status,stock_art:{id:art[0].id,kind:art[0].kind}},shown_workers:sw?.map(x=>({id:x.id,mode:x.mode,amount:x.cargo_amount,material:x.cargo_material,has_cargo:x.has_cargo})),live_workers:lw?.map(x=>({id:x.id,mode:x.mode,amount:x.cargo_amount,material:x.cargo_material,has_cargo:x.has_cargo}))};
  if(!sw||!lw||!eq(sw.map(x=>x.id),f.selected_ids)||!eq(lw.map(x=>x.id),f.selected_ids)||!eq(lw.filter((x,i)=>!x.has_cargo&&!sw[i].has_cargo).map(x=>x.id),f.eligible_empty_ids)||!f.eligible_empty_ids.length)return {...base,reason:'click-worker-evidence-mismatch'};
  return {...base,local_intent_matched:true,reason:'exact-current-local-intent',...context,shown_logistics:logisticsWitness(shown,f.selected_ids),live_logistics:logisticsWitness(live,f.selected_ids)};
 }catch{return {schema:'vc-r42-resource-click/1',event_id:id,trusted:trusted===true,local_intent_matched:false,native_assignment_verified:false,reason:'witness-exception'};}
}
export function resourceOrderReceipt(p,q,live){
 try{
  if(!q||p?.request_id!==q.request_id||p.session!==q.session||p.snapshot?.session!==q.session||p.snapshot.sequence<=q.sequence||p.snapshot.tick<q.tick)return null;
  if(live?.session!==q.session||live.sequence!==p.snapshot.sequence||live.tick!==p.snapshot.tick||live.hud?.status!==p.snapshot.hud?.status)return null;
  const s=live;
  // Exact authoritative response, not local target projection. A success
  // requires native text and unchanged selection identity, including gather mode.
  const ws=workers(s),ids=ws?.map(a=>a.id),status=s.hud?.status;
  const confirmed=p.accepted===true&&!!ws&&eq(ids,q.selected_ids)&&status==='村民已出發採集'+materials[q.kind]+'。'&&ws.some(a=>a.mode==='gather');
  return {type:'r40-native-resource-order-receipt',request_id:q.request_id,session:q.session,sequence:s.sequence,tick:s.tick,kind:q.kind,stock_id_intended:q.stock_id,selected_ids:q.selected_ids,actualAccepted:p.accepted===true,native_status:status??'',gather_ack_confirmed:confirmed,observed_gather_mode_ids:confirmed?ws.filter(a=>a.mode==='gather').map(a=>a.id):[],target_verified:false,individual_assignment_verified:false,arrival_verified:false,deposit_verified:false,...(q.click_event_r42?{click_event_r42:{schema:q.click_event_r42.schema,event_id:q.click_event_r42.event_id,request_id:q.request_id,session:q.session,sequence:q.sequence,tick:q.tick,stock_id:q.stock_id,local_intent_matched:q.click_event_r42.local_intent_matched,material_ack_only:true}}:{})};
 }catch{return null;}
}
export function observedCargo(shown,live,e,q,receipt){
 try{
  if(!q||!receipt?.gather_ack_confirmed||live.session!==q.session||shown.session!==q.session||shown.sequence<receipt.sequence||live.sequence<shown.sequence||shown.tick<receipt.tick||live.tick-receipt.tick>360)return [];
  const a=workers(shown),b=workers(live);if(!a||!b||!eq(a.map(x=>x.id),q.selected_ids)||!eq(b.map(x=>x.id),q.selected_ids)||e?.session!==shown.session||e.sequence!==shown.sequence||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.actual_backend!=='webgl2'||e.missing?.length!==0)return [];
  return b.flatMap((x,i)=>{
   const u=a[i],r=e.actors?.filter(z=>z.id===x.id);
   if(!q.eligible_empty_ids.includes(x.id)||!x.has_cargo||!u.has_cargo||x.cargo_material!==q.kind||u.cargo_material!==q.kind||u.cargo_amount!==x.cargo_amount||r?.length!==1||!near(r[0].position,u.world))return [];
   return [{type:'r40-native-resource-cargo-observed',request_id:q.request_id,session:q.session,actor_id:x.id,material:q.kind,amount:x.cargo_amount,displayed_sequence:shown.sequence,native_sequence:live.sequence,tick:live.tick,native_actual_cargo:true,rendered_actor_current:true,assignment_causality_verified:false,deposit_verified:false}];
  });
 }catch{return [];}
}
export function mountResourceOrders({host,mapbox,canvas,getShown,getLive,getEvidence,ready,onOrder,onReceipt}){
 const E=(t,c,text)=>{const e=document.createElement(t);e.className=c;if(text)e.textContent=text;return e;};
 const style=E('style',''),rail=E('section','vc-r40-gather-strip'),caption=E('div','vc-r40-gather-caption','採集捷徑'),cards=E('div','vc-r40-gather-cards'),status=E('div','vc-r40-gather-status');
 style.textContent='.vc-battle .vc-r40-gather-strip{width:100%;display:grid;gap:2px;padding:3px 1px 0;border-top:1px solid #9e885b70;pointer-events:auto;color:#e9d4a8}.vc-r40-gather-caption,.vc-r40-gather-status{font:600 10px/1.12 system-ui;text-align:center;overflow-wrap:anywhere}.vc-r40-gather-cards{display:flex;flex-wrap:wrap;gap:2px;justify-content:center}.vc-battle .vc-r40-gather-cards button{min-width:44px;min-height:44px;flex:1 0 44px;padding:2px;font:750 11px/1.1 system-ui;color:#f8e7c7;background:linear-gradient(160deg,#516247,#22342d);border:1px solid #bda475;border-radius:3px}.vc-r40-gather-status:empty{display:none}.vc-r40-gather-strip[hidden]{display:none!important}';
 rail.append(caption,cards,status);rail.hidden=true;status.setAttribute('aria-live','polite');host.append(style);mapbox.append(rail);
 const buttons=materials.map((n,i)=>{const b=E('button','vc-r40-gather-button','採'+n);b.type='button';b.dataset.r40GatherKind=String(i);cards.append(b);return b;});
 let disposed=false,pending=null,record=null,seen=new Set(),shownTargets=[],stamp=0,lastSelection='',perf=null,eventId=0;
 function invalidate(){pending=record=null;seen.clear();status.textContent='';}
 function sync(){
  const syncStart=performance.now(),n=getLive(),w=workers(n),key=w?JSON.stringify([n.session,w.map(q=>q.id)]):'';
  if(key!==lastSelection){invalidate();lastSelection=key;}if(!w){if(!rail.hidden)rail.hidden=true;return null;}
  if(pending&&performance.now()-stamp>4000){pending=null;status.textContent='原生未確認';}
  const hidden=!ready();if(rail.hidden!==hidden)rail.hidden=hidden;if(hidden)return null;
  const layoutStart=performance.now(),rect=canvas.getBoundingClientRect(),layout_ms=performance.now()-layoutStart;
  const batch=resourceOrderPreview(getShown(),n,getEvidence(),rect,xy=>document.elementFromPoint(...xy)===canvas);shownTargets=batch.targets;
  const domStart=performance.now();let dom_writes=0;
  for(let i=0;i<buttons.length;i++){let b=buttons[i],q=shownTargets[i],title=q?'目前可見來源 #'+q.stock_id+' · 剩餘 '+q.remaining:'未有安全可見目標，請直接點戰場',label='採集'+materials[i]+'；'+title,disabled=!q||!!pending,stock=q?String(q.stock_id):undefined;
   if(b.disabled!==disabled){b.disabled=disabled;dom_writes++;}
   if(b.title!==title){b.title=title;dom_writes++;}
   if(b.getAttribute('aria-label')!==label){b.setAttribute('aria-label',label);dom_writes++;}
   if(b.dataset.r40TargetStock!==stock){if(stock===undefined)delete b.dataset.r40TargetStock;else b.dataset.r40TargetStock=stock;dom_writes++;}
  }
  const dom_ms=performance.now()-domStart;
  if(record){for(const c of observedCargo(getShown(),n,getEvidence(),record.order,record.receipt)){if(seen.has(c.actor_id))continue;seen.add(c.actor_id);status.textContent='已觀察實際載貨 '+materials[c.material]+' '+c.amount;onReceipt(c);}}
  const data={...batch.stats,layout_ms,dom_ms,dom_writes,sync_ms:performance.now()-syncStart};
  // Bounded scalar aggregate, stored only for this selected-worker session.
  if(!perf||perf.session!==data.session)perf={session:data.session,samples:0,total_sync_ms:0,max_sync_ms:0,max_preview_ms:0};
  perf.samples++;perf.total_sync_ms+=data.sync_ms;perf.max_sync_ms=Math.max(perf.max_sync_ms,data.sync_ms);perf.max_preview_ms=Math.max(perf.max_preview_ms,data.total_ms);
  return {...data,aggregate:{...perf}};
 }
 buttons.forEach((b,i)=>b.addEventListener('click',e=>{
  if(!e.isTrusted||disposed||rail.hidden||b.disabled||pending)return;
  // Copy the DOM and displayed candidate before obtaining newer native state.
  const id=++eventId,dataset={kind:b.dataset.r40GatherKind??null,stock:b.dataset.r40TargetStock??null},displayed=copyIntent(shownTargets[i]);
  const shown=getShown(),live=getLive(),evidence=getEvidence();
  const q=!host.hidden&&ready()?resourceOrderTarget(shown,live,evidence,canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,i):null;
  const witness=resourceClickWitness({id,trusted:e.isTrusted&&e.currentTarget===b,dataset,displayed,fresh:q,shown,live,evidence});
  // Preserve original local admission and fail closed on witness inconsistency.
  if(!witness.local_intent_matched){status.textContent='來源已更新 · 未下令';onReceipt({type:'r42-resource-click-rejected',click_event_r42:witness,native_order_sent:false});return;}
  const rid=onOrder(q,witness);
  if(!int(rid)||rid<=0){status.textContent='未送出原生指令';onReceipt({type:'r42-resource-click-rejected',click_event_r42:witness,native_order_sent:false,reason:'dispatch-gate'});return;}
  record=null;seen.clear();pending={...q,request_id:rid,click_event_r42:witness};stamp=performance.now();status.textContent='等待原生確認';buttons.forEach(x=>x.disabled=true);
 }));
 return {sync,invalidate,hide(){invalidate();rail.hidden=true;},reply(p){if(!pending||p?.request_id!==pending.request_id)return;const q=pending,r=resourceOrderReceipt(p,q,getLive());if(!r)return;pending=null;onReceipt(r);if(r.gather_ack_confirmed){record={order:q,receipt:r};status.textContent='原生確認 '+materials[q.kind];}else status.textContent='原生未確認採集';},dispose(){disposed=true;invalidate();rail.remove();style.remove();}};
}
