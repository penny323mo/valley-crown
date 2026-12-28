"""R12 native production console, no additional commands or synthetic training queue.
Retain R11 navigator controls and R11 handoff selector; add task-specific native
order receipts and clear unit-card funding. Native receipt and queue inference
remain separate: never assert exact payment or spawn from a routed-input ack.
"""
from pathlib import Path

CMD='runtime/compatibility-command-desk-r12.mjs'
NAV='runtime/compatibility-production-navigator-r12.mjs'

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R12 UI anchor "+str(s.count(a))+": "+a[:100])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'from "./compatibility-command-desk-r8.mjs";',
             'from "./compatibility-command-desk-r12.mjs";')
    s=once(s,'import {mountProductionHandoff} from "./compatibility-production-navigator-r11.mjs";',
             'import {mountProductionHandoff} from "./compatibility-production-navigator-r12.mjs";')
    return s

def transform_command(s):
    s=once(s,'const CATS={build:"建造",train:"訓練",economy:"資源"};',
             'const CATS={build:"建造",train:"訓練",economy:"資源"};\n'+NATIVE_TRAIN)
    s=once(s,'if(!p.accepted)return {tone:"error",copy:q.label+" · 原生未接收；"+(typeof p.reason==="string"?p.reason.slice(0,65):"請再確認")};',
             'if(q.training){const exact=classifyTrainingReply(p,q);if(exact)return exact;}\n if(!p.accepted)return {tone:"error",copy:q.label+" · 原生未接收；"+(typeof p.reason==="string"?p.reason.slice(0,65):"請再確認")};')
    s=once(s,'const context=kind==="facility"?title+(complete?" · 已完成":" · 建造中"):title;\n return {kind,id,complete,title:context,category,recommendTrain,actionCount,paid:paid.length,funded};',
             'const context=kind==="facility"?title+(complete?" · 已完成":" · 建造中"):title;\n const site=kind==="facility"?(s.sites??[]).find(a=>a.id===id&&a.owner===s.seat&&a.selected===true&&a.done===true):null;\n const production=site&&TRAIN_FACILITY.has(site.kind)?{kind:site.kind,id:site.id}:null;\n return {kind,id,complete,title:context,category,recommendTrain,actionCount,paid:paid.length,funded,production};')
    s=once(s,'const CSS=`', 'const CSS=`\n'+CARD_CSS)
    s=once(s,'const head=ctx?.kind==="facility"?(ctx.complete?"設施已完成":"設施建造中"):ctx?.category?CATS[ctx.category]:"原生指令";',
             'const head=ctx?.production?FACILITY[ctx.production.kind]+" #"+ctx.production.id+" · 生產":ctx?.kind==="facility"?(ctx.complete?"設施已完成":"設施建造中"):ctx?.category?CATS[ctx.category]:"原生指令";')
    s=once(s,'b.classList.toggle("vc-native-command-r8",!!f);',
             '''const train=trainingRow(ctx?.production?.kind,row);
  if(train){b.dataset.productionRole=train.role;b.dataset.productionFunding=f?(f.funded?"funded":"short"):"unknown";}
  else{delete b.dataset.productionRole;delete b.dataset.productionFunding;}
  let role=b.querySelector(".vc-production-role-r12");
  if(train){if(!role){role=document.createElement("span");role.className="vc-production-role-r12";role.setAttribute("aria-hidden","true");b.append(role);}text(role,train.role+(f?"":" · 未有價格"));}
  else if(role)role.remove();
  b.classList.toggle("vc-native-command-r8",!!f);''')
    s=once(s,'if(!f){if(badge)badge.remove();delete b.dataset.fundingR8;b.removeAttribute("aria-description");return;}',
             'if(!f){if(badge)badge.remove();delete b.dataset.fundingR8;if(train)attr(b,"aria-description",train.role+"；原生未提供價格及隊列");else b.removeAttribute("aria-description");return;}')
    s=once(s,'attr(b,"aria-description",f.summary+"；付款及指令結果以原生回報為準");',
             'attr(b,"aria-description",(train?train.role+"；":"")+f.summary+"；付款及指令結果以原生回報為準");')
    s=once(s,'pending={id,session:s.session,label:label(row),method:row.method,action:row.action,previousStatus:s.hud.status,previousPending:s.hud.pending};',
             'pending={id,session:s.session,label:label(row),method:row.method,action:row.action,previousStatus:s.hud.status,previousPending:s.hud.pending,training:captureTraining(s,row)};')
    s=once(s,'display("waiting",pending.label+" · 等候原生回覆",0);',
             'display("waiting",pending.training?pending.training.name+" #"+pending.training.site+" · "+pending.label+"：等候原生回覆":pending.label+" · 等候原生回覆",0);')
    return s

