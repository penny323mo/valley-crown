"""R28 touch site-size instrument and durable native deck press.
Presentation only: no new tap, preview RPC, legal decision or payment.
"""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R28 placement anchor '+repr(a[:100])+' count='+str(s.count(a)))
 return s.replace(a,b,1)
MODULE=r'''import {ground,project} from './console-contract.mjs';
import {cellIndex,cellPolygon,physicalCenter,uniqueCell} from './actual-topology.mjs';
import {pendingSurvey} from './compatibility-market-survey-r21.mjs';
import {candidateFootprint,visiblePlacementOverlap} from './current-market-placement-advice-r21.mjs';
const NS='http://www.w3.org/2000/svg',eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const finite=Number.isFinite,point=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const names={housing:'民居',barracks:'兵營',market:'市集'};
const current=(s,c)=>{const t=s.terrain,i=cellIndex(t,...c);return i>=0&&t.current?.[i]&&t.explored?.[i]&&[1,2,3].includes(t.known?.[i]);};
const inside=(r,p)=>point(r,4)&&r[2]>0&&r[3]>0&&point(p)&&p[0]>=r[0]&&p[0]<r[0]+r[2]&&p[1]>=r[1]&&p[1]<r[1]+r[3];
export function touchSiteOutline(shown,live,e,at,blocked){
 try {
  const a=pendingSurvey(shown),b=pendingSurvey(live);
  if(!a||!b||a.session!==b.session||a.worker!==b.worker||a.kind!==b.kind||a.mapCount!==b.mapCount||!eq(a.view,b.view)||live.tick<shown.tick||live.tick-shown.tick>8||live.sequence<shown.sequence||e?.session!==shown.session||e.sequence!==shown.sequence||e.actual_backend!=='webgl2'||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.missing?.length!==0||typeof blocked!=='function'||!inside(shown.view.logical_rect,at)||blocked(at))return null;
  const pos=ground(shown.view,at);if(!point(pos,3))return null;
  const c=uniqueCell(shown.terrain,pos[0],pos[2]);if(!c||!current(shown,c)||!current(live,c))return null;
  const f=candidateFootprint(shown.terrain,c,a.kind);if(!f.length)return null;
  // No outline crossing current fog. Explain why without revealing hidden geometry.
  if(!f.every(q=>current(shown,q)&&current(live,q)))return {kind:a.kind,footprint:[],known:false,caption:names[a.kind]+' · 地基未全部可見 · 尚未核准',view:a.view,session:a.session};
  const o=visiblePlacementOverlap(live,f),labels={water:'水面',resource:'資源',building:'建築',reserved:'道路',actor:'單位'};
  const overlaps=Object.keys(labels).filter(k=>o?.[k]>0).map(k=>labels[k]);
  const needsProbe=a.kind==='barracks'&&a.mapCount===4;
  const caption=names[a.kind]+' · '+f.length+' 格地基 · '+(overlaps.length?'可見重疊：'+overlaps.join('、'):'尺寸示意，未經原生核准')+' · '+(needsProbe?'放手核實':'放手交原生判定');
  const polygons=f.map(q=>cellPolygon(shown.terrain,...q).map(([x,z])=>project(shown.view,[x,.025,z])));
  if(!polygons.every(poly=>poly.every(p=>inside(shown.view.logical_rect,p)&&!blocked(p))))return null;
  const p=physicalCenter(shown.terrain,...c),center=project(shown.view,[p[0],.025,p[1]]);
  if(!inside(shown.view.logical_rect,center))return null;
  return {session:a.session,kind:a.kind,cell:c,footprint:f,known:true,caption,polygons,center,view:a.view,authoritative:false};
 }catch{return null;}
}
export function mountTouchSiteOutline({host,canvas,blockedWorld,getShown,getLive,getEvidence}){
 const svg=document.createElementNS(NS,'svg'),label=document.createElement('div'),style=document.createElement('style');
 svg.classList.add('vc-r28-site-outline');svg.setAttribute('aria-hidden','true');label.className='vc-r28-site-caption';label.setAttribute('role','status');
 style.textContent=`
.vc-r28-site-outline{position:absolute;width:100%;height:100%;inset:0;pointer-events:none!important;z-index:2}
.vc-r28-site-caption{position:absolute;left:50%;top:clamp(82px,23%,128px);transform:translateX(-50%);z-index:5;padding:5px 12px;max-width:min(77%,420px);background:#18261eee;color:#ffe9b2;font:650 12px/1.35 system-ui,sans-serif;box-shadow:0 2px 6px #0008;border:1px solid #d5ba77;pointer-events:none!important;text-align:center}
.vc-r28-site-caption[hidden],.vc-r28-site-outline[hidden]{display:none!important}
`;
 host.append(style,svg,label);let signature='',lastAt=null,lastView=null,lastSession=null;
 function hide(){lastAt=null;lastView=null;lastSession=null;signature='';svg.hidden=true;svg.style.display='none';svg.replaceChildren();delete svg.dataset.advisoryOnly;delete svg.dataset.cell;label.hidden=true;label.textContent='';}
 function paint(at){const shown=getShown(),live=getLive(),row=touchSiteOutline(shown,live,getEvidence(),at,blockedWorld);
  if(!row){hide();return;}
  const k=JSON.stringify([row.session,row.view,row.cell,row.caption]);
  lastAt=[...at];lastView=row.view;lastSession=row.session;
  if(k===signature)return;signature=k;
  label.textContent=row.caption;label.hidden=false;svg.replaceChildren();svg.hidden=!row.known;svg.style.display=row.known?'':'none';
  delete svg.dataset.advisoryOnly;delete svg.dataset.cell;
  if(!row.known)return;
  svg.setAttribute('viewBox',row.view.logical_rect.join(' '));svg.dataset.advisoryOnly='true';svg.dataset.cell=row.cell.join(',');
  for(const points of row.polygons){const el=document.createElementNS(NS,'polygon');el.setAttribute('points',points.map(q=>q.join(',')).join(' '));el.setAttribute('fill','#d8ad4938');el.setAttribute('stroke','#f7d389');el.setAttribute('stroke-width','1.25');el.setAttribute('stroke-dasharray','4 2');svg.append(el);}
  const mark=document.createElementNS(NS,'circle');mark.setAttribute('cx',row.center[0]);mark.setAttribute('cy',row.center[1]);mark.setAttribute('r','4');mark.setAttribute('fill','#fff1c5');svg.append(mark);
 }
 hide();return {show:paint,hide,sync(ready){if(!lastAt)return;const s=getShown();if(!ready||s?.session!==lastSession||!eq(s.view,lastView)){hide();return;}paint(lastAt);},dispose(){hide();svg.remove();label.remove();style.remove();}};
}
'''
def transform_console(s):
 s=once(s,'import {mountSiteSurvey} from "./compatibility-market-survey-r21.mjs";','import {mountSiteSurvey} from "./compatibility-market-survey-r21.mjs";\nimport {mountTouchSiteOutline} from "./compatibility-touch-site-outline-r28.mjs";')
 s=once(s,'const siteSurvey=mountSiteSurvey({host,canvas,message:msg,getLive:()=>client.snapshot,blockedWorld});','const siteSurvey=mountSiteSurvey({host,canvas,message:msg,getLive:()=>client.snapshot,blockedWorld});\n const touchSiteOutline=mountTouchSiteOutline({host,canvas,blockedWorld,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result});')
 # transient frame readiness is not native semantic change; check identical
 # authoritative/displayed signature throughout hold; release still strict.
 s=once(s,'function nativeControlContext(b){\n  if(closed||host.hidden||!b.isConnected||!host.contains(b)||b.hidden||b.disabled||!renderReady())return null;','function nativeControlContext(b,continuity=false){\n  if(closed||host.hidden||!b.isConnected||!host.contains(b)||b.hidden||(!continuity&&(b.disabled||!renderReady())))return null;')
 s=once(s,'||(!life&&!available()))return null;','||(!continuity&&!life&&!available()))return null;')
 s=once(s,'Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||nativeControlContext(q.b)!==q.context','Math.hypot(e.clientX-q.x,e.clientY-q.y)>=9||nativeControlContext(q.b,true)!==q.context')
 s=once(s,'if(nativeTouch&&nativeControlContext(nativeTouch.b)!==nativeTouch.context)cancelNativeTouch();','if(nativeTouch&&nativeControlContext(nativeTouch.b,true)!==nativeTouch.context)cancelNativeTouch();')
 # all cancellation paths clear visual; no changes to native world tap route
 s=once(s,'function resetGesture(){worldFeedback.cancel();','function resetGesture(){touchSiteOutline.hide();worldFeedback.cancel();')
 s=once(s,'if(active.size>=2){worldFeedback.cancel();placement?.clear();','if(active.size===1&&!multi&&client.snapshot.hud.pending&&!blockedWorld(p))touchSiteOutline.show(p);if(active.size>=2){touchSiteOutline.hide();worldFeedback.cancel();placement?.clear();')
 s=once(s,'if(q.boxing){worldFeedback.cancel();drawBox(q);}else {boxPreview.hide();boxContacts.hide();}return;}','if(q.boxing){touchSiteOutline.hide();worldFeedback.cancel();drawBox(q);}else {boxPreview.hide();boxContacts.hide();if(!q.outside&&client.snapshot.hud.pending&&!blockedWorld(q.p))touchSiteOutline.show(q.p);else touchSiteOutline.hide();}return;}')
 s=once(s,'active.delete(e.pointerId);{boxPreview.hide();boxContacts.hide();}','active.delete(e.pointerId);touchSiteOutline.hide();{boxPreview.hide();boxContacts.hide();}')
 s=once(s,'siteSurvey.sync(s,renderReady());','siteSurvey.sync(s,renderReady());touchSiteOutline.sync(renderReady());')
 s=once(s,'siteSurvey.dispose();marchReadback.clear();','siteSurvey.dispose();touchSiteOutline.dispose();marchReadback.clear();')
 return s
