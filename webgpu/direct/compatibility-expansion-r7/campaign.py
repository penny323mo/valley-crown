"""R7 live selection intelligence: additive, exact native snapshots only.
No game mutations; the drawer may locate an already exposed native command.
"""
from pathlib import Path

MODULE='runtime/compatibility-inspector-r7.mjs'
STYLE='runtime/compatibility-inspector-r7.css'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R7 inspector exact anchor mismatch "+a[:100])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'import {mountBattleRoster}', 'import {mountSelectionIntelligence} from "./compatibility-inspector-r7.mjs";\nimport {mountBattleRoster}')
    s=once(s,' const campaign=mountCampaignGuide({host,phase,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture});',
      ' const campaign=mountCampaignGuide({host,phase,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture});\n const intelligence=mountSelectionIntelligence({host,inspect,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture,closeOther(){campaign.hide();economy.close();atlas.hide();}});')
    s=once(s,'buttons();campaign.sync();drawMap(s);','buttons();campaign.sync();intelligence.sync();drawMap(s);')
    # Keep the other lane's additions composable.
    s=once(s,'if(!s?.active){campaign.hide();','if(!s?.active){intelligence.hide();campaign.hide();')
    s=once(s,'hide(){worldFeedback.clear();campaign.hide();','hide(){intelligence.hide();worldFeedback.clear();campaign.hide();')
    s=once(s,'dispose(){worldFeedback.dispose();campaign.dispose();','dispose(){intelligence.dispose();worldFeedback.dispose();campaign.dispose();')
    return s

def transform_html(s):
    anchor='<link rel="stylesheet" href="runtime/compatibility-economy-ledger-r6.css">'
    return once(s,anchor,anchor+'\n<link rel="stylesheet" href="'+STYLE+'">')

def overlay(p):return {MODULE:JS.encode(),STYLE:CSS.encode()}

