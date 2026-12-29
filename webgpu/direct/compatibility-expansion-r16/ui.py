"""R16 direct military ground-tap clarity using the actual existing world-tap bridge.
A conservative projected-target guard distinguishes a clear-ground touch from
contextual unit/building/flag/stock taps; no new game model, placement rule,
coordinate change across destination cells, authority, automatic command or retry.
The existing R15 lifecycle and native controls remain intact.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R16 UI anchor {s.count(a)}: {a[:100]}")
    return s.replace(a,b,1)

def transform_html(s):
    a='<link rel="stylesheet" href="runtime/compatibility-lifecycle-r15.css">'
    return once(s,a,a+'\n<link rel="stylesheet" href="runtime/compatibility-direct-ground-r16.css">')

def transform_console(s):
    s=once(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r11.mjs";',
      '''import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r16.mjs";
import {militarySelection,captureMilitaryGround,resolveMilitaryGround} from "./compatibility-direct-ground-r16.mjs";''')
    s=once(s,'const worldFeedback=mountWorldFeedback({host,canvas});installStableCommandStyle(host);',
      '''const worldFeedback=mountWorldFeedback({host,canvas,onMilitaryReceipt:v=>onGesture({type:"military-ground-receipt",...v})});installStableCommandStyle(host);''')
    s=once(s,'active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent});if(active.size===1&&!multi&&!client.snapshot.hud.pending&&!blockedWorld(p))worldFeedback.mark([e.clientX,e.clientY]);',
      '''const groundIntent=active.size===0&&!actorIntent&&e.pointerType==="touch"&&sameVisibleCamera()&&!blockedWorld(p)?captureMilitaryGround(snapshot,result,p,performance.now()):null;active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent,groundIntent});if(active.size===1&&!multi&&!client.snapshot.hud.pending&&!blockedWorld(p))worldFeedback.mark([e.clientX,e.clientY],groundIntent?"military_ground":null);''')
    s=once(s,'const target=resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld);if(target.at){const state=client.snapshot,rid=client.worldTap(target.at);worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy,at:target.at,shown:snapshot});onGesture({type:"tap",request_id:rid,session:state.session,at:target.at,...(q.actorIntent?{original_at:p,touch_actor_intent:{actor_id:target.actorId,coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence}}:{})});}else{worldFeedback.reject(xy,"單位已移動或被遮擋 · 請再次點選");}',
      '''const target=q.groundIntent?resolveMilitaryGround(q.groundIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld);if(target.at){const state=client.snapshot,rid=client.worldTap(target.at);worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy,at:target.at,shown:snapshot,militaryGround:target.militaryGround??null});onGesture({type:"tap",request_id:rid,session:state.session,at:target.at,...(q.actorIntent?{original_at:p,touch_actor_intent:{actor_id:target.actorId,coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence}}:{}),...(target.militaryGround?{original_at:p,military_ground_intent:target.militaryGround}:{})});}else{worldFeedback.reject(xy,q.groundIntent?"目的地附近目標已變動 · 點可見空地重試":"單位已移動或被遮擋 · 請再次點選");}''')
    # Distinct concise selected-unit instruction, no overlay taking map input.
    s=once(s,'const view=selectedCurrent(s),hasSelection=view.rows.length>0;',
      '''const view=selectedCurrent(s),hasSelection=view.rows.length>0;const military=militarySelection(s);host.classList.toggle("vc-military-ground-r16",!!military);setStableText(it,military?"部隊 · 點地移動":"選取");if(military)it.setAttribute("title","點可見空地直接移動；點敵軍直接攻擊；點建築或單位選取");else it.removeAttribute("title");''')
    return s

GROUND=r"""
/** Read-only contextual targeting assistance; logical native pixels only.
 * Native remains the sole authority and ordinary explicit contextual taps are
 * unchanged. The conservative projected extents are exclusion guidance, NOT
 * exact mesh/raycast results or a pathfinding/passability guarantee.
 */
