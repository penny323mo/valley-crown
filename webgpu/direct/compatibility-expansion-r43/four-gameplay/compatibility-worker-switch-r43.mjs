/** Explicitly switch to one other current own worker using native world-box input.
 * A rectangular selection changes no actor orders even when actors move. No JS
 * selection mutation, direct ID RPC, auto order, retry, or estimated receipt.
 * Refuse unsafe/coincident positions rather than attempting a contextual tap.
 */
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
import {nativeBoxScale} from "./compatibility-regiment-detach-r38.mjs";
import {groupSelection,previewGroup} from "./compatibility-group-touch-r17.mjs";
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const integer=n=>Number.isSafeInteger(n)&&n>=0;
const sameWorld=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((n,i)=>Math.abs(n-b[i])<1e-4);
const inside=(p,r,m=0)=>pt(p)&&pt(r,4)&&p[0]>=r[0]+m&&p[1]>=r[1]+m&&p[0]<r[0]+r[2]-m&&p[1]<r[1]+r[3]-m;
const overlap=(a,b)=>a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3];
const readyContext=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&integer(s.session)&&integer(s.sequence)&&integer(s.tick)&&integer(s.seat)&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.actors)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.world_input_exclusions);
const projection=(s,a)=>project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
const camera=s=>[s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect];
const unique=rows=>new Set(rows.map(r=>r.id)).size===rows.length;
function actors(s){
 const rows=s.actors.filter(a=>a.seat===s.seat);
 if(!unique(s.actors)||rows.some(a=>!integer(a.id)||!Number.isFinite(a.hp)||a.hp<=0||!pt(a.world,3)||!pt(a.cell)||!mapCellCurrent(s.terrain,a.cell)))return null;
 return rows;
}
function hitRect(box,padding=0){return [box[0]-padding,box[1]-padding,box[2]+2*padding,box[3]+2*padding];}
const css=(s,r,p)=>[r.left+(p[0]-s.view.logical_rect[0])*r.width/s.view.logical_rect[2],r.top+(p[1]-s.view.logical_rect[1])*r.height/s.view.logical_rect[3]];
const points=box=>[0,.25,.5,.75,1].flatMap(u=>[0,.5,1].map(v=>[box[0]+u*box[2],box[1]+v*box[3]]));
/** Return exactly one prospective selected actor, only if it can fit an
 * isolated native selection rectangle through the existing box gesture.
 * The box uses a conservative 36 CSS px minimum diagonal (native threshold 12).
 * Require 40 logical px too, using conservative min CSS axis scale.
 * Long narrow boxes allow a member of a formation to be isolated without a
 * contextual tap. Both shown/live projections must include the same actor
 * with a small safety margin and exclude all other visible own actors.
 */
