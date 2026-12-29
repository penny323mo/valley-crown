"""R20 native age and market economic desk.
Preview only: known exact-model prerequisites separated from live command quotes;
no new controls or simulation changes. Match validated reply instead of encoded raw terrain.
"""
from pathlib import Path
def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R20 UI anchor {s.count(a)} {a[:100]}')
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'./compatibility-command-desk-r18.mjs','./compatibility-command-desk-r20.mjs')
    s=once(s,'./compatibility-economy-ledger-r13.mjs','./compatibility-economy-ledger-r20.mjs')
    return once(s,'if(commandDesk.reply(p))','if(commandDesk.reply(p,client.snapshot))')

def transform_desk(s):
    # Bridge raw snapshot intentionally contains encoded terrain; only the exact
    # decoded, validated current packet may substantiate site-specific results.
    s=once(s,'export function classifyCommandReply(p,q){','''export function exactDecodedReply(p,live){
 if(!p?.snapshot||!live?.terrain||!Array.isArray(live.sites)||!Array.isArray(live.actors)||!Array.isArray(live.hud?.selected))return null;
 if(live.session!==p.session||live.session!==p.snapshot.session||live.tick!==p.snapshot.tick||live.sequence!==p.snapshot.sequence||live.seat!==p.snapshot.seat)return null;
 if(!live.terrain.current||!live.terrain.known||!live.terrain.explored)return null;
 return {...p,snapshot:live};
}
export function classifyCommandReply(p,q,live=null){''')
    s=once(s,'if(q.training){const exact=classifyTrainingReply(p,q);if(exact)return exact;}\n if(q.economy){const exact=classifyEconomyReply(p,q);if(exact)return exact;}', '''const decoded=exactDecodedReply(p,live);
 if(q.training&&decoded){const exact=classifyTrainingReply(decoded,q);if(exact)return exact;}
 if(q.economy&&decoded){const exact=classifyEconomyReply(decoded,q);if(exact)return exact;}''')
    return once(s,'reply(p){const r=classifyCommandReply(p,pending);','reply(p,live){const r=classifyCommandReply(p,pending,live);')

