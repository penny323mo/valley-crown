"""R21 economic progression planning rail: native bank and observed sites, explicit
source-rule budget (never use to enable a command), native market quotes only.
No gameplay mutations, no extra paid controls, one guarded camera-only locator.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R21 UI anchor {s.count(a)} {a[:100]}')
    return s.replace(a,b,1)

def transform_console(s):
    return once(s,'./compatibility-economy-ledger-r20.mjs','./compatibility-economy-ledger-r21.mjs')

PLANNING=r'''
// Reference planning costs from the pinned native Model (frontier_team_match.gd):
// AGE2_COST [80,60,30], MARKET_SPEC.cost [0,90,25], GUILD_COST [0,0,40].
// These facts are NOT a command quote and never authorize a transaction.
// Actual command prices still come exclusively from actualPrice(row).
const planningCosts=Object.freeze({
 age:[80,60,30],market:[0,90,25],guild:[0,0,40]
});
const planNames=Object.freeze({age:"時代 II 研發",market:"市集建造",guild:"行會研發"});
const resNames=["糧食","木材","鐵礦"];
export function economicPlanning(p,q){
 if(!p||!q||![1,2,3].includes(p.age)||!Array.isArray(p.bank)||p.bank.length!==3||!p.bank.every(finiteCount)||!Array.isArray(q.sites)||!Array.isArray(q.complete))return null;
 const target=kind=>q.sites.filter(a=>a.kind===kind).sort((a,b)=>Number(b.done)-Number(a.done)||a.id-b.id)[0]??null;
 const barracks=target("barracks"),market=target("market"),farm=target("farm");
 const actualActive=p.rows.filter(r=>["age","build","guild"].includes(r.kind));
 const ageReported=p.status==="時代II研發中。";
 const guildReported=p.status==="行會研發中。";
 const marketReported=p.status==="市集交易中。";
 let plan=null,goal="",instruction="",locator=null;
 if(p.age===1){
   plan="age";goal=barracks?.done?"儲備升級物資":"先完成兵營";
   instruction=barracks?.done?"完成兵營後，點己方主城並開啟原生指令研發。":"選村民建兵營；完成後返回主城。";
   locator=barracks;
   if(ageReported){goal="最近回報：時代研發中";instruction="完成與否以原生時代數為準；請勿重複付款。";}
 }else if(!market?.done){
   plan="market";goal=market?"查看市集工程":"擴展市場經濟";
   instruction=market?"定位可見工程；已付工程不重複建造。":"選村民、切至資源類別，點市集，再揀可見合法空地。若指令未出現，先檢查場上設施。";
   locator=market;
 }else if(p.age===2){
   plan="guild";goal="準備行會研發";
   instruction="選農田；農田累計交付24糧後，原生行會指令才可啟用。";
   locator=farm;
   if(guildReported){goal="最近回報：行會研發中";instruction="完成與否以原生時代數為準；請勿重複付款。";}
 }else{
   goal="時代 III 已達成";instruction="持續運作經濟及軍備；選市集可見交換指令。";locator=market;
 }
 const kind=locator?.kind,name=kind==="barracks"?"兵營":kind==="market"?"市集":kind==="farm"?"農田":null;
 // A site on screen may be absent due to fog, so a missing site is never
 // presented as proof that no such structure exists in the player's empire.
 const row=actualActive.find(r=>(plan==="market"?"build":plan)===r.kind);
 const reference=plan?planningCosts[plan]:null,live=row?.price??null;
 const cost=live??reference,budget=cost?cost.map((need,i)=>({name:resNames[i],have:p.bank[i],need,short:Math.max(0,need-p.bank[i]),fraction:need?Math.min(1,p.bank[i]/need):1})).filter(v=>v.need>0):[];
 const fundingRelevant=!(plan==="age"&&ageReported||plan==="guild"&&guildReported||plan==="market"&&market);
 return {plan,goal,instruction,locator:locator&&name?{id:locator.id,name,done:locator.done}:null,budget:fundingRelevant?budget:[],budgetTitle:plan?planNames[plan]:"",basis:live?"原生指令報價":"固定規則預算 · 非指令報價",marketReported};
}
// Exact native display strings, shown only for a currently exposed unique
// command and a validated selected market. The label supplies the receipt
// estimate; the optional price must independently corroborate paid material.
// Missing/contradictory price means no quote-derived payment arithmetic.
export function marketTradeReadout(row){
 if(row?.kind!=="trade"||typeof row.action!=="string"||typeof row.label!=="string")return null;
 const q=/^([1-9]\d*)([糧木鐵])換([1-9]\d*)([糧木鐵])\s+([1-9]\d*)秒$/.exec(row.label);
 if(!q)return null;
 const symbols=["糧","木","鐵"],from=symbols.indexOf(q[2]),to=symbols.indexOf(q[4]),paid=Number(q[1]),receive=Number(q[3]),seconds=Number(q[5]);
 if(from===to||row.action!=="grand_market_trade"+to||![paid,receive,seconds].every(Number.isSafeInteger))return null;
 if(row.price!==null&&(!Array.isArray(row.price)||row.price.length!==3||row.price.some((n,i)=>n!==(i===from?paid:0))))return null;
 return {from,to,paid,receive,seconds,verifiedPrice:row.price!==null};
}
'''
def transform_economy(s):
    s=once(s,'const fmt=n=>String(n);',PLANNING+'\nconst fmt=n=>String(n);')
    s=once(s,'marketCard.append(marketTitle,marketStatus,nativeRows);tech.append(techTitle,ageTrack,marketCard,explain);',
'''const planCard=node("section","vc-r21-goal-card"),planHead=node("small","vc-r21-goal-kicker","下一步 · 經濟路線"),planTitle=node("strong"),planInstruction=node("small"),budgetTitle=node("small","vc-r21-budget-title"),budgetRows=node("div","vc-r21-budget"),locate=btn("定位","vc-r21-locate");
   planCard.append(planHead,planTitle,planInstruction,budgetTitle,budgetRows,locate);
   locate.hidden=true;locate.addEventListener("click",e=>{const id=Number(locate.dataset.site);if(!locate.hidden&&Number.isSafeInteger(id))go("site",e,id);});
   marketCard.append(marketTitle,marketStatus,nativeRows);tech.append(techTitle,ageTrack,planCard,marketCard,explain);''')
    s=once(s,'const key=JSON.stringify([p.age,p.stages,p.marketId,p.marketBuilt,p.marketBuilding,p.rows,p.status]);','''const plan=economicPlanning(p,deriveEconomy(s));
   const key=JSON.stringify([p.age,p.stages,p.marketId,p.marketBuilt,p.marketBuilding,p.rows,p.status,plan]);''')
    s=once(s,'text(techTitle,"文明進程 · 原生時代 "+ageName(p.age));','''text(techTitle,"文明進程 · 時代 "+ageName(p.age));tech.dataset.r21Plan=plan?.plan??"";
   planCard.hidden=!plan;if(plan){
    text(planTitle,plan.goal);text(planInstruction,plan.instruction);budgetTitle.hidden=plan.budget.length===0;
    text(budgetTitle,plan.budgetTitle+" · "+plan.basis);budgetRows.replaceChildren();
    for(const v of plan.budget){const item=node("div","vc-r21-budget-row");item.dataset.short=String(v.short);item.dataset.need=String(v.need);item.dataset.have=String(v.have);
      const line=node("div","vc-r21-budget-line"),track=node("div","vc-r21-budget-track"),fill=node("span"),label=node("b",null,v.name),number=node("span",null,v.have+" / "+v.need+(v.short?" · 欠"+v.short:" · 達預算"));
      fill.style.width=(100*v.fraction)+"%";track.append(fill);line.append(label,number);item.append(line,track);budgetRows.append(item);}
    locate.hidden=!plan.locator;locate.dataset.site=plan.locator?String(plan.locator.id):"";text(locate,plan.locator?"定位"+plan.locator.name+" #"+plan.locator.id:"定位");
   }''')
    s=once(s,'row.append(node("b",null,r.label),node("small",null,r.kind==="source"?"只揀來源 · 未付款":r.kind==="build"?"選址後付款 · "+priceCopy(r.price):r.paidOnTap?"點原生卡付款 · "+priceCopy(r.price):"按原生指令回報"));nativeRows.append(row);',
'''const quote=marketTradeReadout(r);
     if(quote){const flow=node("div","vc-r21-trade-flow"),from=node("span","vc-r21-trade-out"),to=node("span","vc-r21-trade-in");from.append(node("small",null,"即付"),node("b",null,quote.paid+" "+resNames[quote.from]));to.append(node("small",null,quote.seconds+"秒後"),node("b",null,quote.receive+" "+resNames[quote.to]));flow.append(from,node("span","vc-r21-trade-arrow","→"),to);row.append(flow,node("small",null,quote.verifiedPrice?"原生報價 · 市集被毀不退款":"原生卡文字 · 未有獨立價格欄"));row.dataset.r21Trade=quote.from+":"+quote.to;
     }else row.append(node("b",null,r.label),node("small",null,r.kind==="source"?"只揀來源 · 未付款":r.kind==="build"?"選址後付款 · "+priceCopy(r.price):r.paidOnTap?"點原生卡付款 · "+priceCopy(r.price):"按原生指令回報"));nativeRows.append(row);''')
    s=once(s,'const RAIL_CSS=`','''const RAIL_CSS=`
.vc-r21-goal-card{padding:7px 6px;display:grid;gap:5px;border:1px solid #c5a66599;border-radius:3px;background:linear-gradient(150deg,#4c412b,#29342b);overflow-wrap:anywhere}
.vc-r21-goal-card[hidden],.vc-r21-goal-card [hidden]{display:none!important}
.vc-r21-goal-kicker{font:bold 9px/1.2 system-ui;color:#e6c887}
.vc-r21-goal-card>strong{font:750 13px/1.3 system-ui;color:#fff1c5}
.vc-r21-goal-card>small,.vc-r21-budget-title{font:600 10px/1.35 system-ui;color:#cdd3bf}
.vc-r21-budget-title{border-top:1px solid #c9b37655;padding-top:4px}
.vc-r21-budget{display:grid;gap:5px}.vc-r21-budget:empty{display:none}
.vc-r21-budget-line{display:flex;justify-content:space-between;gap:3px;flex-wrap:wrap;font:650 10px/1.25 system-ui;color:#dfe7ca}
.vc-r21-budget-row[data-short="0"] .vc-r21-budget-line{color:#e4f4b9}
.vc-r21-budget-row:not([data-short="0"]) .vc-r21-budget-line>span{color:#ffd1a0}
.vc-r21-budget-track{height:6px;background:#181f1d;border:1px solid #a79a6666;border-radius:2px;overflow:hidden}
.vc-r21-budget-track>span{display:block;height:100%;background:linear-gradient(90deg,#7f9c62,#c8cb86)}
.vc-r21-budget-row:not([data-short="0"]) .vc-r21-budget-track>span{background:linear-gradient(90deg,#a37b4e,#dfb25c)}
.vc-r21-locate{min-height:44px;width:100%;border:1px solid #b89d66;background:linear-gradient(#5b5f3e,#313d30);color:#fbefc8;font:700 11px/1 system-ui;border-radius:3px;touch-action:manipulation}
.vc-r21-trade-flow{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:3px;align-items:center;text-align:center;font-size:10px}
.vc-r21-trade-out,.vc-r21-trade-in{display:grid;gap:2px;padding:4px 1px;border:1px solid #ddae6966;background:#503c28;color:#ffe2af;overflow-wrap:anywhere}
.vc-r21-trade-in{border-color:#8eab6966;background:#2b4334;color:#e8f7c6}
.vc-r21-trade-arrow{color:#dfc480;font-weight:bold}
''')
    s=once(s,'.vc-r20-age-track{display:grid;gap:3px}', '.vc-r20-age-track{display:grid;gap:3px;grid-template-columns:repeat(3,minmax(0,1fr))}.vc-r20-age-track .vc-r20-stage{overflow-wrap:anywhere}.vc-r20-age-track .vc-r20-stage small{display:none}@media(max-width:510px) and (orientation:portrait){.vc-r20-age-track{grid-template-columns:1fr}.vc-r20-age-track .vc-r20-stage small{display:block}}')
    return s

def overlay(p):
    r=Path(p)/'runtime'
    return {'runtime/compatibility-economy-ledger-r21.mjs':transform_economy((r/'compatibility-economy-ledger-r20.mjs').read_text()).encode()}