def overlay(p):return {'runtime/compatibility-touch-site-outline-r28.mjs':MODULE.encode()}

# A dragged, armed 4P barracks only requests a fresh read-only preview. It
# can never confirm or pay, even where it ends on an earlier green result.
# Housing/market keep the existing explicit tap-to-pay semantics.
def transform_preview(s):
 s=once(s,'tap(at){if(disposed||!ready||!previewScope(client.snapshot)||blockedWorld(at)||pending||receipt)return;resetNotice();const s=client.snapshot,c=context(s),confirm=!!intent&&','tap(at,previewOnly=false){if(disposed||!ready||!previewScope(client.snapshot)||blockedWorld(at)||pending||receipt)return;resetNotice();const s=client.snapshot,c=context(s),confirm=!previewOnly&&!!intent&&')
 s=once(s,'confirmIntent:confirm,expiredIntentRecheck:wasExpired','confirmIntent:confirm,expiredIntentRecheck:wasExpired,dragReadOnly:previewOnly===true')
 return s

def transform_quick(s):
 s=once(s,'let press=null,disposed=false;','let press=null,lastQualified=null,disposed=false;')
 s=once(s,'function hide(){cancel();b.hidden=true;b.disabled=true;delete b.dataset.actualActorId;}','function hide(){cancel();lastQualified=null;b.hidden=true;b.disabled=true;delete b.dataset.actualActorId;b.dataset.vcR28PickState="unavailable";}')
 s=once(s,'if(!q){cancel();delete b.dataset.actualActorId;text(state,','if(!q){cancel();lastQualified=null;delete b.dataset.actualActorId;b.dataset.vcR28PickState="unavailable";text(state,')
 s=once(s,'b.dataset.actualActorId=String(q.id);','lastQualified=q;b.dataset.actualActorId=String(q.id);b.dataset.vcR28PickState="ready";')
 # Acquire the button's existing, exact qualified actor rather than silently
 # discarding a press merely because another idle worker's rank changed.
 s=once(s,'function down(e){if(!e.isTrusted||!e.isPrimary||e.button!==0||b.hidden||b.disabled||!inside(e))return;const q=target();if(!q||String(q.id)!==b.dataset.actualActorId)return;press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press=\'true\';}', '''function down(e){if(!e.isTrusted||!e.isPrimary||e.button!==0||b.hidden||b.disabled||!inside(e))return;const lock=lastQualified,q=lock?target(lock):null;if(!q||String(q.id)!==b.dataset.actualActorId){b.dataset.vcR28PickState="rejected-at-contact";onUnavailable();return;}press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press='true';b.dataset.vcR28PickState="pressed";}''')
 s=once(s,'if(!q||q.id!==old.q.id){onUnavailable();return;}onPick(q);','if(!q||q.id!==old.q.id){b.dataset.vcR28PickState="rejected-at-release";onUnavailable();return;}b.dataset.vcR28PickState="routed";onPick(q);')
 s=once(s,'const q=target();if(!q||String(q.id)!==b.dataset.actualActorId){onUnavailable();return;}onPick(q);','const q=lastQualified?target(lastQualified):null;if(!q||String(q.id)!==b.dataset.actualActorId){b.dataset.vcR28PickState="rejected-at-keyboard";onUnavailable();return;}b.dataset.vcR28PickState="routed";onPick(q);')
 return s

