"""R8 live command deck: selected facility/production context, explicit funding
readout and correlated input acknowledgement. Never issue extra native commands."""
MODULE="runtime/compatibility-command-desk-r8.mjs"
def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R8 command desk exact anchor "+a[:120])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'import {mountSelectionIntelligence}', 'import {mountNativeCommandDesk,commandDeckContext,commandFunding} from "./compatibility-command-desk-r8.mjs";\nimport {mountSelectionIntelligence}')
    s=once(s,'const worldFeedback=mountWorldFeedback({host,canvas});installStableCommandStyle(host);',
      'const worldFeedback=mountWorldFeedback({host,canvas});installStableCommandStyle(host);\n const commandDesk=mountNativeCommandDesk({host,msg});')
    s=once(s,'const msg=make("div","vc-message"),box=make("div","vc-box");','const msg=make("div","vc-message"),msgText=make("span"),box=make("div","vc-box");msg.append(msgText);')
    if s.count('msg.textContent=')!=3:raise ValueError("R8 message text anchors")
    s=s.replace('msg.textContent=','msgText.textContent=')
    s=once(s,'function refreshCommandCards(){\n  const enabled=available();',
      'function refreshCommandCards(){\n  const enabled=available();\n  const deckContext=commandDeckContext(snapshot);\n  commandDesk.deck(deck,deckContext);')
    s=once(s,'const p=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);',
      'const p=observedCostStatus(cmd,snapshot.hud.bank,actualPrice);\n   commandDesk.funding(b,cmd,commandFunding(cmd,snapshot.hud.bank),deckContext);')
    s=once(s,'const rid=client.command(cmd.token);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});',
      'const intended=client.snapshot;const rid=client.command(cmd.token);commandDesk.sent(rid,intended,cmd);onGesture({type:"command",request_id:rid,token:cmd.token,action:cmd.action});')
    s=once(s,'const rid=client.command(row.token);onGesture({type:"command",request_id:rid,token:row.token,action:row.action});',
      'const intended=cur;const rid=client.command(row.token);commandDesk.sent(rid,intended,row);onGesture({type:"command",request_id:rid,token:row.token,action:row.action});')
    s=once(s,'if(!s?.active){intelligence.hide();','if(!s?.active){commandDesk.clear();intelligence.hide();')
    # Keep native status and context hint as existing text, never replace it with
    # a guessed outcome; actual request feedback is its own read-only sibling.
    s=once(s,'snapshot=s;result=r;worldFeedback.sync(s,renderReady());',
      'snapshot=s;result=r;commandDesk.sync(s,renderReady());worldFeedback.sync(s,renderReady());')
    s=once(s,'reply(p){if(placement?.reply(p))return;', 'reply(p){if(commandDesk.reply(p))return;if(placement?.reply(p))return;')
    s=once(s,'hide(){intelligence.hide();','hide(){commandDesk.clear();intelligence.hide();')
    s=once(s,'dispose(){intelligence.dispose();','dispose(){commandDesk.dispose();intelligence.dispose();')
    return s

def overlay(p):return {MODULE:JS.encode()}

