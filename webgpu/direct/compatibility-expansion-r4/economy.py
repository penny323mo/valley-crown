"""R4 economy dispatch panel: presentation only over actual visible native snapshots.
The panel never auto-transacts, selects or simulates. Camera-focus buttons use
the existing bounded native camera request and require a trusted user click.
"""
MODULE="runtime/compatibility-economy-ledger-r4.mjs"
CSS="runtime/compatibility-economy-ledger-r4.css"
JS=r'''
import {current,boundedMinimapPan} from "./console-contract.mjs";
const RES=["糧食","木材","鐵礦"],SITE={housing:"民居",house:"民居",barracks:"兵營",stable:"馬廄",market:"市場",warehouse:"貨倉",storehouse:"貨倉",farm:"農田",woodlot:"林場",siege_workshop:"攻城工場",range:"射箭場",depot:"物資前哨"};
const isCell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const visible=(s,a)=>isCell(a?.cell)&&!!s?.terrain&&current(s.terrain,a.cell);
const finiteCount=v=>Number.isSafeInteger(v)&&v>=0;
const active=s=>!!(s?.active&&s?.hud&&Array.isArray(s.actors)&&Array.isArray(s.sites)&&Array.isArray(s.stocks)&&Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(finiteCount));
const own=(s,a)=>a?.seat===s.seat&&a.kind==="worker"&&Number.isFinite(a.hp)&&a.hp>0&&visible(s,a);
function sitePhase(a){
 const p=a?.construction_art_pose?.construction_progress;
 return p?.schema==="vc-current-native-construction-progress/1"&&p.basis==="actual_paid_work_milestone"&&p.phase_count===4&&Number.isSafeInteger(p.phase)&&p.phase>=0&&p.phase<4?p.phase:null;
}
export function deriveEconomy(s){
 if(!active(s))return null;
 const workers=s.actors.filter(a=>own(s,a)),cargo=[0,0,0],modes={idle:0,gather:0,build:0,repair:0,move:0,other:0};
 for(const a of workers){
  const k=a.mode==="depot_build"?"build":a.mode;
  modes[Object.hasOwn(modes,k)?k:"other"]++;
  if(a.has_cargo&&finiteCount(a.cargo_amount)&&Number.isSafeInteger(a.cargo_material)&&a.cargo_material>=0&&a.cargo_material<3)cargo[a.cargo_material]+=a.cargo_amount;
 }
 const stocks=[0,1,2].map(kind=>{const rows=s.stocks.filter(a=>a.kind===kind&&finiteCount(a.left)&&a.left>0&&visible(s,a));return {count:rows.length,left:rows.reduce((n,a)=>n+a.left,0),rows};});
 const sites=s.sites.filter(a=>a.owner===s.seat&&visible(s,a)),building=sites.filter(a=>a.done===false),complete=sites.filter(a=>a.done===true);
 const selected=workers.filter(a=>a.selected===true&&s.hud.selected?.includes(a.id));
 return {workers,modes,cargo,stocks,building,complete,selected,bank:s.hud.bank.slice()};
}
export function actualSiteMilestone(a){const p=sitePhase(a);return p===null?"未完成":"原生工程階段 "+(p+1)+"/4";}
export function selectedCargoLabel(a){
 return a?.kind==="worker"&&a.has_cargo===true&&finiteCount(a.cargo_amount)&&RES[a.cargo_material]?RES[a.cargo_material]+" "+a.cargo_amount:null;
}
// Camera focus is a bounded native action only. No direct world or model mutation.
export function focusTarget(shown,now,kind){
 if(!active(shown)||!active(now)||shown.session!==now.session||!now.input_allowed||now.hud.lifecycle_state!=="battle"||shown.hud.pending||now.hud.pending||now.terrain.hex||!Array.isArray(now.view?.focus))return null;
 const prev=deriveEconomy(shown),live=deriveEconomy(now);
 const candidates=q=>kind==="idle"?q.workers.filter(a=>a.mode==="idle"):kind==="build"?q.building:kind.startsWith("stock-")?q.stocks[Number(kind.slice(6))]?.rows??[]:[];
 const shownIds=new Set(candidates(prev).map(a=>a.id));
 const [x,,z]=now.view.focus;
 const d=a=>Math.hypot(a.cell[0]*now.terrain.cell_m-x,a.cell[1]*now.terrain.cell_m-z);
 const a=candidates(live).filter(a=>shownIds.has(a.id)).sort((a,b)=>d(a)-d(b)||a.id-b.id)[0];
 if(!a)return null;
 return {id:a.id,pan:boundedMinimapPan(now.view,now.terrain,a.cell)};
}
const fmt=n=>String(n);
function node(tag,cl,value){const el=document.createElement(tag);if(cl)el.className=cl;if(value!==undefined)el.textContent=value;return el;}
function btn(label,cl="vc-economy-focus"){const b=node("button",cl,label);b.type="button";return b;}
function text(el,s){s=String(s);if(el.textContent!==s)el.textContent=s;}
export function mountEconomyLedger({host,top,before,getShown,getCurrent,ready,sameView,onFocus}){
 const toggle=btn("","vc-economy-toggle"),ttl=node("span","vc-econ-toggle-title","經濟"),badge=node("small");toggle.append(ttl,badge);toggle.setAttribute("aria-expanded","false");top.insertBefore(toggle,before);
 const panel=node("section","vc-economy-ledger"),heading=node("header","vc-econ-header"),headingTitle=node("strong",null,"城邦經濟 · 即時總覽"),close=btn("關閉","vc-econ-close");
 panel.hidden=true;panel.setAttribute("aria-label","可見經濟與村民");heading.append(headingTitle,close);panel.append(heading);host.append(panel);
 const modeTitle=node("h3",null,"我方可見村民"),modeGrid=node("div","vc-econ-modegrid"),modeText={};
 for(const [k,label] of [["gather","採集"],["idle","待命"],["build","建造"],["repair","修復"],["move","移動"],["other","其他"]]){
  const row=node("span","vc-econ-mode vc-econ-"+k),v=node("b",null,"—");row.append(node("small",null,label),v);modeText[k]=v;modeGrid.append(row);
 }
 const idleFocus=btn("定位待命村民"),sitesFocus=btn("定位未完成建築"),focusRail=node("div","vc-econ-focusrail");focusRail.append(idleFocus,sitesFocus);
 const buildingLine=node("div","vc-econ-building"),fundTitle=node("h3",null,"庫存與可見資源"),market=node("div","vc-econ-stockgrid"),rows=[];
 for(let i=0;i<3;i++){
  const row=node("div","vc-econ-stock vc-econ-stock-"+i),name=node("strong",null,RES[i]),facts=node("span","vc-econ-stockfacts"),focus=btn("定位"),bank=node("b",null,"—");row.append(name,bank,facts,focus);market.append(row);rows.push({facts,bank,focus});
 }
 const bankNote=node("p","vc-econ-note","庫存是原生資源；攜帶未入庫。可見資源不代表可採集。"),context=node("p","vc-econ-context"),delta=node("p","vc-econ-note","");
 panel.append(modeTitle,modeGrid,focusRail,buildingLine,fundTitle,market,bankNote,delta,context);
 let open=false,lastSession=null,baseTick=0,baseBank=null,lastDelta=null;
 function setOpen(v){open=!!v;panel.hidden=!open;toggle.setAttribute("aria-expanded",String(open));}
 close.addEventListener("click",e=>{if(e.isTrusted)setOpen(false);});
 toggle.addEventListener("click",e=>{if(e.isTrusted&&!toggle.disabled)setOpen(!open);});
 function go(kind,e){
  if(!e.isTrusted||!ready()||!sameView())return;
  const q=focusTarget(getShown(),getCurrent(),kind);if(!q)return;
  onFocus(q,kind);setOpen(false);
 }
 idleFocus.addEventListener("click",e=>go("idle",e));sitesFocus.addEventListener("click",e=>go("build",e));
 rows.forEach((r,i)=>r.focus.addEventListener("click",e=>go("stock-"+i,e)));
 function sync(s,renderReady){
  const q=deriveEconomy(s);
  toggle.hidden=!q||s.hud.lifecycle_state!=="battle";toggle.disabled=!renderReady||toggle.hidden;
  if(toggle.disabled)setOpen(false);
  if(!q){lastSession=null;baseBank=null;lastDelta=null;return;}
  if(lastSession!==s.session||!baseBank||s.tick<baseTick){lastSession=s.session;baseTick=s.tick;baseBank=q.bank;lastDelta=null;setOpen(false);}
  else if(s.tick-baseTick>=20){lastDelta={ticks:s.tick-baseTick,values:q.bank.map((n,i)=>n-baseBank[i])};baseTick=s.tick;baseBank=q.bank;}
  text(badge,q.workers.length+"村 · "+q.modes.idle+"待命");toggle.classList.toggle("vc-econ-idle-alert",q.modes.idle>0);
  if(!open)return;
  for(const [k,v] of Object.entries(modeText))text(v,q.modes[k]);
  const canFocus=renderReady&&!s.hud.pending&&!s.terrain.hex;
  idleFocus.disabled=!canFocus||q.modes.idle===0;sitesFocus.disabled=!canFocus||q.building.length===0;
  const builds=q.building.map(a=>(SITE[a.kind]??a.kind)+"（"+actualSiteMilestone(a)+"）");
  text(buildingLine,"已完成 "+q.complete.length+" 幢 · 未完成 "+q.building.length+" 幢"+(builds.length?" ｜ "+builds.join("、"):""));
  rows.forEach((r,i)=>{const t=q.stocks[i];text(r.bank,fmt(q.bank[i]));text(r.facts,"攜帶 "+fmt(q.cargo[i])+" · 可見 "+t.count+" 處／"+fmt(t.left));r.focus.disabled=!canFocus||t.count===0;});
  text(delta,lastDelta?"最近 "+lastDelta.ticks+" 原生刻度庫存淨變化："+lastDelta.values.map((n,i)=>RES[i]+" "+(n>0?"+":"")+n).join(" · "):"庫存變化會在20原生刻度後更新。");
  text(context,s.hud.pending?"建造模式：請在戰場點選空地，付款由原生遊戲確認。":q.selected.length?"已選 "+q.selected.length+" 村民：點可見資源開始採集；點空地移動。":q.modes.idle?"有待命村民，定位後在戰場點選，再點資源。":"選取村民後，點資源採集或從原生指揮欄建造。");
 }
 return {sync,close:()=>setOpen(false),dispose(){toggle.remove();panel.remove();}};
}
'''
STYLE=r'''
/* R4 economy ledger, real native state. Panel alone consumes pointer events. */
.vc-command-r2.vc-premium-current .vc-economy-toggle{pointer-events:auto;flex:0 0 auto;min-width:62px;min-height:44px;border:1px solid #b89b62;border-radius:3px;background:linear-gradient(145deg,#364b3e,#182725);color:#f7e3b0;box-shadow:inset 0 0 0 2px #16201a,0 2px 4px #0007;padding:3px 6px;font:700 11px/1.18 system-ui,sans-serif;display:grid;place-items:center;gap:2px}
.vc-economy-toggle[hidden],.vc-economy-ledger[hidden]{display:none!important}
.vc-economy-toggle small{font-size:9px;white-space:nowrap;color:#d9d3ba}
.vc-economy-toggle.vc-econ-idle-alert small{color:#ffe1a3;font-weight:800}
.vc-economy-toggle[aria-expanded=true]{outline:2px solid #e2c27c;outline-offset:1px}
.vc-economy-toggle:disabled{opacity:.55}
.vc-economy-ledger{position:absolute;z-index:13;left:max(8px,env(safe-area-inset-left));top:max(56px,calc(env(safe-area-inset-top) + 50px));width:min(410px,calc(100% - max(16px,env(safe-area-inset-left) + env(safe-area-inset-right))));max-height:calc(100% - max(64px,env(safe-area-inset-top) + 58px) - env(safe-area-inset-bottom));overflow:auto;overscroll-behavior:contain;touch-action:pan-y;pointer-events:auto;box-sizing:border-box;padding:10px 11px 9px;color:#f2e5c7;background:linear-gradient(120deg,#2e4136,#172825 64%);border:1px solid #c2a36a;border-radius:4px;box-shadow:0 4px 15px #0009,inset 0 0 0 3px #142221;scrollbar-width:thin;font:12px/1.3 system-ui,sans-serif}
.vc-econ-header{display:flex;justify-content:space-between;gap:6px;align-items:center;border-bottom:1px solid #9d855e66;padding-bottom:4px}
.vc-econ-header strong{font-size:15px;color:#fce3ab}
.vc-economy-ledger h3{margin:7px 0 4px;font-size:12px;letter-spacing:.04em;color:#d7bf91}
.vc-econ-close,.vc-economy-focus{font:700 11px/1.1 system-ui,sans-serif;border:1px solid #b79d67;border-radius:3px;min-height:44px;color:#f7e6ba;background:linear-gradient(145deg,#3c5146,#233832);padding:2px 8px;touch-action:manipulation}
.vc-economy-focus:disabled,.vc-econ-close:disabled{opacity:.52;border-color:#6e7869}
.vc-econ-modegrid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:3px}
.vc-econ-mode{display:grid;place-items:center;padding:3px 1px;background:#11201e8e;border:1px solid #9b96654d;border-radius:2px}
.vc-econ-mode small{font-size:10px;color:#cfc7ad}
.vc-econ-mode b{font-size:16px;line-height:1.05;color:#fce8b7;font-variant-numeric:tabular-nums}
.vc-econ-idle b{color:#ffe19b}.vc-econ-gather b{color:#bfe4a8}.vc-econ-build b{color:#d5c497}
.vc-econ-focusrail{display:grid;grid-template-columns:1fr 1fr;gap:4px;margin-top:4px}
.vc-econ-building{margin:4px 0;font-size:11px;color:#d2d7bf;padding:4px;background:#10212099;overflow-wrap:anywhere}
.vc-econ-stockgrid{display:grid;gap:3px}
.vc-econ-stock{display:grid;grid-template-columns:2.8em minmax(2.6em,auto) minmax(0,1fr) auto;align-items:center;gap:4px;padding:2px 4px;background:#1223219f;border-left:3px solid #c6ad77}
.vc-econ-stock-1{border-color:#93ba86}.vc-econ-stock-2{border-color:#a5bac5}
.vc-econ-stock b{font-size:15px;font-variant-numeric:tabular-nums;color:#ffebbc}
.vc-econ-stockfacts{font-size:10px;color:#cad4c5;overflow-wrap:anywhere}
.vc-econ-note,.vc-econ-context{margin:5px 0 0;font-size:10px;line-height:1.3;color:#d2cfb9}
.vc-econ-context{border-top:1px solid #aa95624d;padding-top:4px;color:#f7deb1;font-size:11px}
.vc-econ-deficit{font-size:8px;line-height:1;color:#ffc2a5;white-space:nowrap}
@media(orientation:portrait){.vc-economy-ledger{top:max(94px,calc(env(safe-area-inset-top) + 88px))}}
@media(max-width:660px) and (orientation:landscape){.vc-command-r2.vc-premium-current .vc-economy-toggle{min-width:46px;padding:2px 3px;font-size:10px}.vc-economy-toggle small{font-size:8px}}
'''
def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R4 economy anchor mismatch: "+a[:95])
    return s.replace(a,b,1)
