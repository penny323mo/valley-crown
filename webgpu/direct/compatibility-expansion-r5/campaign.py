"""R5 strategic development guide, current-native evidence only.

No native bridge command, payment, selection, camera mutation or invented costs.
A player explicitly opens the existing age badge and may highlight a unique
actual on-screen command. The original command control remains sole dispatcher.
"""
from pathlib import Path

MODULE='runtime/compatibility-expansion-campaign-r5.mjs'
CSS='runtime/compatibility-expansion-campaign-r5.css'
JS=r'''
import {current} from "./console-contract.mjs";
import {actualPrice} from "./verified-command-portraits.mjs";
import {exactCurrentCommand} from "./premium-console-presentation.mjs";

const SITE=Object.freeze({housing:'民居',house:'民居',barracks:'兵營',market:'市場',warehouse:'貨倉',stable:'馬廄',farm:'農田',woodlot:'林場',siege_workshop:'工坊'});
const PLAN=new Set(['barracks','housing','grand_house','market','grand_market_build','warehouse','stable','grand_farm','grand_woodlot','grand_workshop','grand_age','grand_guild','grand_hire']);
const LABELS=Object.freeze({barracks:'兵營',housing:'民居',grand_house:'民居',market:'市場',grand_market_build:'市場',warehouse:'貨倉',stable:'馬廄',grand_farm:'農田',grand_woodlot:'林場',grand_workshop:'工坊',grand_age:'時代 II',grand_guild:'行會研發',grand_hire:'招募村民'});
const NAME=['糧','木','鐵'];
const E=(tag,cl,text)=>{const e=document.createElement(tag);if(cl)e.className=cl;if(text!==undefined)e.textContent=text;return e;};
const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
const actual=s=>!!(s?.active&&s.input_allowed&&s.hud?.lifecycle_state==='battle'&&Array.isArray(s.hud.bank)&&s.hud.bank.length===3&&s.hud.bank.every(n=>Number.isFinite(n)&&n>=0)&&s.terrain?.hex===false&&typeof s.seat==='number');
function isNativePlan(c){return !!c&&PLAN.has(c.action)&&['command','grand_slot'].includes(c.method)&&typeof c.token==='string'&&c.token.startsWith('button:')&&typeof c.label==='string'&&c.label.trim()&&!c.label.trimStart().startsWith('取消');}
function samePrice(a,b){return eq(actualPrice(a),actualPrice(b));}
export function campaignRows(s){
 if(!actual(s))return null;
 const me=s.seat,h=s.hud,age=Number.isSafeInteger(h.age)&&h.age>0?h.age:null;
 const own=(s.sites??[]).filter(q=>Number.isSafeInteger(q.id)&&q.owner===me&&current(s.terrain,q.cell)&&Object.hasOwn(SITE,q.kind));
 const visibleWorkers=(s.actors??[]).filter(q=>q.kind==='worker'&&q.seat===me&&q.selected===true&&h.selected?.includes(q.id)&&current(s.terrain,q.cell));
 const sites=['housing','barracks','market','farm'].map(kind=>{
  const list=own.filter(q=>q.kind===kind||(kind==='housing'&&q.kind==='house'));
  return {kind,finished:list.filter(q=>q.done===true).length,building:list.filter(q=>q.done===false).length};
 });
 const rows=(h.commands??[]).filter(isNativePlan).filter((r,i,a)=>a.filter(q=>q.token===r.token).length===1).map(r=>({row:r,cost:actualPrice(r)}));
 return {age,session:s.session,bank:h.bank.slice(),pending:typeof h.pending==='string'?h.pending:'',status:typeof h.status==='string'?h.status:'',selectedWorkers:visibleWorkers.length,sites,rows};
}
export function contextHint(s,barracksPreview){
 if(!actual(s)||!s.hud.pending)return null;
 const mode=s.hud.pending,who=SITE[mode];if(!who)return null;
 // Only the existing admitted native preview confirms barracks with two taps.
 // No "legal" guess is made from browser geometry or resource reservation.
 return who+' · '+(mode==='barracks'&&barracksPreview?'點候選格預覽；綠色後再點同格確認':'點可見空地；以原生建造判定為準');
}
function visibility(b){return !!b&&!b.hidden&&!b.disabled&&b.isConnected&&b.getClientRects().length>0&&b.getBoundingClientRect().width>=44&&b.getBoundingClientRect().height>=44;}
export function mountCampaignGuide({host,phase,getShown,getCurrent,ready,resetGesture}){
 if(!host||!phase)throw Error('development guide actual host absent');
 const overlay=E('section','vc-dev-overlay'),card=E('article','vc-dev-card');
 overlay.hidden=true;overlay.setAttribute('role','dialog');overlay.setAttribute('aria-label','城區發展路線');overlay.setAttribute('aria-modal','true');
 const head=E('header','vc-dev-header'),title=E('div','vc-dev-title'),eyebrow=E('span',null,'霧谷王旗 · 發展路線'),name=E('h2',null,'建立城區'),close=E('button','vc-dev-close','返回戰場');
 close.type='button';title.append(eyebrow,name);head.append(title,close);
 const timeline=E('div','vc-dev-timeline'),stages=E('div','vc-dev-stages'),context=E('div','vc-dev-context'),cmdHeader=E('h3',null,'目前可用發展指令'),cmdList=E('div','vc-dev-commands'),note=E('p','vc-dev-note','只列目前可見、已由原生指令開放的項目；未顯示不等於未建造或未解鎖。點選一項只定位真正的指令卡，不會付款或下令。');
 card.append(head,timeline,stages,context,cmdHeader,cmdList,note);overlay.append(card);host.append(overlay);
 phase.classList.add('vc-dev-toggle');phase.setAttribute('aria-haspopup','dialog');phase.setAttribute('aria-expanded','false');phase.setAttribute('aria-label','時代與城區發展路線');
 const ornaments=['I','II','III'];const stepNames=['建立城區','完成兵營 · 升時代 II','農田 · 行會研發'];
 const stepEls=ornaments.map((n,i)=>{const h=E('div','vc-dev-age'),glyph=E('b',null,n),caption=E('span',null,stepNames[i]);h.append(glyph,caption);timeline.append(h);return h;});
 let session=null,key='',marked=null,markTimer=null,disposed=false;
 function clearMark(){if(markTimer!==null){clearTimeout(markTimer);markTimer=null;}if(marked){marked.classList.remove('vc-dev-highlight');marked=null;}}
 function dismiss(returnFocus=false){overlay.hidden=true;phase.setAttribute('aria-expanded','false');session=null;key='';if(returnFocus&&phase.isConnected&&!phase.disabled)phase.focus({preventScroll:true});}
 function enabled(){const shown=getShown(),now=getCurrent();return !disposed&&!host.hidden&&ready()&&actual(shown)&&actual(now)&&shown.session===now.session;}
 function open(e){if(!e.isTrusted||!enabled())return;if(!overlay.hidden){dismiss(true);return;}resetGesture();clearMark();session=getShown().session;overlay.hidden=false;phase.setAttribute('aria-expanded','true');key='';sync();close.focus({preventScroll:true});}
 function focusCard(e,r){if(!e.isTrusted||overlay.hidden||!enabled())return;const shown=getShown(),now=getCurrent();
  if(session!==shown.session||!exactCurrentCommand(shown,session,r)||!exactCurrentCommand(now,session,r))return;
  const fresh=now.hud.commands.find(x=>x.token===r.token),prior=shown.hud.commands.find(x=>x.token===r.token);
  if(!samePrice(fresh,r)||!samePrice(prior,r)||!isNativePlan(fresh))return;
  const matches=[...host.querySelectorAll('button[data-actual-token][data-actual-action]')].filter(b=>b.dataset.actualToken===r.token&&b.dataset.actualAction===r.action&&b.getAttribute('aria-label')===r.label&&visibility(b));
  if(matches.length!==1){context.textContent='指令卡不在目前可見頁面。返回戰場，請使用原生分類／翻頁再次查看。';return;}
  dismiss();clearMark();marked=matches[0];marked.classList.add('vc-dev-highlight');marked.focus({preventScroll:true});markTimer=setTimeout(clearMark,2400);
 }
 function sync(){
  const shown=getShown(),on=enabled(),data=campaignRows(shown);
  phase.disabled=!on;
  phase.title=data?'時代 '+(data.age??'—')+' · 點查看發展路線':'目前不可查看發展路線';
  if(!on||!data||(!overlay.hidden&&session!==data.session)){dismiss();return;}
  if(overlay.hidden)return;
  const sig=JSON.stringify([data.age,data.bank,data.pending,data.status,data.selectedWorkers,data.sites,data.rows.map(x=>[x.row.token,x.row.action,x.row.label,x.cost]),shown.hud.deck_category??null]);if(sig===key)return;key=sig;
  stepEls.forEach((n,i)=>{const done=data.age!==null&&data.age>i+1,active=data.age===i+1;n.classList.toggle('vc-dev-age-current',active);n.classList.toggle('vc-dev-age-done',done);if(active)n.setAttribute('aria-current','step');else n.removeAttribute('aria-current');});
  stages.replaceChildren();for(const s of data.sites){const d=E('div','vc-dev-site'),n=E('strong',null,SITE[s.kind]),v=E('span',null,s.finished||s.building?('已見 '+s.finished+' 完成 · '+s.building+' 建造中'):'目前未見');d.classList.toggle('vc-dev-complete',s.finished>0);d.append(n,v);stages.append(d);}
  const visibleBarracks=data.sites.find(s=>s.kind==='barracks');
  const lead=data.pending?((SITE[data.pending]??'指定目標')+'：返回戰場按原生提示選位置。'):(data.age===1?
   (visibleBarracks?.finished?'已見完成兵營。以原生時代 II 指令顯示為準。':'先選村民，在建造分類建兵營並等候完工；之後查看時代 II 指令。'):
   data.age===2?'時代 II：選村民建農田，完成後選農田查看行會研發。':'在原生指揮台選取設施及部隊，按目前解鎖指令行動。');
  context.replaceChildren(E('strong',null,lead),E('small',null,data.selectedWorkers?'已選 '+data.selectedWorkers+' 位目前可見村民':'建造時先選擇村民。'));
  if(data.status)context.append(E('small','vc-dev-native',data.status));
  cmdList.replaceChildren();
  if(!data.rows.length)cmdList.append(E('p','vc-dev-empty',data.selectedWorkers?'返回戰場，開啟指令分類查看原生可用建造項目。':'選村民查看建造；取消選取或選主城查看時代／招募指令。'));
  for(const {row,cost} of data.rows){
   const b=E('button','vc-dev-command');b.type='button';b.setAttribute('aria-label','查看實際指令 '+row.label);const h=E('strong',null,LABELS[row.action]??row.label),desc=E('small',null,row.label.replace(/\n/g,' · ')),chips=E('span','vc-dev-costs');b.append(h,desc);
   if(cost){for(let i=0;i<3;i++)if(cost[i]){const chip=E('span','vc-dev-cost',NAME[i]+' '+cost[i]);const n=Math.max(0,cost[i]-data.bank[i]);chip.classList.toggle('vc-dev-cost-short',n>0);chip.setAttribute('aria-label',NAME[i]+' '+cost[i]+(n?' 尚欠 '+n:''));if(n)chip.append(E('small',null,' 欠 '+n));chips.append(chip);}b.append(chips);}
   b.append(E('span','vc-dev-card-verb','定位指令卡 ›'));b.onclick=e=>focusCard(e,row);cmdList.append(b);
  }
 }
 phase.addEventListener('click',open);close.addEventListener('click',e=>{if(e.isTrusted)dismiss(true);});
 overlay.addEventListener('click',e=>{if(e.isTrusted&&e.target===overlay)dismiss(true);});
 overlay.addEventListener('keydown',e=>{if(e.isTrusted&&e.key==='Escape'){e.preventDefault();dismiss(true);}});
 return {sync,hide(){dismiss();clearMark();},dispose(){disposed=true;dismiss();clearMark();phase.removeEventListener('click',open);overlay.remove();}};
}
'''
STYLE=r'''
.vc-battle .vc-dev-toggle{pointer-events:auto;cursor:pointer;min-width:44px;min-height:44px;text-align:center;position:relative}
.vc-battle .vc-dev-toggle strong::after{content:" ›";color:#ead096;font-weight:700}
.vc-battle .vc-dev-toggle[aria-expanded="true"]{outline:2px solid #f1d59a;outline-offset:1px}
.vc-battle .vc-dev-overlay{position:absolute;inset:0;z-index:20;display:grid;place-items:center;padding:max(9px,env(safe-area-inset-top)) max(9px,env(safe-area-inset-right)) max(9px,env(safe-area-inset-bottom)) max(9px,env(safe-area-inset-left));background:#0b1614ad;pointer-events:auto;touch-action:pan-y}
.vc-battle .vc-dev-card{width:min(620px,100%);max-height:100%;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;border:1px solid #d2b77d;box-shadow:0 12px 28px #0009,inset 0 0 0 3px #182621;background:linear-gradient(145deg,#3a4737,#1d2d26 52%,#121b19);padding:10px 12px;border-radius:5px;color:#f0e8d1;display:grid;gap:7px;scrollbar-width:thin}
.vc-dev-header{display:flex;justify-content:space-between;align-items:center;gap:8px;border-bottom:1px solid #a7895160;padding-bottom:5px}
.vc-dev-title span{color:#b7a579;font-size:10px;letter-spacing:.08em}.vc-dev-title h2{font:700 21px/1.05 Georgia,serif;letter-spacing:.07em;color:#f7dfa6;margin:3px 0}
.vc-battle .vc-dev-close{background:linear-gradient(#63563c,#332d22);border-color:#b9a06b;font-size:11px;white-space:nowrap}
.vc-dev-timeline{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}
.vc-dev-age{padding:5px 6px;border:1px solid #7d80635e;background:#12211b9e;display:grid;grid-template-columns:27px minmax(0,1fr);gap:4px;align-items:center;color:#aabdac}
.vc-dev-age b{font:700 18px/1.1 Georgia,serif;color:#b0a37d;text-align:center;border-right:1px solid #907e585e;padding-right:4px}
.vc-dev-age span{font-size:11px;overflow-wrap:anywhere}.vc-dev-age-current{border-color:#d4b77d;box-shadow:inset 0 0 0 1px #d4b77d33;color:#ffe9b4;background:#4a4125}.vc-dev-age-current b{color:#ffe1a0}
.vc-dev-age-done{border-color:#85a67c;color:#c7e6bc}.vc-dev-age-done b{color:#c7e6bc}
.vc-dev-stages{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}
.vc-dev-site{background:#131e1bc9;border:1px solid #92805d62;padding:4px 5px;display:grid;gap:2px;min-width:0}.vc-dev-site strong{font-size:12px;color:#f3dda9}.vc-dev-site span{font-size:10px;line-height:1.12;color:#b7c3b2}.vc-dev-site.vc-dev-complete{border-color:#8bac81}
.vc-dev-context{display:grid;gap:3px;border-left:3px solid #c8a86b;padding:5px 7px;background:#111d1a9c}.vc-dev-context strong{font-size:12px;color:#f5dfb1}.vc-dev-context small{font-size:11px;color:#afc1ae}.vc-dev-context .vc-dev-native{color:#efe4d0}
.vc-dev-card h3{font-size:12px;color:#d6c08d;margin:1px 0 0;letter-spacing:.07em}
.vc-dev-commands{display:grid;grid-template-columns:repeat(auto-fit,minmax(136px,1fr));gap:5px}
.vc-battle .vc-dev-command{display:grid;gap:2px;justify-items:start;text-align:left;min-height:48px;padding:5px 7px;background:linear-gradient(145deg,#4b4e36,#27362d);border-color:#ab9967;line-height:1.15}
.vc-dev-command strong{color:#ffe8b3;font-size:13px}.vc-dev-command>small{font-size:10px;color:#e3d6b8;overflow-wrap:anywhere}.vc-dev-card-verb{font-size:10px;color:#d6c392;justify-self:end}
.vc-dev-costs{display:flex;flex-wrap:wrap;gap:3px}.vc-dev-cost{font-size:10px;background:#15251f;border:1px solid #867849;padding:2px 4px;white-space:nowrap;color:#e2ebc8}.vc-dev-cost-short{color:#ffbaa5;border-color:#9b6b57}
.vc-dev-note,.vc-dev-empty{font-size:10px;line-height:1.3;color:#b7c3b1;margin:0}.vc-dev-empty{grid-column:1/-1;padding:7px;border:1px dashed #94825b7f}
.vc-battle .vc-cmd.vc-dev-highlight{outline:3px solid #ffdf83!important;outline-offset:-3px;box-shadow:0 0 14px #f9d5788c}
@media(max-width:580px) and (orientation:landscape){.vc-dev-card{padding:6px 8px;gap:5px}.vc-dev-title h2{font-size:17px}.vc-dev-age{padding:3px 4px}.vc-dev-site{padding:3px}.vc-dev-context{padding:3px 5px}.vc-dev-commands{grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:4px}}
@media(orientation:portrait){.vc-dev-stages{grid-template-columns:repeat(2,minmax(0,1fr))}.vc-dev-age{grid-template-columns:1fr;text-align:center}.vc-dev-age b{border-right:0}.vc-dev-timeline{gap:3px}}
'''
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R5 campaign anchor mismatch: '+a[:100])
    return s.replace(a,b,1)
