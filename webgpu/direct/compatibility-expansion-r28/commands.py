"""R28 direct hostile contact and compact regiment command presentation.
Actual native world tap, exact current visibility, no new game authority.
The direct target receipt never asserts an undisclosed enemy HP, target id,
path, damage or completion. Separate R27 art is not a dependency.
"""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R28 command anchor {s.count(a)} {a[:100]}')
 return s.replace(a,b,1)
CSS=r'''
/* R28: a native regiment roster, not a stack of cropped web cards.
   The group panel's noninteractive seal is decorative; its exact role icon
   remains on the plaques. All factual counts and native commands are retained. */
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"]{
 align-self:end;align-items:stretch;height:auto;min-height:0;
 max-height:min(210px,44dvh);padding:5px 6px;gap:0;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-inspect-text{
 display:grid;grid-template-columns:minmax(0,1fr) max-content;
 grid-auto-rows:max-content;align-content:start;align-self:stretch;
 flex:1 1 auto;min-width:0;min-height:0;max-height:100%;
 gap:4px 5px;overflow-x:hidden;overflow-y:auto;
 overscroll-behavior:contain;scrollbar-width:thin;touch-action:pan-y;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-inspect-text>*{
 grid-column:1/-1;min-width:0;
}
/* The old floated seal occupied a separate line in the inspector's grid. */
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r24-selection-seal{
 display:none!important;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>h2{
 grid-column:1;grid-row:1;align-self:center;
 font:750 11px/1.2 system-ui,-apple-system,"PingFang TC",sans-serif;
 letter-spacing:.02em;color:#e0c797;margin:0;
 white-space:normal;overflow-wrap:anywhere;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>strong{
 grid-column:2;grid-row:1;align-self:center;
 font:850 14px/1.15 system-ui,-apple-system,"PingFang TC",sans-serif;
 margin:0;padding:0;border:0;color:#fff0c3;text-align:end;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-selection-plate{
 gap:4px;margin:0;padding:3px 0;border-block:1px solid #ab91564f;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat{
 min-height:16px;padding:1px 2px;gap:3px;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat small{font-size:10px;line-height:1.15}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r24-stat b{font-size:12px;line-height:1.15}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register:not([hidden]){
 display:grid;grid-template-columns:repeat(auto-fit,minmax(min(68px,100%),1fr));
 grid-auto-rows:minmax(60px,auto);gap:3px!important;
 max-height:none;margin:0;overflow:visible;align-items:stretch;
}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-chip[data-r26-regiment]{
 grid-template-columns:minmax(0,1fr);grid-template-rows:27px auto;
 padding:2px 3px!important;align-content:center;min-height:60px;gap:2px!important;
 border-color:#b69963!important;outline:0;
 background:linear-gradient(165deg,#525541,#303b2d 45%,#202b24 88%)!important;
 box-shadow:inset 0 1px #d0be7830,inset 0 -1px #151e19!important;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-emblem{
 width:28px;height:27px;align-self:center;justify-self:center;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-info{gap:1px}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title{gap:2px;align-items:baseline}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title .vc-r17-role-name{
 font-size:11px;line-height:1.1;letter-spacing:0;overflow-wrap:anywhere;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-title b{
 font-size:12px!important;line-height:1.1;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-modes{
 gap:1px 4px;line-height:1.1!important;
}
.vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-modes>span{font-size:10px}
.vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-r17-group-modes{
 color:#d4ddbf;font-size:10px;line-height:1.22;
 border-top:1px solid #ab91564f;padding-top:4px;
 white-space:normal;overflow:visible;text-overflow:clip;
}
/* On a wide, shallow display allocate room for three 68px vertical plaques in
   one row. Native commands retain the remainder; no world overlays are added. */
@media(orientation:landscape) and (min-width:800px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:clamp(76px,12vw,108px) minmax(0,clamp(232px,28vw,300px)) minmax(0,1fr);
 }
}
@media(orientation:landscape) and (min-width:620px) and (max-width:799px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:clamp(74px,12vw,98px) minmax(0,clamp(208px,32vw,270px)) minmax(0,1fr);
 }
}
@media(orientation:landscape) and (max-width:619px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-bottom:has(>.vc-inspector[data-r24-plate="group"]){
  grid-template-columns:74px minmax(0,min(40vw,214px)) minmax(0,1fr);
 }
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>h2{font-size:10px}
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud .vc-inspector[data-r24-plate="group"] .vc-inspect-text>strong{font-size:12px}
}
@media(orientation:portrait){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"]{
  max-height:min(210px,27dvh);
 }
}
/* In very tight viewports, two-column or single-column fallback remains
   scrollable. Keep the role glyph beside its label for short panels. */
@media(orientation:landscape) and (max-width:719px){
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-register:not([hidden]){
  grid-template-columns:repeat(auto-fit,minmax(min(91px,100%),1fr));grid-auto-rows:minmax(35px,auto);
 }
 .vc-battle.vc-command-r2.vc-premium-current.vc-r26-command-dais.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-squad-chip[data-r26-regiment]{
  grid-template-columns:24px minmax(0,1fr);grid-template-rows:auto;min-height:35px;
 }
 .vc-battle.vc-r28-regiment-hud.vc-native-squad-r15 .vc-inspector[data-r24-plate="group"] .vc-r26-regiment-emblem{width:24px}
}
/* Keep larger regiments scrollable, and native command cards accessible. */
'''
HOSTILE=r'''
import {project} from "./console-contract.mjs";
import {mapCellCurrent,mapCapability} from "./compatibility-native-map-topology-r6.mjs";
import {groupSelection} from "./compatibility-group-touch-r17.mjs";
const integer=Number.isSafeInteger,finite=Number.isFinite;
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const viewKey=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect]);
const military=new Set(["spear","bow","horse","armor","armour","guardian","ram","siege_crew"]);
const nativeBattle=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&integer(s.session)&&integer(s.sequence)&&integer(s.tick);
function combatGroup(s){
 if(!nativeBattle(s)||!mapCapability(s).ready)return null;
 const g=groupSelection(s);
 if(!g?.ids.length||g.ids.length>96||g.rows.some(a=>!mapCellCurrent(s.terrain,a.cell)||!integer(a.team)||(a.kind!=="worker"&&!military.has(a.kind))))return null;
 const teams=new Set(g.rows.map(a=>a.team));
 const combat=g.rows.filter(a=>military.has(a.kind));
 return teams.size===1&&combat.length?{...g,team:g.rows[0].team,combat}:null;
}
const inside=(v,p)=>pt(p)&&pt(v?.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&p[0]>=v.logical_rect[0]&&p[0]<v.logical_rect[0]+v.logical_rect[2]&&p[1]>=v.logical_rect[1]&&p[1]<v.logical_rect[1]+v.logical_rect[3];
const rectOK=r=>r&&finite(r.width)&&finite(r.height)&&r.width>0&&r.height>0;
const cssDistance=(v,r,a,b)=>Math.hypot((a[0]-b[0])*r.width/v.logical_rect[2],(a[1]-b[1])*r.height/v.logical_rect[3]);
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const actorAlive=a=>a.hp==null||finite(a.hp)&&a.hp>0; // Native hostile rows intentionally omit HP.
function visibleActors(s,at,r){
 const ids=new Set();
 const rows=[];
 for(const a of s.actors??[]){
  if(!integer(a.id)||a.id<=0||ids.has(a.id))return null;
  ids.add(a.id);
  if(!actorAlive(a)||!pt(a.world,3)||!mapCellCurrent(s.terrain,a.cell))continue;
  const p=project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
  if(!inside(s.view,p))continue;
  rows.push({a,p,d:distance(p,at),css:cssDistance(s.view,r,p,at)});
 }
 return rows.sort((a,b)=>a.d-b.d||a.a.id-b.a.id);
}
const modelNear=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((x,i)=>Math.abs(x-b[i])<.001);
const actualFrame=(s,e)=>e?.session===s.session&&e.sequence===s.sequence&&e.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&e.missing?.length===0&&Array.isArray(e.actors);
const hostile=(s,a,g)=>integer(a.seat)&&integer(a.team)&&a.team!==g.team&&a.seat!==s.seat;
const directRadius=v=>Math.max(3,Math.min(8,v.logical_rect[3]/v.orthographic_size*.8));
const signature=g=>[g.ids,g.rows.map(a=>[a.id,a.kind,a.seat,a.team])];
const sameGroup=(g,record)=>JSON.stringify(signature(g))===record.group;
function targetAt(s,at,r,g){
 const rows=visibleActors(s,at,r),first=rows?.[0];
 if(!first||!hostile(s,first.a,g)||first.d>directRadius(s.view)||first.css>7||rows[1]&&rows[1].d-first.d<3)return null;
 return first;
}
// Native target acquisition selects nearest real visible living model anchor
// at +0.52m (frontier_team_view.gd). The strict radius preserves the native
// competing structure/worker interactions rather than extending a targeting halo.
export function captureHostileContact(s,e,at,r,stamp,blocked){
 try{
  const g=combatGroup(s);
  if(!g||!actualFrame(s,e)||!inside(s.view,at)||!rectOK(r)||!finite(stamp)||typeof blocked!=="function"||blocked(at))return null;
  const first=targetAt(s,at,r,g);
  if(!first||blocked(first.p))return null;
  const match=e.actors.filter(a=>a.id===first.a.id&&a.kind===first.a.kind&&modelNear(a.position,first.a.world));
  if(match.length!==1)return null;
  return {session:s.session,sequence:s.sequence,tick:s.tick,stamp,view:viewKey(s.view),group:JSON.stringify(signature(g)),
   selected:g.ids,combat_ids:g.combat.map(a=>a.id),before_modes:g.combat.map(a=>[a.id,a.mode]),
   target:{id:first.a.id,seat:first.a.seat,team:first.a.team,kind:first.a.kind},at:[...at],anchor:[...first.p]};
 }catch{return null;}
}
export function resolveHostileContact(intent,now,at,r,stamp,blocked){
 const halt=reason=>({at:null,reason});
 try{
  const g=combatGroup(now);
  if(!intent||!g||now.session!==intent.session||now.sequence<intent.sequence||now.tick<intent.tick||now.tick-intent.tick>8||viewKey(now.view)!==intent.view||!sameGroup(g,intent)||!inside(now.view,at)||!rectOK(r)||!finite(stamp)||stamp<intent.stamp||stamp-intent.stamp>650||typeof blocked!=="function"||blocked(at)||cssDistance(now.view,r,at,intent.at)>7)return halt("changed_context");
  const row=now.actors.filter(a=>a.id===intent.target.id&&a.seat===intent.target.seat&&a.team===intent.target.team&&a.kind===intent.target.kind&&hostile(now,a,g)&&actorAlive(a)&&pt(a.world,3)&&mapCellCurrent(now.terrain,a.cell));
  if(row.length!==1)return halt("hostile_no_longer_current");
  const p=project(now.view,[row[0].world[0],row[0].world[1]+.52,row[0].world[2]]);
  // Same actor, same battle/selection/camera, tiny displacement only.
  // If an alternate actor is aiming closer to the finger, abort rather than
  // translate the player's gesture into a different game action.
  const releaseRows=visibleActors(now,at,r),first=releaseRows?.[0];
  if(!first||first.a.id!==row[0].id||!inside(now.view,p)||blocked(p)||cssDistance(now.view,r,p,intent.anchor)>8||cssDistance(now.view,r,p,at)>8)return halt("hostile_moved_or_occluded");
  const exact=targetAt(now,at,r,g); // native direct hit: keep original coordinate.
  const aim=exact?.a.id===row[0].id?at:p;
  const safe=targetAt(now,aim,r,g);
  if(!safe||safe.a.id!==row[0].id||blocked(aim))return halt("hostile_overlap");
  return {at:[...aim],hostileContact:{...intent,before_modes:g.combat.map(a=>[a.id,a.mode]),to_sequence:now.sequence,to_tick:now.tick,coordinate_corrected:distance(aim,at)>.01,native_world_tap_only:true}};
 }catch{return halt("invalid_contact");}
}
// Native receipt is read-only and never proves exact target or damage.
export function classifyHostileReceipt(p,q,live){
 if(!q||!p||p.request_id!==q.id||p.session!==q.session||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 const status=p.snapshot.hud?.status??null;
 const matching=live?.session===p.session&&live.tick===p.snapshot.tick&&live.sequence===p.snapshot.sequence;
 const g=matching?combatGroup(live):null;
 const retained=!!g&&sameGroup(g,q);
 const attacking=retained?g.combat.filter(a=>a.mode==="attack").map(a=>a.id):[];
 const fresh=attacking.filter(id=>q.before_modes?.some(([i,m])=>i===id&&m!=="attack"));
 const nativeReport=p.accepted&&status==="部隊已出發迎敵。"&&retained;
 const confirmed=!!nativeReport&&fresh.length>0;
 const text=!p.accepted?"迎敵指令未送達":!nativeReport?"原生已回覆 · 未確認迎敵":confirmed?"原生迎敵回覆 · "+attacking.length+"/"+q.combat_ids.length+" 正處攻擊":"原生回覆迎敵 · 未證實新攻擊";
 return {type:"direct-hostile-contact-receipt",tone:!p.accepted?"error":confirmed?"success":"neutral",text,actualAccepted:p.accepted,actorConfirmed:false,attackReported:!!nativeReport,newAttackObserved:confirmed,request_id:p.request_id,session:p.session,native_status:status,selected_retained:retained,attack_mode_ids:attacking,new_attack_ids:fresh,intended_hostile_id:q.target?.id??null,exactTargetConfirmed:false,damageConfirmed:false};
}
'''
def transform_html(s):
 return once(s,'<link rel="stylesheet" href="runtime/compatibility-command-dais-r26.css">','<link rel="stylesheet" href="runtime/compatibility-command-dais-r26.css">\n<link rel="stylesheet" href="runtime/compatibility-regiment-hud-r28.css">')