import {project,ground} from "./console-contract.mjs";
import {physicalCenter,uniqueCell,cellIndex as indexOf} from "./actual-topology.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const finite=Number.isFinite,pt=(p,n=2)=>Array.isArray(p)&&p.length===n&&p.every(finite);
const equal=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const roles=new Set(["spear","bow","horse","armor","armour","ram","guardian"]);
const allowed=s=>s?.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending;
export function militarySelection(s){
  if(!allowed(s)||!Array.isArray(s.hud.selected)||!s.hud.selected.length||!Array.isArray(s.actors))return null;
  const ids=[...s.hud.selected].sort((a,b)=>a-b);
  if(ids.length!==new Set(ids).size||!ids.every(x=>Number.isSafeInteger(x)&&x>0))return null;
  const rows=ids.map(id=>s.actors.find(a=>a.id===id&&a.seat===s.seat&&a.selected===true&&roles.has(a.kind)&&finite(a.hp)&&a.hp>0&&mapCellCurrent(s.terrain,a.cell)));
  if(rows.some(a=>!a))return null;
  return {ids,rows};
}
const inside=(v,p)=>pt(p)&&pt(v?.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&p[0]>=v.logical_rect[0]&&p[0]<v.logical_rect[0]+v.logical_rect[2]&&p[1]>=v.logical_rect[1]&&p[1]<v.logical_rect[1]+v.logical_rect[3];
const viewSig=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect]);
const cellDistance=(t,a,b)=>{const x=a[0]-b[0],z=a[1]-b[1];return Math.max(Math.abs(x),Math.abs(z),t.hex?Math.abs(x+z):0);};
function containsProjectedBox(v,p,lo,hi,height,margin=3){
  const points=[];for(const x of [lo[0],hi[0]])for(const z of [lo[1],hi[1]])for(const y of [0,height])points.push(project(v,[x,y,z]));
  return p[0]>=Math.min(...points.map(q=>q[0]))-margin&&p[0]<=Math.max(...points.map(q=>q[0]))+margin&&p[1]>=Math.min(...points.map(q=>q[1]))-margin&&p[1]<=Math.max(...points.map(q=>q[1]))+margin;
}
function cellBox(t,cells,margin=.12){
  const points=cells.filter(c=>pt(c)).map(c=>physicalCenter(t,...c));if(!points.length)return null;
  const half=t.cell_m*(t.hex?.58:.5)+margin;
  return [[Math.min(...points.map(p=>p[0]))-half,Math.min(...points.map(p=>p[1]))-half],[Math.max(...points.map(p=>p[0]))+half,Math.max(...points.map(p=>p[1]))+half]];
}
const none=(kind,reason,cell=null)=>({kind,reason,cell});
export function classifyMilitaryGround(s,at,evidence=null){
  try {
    const military=militarySelection(s),v=s?.view,t=s?.terrain;
    if(!military||!mapCapability(s).ready||!inside(v,at))return none("unavailable","selection_or_map");
    if(evidence&&(evidence.session!==s.session||evidence.sequence!==s.sequence))return none("unavailable","stale_display");
    const world=ground(v,at);if(!pt(world,3))return none("unavailable","ground_projection");
    const c=uniqueCell(t,world[0],world[2]);if(!c||!mapCellCurrent(t,c)||t.known[indexOf(t,...c)]!==1)return none("unavailable","not_current_grass",c);
    const rects=[...(s.hud.commands??[]).map(x=>x.rect),...(s.hud.world_input_exclusions??[])];
    if(rects.some(r=>pt(r,4)&&at[0]>=r[0]&&at[0]<r[0]+r[2]&&at[1]>=r[1]&&at[1]<r[1]+r[3]))return none("unavailable","native_control",c);
    const ar=Math.max(3,Math.min(8,v.logical_rect[3]/v.orthographic_size*.8));
    // Match the real native friendly +.52 direct actor picker radius while
    // deliberately over-excluding hostile/unknown allegiance actor halos.
    for(const a of s.actors){
      if(!pt(a.world,3)||!mapCellCurrent(t,a.cell))continue;
      const anchor=project(v,[a.world[0],a.world[1]+.52,a.world[2]]);
      const radius=a.seat===s.seat?ar+3:25;
      if(dist(at,anchor)<=radius||cellDistance(t,c,a.cell)<=1)return none("context_target","actor",c);
    }
    // Timber stronghold actual native map keep_radius=4 and native ray-hit
    // traverses 8 world metres. Conservative projected prism protects a
    // deliberate roof tap; the 81-cell square comes from native radius 4.
    for(const a of s.keeps??[]){
      if(!a.alive||!pt(a.world,3)||!mapCellCurrent(t,a.cell))continue;
      const r=t.cell_m*(t.hex?7:4.5)+.45,lo=[a.world[0]-r,a.world[2]-r],hi=[a.world[0]+r,a.world[2]+r];
      if(cellDistance(t,c,a.cell)<=4||containsProjectedBox(v,at,lo,hi,8))return none("context_target","keep_projection",c);
    }
    for(const a of s.sites??[]){
      if(!pt(a.cell)||!mapCellCurrent(t,a.cell))continue;
      const foot=Array.isArray(a.footprint)&&a.footprint.length?a.footprint:[a.cell],box=cellBox(t,foot,.35);
      if(foot.some(q=>equal(c,q))||box&&containsProjectedBox(v,at,...box,a.kind==="watchtower"?10:6))return none("context_target","site_projection",c);
    }
    for(const a of s.stocks??[]){
      if(!(a.left>0)||!pt(a.world,3)||!mapCellCurrent(t,a.cell))continue;
      const r=t.cell_m*(a.kind===1?2.8:1.5),box=[[a.world[0]-r,a.world[2]-r],[a.world[0]+r,a.world[2]+r]];
      if(cellDistance(t,c,a.cell)<=2||containsProjectedBox(v,at,...box,a.kind===1?7:2.8,3))return none("context_target","stock_projection",c);
    }
    for(const a of s.flags??[]){
      if(!pt(a.world,3)||!mapCellCurrent(t,a.cell))continue;
      if(cellDistance(t,c,a.cell)<=2||dist(at,project(v,a.world))<=17||containsProjectedBox(v,at,[a.world[0]-.6,a.world[2]-.6],[a.world[0]+.6,a.world[2]+.6],4))return none("context_target","flag_projection",c);
    }
    return {kind:"open_ground",cell:c,reason:"clear_visible_context",selected:military.ids};
  }catch{return none("unavailable","invalid_geometry");}
}
export function captureMilitaryGround(s,evidence,at,stamp){
  const x=classifyMilitaryGround(s,at,evidence);
  return x.kind==="open_ground"&&finite(stamp)?{session:s.session,sequence:s.sequence,tick:s.tick,view:viewSig(s.view),ids:x.selected,cell:x.cell,at:[...at],stamp}:null;
}
export function resolveMilitaryGround(intent,now,at,rect,stamp,blocked){
  const fail=reason=>({at:null,reason});const military=militarySelection(now);
  if(!intent||!military||now.session!==intent.session||now.sequence<intent.sequence||!equal(intent.ids,military.ids)||viewSig(now.view)!==intent.view||!inside(now.view,at)||!finite(stamp)||stamp<intent.stamp||stamp-intent.stamp>1800||now.tick-intent.tick>24||typeof blocked!=="function")return fail("changed_context");
  const q=classifyMilitaryGround(now,at);
  let target=q.kind==="open_ground"&&!blocked(at)?[...at]:null,corrected=false;
  // Only recover a previous clear-ground tap when a fresh contextual object
  // moved into the release point. Consider nearby logical points in the
  // *same* native cell, at most 5 CSS pixels away; never redirect to another
  // cell, send actor/building IDs, issue a retry, or guess passability.
  if(!target&&q.kind==="context_target"&&equal(q.cell,intent.cell)&&rect?.width>0&&rect?.height>0){
    const t=now.terrain,[x,z]=physicalCenter(t,...intent.cell),center=project(now.view,[x,0,z]);
    const scale=[rect.width/now.view.logical_rect[2],rect.height/now.view.logical_rect[3]];
    const candidates=[center,intent.at,...[1,2,3,4].flatMap(n=>[[at[0]+n,at[1]],[at[0]-n,at[1]],[at[0],at[1]+n],[at[0],at[1]-n]])];
    const d=p=>Math.hypot((p[0]-at[0])*scale[0],(p[1]-at[1])*scale[1]);
    for(const p of candidates.filter(p=>inside(now.view,p)&&d(p)<=5).sort((a,b)=>d(a)-d(b))){
      const fresh=classifyMilitaryGround(now,p);
      if(fresh.kind==="open_ground"&&equal(fresh.cell,q.cell)&&!blocked(p)){target=[...p];corrected=dist(target,at)>.01;break;}
    }
  }
  if(!target)return fail("fresh_ground_ambiguous");
  const fresh=classifyMilitaryGround(now,target);
  return {at:target,corrected,militaryGround:{cell:fresh.cell,selected:military.ids,from_sequence:intent.sequence,to_sequence:now.sequence,coordinate_corrected:corrected,session:now.session}};
}
/** Match one actual accepted request. Native route acceptance alone is not
 * success: require the exact native movement status, preserved selection and
 * an observed moving selected unit. No completion/path/success guess. */
