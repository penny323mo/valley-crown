"""R28 additive tactical atlas: current-only field intelligence and camera recon."""
from pathlib import Path

def one(s,a,b):
    n=s.count(a)
    if n!=1: raise ValueError(f'R28 atlas anchor {a[:95]!r} {n}')
    return s.replace(a,b,1)

def transform_console(s):
    return one(s,'from "./compatibility-strategic-atlas-r17.mjs";','from "./compatibility-strategic-atlas-r28.mjs";')

HELPERS=r'''
// R28 field reports use only currently disclosed, living native rows. Resolve
// own team from consistent native own actors/keep, never guess a faction.
const reportRole={worker:'村民',spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armor:'重甲兵',ram:'攻城槌',guardian:'護盾兵'};
const reportCell=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const positiveId=n=>Number.isSafeInteger(n)&&n>=0;
const playerSeat=(n,cap)=>positiveId(n)&&n<cap.count;
const nativeTeam=n=>n===0||n===1;
function uniqueRows(list){
 if(!Array.isArray(list))return [];
 const ids=new Map(),dupes=new Set();
 for(const row of list){if(!positiveId(row?.id))continue;if(ids.has(row.id))dupes.add(row.id);ids.set(row.id,row);}
 return [...ids.values()].filter(r=>!dupes.has(r.id));
}
function metric(s,r){
 const [x,z]=physicalCenter(s.terrain,...r.cell);
 return Math.hypot(x-s.view.focus[0],z-s.view.focus[2]);
}
function sortedNear(rows){return rows.filter(r=>validNum(r.distanceRaw)).sort((a,b)=>a.distanceRaw-b.distanceRaw||a.id-b.id).map(r=>({...r,distance:Math.round(r.distanceRaw*10)/10}));}

export function nativeFieldReport(s){
 if(!admitted(s))return null;
 const t=s.terrain,n=t.width*t.width,focus=s.view?.focus,cap=mapCapability(s);
 if(![t.current,t.explored,t.known].every(a=>a?.length===n)||!Array.isArray(focus)||focus.length!==3||!focus.every(validNum))return null;
 // The verified native bridge skips all dead actors. Only allied actor rows
 // include HP (frontier_v21_crossroads_webgpu_bridge.gd snapshot lines 451–463).
 // Hostiles are real living rows without hp; do not omit or synthesize hp.
 const rows=uniqueRows(s.actors).filter(r=>playerSeat(r.seat,cap)&&nativeTeam(r.team)&&typeof r.kind==='string'&&reportCell(r.cell)&&validCell(s,r.cell));
 const own=rows.filter(r=>r.seat===s.seat&&validNum(r.hp)&&r.hp>0);
 const home=uniqueRows(s.keeps).filter(r=>r.id===s.seat&&r.alive===true&&nativeTeam(r.team)&&reportCell(r.cell)&&validCell(s,r.cell));
 const teams=new Set([...own,...home].map(r=>r.team));
 if(teams.size!==1)return {knownTeam:false,own:own.length,allied:null,hostile:null,contacts:[]};
 const team=[...teams][0],allied=rows.filter(r=>r.seat!==s.seat&&r.team===team&&validNum(r.hp)&&r.hp>0);
 const hostile=rows.filter(r=>r.seat!==s.seat&&r.team!==team&&(r.hp===undefined||r.hp===null||validNum(r.hp)&&r.hp>0));
 const contacts=sortedNear(hostile.map(r=>({id:r.id,seat:r.seat,team:r.team,kind:r.kind,label:reportRole[r.kind]??'單位',cell:r.cell.slice(),hp:null,distanceRaw:metric(s,r)}))).slice(0,3);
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
// Current objectives are derived from verified native keep/flag rows ONLY.
// No hidden victory totals, progress countdown, or speculative control area.
export function nativeObjectiveReport(s,field=nativeFieldReport(s)){
 if(!admitted(s)||!field?.knownTeam)return {knownTeam:false,keeps:0,flags:{friendly:0,hostile:0,neutral:0},contacts:[]};
 const cap=mapCapability(s),team=field.team;
 const keep=uniqueRows(s.keeps).filter(r=>playerSeat(r.id,cap)&&nativeTeam(r.team)&&r.team!==team&&r.alive===true&&reportCell(r.cell)&&validCell(s,r.cell)).map(r=>({id:r.id,type:'keep',kind:'keep',label:'敵方主城',team:r.team,owner:r.id,cell:r.cell.slice(),status:'仍存活',distanceRaw:metric(s,r)}));
 const flags={friendly:0,hostile:0,neutral:0};
 const banners=uniqueRows(s.flags).filter(r=>reportCell(r.cell)&&validCell(s,r.cell)&&['central','outer'].includes(r.marker_shape)&&((r.owner===-1&&r.owner_team===-1)||(playerSeat(r.owner,cap)&&nativeTeam(r.owner_team)))).map(r=>{
  const side=r.owner===-1?'neutral':r.owner_team===team?'friendly':'hostile';
  flags[side]++;
  return {id:r.id,type:'flag',kind:r.marker_shape,team:r.owner_team,owner:r.owner,cell:r.cell.slice(),side,label:r.marker_shape==='central'?'中央據點':'外圍據點',status:side==='neutral'?'未歸屬':side==='friendly'?'己方陣營':'敵方陣營',distanceRaw:metric(s,r)};
 });
 // Prioritize an actually visible enemy keep, then nearby non-friendly
 // objectives; friendly banners fill remaining slots if appropriate.
 const hostileKeep=sortedNear(keep),other=sortedNear(banners.filter(r=>r.side!=='friendly')),friendly=sortedNear(banners.filter(r=>r.side==='friendly'));
 return {knownTeam:true,team,keeps:keep.length,flags,contacts:[...hostileKeep,...other,...friendly].slice(0,3)};
}
export function exactObjectiveContact(shown,now,row){
 if(!row||!admitted(shown)||!admitted(now)||shown.session!==now.session||!positiveId(row.id)||!reportCell(row.cell))return null;
 const first=nativeObjectiveReport(shown),second=nativeObjectiveReport(now);
 if(!first.knownTeam||!second.knownTeam||first.team!==second.team)return null;
 const match=r=>r.id===row.id&&r.type===row.type&&r.kind===row.kind&&r.team===row.team&&r.owner===row.owner&&cellKey(r.cell)===cellKey(row.cell);
 return first.contacts.some(match)?second.contacts.find(match)??null:null;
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
  ctx.lineWidth=2;ctx.strokeStyle=r.side==='friendly'?'#bce2b8':r.side==='neutral'?'#ecd99c':'#f9c19c';ctx.fillStyle=r.side==='friendly'?'#23442a':r.side==='neutral'?'#50401b':'#542319';
  ctx.beginPath();ctx.arc(p[0],p[1],7,0,Math.PI*2);ctx.fill();ctx.stroke();
  ctx.fillStyle='#fff2d3';ctx.fillText(String(index+1),p[0],p[1]+.4);
 }
 ctx.restore();
}
'''