HELPERS=r'''
// A roadmap, not a simulated tech tree. Age is directly from HUD.
// Native bridge only exposes enabled current controls; absent is not locked,
// exhausted, queued, or unaffordable. Fixed prerequisites below are verified
// from the exact packaged frontier_team_match.gd and frontier_grand_controls.gd.
const progressActions=new Set(["grand_age","grand_guild","grand_market_build","grand_market_source0","grand_market_source1","grand_market_source2","grand_market_trade0","grand_market_trade1","grand_market_trade2","grand_charter_tab","grand_charter_economy","grand_charter_military"]);
const ageName=a=>["","I","II","III"][a]??"?";
const exactCosts=row=>actualPrice(row);
export function deriveAgeMarket(s){
 if(!active(s)||!s.input_allowed||s.hud.lifecycle_state!=="battle"||!mapCapability(s).ready||![1,2,3].includes(s.hud.age)||!Array.isArray(s.hud.commands)||!Array.isArray(s.hud.selected))return null;
 const q=deriveEconomy(s),age=s.hud.age;
 const count=(kind,done)=>q.sites.filter(a=>a.kind===kind&&a.done===done).length;
 const market=q.complete.filter(a=>a.kind==="market"&&a.selected===true&&s.hud.selected.length===0&&a.id===s.hud.facility);
 const marketId=market.length===1?market[0].id:null;
 const commands=s.hud.commands.filter(r=>progressActions.has(r?.action)&&["command","grand_slot"].includes(r.method)&&typeof r.token==="string"&&typeof r.label==="string"&&r.label.trim()&&!r.label.trimStart().startsWith("取消")&&s.hud.commands.filter(c=>c.token===r.token).length===1&&s.hud.commands.filter(c=>c.action===r.action&&c.method===r.method).length===1);
 const rows=commands.filter(r=>!/^grand_market_(source|trade)/.test(r.action)||marketId!==null)
 .filter(r=>!/^grand_charter_/.test(r.action)||marketId!==null)
 .map(r=>{const kind=/^grand_market_source/.test(r.action)?"source":/^grand_market_trade/.test(r.action)?"trade":r.action==="grand_market_build"?"build":r.action==="grand_age"?"age":r.action==="grand_guild"?"guild":"charter";
  const price=kind==="source"||r.action==="grand_charter_tab"?null:exactCosts(r);
  return {action:r.action,kind,label:r.label.replace(/\s+/g," ").trim(),price,paidOnTap:price!==null&&kind!=="build"};
 });
 const stages=[{name:"I · 早期經濟",state:"observed",note:"目前可見兵營："+count("barracks",true)+" 完成／"+count("barracks",false)+" 工程"},
 {name:"II · 市集與軍備",state:age>=2?"observed":rows.some(r=>r.kind==="age")?"available":"not-observed",note:age>=2?"原生已達時代II；可見市集 "+count("market",true)+" 完成／"+count("market",false)+" 工程":"先完成兵營；選主城，從原生指令欄研發"},
 {name:"III · 行會",state:age===3?"observed":rows.some(r=>r.kind==="guild")?"available":"not-observed",note:age===3?"原生已達時代III":"時代II後：在農田交貨，再選農田研發行會"}];
 return {age,stages,marketId,marketBuilt:count("market",true),marketBuilding:count("market",false),rows,status:typeof s.hud.status==="string"?s.hud.status:"",bank:q.bank};
}
function priceCopy(price){
 if(!price)return "未有原生價格";
 return price.map((v,i)=>v?["糧","木","鐵"][i]+v:"").filter(Boolean).join(" · ");
}
'''
def transform_economy(s):
    s=once(s,'import {mountWorkerRegister}', 'import {actualPrice} from "./verified-command-portraits.mjs";\nimport {mountWorkerRegister}')
    s=once(s,'const fmt=n=>String(n);',HELPERS+'\nconst fmt=n=>String(n);')
    s=once(s,'panel.append(buildingLine,siteTitle,siteList,siteEmpty);','''const tech=node("section","vc-r20-tech"),techTitle=node("strong",null,"文明進程"),ageTrack=node("div","vc-r20-age-track"),marketCard=node("div","vc-r20-market"),marketTitle=node("strong"),marketStatus=node("small"),nativeRows=node("div","vc-r20-native-actions"),explain=node("small","vc-r20-econ-note","只讀導航：實際指令仍在原生卡。未見指令不代表資源不足、鎖定或排隊；價格只引用原生報價。");
  marketCard.append(marketTitle,marketStatus,nativeRows);tech.append(techTitle,ageTrack,marketCard,explain);
  panel.append(tech,buildingLine,siteTitle,siteList,siteEmpty);
  let techKey="";
  function paintTech(s){
   const p=deriveAgeMarket(s);tech.hidden=!p;if(!p){techKey="";return;}
   const key=JSON.stringify([p.age,p.stages,p.marketId,p.marketBuilt,p.marketBuilding,p.rows,p.status]);if(key===techKey)return;techKey=key;tech.dataset.actualAge=String(p.age);tech.dataset.actualMarketId=p.marketId===null?"":String(p.marketId);
   text(techTitle,"文明進程 · 原生時代 "+ageName(p.age));
   ageTrack.replaceChildren();for(const st of p.stages){const t=node("div","vc-r20-stage");t.dataset.state=st.state;t.append(node("b",null,(st.state==="observed"?"✓ ":st.state==="available"?"◆ ":"○ ")+st.name),node("small",null,st.note));ageTrack.append(t);}
   text(marketTitle,p.marketId!==null?"已選市集 #"+p.marketId:"經濟與市場");
   // Only echo recognized exact native state, never infer from missing commands.
   const state=/^(?:市集交易中。|揀交換資源，未付款。|交易完成，收到\\d+[糧木鐵]。|市集已摧毀，已付資源不退款。|時代II研發中。|時代II完成。|行會研發中。|行會完成。|時代研發取消。|行會研發取消。)$/.test(p.status)?p.status:"";
   text(marketStatus,state||"可見市集："+p.marketBuilt+" 完成／"+p.marketBuilding+" 工程");
   nativeRows.replaceChildren();if(!p.rows.length)nativeRows.append(node("small",null,"目前指令欄未見相關原生行動；請按上方路線選取相應設施。"));
   for(const r of p.rows){const row=node("div","vc-r20-native-row");row.dataset.r20EconomicAction=r.action;row.dataset.r20ActualCost=r.price?JSON.stringify(r.price):"";row.append(node("b",null,r.label),node("small",null,r.kind==="source"?"只揀來源 · 未付款":r.kind==="build"?"選址後付款 · "+priceCopy(r.price):r.paidOnTap?"點原生卡付款 · "+priceCopy(r.price):"按原生指令回報"));nativeRows.append(row);}
  }''')
    s=once(s,'if(open){support.open=false;panel.scrollTop=0;}','if(open){support.open=false;panel.scrollTop=0;techKey="";paintTech(getShown());}')
    s=once(s,'if(!open)return;\n  for(const [k,v]', 'if(!open)return;\n  paintTech(s);\n  for(const [k,v]')
    s=once(s,'const RAIL_CSS=`','''const RAIL_CSS=`
.vc-r20-tech{display:grid;gap:5px;margin:4px 0 7px;padding:6px;border:1px solid #bca36d88;background:linear-gradient(155deg,#283e36,#172c29);color:#e5dfc8;font:600 10px/1.3 system-ui}
.vc-r20-tech[hidden]{display:none!important}.vc-r20-tech>strong,.vc-r20-market>strong{color:#efdb9b;font-size:12px}
.vc-r20-age-track{display:grid;gap:3px}.vc-r20-stage{display:grid;gap:1px;border-left:2px solid #79867a;padding:3px 5px;background:#131e1e80}
.vc-r20-stage[data-state=observed]{border-left-color:#a9c77d;background:#29453380}.vc-r20-stage[data-state=available]{border-left-color:#eed788;background:#4a402780}
.vc-r20-stage small,.vc-r20-market small,.vc-r20-econ-note{color:#c7cfbc;font-size:9px;line-height:1.3}
.vc-r20-market{display:grid;gap:3px;border-top:1px solid #bca36d66;padding-top:4px}
.vc-r20-native-actions{display:grid;gap:3px}.vc-r20-native-row{display:grid;gap:1px;padding:3px 4px;border:1px solid #bca36d55;background:#121f1b}
.vc-r20-native-row[data-r20-economic-action^="grand_market_trade"]{border-color:#d2ad5b88}.vc-r20-native-row[data-r20-economic-action^="grand_market_source"]{border-color:#80aeaa88}
''')
    return s

def overlay(p):
    r=Path(p)/'runtime'
    return {'runtime/compatibility-command-desk-r20.mjs':transform_desk((r/'compatibility-command-desk-r18.mjs').read_text()).encode(),
            'runtime/compatibility-economy-ledger-r20.mjs':transform_economy((r/'compatibility-economy-ledger-r13.mjs').read_text()).encode()}
