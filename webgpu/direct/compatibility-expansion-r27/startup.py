"""R27 additive tactical atlas: current-only field intelligence and camera recon."""
from pathlib import Path

def one(s,a,b):
    n=s.count(a)
    if n!=1: raise ValueError(f'R27 atlas anchor {a[:95]!r} {n}')
    return s.replace(a,b,1)

def transform_console(s):
    return one(s,'from "./compatibility-strategic-atlas-r17.mjs";','from "./compatibility-strategic-atlas-r27.mjs";')

HELPERS=r'''
// R27 field reports use only currently disclosed, living native rows. Resolve
// own team from consistent native own actors/keep, never guess a faction.
const reportRole={worker:'村民',spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armor:'重甲兵',ram:'攻城槌',guardian:'護盾兵'};
const reportCell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const positiveId=n=>Number.isSafeInteger(n)&&n>=0;
export function nativeFieldReport(s){
 if(!admitted(s))return null;
 const t=s.terrain,n=t.width*t.width,focus=s.view?.focus;
 if(![t.current,t.explored,t.known].every(a=>a?.length===n)||!Array.isArray(focus)||focus.length!==3||!focus.every(validNum))return null;
 // Remove duplicated IDs from the entire actor list rather than choosing
 // one possibly inconsistent current record.
 const ids=new Map(),dupes=new Set();
 for(const r of s.actors??[]){
  if(!positiveId(r?.id))continue;
  if(ids.has(r.id))dupes.add(r.id);
  ids.set(r.id,r);
 }
 const rows=[...ids.values()].filter(r=>!dupes.has(r.id)&&positiveId(r.seat)&&positiveId(r.team)&&typeof r.kind==='string'&&validNum(r.hp)&&r.hp>0&&reportCell(r.cell)&&validCell(s,r.cell));
 const own=rows.filter(r=>r.seat===s.seat);
 const home=(s.keeps??[]).filter(r=>r.id===s.seat&&r.alive===true&&positiveId(r.team)&&reportCell(r.cell)&&validCell(s,r.cell));
 const teams=new Set([...own,...home].map(r=>r.team));
 if(teams.size!==1)return {knownTeam:false,own:own.length,allied:null,hostile:null,contacts:[]};
 const team=[...teams][0],allied=rows.filter(r=>r.seat!==s.seat&&r.team===team),hostile=rows.filter(r=>r.seat!==s.seat&&r.team!==team);
 const contacts=hostile.map(r=>{
  const [x,z]=physicalCenter(t,...r.cell);
  const d=Math.hypot(x-focus[0],z-focus[2]);
  return {id:r.id,seat:r.seat,team:r.team,kind:r.kind,label:reportRole[r.kind]??'單位',cell:r.cell.slice(),hp:r.hp,d};
 }).filter(r=>validNum(r.d)).sort((a,b)=>a.d-b.d||a.id-b.id).slice(0,3).map(r=>({...r,distance:Math.round(r.d*10)/10}));
 return {knownTeam:true,team,own:own.length,allied:allied.length,hostile:hostile.length,contacts};
}
export function exactFieldContact(shown,now,row){
 if(!row||!admitted(shown)||!admitted(now)||shown.session!==now.session||!positiveId(row.id)||!reportCell(row.cell))return null;
 const signature=(a,b)=>a&&a.id===b.id&&a.seat===b.seat&&a.team===b.team&&a.kind===b.kind&&cellKey(a.cell)===cellKey(b.cell);
 const first=nativeFieldReport(shown),second=nativeFieldReport(now);
 if(!first?.knownTeam||!second?.knownTeam||first.team!==second.team)return null;
 const a=first.contacts.find(a=>signature(a,row)),b=second.contacts.find(a=>signature(a,row));
 return a&&b?b:null;
}
// Draw numbered field observations only for the current hostile rows,
// above the genuine rendered native minimap. No estimated area of control.
export function drawFieldContacts(ctx,s,report,side){
 if(!report?.knownTeam||!report.contacts.length||!validNum(side)||side<=0)return;
 const m=mapTransform(s,side,side);
 ctx.save();ctx.font='bold 10px system-ui,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
 for(const [index,r] of report.contacts.entries()){
  if(!validCell(s,r.cell))continue;
  const p=m.cell(r.cell);if(!p.every(validNum))continue;
  ctx.lineWidth=2;ctx.strokeStyle='#f9c19c';ctx.fillStyle='#542319';
  ctx.beginPath();ctx.arc(p[0],p[1],7,0,Math.PI*2);ctx.fill();ctx.stroke();
  ctx.fillStyle='#fff2d3';ctx.fillText(String(index+1),p[0],p[1]+.4);
 }
 ctx.restore();
}
'''