# Wrap R27 core (advisory and held exact native semantic signature).
_base_console=transform_console
def transform_console(s):
 s=_base_console(s)
 s=once(s,'from "./compatibility-quick-worker-r26.mjs"','from "./compatibility-quick-worker-r28.mjs"')
 s=once(s,'from "./authoritative-placement-receipt-r12.mjs"','from "./authoritative-placement-receipt-r28.mjs"')
 # Pointer motion while armed can update the advisory, but only the existing
 # four-player native read-only preview scope supports drag release.
 s=once(s,'if(q.boxing){touchSiteOutline.hide();worldFeedback.cancel();drawBox(q);}else {boxPreview.hide();boxContacts.hide();if(!q.outside&&client.snapshot.hud.pending&&!blockedWorld(q.p))touchSiteOutline.show(q.p);else touchSiteOutline.hide();}return;}','''if(q.boxing){worldFeedback.cancel();if(client.snapshot.hud.pending&&snapshot.hud.pending){boxPreview.hide();boxContacts.hide();if(!q.outside&&sameVisibleCamera()&&!blockedWorld(q.p))touchSiteOutline.show(q.p);else touchSiteOutline.hide();}else{touchSiteOutline.hide();drawBox(q);}}else {boxPreview.hide();boxContacts.hide();if(!q.outside&&client.snapshot.hud.pending&&!blockedWorld(q.p))touchSiteOutline.show(q.p);else touchSiteOutline.hide();}return;}''')
 # Keep the tiny drag, exclusion, current session and lifecycle validation.
 s=once(s,'}else worldFeedback.reject(xy,"建造模式中 · 請點擊目標地點");}else if(placement?.scope(client.snapshot))','}else if(placement?.scope(client.snapshot)&&placement.scope(snapshot)){worldFeedback.cancel();placement.tap(p,true);}else worldFeedback.reject(xy,"建造模式中 · 請點擊目標地點");}else if(placement?.scope(client.snapshot))')
 # Distinguish a physically released read-only drag in on-screen semantics.
 s=once(s,'r25-quick-worker-pick','r28-quick-worker-pick')
 return s

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-touch-site-outline-r28.mjs':MODULE.encode(),
         'runtime/compatibility-quick-worker-r28.mjs':transform_quick((d/'compatibility-quick-worker-r26.mjs').read_text()).encode(),
         'runtime/authoritative-placement-receipt-r28.mjs':transform_preview((d/'authoritative-placement-receipt-r12.mjs').read_text()).encode()}
