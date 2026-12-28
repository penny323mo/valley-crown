"""R11 native production navigator: filtered facility ledger, exact render-backed
camera location and context-aware selected-facility handoff. No synthetic selection."""
from pathlib import Path
LEDGER='runtime/compatibility-economy-ledger-r11.mjs'
MODULE='runtime/compatibility-production-navigator-r11.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R11 UI anchor "+a[:110]+" count "+str(s.count(a)))
    return s.replace(a,b,1)
def transform_console(s):
    s=once(s,'import {mountEconomyLedger,selectedCargoLabel} from "./compatibility-economy-ledger-r7.mjs";',
           'import {mountEconomyLedger,selectedCargoLabel} from "./compatibility-economy-ledger-r11.mjs";\nimport {mountProductionHandoff} from "./compatibility-production-navigator-r11.mjs";')
    s=once(s,'const construction=mountConstructionTracker({host,canvas,top,message:msg,bottom,inspector:inspect,inspectorText,before:squad});',
           'const construction=mountConstructionTracker({host,canvas,top,message:msg,bottom,inspector:inspect,inspectorText,before:squad});\n const productionHandoff=mountProductionHandoff({host,inspectorText,before:squad});')
    s=once(s,'if(!s?.active){construction.hide();','if(!s?.active){productionHandoff.hide();construction.hide();')
    s=once(s,'construction.sync(s,r,renderReady());','construction.sync(s,r,renderReady());productionHandoff.sync(s,r,renderReady());')
    s=once(s,'hide(){construction.hide();','hide(){productionHandoff.hide();construction.hide();')
    s=once(s,'dispose(){construction.dispose();','dispose(){productionHandoff.dispose();construction.dispose();')
    return s
def transform_ledger(s):
    s=once(s,'import {mountWorkerRegister} from "./compatibility-worker-register-r7.mjs";',
           'import {mountWorkerRegister} from "./compatibility-worker-register-r7.mjs";\nimport {mountProductionNavigator} from "./compatibility-production-navigator-r11.mjs";')
    s=once(s,'siteTitle=node("h3",null,"我方可見設施")','siteTitle=node("h3",null,"設施定位與生產")')
    s=once(s,' const siteRows=new Map();',' const production=mountProductionNavigator({host,siteList,siteEmpty,getShown,getCurrent,ready,sameView,onFocus(q){onFocus(q,"production-site");setOpen(false);}});')
    s=once(s,'function setOpen(v){open=!!v;panel.hidden=!open;toggle.setAttribute("aria-expanded",String(open));}',
           'function setOpen(v){open=!!v;panel.hidden=!open;toggle.setAttribute("aria-expanded",String(open));production.setOpen(open);}')
    start=s.index(' function clearSites(){');end=s.index(' idleFocus.addEventListener',start)
    s=s[:start]+s[end:]
    s=once(s,'  workerRegister.sync(s,renderReceipt,renderReady);','  workerRegister.sync(s,renderReceipt,renderReady);production.sync(s,renderReceipt,renderReady);')
    s=once(s,'lastSession=null;baseBank=null;lastDelta=null;clearSites();return;','lastSession=null;baseBank=null;lastDelta=null;return;')
    s=once(s,'lastDelta=null;clearSites();setOpen(false);','lastDelta=null;setOpen(false);')
    s=once(s,'showSites(q.sites,canFocus);','')
    s=once(s,'close(){setOpen(false);workerRegister.close();},dispose(){workerRegister.dispose();','close(){setOpen(false);workerRegister.close();production.clearGuide();},dispose(){production.dispose();workerRegister.dispose();')
    return s
def overlay(p):
    s=(Path(p)/'runtime/compatibility-economy-ledger-r7.mjs').read_text()
    return {LEDGER:transform_ledger(s).encode(),MODULE:JS.encode()}