export function classifyMilitaryReceipt(p,intent){
  if(!p||!intent||p.request_id!==intent.id||p.session!==intent.session||p.snapshot?.session!==intent.session||typeof p.accepted!=="boolean")return null;
  const s=p.snapshot,h=s.hud??{},ids=Array.isArray(h.selected)?[...h.selected].sort((a,b)=>a-b):null;
  const selected=equal(ids,intent.selected),motion=(s.actors??[]).filter(a=>intent.selected.includes(a.id)&&a.seat===s.seat&&a.selected===true&&a.mode==="move").map(a=>a.id);
  const confirmed=p.accepted&&selected&&h.status==="已落移動指令。"&&motion.length>0;
  const text=!p.accepted?"移動指令未送達":confirmed?"原生已下達移動指令":!selected?"原生改為其他目標 · 未確認移動":"原生已回覆 · 未確認移動";
  return {tone:confirmed?"success":!p.accepted||!selected?"error":"neutral",text,actualAccepted:p.accepted,actorConfirmed:false,movementConfirmed:confirmed,request_id:p.request_id,session:intent.session,cell:intent.cell,native_status:h.status??null,selected_retained:selected,moving_ids:motion};
}
"""

def feedback(src):
    src=once(src,'import {captureConstructionIntent,classifyConstructionReceipt} from "./current-native-construction-ack-r11.mjs";',
      '''import {captureConstructionIntent,classifyConstructionReceipt} from "./current-native-construction-ack-r11.mjs";
import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";''')
    src=once(src,'if(q.build)return classifyConstructionReceipt(p,q,live);','if(q.build)return classifyConstructionReceipt(p,q,live);\n if(q.militaryGround)return classifyMilitaryReceipt(p,q.militaryGround);')
    src=once(src,'export function mountWorldFeedback({host,canvas}){','export function mountWorldFeedback({host,canvas,onMilitaryReceipt=()=>{}}){')
    src=once(src,'ring.dataset.tone=tone;ring.hidden=false;','ring.dataset.tone=tone;ring.hidden=false;')
    src=once(src,'function clear(){clearTimer();last=null;ring.hidden=label.hidden=true;started=false;}','function clear(){clearTimer();last=null;ring.hidden=label.hidden=true;delete ring.dataset.intent;started=false;}')
    src=once(src,"mark(xy){if(last){clear();}started=true;show('touch',null,xy,0);}","mark(xy,intent=null){if(last){clear();}if(intent)ring.dataset.intent=intent;else delete ring.dataset.intent;started=true;show('touch',null,xy,0);}")
    src=once(src,'sent(id,s,{type,actor=null,xy,at=null,shown=null})','sent(id,s,{type,actor=null,xy,at=null,shown=null,militaryGround=null})')
    src=once(src,"last={id,session,actor,type,xy:[...xy],previousStatus:s.hud?.status??'',build};show('waiting',build?'等待原生建造回覆 · 尚未確認':'等待原生戰場回覆',xy);",
      """last={id,session,actor,type,xy:[...xy],previousStatus:s.hud?.status??'',build,militaryGround:militaryGround?{...militaryGround,id}:null};if(militaryGround)ring.dataset.intent="military_ground";else delete ring.dataset.intent;show('waiting',build?'等待原生建造回覆 · 尚未確認':militaryGround?'等待原生移動回覆':'等待原生戰場回覆',xy);""")
    src=once(src,'else reject(own.xy,\'暫時未有回覆 · 請再點擊\');','else if(own.militaryGround){last=null;show("neutral","未確認移動結果 · 先查看部隊",own.xy,3000);}else reject(own.xy,\'暫時未有回覆 · 請再點擊\');')
    src=once(src,'if(!out)return false;last=null;show(out.tone,out.text,q.xy,2400);return true;',
      'if(!out)return false;last=null;if(q.militaryGround)onMilitaryReceipt(out);show(out.tone,out.text,q.xy,2400);return true;')
    return src

CSS=r"""
/* Only visible after a native military selection and only inside the
   original inspector; no extra UI interception or claimed game order. */
