"""R24 explicit native visible worker selection from field roster; additive source only."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R24 select anchor {a[:80]} x{s.count(a)}')
 return s.replace(a,b,1)

MODULE=r'''/** Explicit visible-worker selection, not a synthetic unit command. The
 * field roster points one trusted worldTap at a unique current native actor.
 * No path order, auto selection, hidden actor, unearned payment or retry. */
import {project} from './console-contract.mjs';
import {mapCapability,mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b,e=0)=>pt(a,b?.length)&&a.every((x,i)=>Math.abs(x-b[i])<=e);
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const on=(p,r,m=0)=>pt(p)&&pt(r,4)&&p[0]>=r[0]+m&&p[1]>=r[1]+m&&p[0]<r[0]+r[2]-m&&p[1]<r[1]+r[3]-m;
const sig=s=>JSON.stringify([s.session,s.seat,s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect,s.hud.selected,s.hud.facility,s.hud.pending,s.hud.rally]);
const allowed=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&Array.isArray(s.hud.selected)&&s.hud.selected.length===0&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.actors)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.world_input_exclusions);
const visible=(s,a)=>Number.isSafeInteger(a?.id)&&pt(a.world,3)&&pt(a.cell)&&mapCellCurrent(s.terrain,a.cell)&&(a.hp===undefined||a.hp>0);
const own=(s,a)=>visible(s,a)&&a.kind==='worker'&&a.seat===s.seat&&Number.isFinite(a.hp)&&a.hp>0;
const at=(s,a)=>project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
const blocked=(s,p)=>[...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(r=>on(p,r));
function single(s,a,p){return on(p,s.view.logical_rect,5)&&!blocked(s,p)&&s.actors.every(b=>b.id===a.id||!visible(s,b)||d(at(s,b),p)>5);}
function delivered(s,e,a){const rows=e.actors.filter(q=>q.id===a.id);return rows.length===1&&rows[0].kind===a.kind&&rows[0].team===a.team&&eq(rows[0].position,a.world,.0001);}
const css=(v,r,p)=>[r.left+(p[0]-v.logical_rect[0])*r.width/v.logical_rect[2],r.top+(p[1]-v.logical_rect[1])*r.height/v.logical_rect[3]];
const rectOk=r=>r&&[r.left,r.top,r.width,r.height].every(Number.isFinite)&&r.width>0&&r.height>0;
export function visibleWorkerTarget(shown,live,ev,rect,clear,lock=null){
 try{
  if(!allowed(shown)||!allowed(live)||!rectOk(rect)||typeof clear!=='function'||sig(shown)!==sig(live)||live.sequence<shown.sequence||live.tick<shown.tick||live.tick-shown.tick>8||ev?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||ev.session!==shown.session||ev.sequence!==shown.sequence||ev.missing?.length!==0||!Array.isArray(ev.actors))return null;
  if(new Set(shown.actors.map(a=>a.id)).size!==shown.actors.length||new Set(live.actors.map(a=>a.id)).size!==live.actors.length)return null;
  if(lock&&(lock.context!==sig(live)||live.sequence<lock.sequence||live.tick<lock.tick||live.tick-lock.tick>8))return null;
  const center=[rect.left+rect.width/2,rect.top+rect.height/2],rows=[];
  for(const a of shown.actors){
   if(!own(shown,a)||!delivered(shown,ev,a)||lock&&a.id!==lock.id)continue;
   const b=live.actors.find(x=>x.id===a.id&&x.kind===a.kind&&x.team===a.team&&own(live,x));if(!b)continue;
   const p=at(live,b),old=at(shown,a),xy=css(live.view,rect,p),before=css(shown.view,rect,old);
   if(!single(shown,a,old)||!single(live,b,p)||d(xy,before)>35||!clear(xy)||lock&&d(xy,lock.xy)>50)continue;
   const idle=b.mode==='idle';
   rows.push({id:b.id,kind:b.kind,session:live.session,sequence:live.sequence,tick:live.tick,xy,at:p,idle,context:sig(live),score:d(xy,center),displayed_sequence:shown.sequence});
  }
  // Explicit action prioritizes current idle worker, then closest current
  // visible worker to camera center. No invisible/idle search across fog.
  rows.sort((a,b)=>Number(b.idle)-Number(a.idle)||a.score-b.score||a.id-b.id);return rows[0]??null;
 }catch{return null;}
}
export function mountVisibleWorkerPick({shade,sheet,host,canvas,getShown,getCurrent,getEvidence,ready,sameView,dismiss,onPick}){
 const b=document.createElement('button');b.type='button';b.className='vc-r24-worker-pick';b.setAttribute('data-vc-r24-worker-pick','true');b.hidden=true;sheet.append(b);
 const st=document.createElement('style');st.textContent='.vc-r24-worker-pick{min-height:44px;border:1px solid #c6a767;background:linear-gradient(145deg,#665633,#24382c);color:#fff0c4;font-weight:750;font-size:12px;touch-action:manipulation}.vc-r24-worker-pick:disabled{opacity:.48}.vc-r24-worker-pick[hidden]{display:none!important}.vc-r24-worker-pick[data-press=true]{background:#7e6439}';host.append(st);
 let press=null,closed=false;const cancel=()=>{press=null;delete b.dataset.press;};
 const under=xy=>{const el=document.elementsFromPoint(...xy).find(e=>!shade.contains(e));return el===canvas;};
 function target(lock=null){return !closed&&!shade.hidden&&ready()&&sameView()?visibleWorkerTarget(getShown(),getCurrent(),getEvidence(),canvas.getBoundingClientRect(),under,lock):null;}
 function sync(){if(closed||shade.hidden){b.hidden=true;cancel();return;}b.hidden=false;const q=target(press?.q??null);b.disabled=!q;if(!q){cancel();delete b.dataset.actualActorId;b.textContent='目前未有可安全選取的可見村民';return;}b.dataset.actualActorId=String(q.id);b.textContent=(q.idle?'選取待命村民':'選取可見村民')+' · #'+q.id;b.setAttribute('aria-label',b.textContent+'；不發出工作指令');}
 const inside=e=>{const x=document.elementFromPoint(e.clientX,e.clientY);return x===b||!!x&&b.contains(x);};
 b.addEventListener('pointerdown',e=>{if(!e.isTrusted||!e.isPrimary||b.disabled||!inside(e))return;const q=target();if(!q||String(q.id)!==b.dataset.actualActorId)return;press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press='true';});
 b.addEventListener('pointermove',e=>{if(press&&press.id===e.pointerId&&d(press.xy,[e.clientX,e.clientY])>9)cancel();});
 b.addEventListener('pointerleave',cancel);b.addEventListener('pointercancel',cancel);
 b.addEventListener('pointerup',e=>{const old=press;if(!e.isTrusted||!e.isPrimary||!old||e.pointerId!==old.id)return;const q=target(old.q),valid=inside(e)&&d(old.xy,[e.clientX,e.clientY])<10&&performance.now()-old.stamp<=650;cancel();if(!valid||!q||q.id!==old.q.id)return;dismiss();onPick(q);});
 // Only focused keyboard activation; touch and pointer-up already handled.
 b.addEventListener('click',e=>{if(!e.isTrusted||e.detail!==0||e.pointerType||document.activeElement!==b||e.sourceCapabilities?.firesTouchEvents===true)return;const q=target();if(!q||String(q.id)!==b.dataset.actualActorId)return;dismiss();onPick(q);});
 return {sync,hide(){cancel();b.hidden=true;},dispose(){closed=true;cancel();b.remove();st.remove();}};
}
'''

def transform_field(s):
 s=once(s,'import {mapCapability,mapCellCurrent,nativeCellPan,nearestCurrentRow}', 'import {mountVisibleWorkerPick} from "./compatibility-visible-worker-pick-r24.mjs";\nimport {mapCapability,mapCellCurrent,nativeCellPan,nearestCurrentRow}')
 s=once(s,'getShown,getCurrent,ready,sameView,resetGesture,closeOther,onLocate})','getShown,getCurrent,getEvidence,canvas,ready,sameView,resetGesture,closeOther,onLocate,onPick})')
 s=once(s,'function dismiss(returnFocus=false){shade.hidden=true;','function dismiss(returnFocus=false){workerPick.hide();shade.hidden=true;')
 s=once(s,' const resize=new ResizeObserver(updateHeight);',' const workerPick=mountVisibleWorkerPick({shade,sheet,host,canvas,getShown,getCurrent,getEvidence,ready,sameView,dismiss,onPick});\n const resize=new ResizeObserver(updateHeight);')
 s=once(s,'  if(shade.hidden)return;\n  [q.workers','  if(shade.hidden)return;\n  workerPick.sync();\n  [q.workers')
 s=once(s,'dispose(){dismiss();resize.disconnect();','dispose(){dismiss();workerPick.dispose();resize.disconnect();')
 return s

def transform_console(s):
 s=once(s,'from "./compatibility-field-desk-r19.mjs";','from "./compatibility-field-desk-r24.mjs";')
 s=once(s,'const field=mountFieldDesk({host,top,before:top.querySelector(".vc-top-spacer"),getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,','const field=mountFieldDesk({host,top,before:top.querySelector(".vc-top-spacer"),canvas,getEvidence:()=>result,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,')
 s=once(s,'actor_id:q.id,kind:q.kind,pan:q.pan});}});','actor_id:q.id,kind:q.kind,pan:q.pan});},onPick(q){run(()=>{const state=client.snapshot;if(!available()||!sameVisibleCamera()||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||state.hud.selected.length!==0||state.hud.facility!==-1||state.hud.pending||blockedWorld(q.at)||document.elementFromPoint(...q.xy)!==canvas)return;const rid=client.worldTap(q.at);marchReadback.clear();worldFeedback.sent(rid,state,{type:"tap",actor:q.id,xy:q.xy,at:q.at,shown:snapshot});onGesture({type:"r24-visible-worker-pick",request_id:rid,session:q.session,actor_id:q.id,at:q.at,displayed_sequence:q.displayed_sequence,live_sequence:q.sequence,native_world_tap_only:true,idle:q.idle});});}});')
 return s

def overlay(p):return {'runtime/compatibility-visible-worker-pick-r24.mjs':MODULE.encode(),'runtime/compatibility-field-desk-r24.mjs':transform_field((Path(p)/'runtime/compatibility-field-desk-r19.mjs').read_text()).encode()}