JS=r'''
import {mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
import {exactCurrentCommand,ACTOR_LABEL,SITE_LABEL} from "./premium-console-presentation.mjs";

const LABEL={...SITE_LABEL,storehouse:"貨倉",farm:"農田",woodlot:"林場",siege_workshop:"攻城工場",watchtower:"瞭望塔",depot:"物資前哨"};
const MODE=Object.freeze({idle:"待命",gather:"採集",move:"移動",attack:"攻擊",build:"建造",depot_build:"建造前哨",repair:"修復",return:"回程"});
const RESOURCE=["糧食","木材","鐵礦"];
const E=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const int=Number.isSafeInteger;
const amount=v=>int(v)&&v>=0;
const active=s=>!!(s?.active&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&Array.isArray(s.hud.selected)&&int(s.session)&&int(s.seat)&&s.terrain?.current&&s.terrain?.explored&&s.terrain?.known&&Array.isArray(s.actors)&&Array.isArray(s.sites)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(amount));
const visible=(s,a)=>Array.isArray(a?.cell)&&a.cell.length===2&&a.cell.every(int)&&mapCellCurrent(s.terrain,a.cell);
const modeLabel=m=>Object.hasOwn(MODE,m)?MODE[m]:"其他";
function phaseOf(site){
 const p=site.construction_art_pose?.construction_progress;
 return p?.schema==="vc-current-native-construction-progress/1"&&p.basis==="actual_paid_work_milestone"&&p.phase_count===4&&int(p.phase)&&p.phase>=0&&p.phase<4?p.phase:null;
}
function realSelection(s){
 if(!active(s))return null;
 // Refuse ambiguous duplicate identity, offscreen, or stale selections.
 const ids=s.hud.selected;if(!ids.every(int)||new Set(ids).size!==ids.length)return null;
 const matching=s.actors.filter(a=>a.seat===s.seat&&a.selected===true&&ids.includes(a.id)&&visible(s,a)&&typeof a.kind==="string"&&Number.isFinite(a.hp)&&a.hp>0);
 if(ids.length){
  if(s.hud.facility>=0||matching.length!==ids.length||new Set(matching.map(a=>a.id)).size!==matching.length)return null;
  const actors=matching.sort((a,b)=>a.id-b.id);
  return {kind:"actors",keys:actors.map(a=>a.id),actors};
 }
 const facilities=s.sites.filter(a=>a.owner===s.seat&&a.selected===true&&a.id===s.hud.facility&&int(a.id)&&visible(s,a)&&typeof a.done==="boolean"&&typeof a.kind==="string");
 if(facilities.length===1)return {kind:"facility",keys:[facilities[0].id],facility:facilities[0]};
 return null;
}
const identity=(s,q)=>[s.session,s.seat,q.kind,q.keys];
export function deriveSelectionIntelligence(shown,now){
 const q=realSelection(shown),live=realSelection(now);
 if(!q||!live||!eq(identity(shown,q),identity(now,live)))return null;
 const h=shown.hud,bank=h.bank.slice();
 const source=shown.hud.commands;
 const commands=source.filter(c=>["command","grand_slot"].includes(c?.method)&&typeof c.action==="string"&&typeof c.label==="string"&&c.label.trim()&&typeof c.token==="string"&&c.token.startsWith("button:")&&source.filter(b=>b.token===c.token).length===1)
 .map(row=>({row,cost:actualPrice(row)}));
 const data={identity:identity(shown,q),nativeStatus:typeof h.status==="string"?h.status:"",bank,commands};
 if(q.kind==="facility"){
  const p=q.facility;const full=Array.isArray(p.footprint)&&p.footprint.length>0&&p.footprint.every(c=>Array.isArray(c)&&c.length===2&&c.every(int)&&mapCellCurrent(shown.terrain,c));
  return {...data,kind:"facility",title:LABEL[p.kind]??p.kind,facility:{id:p.id,done:p.done,phase:phaseOf(p),currentTiles:full?p.footprint.length:null}};
 }
 const units=q.actors.map(a=>({id:a.id,kind:a.kind,hp:a.hp,mode:modeLabel(a.mode),cargo:a.kind==="worker"&&a.has_cargo===true&&amount(a.cargo_amount)&&a.cargo_amount>0&&int(a.cargo_material)&&RESOURCE[a.cargo_material]?{material:RESOURCE[a.cargo_material],amount:a.cargo_amount}:null}));
 const roles=[...new Set(units.map(a=>a.kind))].map(kind=>{const group=units.filter(a=>a.kind===kind);return {kind,name:ACTOR_LABEL[kind]??kind,count:group.length,active:group.filter(a=>a.mode!=="待命"&&a.mode!=="其他").length,idle:group.filter(a=>a.mode==="待命").length,other:group.filter(a=>a.mode==="其他").length};});
 return {...data,kind:"actors",title:units.length===1?(ACTOR_LABEL[units[0].kind]??units[0].kind):units.length+" 個單位",roles,units};
}
const visibleButton=b=>!!b&&b.isConnected&&!b.hidden&&!b.disabled&&b.getClientRects().length>0&&b.getBoundingClientRect().width>=44&&b.getBoundingClientRect().height>=44;
const set=(el,t)=>{t=String(t);if(el.textContent!==t)el.textContent=t;};
function nativeCard(host,shown,now,d,row){
 if(!d||!exactCurrentCommand(shown,shown.session,row)||!exactCurrentCommand(now,shown.session,row))return null;
 const a=shown.hud.commands.find(c=>c.token===row.token),b=now.hud.commands.find(c=>c.token===row.token);
 if(!eq(actualPrice(a),actualPrice(b))||!eq(a.rect,b.rect)||!eq(actualPrice(a),actualPrice(row))||!eq(a.rect,row.rect))return null;
 const cards=[...host.querySelectorAll("button[data-actual-token][data-actual-action]")].filter(x=>x.dataset.actualToken===row.token&&x.dataset.actualAction===row.action&&x.getAttribute("aria-label")===row.label&&visibleButton(x));
 if(cards.length!==1)return null;
 return cards[0];
}
export function mountSelectionIntelligence({host,inspect,getShown,getCurrent,ready,resetGesture,closeOther}){
 if(!host||!inspect||typeof closeOther!=="function")throw Error("R7 selection intelligence context unavailable");
 const overlay=E("section","vc-intel-overlay"),card=E("article","vc-intel-card");
 overlay.hidden=true;overlay.setAttribute("role","dialog");overlay.setAttribute("aria-label","部隊與設施詳情");overlay.setAttribute("aria-modal","true");
 const header=E("header","vc-intel-header"),heading=E("div"),eyebrow=E("small",null,"霧谷王旗 ／ 即時軍政情報"),title=E("h2"),close=E("button","vc-intel-close","返回戰場");
 close.type="button";heading.append(eyebrow,title);header.append(heading,close);
 const summary=E("div","vc-intel-summary"),details=E("div","vc-intel-details"),commandsLabel=E("h3",null,"當前原生指令"),cmds=E("div","vc-intel-commands"),native=E("div","vc-intel-native"),message=E("p","vc-intel-message"),note=E("p","vc-intel-note","只列目前原生可見與已選資料。指令卡只作定位，必須返回戰場再按原生卡確認；不會自動下令或付款。");
 card.append(header,summary,details,commandsLabel,cmds,native,message,note);overlay.append(card);host.append(overlay);
 // Reuse existing selection inspector surface; no permanent additional HUD area.
 const textHeading=inspect.querySelector("h2");
 let disposed=false,selectionKey=null,marked=null,markTimer=null,detailsSig="",commandSig="",open=false;
 const commandCards=new Map();
 function availableData(){return !disposed&&!host.hidden&&ready()?deriveSelectionIntelligence(getShown(),getCurrent()):null;}
 function clearMark(){if(markTimer!==null){clearTimeout(markTimer);markTimer=null;}if(marked){marked.classList.remove("vc-intel-highlight");marked=null;}}
 function hide(returnFocus=false){overlay.hidden=true;open=false;selectionKey=null;detailsSig=commandSig="";inspect.setAttribute("aria-expanded","false");if(returnFocus&&inspect.getAttribute("role")==="button")inspect.focus({preventScroll:true});}
 function openDrawer(e){if(!e.isTrusted||disposed)return;const d=availableData();if(!d)return;if(open){hide(true);return;}closeOther();resetGesture();clearMark();selectionKey=d.identity;detailsSig=commandSig="";open=true;overlay.hidden=false;inspect.setAttribute("aria-expanded","true");set(message,"");sync();close.focus({preventScroll:true});}
 function keyboard(e){if(e.isTrusted&&["Enter"," "].includes(e.key)&&e.target===inspect){e.preventDefault();openDrawer(e);}}
 function locate(e,row){if(!e.isTrusted||!open)return;const d=availableData();if(!d||!eq(d.identity,selectionKey)){hide();return;}const b=nativeCard(host,getShown(),getCurrent(),d,row);if(!b){set(message,"原生指令或頁面已更新，沒有下令；請回戰場再確認。");return;}hide();clearMark();marked=b;b.classList.add("vc-intel-highlight");b.focus({preventScroll:true});markTimer=setTimeout(clearMark,2400);}
 function renderDetails(d){
  summary.replaceChildren();details.replaceChildren();
  if(d.kind==="facility"){
   const f=d.facility;summary.append(E("div","vc-intel-tag",f.done?"原生已完成":"原生未完成"),E("div","vc-intel-tag","設施 #"+f.id));
   if(f.currentTiles!==null)summary.append(E("div","vc-intel-tag",f.currentTiles+" 格目前可見地基"));
   if(!f.done&&f.phase!==null){const phases=E("div","vc-intel-milestones");phases.setAttribute("aria-label","原生已付工程階段 "+(f.phase+1)+"/4");for(let i=0;i<4;i++){const p=E("span",i<=f.phase?"vc-intel-step-on":"",["I","II","III","IV"][i]);if(i===f.phase)p.setAttribute("aria-current","step");phases.append(p);}details.append(E("h3",null,"工程階段 "+(f.phase+1)+"/4"),phases);}
   else details.append(E("p","vc-intel-note",f.done?"工程已完成；下方顯示目前原生准許嘅用途。":"原生未提供已付工程階段，唔估算完成百分比。"));
   details.append(E("p","vc-intel-note","本網頁橋接未提供設施血量或完整生產隊列；以原生回報及目前可用指令為準。"));
  }else{
   for(const r of d.roles){const tag=E("div","vc-intel-role");tag.append(E("b",null,r.name+" ×"+r.count),E("small",null,r.active+" 工作中 · "+r.idle+" 待命"+(r.other?" · "+r.other+" 其他":"")));summary.append(tag);}
   const rows=E("div","vc-intel-unitrows");for(const u of d.units){const item=E("div","vc-intel-unit");item.append(E("strong",null,(ACTOR_LABEL[u.kind]??u.kind)+" #"+u.id),E("span","vc-intel-hp","生命 "+u.hp),E("span",null,u.mode));if(u.cargo)item.append(E("span","vc-intel-cargo","攜帶 "+u.cargo.material+" "+u.cargo.amount));rows.append(item);}details.append(E("h3",null,"逐一單位狀態"),rows);
  }
 }
 function syncCommands(d){
  const key=JSON.stringify(d.commands.map(q=>[q.row.token,q.row.action,q.row.label,q.row.method,q.row.rect,q.cost]));
  // Resource deltas update in-place during a touch; only exact command
  // identity changes rebuild cards. Never dispatch via this visual guide.
  if(key!==commandSig){
   commandSig=key;cmds.replaceChildren();commandCards.clear();
   if(!d.commands.length){cmds.append(E("p","vc-intel-note","本頁沒有原生情境指令；回戰場開啟指令欄或切換分類。"));return;}
   for(const {row,cost} of d.commands){
    const b=E("button","vc-intel-command"),label=E("strong",null,row.label.replace(/\n/g," · ")),price=E("div","vc-intel-price"),chips=[];
    b.type="button";b.append(label);if(cost){for(let i=0;i<3;i++)if(cost[i]){const chip=E("span");price.append(chip);chips.push([i,chip]);}b.append(price);}else b.append(E("small","vc-intel-note","原生未提供付款價格"));
    b.append(E("small","vc-intel-verb","定位原生指令 ›"));b.addEventListener("click",e=>locate(e,row));cmds.append(b);commandCards.set(row.token,{b,chips});
   }
  }
  for(const {row,cost} of d.commands){if(!cost)continue;for(const [i,chip] of commandCards.get(row.token)?.chips??[]){const shortage=Math.max(0,cost[i]-d.bank[i]);chip.classList.toggle("vc-intel-short",shortage>0);set(chip,RESOURCE[i]+" "+cost[i]+(shortage?" · 欠 "+shortage:""));}}
 }
 function sync(){
  const d=availableData();inspect.classList.toggle("vc-intel-openable",!!d);
  if(d){inspect.setAttribute("role","button");inspect.setAttribute("tabindex","0");inspect.setAttribute("aria-haspopup","dialog");inspect.setAttribute("aria-label","查看 "+d.title+" 詳情");if(!open)inspect.setAttribute("aria-expanded","false");}
  else {inspect.removeAttribute("role");inspect.removeAttribute("tabindex");inspect.removeAttribute("aria-haspopup");inspect.removeAttribute("aria-label");inspect.removeAttribute("aria-expanded");}
  if(textHeading)set(textHeading,d?"選取 · 詳情 ›":"選取");
  if(!open)return;if(!d||!eq(d.identity,selectionKey)){hide();return;}
  set(title,d.title);set(native,"原生回報： "+(d.nativeStatus||"暫無訊息"));
  const key=JSON.stringify([d.kind,d.title,d.facility??null,d.roles??null,d.units??null]);
  if(key!==detailsSig){detailsSig=key;renderDetails(d);}syncCommands(d);
 }
 inspect.addEventListener("click",openDrawer);inspect.addEventListener("keydown",keyboard);close.addEventListener("click",e=>{if(e.isTrusted)hide(true);});
 overlay.addEventListener("click",e=>{if(e.isTrusted&&e.target===overlay)hide(true);});
 overlay.addEventListener("keydown",e=>{if(e.isTrusted&&e.key==="Escape"){e.preventDefault();hide(true);}});
 return {sync,hide(){hide();clearMark();},dispose(){disposed=true;hide();clearMark();inspect.removeEventListener("click",openDrawer);inspect.removeEventListener("keydown",keyboard);overlay.remove();}};
}
'''