.vc-command-r2.vc-premium-current.vc-military-ground-r16 .vc-inspector h2{
 color:#e6c387!important;letter-spacing:.04em;
}
.vc-command-r2.vc-premium-current .vc-world-feedback-ring[data-intent="military_ground"]{
 width:34px;height:34px;border:1px solid #c2dfac;border-style:solid;
 box-shadow:0 0 0 3px #c2dfac38,inset 0 0 0 1px #0d241aaa;
}
.vc-command-r2.vc-premium-current .vc-world-feedback-ring[data-intent="military_ground"]::before{
 content:"";position:absolute;inset:7px;border:1px solid currentColor;border-radius:50%;color:#d4e9bd;
}
.vc-command-r2.vc-premium-current .vc-world-feedback-ring[data-intent="military_ground"][data-tone="waiting"]{
 border-style:dashed;border-color:#e8ca84;color:#e8ca84;
}
.vc-command-r2.vc-premium-current .vc-world-feedback-ring[data-intent="military_ground"][data-tone="error"]{
 border-color:#efb395;color:#efb395;
}
"""
def overlay(p):
    return {"runtime/compatibility-direct-ground-r16.mjs":GROUND.encode(),
            "runtime/compatibility-direct-ground-r16.css":CSS.encode(),
            "runtime/compatibility-world-feedback-r16.mjs":feedback((p/"runtime/compatibility-world-feedback-r11.mjs").read_text()).encode()}
