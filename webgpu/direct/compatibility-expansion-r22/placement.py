"""R22: direct, visible own-main-keep tap aid + exact native receipt.
No synthetic deselection; genuine native contextual repair remains priority.
A badge is an optional spatial target, not a new native command or model action.
"""
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R22 exact anchor: '+a[:120]+' count='+str(s.count(a)))
 return s.replace(a,b,1)

KEEP=r'''/** Native-authority own keep touch aid. 4P native displayed/rendered proof only.
 * A trusted explicit tap sends one ordinary worldTap to an actual current
 * keep interior cell. No actor ID command, fabricated deselect, automatic repair,
 * retry, payment, or hidden state. Native repair retains all normal priority.
 */
import {project,ground} from "./console-contract.mjs";
import {physicalCenter,uniqueCell} from "./actual-topology.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const int=Number.isSafeInteger,pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b,eps=0)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>Number.isFinite(x)&&Number.isFinite(b[i])&&Math.abs(x-b[i])<=eps);
const sig=s=>JSON.stringify([s.session,s.seat,s.hud.selected,s.hud.facility,s.hud.pending,s.hud.rally,s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect]);
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const cd=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]));
const rectPoint=(r,p)=>pt(r,4)&&p[0]>=r[0]&&p[0]<r[0]+r[2]&&p[1]>=r[1]&&p[1]<r[1]+r[3];
function allowed(s){
 return s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&int(s.session)&&int(s.sequence)&&int(s.tick)&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.hud.selected)&&s.hud.selected.length>0&&new Set(s.hud.selected).size===s.hud.selected.length&&Array.isArray(s.actors)&&Array.isArray(s.keeps)&&Array.isArray(s.sites)&&Array.isArray(s.stocks)&&Array.isArray(s.flags)&&s.hud.selected.every(id=>s.actors.some(a=>a.id===id&&a.seat===s.seat&&a.kind==='worker'&&a.selected===true&&a.hp>0&&mapCellCurrent(s.terrain,a.cell)));
}
function ownKeep(s){
 if(!allowed(s))return null;
 const rows=s.keeps.filter(k=>k.id===s.seat&&k.alive===true&&pt(k.world,3)&&pt(k.cell)&&k.cell.every(int)&&mapCellCurrent(s.terrain,k.cell));
 return rows.length===1?rows[0]:null;
}
function renderedKeep(s,e,k){
 if(!k||e?.session!==s.session||e.sequence!==s.sequence||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.missing?.length!==0)return false;
 const rows=e.tevy?.rendered?.filter(r=>r.id==='keep:'+k.id&&r.kind==='town_center'&&r.actual_full_triangle_sat===true&&r.actual_current_occupied_cells===81&&eq(r.world,k.world,.0001));
 return rows?.length===1&&e.staticRows?.some(r=>r.id==='keep:'+k.id&&r.kind==='actual-tevy:keep');
}
function currentPoint(s,k,p,c){
 if(!k||!pt(p)||!pt(c)||!pt(s.view.logical_rect,4)||!rectPoint(s.view.logical_rect,p)||cd(c,k.cell)>2||!mapCellCurrent(s.terrain,c))return false;
 if([...(s.hud.commands??[]).map(x=>x.rect),...(s.hud.world_input_exclusions??[])].some(r=>rectPoint(r,p)))return false;
 // The native unit picker has a <=22px forgiving halo and a direct <=8px
 // radius; exclude *all* current visible actors, not only selected workers.
 if(s.actors.some(a=>a.hp>0&&pt(a.world,3)&&mapCellCurrent(s.terrain,a.cell)&&d(project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]),p)<=23))return false;
 // Native construction resume precedes keep selection. Never redirect onto
 // another site/contact or other keep; only clear, current home interior.
 if(s.sites.some(a=>pt(a.cell)&&mapCellCurrent(s.terrain,a.cell)&&(cd(a.cell,c)<=2||(a.footprint??[]).some(q=>eq(q,c)))))return false;
 if(s.keeps.some(a=>a.id!==k.id&&a.alive&&pt(a.cell)&&mapCellCurrent(s.terrain,a.cell)&&cd(a.cell,c)<=4))return false;
 if(s.stocks.some(a=>a.left>0&&pt(a.cell)&&mapCellCurrent(s.terrain,a.cell)&&eq(a.cell,c))||s.flags.some(a=>pt(a.cell)&&mapCellCurrent(s.terrain,a.cell)&&eq(a.cell,c)))return false;
 return true;
}
function classifyPoint(s,k,p){
 const x=ground(s.view,p);if(!pt(x,3))return null;
 const c=uniqueCell(s.terrain,x[0],x[2]);return c&&currentPoint(s,k,p,c)?c:null;
}
function record(s,k,p,c){
 return {session:s.session,sequence:s.sequence,tick:s.tick,seat:s.seat,keep:k.id,keepCell:[...k.cell],keepWorld:[...k.world],cell:[...c],at:[...p],context:sig(s),priorSelection:[...s.hud.selected]};
}
export function captureDirectKeep(s,e,p){
 try{const k=ownKeep(s);if(!renderedKeep(s,e,k))return null;const c=classifyPoint(s,k,p);return c?record(s,k,p,c):null;}catch{return null;}
}
export function keepAidTarget(shown,now,e,blocked){
 try{
  const a=ownKeep(shown),b=ownKeep(now);
  if(!a||!b||!renderedKeep(shown,e,a)||sig(shown)!==sig(now)||now.sequence<shown.sequence||now.tick<shown.tick||now.tick-shown.tick>12||a.id!==b.id||!eq(a.cell,b.cell)||!eq(a.world,b.world,.0001)||typeof blocked!=='function')return null;
  // Candidate points are exact projected known cell centers, ranked by
  // distance to native keep center; no invented pathfinding or ray hit.
  const candidates=[];
  for(let dz=-2;dz<=2;dz++)for(let dx=-2;dx<=2;dx++){
   const c=[b.cell[0]+dx,b.cell[1]+dz];
   const [x,z]=physicalCenter(now.terrain,...c),p=project(now.view,[x,0,z]);
   if(!currentPoint(shown,a,p,c)||!currentPoint(now,b,p,c)||blocked(p)||!eq(classifyPoint(now,b,p),c))continue;
   candidates.push({p,c,score:Math.hypot(dx,dz)});
  }
  candidates.sort((a,b)=>a.score-b.score||a.c[1]-b.c[1]||a.c[0]-b.c[0]);
  const q=candidates[0];return q?record(now,b,q.p,q.c):null;
 }catch{return null;}
}
export function exactKeepReceipt(p,q,live){
 try{
  const k=q?.keep;if(!k||p?.request_id!==q.id||p.session!==k.session||p.session!==q.session||p.snapshot?.session!==k.session||live?.session!==k.session||live.seat!==k.seat||live.sequence!==p.snapshot.sequence||live.tick!==p.snapshot.tick||live.sequence<=k.sequence||live.tick<k.tick||live.hud.status!==p.snapshot.hud?.status||typeof p.accepted!=='boolean')return null;
  const a=live.keeps?.find(a=>a.id===k.keep&&a.alive===true&&eq(a.cell,k.keepCell)&&eq(a.world,k.keepWorld,.0001)&&mapCellCurrent(live.terrain,a.cell));
  if(!a)return null;
  const status=live.hud.status,selected=live.hud.selected;
  const home=p.accepted&&status==='已選主城。'&&Array.isArray(selected)&&selected.length===0&&live.hud.facility===-1;
  const repair=p.accepted&&typeof status==='string'&&(/^(?:村民出發維修|維修中|維修未開始)/).test(status);
  return {type:'direct-own-keep-receipt',tone:home?'success':p.accepted?'neutral':'error',text:home?'原生已選主城 · 可使用城鎮指令':repair?'原生維修回覆 · '+status:p.accepted?'原生已回覆 · 未確認主城選取':'主城點擊未送達',actualAccepted:p.accepted,actorConfirmed:false,keepConfirmed:home,native_repair_reported:repair,native_status:status,request_id:q.id,session:k.session,keep_id:k.keep,cell:k.cell,sequence:live.sequence,tick:live.tick,prior_selected:k.priorSelection,selected_retained:eq(selected,k.priorSelection),payment_confirmed:false};
 }catch{return null;}
}
function cssXY(canvas,s,q){
 const r=canvas.getBoundingClientRect(),[x,y,w,h]=s.view.logical_rect;
 return [r.left+(q.at[0]-x)*r.width/w,r.top+(q.at[1]-y)*r.height/h];
}
export function mountKeepAid({host,canvas,getShown,getLive,getEvidence,ready,sameView,blocked,onTap}){
 const b=document.createElement('button');b.type='button';b.className='vc-native-keep-aid';b.hidden=true;
 b.setAttribute('aria-label','點我方主城，交原生判定城鎮或維修指令');
 b.innerHTML='<svg viewBox="0 0 24 20" aria-hidden="true"><path d="M2 17V5h4v4h3V3h6v6h3V5h4v12H2zM10 17v-5h4v5"/></svg><span>主城</span>';
 const st=document.createElement('style');st.textContent='.vc-battle .vc-native-keep-aid{position:absolute;z-index:2;width:50px;height:44px;min-width:50px;min-height:44px;transform:translate(-50%,-50%);display:grid;grid-template-rows:17px 13px;align-content:center;justify-items:center;gap:1px;padding:2px;color:#f3e3ad;background:linear-gradient(#3b493cdb,#10221de0);border:1px solid #d6bd80;box-shadow:0 2px 7px #0008;touch-action:manipulation;font-size:10px;line-height:1}.vc-native-keep-aid svg{width:22px;height:18px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linejoin:round}.vc-native-keep-aid[data-press=true]{border-color:#fff0cb;background:#655732}';
 host.append(st,b);let press=null,closed=false;
 const clear=()=>{press=null;delete b.dataset.press;b.hidden=true;};
 function target(){
  if(closed||!ready()||!sameView())return null;
  const s=getShown(),n=getLive(),q=keepAidTarget(s,n,getEvidence(),blocked);
  if(!q)return null;
  const xy=cssXY(canvas,n,q),r=canvas.getBoundingClientRect();
  // Badge occupies its own visible, unoccluded canvas space. This is a
  // presentation hit-test only; actual sent point remains native authority.
  const offsets=[[0,0],[-24,-21],[24,-21],[-24,21],[24,21]];
  if(offsets.some(([dx,dy])=>{const x=xy[0]+dx,y=xy[1]+dy,hit=document.elementsFromPoint(x,y).find(el=>el!==b&&!b.contains(el));return x<=r.left||x>=r.right||y<=r.top||y>=r.bottom||hit!==canvas;}))return null;
  return {...q,xy};
 }
 function sync(){
  const q=target();if(!q){clear();return;}
  const r=host.getBoundingClientRect();b.style.left=(q.xy[0]-r.left)+'px';b.style.top=(q.xy[1]-r.top)+'px';b.hidden=false;
  if(press&&(q.context!==press.context||!eq(q.cell,press.cell)||d(q.xy,press.xy)>7)){clear();return;}
 }
 const cancelPress=()=>{press=null;delete b.dataset.press;};
 const inside=e=>{const hit=document.elementFromPoint(e.clientX,e.clientY);return hit===b||!!hit&&b.contains(hit);};
 b.addEventListener('pointerdown',e=>{if(!e.isTrusted||!e.isPrimary||b.hidden||!inside(e))return;const q=target();if(!q)return;press={...q,pointer:e.pointerId,start:[e.clientX,e.clientY]};b.dataset.press='true';});
 b.addEventListener('pointermove',e=>{if(press&&e.pointerId===press.pointer&&d(press.start,[e.clientX,e.clientY])>9)cancelPress();});
 b.addEventListener('pointercancel',cancelPress);
 b.addEventListener('pointerleave',cancelPress);
 // Consume the trusted primary pointer-up exactly once. Never use the
 // synthesized touch click as a second input; no automatic retry.
 b.addEventListener('pointerup',e=>{
  if(!e.isTrusted||!e.isPrimary||b.hidden||!press||e.pointerId!==press.pointer)return;
  const old=press,q=target(),valid=inside(e)&&d(old.start,[e.clientX,e.clientY])<10;cancelPress();
  if(!valid||!q||old.context!==q.context||!eq(old.cell,q.cell)||d(old.xy,q.xy)>7)return;
  clear();onTap(q);
 });
 b.addEventListener('click',e=>{
  // Genuine focused keyboard activation only. Pointer input is handled
  // above, including Safari touch-generated trusted click events.
  if(!e.isTrusted||b.hidden||e.detail!==0||e.pointerType||document.activeElement!==b||e.sourceCapabilities?.firesTouchEvents===true)return;
  const q=target();if(!q)return;clear();onTap(q);
 });
 return {sync,hide:clear,dispose(){closed=true;clear();b.remove();st.remove();}};
}
'''
def feedback(s):
 s=once(s,'import {captureDirectGather,exactDirectGatherReceipt} from "./compatibility-direct-gather-r21.mjs";','import {captureDirectGather,exactDirectGatherReceipt} from "./compatibility-direct-gather-r21.mjs";\nimport {exactKeepReceipt} from "./compatibility-direct-own-keep-r22.mjs";')
 s=once(s,' const gather=exactDirectGatherReceipt(p,q,live);',' const home=exactKeepReceipt(p,q,live);if(home)return home;\n const gather=exactDirectGatherReceipt(p,q,live);')
 s=once(s,'onGatherReceipt=()=>{}})','onGatherReceipt=()=>{},onKeepReceipt=()=>{}})')
 s=once(s,'militaryGround=null,prospective=null})','militaryGround=null,prospective=null,keep=null})')
 s=once(s,'gather:captureDirectGather(s,type,actor)}','gather:captureDirectGather(s,type,actor),keep}')
 s=once(s,"build?'等待原生建造回覆 · 尚未確認':militaryGround?","build?'等待原生建造回覆 · 尚未確認':keep?'等待原生主城回覆':militaryGround?")
 s=once(s,'else if(own.gather){','else if(own.keep){last=null;show("neutral","未確認主城選取 · 查看原生指揮欄",own.xy,3000);}else if(own.gather){')
 s=once(s,'else if(out.type==="direct-worker-gather-receipt")onGatherReceipt(out);','else if(out.type==="direct-own-keep-receipt")onKeepReceipt(out);else if(out.type==="direct-worker-gather-receipt")onGatherReceipt(out);')
 return s