CSS=r'''
.vc-battle .vc-inspector.vc-intel-openable{cursor:pointer;pointer-events:auto;touch-action:manipulation}
.vc-battle .vc-inspector.vc-intel-openable:focus-visible{outline:2px solid #f1cf86;outline-offset:1px}
.vc-intel-overlay[hidden]{display:none!important}
.vc-battle .vc-intel-overlay{position:absolute;inset:0;z-index:21;display:grid;place-items:center;padding:max(7px,env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left));background:#091414b8;pointer-events:auto;touch-action:pan-y}
.vc-intel-card{width:min(690px,100%);max-height:100%;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;scrollbar-width:thin;background:linear-gradient(150deg,#353e31,#182723 65%,#101b1a);border:1px solid #c8aa70;box-shadow:0 12px 30px #0009,inset 0 0 0 2px #18201d;padding:10px 12px;border-radius:6px;display:grid;gap:7px;color:#f1e8d2}
.vc-intel-header{display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid #b3935c88;padding-bottom:5px}.vc-intel-header small{font-size:10px;color:#c8b183;letter-spacing:.06em}.vc-intel-header h2{margin:2px 0;font-size:22px;color:#ffe2a4;letter-spacing:.06em}
.vc-battle .vc-intel-close{min-width:84px;min-height:44px;padding:4px 9px;background:linear-gradient(#65573d,#332c20);border:1px solid #b79c67;color:#f2dfb7;font-size:12px;white-space:nowrap}
.vc-intel-summary{display:flex;gap:5px;flex-wrap:wrap}.vc-intel-role,.vc-intel-tag{padding:5px 8px;border:1px solid #9a8a655e;background:#111f1b;display:grid;gap:3px;color:#f0deb2;font-size:12px}.vc-intel-role small{color:#a8c3b5;font-size:10px}
.vc-intel-card h3{margin:0 0 3px;color:#d7bd7e;font-size:12px;letter-spacing:.06em}
.vc-intel-details{display:grid;gap:4px}.vc-intel-unitrows{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:4px}.vc-intel-unit{background:#12221e;border:1px solid #68785d66;padding:5px 6px;display:flex;gap:4px 7px;flex-wrap:wrap;align-items:center;font-size:11px;color:#c5d9c9}.vc-intel-unit strong{width:100%;color:#f5e2b2;font-size:12px}.vc-intel-unit .vc-intel-hp{color:#b6df9c}.vc-intel-unit .vc-intel-cargo{color:#edcb87}
.vc-intel-milestones{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}.vc-intel-milestones span{text-align:center;background:#17211e;border:1px solid #80795c5e;padding:4px;font-size:11px;color:#726f61}.vc-intel-milestones .vc-intel-step-on{color:#d3e9b4;border-color:#87a47b;background:#394d34}.vc-intel-milestones span[aria-current=step]{box-shadow:inset 0 0 0 1px #d9cb88;color:#ffe8ad}
.vc-intel-commands{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:5px}
.vc-battle .vc-intel-command{min-height:52px;display:grid;gap:3px;justify-items:start;text-align:left;border:1px solid #ab9967;background:linear-gradient(150deg,#4a5038,#202f29);padding:5px 7px;color:#e8d6af}
.vc-intel-command strong{white-space:normal;overflow-wrap:anywhere;color:#ffe9b5;font-size:12px;line-height:1.2}.vc-intel-price{display:flex;gap:3px;flex-wrap:wrap}.vc-intel-price span{color:#dceab9;padding:2px 4px;border:1px solid #8b865d7d;background:#1b291f;font-size:10px}.vc-intel-price .vc-intel-short{color:#ffb7a0;border-color:#ba826d}.vc-intel-verb{justify-self:end;color:#d1c299;font-size:10px}
.vc-intel-native{border-left:2px solid #a6bb73;padding:5px 7px;background:#101b18;color:#e3e9cc;font-size:11px;overflow-wrap:anywhere}
.vc-intel-note,.vc-intel-message{font-size:10px;color:#b5c3b6;line-height:1.3;margin:0;overflow-wrap:anywhere}.vc-intel-message{color:#ffe0a3}.vc-intel-message:empty{display:none}
.vc-battle button.vc-intel-highlight{outline:3px solid #ffdb80!important;outline-offset:-3px;box-shadow:0 0 12px #f9d5788c}
@media(max-width:580px) and (orientation:landscape){.vc-intel-card{padding:7px 8px;gap:5px}.vc-intel-header h2{font-size:18px}.vc-intel-unitrows,.vc-intel-commands{grid-template-columns:repeat(auto-fit,minmax(117px,1fr))}.vc-intel-role,.vc-intel-tag{padding:4px 6px}}
'''