JS=r"""
import {actualPrice} from "./verified-command-portraits.mjs";
import {mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
import {SITE_LABEL,ACTOR_LABEL} from "./premium-console-presentation.mjs";
const BANK=["糧食","木材","鐵礦"];
const safe=n=>Number.isSafeInteger(n)&&n>=0;
const CATS={build:"建造",train:"訓練",economy:"資源"};
const text=(el,t)=>{if(el.textContent!==t)el.textContent=t;};
const attr=(el,k,v)=>{if(el.getAttribute(k)!==v)el.setAttribute(k,v);};
const label=row=>String(row.label).replace(/\s+/g," ").trim().slice(0,38);
const active=s=>s?.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==="battle"&&safe(s.session)&&safe(s.seat)&&Array.isArray(s.hud.selected)&&Array.isArray(s.hud.commands);
const visible=(s,a)=>Array.isArray(a.cell)&&a.cell.length===2&&a.cell.every(Number.isSafeInteger)&&mapCellCurrent(s.terrain,a.cell);
const actions=h=>h.commands.filter(r=>["command","grand_slot"].includes(r.method)&&typeof r.label==="string"&&typeof r.token==="string"&&h.commands.filter(c=>c.token===r.token).length===1);
export function commandFunding(row,bank){
 const p=actualPrice(row);
 if(!p||!Array.isArray(bank)||bank.length!==3||!bank.every(safe))return null;
 const lacks=p.map((v,i)=>Math.max(0,v-bank[i]));
 const funded=lacks.every(v=>v===0);
 return {funded,lacks,price:p,summary:funded?"資源足夠":lacks.map((v,i)=>v?BANK[i]+"欠 "+v:"").filter(Boolean).join(" · ")};
}
export function commandDeckContext(s){
 if(!active(s))return null;
 const h=s.hud,sel=h.selected;
 let title="目前分類",kind="other",complete=null,id=null;
 if(sel.length===0&&safe(h.facility)){
   const rows=(s.sites??[]).filter(a=>a.id===h.facility&&a.owner===s.seat&&a.selected===true&&typeof a.done==="boolean"&&visible(s,a));
   if(rows.length!==1)return null;
   const a=rows[0];title=SITE_LABEL[a.kind]??a.kind;complete=a.done;kind="facility";id=a.id;
 }else if(sel.length>0&&new Set(sel).size===sel.length&&sel.every(safe)){
   const rows=(s.actors??[]).filter(a=>sel.includes(a.id)&&a.seat===s.seat&&a.selected===true&&visible(s,a));
   if(rows.length!==sel.length||new Set(rows.map(a=>a.id)).size!==rows.length)return null;
   kind=rows.every(a=>a.kind==="worker")?"worker":"actor";
   title=rows.length===1?(ACTOR_LABEL[rows[0].kind]??rows[0].kind):rows.length+" 個單位";
 }
 const category=Object.hasOwn(CATS,h.deck_category)?h.deck_category:null;
 const rows=actions(h),training=h.commands.filter(r=>r.method==="set_deck_category"&&r.action==="train");
 const recommendTrain=kind==="facility"&&complete&&category!=="train"&&training.length===1;
 const paid=rows.map(r=>commandFunding(r,h.bank)).filter(Boolean);
 const actionCount=rows.length,funded=paid.filter(p=>p.funded).length;
 const context=kind==="facility"?title+(complete?" · 已完成":" · 建造中"):title;
 return {kind,id,complete,title:context,category,recommendTrain,actionCount,paid:paid.length,funded};
}
export function classifyCommandReply(p,q){
 if(!q||!p||p.session!==q.session||p.request_id!==q.id||p.snapshot?.session!==q.session||!p.snapshot.hud||typeof p.accepted!=="boolean")return null;
 if(!p.accepted)return {tone:"error",copy:q.label+" · 原生未接收；"+(typeof p.reason==="string"?p.reason.slice(0,65):"請再確認")};
 const h=p.snapshot.hud;
 // Native command receipt acknowledges routed input, never completion or charge.
 // Only the matching native state may confirm actual build targeting/category.
 if(q.method==="set_deck_category"&&h.deck_category===q.action)return {tone:"success",copy:"已切換："+q.label};
 if(q.method==="presentation_control"&&["deck_open","deck_close"].includes(q.action)){
   const expected=q.action==="deck_open"?"deck_close":"deck_open";
   if(h.commands?.some(r=>r.method==="presentation_control"&&r.action===expected))return {tone:"success",copy:q.action==="deck_open"?"已開啟指令欄":"已收起指令欄"};
 }
 if((q.method==="command"||q.method==="grand_slot")&&typeof h.pending==="string"&&h.pending&&h.pending!==q.previousPending)return {tone:"success",copy:q.label+" · 已進入原生目標模式"};
 if(typeof h.status==="string"&&h.status.trim()&&h.status!==q.previousStatus)return {tone:"neutral",copy:q.label+" · "+h.status.slice(0,86)};
 return {tone:"neutral",copy:q.label+" · 已送達原生指令"};
}
const CSS=`
/* Desk uses existing native cards; no duplicate click surfaces, no flow changes
   during a native press (text badges are fixed positioned and pointer inert). */
.vc-battle.vc-command-r2 .vc-native-command-r8{position:relative;isolation:isolate}
.vc-battle.vc-command-r2 .vc-native-command-r8[data-funding-r8="funded"]{box-shadow:inset 0 2px 0 #afce7f, inset 0 0 0 1px #a6bc7755,0 2px 4px #0008!important}
.vc-battle.vc-command-r2 .vc-native-command-r8[data-funding-r8="short"]{box-shadow:inset 0 2px 0 #c9785e,inset 0 0 0 1px #b2664f88,0 2px 4px #0008!important}
.vc-battle.vc-command-r2 .vc-native-budget-r8{position:absolute;top:4px;right:4px;max-width:calc(100% - 8px);font:800 9px/1.1 system-ui,sans-serif;z-index:1;pointer-events:none;padding:2px 4px;background:#203824;color:#e4f3c1;border:1px solid #a5be75;border-radius:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-shadow:0 1px 3px #0009}
.vc-battle.vc-command-r2 [data-funding-r8="short"]>.vc-native-budget-r8{background:#48251e;color:#ffd0b1;border-color:#db9b7f}
.vc-battle.vc-command-r2 .vc-native-budget-r8[hidden]{display:none!important}
.vc-battle.vc-command-r2 .vc-native-train-r8:not([aria-pressed="true"]){outline:1px solid #d4c17c;outline-offset:-3px}
.vc-battle.vc-command-r2 .vc-field-action-rail .vc-field-rail-caption{font-weight:800;letter-spacing:0;min-height:1.18em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.vc-battle.vc-command-r2 .vc-command-receipt-r8{display:block;font:700 11px/1.22 system-ui,sans-serif;padding-top:4px;margin-top:3px;border-top:1px solid #a58c5966;color:#ffdea2;overflow-wrap:anywhere}
.vc-battle.vc-command-r2 .vc-command-receipt-r8[data-tone="success"]{color:#d5edab}
.vc-battle.vc-command-r2 .vc-command-receipt-r8[data-tone="error"]{color:#ffc0a4}
.vc-battle.vc-command-r2 .vc-command-receipt-r8[hidden]{display:none!important}
@media(max-width:760px) and (orientation:landscape){
.vc-battle.vc-command-r2 .vc-native-budget-r8{font-size:8px;top:3px;right:3px;padding:1px 3px;}
.vc-battle.vc-command-r2 .vc-deck.vc-field-grouped:not(:has(.vc-field-action-buttons>.vc-cmd:nth-child(3))) .vc-native-command-r8>.vc-native-budget-r8{top:2px;left:2px;right:auto;max-width:35px}
}
@media(max-width:480px) and (orientation:portrait){.vc-battle.vc-command-r2 .vc-native-budget-r8{font-size:8px;padding:1px 3px}}
`;
export function mountNativeCommandDesk({host,msg}){
 const style=document.createElement("style");style.textContent=CSS;host.append(style);
 // Existing absolute message owns battlefield footprint; receipt sits in it,
 // apart from native status text and is never a second command action.
 const out=document.createElement("span");out.className="vc-command-receipt-r8";out.setAttribute("role","status");out.setAttribute("aria-live","polite");out.hidden=true;
 msg.append(out);
 let pending=null,session=null,timer=null,generation=0;
 function attach(){if(out.parentNode!==msg)msg.append(out);}
 function cleanupTimer(){if(timer!==null){clearTimeout(timer);timer=null;}}
 function clear(){cleanupTimer();pending=null;generation++;out.hidden=true;out.textContent="";delete out.dataset.tone;}
 function display(tone,copy,ttl=0){
  attach();cleanupTimer();out.dataset.tone=tone;text(out,copy);out.hidden=false;
  const epoch=++generation;if(ttl)timer=setTimeout(()=>{if(generation===epoch)clear();},ttl);
 }
 function deck(el,ctx){
  const rail=el.querySelector(".vc-field-action-rail .vc-field-rail-caption");
  if(!rail)return;
  const suffix=ctx?.paid?" · "+ctx.funded+"/"+ctx.paid+" 資源足":"";
  const head=ctx?.kind==="facility"?(ctx.complete?"設施已完成":"設施建造中"):ctx?.category?CATS[ctx.category]:"原生指令";
  text(rail,head+suffix);attr(rail,"title",(ctx?.title??"原生指令")+suffix);
 }
 function funding(b,row,f,ctx){
  b.classList.toggle("vc-native-command-r8",!!f);
  b.classList.toggle("vc-native-train-r8",!!(ctx?.recommendTrain&&row.method==="set_deck_category"&&row.action==="train"));
  let badge=b.querySelector(".vc-native-budget-r8");
  if(!f){if(badge)badge.remove();delete b.dataset.fundingR8;b.removeAttribute("aria-description");return;}
  if(!badge){badge=document.createElement("span");badge.className="vc-native-budget-r8";badge.setAttribute("aria-hidden","true");b.append(badge);}
  b.dataset.fundingR8=f.funded?"funded":"short";text(badge,f.funded?"足夠":"欠資源");
  attr(b,"aria-description",f.summary+"；付款及指令結果以原生回報為準");
 }
 return {deck,funding,
  sync(s,ready){if(!ready||!active(s)||session!==s.session){clear();session=s?.session??null;}attach();},
  sent(id,s,row){if(!active(s)||!safe(id)||id===0||!row?.label)return;
   session=s.session;pending={id,session:s.session,label:label(row),method:row.method,action:row.action,previousStatus:s.hud.status,previousPending:s.hud.pending};
   display("waiting",pending.label+" · 等候原生回覆",0);const target=pending;timer=setTimeout(()=>{if(pending===target){pending=null;display("neutral",target.label+" · 暫未確認，查看戰場狀態",4000);}},2800);
  },
  reply(p){const r=classifyCommandReply(p,pending);if(!r)return false;pending=null;display(r.tone,r.copy,4000);return true;},
  clear,dispose(){clear();out.remove();style.remove();}
 };
}
"""
