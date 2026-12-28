"""R13 compact facility-first side rail and genuine native production handoff.
No new world or native commands, queue counts, prices, or automatic site selection.
Existing locator is camera only; battlefield selection still uses real world input.
"""
from pathlib import Path
LEDGER="runtime/compatibility-economy-ledger-r13.mjs"
NAV="runtime/compatibility-production-navigator-r13.mjs"

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R13 UI anchor count {s.count(a)}: {a[:100]}")
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'from "./compatibility-economy-ledger-r11.mjs";','from "./compatibility-economy-ledger-r13.mjs";')
    s=once(s,'from "./compatibility-production-navigator-r12.mjs";','from "./compatibility-production-navigator-r13.mjs";')
    s=once(s,'ready:available,sameView:sameVisibleCamera,onFocus(q,kind){const rid=client.camera(q.pan,1);',
             'ready:available,sameView:sameVisibleCamera,onOpen(){resetGesture();campaign.hide();field.hide();atlas.hide();intelligence.hide();},onFocus(q,kind){const rid=client.camera(q.pan,1);')
    # Trusted pointer down physically on the exposed canvas dismisses only the
    # open rail, before existing native input checks; never synthesize a tap.
    s=once(s,'if(!e.isTrusted||!available()||!pointInside(canvas,e))return;if(active.size===0)gestureSession=client.snapshot.session;',
             'if(!e.isTrusted||!available()||!pointInside(canvas,e))return;economy.dismissForWorldGesture();if(active.size===0)gestureSession=client.snapshot.session;')
    return s

def transform_ledger(s):
    s=once(s,'from "./compatibility-production-navigator-r11.mjs";','from "./compatibility-production-navigator-r13.mjs";')
    s=once(s,'ready,sameView,onFocus}){','ready,sameView,onFocus,onOpen=()=>{}}){')
    s=once(s,'headingTitle=node("strong",null,"城邦經濟 · 即時總覽")','headingTitle=node("strong",null,"軍務與經濟")')
    s=once(s,'panel.hidden=true;panel.setAttribute("aria-label","可見經濟與村民");heading.append(headingTitle,close);panel.append(heading);host.append(panel);',
             '''panel.hidden=true;panel.setAttribute("aria-label","可見設施、經濟與村民");panel.dataset.role="dispatch-rail";
 const style=node("style",null,RAIL_CSS);host.append(style);
 heading.append(headingTitle,close);panel.append(heading);host.append(panel);
 const railTip=node("p","vc-r13-rail-tip","定位後點場上設施選取。戰場點擊會收起側欄。");panel.append(railTip);''')
    s=once(s,'panel.append(modeTitle,modeGrid,focusRail,workerContainer,buildingLine,siteTitle,siteList,siteEmpty,fundTitle,market,bankNote,delta,context);',
             '''// Most relevant facility controls sit above the fold; worker and
 // stock information is still accessible in the same scrollable pane.
 panel.append(buildingLine,siteTitle,siteList,siteEmpty);
 const support=node("details","vc-r13-support"),supportTitle=node("summary",null,"村民與物資");
 support.append(supportTitle,modeTitle,modeGrid,focusRail,workerContainer,fundTitle,market,bankNote,delta,context);
 panel.append(support);''')
    s=once(s,'function setOpen(v){open=!!v;panel.hidden=!open;toggle.setAttribute("aria-expanded",String(open));production.setOpen(open);}',
             '''function setOpen(v){
  v=!!v;if(open===v)return;
  if(v)onOpen();
  open=v;panel.hidden=!open;toggle.setAttribute("aria-expanded",String(open));
  if(open){support.open=false;panel.scrollTop=0;}
  production.setOpen(open);
 }''')
    s=once(s,'close.addEventListener("click",e=>{if(e.isTrusted)setOpen(false);});\n toggle.addEventListener("click",e=>{if(e.isTrusted&&!toggle.disabled)setOpen(!open);});',
             '''bindRailPress(close,()=>setOpen(false));
 bindRailPress(toggle,()=>{if(!toggle.disabled)setOpen(!open);});''')
    s=once(s,'return {sync,close(){setOpen(false);workerRegister.close();production.clearGuide();},dispose(){production.dispose();workerRegister.dispose();toggle.remove();panel.remove();}};',
             '''return {sync,dismissForWorldGesture(){if(open)setOpen(false);},close(){setOpen(false);workerRegister.close();production.clearGuide();},dispose(){production.dispose();workerRegister.dispose();toggle.remove();panel.remove();style.remove();}};''')
    return s+'\n'+RAIL_RUNTIME

