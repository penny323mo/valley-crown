"""R7 real visible worker register and bounded, explicit camera-only focus.
No native command token, selection, payment or model mutation fabricated.
Use exact R6 ledger as base, install additive named modules only."""
from pathlib import Path
MOD="runtime/compatibility-worker-register-r7.mjs"
LEDGER="runtime/compatibility-economy-ledger-r7.mjs"
JS=r'''
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent,nativeCellPan} from "./compatibility-native-map-topology-r6.mjs";
const LABELS={idle:"待命",gather:"採集",build:"建造",depot_build:"建造",repair:"修復",move:"移動"};
const RES=["糧食","木材","鐵礦"];
const finite=Number.isFinite,integer=Number.isSafeInteger;
const pos=v=>Array.isArray(v)&&v.length===3&&v.every(finite);
const samePosition=(a,b)=>pos(a)&&pos(b)&&a.every((x,i)=>Math.abs(x-b[i])<=1e-4);
const validCell=c=>Array.isArray(c)&&c.length===2&&c.every(integer);
const actualWorker=(s,a)=>a?.kind==="worker"&&a.seat===s.seat&&integer(a.id)&&a.id>=0&&finite(a.hp)&&a.hp>0&&typeof a.mode==="string"&&pos(a.world)&&validCell(a.cell)&&mapCellCurrent(s.terrain,a.cell);
const active=s=>!!(s?.active&&s.input_allowed&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&Array.isArray(s.hud.selected)&&Array.isArray(s.actors)&&mapCapability(s).ready);
const receiptOkay=(s,r)=>r?.status==="PRIVATE_PLAYABLE_RENDERER_RESEARCH"&&r.session===s.session&&r.sequence===s.sequence&&Array.isArray(r.missing)&&r.missing.length===0&&Array.isArray(r.actors);
function uniqueMap(list){const out=new Map,duplicates=new Set;for(const a of list){if(out.has(a.id))duplicates.add(a.id);out.set(a.id,a);}for(const id of duplicates)out.delete(id);return out;}
export function visibleWorkerRegister(s,r){
 if(!active(s)||!receiptOkay(s,r))return [];
 const drawn=uniqueMap(r.actors),actors=uniqueMap(s.actors),out=[];
 for(const a of actors.values()){
  if(!actualWorker(s,a))continue;const d=drawn.get(a.id);
  if(!d||d.kind!==a.kind||d.team!==a.team||!samePosition(a.world,d.position))continue;
  out.push({id:a.id,team:a.team,mode:a.mode,hp:a.hp,cell:[...a.cell],world:[...a.world],picked:a.selected===true&&s.hud.selected.includes(a.id),cargo:a.has_cargo===true&&integer(a.cargo_amount)&&a.cargo_amount>0&&integer(a.cargo_material)&&RES[a.cargo_material]?{amount:a.cargo_amount,material:a.cargo_material}:null,empty:a.has_cargo===false&&a.cargo_amount===0});
 }
 return out.sort((a,b)=>Number(b.mode==="idle")-Number(a.mode==="idle")||a.id-b.id);
}
export function focusVisibleWorker(shown,receipt,now,id){
 if(!active(shown)||!active(now)||shown.session!==now.session||shown.seat!==now.seat||!integer(id)||mapCapability(shown).count!==mapCapability(now).count)return null;
 const prior=visibleWorkerRegister(shown,receipt).find(a=>a.id===id);const a=uniqueMap(now.actors).get(id);
 if(!prior||!actualWorker(now,a)||a.team!==prior.team)return null;
 // Reject a stale row that has moved out of the cell shown by the list.
 // Unlike a moving tap correction, no aiming at an unrendered future cell.
 if(a.cell[0]!==prior.cell[0]||a.cell[1]!==prior.cell[1])return null;
 const pan=nativeCellPan(now,a.cell);return pan?{id,pan,session:now.session,tick:now.tick}:null;
}
export function workerGuidePoint(s,r,id){
 const a=visibleWorkerRegister(s,r).find(a=>a.id===id);
 if(!a||a.picked)return null;
 const p=project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]),[x,y,w,h]=s.view.logical_rect;
 if(!p.every(finite)||p[0]<x||p[0]>=x+w||p[1]<y||p[1]>=y+h)return null;
 const rects=[...(s.hud.world_input_exclusions??[]),...(s.hud.commands??[]).map(q=>q.rect)];
 if(rects.some(b=>Array.isArray(b)&&b.length===4&&p[0]>=b[0]&&p[0]<b[0]+b[2]&&p[1]>=b[1]&&p[1]<b[1]+b[3]))return null;
 return p;
}
const node=(tag,cl,s)=>{const e=document.createElement(tag);if(cl)e.className=cl;if(s!==undefined)e.textContent=s;return e;};
const text=(e,s)=>{if(e.textContent!==s)e.textContent=s;};
const setHidden=(e,v)=>{if(e.hidden!==v)e.hidden=v;};
const button=(cl,label)=>{const e=node("button",cl,label);e.type="button";return e;};
const CSS=`
.vc-econ-worker-register-r7{margin:6px 0 8px;padding:0 0 6px;border-bottom:1px solid #aa95624d}
.vc-econ-worker-open-r7{width:100%;text-align:left;min-height:44px;display:flex;justify-content:space-between;align-items:center;gap:6px;font:700 12px/1.25 system-ui,sans-serif;color:#f8e4bc;background:#1f392d;border:1px solid #8e9e70;border-radius:4px;padding:4px 10px;touch-action:manipulation}
.vc-econ-worker-open-r7 small{color:#d9cfad;font-weight:500;white-space:nowrap}
.vc-econ-worker-body-r7[hidden],.vc-econ-worker-empty-r7[hidden],.vc-worker-guide-r7[hidden]{display:none!important}
.vc-econ-worker-filters-r7{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px;margin:5px 0}
.vc-econ-worker-filters-r7 button{min-height:44px;border:1px solid #6b7d6b;background:#172b26;color:#e3dbbf;font:700 11px system-ui,sans-serif;border-radius:3px;touch-action:manipulation}
.vc-econ-worker-filters-r7 button[aria-pressed=true]{background:#334c34;border-color:#d5bd82;color:#fff0bd}
.vc-econ-worker-list-r7{display:grid;gap:3px}
.vc-econ-worker-row-r7{display:grid;grid-template-columns:22px minmax(0,1fr) auto;gap:6px;align-items:center;padding:3px 4px;border:1px solid #78805b66;background:linear-gradient(120deg,#192f29,#24382c);border-left:3px solid #7eaf71}
.vc-econ-worker-row-r7[data-mode="idle"]{border-left-color:#ecc680;background:#3d3928}
.vc-econ-worker-row-r7[data-selected=true]{border-color:#e5c47b;box-shadow:inset 0 0 0 1px #d9b86b55}
.vc-econ-worker-symbol-r7{display:grid;place-items:center;font-size:18px;color:#d3bd85}
.vc-econ-worker-text-r7{display:grid;min-width:0;gap:2px}
.vc-econ-worker-text-r7 strong{font-size:12px;color:#f4e1ac}
.vc-econ-worker-text-r7 small{font-size:10px;color:#cbd3b9;overflow-wrap:anywhere}
.vc-econ-worker-row-r7 button{min-width:54px;min-height:44px}
.vc-worker-guide-r7{position:absolute;inset:0;z-index:5;pointer-events:none;overflow:hidden}
.vc-worker-guide-anchor-r7{position:absolute;pointer-events:none;transform:translate(-50%,-100%);color:#fff4cb;font:700 11px/1.2 system-ui,sans-serif;text-align:center;white-space:nowrap;text-shadow:0 2px 2px #111}
.vc-worker-guide-anchor-r7 span{display:block;background:#243e2de8;padding:4px 7px;border:1px solid #edca75;border-radius:3px;box-shadow:0 2px 5px #0008}
.vc-worker-guide-anchor-r7 i{display:block;width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;border-top:8px solid #edca75;margin:0 auto}
`;
export function mountWorkerRegister({host,container,getShown,getCurrent,ready,sameView,onLocate}){
 const style=node("style");style.textContent=CSS;host.append(style);
 const section=node("section","vc-econ-worker-register-r7"),open=button("vc-econ-worker-open-r7","村民名冊"),count=node("small");open.append(count);open.setAttribute("aria-expanded","false");
 const body=node("div","vc-econ-worker-body-r7"),filters=node("div","vc-econ-worker-filters-r7"),list=node("div","vc-econ-worker-list-r7"),empty=node("p","vc-econ-note vc-econ-worker-empty-r7","沒有符合條件的可見村民。"),note=node("p","vc-econ-note","定位只移動鏡頭；在戰場直接點村民模型選取，再下達原生建造或採集指令。");body.hidden=true;
 const choices=[["all","全部"],["idle","待命"],["empty","空手"]],buttons=new Map;let filter="all",displayed=null,receipt=null,rows=new Map,all=[],target=null;
 for(const [key,label] of choices){const b=button("",label);b.dataset.workerFilter=key;b.setAttribute("aria-pressed",String(key===filter));buttons.set(key,b);filters.append(b);b.addEventListener("click",e=>{if(!e.isTrusted)return;filter=key;for(const [k,bt] of buttons)bt.setAttribute("aria-pressed",String(k===key));renderList();});}
 body.append(filters,list,empty,note);section.append(open,body);container.append(section);
 const layer=node("div","vc-worker-guide-r7"),anchor=node("div","vc-worker-guide-anchor-r7"),label=node("span"),arrow=node("i");layer.setAttribute("aria-hidden","true");anchor.append(label,arrow);layer.append(anchor);host.append(layer);layer.hidden=true;
 function clearGuide(){target=null;layer.hidden=true;delete layer.dataset.actualWorkerGuideId;}
 function setOpen(v){body.hidden=!v;open.setAttribute("aria-expanded",String(v));if(v)renderList();}
 open.addEventListener("click",e=>{if(e.isTrusted&&!open.disabled)setOpen(body.hidden);});
 function locate(id,e){
  if(!e.isTrusted||!ready()||!sameView()||body.hidden)return;const q=focusVisibleWorker(getShown(),receipt,getCurrent(),id);
  if(!q){text(note,"村民位置已更新，沒有發出指令；請再點定位。");return;}
  target={id:q.id,session:q.session,tick:q.tick};onLocate(q,"worker");setOpen(false);
 }
 function renderList(){
  if(body.hidden)return;
  const desired=all.filter(a=>filter==="all"||filter==="idle"&&a.mode==="idle"||filter==="empty"&&a.empty);
  const keep=new Set(desired.map(a=>a.id));for(const [id,r] of rows)if(!keep.has(id)){r.row.remove();rows.delete(id);}
  let at=list.firstChild;
  for(const a of desired){
   let r=rows.get(a.id);
   if(!r){const row=node("div","vc-econ-worker-row-r7"),symbol=node("span","vc-econ-worker-symbol-r7","◆"),copy=node("div","vc-econ-worker-text-r7"),name=node("strong"),detail=node("small"),loc=button("vc-economy-focus","定位");symbol.setAttribute("aria-hidden","true");row.dataset.nativeWorkerId=String(a.id);loc.setAttribute("aria-label","定位村民 #"+a.id);copy.append(name,detail);row.append(symbol,copy,loc);loc.addEventListener("click",e=>locate(a.id,e));r={row,name,detail,loc};rows.set(a.id,r);}
   if(r.row!==at)list.insertBefore(r.row,at);at=r.row.nextSibling;
   r.row.dataset.mode=a.mode;r.row.dataset.selected=String(a.picked);
   text(r.name,"村民 #"+a.id+(a.picked?" · 已選":""));text(r.detail,(LABELS[a.mode]??"其他")+" · 生命 "+a.hp+(a.cargo?" · "+RES[a.cargo.material]+" "+a.cargo.amount:a.empty?" · 空手":""));r.loc.disabled=!ready();
  }
  setHidden(empty,desired.length!==0);text(note,"定位只移動鏡頭；在戰場直接點村民模型選取，再下達原生建造或採集指令。");
 }
 function drawGuide(s,r){
  if(!target)return;const alive=s?.session===target.session&&integer(s.tick)&&s.tick>=target.tick&&s.tick-target.tick<=100&&all.some(a=>a.id===target.id&&!a.picked);
  if(!alive){clearGuide();return;}
  const p=workerGuidePoint(s,r,target.id),canvas=host.querySelector("canvas.vc-world");
  if(!p||!canvas){layer.hidden=true;return;}const b=canvas.getBoundingClientRect(),h=host.getBoundingClientRect(),[x,y,w,hh]=s.view.logical_rect;
  if(b.width<=0||b.height<=0||w<=0||hh<=0){layer.hidden=true;return;}
  const cx=b.left-h.left+(p[0]-x)*b.width/w,cy=b.top-h.top+(p[1]-y)*b.height/h;
  anchor.style.left=cx+"px";anchor.style.top=cy+"px";text(label,"村民 #"+target.id+" · 點模型");layer.dataset.actualWorkerGuideId=String(target.id);layer.hidden=false;
 }
 return {sync(s,r,renderReady){
  if(displayed?.session!==s?.session){setOpen(false);clearGuide();filter="all";for(const [k,b] of buttons)b.setAttribute("aria-pressed",String(k===filter));}
  displayed=s;receipt=r;all=renderReady?visibleWorkerRegister(s,r):[];open.disabled=!renderReady||!all.length;
  text(count,all.length+" 可見 · "+all.filter(a=>a.mode==="idle").length+" 待命");
  if(!renderReady){setOpen(false);clearGuide();}else renderList();drawGuide(s,r);
 },close(){setOpen(false);clearGuide();},dispose(){section.remove();layer.remove();style.remove();}};
}
'''
def once(s,a,b):
 if s.count(a)!=1: raise ValueError("R7 worker exact anchor "+a[:120])
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'./compatibility-economy-ledger-r6.mjs','./compatibility-economy-ledger-r7.mjs')
 return once(s,'economy.sync(s,renderReady());vals.forEach','economy.sync(s,renderReady(),r);vals.forEach')
