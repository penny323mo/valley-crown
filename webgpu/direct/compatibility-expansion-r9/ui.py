"""R9 evidence-backed treasury/army desk and responsive top command rail."""
from pathlib import Path
MODULE='runtime/compatibility-field-desk-r9.mjs'
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R9 UI exact anchor '+a[:130])
    return s.replace(a,b,1)
def transform_console(s):
    s=once(s,'import {mountNativeCommandDesk,commandDeckContext,commandFunding}','import {mountFieldDesk,updateReserveRail} from "./compatibility-field-desk-r9.mjs";\nimport {mountNativeCommandDesk,commandDeckContext,commandFunding}')
    s=once(s,'const top=make("header","vc-top"),resources=make("div","vc-resources"),vals=[];','const top=make("header","vc-top"),resources=make("div","vc-resources"),vals=[],cargoVals=[];host.classList.add("vc-field-desk-r9");')
    s=once(s,'box.append(svg(k),title,v);resources.append(box);vals.push(v);','const cargo=make("span","vc-r9-cargo","運送 —");box.append(svg(k),title,v,cargo);resources.append(box);vals.push(v);cargoVals.push(cargo);')
    s=once(s,'const campaign=mountCampaignGuide({host,phase,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture});','const campaign=mountCampaignGuide({host,phase,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture});\n const field=mountFieldDesk({host,top,before:top.querySelector(".vc-top-spacer"),getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,sameView:sameVisibleCamera,resetGesture,closeOther(){campaign.hide();economy.close();atlas.hide();intelligence.hide();},onLocate(q){const rid=client.camera(q.pan,1);onGesture({type:"r9-army-locate",request_id:rid,actor_id:q.id,kind:q.kind,pan:q.pan});}});')
    s=once(s,'economy.sync(s,renderReady(),r);vals.forEach((v,i)=>setStableText(v,String(s.hud.bank[i])));','economy.sync(s,renderReady(),r);field.sync(s,renderReady());updateReserveRail(s,renderReady(),vals,cargoVals);')
    s=once(s,'if(!s?.active){commandDesk.clear();intelligence.hide();campaign.hide();atlas.hide();economy.sync(s,false);','if(!s?.active){field.hide();commandDesk.clear();intelligence.hide();campaign.hide();atlas.hide();economy.sync(s,false);')
    s=once(s,'hide(){commandDesk.clear();intelligence.hide();','hide(){field.hide();commandDesk.clear();intelligence.hide();')
    s=once(s,'dispose(){commandDesk.dispose();intelligence.dispose();','dispose(){field.dispose();commandDesk.dispose();intelligence.dispose();')
    return s
def overlay(p):
    return {MODULE:JS.encode('utf8')}