def either(s,old,alternate,new,alternative_new):
    n=s.count(old);m=s.count(alternate)
    if n+m!=1:raise ValueError("R4 economy combined anchor mismatch: "+old[:90])
    return s.replace(old,new,1) if n else s.replace(alternate,alternative_new,1)
def transform_console(s):
    s=once(s,'import {actualPrice} from "./verified-command-portraits.mjs";','import {actualPrice} from "./verified-command-portraits.mjs";\nimport {mountEconomyLedger,selectedCargoLabel} from "./compatibility-economy-ledger-r4.mjs";')
    s=once(s,'const listeners=[];function listen(e,type,fn,options)', '''const economy=mountEconomyLedger({host,top,before:top.querySelector(".vc-top-spacer"),getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,sameView:sameVisibleCamera,onFocus(q,kind){const rid=client.camera(q.pan,1);onGesture({type:"economy-camera-focus",request_id:rid,targetKind:kind,visibleTargetId:q.id,pan:q.pan});}});
 const listeners=[];function listen(e,type,fn,options)''')
    s=either(s,'if(!s?.active){host.hidden=true;resetGesture();return;}','if(!s?.active){atlas.hide();host.hidden=true;resetGesture();return;}','if(!s?.active){economy.sync(s,false);host.hidden=true;resetGesture();return;}','if(!s?.active){atlas.hide();economy.sync(s,false);host.hidden=true;resetGesture();return;}')
    s=once(s,'vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));','economy.sync(s,renderReady());vals.forEach((v,i)=>v.textContent=String(s.hud.bank[i]));')
    s=once(s,'inm.textContent=view.title;writeInspectorDetail(detail,view);','inm.textContent=view.title;const cargo=view.rows.length===1?selectedCargoLabel(view.rows[0]):null;if(cargo)view.detail=view.detail.replace(/載貨 [0-9]+$/,"載貨 "+cargo);writeInspectorDetail(detail,view);')
    s=once(s,'chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)));row.append(chip);','chip.append(svg(["food","wood","iron"][i]),document.createTextNode(String(price[i].amount)));if(price[i].short){const lack=price[i].amount-snapshot.hud.bank[i];chip.title="尚欠 "+lack;chip.append(make("small","vc-econ-deficit","欠"+lack));}row.append(chip);')
    # Counts/deficit arithmetic may change while signature otherwise unchanged.
    s=once(s,'observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map(x=>x.short)??null','observedCostStatus(c,snapshot.hud.bank,actualPrice)?.map((x,i)=>x.short?x.amount-snapshot.hud.bank[i]:0)??null')
    s=either(s,'hide(){cancelNativeTouch();placement?.clear();','hide(){atlas.hide();cancelNativeTouch();placement?.clear();','hide(){economy.close();cancelNativeTouch();placement?.clear();','hide(){atlas.hide();economy.close();cancelNativeTouch();placement?.clear();')
    s=either(s,'dispose(){nativeTouch=null;compatTouch=null;placement?.dispose();','dispose(){atlas.dispose();nativeTouch=null;compatTouch=null;placement?.dispose();','dispose(){economy.dispose();nativeTouch=null;compatTouch=null;placement?.dispose();','dispose(){atlas.dispose();economy.dispose();nativeTouch=null;compatTouch=null;placement?.dispose();')
    return s
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/royal-campaign-ui-r3.css">','<link rel="stylesheet" href="runtime/royal-campaign-ui-r3.css">\n<link rel="stylesheet" href="runtime/compatibility-economy-ledger-r4.css">')
def overlay(p=None):
    return {MODULE:JS.encode(),CSS:STYLE.encode()}
