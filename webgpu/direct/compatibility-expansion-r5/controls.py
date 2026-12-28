"""R5: confirmed native world-touch receipts and recoverable gesture rejection.

This is only a presentation layer. No game command, economic state, fog or
native input coordinates are changed by the receipt monitor.
"""
MODULE='runtime/compatibility-world-feedback-r5.mjs'
JS=r'''/** A short-lived visual acknowledgement of a trusted world tap/box only.
 * All green actor results are from the exact native session/request receipt.
 * No optimistic selection, attack, resource spend, retry or hidden state. */
const finite=n=>Number.isFinite(n),point=p=>Array.isArray(p)&&p.length===2&&p.every(finite);
const safe=n=>Number.isSafeInteger(n)&&n>0;
export function classifyWorldReply(p,q){
 if(!p||!q||p.session!==q.session||p.request_id!==q.id||p.snapshot?.session!==q.session||!Array.isArray(p.snapshot?.hud?.selected)||typeof p.accepted!=='boolean')return null;
 if(!p.accepted)return {tone:'error',text:'指令未送達 · 請再點擊',actualAccepted:false,actorConfirmed:false};
 const selected=p.snapshot.hud.selected.filter(safe);
 if(q.actor!==null){
  if(selected.includes(q.actor))return {tone:'success',text:'已選取單位',actualAccepted:true,actorConfirmed:true};
  return {tone:'error',text:'未確認選取該單位 · 請再點擊',actualAccepted:true,actorConfirmed:false};
 }
 if(q.type==='box')return {tone:selected.length?'success':'neutral',text:selected.length?'已選取 '+selected.length+' 個單位':'未有選取單位',actualAccepted:true,actorConfirmed:false};
 // Native routed_input confirms transmission, never a completed order/payment.
 const changed=typeof p.snapshot.hud.status==='string'&&p.snapshot.hud.status.trim()&&p.snapshot.hud.status!==q.previousStatus;
 return {tone:'neutral',text:changed?p.snapshot.hud.status.slice(0,120):'已送達原生戰場指令',actualAccepted:true,actorConfirmed:false};
}
export function pointInside(canvas,e){const r=canvas.getBoundingClientRect();return r.width>0&&r.height>0&&finite(e.clientX)&&finite(e.clientY)&&e.clientX>=r.left&&e.clientX<r.right&&e.clientY>=r.top&&e.clientY<r.bottom;}
export function mountWorldFeedback({host,canvas}){
 const make=(tag,cl)=>{const el=document.createElement(tag);el.className=cl;return el;};
 const ring=make('div','vc-world-feedback-ring'),label=make('div','vc-world-feedback-label'),glyph=make('b','vc-world-feedback-symbol'),body=make('span','vc-world-feedback-copy');
 ring.setAttribute('aria-hidden','true');label.setAttribute('role','status');label.setAttribute('aria-live','polite');label.append(glyph,body);host.append(ring,label);
 ring.hidden=label.hidden=true;const style=document.createElement('style');style.textContent=`
.vc-world-feedback-ring{position:absolute;z-index:3;width:32px;height:32px;border:2px solid #e3cf85;border-radius:50%;box-shadow:0 0 0 3px #ead69a44,inset 0 0 0 1px #081410aa;transform:translate(-50%,-50%);pointer-events:none}
.vc-world-feedback-ring[data-tone=touch]{opacity:.8;border-style:dashed}.vc-world-feedback-ring[data-tone=waiting]{border-style:dashed;color:#e3cf85;animation:vc-receipt-r5 .85s ease-in-out infinite alternate}
.vc-world-feedback-ring[data-tone=success]{border-color:#cce3a3;box-shadow:0 0 0 4px #bad39444,0 0 14px #e4ff8d44}.vc-world-feedback-ring[data-tone=error]{border-color:#efb395;box-shadow:0 0 0 3px #eaa48428}.vc-world-feedback-ring[data-tone=neutral]{border-color:#f7dfa9}
.vc-world-feedback-label{position:absolute;z-index:6;left:50%;top:max(86px,calc(env(safe-area-inset-top) + 83px));transform:translateX(-50%);max-width:min(86%,430px);display:flex;gap:6px;align-items:center;pointer-events:none;padding:5px 10px;color:#f4e5bf;background:#14231bed;border:1px solid #a69458;border-radius:4px;box-shadow:0 2px 6px #0007;font:650 12px/1.3 system-ui,sans-serif;text-align:center}
.vc-world-feedback-label[data-tone=success]{color:#e6f3c3;border-color:#9cbf7b}.vc-world-feedback-label[data-tone=error]{background:#34211ce8;border-color:#d8a182;color:#ffe1c3}.vc-world-feedback-label[data-tone=waiting]{color:#f2d899}.vc-world-feedback-symbol{font-size:14px;line-height:1}.vc-world-feedback-label[hidden],.vc-world-feedback-ring[hidden]{display:none!important}
@media(orientation:portrait){.vc-world-feedback-label{top:max(117px,calc(env(safe-area-inset-top) + 114px))}}@media(prefers-reduced-motion:reduce){.vc-world-feedback-ring{animation:none!important}}
@keyframes vc-receipt-r5{from{opacity:1}to{opacity:.55}}
`;host.append(style);let last=null,session=null,timeout=null,started=false;
 const clearTimer=()=>{if(timeout!==null)clearTimeout(timeout);timeout=null;};
 function clear(){clearTimer();last=null;ring.hidden=label.hidden=true;started=false;}
 function show(tone,text,xy,ttl=0){clearTimer();if(point(xy)){const r=host.getBoundingClientRect(),c=canvas.getBoundingClientRect();ring.style.left=Math.max(c.left-r.left+16,Math.min(c.right-r.left-16,xy[0]-r.left))+'px';ring.style.top=Math.max(c.top-r.top+16,Math.min(c.bottom-r.top-16,xy[1]-r.top))+'px';ring.dataset.tone=tone;ring.hidden=false;}else ring.hidden=true;
  if(text){label.dataset.tone=tone;glyph.textContent={waiting:'⌛',success:'✓',error:'!',neutral:'◇'}[tone]??'◇';body.textContent=text;label.hidden=false;}else label.hidden=true;
  if(ttl>0)timeout=setTimeout(clear,ttl);
 }
 function reject(xy,text){last=null;started=false;show('error',text,xy,2200);}
 return {sync(s,ready){if(!ready||s?.session!==session||s.hud?.lifecycle_state!=='battle'){clear();session=s?.session??null;}},
  mark(xy){if(last){clear();}started=true;show('touch',null,xy,0);},cancel(){if(started)clear();},reject,
  sent(id,s,{type,actor=null,xy}){if(!safe(id)||!safe(s?.session)||!point(xy))return;started=false;session=s.session;last={id,session,actor,type,xy:[...xy],previousStatus:s.hud?.status??''};show('waiting','等待原生戰場回覆',xy);const own=last;timeout=setTimeout(()=>{if(last!==own)return;reject(own.xy,'暫時未有回覆 · 請再點擊');},2800);},
  reply(p){const q=last,out=classifyWorldReply(p,q);if(!out)return false;last=null;show(out.tone,out.text,q.xy,2400);return true;},
  clear,dispose(){clear();ring.remove();label.remove();style.remove();}
 };
}
'''

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R5 controls anchor '+a[:95])
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {captureActorIntent,resolveActorIntent} from "./compatibility-touch-intent.mjs";', 'import {captureActorIntent,resolveActorIntent} from "./compatibility-touch-intent.mjs";\nimport {mountWorldFeedback,pointInside} from "./compatibility-world-feedback-r5.mjs";')
 s=once(s,'let actualDeckToggle=null,squadKey="";','const worldFeedback=mountWorldFeedback({host,canvas});\n let actualDeckToggle=null,squadKey="";')
 s=once(s,'function resetGesture(){active.clear();','function resetGesture(){worldFeedback.cancel();active.clear();')
 s=once(s,'if(!e.isTrusted||!available())return;if(active.size===0)gestureSession=', 'if(!e.isTrusted||!available()||!pointInside(canvas,e))return;if(active.size===0)gestureSession=')
 s=once(s,'active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent});if(active.size>=2){placement?.clear();','active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent});if(active.size===1&&!multi&&!client.snapshot.hud.pending&&!blockedWorld(p))worldFeedback.mark([e.clientX,e.clientY]);if(active.size>=2){worldFeedback.cancel();placement?.clear();')
 s=once(s,'if(active.size===1&&!multi){if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9&&!client.snapshot.hud.pending)drawBox(q.css,[e.clientX,e.clientY]);return;}','if(active.size===1&&!multi){if(Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9&&!client.snapshot.hud.pending){worldFeedback.cancel();drawBox(q.css,[e.clientX,e.clientY]);}return;}')
 old='''listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted||!q)return;const valid=sameGesture(),p=valid?point(e):null;active.delete(e.pointerId);box.hidden=true;
  if(valid&&!multi&&sameVisibleCamera()){const dragged=Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9;if(blockedWorld(p)||blockedWorld(q.a)){fail("此處為原生指令保留區；請使用指令卡。");}else if(dragged){if(!client.snapshot.hud.pending){const rid=client.worldBox(q.a,p);onGesture({type:"box",request_id:rid,a:q.a,b:p});}}else if(placement?.scope(client.snapshot)){if(e.isTrusted)placement.tap(p);else placement.clear();}else{const target=resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld);if(target.at){const rid=client.worldTap(target.at);onGesture({type:"tap",request_id:rid,at:target.at,...(q.actorIntent?{original_at:p,touch_actor_intent:{actor_id:target.actorId,coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence}}:{})});}else{msg.textContent="單位已移動或被遮擋，請再次點選。";}}}
  pinch=null;if(!active.size)resetGesture();}));'''
 new='''listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted||!q)return;const inside=pointInside(canvas,e),valid=sameGesture(),p=inside&&valid?point(e):null,xy=[e.clientX,e.clientY];active.delete(e.pointerId);box.hidden=true;
  if(!multi){if(!valid||!sameVisibleCamera()){worldFeedback.reject(null,"戰場畫面已更新 · 請再點擊");}else if(!inside){worldFeedback.reject(null,"手指已移出戰場 · 沒有發出指令");}else{const dragged=Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])>=9;if(blockedWorld(p)||blockedWorld(q.a)){worldFeedback.reject(xy,"此處為原生指令保留區 · 請使用指令卡");}else if(dragged){if(!client.snapshot.hud.pending){const state=client.snapshot,rid=client.worldBox(q.a,p);worldFeedback.sent(rid,state,{type:"box",xy});onGesture({type:"box",request_id:rid,session:state.session,a:q.a,b:p});}else worldFeedback.reject(xy,"建造模式中 · 請點擊目標地點");}else if(placement?.scope(client.snapshot)){worldFeedback.cancel();placement.tap(p);}else{const target=resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld);if(target.at){const state=client.snapshot,rid=client.worldTap(target.at);worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy});onGesture({type:"tap",request_id:rid,session:state.session,at:target.at,...(q.actorIntent?{original_at:p,touch_actor_intent:{actor_id:target.actorId,coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence}}:{})});}else{worldFeedback.reject(xy,"單位已移動或被遮擋 · 請再次點選");}}}}
  pinch=null;if(!active.size)resetGesture();}));'''
 s=once(s,old,new)
 s=once(s,'if(closed)return;snapshot=s;result=r;','if(closed)return;snapshot=s;result=r;worldFeedback.sync(s,renderReady());')
 s=once(s,'reply(p){if(placement?.reply(p))return;if(p?.accepted===false)msg.textContent="未能送達："+p.reason;}','reply(p){if(placement?.reply(p))return;if(worldFeedback.reply(p))return;if(p?.accepted===false)msg.textContent="未能送達："+p.reason;}')
 s=once(s,'hide(){atlas.hide();economy.close();','hide(){worldFeedback.clear();atlas.hide();economy.close();')
 s=once(s,'dispose(){atlas.dispose();economy.dispose();','dispose(){worldFeedback.dispose();atlas.dispose();economy.dispose();')
 return s

def overlay(package):return {MODULE:JS.encode()}