JS=r'''
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent,nativeCellPan} from "./compatibility-native-map-topology-r6.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
const SITE=Object.freeze({housing:"民居",house:"民居",barracks:"兵營",stable:"馬廄",range:"射箭場",siege_workshop:"攻城工場",market:"市場",warehouse:"貨倉",storehouse:"貨倉",farm:"農田",woodlot:"林場",watchtower:"瞭望塔",depot:"物資前哨"});
const military=new Set(["barracks","stable","range","siege_workshop"]);
const safe=x=>Number.isSafeInteger(x)&&x>=0;
const cell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const world=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const active=s=>s?.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&safe(s.session)&&safe(s.seat)&&safe(s.tick)&&Array.isArray(s.sites)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.selected)&&mapCapability(s).ready;
const admitted=(s,r)=>r?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&r.actual_backend==="webgl2"&&r.session===s.session&&r.sequence===s.sequence&&Array.isArray(r.missing)&&r.missing.length===0&&Array.isArray(r.staticRows);
const currentSite=(s,a)=>safe(a?.id)&&a.owner===s.seat&&typeof a.kind==="string"&&typeof a.done==="boolean"&&cell(a.cell)&&world(a.world)&&mapCellCurrent(s.terrain,a.cell);
function phase(a){const p=a?.construction_art_pose?.construction_progress;return p?.schema==="vc-current-native-construction-progress/1"&&p.basis==="actual_paid_work_milestone"&&p.phase_count===4&&safe(p.phase)&&p.phase<4?p.phase:null;}
function uniqueSite(s,id){const a=s.sites.filter(x=>x.id===id);return a.length===1&&currentSite(s,a[0])?a[0]:null;}
const rowFor=(r,id)=>{const rows=r.staticRows.filter(q=>q.id==="site:"+id&&typeof q.kind==="string");return rows.length===1?rows[0]:null;};
const name=a=>SITE[a.kind]??a.kind;
const visibleFootprint=(s,a)=>Array.isArray(a.footprint)&&a.footprint.length>0&&a.footprint.every(c=>cell(c)&&mapCellCurrent(s.terrain,c));
export function productionRows(s,r){
 if(!active(s)||!admitted(s,r))return [];
 const out=[];
 for(const a of s.sites){
  if(!currentSite(s,a)||uniqueSite(s,a.id)!==a)continue;
  const rendered=rowFor(r,a.id);
  // All rows are real own visible sites; exact renderer match required to locate.
  out.push({id:a.id,kind:a.kind,name:name(a),done:a.done,phase:phase(a),military:military.has(a.kind),selected:a.selected===true&&s.hud.facility===a.id&&s.hud.selected.length===0,
    rendered:!!rendered&&visibleFootprint(s,a),halted:!a.done&&a.construction_art_pose?.native_halted===true,cell:[...a.cell]});
 }
 return out.sort((a,b)=>Number(b.selected)-Number(a.selected)||Number(a.done)-Number(b.done)||Number(b.military)-Number(a.military)||a.id-b.id);
}
export function productionFocus(shown,r,now,id){
 if(!active(shown)||!active(now)||shown.session!==now.session||shown.seat!==now.seat||mapCapability(shown).count!==mapCapability(now).count)return null;
 const old=productionRows(shown,r).find(a=>a.id===id&&a.rendered),live=uniqueSite(now,id);
 if(!old||!live||old.kind!==live.kind||!equal(old.cell,live.cell)||!visibleFootprint(now,live))return null;
 const pan=nativeCellPan(now,live.cell);return pan?{id,kind:live.kind,cell:[...live.cell],pan,session:now.session,tick:now.tick}:null;
}
export function productionGuidePoint(s,r,id){
 const row=productionRows(s,r).find(a=>a.id===id&&a.rendered&&!a.selected);if(!row)return null;
 const a=uniqueSite(s,id);const p=project(s.view,a.world),[x,y,w,h]=s.view.logical_rect;
 if(!p.every(Number.isFinite)||p[0]<x||p[0]>=x+w||p[1]<y||p[1]>=y+h)return null;
 const exclude=[...(s.hud.world_input_exclusions??[]),...s.hud.commands.map(c=>c.rect)];
 if(exclude.some(q=>Array.isArray(q)&&q.length===4&&p[0]>=q[0]&&p[0]<q[0]+q[2]&&p[1]>=q[1]&&p[1]<q[1]+q[3]))return null;
 return {point:p,row};
}
const commandRows=s=>s.hud.commands.filter(q=>typeof q?.token==="string"&&q.token&&typeof q.label==="string"&&q.label.trim()&&s.hud.commands.filter(a=>a.token===q.token).length===1);
export function selectedProductionHandoff(s,r){
 if(!active(s)||!admitted(s,r)||s.hud.selected.length!==0||!safe(s.hud.facility))return null;
 const row=productionRows(s,r).find(a=>a.id===s.hud.facility&&a.selected&&a.done&&a.rendered);if(!row)return null;
 const c=commandRows(s),opens=c.filter(a=>a.method==="presentation_control"&&a.action==="deck_open"),train=c.filter(a=>a.method==="set_deck_category"&&a.action==="train");
 if(opens.length===1)return {kind:"deck",text:"下一步：按「"+opens[0].label.replace(/\s+/g," ").trim()+"」睇原生設施指令",id:row.id};
 if(row.military&&train.length===1&&s.hud.deck_category!=="train")return {kind:"train",text:"下一步：點「"+train[0].label.replace(/\s+/g," ").trim()+"」查閱原生訓練指令",id:row.id};
 const actions=c.filter(a=>a.method==="command"||a.method==="grand_slot");
 if(actions.length){
  const bank=s.hud.bank,costs=actions.map(a=>actualPrice(a)).filter(Boolean),canCompare=Array.isArray(bank)&&bank.length===3&&bank.every(safe);
  const n=canCompare?costs.filter(p=>p.every((v,i)=>v<=bank[i])).length:null;
  return {kind:"actions",text:"本頁 "+actions.length+" 個原生指令"+(n===null||!costs.length?"":" · "+n+"/"+costs.length+" 項已知價格資源足夠")+"；隊列以原生回報為準",id:row.id};
 }
 return {kind:"unknown",text:"目前未見原生情境指令；隊列未提供",id:row.id};
}
const E=(tag,cls,txt)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e;};
const text=(e,v)=>{v=String(v);if(e.textContent!==v)e.textContent=v;};
const button=(cls,label)=>{const b=E("button",cls,label);b.type="button";return b;};
const CSS=`
.vc-production-filters-r11{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;margin:5px 0}
.vc-production-filters-r11 button{min-width:44px;min-height:44px;display:grid;place-content:center;text-align:center;gap:3px;touch-action:manipulation;background:#182c27;color:#d4e2cf;border:1px solid #6e826d;border-radius:4px;font:700 11px/1.15 system-ui,sans-serif}
.vc-production-filters-r11 button[aria-pressed=true]{background:#453e29;border-color:#dbc18a;color:#fff0bf}
.vc-production-filters-r11 button small{font-size:10px;font-weight:500}
.vc-econ-site-row.vc-production-row-r11{border-left:3px solid #9cb68b;min-height:48px;padding:4px;grid-template-columns:minmax(0,1fr) auto}
.vc-production-row-r11[data-complete=false]{border-left-color:#d8b578}
.vc-production-row-r11[data-selected=true]{border-color:#e8cf8a;background:#3d3d2b}
.vc-production-row-r11 button{min-width:56px;min-height:44px;touch-action:manipulation}
.vc-production-row-r11 .vc-production-status-r11{font:500 10px/1.2 system-ui,sans-serif;color:#c8d6bf}
.vc-production-guide-r11{position:absolute;inset:0;pointer-events:none;z-index:5;overflow:hidden}
.vc-production-anchor-r11{position:absolute;transform:translate(-50%,-50%);width:30px;height:30px;border-radius:4px;border:2px solid #ffd990;box-shadow:0 0 0 3px #7b652d77;color:#fff2c4;text-align:center;pointer-events:none}
.vc-production-anchor-r11 span{position:absolute;bottom:calc(100% + 9px);left:50%;transform:translateX(-50%);white-space:nowrap;background:#24382de8;padding:4px 7px;border:1px solid #e3c980;border-radius:3px;font:700 11px/1.15 system-ui,sans-serif;box-shadow:0 2px 4px #0007}
.vc-production-anchor-r11 span:after{content:"";width:0;height:0;position:absolute;bottom:-7px;left:calc(50% - 5px);border-top:7px solid #e3c980;border-left:5px solid transparent;border-right:5px solid transparent}
.vc-production-handoff-r11{margin:3px 0 0;color:#eed29a;font:700 10px/1.18 system-ui,sans-serif;overflow-wrap:anywhere}
.vc-production-guide-r11[hidden],.vc-production-handoff-r11[hidden]{display:none!important}
`;
export function mountProductionNavigator({host,siteList,siteEmpty,getShown,getCurrent,ready,sameView,onFocus}){
 const style=E("style",null,CSS);host.append(style);
 const filters=E("div","vc-production-filters-r11");siteList.before(filters);
 filters.setAttribute("role","group");filters.setAttribute("aria-label","可見設施分類");
 const choices=[["all","全部"],["military","軍事"],["construction","在建"]],bs=new Map(),rowMap=new Map();
 const layer=E("div","vc-production-guide-r11"),anchor=E("div","vc-production-anchor-r11"),label=E("span");anchor.append(label);layer.append(anchor);layer.setAttribute("aria-hidden","true");layer.hidden=true;host.append(layer);
 let filter="all",opened=false,shown=null,receipt=null,all=[],target=null;
 const fits=(row,key)=>key==="all"||key==="military"&&row.military||key==="construction"&&!row.done;
 function clearGuide(){target=null;layer.hidden=true;delete layer.dataset.actualProductionSiteId;}
 function updateFilters(){
  for(const [key,b] of bs){b.button.setAttribute("aria-pressed",String(key===filter));text(b.count,all.filter(a=>fits(a,key)).length+" 處");}
 }
 for(const [key,word] of choices){const b=button("",word),count=E("small");b.append(count);b.dataset.productionFilter=key;bs.set(key,{button:b,count});filters.append(b);b.addEventListener("click",e=>{if(!e.isTrusted||!opened||!ready())return;filter=key;updateFilters();render();});}
 function locate(id,e){
  if(!e.isTrusted||!opened||!ready()||!sameView())return;
  const q=productionFocus(getShown(),receipt,getCurrent(),id);
  if(!q){text(siteEmpty,"設施位置或畫面已更新，沒有移動鏡頭；請再點定位。");siteEmpty.hidden=false;return;}
  target={...q};onFocus(q);
 }
 function render(){
  if(!opened)return;updateFilters();
  const desired=all.filter(a=>fits(a,filter)),ids=new Set(desired.map(a=>a.id));
  for(const [id,row] of rowMap)if(!ids.has(id)){row.el.remove();rowMap.delete(id);}
  let at=siteList.firstChild;
  for(const a of desired){
   let r=rowMap.get(a.id);
   if(!r){
    const el=E("div","vc-econ-site-row vc-production-row-r11"),copy=E("div","vc-econ-site-copy"),title=E("strong"),status=E("small","vc-production-status-r11"),milestones=E("div","vc-econ-site-milestones"),steps=["I","II","III","IV"].map((lab,i)=>{const n=E("span",null,lab);n.title="原生工程階段 "+(i+1);milestones.append(n);return n;}),b=button("vc-economy-focus","定位");
    el.dataset.nativeSiteId=String(a.id);copy.append(title,status,milestones);el.append(copy,b);b.addEventListener("click",e=>locate(a.id,e));r={el,title,status,milestones,steps,b};rowMap.set(a.id,r);
   }
   if(r.el!==at)siteList.insertBefore(r.el,at);at=r.el.nextSibling;
   r.el.dataset.complete=String(a.done);r.el.dataset.selected=String(a.selected);
   text(r.title,a.name+" #"+a.id+(a.selected?" · 已選":""));
   text(r.status,a.done?(a.military?"已完成 · 軍事設施":"已完成 · 設施"):(a.halted?"原生暫停工程":a.phase===null?"未完成 · 階段未提供":"已付工程 · 階段 "+(a.phase+1)+"/4")+(a.rendered?"":" · 未核實場上定位"));
   r.milestones.hidden=a.done||a.phase===null;
   r.milestones.setAttribute("aria-label",a.phase===null?"":"原生工程階段 "+(a.phase+1)+"/4");
   r.steps.forEach((p,i)=>{p.classList.toggle("vc-econ-site-past",a.phase!==null&&i<a.phase);p.classList.toggle("vc-econ-site-now",i===a.phase);});
   r.b.disabled=!a.rendered||a.selected||!ready();r.b.setAttribute("aria-label","定位 "+a.name+" #"+a.id+"，僅移動鏡頭");
  }
  siteEmpty.hidden=!!desired.length;text(siteEmpty,all.length?"此分類暫時沒有可見設施。":"目前未見設施；主城另在戰術地圖顯示。");
 }
 function drawGuide(s,r){
  if(!target)return;
  if(s?.session!==target.session||!active(s)||s.tick<target.tick||s.tick-target.tick>100){clearGuide();return;}
  const a=all.find(x=>x.id===target.id&&x.kind===target.kind&&equal(x.cell,target.cell));if(!a||a.selected){clearGuide();return;}
  const q=productionGuidePoint(s,r,target.id),canvas=host.querySelector("canvas.vc-world");
  if(!q||!canvas){layer.hidden=true;return;}
  const cb=canvas.getBoundingClientRect(),hb=host.getBoundingClientRect(),[x,y,w,h]=s.view.logical_rect;
  if(cb.width<=0||cb.height<=0||w<=0||h<=0){layer.hidden=true;return;}
  const cx=cb.left+(q.point[0]-x)*cb.width/w,cy=cb.top+(q.point[1]-y)*cb.height/h;
  // Existing UI or an overlay takes precedence; never display a guide behind it.
  if(document.elementFromPoint(cx,cy)!==canvas||cy-cb.top<46||cx-cb.left<54||cb.right-cx<54){layer.hidden=true;return;}
  const labelHit=document.elementFromPoint(cx,cy-32);
  if(labelHit!==canvas){layer.hidden=true;return;}
  anchor.style.left=(cx-hb.left)+"px";anchor.style.top=(cy-hb.top)+"px";text(label,a.name+" #"+a.id+" · 點模型選取");layer.dataset.actualProductionSiteId=String(a.id);layer.hidden=false;
 }
 return {setOpen(v){opened=!!v;if(opened){clearGuide();render();}else layer.hidden=true;},render,clearGuide,
  sync(s,r,renderReady){if(shown?.session!==s?.session){clearGuide();filter="all";}shown=s;receipt=r;all=renderReady?productionRows(s,r):[];if(!renderReady)clearGuide();else drawGuide(s,r);render();},
  dispose(){clearGuide();filters.remove();layer.remove();style.remove();siteList.replaceChildren();rowMap.clear();}
 };
}
export function mountProductionHandoff({host,inspectorText,before}){
 const el=E("p","vc-production-handoff-r11");el.hidden=true;inspectorText.insertBefore(el,before);
 return {sync(s,r,ready){const q=ready?selectedProductionHandoff(s,r):null;el.hidden=!q;if(q){text(el,q.text);el.dataset.productionAction=q.kind;el.dataset.productionSiteId=String(q.id);}else{delete el.dataset.productionAction;delete el.dataset.productionSiteId;}},hide(){el.hidden=true;},dispose(){el.remove();}};
}
'''