JS=r'''
import {mapCapability,mapCellCurrent,nativeCellPan,nearestCurrentRow} from "./compatibility-native-map-topology-r6.mjs";
const kinds=Object.freeze([["worker","村民"],["spear","長矛兵"],["bow","弓箭手"],["horse","騎兵"],["armor","重甲兵"],["guardian","護盾兵"],["ram","攻城槌"]]);
const names=new Map(kinds),isCount=x=>Number.isSafeInteger(x)&&x>=0;
const forms=n=>String(n);
function validActor(s,a){
 return a&&isCount(a.id)&&isCount(a.seat)&&Number.isSafeInteger(a.team)&&typeof a.kind==="string"&&a.kind.length>0&&a.kind.length<=48&&Number.isFinite(a.hp)&&a.hp>0&&a.cell?.length===2&&a.cell.every(Number.isSafeInteger)&&mapCellCurrent(s.terrain,a.cell);
}
function active(s){return !!(s?.active&&mapCapability(s).ready&&s.hud?.lifecycle_state==="battle"&&Array.isArray(s.actors)&&Array.isArray(s.hud.selected)&&Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(isCount));}
// All estimates use unique, currently visible actors and explicit cargo receipts.
// The cargo register does not affect spendable funds or claim future deposits.
export function fieldSummary(s){
 if(!active(s))return null;
 const valid=s.actors.filter(a=>validActor(s,a)),counts=new Map();
 for(const a of valid)counts.set(a.id,(counts.get(a.id)??0)+1);
 if([...counts.values()].some(n=>n!==1))return null;
 const own=valid.filter(a=>a.seat===s.seat),teams=new Set(own.map(a=>a.team));
 const keep=(s.keeps??[]).find(a=>a.id===s.seat&&a.alive===true&&Number.isSafeInteger(a.team)&&a.cell?.length===2&&mapCellCurrent(s.terrain,a.cell));
 if(keep)teams.add(keep.team);
 if(teams.size>1)return null;
 const team=teams.size===1?[...teams][0]:null;
 const enemy=team===null?null:valid.filter(a=>a.team!==team);
 const allies=team===null?null:valid.filter(a=>a.seat!==s.seat&&a.team===team);
 const selected=new Set(s.hud.selected),cargo=[0,0,0];
 for(const a of own)if(a.kind==="worker"&&a.has_cargo===true&&isCount(a.cargo_amount)&&isCount(a.cargo_material)&&a.cargo_material<3)cargo[a.cargo_material]+=a.cargo_amount;
 const rows=kinds.map(([key,label])=>{
  const list=own.filter(a=>a.kind===key);
  const marked=list.filter(a=>a.selected===true&&selected.has(a.id)).length;
  const idle=list.filter(a=>a.mode==="idle").length;
  return {key,label,count:list.length,idle,selected:marked};
 }).filter(r=>r.count>0);
 const unknown=own.filter(a=>!names.has(a.kind));
 if(unknown.length)rows.push({key:"other",label:"其他單位",count:unknown.length,idle:unknown.filter(a=>a.mode==="idle").length,selected:unknown.filter(a=>a.selected===true&&selected.has(a.id)).length});
 return {own,enemy,allies,team,cargo,bank:s.hud.bank.slice(),rows,selectedIds:own.filter(a=>a.selected===true&&selected.has(a.id)).map(a=>a.id),workers:own.filter(a=>a.kind==="worker").length,military:own.filter(a=>a.kind!=="worker").length,selected:own.filter(a=>a.selected===true&&selected.has(a.id)).length};
}
function text(el,t){const n=String(t);if(el.textContent!==n)el.textContent=n;}
function E(tag,cl,t){const el=document.createElement(tag);if(cl)el.className=cl;if(t!==undefined)text(el,t);return el;}
function B(cl,t){const b=E("button",cl,t);b.type="button";return b;}
export function updateReserveRail(s,ready,vals,cargos){
 const q=ready?fieldSummary(s):null;
 const bank=s?.hud?.bank;
 for(let i=0;i<3;i++){
  const v=Array.isArray(bank)&&isCount(bank[i])?forms(bank[i]):"—";
  text(vals[i],v);
  const n=q?q.cargo[i]:null;
  text(cargos[i],n===null?"運送 —":"運送 "+forms(n));
  cargos[i].classList.toggle("vc-r9-loaded",n!==null&&n>0);
  cargos[i].setAttribute("aria-label",n===null?"運送量未核實":"可見村民攜帶 "+forms(n)+"，尚未入庫");
 }
}
function eligible(s){return active(s)&&s.input_allowed===true&&!s.hud.pending;}
function targets(q,key){
 if(key==="enemy")return q.enemy??[];
 if(key==="allied")return q.allies??[];
 if(key==="selected")return q.own.filter(a=>q.selectedIds.includes(a.id));
 if(key==="other")return q.own.filter(a=>!names.has(a.kind));
 return q.own.filter(a=>a.kind===key);
}
export function locateFieldActor(shown,live,key){
 if(!eligible(shown)||!eligible(live)||shown.session!==live.session)return null;
 const a=fieldSummary(shown),b=fieldSummary(live);if(!a||!b||a.team!==b.team)return null;
 const before=targets(a,key),now=targets(b,key),ids=new Map(before.map(v=>[v.id,v]));
 // Match a real currently visible ID and same kind/team/seat, then use its live coordinates,
 // never move the actor or reveal fog. Button locates a class, not a fixed stale point.
 const picked=nearestCurrentRow(live,now.filter(v=>{const prev=ids.get(v.id);return prev&&prev.kind===v.kind&&prev.seat===v.seat&&prev.team===v.team;}));
 if(!picked)return null;
 const pan=nativeCellPan(live,picked.cell);if(!pan||pan.length!==2||!pan.every(Number.isFinite))return null;
 return {id:picked.id,kind:picked.kind,cell:picked.cell.slice(),pan};
}
const CSS=`
.vc-field-desk-r9 .vc-top{align-items:stretch;gap:5px}
.vc-field-desk-r9 .vc-resources{padding:3px 4px;min-height:48px;gap:0}
.vc-field-desk-r9 .vc-resource{grid-template-columns:24px minmax(0,1fr);grid-template-rows:10px 20px 11px;column-gap:5px;row-gap:1px;min-width:75px;padding:2px 7px}
.vc-field-desk-r9 .vc-resource svg{grid-row:1/4;align-self:center;width:24px;height:24px;padding:2px}
.vc-field-desk-r9 .vc-resource small{font-size:9px;line-height:10px;letter-spacing:.04em}
.vc-field-desk-r9 .vc-resource strong{font-size:20px;line-height:20px}
.vc-field-desk-r9 .vc-r9-cargo{grid-column:2;color:#93aa9b;white-space:nowrap;font:600 9px/11px system-ui,sans-serif;font-variant-numeric:tabular-nums}
.vc-field-desk-r9 .vc-r9-cargo.vc-r9-loaded{color:#cae3a6}
.vc-field-desk-r9 .vc-r9-field-launch{pointer-events:auto;min-width:58px;min-height:44px;flex:0 0 auto;display:grid;grid-template-columns:21px auto;grid-template-rows:1fr 1fr;place-content:center;gap:1px 4px;padding:3px 5px;border:1px solid #b79a58;background:linear-gradient(170deg,#425047,#1b2827 75%);box-shadow:inset 0 0 0 2px #14201f,0 3px 6px #0007;color:#fae6bd;text-align:left}
.vc-r9-field-launch .vc-r9-emblem{grid-row:1/3;align-self:center;width:20px;height:23px;display:grid;place-items:center;clip-path:polygon(0 0,100% 0,100% 65%,50% 100%,0 65%);background:linear-gradient(135deg,#e5cb89,#99733f);color:#20302b;font-size:15px;font-weight:900}
.vc-r9-field-launch b{font-size:11px;line-height:12px}.vc-r9-field-launch small{font-size:9px;color:#cbd3c0;white-space:nowrap}.vc-r9-field-launch[data-threat="yes"] small{color:#ffd4ab;font-weight:800}
.vc-field-desk-r9 .vc-message{top:var(--vc-r9-top-bottom,58px)}
.vc-field-desk-r9 .vc-economy-ledger{top:var(--vc-r9-top-bottom,58px);max-height:calc(100% - var(--vc-r9-top-bottom,58px) - max(8px,env(safe-area-inset-bottom)))}
.vc-field-desk-r9 .vc-r9-field-shade{position:absolute;inset:0;z-index:89;pointer-events:auto;display:grid;place-items:center;background:#091413de;padding:max(6px,env(safe-area-inset-top)) max(6px,env(safe-area-inset-right)) max(6px,env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));touch-action:pan-y;box-sizing:border-box}
.vc-r9-field-sheet{width:min(620px,100%);max-height:100%;overflow:auto;display:grid;gap:8px;padding:10px 12px 12px;background:linear-gradient(155deg,#354338,#172a26 58%,#101d1c);border:1px solid #c9a86a;outline:1px solid #796548;outline-offset:-5px;border-radius:8px;box-shadow:0 10px 35px #000b;color:#e8dfc5;overscroll-behavior:contain}
.vc-r9-field-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.vc-r9-field-head small{color:#c9ac72;font-size:10px;letter-spacing:.1em;font-weight:750}.vc-r9-field-head h2{margin:2px 0;font:700 20px/1.1 Georgia,serif;letter-spacing:.07em;color:#f9e2a8}
.vc-r9-field-sheet .vc-r9-close{padding:5px 14px;min-height:44px;min-width:64px}
.vc-r9-field-summary{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}
.vc-r9-stat{padding:5px;min-width:0;display:grid;gap:2px;text-align:center;border:1px solid #89754a7a;background:#0e1a198a}
.vc-r9-stat small{font-size:10px;color:#c7d0ba}.vc-r9-stat strong{font-size:23px;font-variant-numeric:tabular-nums;color:#f5d99c;line-height:1}
.vc-r9-orders{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:5px}
.vc-r9-role{display:grid;grid-template-columns:1fr auto;align-items:center;gap:6px;border:1px solid #9c8757;background:linear-gradient(130deg,#425047,#1a302b);padding:5px 7px;min-height:52px;text-align:left}
.vc-r9-role .vc-r9-role-data{display:grid;gap:3px;min-width:0}.vc-r9-role strong{color:#f7dfad;font-size:12px;overflow-wrap:anywhere}.vc-r9-role small{font-size:10px;color:#cbd2bf}.vc-r9-role .vc-r9-compass{color:#e7d1a0;font-size:17px}.vc-r9-sheet-note{margin:0;color:#c6cdba;font-size:10px;line-height:1.3}
@media(max-width:660px){.vc-field-desk-r9 .vc-top{gap:3px}.vc-field-desk-r9 .vc-resources{padding:3px 2px;min-height:46px}.vc-field-desk-r9 .vc-resource{min-width:53px;padding:1px 2px;grid-template-columns:17px minmax(0,1fr);grid-template-rows:9px 16px 10px;column-gap:3px}.vc-field-desk-r9 .vc-resource svg{width:17px;height:17px;padding:1px}.vc-field-desk-r9 .vc-resource strong{font-size:16px;line-height:16px}.vc-field-desk-r9 .vc-resource small{font-size:9px;line-height:9px}.vc-field-desk-r9 .vc-r9-cargo{font-size:8px;line-height:10px}.vc-field-desk-r9 .vc-r9-field-launch{min-width:46px;grid-template-columns:auto;padding:2px 4px;text-align:center}.vc-r9-field-launch .vc-r9-emblem{display:none}.vc-r9-field-launch small{font-size:8px}.vc-r9-field-sheet{padding:8px;gap:6px}.vc-r9-field-head h2{font-size:17px}.vc-r9-stat strong{font-size:20px}.vc-r9-orders{grid-template-columns:repeat(auto-fit,minmax(115px,1fr))}}
@media(orientation:portrait){.vc-field-desk-r9 .vc-top{flex-wrap:wrap}.vc-field-desk-r9 .vc-top-spacer{display:none}.vc-field-desk-r9 .vc-lifetop{margin-left:auto;max-width:none}.vc-r9-orders{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:370px){.vc-field-desk-r9 .vc-top{gap:2px}.vc-field-desk-r9 .vc-resource{min-width:50px}.vc-field-desk-r9 .vc-lifetop{gap:2px}.vc-field-desk-r9 .vc-r9-field-launch{min-width:44px}.vc-r9-stat small{font-size:9px}}
`;
export function mountFieldDesk({host,top,before,getShown,getCurrent,ready,sameView,resetGesture,closeOther,onLocate}){
 const style=E("style");style.textContent=CSS;host.append(style);
 const launch=B("vc-r9-field-launch"),badge=E("small",null,"—");launch.append(E("span","vc-r9-emblem","⚑"),E("b",null,"戰情"),badge);launch.setAttribute("aria-label","查看目前可見戰況與部隊");launch.setAttribute("aria-expanded","false");launch.setAttribute("aria-haspopup","dialog");top.insertBefore(launch,before);
 const shade=E("section","vc-r9-field-shade"),sheet=E("article","vc-r9-field-sheet"),head=E("header","vc-r9-field-head"),title=E("div"),close=B("vc-r9-close","返回戰場");
 shade.hidden=true;shade.setAttribute("role","dialog");shade.setAttribute("aria-modal","true");shade.setAttribute("aria-label","戰情簿 · 即時部隊");
 title.append(E("small",null,"霧 谷 王 旗 · 戰 情 簿"),E("h2",null,"部隊調度"));head.append(title,close);
 const stats=E("div","vc-r9-field-summary"),statVals=[];
 for(const title of ["我方村民","我方軍隊","盟友可見","敵軍可見"]){const el=E("div","vc-r9-stat"),v=E("strong",null,"—");el.append(v,E("small",null,title));stats.append(el);statVals.push(v);}
 const list=E("div","vc-r9-orders"),note=E("p","vc-r9-sheet-note","僅目前可見且已核實的單位。點定位只移動鏡頭，不改變選取、移動指令或資源。");sheet.append(head,stats,list,note);shade.append(sheet);host.append(shade);
 const rows=new Map();let shownSession=null,key="";
 const allowed=()=>ready()&&eligible(getShown())&&eligible(getCurrent())&&getShown().session===getCurrent().session&&sameView();
 function dismiss(returnFocus=false){shade.hidden=true;launch.setAttribute("aria-expanded","false");shownSession=null;key="";resetGesture();if(returnFocus&&!launch.disabled)launch.focus({preventScroll:true});}
 function updateHeight(){const h=host.getBoundingClientRect(),r=top.getBoundingClientRect();if(r.height&&h.height)host.style.setProperty("--vc-r9-top-bottom",Math.ceil(r.bottom-h.top+5)+"px");}
 const resize=new ResizeObserver(updateHeight);resize.observe(top);resize.observe(host);
 function navigate(e,k){if(!e.isTrusted||shade.hidden||!allowed()||shownSession!==getCurrent().session)return;const q=locateFieldActor(getShown(),getCurrent(),k);if(!q){text(note,"目前目標已離開視野或更新；未送出任何指令。");return;}dismiss();if(Math.hypot(...q.pan)>=1)onLocate(q);}
 launch.addEventListener("click",e=>{if(!e.isTrusted||launch.disabled||!allowed())return;closeOther();resetGesture();shownSession=getShown().session;shade.hidden=false;launch.setAttribute("aria-expanded","true");sync(getShown(),true);close.focus({preventScroll:true});});
 close.addEventListener("click",e=>{if(e.isTrusted)dismiss(true);});
 shade.addEventListener("click",e=>{if(e.isTrusted&&e.target===shade)dismiss(true);});shade.addEventListener("keydown",e=>{if(e.isTrusted&&e.key==="Escape")dismiss(true);});
 function sync(s,valid){
  const q=valid?fieldSummary(s):null;launch.hidden=!q;launch.disabled=!q||!eligible(s);
  text(badge,q?"兵 "+q.military+" · 敵 "+(q.enemy?.length??"—"):"—");launch.dataset.threat=q?.enemy?.length?"yes":"no";
  if(!q||!eligible(s)||(!shade.hidden&&shownSession!==s.session)){if(!shade.hidden)dismiss();return;}
  if(shade.hidden)return;
  [q.workers,q.military,q.allies?.length??"—",q.enemy?.length??"—"].forEach((v,i)=>text(statVals[i],v));
  const cards=[...q.rows.map(r=>({...r,detail:r.selected+" 已選 · "+r.idle+" 待命"}))];
  if(q.selected)cards.push({key:"selected",label:"已選部隊",count:q.selected,detail:"目前選取"});
  if(q.allies?.length)cards.push({key:"allied",label:"可見盟友",count:q.allies.length,detail:"最近可見盟友"});
  if(q.enemy?.length)cards.push({key:"enemy",label:"可見敵軍",count:q.enemy.length,detail:"最近可見敵軍"});
  const sig=JSON.stringify(cards);if(sig===key)return;key=sig;
  const present=new Set(cards.map(c=>c.key));
  for(const [k,row] of rows)if(!present.has(k)){row.b.remove();rows.delete(k);}
  for(const c of cards){
   let r=rows.get(c.key);if(!r){const b=B("vc-r9-role"),d=E("div","vc-r9-role-data"),name=E("strong"),detail=E("small");d.append(name,detail);b.append(d,E("span","vc-r9-compass","⌖"));b.addEventListener("click",e=>navigate(e,c.key));r={b,name,detail};rows.set(c.key,r);list.append(b);}
   text(r.name,c.label+" ×"+c.count);text(r.detail,c.detail+" · 定位");r.b.setAttribute("aria-label","定位"+c.label);
  }
 }
 return {sync,hide(){dismiss();launch.disabled=true;},dispose(){dismiss();resize.disconnect();style.remove();shade.remove();launch.remove();host.style.removeProperty("--vc-r9-top-bottom");}};
}
'''