NATIVE_TRAIN=r'''
const FACILITY=Object.freeze({barracks:"兵營",stable:"馬廄",range:"射箭場",siege_workshop:"工場"});
const TRAIN_FACILITY=new Set(Object.keys(FACILITY));
const TRAIN_ROLE=Object.freeze({
 spear:{role:"長矛步兵",sites:["barracks"]},bow:{role:"遠程弓兵",sites:["barracks","range"]},
 horse:{role:"近戰騎兵",sites:["stable"]},armour:{role:"重甲步兵",sites:["barracks"]},
 siege_crew:{role:"攻城兵",sites:["siege_workshop"]}
});
const validBank=b=>Array.isArray(b)&&b.length===3&&b.every(safe);
export function trainingRow(kind,row){
 const entry=Object.hasOwn(TRAIN_ROLE,row?.action)?TRAIN_ROLE[row.action]:null;
 // Do not classify other commands, names, costs or availability from the label.
 return row?.method==="command"&&entry?.sites.includes(kind)?entry:null;
}
function selectedTrainingSite(s){
 if(!active(s)||s.hud.selected.length!==0||!safe(s.hud.facility)||s.hud.pending)return null;
 const rows=(s.sites??[]).filter(a=>a.id===s.hud.facility&&a.owner===s.seat&&a.selected===true&&a.done===true&&TRAIN_FACILITY.has(a.kind)&&visible(s,a));
 return rows.length===1?rows[0]:null;
}
export function captureTraining(s,row){
 const site=selectedTrainingSite(s);
 if(!site||!trainingRow(site.kind,row)||s.hud.commands.filter(c=>c.token===row.token&&c.action===row.action&&c.method===row.method&&c.label===row.label).length!==1)return null;
 return {site:site.id,kind:site.kind,name:FACILITY[site.kind],seat:s.seat,bank:validBank(s.hud.bank)?s.hud.bank.slice():null,cost:actualPrice(row),tick:s.tick};
}
export function classifyTrainingReply(p,q){
 const t=q?.training;
 if(!t||p?.session!==q.session||p.request_id!==q.id||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 const head=t.name+" #"+t.site+" · "+q.label+"：";
 if(!p.accepted)return {tone:"error",copy:head+"原生未接收"};
 const s=p.snapshot,site=selectedTrainingSite(s);
 if(!site||site.id!==t.site||site.kind!==t.kind||site.owner!==t.seat)return {tone:"neutral",copy:head+"已送達；未確認所選設施的排隊結果"};
 const native=s.hud.status;
 // Exact source strings: selected-site branch in frontier_team_view.gd.
 // Grand economy has an alternate exact generic success string.
 const routed=native==="已排入所選"+t.name+"訓練。"||native==="已排入訓練。";
 const refused=typeof native==="string"&&(native==="所選"+t.name+"未能訓練：檢查資源、人口或隊列。"||native==="未能訓練：檢查建築、資源同人口。"||native==="所選建築已唔能夠訓練。"||native==="所選建築唔喺視野內，請重新揀。"||native==="所選建築唔能夠訓練呢個兵種。");
 const debit=validBank(t.bank)&&validBank(t.cost)&&validBank(s.hud.bank)&&t.cost.every((v,i)=>t.bank[i]-s.hud.bank[i]===v);
 // A repeated old success/error status is not new proof. Same-tick matching
 // cost may corroborate a repeated success; otherwise leave result unconfirmed.
 const fresh=native!==q.previousStatus;
 if(routed&&(fresh||(debit&&s.tick===t.tick)))return {tone:"success",copy:head+"原生回報已排入；隊列數量／時間未提供"};
 if(refused&&fresh)return {tone:"error",copy:head+native};
 return {tone:"neutral",copy:head+"已送達；未確認加入隊列"};
}
'''
CARD_CSS=r'''
.vc-battle.vc-command-r2 .vc-cmd[data-production-role]{background:radial-gradient(ellipse at 50% 18%,#667d72 0%,#344c47 43%,#172929 100%)!important;border-color:#d2ba7a!important}
.vc-battle.vc-command-r2 .vc-cmd[data-production-role][data-production-funding="short"]{background:radial-gradient(ellipse at 50% 18%,#795e4b 0%,#40332d 47%,#211f1e 100%)!important;border-color:#d18b6e!important}
.vc-battle.vc-command-r2 .vc-cmd[data-production-role][data-production-funding="unknown"]{border-color:#879a96!important}
.vc-battle.vc-command-r2 .vc-production-role-r12{font:700 9px/1.05 system-ui,sans-serif;color:#b4d1c4;max-width:100%;white-space:normal;text-align:center;pointer-events:none}
.vc-battle.vc-command-r2 .vc-cmd[data-production-funding="short"] .vc-production-role-r12{color:#f0ba9e}
.vc-battle.vc-command-r2 .vc-cmd[data-production-role]:active{background:linear-gradient(#776141,#31291a)!important}
'''