def transform_console(s):
 s=once(s,'import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r22.mjs";','import {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r28.mjs";\nimport {captureHostileContact,resolveHostileContact} from "./compatibility-hostile-contact-r28.mjs";')
 s=once(s,'host.classList.add("vc-r26-command-dais");','host.classList.add("vc-r26-command-dais","vc-r28-regiment-hud");')
 s=once(s,'onMilitaryReceipt:v=>onGesture({type:"military-ground-receipt",...v}),','onMilitaryReceipt:v=>onGesture({type:"military-ground-receipt",...v}),onHostileReceipt:v=>onGesture(v),')
 s=once(s,'const groundIntent=active.size===0&&!actorIntent&&e.pointerType==="touch"','const hostileIntent=active.size===0&&!actorIntent&&e.pointerType==="touch"&&sameVisibleCamera()&&!blockedWorld(p)?captureHostileContact(snapshot,result,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):null;const groundIntent=active.size===0&&!actorIntent&&!hostileIntent&&e.pointerType==="touch"')
 s=once(s,'kind:e.pointerType,actorIntent,groundIntent','kind:e.pointerType,actorIntent,groundIntent,hostileIntent')
 s=once(s,'groundIntent?"military_ground":null);','hostileIntent?"military_hostile":groundIntent?"military_ground":null);')
 s=once(s,'else if(placement?.scope(client.snapshot)){worldFeedback.cancel();placement.tap(p);}else{const target=q.groundIntent?','else if(!q.hostileIntent&&placement?.scope(client.snapshot)){worldFeedback.cancel();placement.tap(p);}else{const target=q.hostileIntent?resolveHostileContact(q.hostileIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld):q.groundIntent?')
 s=once(s,'marchReadback.sent(rid,state,target.at,!!q.actorIntent);','if(q.hostileIntent)marchReadback.clear();else marchReadback.sent(rid,state,target.at,!!q.actorIntent);')
 s=once(s,'militaryGround:target.militaryGround??null,keep:!q.actorIntent&&!target.militaryGround?','militaryGround:target.militaryGround??null,hostileContact:target.hostileContact??null,keep:!q.actorIntent&&!target.militaryGround&&!target.hostileContact?')
 s=once(s,'...(target.militaryGround?{original_at:p,military_ground_intent:target.militaryGround}:{})','...(target.militaryGround?{original_at:p,military_ground_intent:target.militaryGround}:{}),...(target.hostileContact?{original_at:p,hostile_contact_r28:{intended_hostile:target.hostileContact.target.id,from_sequence:target.hostileContact.sequence,to_sequence:target.hostileContact.to_sequence,coordinate_corrected:target.hostileContact.coordinate_corrected,native_world_tap_only:true}}:{})')
 s=once(s,'worldFeedback.reject(xy,q.groundIntent?"目的地附近目標已變動 · 點可見空地重試"','worldFeedback.reject(xy,q.hostileIntent?"敵軍位置已更新 · 未有發出指令":q.groundIntent?"目的地附近目標已變動 · 點可見空地重試"')
 s=once(s,'(military?"點地移動":"情境指令"):military?"部隊 · 點地移動"','(military?"點地／點敵":"情境指令"):military?"部隊 · 點地／點敵"')
 return s