def atlas(s):
    s=one(s,'mapCapability,mapCellCurrent,mapPan,nativeCellPan,nearestCurrentRow','mapCapability,mapCellCurrent,mapPan,nativeCellPan,nearestCurrentRow,mapTransform')
    s=one(s,'// The existing native helper caps one camera pan',HELPERS+'\n// The existing native helper caps one camera pan')
    s=one(s,'return {surveySites:actualSurveySites(s),home:keep,','return {field:nativeFieldReport(s),surveySites:actualSurveySites(s),home:keep,')
    s=one(s,'if(key===\'sites\'){','if(key===\'field\')return exactFieldContact(shown,now,row);\n if(key===\'sites\'){')
    s=one(s,'.vc-r16-filters{grid-template-columns:repeat(5,minmax(0,1fr));gap:3px}', '.vc-r16-filters{grid-template-columns:repeat(6,minmax(0,1fr));gap:3px}')
    s=one(s,"overlay.dataset.atlasLayout='r17-compact-three-row';overlay.dataset.atlasNavigation='r17-native-current-survey';","overlay.dataset.atlasLayout='r27-field-atlas';overlay.dataset.atlasNavigation='r27-current-hostile-report';")
    s=one(s,"'戰場資源總覽'","'戰場情報總覽'")
    s=one(s,"['sites','設施','#bda77b'],['locate','捷徑','#d5b778']","['sites','設施','#bda77b'],['field','戰情','#eb9b7c'],['locate','捷徑','#d5b778']")
    s=one(s,"b.style.setProperty('--r16-resource',color);filters.append(b);","b.style.setProperty('--r16-resource',color);b.dataset.atlasFilter=k;filters.append(b);")
    s=one(s,"const surveyFilters=new Map(),surveyRows=[];","surveySummary.dataset.atlasSummary='current';const surveyFilters=new Map(),surveyRows=[];")
    s=one(s,"n.count.textContent=k==='sites'?q.surveySites.length+' 幢':k==='locate'?'鏡頭':(g?.visibleCount??0)+' 處';","n.count.textContent=k==='field'?(q.field?.knownTeam?q.field.hostile+' 敵':'未核實'):k==='sites'?q.surveySites.length+' 幢':k==='locate'?'鏡頭':(g?.visibleCount??0)+' 處';")
    s=one(s,"const rows=quick?[]:surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];","const rows=quick?[]:surveyKey==='field'?q.field?.contacts??[]:surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];")
    s=one(s,"else if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 未完成工程優先';","else if(surveyKey==='field')surveySummary.textContent=q.field?.knownTeam?'目前可見 · 己 '+q.field.own+' · 盟 '+q.field.allied+' · 敵 '+q.field.hostile+' ｜ 最近敵軍（最多 3 個）':'未能核實目前陣營';\n  else if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 未完成工程優先';")
    s=one(s,"surveyEmpty.textContent=surveyKey==='sites'?", "surveyEmpty.textContent=surveyKey==='field'?(q.field?.knownTeam?'目前未見敵軍，不代表沒有敵軍':'陣營或鏡頭資料未核實'):surveyKey==='sites'?")
    s=one(s,"n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice()}:null;","n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice(),seat:r.seat,team:r.team}:null;")
    s=one(s,"marker?.color??'#bda77b');n.name.textContent=surveyKey==='sites'?r.label+' #'+r.id:marker.label+' #'+r.id;","marker?.color??(surveyKey==='field'?'#eb9b7c':'#bda77b'));n.name.textContent=(surveyKey==='field'||surveyKey==='sites')?r.label+' #'+r.id:marker.label+' #'+r.id;")
    s=one(s,"n.facts.textContent=surveyKey==='sites'?","n.facts.textContent=surveyKey==='field'?'生命 '+Math.round(r.hp)+' · 鏡頭距離 '+r.distance.toFixed(1)+'m':surveyKey==='sites'?")
    s=one(s,"if(q.brief){drawSupplyMap(ctx,s,q.brief,large.width);drawSurveyChoices(ctx,s,q.brief,surveyKey,large.width);}","if(surveyKey==='field'){drawFieldContacts(ctx,s,q.field,large.width);}else if(q.brief){drawSupplyMap(ctx,s,q.brief,large.width);drawSurveyChoices(ctx,s,q.brief,surveyKey,large.width);}")
    s=one(s,"const key=JSON.stringify([origin,surveyKey,q.surveySites,","const key=JSON.stringify([origin,surveyKey,q.field,q.surveySites,")
    s=one(s,"a2.textContent='敵軍可見 '+q.enemy;","a2.textContent=q.field?.knownTeam?'敵軍可見 '+q.field.hostile:'敵軍未核實';")
    s=one(s,"briefLine.textContent=q.brief?.reference?", "briefLine.textContent=surveyKey==='field'?'戰情 · 紅色編號為目前可見敵軍':q.brief?.reference?")
    s=one(s,"briefNote.textContent=q.brief?.startText??'未能核實開局位置；並非完整公平性審核。';","briefNote.textContent=surveyKey==='field'?'點編號列表只移動鏡頭，不會命令部隊；未探索及已失去視野的敵軍不列入。':q.brief?.startText??'未能核實開局位置；並非完整公平性審核。';")
    s=one(s,"n.row.id,n.row.kind,n.row.cell,session","n.row.id,n.row.kind,n.row.cell,n.row.seat,n.row.team,session")
    s=one(s,"foot.textContent='資源或設施已變動，請重新查看。';","foot.textContent=n.key==='field'?'敵軍已移動或離開視野，請重新查看。':'資源或設施已變動，請重新查看。';")
    return s

def overlay(p):
    p=Path(p)
    return {'runtime/compatibility-strategic-atlas-r27.mjs':atlas((p/'runtime/compatibility-strategic-atlas-r17.mjs').read_text()).encode()}