function isolatedWorker(shown,live,ev,rect,clear,id,nativeMetrics,lock=null){
 try{
  if(!integer(id)||!readyContext(shown)||!readyContext(live)||shown.session!==live.session||shown.seat!==live.seat||!eq(camera(shown),camera(live))||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>3||!rect||![rect.left,rect.top,rect.width,rect.height].every(Number.isFinite)||rect.width<=0||rect.height<=0||typeof clear!=="function")return null;
  if(ev?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||ev.actual_backend!=="webgl2"||ev.session!==shown.session||ev.sequence!==shown.sequence||ev.missing?.length!==0||!Array.isArray(ev.actors)||!unique(ev.actors))return null;
  const a=groupSelection(shown),b=groupSelection(live);
  if(!a||!b||!a.ids.length||!eq(a.ids,b.ids)||a.ids.includes(id)||lock&&(!eq(lock.group_before,b.ids)||lock.id!==id||lock.session!==live.session||lock.context!==JSON.stringify(camera(live))||live.sequence<lock.sequence||live.tick<lock.tick||live.tick-lock.tick>8))return null;
  const ss=actors(shown),ls=actors(live);if(!ss||!ls)return null;
  const first=ss.find(x=>x.id===id),now=ls.find(x=>x.id===id),r=ev.actors.find(x=>x.id===id);
  if(!first||!now||first.kind!=="worker"||now.kind!=="worker"||first.selected!==false||now.selected!==false||first.team!==now.team||first.mode!==now.mode||lock&&(lock.mode!==now.mode||lock.idle!==(now.mode==="idle")||lock.empty!==(now.has_cargo===false&&now.cargo_amount===0))||["build","depot_build","repair"].includes(now.mode)||!r||r.kind!==first.kind||r.team!==first.team||!sameWorld(r.position,first.world))return null;
  const p=projection(shown,first),q=projection(live,now);
  if(!pt(p)||!pt(q)||Math.hypot(p[0]-q[0],p[1]-q[1])>4)return null;
  const v=live.view.logical_rect;if(!pt(v,4)||v[2]<=0||v[3]<=0)return null;
  const scale=nativeBoxScale(live,rect,nativeMetrics);if(!(scale>0))return null;
  // Use only current live & presented rows. Never infer unseen positions.
  const others=[...ss.filter(x=>x.id!==id).map(x=>projection(shown,x)),...ls.filter(x=>x.id!==id).map(x=>projection(live,x))];
  if(others.some(x=>!pt(x)))return null;
  const excludes=[...shown.hud.commands.map(c=>c.rect),...shown.hud.world_input_exclusions,...live.hud.commands.map(c=>c.rect),...live.hud.world_input_exclusions];
  if(excludes.some(r=>!pt(r,4)||r[2]<0||r[3]<0))return null;
  const center=[(p[0]+q[0])/2,(p[1]+q[1])/2],long=Math.max(40,36/scale);
  // Center around current member; enumerate distinct orientation/aspect
  // choices. Refuse if no legal selection-only gesture can isolate it.
  for(const [w,h] of [[long,long],[long,16],[16,long],[long,22],[22,long],[long*.76,long*.76]]){
   if(Math.hypot(w,h)<40||Math.hypot(w,h)*scale<36)continue;
   const box=[center[0]-w/2,center[1]-h/2,w,h],low=box.slice(0,2),high=[box[0]+w,box[1]+h];
   if(!inside(low,v,5)||!inside(high,v,5)||!inside(p,box,5)||!inside(q,box,5))continue;
   if(others.some(x=>inside(x,hitRect(box,5)))||excludes.some(r=>overlap(hitRect(box,2),r)))continue;
   if(!points(box).every(x=>clear(css(live,rect,x))))continue;
   const prospective=previewGroup(shown,ev,low,high);if(!prospective.ready||!eq(prospective.ids,[id]))continue;
   return {id,kind:now.kind,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,group_before:b.ids,a:low,b:high,xy:css(live,rect,center),css_diagonal_lower_bound:Math.hypot(w,h)*scale,idle:now.mode==="idle",mode:now.mode,empty:now.has_cargo===false&&now.cargo_amount===0,context:JSON.stringify(camera(live))};
  }
  return null;
 }catch{return null;}
}
export function classifyWorkerSwitch(reply,expect){
 if(!expect||reply?.request_id!==expect.request_id||reply.session!==expect.session||reply.snapshot?.session!==expect.session||typeof reply.accepted!=="boolean")return null;
 const s=reply.snapshot,g=groupSelection(s);
 const confirmed=reply.accepted&&g?.ids.length===1&&g.ids[0]===expect.id&&g.rows[0]?.kind===expect.kind&&s.hud.status==="已選 1 個單位。"&&s.hud.facility===-1&&s.sequence>expect.sequence&&s.tick>=expect.tick;
 return {type:"r43-native-worker-switch-receipt",request_id:reply.request_id,session:reply.session,actor:expect.id,group_before:expect.group_before,selected_ids:g?.ids??null,native_status:s?.hud?.status??null,accepted:reply.accepted,selection_confirmed:!!confirmed,native_box_only:true,assignment_issued:false};
}