def feedback(s):
 s=once(s,'import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";','import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";\nimport {classifyHostileReceipt} from "./compatibility-hostile-contact-r28.mjs";')
 s=once(s,'if(q.type==="box")return classifyGroupBox(p,q);','if(q.type==="box")return classifyGroupBox(p,q);\n if(q.hostileContact)return classifyHostileReceipt(p,q.hostileContact,live);')
 s=once(s,'onMilitaryReceipt=()=>{},onGroupReceipt','onMilitaryReceipt=()=>{},onHostileReceipt=()=>{},onGroupReceipt')
 s=once(s,'.vc-world-feedback-ring[data-tone=touch]{','.vc-world-feedback-ring[data-intent=military_hostile][data-tone=touch],.vc-world-feedback-ring[data-intent=military_hostile][data-tone=waiting]{border-color:#ed9f83;box-shadow:0 0 0 3px #bc5d4150}.vc-world-feedback-ring[data-intent=military_hostile][data-tone=touch]{')
 # Keep the original generic touch rule (styled dashed). Original anchor
 # replaced with specific rule; restore generic rule after it.
 s=once(s,'.vc-world-feedback-ring[data-intent=military_hostile][data-tone=touch]{opacity:.8;border-style:dashed}','.vc-world-feedback-ring[data-tone=touch]{opacity:.8;border-style:dashed}')
 s=once(s,'militaryGround=null,prospective=null,keep=null})','militaryGround=null,hostileContact=null,prospective=null,keep=null})')
 s=once(s,'militaryGround:militaryGround?{...militaryGround,id}:null,prospective,','militaryGround:militaryGround?{...militaryGround,id}:null,hostileContact:hostileContact?{...hostileContact,id}:null,prospective,')
 s=once(s,'if(militaryGround)ring.dataset.intent="military_ground";','if(hostileContact)ring.dataset.intent="military_hostile";else if(militaryGround)ring.dataset.intent="military_ground";')
 s=once(s,"keep?'等待原生主城回覆':militaryGround?","keep?'等待原生主城回覆':hostileContact?'等待原生迎敵回覆':militaryGround?")
 s=once(s,'else if(own.militaryGround){last=null;', 'else if(own.hostileContact){last=null;show("neutral","未確認迎敵結果 · 先查看部隊",own.xy,3000);}else if(own.militaryGround){last=null;')
 s=once(s,'else if(q.militaryGround)onMilitaryReceipt(out);','else if(q.hostileContact)onHostileReceipt(out);else if(q.militaryGround)onMilitaryReceipt(out);')
 return s

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-regiment-hud-r28.css':CSS.encode(),'runtime/compatibility-hostile-contact-r28.mjs':HOSTILE.encode(),'runtime/compatibility-world-feedback-r28.mjs':feedback((d/'compatibility-world-feedback-r22.mjs').read_text()).encode()}