def transform_nav(s):
    # Preserve R11 locator/filter implementation and all established selectors.
    s=once(s,'if(opens.length===1)return {kind:"deck",text:"下一步：按「"+opens[0].label.replace(/\\s+/g," ").trim()+"」睇原生設施指令",id:row.id};',
             'if(opens.length===1)return {kind:"deck",text:row.military?"軍事 #"+row.id+" · 點指令開始訓練": "設施 #"+row.id+" · 點指令",id:row.id};')
    s=once(s,'if(row.military&&train.length===1&&s.hud.deck_category!=="train")return {kind:"train",text:"下一步：點「"+train[0].label.replace(/\\s+/g," ").trim()+"」查閱原生訓練指令",id:row.id};',
             'if(row.military&&train.length===1&&s.hud.deck_category!=="train")return {kind:"train",text:"軍事 #"+row.id+" · 點「"+train[0].label.replace(/\\s+/g," ").trim()+"」",id:row.id};')
    s=once(s,'return {kind:"actions",text:"本頁 "+actions.length+" 個原生指令"+(n===null||!costs.length?"":" · "+n+"/"+costs.length+" 項已知價格資源足夠")+"；隊列以原生回報為準",id:row.id};',
             'return {kind:"actions",text:(row.military?"軍事":"設施")+" #"+row.id+" · "+(n===null||!costs.length?actions.length+" 項指令":n+"/"+costs.length+" 項資源足夠")+(row.military?"；隊列未提供":""),id:row.id};')
    s=once(s,'const el=E("p","vc-production-handoff-r11");el.hidden=true;inspectorText.insertBefore(el,before);',
             'const el=E("p","vc-production-handoff-r11 vc-production-handoff-r12");el.hidden=true;el.style.cssText="margin:1px 0 0;padding:2px 4px;border-left:2px solid #ccba7e;background:#344939a6;color:#f4dfa8;font:700 10px/1.12 system-ui,sans-serif;overflow-wrap:anywhere";inspectorText.insertBefore(el,before);')
    return s

def overlay(p):
    p=Path(p)
    return {CMD:transform_command((p/'runtime/compatibility-command-desk-r8.mjs').read_text()).encode(),
            NAV:transform_nav((p/'runtime/compatibility-production-navigator-r11.mjs').read_text()).encode()}