// The current selection is explicitly replaced (selection only), so an
// army can keep marching while the player selects a different working/idle
// villager. No auto-dispatch: current own actors and an isolated box only.
export function switchWorkerTarget(shown,live,ev,rect,clear,nativeMetrics,lock=null){
 try{
  if(!readyContext(shown)||!readyContext(live)||!Array.isArray(live.actors)||live.actors.length>512)return null;
  const g=groupSelection(live);if(!g?.ids.length)return null;
  if(lock)return isolatedWorker(shown,live,ev,rect,clear,lock.id,nativeMetrics,lock);
  // Try bounded candidates in useful order; the strict box gate still decides.
  const center=[rect.left+rect.width/2,rect.top+rect.height/2];
  const rows=live.actors.filter(a=>a.seat===live.seat&&a.kind==="worker"&&!g.ids.includes(a.id)&&a.selected===false&&!["build","depot_build","repair"].includes(a.mode)&&pt(a.world,3)).map(a=>({id:a.id,idle:a.mode==="idle",empty:a.has_cargo===false&&a.cargo_amount===0,p:css(live,rect,projection(live,a))})).filter(a=>pt(a.p));
  rows.sort((a,b)=>Number(b.idle)-Number(a.idle)||Number(b.empty)-Number(a.empty)||Math.hypot(a.p[0]-center[0],a.p[1]-center[1])-Math.hypot(b.p[0]-center[0],b.p[1]-center[1])||a.id-b.id);
  for(const a of rows.slice(0,8)){const q=isolatedWorker(shown,live,ev,rect,clear,a.id,nativeMetrics);if(q)return q;}
  return null;
 }catch{return null;}
}
const text=(e,t)=>{if(e.textContent!==t)e.textContent=t;};
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
export function mountWorkerSwitch({host,mapbox,canvas,getShown,getLive,getEvidence,getMetrics,ready,onPick,onReceipt}){
 const b=document.createElement("button"),t=document.createElement("b"),status=document.createElement("small"),style=document.createElement("style");
 b.type="button";b.className="vc-r43-switch-worker";b.dataset.r43SwitchWorker="true";b.hidden=true;b.disabled=true;b.append(t,status);mapbox.append(b);
 style.textContent=".vc-battle .vc-r43-switch-worker{display:flex;width:100%;min-width:44px;min-height:44px;flex-direction:column;align-items:center;justify-content:center;padding:2px 4px;gap:1px;background:linear-gradient(145deg,#5e6348,#283d30 70%,#18261e);color:#ffeac1;border:1px solid #bda66f;font:750 12px/1.05 system-ui,sans-serif;pointer-events:auto;touch-action:manipulation}.vc-r43-switch-worker small{font:600 9px/1.15 system-ui,sans-serif;color:#ccd6bd}.vc-r43-switch-worker[hidden]{display:none!important}.vc-r43-switch-worker[disabled]{opacity:.6}";host.append(style);
 let last=null,press=null,pending=null,disposed=false;
 function cancel(){press=null;delete b.dataset.press;}
 function target(lock=null){return !disposed&&!host.hidden&&ready()?switchWorkerTarget(getShown(),getLive(),getEvidence(),canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,getMetrics(),lock):null;}
 function hide(){cancel();last=null;pending=null;b.hidden=true;b.disabled=true;delete b.dataset.r43ActorId;delete b.dataset.r43State;}
 function sync(s,valid){
  if(pending){
   if(s?.session!==pending.session||performance.now()-pending.stamp>4000){hide();return;}
   return;
  }
  if(press&&s?.session===press.q.session&&performance.now()-press.stamp<=1100)return;
  // Keep the slot stable while selected: qualification must see the actual
  // button layout, not evaluate a hidden slot then cover the target later.
  const live=getLive();
  if(!valid||!ready()||!readyContext(live)||!live.hud.selected.length){if(!b.hidden)hide();return;}
  if(b.hidden)b.hidden=false;
  const q=target();
  if(!q){last=null;if(!b.disabled)b.disabled=true;if(b.dataset.r43ActorId!==undefined)delete b.dataset.r43ActorId;if(b.dataset.r43State!=="unavailable")b.dataset.r43State="unavailable";text(t,"換選村民");text(status,"目前沒有安全選取");const title="目前未有安全可見村民可換選";if(b.getAttribute("aria-label")!==title)b.setAttribute("aria-label",title);return;}
  last=q;if(b.disabled)b.disabled=false;if(b.dataset.r43ActorId!==String(q.id))b.dataset.r43ActorId=String(q.id);if(b.dataset.r43State!=="ready")b.dataset.r43State="ready";text(t,(q.idle?"選待命村民":"換選村民")+" #"+q.id);text(status,q.idle?"待命・只換選取":q.empty?"目前空手・只換選取":"只換選取・不改工作");
  const title=t.textContent+"；只改選取，不移動、不派工";if(b.getAttribute("aria-label")!==title)b.setAttribute("aria-label",title);
 }
 function inside(e){const x=document.elementFromPoint(e.clientX,e.clientY);return !!x&&(x===b||b.contains(x));}
 function send(q){const rid=onPick(q);if(!Number.isSafeInteger(rid)||rid<=0){hide();return;}pending={...q,request_id:rid,stamp:performance.now()};b.disabled=true;b.dataset.r43State="sent";text(status,"等候原生換選");}
 function down(e){if(!e.isTrusted||!e.isPrimary||e.button!==0||b.hidden||b.disabled||pending||!inside(e))return;const q=last&&target(last);if(!q||String(q.id)!==b.dataset.r43ActorId)return;press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press="true";}
 function other(e){if(e.isTrusted&&press&&e.pointerId!==press.id)cancel();}
 function move(e){if(e.isTrusted&&press?.id===e.pointerId&&d(press.xy,[e.clientX,e.clientY])>9)cancel();}
 function up(e){if(!e.isTrusted||!e.isPrimary||!press||press.id!==e.pointerId)return;const p=press,q=inside(e)&&d(p.xy,[e.clientX,e.clientY])<10&&performance.now()-p.stamp<=1100?target(p.q):null;cancel();if(q)send(q);}
 function canceled(e){if(e.isTrusted&&press?.id===e.pointerId)cancel();}
 function keyboard(e){if(!e.isTrusted||e.detail!==0||e.pointerType||e.sourceCapabilities?.firesTouchEvents===true||document.activeElement!==b||b.hidden||b.disabled||pending)return;const q=last&&target(last);if(q&&String(q.id)===b.dataset.r43ActorId)send(q);}
 b.addEventListener("pointerdown",down);b.addEventListener("click",keyboard);
 document.addEventListener("pointerdown",other,true);document.addEventListener("pointermove",move,true);document.addEventListener("pointerup",up,true);document.addEventListener("pointercancel",canceled,true);
 return {sync,hide,reply(p){if(!pending||p?.request_id!==pending.request_id)return;const r=classifyWorkerSwitch(p,pending);if(!r)return;onReceipt(r);hide();},dispose(){disposed=true;hide();document.removeEventListener("pointerdown",other,true);document.removeEventListener("pointermove",move,true);document.removeEventListener("pointerup",up,true);document.removeEventListener("pointercancel",canceled,true);b.remove();style.remove();}};
}
