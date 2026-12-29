"""Add native-only regiment detail detachment to the R38 private lane."""
from pathlib import Path
def one(s,old,new):
    if s.count(old)!=1:raise ValueError(f'R38 regiment detachment anchor {old[:100]!r}: {s.count(old)}')
    return s.replace(old,new,1)

def transform_inspector(s):
    s='import {detachTarget,nativeBoxMetrics} from "./compatibility-regiment-detach-r38.mjs";\n'+s
    s=one(s,'ready,resetGesture,closeOther})','ready,resetGesture,closeOther,canvas,getEvidence,onDetach})')
    s=one(s,'overlay.hidden=true;overlay.setAttribute','overlay.hidden=true;overlay.setAttribute')
    # Target validation is an explicit action, not an automatic performance-heavy
    # per-member camera calculation every update. Use the real DOM beneath overlay.
    s=one(s,'const overlay=E("section","vc-intel-overlay"),card=E("article","vc-intel-card");',
      '''const overlay=E("section","vc-intel-overlay"),card=E("article","vc-intel-card");
 const r38Style=E("style");r38Style.textContent=".vc-r38-detach{min-width:44px;min-height:44px;flex:0 0 auto;padding:5px 10px;border:1px solid #c1a36c;border-radius:3px;background:linear-gradient(155deg,#4d543d,#273b2f);color:#ffe8b2;font:700 12px system-ui;touch-action:manipulation}.vc-r38-detach:active{background:#736140}.vc-r38-detach-note{font:600 11px system-ui;color:#c9c4aa;margin:3px 0 8px}.vc-intel-unit:has(.vc-r38-detach){align-items:center;flex-wrap:wrap}";host.append(r38Style);''')
    s=one(s,' function renderDetails(d){',
      ''' function detach(e,id){
  if(!e.isTrusted||!open||typeof onDetach!=="function"||!canvas||typeof getEvidence!=="function")return;
  const d=availableData();if(!d||d.kind!=="actors"||d.units.length<2||!eq(d.identity,selectionKey)){hide();return;}
  const clear=xy=>document.elementsFromPoint(...xy).find(el=>!overlay.contains(el))===canvas;
  const q=detachTarget(getShown(),getCurrent(),getEvidence(),canvas.getBoundingClientRect(),clear,id,nativeBoxMetrics());
  if(!q){set(message,"目前位置太接近其他單位或指令區；移開鏡頭或在戰場手動框選。未有送出指令。");return;}
  hide();onDetach(q);
 }
 function renderDetails(d){''')
    s=one(s,'if(u.cargo)item.append(E("span","vc-intel-cargo","攜帶 "+u.cargo.material+" "+u.cargo.amount));rows.append(item);',
      '''if(u.cargo)item.append(E("span","vc-intel-cargo","攜帶 "+u.cargo.material+" "+u.cargo.amount));
    if(d.units.length>1){const b=E("button","vc-r38-detach","獨立框選");b.type="button";b.dataset.r38DetachActor=String(u.id);b.setAttribute("aria-label","獨立框選 "+(ACTOR_LABEL[u.kind]??u.kind)+" #"+u.id+"，不發出移動或工作指令");b.addEventListener("click",e=>detach(e,u.id));item.append(b);}rows.append(item);''')
    s=one(s,'details.append(E("h3",null,"逐一單位狀態"),rows);','details.append(E("h3",null,"逐一單位狀態"));if(d.units.length>1)details.append(E("p","vc-r38-detach-note","可獨立框選部隊成員（只改選取，不會下令）。位置重疊時請先重新安排或手動框選。"));details.append(rows);')
    s=one(s,'overlay.remove();}};','overlay.remove();r38Style.remove();}};')
    return s

def transform_console(s):
    s=one(s,'import {mountSelectionIntelligence} from "./compatibility-inspector-r7.mjs";','import {mountSelectionIntelligence} from "./compatibility-inspector-r38.mjs";\nimport {detachTarget,classifyDetach,nativeBoxMetrics} from "./compatibility-regiment-detach-r38.mjs";')
    s=one(s,' const intelligence=mountSelectionIntelligence({host,inspect,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture,closeOther(){campaign.hide();economy.close();atlas.hide();}});',
      ''' let r38Detach=null;
 const intelligence=mountSelectionIntelligence({host,inspect,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture,closeOther(){campaign.hide();economy.close();atlas.hide();},canvas,getEvidence:()=>result,onDetach(q){run(()=>{
  if(r38Detach&&performance.now()-r38Detach.stamp<2800){worldFeedback.reject(null,"上一次框選仍未有原生結果");return;}
  r38Detach=null;
  const state=client.snapshot;
  const target=available()&&sameVisibleCamera()&&!active.size&&!multi&&!nativeTouch?detachTarget(snapshot,state,result,canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,q.id,nativeBoxMetrics()):null;
  if(!target||target.session!==q.session||JSON.stringify(target.group_before)!==JSON.stringify(q.group_before)||blockedWorld(target.a)||blockedWorld(target.b)){worldFeedback.reject(null,"戰場已更新 · 未有送出獨立框選");return;}
  resetGesture();clearMarchAndGroup();
  const prospective=previewGroup(snapshot,result,target.a,target.b);
  if(!prospective.ready||prospective.ids.length!==1||prospective.ids[0]!==target.id){worldFeedback.reject(null,"未能核實獨立框選 · 沒有送出指令");return;}
  const rid=client.worldBox(target.a,target.b);
  if(!Number.isSafeInteger(rid)||rid<=0){worldFeedback.reject(null,"未能送出原生框選");return;}
  r38Detach={...target,request_id:rid,stamp:performance.now()};
  worldFeedback.sent(rid,state,{type:"box",xy:target.xy,prospective});
  onGesture({type:"r38-native-regiment-detach",request_id:rid,session:target.session,actor:target.id,group_before:target.group_before,a:target.a,b:target.b,css_diagonal_lower_bound:target.css_diagonal_lower_bound,native_box_only:true});
 });}});''')
    s=one(s,'  if(!s?.active){r32Ribbon.reset();','  if(r38Detach&&(s?.session!==r38Detach.session||!s?.active||performance.now()-r38Detach.stamp>2800))r38Detach=null;\n  if(!s?.active){r32Ribbon.reset();')
    s=one(s,'if(commandDesk.reply(p,client.snapshot))return;','''const r38Result=classifyDetach(p,r38Detach);if(r38Result){r38Detach=null;onGesture(r38Result);worldFeedback.reply(p,client.snapshot);if(!r38Result.selection_confirmed)worldFeedback.reject(null,"原生未確認獨立框選 · 請查看目前部隊");return;}if(commandDesk.reply(p,client.snapshot))return;''')
    s=one(s,'hide(){r31ContextDeck.cancel();','hide(){r38Detach=null;r31ContextDeck.cancel();')
    s=one(s,'dispose(){r31ContextDeck.reset();','dispose(){r38Detach=null;r31ContextDeck.reset();')
    return s

def overlay(src):
    src=Path(src)
    return {'runtime/compatibility-regiment-detach-r38.mjs':(Path(__file__).parent/'compatibility-regiment-detach-r38.mjs').read_bytes(),
            'runtime/compatibility-inspector-r38.mjs':transform_inspector((src/'runtime/compatibility-inspector-r7.mjs').read_text()).encode()}
