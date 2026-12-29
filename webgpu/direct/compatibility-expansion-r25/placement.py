"""R25 direct nearby-villager shortcut in existing minimap instrument.
Additive and renderer-only; R24 field desk remains available."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R25 worker shortcut anchor {a[:100]} x{s.count(a)}')
 return s.replace(a,b,1)

MODULE=r'''/** One explicit trusted quick selection. Never an optimistic selection,
 * simulation patch, camera command, worker order, automatic retry or hidden unit.
 * Reuses the R24 source-current safe native world point, not an actor-ID RPC. */
import {visibleWorkerTarget} from './compatibility-visible-worker-pick-r24.mjs';
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const text=(e,v)=>{if(e.textContent!==v)e.textContent=v;};
const context=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&Array.isArray(s.hud.selected)&&s.hud.selected.length===0&&s.hud.facility===-1&&!s.hud.pending&&s.hud.rally!==true;
// Keep the exact native actor/camera/render guard in one place (R24).
// The additional UI gate prevents shortcuts during a canvas gesture or
// covered target; only the actual current canvas DOM surface is accepted.
export function quickWorkerTarget({shown,live,ev,rect,clear,ready,sameView,lock=null}){
 try{return ready===true&&sameView===true&&context(shown)&&context(live)?visibleWorkerTarget(shown,live,ev,rect,clear,lock):null;}catch{return null;}
}
export function mountQuickWorker({host,mapbox,canvas,getShown,getCurrent,getEvidence,ready,sameView,onPick,onUnavailable=()=>{}}){
 const b=document.createElement('button'),title=document.createElement('b'),state=document.createElement('small');
 b.type='button';b.className='vc-r25-worker-quick';b.setAttribute('data-vc-r25-worker-quick','true');b.hidden=true;b.disabled=true;b.append(title,state);mapbox.append(b);
 text(title,'選村民');text(state,'—');
 const css=document.createElement('style');css.textContent=`
.vc-battle .vc-r25-worker-quick{display:flex;width:100%;min-width:44px;min-height:44px;padding:2px 4px;gap:1px;flex-direction:column;align-items:center;justify-content:center;pointer-events:auto;touch-action:manipulation;border:1px solid #bda66f;border-radius:0;background:linear-gradient(145deg,#5e6348,#283d30 70%,#18261e);box-shadow:inset 0 0 0 1px #171914,inset 0 0 0 2px #a3875144,0 2px 3px #0005;color:#ffeac1;font:750 12px/1.05 system-ui,sans-serif}
.vc-battle .vc-r25-worker-quick small{font:600 9px/1.15 system-ui,sans-serif;color:#ccd6bd}
.vc-battle .vc-r25-worker-quick[disabled]{opacity:.63}
.vc-battle .vc-r25-worker-quick[data-press=true]{background:linear-gradient(145deg,#8d845e,#324a37 75%);border-color:#f3dca1}
.vc-battle .vc-r25-worker-quick[hidden]{display:none!important}
`;host.append(css);
 let press=null,disposed=false;const cancel=()=>{press=null;delete b.dataset.press;};
 const under=xy=>document.elementFromPoint(...xy)===canvas;
 const eligible=()=>!disposed&&!host.hidden&&context(getShown())&&context(getCurrent())&&ready()===true&&sameView()===true;
 function target(lock=null){return eligible()?quickWorkerTarget({shown:getShown(),live:getCurrent(),ev:getEvidence(),rect:canvas.getBoundingClientRect(),clear:under,ready:true,sameView:true,lock}):null;}
 const inside=e=>{const x=document.elementFromPoint(e.clientX,e.clientY);return !!x&&(x===b||b.contains(x));};
 function hide(){cancel();b.hidden=true;b.disabled=true;delete b.dataset.actualActorId;}
 function sync(s,valid){
  if(!valid||!context(s)||!eligible()){hide();return;}
  b.hidden=false;
  const q=target(press?.q??null);b.disabled=!q;
  if(!q){cancel();delete b.dataset.actualActorId;text(state,'暫無目標');b.setAttribute('aria-label','目前未有可安全選取的可見村民');return;}
  b.dataset.actualActorId=String(q.id);
  text(state,q.idle?'待命優先':'目前可見');b.setAttribute('aria-label',q.idle?'選取目前可見的待命村民；不派工':'選取目前可見村民；不派工');
 }
 // Lock displayed target ID on real contact, then revalidate current native
 // target on release. No pointer-generated compatibility click can send again.
 function down(e){if(!e.isTrusted||!e.isPrimary||e.button!==0||b.hidden||b.disabled||!inside(e))return;const q=target();if(!q||String(q.id)!==b.dataset.actualActorId)return;press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press='true';}
 function move(e){if(press&&e.isTrusted&&press.id===e.pointerId&&d(press.xy,[e.clientX,e.clientY])>9)cancel();}
 function other(e){if(e.isTrusted&&press&&e.pointerId!==press.id)cancel();}
 function up(e){const old=press;if(!e.isTrusted||!e.isPrimary||!old||e.pointerId!==old.id)return;const still=inside(e)&&d(old.xy,[e.clientX,e.clientY])<10&&performance.now()-old.stamp<=650;const q=still?target(old.q):null;cancel();if(!still)return;if(!q||q.id!==old.q.id){onUnavailable();return;}onPick(q);}
 function keyboard(e){if(!e.isTrusted||e.detail!==0||e.pointerType||document.activeElement!==b||e.sourceCapabilities?.firesTouchEvents===true||b.hidden||b.disabled)return;const q=target();if(!q||String(q.id)!==b.dataset.actualActorId){onUnavailable();return;}onPick(q);}
 b.addEventListener('pointerdown',down);b.addEventListener('pointermove',move);b.addEventListener('pointerleave',cancel);b.addEventListener('pointercancel',cancel);b.addEventListener('pointerup',up);b.addEventListener('click',keyboard);
 document.addEventListener('pointerdown',other,true);
 return {sync,hide,dispose(){disposed=true;hide();document.removeEventListener('pointerdown',other,true);b.remove();css.remove();}};
}
'''
def transform_console(s):
 s=once(s,'import {mountFieldDesk,updateReserveRail,selectedRoleMuster,roleActivityCaption} from "./compatibility-field-desk-r24.mjs";',
 '''import {mountFieldDesk,updateReserveRail,selectedRoleMuster,roleActivityCaption} from "./compatibility-field-desk-r24.mjs";
import {mountQuickWorker} from "./compatibility-quick-worker-r25.mjs";''')
 s=once(s,' const intelligence=mountSelectionIntelligence(',''' const quickWorker=mountQuickWorker({host,mapbox,canvas,getShown:()=>snapshot,getCurrent:()=>client.snapshot,getEvidence:()=>result,ready:()=>available()&&active.size===0&&!multi,sameView:sameVisibleCamera,onUnavailable(){worldFeedback.reject(null,"村民位置已更新 · 未送出選取");},onPick(q){run(()=>{const state=client.snapshot;if(!available()||active.size!==0||multi||!sameVisibleCamera()||state.session!==q.session||state.sequence!==q.sequence||state.tick!==q.tick||state.hud.selected.length!==0||state.hud.facility!==-1||state.hud.pending||state.hud.rally===true||blockedWorld(q.at)||document.elementFromPoint(...q.xy)!==canvas){worldFeedback.reject(null,"戰場已更新 · 未送出選取");return;}const rid=client.worldTap(q.at);marchReadback.clear();worldFeedback.sent(rid,state,{type:"tap",actor:q.id,xy:q.xy,at:q.at,shown:snapshot});onGesture({type:"r25-quick-worker-pick",request_id:rid,session:q.session,actor_id:q.id,at:q.at,displayed_sequence:q.displayed_sequence,live_sequence:q.sequence,native_world_tap_only:true,idle:q.idle});});}});
 const intelligence=mountSelectionIntelligence(''')
 s=once(s,'construction.sync(s,r,renderReady());productionHandoff.sync(s,r,renderReady());','construction.sync(s,r,renderReady());productionHandoff.sync(s,r,renderReady());quickWorker.sync(s,renderReady());')
 if s.count('field.hide();commandDesk.clear();')!=2:raise ValueError('R25 hide anchors')
 s=s.replace('field.hide();commandDesk.clear();','field.hide();quickWorker.hide();commandDesk.clear();')
 s=once(s,'field.dispose();commandDesk.dispose();','field.dispose();quickWorker.dispose();commandDesk.dispose();')
 return s

def overlay(p):return {'runtime/compatibility-quick-worker-r25.mjs':MODULE.encode()}
