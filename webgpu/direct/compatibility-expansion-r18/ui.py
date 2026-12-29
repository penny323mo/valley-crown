"""R18 economic command and construction presentation: live native cards,
resource arithmetic, exact native market and era receipts and actual site
milestones. Never emits commands, invents queue/price, or owns placement."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R18 UI anchor ({s.count(a)}): {a[:140]}")
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'./compatibility-command-desk-r12.mjs','./compatibility-command-desk-r18.mjs')
    s=once(s,'./compatibility-construction-tracker-r10.mjs','./compatibility-construction-tracker-r18.mjs')
    s=once(s,'./compatibility-production-navigator-r13.mjs','./compatibility-production-navigator-r18.mjs')
    return s

ECON=r'''
const shortNames=["糧","木","鐵"];
export function economicPurpose(row){
 const a=row?.action;
 if(!["command","grand_slot"].includes(row?.method)||typeof a!=="string"||typeof row.label!=="string"||!row.label.trim()||row.label.trimStart().startsWith("取消"))return null;
 if(/^grand_market_source[012]$/.test(a))return {type:"source",caption:"只選來源 · 未付款"};
 if(/^grand_market_trade[012]$/.test(a))return {type:"exchange",caption:"資源交換 · 點按付款"};
 if(a==="grand_age")return {type:"age",caption:"時代研發 · 點按付款"};
 if(a==="grand_guild"||/^grand_charter_(economy|military)$/.test(a))return {type:"research",caption:"研發 · 點按付款"};
 if(a==="grand_hire")return {type:"hire",caption:"招募 · 點按付款"};
 if(["housing","grand_house","barracks","stable","grand_market_build","market","warehouse","storehouse","grand_farm","grand_woodlot","grand_workshop","farm","woodlot","watchtower","depot"].includes(a))return {type:"build",caption:"先選場地 · 未付款"};
 return null;
}
export function r18Funding(row,bank){
 const p=economicPurpose(row);
 if(p?.type==="source") return {purpose:p,price:null,lacks:null,remaining:null,caption:p.caption};
 const cost=actualPrice(row);
 if(!cost||!validBank(bank))return {purpose:p,price:null,lacks:null,remaining:null,caption:p?.caption??null};
 const lacks=cost.map((v,i)=>Math.max(0,v-bank[i])),remaining=cost.map((v,i)=>bank[i]-v);
 const funded=lacks.every(n=>n===0),affected=cost.map((v,i)=>v?i:-1).filter(i=>i>=0);
 const short=lacks.map((n,i)=>n?shortNames[i]+n:"").filter(Boolean).join("／");
 const after=affected.map(i=>shortNames[i]+remaining[i]).join("／");
 return {purpose:p,price:cost,lacks,remaining,funded,caption:funded?"若付款：餘"+after:"尚欠 "+short,badge:funded?(affected.length===1?"餘"+after:"足額"):(lacks.filter(Boolean).length===1?"欠"+short:"欠資源")};
}
export function captureEconomyAction(s,row){
 const e=economicPurpose(row);
 if(!e||!active(s)||!s.terrain||s.hud.commands.filter(x=>x.token===row.token&&x.action===row.action&&x.method===row.method&&x.label===row.label&&JSON.stringify(actualPrice(x))===JSON.stringify(actualPrice(row))).length!==1)return null;
 if(s.hud.commands.filter(x=>x.token===row.token).length!==1)return null;
 const isMarket=e.type==="source"||e.type==="exchange";
 if(isMarket){
  const matches=s.hud.selected.length===0&&safe(s.hud.facility)?(s.sites??[]).filter(a=>a.id===s.hud.facility&&a.owner===s.seat&&a.selected===true&&a.kind==="market"&&a.done===true&&visible(s,a)):[];
  if(matches.length!==1)return null;
 }
 return {type:e.type,action:row.action,facility:isMarket?s.hud.facility:null,seat:s.seat,bank:validBank(s.hud.bank)?s.hud.bank.slice():null,cost:e.type==="source"?null:actualPrice(row),tick:s.tick,oldStatus:s.hud.status};
}
export function classifyEconomyReply(p,q){
 const e=q?.economy;
 if(!e||!p?.snapshot?.hud||!p.snapshot.terrain||p?.session!==q.session||p.request_id!==q.id||p.snapshot?.session!==q.session||p.snapshot.seat!==e.seat||typeof p.accepted!=="boolean")return null;
 if(!p.accepted)return {tone:"error",copy:q.label+" · 原生未接收，未確認付款"};
 const s=p.snapshot,h=s.hud,fresh=typeof h.status==="string"&&h.status!==e.oldStatus;
 if(e.facility!==null&&!(h.selected?.length===0&&h.facility===e.facility&&(s.sites??[]).filter(a=>a.id===e.facility&&a.owner===e.seat&&a.kind==="market"&&a.done===true&&a.selected===true&&visible(s,a)).length===1))return null;
 if(e.type==="source")return fresh&&h.status==="揀交換資源，未付款。"?{tone:"success",copy:"市集已選交換來源 · 原生回報未付款"}:{tone:"neutral",copy:"已送達來源選擇 · 未確認變更"};
 const exact=e.type==="exchange"?"市集交易中。":e.type==="age"?"時代II研發中。":e.action==="grand_guild"?"行會研發中。":e.action==="grand_hire"?"主城招募中。":/^grand_charter_/.test(e.action)?"已付款，章程研發中。":null;
 if(!exact)return null; // arm/placement remains original separate authority.
 const exactDebit=validBank(e.bank)&&validBank(e.cost)&&validBank(h.bank)&&e.cost.every((v,i)=>e.bank[i]-h.bank[i]===v);
 if(h.status===exact&&(fresh||(exactDebit&&s.tick===e.tick))){
  const pay=exactDebit?" · 同次庫存差額吻合原生價格":" · 付款額／隊列未獨立核對";
  return {tone:"success",copy:q.label+" · "+exact+pay};
 }
 return {tone:"neutral",copy:q.label+" · 已送達，未確認"+(e.type==="exchange"?"交換":e.type==="hire"?"招募":"研發")+"開始"};
}
'''
def command_desk(s):
    s=once(s,'const validBank=b=>Array.isArray(b)&&b.length===3&&b.every(safe);','const validBank=b=>Array.isArray(b)&&b.length===3&&b.every(safe);\n'+ECON)
    s=once(s,'if(q.training){const exact=classifyTrainingReply(p,q);if(exact)return exact;}','if(q.training){const exact=classifyTrainingReply(p,q);if(exact)return exact;}\n if(q.economy){const exact=classifyEconomyReply(p,q);if(exact)return exact;}')
    # Cost-aware context remains a native row read; market's source selector is not paid.
    s=once(s,'const paid=rows.map(r=>commandFunding(r,h.bank)).filter(Boolean);','const paid=rows.filter(r=>economicPurpose(r)?.type!=="source").map(r=>commandFunding(r,h.bank)).filter(Boolean);')
    s=once(s,'const head=ctx?.production?FACILITY[ctx.production.kind]+" #"+ctx.production.id+" · 生產":ctx?.kind==="facility"?(ctx.complete?"設施已完成":"設施建造中"):ctx?.category?CATS[ctx.category]:"原生指令";','const head=ctx?.production?FACILITY[ctx.production.kind]+" #"+ctx.production.id+" · 生產":ctx?.title==="市場 · 已完成"?"市集 · 揀來源／交換":ctx?.kind==="facility"?(ctx.complete?"設施已完成":"設施建造中"):ctx?.category?CATS[ctx.category]:"原生指令";')
    s=once(s,'function funding(b,row,f,ctx){\n  const train=trainingRow(ctx?.production?.kind,row);','''function funding(b,row,f,ctx){
  const advice=r18Funding(row,ctx?.r18Bank??[]),purpose=economicPurpose(row);
  let hint=b.querySelector(".vc-r18-payment");
  if(purpose){
    if(!hint){hint=document.createElement("small");hint.className="vc-r18-payment";hint.setAttribute("aria-hidden","true");b.append(hint);}
    text(hint,purpose.type==="source"?"只揀來源":purpose.type==="build"?"選址後付款":purpose.type==="exchange"?"交換 · 付款":purpose.type==="age"?"研發 · 付款":purpose.type==="research"?"研究 · 付款":"招募 · 付款");
    b.dataset.r18EconomicType=purpose.type;
  }else{if(hint)hint.remove();delete b.dataset.r18EconomicType;}
  if(purpose?.type==="source")f=null;
  const train=trainingRow(ctx?.production?.kind,row);''')
    s=once(s,'return {kind,id,complete,title:context,category,recommendTrain,actionCount,paid:paid.length,funded,production};','return {kind,id,complete,title:context,category,recommendTrain,actionCount,paid:paid.length,funded,production,r18Bank:validBank(h.bank)?h.bank.slice():null};')
    s=once(s,'if(train)attr(b,"aria-description",train.role+"；原生未提供價格及隊列");else b.removeAttribute("aria-description");return;','if(train)attr(b,"aria-description",train.role+"；原生未提供價格及隊列");else if(purpose)attr(b,"aria-description",purpose.caption+"；依原生顯示");else b.removeAttribute("aria-description");return;')
    s=once(s,'text(badge,f.funded?"足夠":"欠資源");','text(badge,advice.badge??(f.funded?"足夠":"欠資源"));b.dataset.r18FundingBasis="native-price-bank";')
    s=once(s,'if(!f){if(badge)badge.remove();delete b.dataset.fundingR8;','if(!f){if(badge)badge.remove();delete b.dataset.fundingR8;delete b.dataset.r18FundingBasis;')
    s=once(s,'(train?train.role+"；":"")+f.summary+"；付款及指令結果以原生回報為準"','(train?train.role+"；":"")+(purpose?purpose.caption+"；":"")+f.summary+"；"+(advice.caption??"")+"；付款及指令結果以原生回報為準"')
    s=once(s,'training:captureTraining(s,row)};','training:captureTraining(s,row),economy:captureEconomyAction(s,row)};')
    # Fixed overlay and pointer inert; existing card dimensions and controls unaffected.
    s=once(s,'const CSS=`','''const CSS=`
.vc-battle.vc-command-r2 .vc-r18-payment{font:650 8px/1 system-ui,sans-serif;color:#eadba8;pointer-events:none;max-width:100%;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}
.vc-battle.vc-command-r2 [data-r18-economic-type="source"] .vc-r18-payment{color:#b0d5c4}
.vc-battle.vc-command-r2 [data-r18-economic-type="exchange"] .vc-r18-payment{color:#f8d28d}
.vc-battle.vc-command-r2 .vc-native-budget-r8{max-width:calc(100% - 8px);text-align:center}
''')
    return s

def construction(s):
    s=once(s,'sites.push({id:a.id,kind:a.kind,name:LABEL[a.kind]??"設施",done:a.done,phase,selected,','sites.push({id:a.id,kind:a.kind,name:LABEL[a.kind]??"設施",done:a.done,phase,selected,halted:!a.done&&a.construction_art_pose?.native_halted===true,')
    s=once(s,'const ROMAN=["I","II","III","IV"];','const ROMAN=["I","II","III","IV"];\nconst MILESTONE=["基礎","框架","築體","收尾"];\nexport const actualWorkLabel=a=>a.done?"原生已完工":a.halted?"原生工程暫停":a.phase===null?"工程階段未回報":"原生工程階段 "+(a.phase+1)+"/4";')
    # Milestone names are not modeled work-specific facts: keep generic numeric native labels.
    s=once(s,'const MILESTONE=["基礎","框架","築體","收尾"];\n','')
    s=once(s,'text(job,first?first.name+" · "+(first.phase===null?"工程階段未回報":"階段 "+ROMAN[first.phase]+"/IV"):post[0].name+" · 已完工");','text(job,first?first.name+" #"+first.id+" · "+actualWorkLabel(first):post[0].name+" #"+post[0].id+" · 已完工");')
    s=once(s,'text(count,first?"未完成 "+q.unfinished.length+" 處":"原生已確認");','text(count,first?"待完工 "+q.unfinished.length+" 處"+(q.unfinished.some(a=>a.halted)?" · 暫停 "+q.unfinished.filter(a=>a.halted).length+" 處":""):"原生已確認");')
    s=once(s,'if(selected){text(inspectLabel,selected.phase===null?"工程階段未回報":"原生工程階段 "+(selected.phase+1)+"/4");fillRail(inspectRail,selected.phase,false);}','if(selected){text(inspectLabel,actualWorkLabel(selected));inspectTrack.dataset.r18Halted=String(selected.halted);fillRail(inspectRail,selected.phase,false);}else delete inspectTrack.dataset.r18Halted;')
    s=once(s,'p.pin.dataset.complete=String(a.done);','p.pin.dataset.complete=String(a.done);p.pin.dataset.r18Halted=String(a.halted);')
    s=once(s,'text(p.status,a.done?"原生已完工":a.phase===null?"工程階段未回報":"已付工程階段");','text(p.status,actualWorkLabel(a));')
    s=once(s,'const styleText=`','''const styleText=`
.vc-r10-site-pin[data-r18-halted=true]{border-color:#cf9371;background:linear-gradient(160deg,#5a3b2aef,#2d231eef);color:#ffdbb0}
.vc-r10-inspector-track[data-r18-halted=true] small{color:#ffb49e}
''')
    return s

def production(s):
    s=once(s,'if(opens.length===1)return {kind:"deck",text:row.military?"軍事 #"+row.id+" · 點指令開始訓練": "設施 #"+row.id+" · 點指令",id:row.id};','if(opens.length===1)return {kind:"deck",text:row.military?"軍事 #"+row.id+" · 點指令開始訓練":row.kind==="market"?"市集 #"+row.id+" · 點指令查看原生交換":"設施 #"+row.id+" · 點指令",id:row.id};')
    s=once(s,'const actions=c.filter(a=>a.method==="command"||a.method==="grand_slot");','''const actions=c.filter(a=>a.method==="command"||a.method==="grand_slot");
 if(row.kind==="market"){
  const sources=actions.filter(a=>/^grand_market_source[012]$/.test(a.action)),trades=actions.filter(a=>/^grand_market_trade[012]$/.test(a.action));
  if(sources.length||trades.length)return {kind:"market",id:row.id,text:"市集 #"+row.id+" · "+(sources.length?"先揀付款來源（未付款）":"目前原生交換指令")+(trades.length?" · "+trades.length+" 項交換":"")+"；原生回覆確認付款"};
  return {kind:"market",id:row.id,text:"市集 #"+row.id+" · 未見可用交換指令；交易隊列未提供"};
 }''')
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-command-desk-r18.mjs':command_desk((d/'compatibility-command-desk-r12.mjs').read_text()).encode(),
            'runtime/compatibility-construction-tracker-r18.mjs':construction((d/'compatibility-construction-tracker-r10.mjs').read_text()).encode(),
            'runtime/compatibility-production-navigator-r18.mjs':production((d/'compatibility-production-navigator-r13.mjs').read_text()).encode()}
