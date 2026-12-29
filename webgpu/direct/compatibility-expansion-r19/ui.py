"""R19 field muster: true currently visible enemy counts (native enemy rows
intentionally omit HP), own activity by real role, selected-group live role
chips. Existing camera-only locate route, no simulation/command mutations."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R19 UI anchor {s.count(a)}: {a[:130]}")
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'import {mountFieldDesk,updateReserveRail} from "./compatibility-field-desk-r9.mjs";','import {mountFieldDesk,updateReserveRail,selectedRoleMuster,roleActivityCaption} from "./compatibility-field-desk-r19.mjs";')
    s=once(s,'armor:"重甲兵",ram:"攻城槌",guardian:"護盾兵"','armor:"重甲兵",armour:"重甲兵",siege_crew:"攻城兵",ram:"攻城槌",guardian:"護盾兵"')
    s=once(s,'''  const group=new Map();
  if(view.rows.length>1)for(const a of view.rows)group.set(a.kind,(group.get(a.kind)??0)+1);
  const sk=JSON.stringify([...group]);if(sk!==squadKey){squadKey=sk;squad.replaceChildren();
   for(const [kind,n] of group){const label=actorNames[kind]??kind;
    const item=make("span","vc-squad-chip");item.title=label+" ×"+n;item.setAttribute("aria-label",item.title);
    item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",guardian:"shield",ram:"ram"})[kind]??"command"),make("span","vc-r17-role-name",label),make("b",null,"×"+n));squad.append(item);
   }
  };''','''  const muster=renderReady()?selectedRoleMuster(s):null;
  const group=new Map((muster??[]).map(a=>[a.key,a]));
  const sk=JSON.stringify(muster);if(sk!==squadKey){squadKey=sk;squad.replaceChildren();
   for(const [kind,r] of group){const label=actorNames[kind]??r.label;
    const item=make("span","vc-squad-chip");item.title=label+" ×"+r.count+" · "+roleActivityCaption(r.activity);item.setAttribute("aria-label",item.title);
    item.setAttribute("data-actual-muster-role",kind);item.setAttribute("data-actual-role-mode-counts",JSON.stringify(r.activity));
    const short=r.activity.move?"行"+r.activity.move:r.activity.attack?"戰"+r.activity.attack:r.activity.work?"勤"+r.activity.work:r.activity.idle?"待"+r.activity.idle:"—";
    item.append(svg(({worker:"worker",spear:"spear",bow:"bow",horse:"horse",armor:"shield",armour:"shield",guardian:"shield",ram:"ram",siege_crew:"ram"})[kind]??"command"),make("span","vc-r17-role-name",label),make("b",null,"×"+r.count),make("small","vc-r19-chip-activity",short));squad.append(item);
   }
  };''')
    return s

HELPERS=r'''
const roleKeys=Object.freeze([["worker","村民"],["spear","長矛兵"],["bow","弓箭手"],["horse","騎兵"],["armour","重甲兵"],["armor","重甲兵"],["guardian","護盾兵"],["ram","攻城槌"],["siege_crew","攻城兵"]]);
const modeLabels=Object.freeze({idle:"待命",move:"行軍",attack:"交戰",work:"採集／建設／修復",other:"其他／未回報"});
const modeColors=Object.freeze({idle:"#7d8b84",move:"#8dc9e1",attack:"#da9572",work:"#d2bc74",other:"#646a73"});
export function roleActivity(rows){
 const out={idle:0,move:0,attack:0,work:0,other:0};
 for(const r of rows){const m=r.mode;
  if(m==="idle"||m==="move"||m==="attack")out[m]++;
  else if(["gather","build","depot_build","repair","return","house_lost_delivery"].includes(m))out.work++;
  else out.other++;
 }
 return out;
}
export function roleActivityCaption(a){return Object.keys(modeLabels).filter(k=>a[k]>0).map(k=>modeLabels[k]+" "+a[k]).join(" · ")||"—";}
function roleRows(actors){
 const rows=[];
 for(const [key,label] of roleKeys){
  const list=actors.filter(a=>a.kind===key);
  if(list.length)rows.push({key,label,count:list.length,activity:roleActivity(list)});
 }
 const rest=actors.filter(a=>!names.has(a.kind));
 if(rest.length)rows.push({key:"other",label:"其他單位",count:rest.length,activity:roleActivity(rest)});
 return rows;
}
// Fail closed rather than displaying partial or ambiguous selection. All role
// counts come from current native visible actors; no destinations or arrival.
export function selectedRoleMuster(s){
 if(!active(s)||s.hud.selected.length<2||s.hud.selected.some(x=>!isCount(x))||new Set(s.hud.selected).size!==s.hud.selected.length)return null;
 const ids=new Set(s.hud.selected),all=s.actors.filter(a=>ids.has(a.id));
 if(all.length!==ids.size||new Set(all.map(a=>a.id)).size!==ids.size||all.some(a=>!validActor(s,a)||!hasLiveHp(a)||a.seat!==s.seat||a.selected!==true))return null;
 return roleRows(all);
}
function enemyComposition(actors){
 if(!actors)return null;
 const counts=roleKeys.map(([key,label])=>({key,label,n:actors.filter(a=>a.kind===key).length})).filter(x=>x.n);
 const rest=actors.filter(a=>!names.has(a.kind)).length;
 if(rest)counts.push({key:"other",label:"其他",n:rest});
 return counts;
}
'''

def transform_field(s):
    s=once(s,'const kinds=Object.freeze([["worker","村民"],["spear","長矛兵"],["bow","弓箭手"],["horse","騎兵"],["armor","重甲兵"],["guardian","護盾兵"],["ram","攻城槌"]]);',''+HELPERS+'\nconst kinds=roleKeys;')
    s=once(s,'&&Number.isFinite(a.hp)&&a.hp>0&&a.cell?.length===2','&&a.cell?.length===2')
    s=once(s,'function active(s){','const hasLiveHp=a=>Number.isFinite(a.hp)&&a.hp>0;\n// Enemy presence is native: bridge prefilters alive/current visibility and omits HP.\n// Require valid current cell and do not infer enemy HP or activity.\nfunction active(s){')
    s=once(s,'const own=valid.filter(a=>a.seat===s.seat),teams=new Set(own.map(a=>a.team));','const ownAll=valid.filter(a=>a.seat===s.seat);if(ownAll.some(a=>!hasLiveHp(a)))return null;\n const own=ownAll,teams=new Set(own.map(a=>a.team));')
    s=once(s,'const enemy=team===null?null:valid.filter(a=>a.team!==team);\n const allies=team===null?null:valid.filter(a=>a.seat!==s.seat&&a.team===team);','const enemy=team===null?null:valid.filter(a=>a.team!==team&&(a.hp===undefined||hasLiveHp(a)));\n const allies=team===null?null:valid.filter(a=>a.seat!==s.seat&&a.team===team&&hasLiveHp(a));')
    s=once(s,'return {key,label,count:list.length,idle,selected:marked};','return {key,label,count:list.length,idle,selected:marked,activity:roleActivity(list)};')
    s=once(s,'selected:unknown.filter(a=>a.selected===true&&selected.has(a.id)).length});','selected:unknown.filter(a=>a.selected===true&&selected.has(a.id)).length,activity:roleActivity(unknown)});')
    s=once(s,'return {own,enemy,allies,team,cargo,bank:s.hud.bank.slice(),rows,','return {own,enemy,allies,team,cargo,bank:s.hud.bank.slice(),rows,activity:roleActivity(own),selectedActivity:roleActivity(own.filter(a=>a.selected===true&&selected.has(a.id))),enemyComposition:enemyComposition(enemy),')
    s=once(s,'const CSS=`','''const CSS=`
/* In-world selection occupancy is unchanged: add a compact, pointer inert
   state badge inside existing role chips. Expanded roster remains on demand. */
.vc-command-r2.vc-premium-current .vc-r19-chip-activity{font:650 9px/1 system-ui,sans-serif;white-space:nowrap;color:#e0c588;padding-left:2px;border-left:1px solid #9a8a6255;pointer-events:none}
.vc-r19-muster{display:grid;gap:5px;padding:6px 8px;border:1px solid #a891596e;background:linear-gradient(150deg,#162c27,#14231e);font:600 11px/1.3 system-ui,sans-serif}
.vc-r19-muster strong{font-size:12px;color:#f1d9a1}.vc-r19-muster small{font-size:10px;color:#d4d9be}
.vc-r19-muster-ribbon{display:flex;height:6px;overflow:hidden;gap:1px;background:#121d1c;border:1px solid #a8915944;border-radius:2px}
.vc-r19-muster-ribbon i{height:100%;min-width:0}
.vc-r19-muster .vc-r19-legend{display:flex;flex-wrap:wrap;gap:3px 8px}.vc-r19-muster .vc-r19-legend span{white-space:nowrap}
.vc-r19-enemy{display:flex;flex-wrap:wrap;gap:4px 8px;padding:4px 6px;border:1px solid #aa6f56;color:#eed0b2;background:#452d2480;font:650 11px/1.3 system-ui,sans-serif}
.vc-r19-enemy[hidden],.vc-r19-muster-ribbon[hidden],.vc-r19-muster small[hidden]{display:none!important}
.vc-r9-role .vc-r19-muster-ribbon{width:100%;height:4px}.vc-r9-role .vc-r9-role-data{gap:2px}
@media(orientation:landscape) and (max-height:365px){.vc-r19-muster{padding:3px 6px;gap:2px}.vc-r19-muster .vc-r19-legend{gap:2px 5px}}
''')
    s=once(s,'const list=E("div","vc-r9-orders"),note=E("p","vc-r9-sheet-note","僅目前可見且已核實的單位。點定位只移動鏡頭，不改變選取、移動指令或資源。");sheet.append(head,stats,list,note);','''const list=E("div","vc-r9-orders"),note=E("p","vc-r9-sheet-note","只列目前原生可見單位。敵軍只呈現兵種與數量，不推測生命或行動。定位只移動鏡頭，不改變選取、指令或資源。");
 const muster=E("section","vc-r19-muster"),musterHeading=E("strong"),musterRibbon=E("div","vc-r19-muster-ribbon"),musterLegend=E("div","vc-r19-legend"),selectedNote=E("small"),enemyLine=E("section","vc-r19-enemy");
 muster.append(musterHeading,musterRibbon,musterLegend,selectedNote);sheet.append(head,stats,muster,enemyLine,list,note);''')
    s=once(s,'const rows=new Map();let shownSession=null,key="";','''const rows=new Map();let shownSession=null,key="",musterKey="";
 function ribbon(el,a){el.replaceChildren();if(!a){el.hidden=true;return;}el.hidden=false;for(const k of Object.keys(modeLabels))if(a[k]){const seg=E("i");seg.style.flex=String(a[k]);seg.style.background=modeColors[k];seg.title=modeLabels[k]+" "+a[k];el.append(seg);}el.setAttribute("role","img");el.setAttribute("aria-label",roleActivityCaption(a));}
 function paintMuster(q){
  const sig=JSON.stringify([q.activity,q.selectedActivity,q.selected,q.enemyComposition]);if(sig===musterKey)return;musterKey=sig;
  text(musterHeading,"我方目前可見 · "+q.own.length+" 位");ribbon(musterRibbon,q.activity);
  musterLegend.replaceChildren();for(const k of Object.keys(modeLabels))if(q.activity[k]){const row=E("span",null,"● "+modeLabels[k]+" "+q.activity[k]);row.style.color=modeColors[k];musterLegend.append(row);}
  selectedNote.hidden=q.selected===0;text(selectedNote,q.selected?"已選 "+q.selected+" · "+roleActivityCaption(q.selectedActivity):"");
  enemyLine.hidden=!q.enemyComposition?.length;enemyLine.replaceChildren();if(q.enemyComposition?.length)enemyLine.append(E("strong",null,"敵軍辨識："),...q.enemyComposition.map(r=>E("span",null,r.label+" ×"+r.n)));
 }''')
    s=once(s,'shownSession=null;key="";resetGesture();','shownSession=null;key="";musterKey="";resetGesture();')
    s=once(s,'const cards=[...q.rows.map(r=>({...r,detail:r.selected+" 已選 · "+r.idle+" 待命"}))];','paintMuster(q);\n  const cards=[...q.rows.map(r=>({...r,detail:r.selected+" 已選 · "+roleActivityCaption(r.activity)}))];')
    s=once(s,'detail:"目前選取"});','detail:roleActivityCaption(q.selectedActivity),activity:q.selectedActivity});')
    s=once(s,'detail:"最近可見敵軍"});','detail:"只用目前原生可見位置"});')
    s=once(s,'d.append(name,detail);b.append(d,E("span","vc-r9-compass","⌖"));','const bar=E("div","vc-r19-muster-ribbon");d.append(name,detail,bar);b.append(d,E("span","vc-r9-compass","⌖"));')
    s=once(s,'r={b,name,detail};','r={b,name,detail,bar};')
    s=once(s,'text(r.name,c.label+" ×"+c.count);text(r.detail,c.detail+" · 定位");','text(r.name,c.label+" ×"+c.count);text(r.detail,c.detail+" · 定位");ribbon(r.bar,c.activity);')
    return s
def overlay(p):
    f=Path(p)/'runtime'/'compatibility-field-desk-r9.mjs'
    return {'runtime/compatibility-field-desk-r19.mjs': transform_field(f.read_text()).encode()}