def transform_console(s):
 s=once(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r21.mjs";','import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r22.mjs";\nimport {captureDirectKeep,mountKeepAid} from "./compatibility-direct-own-keep-r22.mjs";')
 s=once(s,'onGatherReceipt:v=>onGesture(v)}),boxPreview=','onGatherReceipt:v=>onGesture(v),onKeepReceipt:v=>onGesture(v)}),boxPreview=')
 s=once(s,' const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});',''' const keepAid=mountKeepAid({host,canvas,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result,ready:available,sameView:sameVisibleCamera,blocked:blockedWorld,onTap(q){run(()=>{if(!available()||!sameVisibleCamera())return;economy.dismissForWorldGesture();resetGesture();const state=client.snapshot;if(state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick)return;const rid=client.worldTap(q.at);marchReadback.clear();worldFeedback.sent(rid,state,{type:"tap",xy:q.xy,at:q.at,shown:snapshot,keep:q});onGesture({type:"direct-own-keep-tap",request_id:rid,session:q.session,keep_id:q.keep,cell:q.cell,at:q.at,native_world_tap_only:true});});}});
 const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});''')
 s=once(s,'worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy,at:target.at,shown:snapshot,militaryGround:target.militaryGround??null});','worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy,at:target.at,shown:snapshot,militaryGround:target.militaryGround??null,keep:!q.actorIntent&&!target.militaryGround?captureDirectKeep(snapshot,result,target.at):null});')
 # Synchronize after all HUD/layout changes, ensuring badge visibility tracks
 # exact current selection/renderer proof, not stale pointer data.
 s=once(s,'snapshot=s;result=r;commandDesk.sync(s,renderReady());','snapshot=s;result=r;keepAid.sync();commandDesk.sync(s,renderReady());')
 s=once(s,'hide(){productionHandoff.hide();','hide(){keepAid.hide();productionHandoff.hide();')
 s=once(s,'dispose(){productionHandoff.dispose();','dispose(){keepAid.dispose();productionHandoff.dispose();')
 return s

def overlay(p):
 return {
  'runtime/compatibility-direct-own-keep-r22.mjs':KEEP.encode(),
  'runtime/compatibility-world-feedback-r22.mjs':feedback((p/'runtime/compatibility-world-feedback-r21.mjs').read_text()).encode()
 }