def transform_ledger(s):
 s='import {mountWorkerRegister} from "./compatibility-worker-register-r7.mjs";\n'+s
 # Own register inserted immediately after existing native-mode counts and focus rail.
 s=once(s,'const buildingLine=node','const workerContainer=node("div","vc-econ-worker-container-r7");\n const buildingLine=node')
 s=once(s,'panel.append(modeTitle,modeGrid,focusRail,buildingLine','panel.append(modeTitle,modeGrid,focusRail,workerContainer,buildingLine')
 s=once(s,'const siteRows=new Map();','const workerRegister=mountWorkerRegister({host,container:workerContainer,getShown,getCurrent,ready,sameView,onLocate(q,kind){onFocus(q,kind);setOpen(false);}});\n const siteRows=new Map();')
 s=once(s,'function sync(s,renderReady){\n  const q=deriveEconomy(s);','function sync(s,renderReady,renderReceipt){\n  workerRegister.sync(s,renderReceipt,renderReady);\n  const q=deriveEconomy(s);')
 return once(s,'return {sync,close:()=>setOpen(false),dispose(){toggle.remove();panel.remove();}};','return {sync,close(){setOpen(false);workerRegister.close();},dispose(){workerRegister.dispose();toggle.remove();panel.remove();}};')
def overlay(p):
 p=Path(p)
 return {MOD:JS.encode(),LEDGER:transform_ledger((p/'runtime/compatibility-economy-ledger-r6.mjs').read_text()).encode()}
