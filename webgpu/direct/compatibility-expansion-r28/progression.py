"""R28 actual-snapshot campaign operations board.

Additive transform of exact R26 read-only phase guide. No simulation, input
forwarding, command invocation, payment, queue estimates or undisclosed rows.
"""
from pathlib import Path

def one(s,a,b):
    if s.count(a)!=1: raise ValueError('R28 progression exact anchor '+repr(a[:100])+' count='+str(s.count(a)))
    return s.replace(a,b,1)

def transform_console(s):
    return one(s,'from "./compatibility-expansion-campaign-r5.mjs";','from "./compatibility-expansion-campaign-r28.mjs";')

def transform_html(s):
    return one(s,'href="runtime/compatibility-expansion-campaign-r5.css"','href="runtime/compatibility-expansion-campaign-r28.css"')

LOOP=r'''
const NAV=Object.freeze({deck_open:'打開指令',deck_next:'下一頁',deck_prev:'上一頁',build:'建造分類',train:'訓練分類',economy:'資源分類'});
const FORCE=Object.freeze({spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armor:'重甲兵',armour:'重甲兵',guardian:'護盾兵',ram:'攻城槌',siege_crew:'攻城兵'});
const TRAIN_KIND=Object.freeze({spear:['barracks'],bow:['barracks','range'],horse:['stable'],armor:['barracks'],armour:['barracks'],guardian:['barracks'],ram:['siege_workshop'],siege_crew:['siege_workshop']});
const MIL_SITE=new Set(['barracks','stable','range','siege_workshop']);
const safe=n=>Number.isSafeInteger(n)&&n>=0;
function ownCell(s,a){return Array.isArray(a?.cell)&&a.cell.length===2&&current(s.terrain,a.cell);}
function distinct(rows){const d=new Map(),bad=new Set();for(const a of rows){if(!safe(a?.id))continue;if(d.has(a.id))bad.add(a.id);d.set(a.id,a);}return [...d.values()].filter(r=>!bad.has(r.id));}
function selectedFacility(s,sites){if(s.hud.selected.length!==0||!safe(s.hud.facility))return null;return sites.find(a=>a.id===s.hud.facility&&a.selected===true)??null;}
function classifyPlan(s,r){
 if(!r||typeof r.token!=='string'||!r.token.startsWith('button:')||typeof r.label!=='string'||!r.label.trim()||r.label.trimStart().startsWith('取消'))return null;
 if(r.method==='presentation_control'&&['deck_open','deck_next','deck_prev'].includes(r.action))return 'navigation';
 if(r.method==='set_deck_category'&&['build','train','economy'].includes(r.action))return 'navigation';
 if(!['command','grand_slot'].includes(r.method))return null;
 if(PLAN.has(r.action))return r.action==='grand_age'||r.action==='grand_guild'?'advance':r.action==='grand_hire'?'recruit':'build';
 if(r.method==='command'&&Object.hasOwn(TRAIN_KIND,r.action)){
   const sites=distinct(s.sites??[]).filter(a=>a.owner===s.seat&&ownCell(s,a)),facility=selectedFacility(s,sites);
   // If the game exposed a general training command without a selected
   // facility, label it as a native action but never attribute its queue.
   return !facility||(facility.done&&TRAIN_KIND[r.action].includes(facility.kind))?'army':null;
 }
 return null;
}
export function deriveMatchLoop(s){
 if(!actual(s)||!safe(s.session)||!safe(s.tick)||!Array.isArray(s.hud.selected)||!Array.isArray(s.hud.commands)||![s.actors,s.sites,s.stocks,s.keeps].every(Array.isArray)||!s.hud.bank.every(safe))return null;
 const h=s.hud,me=s.seat;
 const own=distinct(s.actors).filter(a=>a.seat===me&&ownCell(s,a)&&Number.isFinite(a.hp)&&a.hp>0);
 const workers=own.filter(a=>a.kind==='worker'),force=own.filter(a=>Object.hasOwn(FORCE,a.kind));
 const selected=own.filter(a=>h.selected.includes(a.id)&&a.selected===true);
 const selectedWorkers=selected.filter(a=>a.kind==='worker').length;
 const selectedForce=selected.filter(a=>Object.hasOwn(FORCE,a.kind)).length;
 const sites=distinct(s.sites).filter(a=>a.owner===me&&ownCell(s,a)&&typeof a.done==='boolean');
 const selectedSite=selectedFacility(s,sites),barracks=sites.filter(a=>a.kind==='barracks');
 const completed=barracks.filter(a=>a.done===true).length,pending=barracks.filter(a=>!a.done).length;
 const military=sites.filter(a=>MIL_SITE.has(a.kind)&&a.done).length;
 const gathering=workers.filter(a=>a.mode==='gather').length,idle=workers.filter(a=>a.mode==='idle').length;
 const cargo=[0,0,0];for(const a of workers){if(a.has_cargo&&safe(a.cargo_amount)&&[0,1,2].includes(a.cargo_material))cargo[a.cargo_material]+=a.cargo_amount;}
 const stocks=[0,1,2].map(kind=>distinct(s.stocks).filter(a=>ownCell(s,a)&&a.kind===kind&&safe(a.left)&&a.left>0).length);
 const readyTrain=h.commands.filter(r=>classifyPlan(s,r)==='army'&&h.commands.filter(x=>x.token===r.token).length===1&&h.commands.filter(x=>x.action===r.action&&x.method===r.method).length===1);
 const rows=[
 {key:'sustain',heading:'I · 經濟',state:gathering>0?'active':idle>0?'watch':'check',fact:'採集 '+gathering+' ／ 待命 '+idle+' ／ 可見村民 '+workers.length,note:'糧 '+stocks[0]+'、木 '+stocks[1]+'、鐵 '+stocks[2]+' 處可見資源；運送中 '+cargo.map((x,i)=>NAME[i]+x).join('／'),hint:'點選村民 → 點所需資源。資源只在入庫後可支付。'},
 {key:'build',heading:'II · 建造',state:completed>0?'observed':pending>0?'active':'check',fact:'目前可見兵營 '+completed+' 完成 ／ '+pending+' 工程',note:'可見軍事設施完成 '+military+' 幢；未見不代表不存在。',hint:completed>0?'點兵營開啟訓練。':pending>0?'等候已建工程完成；不要重複支付。':'選村民 → 指令 + → 建造 → 兵營 → 點空地由原生判定。'},
 {key:'army',heading:'III · 軍備',state:selectedSite?.done&&MIL_SITE.has(selectedSite.kind)&&readyTrain.length?'active':military?'observed':'check',fact:'目前可見軍事單位 '+force.length+'；'+(selectedForce?'已選 '+selectedForce:'未確認軍事選取'),note:Object.entries(FORCE).map(([k,n])=>[n,force.filter(a=>a.kind===k).length]).filter(x=>x[1]).reduce((a,[n,count])=>{const i=a.findIndex(x=>x[0]===n);if(i<0)a.push([n,count]);else a[i][1]+=count;return a;},[]).map(([n,count])=>n+' ×'+count).join(' · ')||'目前未見軍事單位',hint:'完成軍事設施後選取建築 → 訓練分類 → 原生兵種卡。現有單位為可見數，不代表已完成新訓練。'},
 {key:'advance',heading:'IV · 時代及作戰',state:h.age>=2?'observed':'check',fact:'原生時代 '+(['','I','II','III'][h.age]??'—'),note:'移動、攻擊以當前視野及原生戰局目標為準。',hint:h.age===1?'完成兵營後選主城，在資源指令研發時代 II；軍隊可直接點空地或可見敵軍。':'持續採集、訓練、擴張；點選軍隊後直接點地面移動，點可見敵方目標攻擊。'}
 ];
 let lead;
 if(h.pending)lead=(SITE[h.pending]??'原生建造模式')+'：返回戰場按原生提示選位置；未獲原生確認不代表已付款。';
 else if(selectedSite?.done&&MIL_SITE.has(selectedSite.kind))lead=readyTrain.length?'已選軍事設施；查看下方目前原生訓練指令、價格及欠額。':'已選軍事設施；在原生指揮台切換至訓練分類。沒有顯示指令不代表某項鎖定。';
 else if(selectedWorkers>0)lead='已選 '+selectedWorkers+' 位村民；點資源採集，或開啟建造指令。'+(!completed&&!pending?'目前未見兵營，可先規劃兵營。':'');
 else if(selectedForce>0)lead='已選 '+selectedForce+' 個軍事單位；返回戰場直接點目的地或可見敵方目標。';
 else if(idle>0)lead='目前有 '+idle+' 位待命村民。選一位開始採集，或用戰場左下村民捷徑定位。';
 else if(!completed&&!pending)lead='目前未見兵營；選村民打開建造指令。';
 else if(pending)lead='目前可見兵營工程進行中；等候原生完工。';
 else lead='可選已完成兵營訓練；時代研發和費用須由目前顯示的原生指令確認。';
 return {rows,lead};
}
'''
CSS=r'''
/* R28 operation board uses data already present in native HUD. Read-only; no
 * action surfaces are added to the battle canvas. */
.vc-dev-card.vc-r28-operations{width:min(790px,100%);gap:7px}
.vc-r28-loop{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px}
.vc-r28-step{display:grid;gap:3px;padding:6px 8px;border:1px solid #8a85665e;border-left:3px solid #8a8566;background:linear-gradient(160deg,#26372c,#16231d);min-width:0}
.vc-r28-step[data-state=active]{border-left-color:#e2c37e}.vc-r28-step[data-state=observed]{border-left-color:#96c48a}.vc-r28-step[data-state=watch]{border-left-color:#e29c73}
.vc-r28-step b{font:700 13px/1.18 system-ui,sans-serif;color:#f5dfad}.vc-r28-step strong{font:650 12px/1.25 system-ui,sans-serif;color:#eae2cc}
.vc-r28-step small{font:500 11px/1.2 system-ui,sans-serif;color:#c4d1bd;overflow-wrap:anywhere}
.vc-r28-step .vc-r28-step-hint{padding-top:3px;border-top:1px solid #998f6b4f;color:#e0cda2}
.vc-r28-operations .vc-dev-command[data-action-purpose=navigation]{min-height:44px;background:#2b382d}
.vc-r28-operations .vc-dev-command[data-action-purpose=army]{border-color:#c2ab65}
.vc-r28-operations .vc-dev-command[data-action-purpose=recruit]{border-color:#96b985}
.vc-r28-operations .vc-dev-native{font-weight:600}
.vc-battle button.vc-dev-highlight{outline:3px solid #ffe09b!important;outline-offset:-3px;box-shadow:0 0 10px #ffe1a277}
@media(orientation:landscape) and (max-height:430px){.vc-r28-operations .vc-dev-title h2{font-size:18px}.vc-r28-step{padding:4px 6px;gap:2px}.vc-r28-loop{gap:4px}}
@media(orientation:portrait){.vc-r28-loop{grid-template-columns:1fr}}
'''