def atlas(s):
    s=one(s,'mapCapability,mapCellCurrent,mapPan,nativeCellPan,nearestCurrentRow','mapCapability,mapCellCurrent,mapPan,nativeCellPan,nearestCurrentRow,mapTransform')
    s=one(s,'// The existing native helper caps one camera pan',HELPERS+'\n// The existing native helper caps one camera pan')
    s=one(s,'return {surveySites:actualSurveySites(s),home:keep,','const field=nativeFieldReport(s);return {field,objectives:nativeObjectiveReport(s,field),surveySites:actualSurveySites(s),home:keep,')
    s=one(s,"if(key==='sites'){","if(key==='field')return exactFieldContact(shown,now,row);\n if(key==='objective')return exactObjectiveContact(shown,now,row);\n if(key==='sites'){")
    s=one(s,'.vc-r16-filters{grid-template-columns:repeat(5,minmax(0,1fr));gap:3px}', '.vc-r16-filters{grid-template-columns:repeat(7,minmax(0,1fr));gap:3px}@media(max-width:620px){.vc-r16-filters{grid-template-columns:repeat(4,minmax(0,1fr));}}')
    s=one(s,"overlay.dataset.atlasLayout='r17-compact-three-row';overlay.dataset.atlasNavigation='r17-native-current-survey';","overlay.dataset.atlasLayout='r28-field-atlas';overlay.dataset.atlasNavigation='r28-current-hostile-objective-report';")
    s=one(s,"'戰場資源總覽'","'戰場情報總覽'")
    s=one(s,"['sites','設施','#bda77b'],['locate','捷徑','#d5b778']","['sites','設施','#bda77b'],['field','戰情','#eb9b7c'],['objective','目標','#d3c18b'],['locate','捷徑','#d5b778']")
    s=one(s,"b.style.setProperty('--r16-resource',color);filters.append(b);","b.style.setProperty('--r16-resource',color);b.dataset.atlasFilter=k;filters.append(b);")
    s=one(s,"const surveyFilters=new Map(),surveyRows=[];","surveySummary.dataset.atlasSummary='current';const surveyFilters=new Map(),surveyRows=[];")
    s=one(s,"n.count.textContent=k==='sites'?q.surveySites.length+' 幢':k==='locate'?'鏡頭':(g?.visibleCount??0)+' 處';","n.count.textContent=k==='field'?(q.field?.knownTeam?q.field.hostile+' 敵':'未核實'):k==='objective'?(q.objectives?.knownTeam?(q.objectives.keeps+q.objectives.flags.neutral+q.objectives.flags.hostile)+' 目標':'未核實'):k==='sites'?q.surveySites.length+' 幢':k==='locate'?'鏡頭':(g?.visibleCount??0)+' 處';")
    s=one(s,"const rows=quick?[]:surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];","const rows=quick?[]:surveyKey==='field'?q.field?.contacts??[]:surveyKey==='objective'?q.objectives?.contacts??[]:surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];")
    s=one(s,"else if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 未完成工程優先';","else if(surveyKey==='field')surveySummary.textContent=q.field?.knownTeam?'目前可見 · 己 '+q.field.own+' · 盟 '+q.field.allied+' · 敵 '+q.field.hostile+' ｜ 最近敵軍（最多 3 個）':'未能核實目前陣營';\n  else if(surveyKey==='objective')surveySummary.textContent=q.objectives?.knownTeam?'目前可見 · 敵城 '+q.objectives.keeps+' · 據點 己／中立／敵 '+q.objectives.flags.friendly+'／'+q.objectives.flags.neutral+'／'+q.objectives.flags.hostile:'未能核實目前陣營';\n  else if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 未完成工程優先';")
    s=one(s,"surveyEmpty.textContent=surveyKey==='sites'?", "surveyEmpty.textContent=surveyKey==='field'?(q.field?.knownTeam?'目前未見敵軍，不代表沒有敵軍':'陣營或鏡頭資料未核實'):surveyKey==='objective'?(q.objectives?.knownTeam?'目前沒有可定位的據點或敵城，不代表已取得勝利':'陣營或鏡頭資料未核實'):surveyKey==='sites'?")
    s=one(s,"n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice()}:null;","n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice(),seat:r.seat,team:r.team,type:r.type,owner:r.owner}:null;")
    s=one(s,"marker?.color??'#bda77b');n.name.textContent=surveyKey==='sites'?r.label+' #'+r.id:marker.label+' #'+r.id;","marker?.color??(surveyKey==='field'?'#eb9b7c':surveyKey==='objective'?'#d3c18b':'#bda77b'));n.name.textContent=(surveyKey==='field'||surveyKey==='objective'||surveyKey==='sites')?r.label+' #'+r.id:marker.label+' #'+r.id;")
    s=one(s,"n.facts.textContent=surveyKey==='sites'?","n.facts.textContent=surveyKey==='field'?'敵方生命未披露 · 鏡頭距離 '+r.distance.toFixed(1)+'m':surveyKey==='objective'?r.status+' · 鏡頭距離 '+r.distance.toFixed(1)+'m':surveyKey==='sites'?")
    s=one(s,"if(q.brief){drawSupplyMap(ctx,s,q.brief,large.width);drawSurveyChoices(ctx,s,q.brief,surveyKey,large.width);}","if(surveyKey==='field'){drawFieldContacts(ctx,s,q.field,large.width);}else if(surveyKey==='objective'){drawFieldContacts(ctx,s,q.objectives,large.width);}else if(q.brief){drawSupplyMap(ctx,s,q.brief,large.width);drawSurveyChoices(ctx,s,q.brief,surveyKey,large.width);}")
    s=one(s,"const key=JSON.stringify([origin,surveyKey,q.surveySites,","const key=JSON.stringify([origin,surveyKey,q.field,q.objectives,q.surveySites,")
    s=one(s,"a2.textContent='敵軍可見 '+q.enemy;","a2.textContent=q.field?.knownTeam?'敵軍可見 '+q.field.hostile:'敵軍未核實';")
    s=one(s,"briefLine.textContent=q.brief?.reference?", "briefLine.textContent=surveyKey==='field'?'戰情 · 紅色編號為目前可見敵軍':surveyKey==='objective'?'目標 · 編號為目前可見敵城及據點':q.brief?.reference?")
    s=one(s,"briefNote.textContent=q.brief?.startText??'未能核實開局位置；並非完整公平性審核。';","briefNote.textContent=surveyKey==='field'?'點編號列表只移動鏡頭，不會命令部隊；未探索及已失去視野的敵軍不列入。':surveyKey==='objective'?'只移動鏡頭，不會發出佔領／攻擊指令；不提供未探索的全場敵城或旗幟總數。':q.brief?.startText??'未能核實開局位置；並非完整公平性審核。';")
    s=one(s,"n.row.id,n.row.kind,n.row.cell,session","n.row.id,n.row.kind,n.row.cell,n.row.seat,n.row.team,n.row.type,n.row.owner,session")
    s=one(s,"foot.textContent='資源或設施已變動，請重新查看。';","foot.textContent=n.key==='field'?'敵軍已移動或離開視野，請重新查看。':n.key==='objective'?'據點／敵城狀態已變動，請重新查看。':'資源或設施已變動，請重新查看。';")
    s=one(s,"cap.count+' 人地圖 · '+(cap.hex?'六角':'方格')","cap.count+' 人地圖'+(cap.renderQualified?'':'（只有地圖來源，未驗證可玩）')+' · '+(cap.hex?'六角':'方格')")
    return s

def overlay(p):
    p=Path(p)
    return {'runtime/compatibility-strategic-atlas-r28.mjs':atlas((p/'runtime/compatibility-strategic-atlas-r17.mjs').read_text()).encode()}