def transform_console(s):
    s=once(s,'import {actualPrice} from " ./verified-command-portraits.mjs";'.replace('" ./','"./'),'import {actualPrice} from "./verified-command-portraits.mjs";\nimport {mountCampaignGuide,contextHint} from "./compatibility-expansion-campaign-r5.mjs";')
    s=once(s,'const phase=make("div","vc-phase")','const phase=make("button","vc-phase")')
    s=once(s,'phase.append(age,timer);','phase.type="button";phase.append(age,timer);')
    s=once(s,'const listeners=[];function listen(e,type,fn,options)','const campaign=mountCampaignGuide({host,phase,getShown:()=>snapshot,getCurrent:()=>client.snapshot,ready:available,resetGesture});\n const listeners=[];function listen(e,type,fn,options)')
    s=once(s,'msg.textContent=s.hud.status||"";','msg.textContent=[s.hud.status,contextHint(s,!!placement?.scope(s))].filter(Boolean).join(" · ");')
    # Campaign update follows native buttons so focus finds the rendered deck only.
    s=once(s,'buttons();drawMap(s);','buttons();campaign.sync();drawMap(s);')
    # Independent exact partial anchors avoid conflicts with other overlay transforms.
    s=once(s,'if(!s?.active){atlas.hide();','if(!s?.active){campaign.hide();atlas.hide();')
    s=once(s,'atlas.hide();economy.close();','campaign.hide();atlas.hide();economy.close();')
    s=once(s,'atlas.dispose();economy.dispose();','campaign.dispose();atlas.dispose();economy.dispose();')
    return s
def transform_html(s):
    a='<link rel="stylesheet" href="runtime/royal-action-cards-r4.css">'
    return once(s,a,a+'\n<link rel="stylesheet" href="'+CSS+'">')
def overlay(p=None):
    return {MODULE:JS.encode(),CSS:STYLE.encode()}