RAIL_RUNTIME=r'''
// Ordinary button clicks remain keyboard / mouse accessible. Trusted touch
// pointerup is preferred over delayed compatibility click. A canceled/dragged
// press cannot toggle the rail; generated click after a handled touch is ignored.
export function isRailTap(start,end,inside,isTrusted,primary){
 return !!(start&&end&&inside&&isTrusted&&primary&&start.id===end.id&&Math.hypot(start.x-end.x,start.y-end.y)<9);
}
function bindRailPress(b,activate){
 let down=null,lastTouch=null;
 const inside=e=>{const hit=document.elementFromPoint(e.clientX,e.clientY);return !!hit&&(hit===b||b.contains(hit));};
 const touchClick=e=>e.pointerType==="touch"||e.sourceCapabilities?.firesTouchEvents===true;
 b.addEventListener("pointerdown",e=>{if(!e.isTrusted)return;if(e.pointerType==="touch"){down=e.isPrimary&&!b.disabled&&inside(e)?{id:e.pointerId,x:e.clientX,y:e.clientY}:null;}else lastTouch=null;});
 b.addEventListener("pointermove",e=>{if(down&&e.pointerId===down.id&&Math.hypot(e.clientX-down.x,e.clientY-down.y)>=9)down=null;});
 b.addEventListener("pointercancel",()=>{down=null;});
 b.addEventListener("pointerup",e=>{
  if(e.pointerType!=="touch")return;
  const old=down;down=null;
  if(e.isTrusted)lastTouch={x:e.clientX,y:e.clientY,time:performance.now()};
  if(!b.disabled&&isRailTap(old,{id:e.pointerId,x:e.clientX,y:e.clientY},inside(e),e.isTrusted,e.isPrimary))activate();
 });
 b.addEventListener("click",e=>{if(!e.isTrusted||b.disabled||touchClick(e))return;
  // Safari compatibility mouse click may omit pointerType/sourceCapabilities.
  if(e.detail!==0&&lastTouch&&performance.now()-lastTouch.time<700&&Math.hypot(lastTouch.x-e.clientX,lastTouch.y-e.clientY)<3)return;
  activate();});
}
const RAIL_CSS=`
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"]{left:auto;right:max(6px,env(safe-area-inset-right));width:min(276px,38%);top:max(53px,calc(env(safe-area-inset-top) + 50px));max-height:calc(100% - max(59px,env(safe-area-inset-top) + 56px) - env(safe-area-inset-bottom));padding:0 8px 8px;background:linear-gradient(155deg,#30443b,#162825 62%);border:1px solid #bca36d;border-left:3px solid #bca36d;box-shadow:-4px 5px 13px #0008;color:#eae2c9}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-header{position:sticky;top:0;z-index:1;background:linear-gradient(#30443b,#243630);min-width:0;padding:4px 0;gap:4px}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-header strong{font-size:13px;line-height:1.15}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-close{min-width:44px;min-height:44px;padding:2px 5px}
.vc-r13-rail-tip{color:#d5dbc9;font:500 10px/1.25 system-ui,sans-serif;margin:4px 0;overflow-wrap:anywhere}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-modegrid{grid-template-columns:repeat(3,minmax(0,1fr))}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-stock{grid-template-columns:auto auto minmax(0,1fr);gap:3px}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-econ-stock .vc-economy-focus{grid-column:1/-1}
.vc-battle .vc-r13-support>summary{min-height:44px;box-sizing:border-box;cursor:pointer;padding:12px 4px;color:#f8e4ad;font-weight:700;border-top:1px solid #9d855e66;touch-action:manipulation}
@media(orientation:portrait){.vc-battle .vc-economy-ledger[data-role="dispatch-rail"]{width:min(276px,48%);top:max(94px,calc(env(safe-area-inset-top) + 88px));max-height:calc(100% - max(100px,env(safe-area-inset-top) + 94px) - env(safe-area-inset-bottom))}}
@media(max-width:350px) and (orientation:portrait){.vc-battle .vc-economy-ledger[data-role="dispatch-rail"]{width:min(176px,54%);padding-inline:4px}}
.vc-battle .vc-economy-ledger[data-role="dispatch-rail"] .vc-production-filters-r11{grid-template-columns:repeat(3,minmax(44px,1fr));gap:2px}
.vc-battle[data-native-production-context-r13="deck"] .vc-native-deck-toggle[data-actual-action="deck_open"],.vc-battle[data-native-production-context-r13="train"] .vc-cmd[data-actual-action="train"]{outline:2px solid #eed38c;outline-offset:1px;box-shadow:inset 0 0 0 2px #e2c28166,0 0 6px #e9c77355!important}
.vc-battle[data-native-production-context-r13="actions"] .vc-cmd[data-production-role]{box-shadow:inset 0 0 0 1px #dab87355,0 2px 4px #0007!important}
`;
'''

def transform_nav(s):
    s=once(s,'const el=E("p","vc-production-handoff-r11 vc-production-handoff-r12");el.hidden=true;el.style.cssText="margin:1px 0 0;padding:2px 4px;border-left:2px solid #ccba7e;background:#344939a6;color:#f4dfa8;font:700 10px/1.12 system-ui,sans-serif;overflow-wrap:anywhere";inspectorText.insertBefore(el,before);',
             'const el=E("p","vc-production-handoff-r11 vc-production-handoff-r13");el.hidden=true;el.style.cssText="margin:1px 0 0;padding:3px 5px;border-left:3px solid #e3c989;background:#3d4533;color:#fff0c1;font:750 11px/1.1 system-ui,sans-serif;overflow-wrap:anywhere";inspectorText.insertBefore(el,before);')
    s=once(s,'if(q){text(el,q.text);el.dataset.productionAction=q.kind;el.dataset.productionSiteId=String(q.id);}else{delete el.dataset.productionAction;delete el.dataset.productionSiteId;}},hide(){el.hidden=true;},dispose(){el.remove();}};',
             'if(q){text(el,q.text);el.dataset.productionAction=q.kind;el.dataset.productionSiteId=String(q.id);host.dataset.nativeProductionContextR13=q.kind;}else{delete el.dataset.productionAction;delete el.dataset.productionSiteId;delete host.dataset.nativeProductionContextR13;}},hide(){el.hidden=true;delete host.dataset.nativeProductionContextR13;},dispose(){delete host.dataset.nativeProductionContextR13;el.remove();}};')
    return s

def overlay(p):
    p=Path(p)
    return {LEDGER:transform_ledger((p/'runtime/compatibility-economy-ledger-r11.mjs').read_text()).encode(),
            NAV:transform_nav((p/'runtime/compatibility-production-navigator-r12.mjs').read_text()).encode()}