def campaign(s):
    s=one(s,"const PLAN=new Set(['barracks','housing','grand_house','market','grand_market_build','warehouse','stable','grand_farm','grand_woodlot','grand_workshop','grand_age','grand_guild','grand_hire']);","const PLAN=new Set(['barracks','housing','grand_house','market','grand_market_build','warehouse','storehouse','stable','grand_farm','grand_woodlot','grand_workshop','watchtower_build','grand_age','grand_guild','grand_hire']);")
    s=one(s,"function isNativePlan(c){return !!c&&PLAN.has(c.action)&&['command','grand_slot'].includes(c.method)&&typeof c.token==='string'&&c.token.startsWith('button:')&&typeof c.label==='string'&&c.label.trim()&&!c.label.trimStart().startsWith('取消');}",LOOP+'\nfunction isNativePlan(s,c){return classifyPlan(s,c)!==null;}')
    s=one(s,"const rows=(h.commands??[]).filter(isNativePlan).filter((r,i,a)=>a.filter(q=>q.token===r.token).length===1).map(r=>({row:r,cost:actualPrice(r)}));","const rows=(h.commands??[]).filter(r=>isNativePlan(s,r)&&h.commands.filter(q=>q.token===r.token).length===1&&h.commands.filter(q=>q.action===r.action&&q.method===r.method).length===1).map(r=>({row:r,cost:actualPrice(r),purpose:classifyPlan(s,r)}));")
    s=one(s,'card=E(\'article\',\'vc-dev-card\')','card=E(\'article\',\'vc-dev-card vc-r28-operations\')')
    s=one(s,"overlay.setAttribute('aria-label','城區發展路線')","overlay.setAttribute('aria-label','戰局指揮與發展')")
    s=one(s,"eyebrow=E('span',null,'霧谷王旗 · 發展路線'),name=E('h2',null,'建立城區')","eyebrow=E('span',null,'霧谷王旗 · 戰局參謀'),name=E('h2',null,'戰局行動簡報')")
    s=one(s,"const timeline=E('div','vc-dev-timeline'),stages=E('div','vc-dev-stages'),context=E('div','vc-dev-context'),cmdHeader=E('h3',null,'目前可用發展指令')","const timeline=E('div','vc-dev-timeline'),stages=E('div','vc-dev-stages'),loop=E('div','vc-r28-loop'),context=E('div','vc-dev-context'),cmdHeader=E('h3',null,'目前原生指令及所需資源')")
    s=one(s,"card.append(head,timeline,stages,context,cmdHeader,cmdList,note)","card.append(head,context,loop,cmdHeader,cmdList,note,timeline,stages)")
    s=one(s,"phase.setAttribute('aria-label','時代與城區發展路線')","phase.setAttribute('aria-label','時代與戰局行動簡報')")
    s=one(s,"!isNativePlan(fresh)","!isNativePlan(now,fresh)||!isNativePlan(shown,prior)")
    s=one(s,"b.dataset.actualAction===r.action&&b.getAttribute('aria-label')===r.label","b.dataset.actualAction===r.action&&b.dataset.actualMethod===r.method&&b.getAttribute('aria-label')===r.label")
    s=one(s,"const shown=getShown(),on=enabled(),data=campaignRows(shown);\n  phase.disabled=!on;\n  phase.title=data?'時代 '+(data.age??'—')+' · 點查看發展路線':'目前不可查看發展路線';\n  if(!on||!data||(!overlay.hidden&&session!==data.session)){dismiss();return;}\n  if(overlay.hidden)return;","const shown=getShown(),on=enabled();\n  phase.disabled=!on;\n  const nativeAge=shown?.hud?.age;\n  phase.title=on?'時代 '+(Number.isSafeInteger(nativeAge)?nativeAge:'—')+' · 點看戰局行動簡報':'目前不可查看發展路線';\n  if(!on){dismiss();return;}\n  // Never derive extra briefing statistics or scan command lists while hidden.\n  if(overlay.hidden)return;\n  const data=campaignRows(shown),brief=deriveMatchLoop(shown);\n  if(!data||!brief||session!==data.session){dismiss();return;}")
    s=one(s,"data.rows.map(x=>[x.row.token,x.row.action,x.row.label,x.cost]),shown.hud.deck_category??null]","data.rows.map(x=>[x.row.token,x.row.action,x.row.label,x.cost,x.purpose]),shown.hud.deck_category??null,brief]")
    a=s.index("  const visibleBarracks=data.sites.find")
    b=s.index("  if(data.status)context.append",a)
    s=s[:a]+"""  loop.replaceChildren();for(const r of brief.rows){const n=E('section','vc-r28-step');n.dataset.state=r.state;n.dataset.loopKey=r.key;n.append(E('b',null,r.heading),E('strong',null,r.fact),E('small',null,r.note),E('small','vc-r28-step-hint',r.hint));loop.append(n);}
  context.replaceChildren(E('strong',null,brief.lead),E('small',null,'只按目前可見原生資料顯示；不是預測、隊列或勝利進度。'));
"""+s[b:]
    s=one(s,"for(const {row,cost} of data.rows){\n   const b=E('button','vc-dev-command');","for(const {row,cost,purpose} of data.rows){\n   const b=E('button','vc-dev-command');b.dataset.actionPurpose=purpose;")
    s=one(s,"LABELS[row.action]??row.label","NAV[row.action]??FORCE[row.action]??LABELS[row.action]??row.label")
    s=one(s,"b.append(E('span','vc-dev-card-verb','定位指令卡 ›'));","if(!cost&&purpose!=='navigation')b.append(E('small',null,'未提供原生價格；不可推斷免費。'));b.append(E('span','vc-dev-card-verb','定位真實指令卡 ›'));")
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-expansion-campaign-r28.mjs':campaign((d/'compatibility-expansion-campaign-r5.mjs').read_text()).encode(),
            'runtime/compatibility-expansion-campaign-r28.css':((d/'compatibility-expansion-campaign-r5.css').read_text()+CSS).encode()}
