"""R24 compact battle selection plate, native stats + current-card funding readback."""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R24 HUD anchor {s.count(a)} {a[:100]}')
    return s.replace(a,b,1)
MODULE=r'''
import {deriveSelectionIntelligence} from "./compatibility-inspector-r7.mjs";
import {mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const bankOK=a=>Array.isArray(a)&&a.length===3&&a.every(v=>Number.isSafeInteger(v)&&v>=0);
const roleIcon=Object.freeze({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",armour:"shield",guardian:"shield",ram:"ram",siege_crew:"ram"});
const modeIcon=Object.freeze({"待命":"stop","採集":"worker","移動":"rally","攻擊":"attack","建造":"build","修復":"repair","回程":"rally","建造前哨":"build","其他":"command"});
const resourceIcon=Object.freeze({"糧食":"food","木材":"wood","鐵礦":"iron"});
const facilityIcon=Object.freeze({house:"build",housing:"build",town_center:"build",barracks:"train",stable:"horse",range:"bow",market:"market",warehouse:"warehouse",storehouse:"warehouse",farm:"food",woodlot:"wood",watchtower:"shield",depot:"warehouse",siege_workshop:"ram"});
const hpText=n=>String(n);
export function readSelectionPlate(shown,live,ready,derive=deriveSelectionIntelligence){
 if(!ready||!shown||!live||shown.session!==live.session||shown.seat!==live.seat)return null;
 const d=derive(shown,live);if(!d)return null;
 if(d.kind==="facility"){
  const sites=shown.sites.filter(s=>s.id===d.facility.id&&s.owner===shown.seat&&s.selected===true&&Array.isArray(s.cell)&&mapCellCurrent(shown.terrain,s.cell));
  if(sites.length!==1)return null;const site=sites[0];
  // Existing intelligence derives the actual unique facility; only expose additional
  // native values when supplied. The milestone is never a percentage.
  const facts=[{icon:facilityIcon[site.kind]??"build",label:"設施",value:site.done?"已完工":site.construction_art_pose?.native_halted===true?"工程暫停":"建造中",tone:site.done?"normal":"work"}];
  if(!site.done&&d.facility.phase!==null)facts.push({icon:"build",label:"工程階段",value:String(d.facility.phase+1)+"/4",tone:"work"});
  if(Number.isFinite(site.hp)&&site.hp>=0)facts.push({icon:"shield",label:"生命",value:hpText(site.hp),tone:"hp"});
  else if(Number.isSafeInteger(d.facility.currentTiles)&&d.facility.currentTiles>0)facts.push({icon:"command",label:"可見佔地",value:String(d.facility.currentTiles),tone:"normal"});
  return {kind:"facility",title:d.title,icon:facilityIcon[site.kind]??"build",facts:facts.slice(0,3)};
 }
 if(d.kind!=="actors"||!d.units.length)return null;
 if(d.units.length===1){
  const u=d.units[0];
  const facts=[{icon:"shield",label:"生命",value:hpText(u.hp),tone:"hp"},{icon:modeIcon[u.mode]??"command",label:"狀態",value:u.mode,tone:"normal"}];
  if(u.cargo&&Object.hasOwn(resourceIcon,u.cargo.material))facts.push({icon:resourceIcon[u.cargo.material],label:"載貨 "+u.cargo.material,value:String(u.cargo.amount),tone:"work"});
  return {kind:"single",title:d.title,icon:roleIcon[u.kind]??"command",facts};
 }
 const idle=d.units.filter(u=>u.mode==="待命").length;
 const minHP=Math.min(...d.units.map(u=>u.hp));
 return {kind:"group",title:d.title,icon:"train",facts:[{icon:"shield",label:"最低生命",value:hpText(minHP),tone:"hp"},{icon:"stop",label:"待命數",value:String(idle)+"/"+d.units.length,tone:"normal"}]};
}
// Costs on visible native cards only, with identical tokens/labels/actions/price in
// both current and presented snapshots and both banks equal. No affordability
// claim from labels, or from unpriced cards, and never a command availability claim.
export function readCardFunding(shown,live,visible,ready){
 if(!ready||!shown?.active||!live?.active||shown.session!==live.session||shown.seat!==live.seat||shown.input_allowed!==true||live.input_allowed!==true||shown.hud?.lifecycle_state!=="battle"||live.hud?.lifecycle_state!=="battle"||!bankOK(shown.hud.bank)||!bankOK(live.hud.bank)||!equal(shown.hud.bank,live.hud.bank)||!Array.isArray(visible)||!Array.isArray(shown.hud.commands)||!Array.isArray(live.hud.commands))return null;
 let paid=0,funded=0;const used=new Set();
 for(const b of visible){
  if(!b||typeof b.token!=="string"||typeof b.label!=="string"||typeof b.action!=="string"||typeof b.method!=="string"||used.has(b.token))return null;used.add(b.token);
  const ref=shown.hud.commands.filter(r=>r.token===b.token),now=live.hud.commands.filter(r=>r.token===b.token);
  if(ref.length!==1||now.length!==1)return null;
  const [a]=ref,[n]=now;
  if(a.action!==b.action||a.label!==b.label||a.method!==b.method||n.action!==a.action||n.label!==a.label||n.method!==a.method||!equal(a.rect,n.rect))return null;
  if(!["command","grand_slot"].includes(a.method))continue;
  const cost=actualPrice(a),nc=actualPrice(n);
  if(!equal(cost,nc))return null;
  if(!cost||!cost.some(v=>v>0))continue;
  paid++;if(cost.every((v,i)=>shown.hud.bank[i]>=v))funded++;
 }
 return paid?{paid,funded,short:paid-funded}:null;
}
const E=(tag,cl,text)=>{const e=document.createElement(tag);if(cl)e.className=cl;if(text!==undefined)e.textContent=text;return e;};
export function mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg}){
 const plate=E("div","vc-r24-selection-plate"),seal=E("span","vc-r24-selection-seal");
 const funding=E("div","vc-r24-funding-readback");
 // Keep existing inspector heading, actual portrait, native action nodes, command
 // handlers, information overlay and accessibility intact. New content is display-only.
 inspectorText.insertBefore(plate,squad);
 inspectorText.insertBefore(seal,inspectorText.firstChild);
 deck.append(funding);plate.hidden=true;seal.hidden=true;funding.hidden=true;
 host.classList.add("vc-r24-selection-instrument");
 let key="",fundKey="";
 const reset=()=>{plate.hidden=true;seal.hidden=true;funding.hidden=true;delete inspect.dataset.r24Plate;key="";fundKey="";};
 return {sync(shown,live,ready){
  const p=readSelectionPlate(shown,live,ready);
  const k=JSON.stringify(p);
  if(!p){plate.hidden=true;seal.hidden=true;delete inspect.dataset.r24Plate;key="";}
  else if(k!==key){
   key=k;inspect.dataset.r24Plate=p.kind;plate.hidden=false;seal.hidden=false;seal.replaceChildren(svg(p.icon));
   plate.replaceChildren(...p.facts.map(f=>{
    const row=E("span","vc-r24-stat");row.dataset.tone=f.tone;
    const label=E("small",null,f.label),v=E("b",null,f.value);
    row.append(svg(f.icon),label,v);row.setAttribute("aria-label",f.label+" "+f.value);return row;
   }));
   plate.setAttribute("aria-label",p.title+" · 原生狀態");
  }
  const cards=[...deck.querySelectorAll("button[data-actual-token][data-actual-action]")].filter(b=>!deck.hidden&&!b.hidden&&!b.disabled&&b.getClientRects().length&&b.getBoundingClientRect().width>=44&&b.getBoundingClientRect().height>=44).map(b=>({token:b.dataset.actualToken,action:b.dataset.actualAction,method:b.dataset.actualMethod,label:b.getAttribute("aria-label")}));
  const f=readCardFunding(shown,live,cards,ready),fk=JSON.stringify(f);
  if(!f){funding.hidden=true;fundKey="";}
  else if(fk!==fundKey){
   fundKey=fk;funding.hidden=false;
   funding.replaceChildren(E("span","vc-r24-fund-label","本頁付費指令"),E("span","vc-r24-fund-ok",f.funded+" 資源足額"),E("span","vc-r24-fund-short",f.short+" 欠資源"));
   funding.setAttribute("aria-label","僅本頁原生價格與庫存比較，不代表其他條件符合："+f.funded+" 資源足額、"+f.short+" 欠資源");
  }
 },reset,dispose(){reset();plate.remove();seal.remove();funding.remove();host.classList.remove("vc-r24-selection-instrument");}};
}
'''
CSS=r'''
/* Engraved tactical unit plate: exact native status, not web labels or fake bars.
   No absolute hit overlays; new readbacks are noninteractive. Existing native
   inspector and card command handlers remain the only interaction surfaces. */
.vc-battle.vc-premium-current.vc-r24-selection-instrument .vc-inspector[data-r24-plate]{
  min-height:78px;height:auto;max-height:124px;gap:5px;padding:5px 6px;
  border-top:2px solid #d2b779!important;
  align-items:center;
}
.vc-battle.vc-premium-current.vc-r24-selection-instrument .vc-inspector[data-r24-plate] .vc-inspect-text{
  position:relative;min-width:0;flex:1;
}
.vc-battle.vc-premium-current.vc-r24-selection-instrument .vc-inspector[data-r24-plate] .vc-selection-portrait{
 border-radius:0!important;border:2px ridge #cbb184!important;
 background:radial-gradient(ellipse at 40% 30%,#786a4c,#283329 67%,#17201d)!important;
 box-shadow:inset 0 0 0 2px #151916,0 2px 6px #000a!important;
}
.vc-battle.vc-r24-selection-instrument .vc-r24-selection-seal{
 display:inline-flex;float:right;width:17px;height:17px;color:#d6b97e;
 border:1px solid #8a7448;background:#272a22;align-items:center;justify-content:center;
 margin:0 0 2px 3px;pointer-events:none;
}
.vc-battle.vc-r24-selection-instrument .vc-r24-selection-seal svg,
.vc-battle.vc-r24-selection-instrument .vc-r24-stat svg{
 width:13px;height:13px;flex:none;stroke:currentColor;stroke-width:1.7;fill:none;
 stroke-linecap:round;stroke-linejoin:round;pointer-events:none
}
.vc-battle.vc-r24-selection-instrument .vc-r24-selection-plate{
 display:grid;grid-template-columns:minmax(0,1fr);gap:2px;margin-top:3px;pointer-events:none
}
.vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate=single] .vc-detail,
.vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate=facility] .vc-detail{display:none!important}
.vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate=group] .vc-detail{display:none!important}
.vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate=group] .vc-r24-selection-plate{
 grid-template-columns:repeat(2,minmax(0,1fr));gap:2px
}
.vc-battle.vc-r24-selection-instrument .vc-r24-stat{
 display:flex;align-items:center;gap:3px;min-height:15px;color:#d1b57b;min-width:0;
 padding:0 2px;border-bottom:1px solid #a58a493a;white-space:nowrap;
 background:linear-gradient(90deg,#c5a85b0c,transparent);
}
.vc-battle.vc-r24-selection-instrument .vc-r24-stat[data-tone=hp]{color:#9dc88b}
.vc-battle.vc-r24-selection-instrument .vc-r24-stat[data-tone=work]{color:#e4bb78}
.vc-battle.vc-r24-selection-instrument .vc-r24-stat small{font-size:9px;line-height:1;flex:1;overflow:hidden;text-overflow:ellipsis;color:#cebfa2}
.vc-battle.vc-r24-selection-instrument .vc-r24-stat b{font:bold 11px/1 system-ui,sans-serif;color:#f1e4c4;text-shadow:0 1px #161b17;max-width:65%;overflow:hidden;text-overflow:ellipsis}
.vc-battle.vc-r24-selection-instrument .vc-r24-funding-readback{
 grid-column:1/-1;display:flex;align-items:center;gap:6px;justify-content:flex-end;
 font:700 10px/1.25 system-ui,sans-serif;padding:1px 4px;border-top:1px solid #a38a5c66;
 color:#ddca9f;pointer-events:none;min-width:0;
}
.vc-battle.vc-r24-selection-instrument .vc-r24-fund-label{margin-right:auto;font-size:9px}
.vc-battle.vc-r24-selection-instrument .vc-r24-fund-ok{color:#b8dd9e}
.vc-battle.vc-r24-selection-instrument .vc-r24-fund-short{color:#e7a58b}
.vc-battle.vc-r24-selection-instrument :is(.vc-r24-selection-plate,.vc-r24-selection-seal,.vc-r24-funding-readback)[hidden]{display:none!important}
@media(orientation:landscape) and (max-width:1024px){
 .vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate] .vc-selection-portrait{width:34px;height:38px;flex-basis:34px;overflow:hidden}
 .vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate] .vc-selection-portrait:not(:has(.vc-actual-selection-bust)) .vc-real-command-portrait{width:31px;height:34px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-stat{gap:2px;padding:0;min-height:14px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-stat svg{width:11px;height:11px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-stat small{font-size:8px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-stat b{font-size:10px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-selection-seal{width:13px;height:13px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-selection-seal svg{width:10px;height:10px}
 .vc-battle.vc-r24-selection-instrument .vc-r24-funding-readback{font-size:9px;gap:4px}
}
@media(orientation:landscape) and (max-height:360px){
 .vc-battle.vc-r24-selection-instrument .vc-inspector[data-r24-plate]{max-height:110px}
}
'''
def transform_console(s):
    s=once(s,'import {mountBattleInstrument} from "./compatibility-field-instrument-r23.mjs";','import {mountBattleInstrument} from "./compatibility-field-instrument-r23.mjs";\nimport {mountSelectionPlate} from "./compatibility-selection-plate-r24.mjs";')
    s=once(s,'const instrument=mountBattleInstrument(host,bottom,deck,mapbox);','const instrument=mountBattleInstrument(host,bottom,deck,mapbox);\n const selectionPlate=mountSelectionPlate({host,inspect,inspectorText,detail,squad,deck,svg});')
    s=once(s,'buttons();instrument.sync(s,renderReady());','buttons();instrument.sync(s,renderReady());selectionPlate.sync(s,client.snapshot,renderReady());')
    s=once(s,'if(!s?.active){marchReadback.clear();','if(!s?.active){selectionPlate.reset();marchReadback.clear();')
    s=once(s,'dispose(){keepAid.dispose();citadel.dispose();instrument.dispose();','dispose(){keepAid.dispose();citadel.dispose();instrument.dispose();selectionPlate.dispose();')
    return s
def transform_html(s):
    return once(s,'<link rel="stylesheet" href="runtime/compatibility-field-instrument-r23.css">','<link rel="stylesheet" href="runtime/compatibility-field-instrument-r23.css">\n<link rel="stylesheet" href="runtime/compatibility-selection-plate-r24.css">')
def overlay(p):
    return {'runtime/compatibility-selection-plate-r24.mjs':MODULE.encode(),'runtime/compatibility-selection-plate-r24.css':CSS.encode()}
