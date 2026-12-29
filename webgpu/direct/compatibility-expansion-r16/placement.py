"""R16 atlas: a live field survey, not a speculative map or game order.
Three individually located visible supply alternatives, current native construction
sites, role-aware selected reference, and same-session survey context across pans.
The native square/axial basis, visibility, and bounded camera protocol stay intact.
"""
from pathlib import Path


def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R16 atlas anchor '+a[:120]+' count '+str(s.count(a)))
    return s.replace(a,b,1)


def transform_console(s):
    return once(s,'./compatibility-strategic-atlas-r15.mjs','./compatibility-strategic-atlas-r16.mjs')


SUPPLY_FN=r'''// Present distinct finite current stocks, sorted by the actual chosen reference.
// Quantity is the observed native remaining stock, not a claim of accessibility.
const actorLabel={worker:'村民',spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armor:'重甲兵',ram:'攻城槌',guardian:'護盾兵'};
function uniqueRows(rows){const found=new Map(),dupes=new Set();for(const r of rows){if(found.has(r.id))dupes.add(r.id);found.set(r.id,r);}return [...found.values()].filter(r=>!dupes.has(r.id));}
function currentStockRows(s){return uniqueRows((s.stocks??[]).filter(r=>Number.isSafeInteger(r.id)&&r.id>=0&&Number.isSafeInteger(r.kind)&&RESOURCE_MARKERS[r.kind]&&finite(r.left)&&r.left>0&&current(s,r.cell)));}
function choicesFor(s,rows,reference){return reference?rows.map(r=>({r,d:distance(s,reference,r.cell)})).sort((a,b)=>a.d-b.d||a.r.id-b.r.id):[];}
const copyChoice=({r,d})=>({id:r.id,kind:r.kind,cell:r.cell.slice(),left:r.left,distance:round1(d),near:d<=radius+1e-8});
'''
SURVEY_DRAW=r'''// Numbered alternatives exist only in the selected live resource layer.
// Overlay is intentionally compact: exact map transform, no new path or fog.
export function drawSurveyChoices(ctx,s,brief,key,side){
 const group=brief?.resources.find(r=>r.key===key),marker=RESOURCE_MARKERS.find(m=>m.key===key);
 if(!group||!marker||!finite(side)||side<=0)return;
 const m=mapTransform(s,side,side);ctx.save();ctx.font='bold 9px system-ui,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
 for(const [i,r] of group.alternatives.entries()){
  if(!current(s,r.cell))continue;
  const [x,y]=m.cell(r.cell);if(![x,y].every(finite))continue;
  // Leave the stock mark in place and draw a small offset numbered callout.
  const dx=Math.max(8,Math.min(side-8,x+8)),dy=Math.max(8,Math.min(side-8,y-8));
  ctx.strokeStyle=marker.color;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(dx,dy);ctx.stroke();
  ctx.beginPath();ctx.arc(dx,dy,6.5,0,Math.PI*2);ctx.fillStyle='#12221d';ctx.fill();ctx.stroke();ctx.fillStyle='#fff4cf';ctx.fillText(String(i+1),dx,dy+.2);
 }
 ctx.restore();
}
'''


def supply(s):
    s=once(s,'// Use a real selected own actor',SUPPLY_FN+'\n// Use a real selected own actor')
    s=once(s,'const ids=new Set(selected),rows=(s.actors??[]).filter(a=>a.seat===s.seat&&Number.isSafeInteger(a.id)&&ids.has(a.id)&&current(s,a.cell)&&(!finite(a.hp)||a.hp>0));','const ids=new Set(selected),rows=uniqueRows((s.actors??[]).filter(a=>a.seat===s.seat&&Number.isSafeInteger(a.id)&&ids.has(a.id)&&current(s,a.cell)&&finite(a.hp)&&a.hp>0));')
    s=once(s,' const stocks=(s.stocks??[]).filter(r=>Number.isSafeInteger(r.id)&&finite(r.left)&&r.left>0&&current(s,r.cell));',' const stocks=currentStockRows(s);')
    s=once(s,'const visible=stocks.filter(r=>r.kind===i),rows=reference?visible.map(r=>({r,d:distance(s,reference,r.cell)})).sort((a,b)=>a.d-b.d||a.r.id-b.r.id):[];','const visible=stocks.filter(r=>r.kind===i),rows=choicesFor(s,visible,reference);')
    s=once(s,'return {key:m.key,visibleCount:visible.length,nearestVisible:', 'return {key:m.key,visibleCount:visible.length,visibleLeft:visible.reduce((v,r)=>v+r.left,0),alternatives:rows.slice(0,3).map(copyChoice),nearestVisible:')
    s=once(s,'origin,anchorId:anchor?.id??null,radius','origin,anchorId:anchor?.id??null,anchorName:anchor?actorLabel[anchor.kind]??\'單位\':null,radius')
    return s+'\n'+SURVEY_DRAW

ATLAS_FN=r'''// All listed facilities have a native own, fully current footprint. This is
// navigation to existing construction, never a buildable-site recommendation.
const facilityLabel={house:'民居',housing:'民居',barracks:'兵營',stable:'馬廄',range:'射箭場',market:'市場',warehouse:'貨倉',storehouse:'貨倉',farm:'農田',woodlot:'林場',watchtower:'瞭望塔',siege_workshop:'攻城工場',depot:'物資前哨'};
export function actualSurveySites(s){
 if(!admitted(s))return [];
 const ids=new Map(),dupes=new Set();
 for(const a of s.sites??[]){
  if(!Number.isSafeInteger(a.id)||a.id<0||a.owner!==s.seat||typeof a.kind!=='string'||typeof a.done!=='boolean'||!validCell(s,a.cell)||!Array.isArray(a.footprint)||!a.footprint.length||!a.footprint.every(c=>validCell(s,c)))continue;
  if(new Set(a.footprint.map(cellKey)).size!==a.footprint.length)continue;
  if(ids.has(a.id))dupes.add(a.id);ids.set(a.id,{id:a.id,kind:a.kind,cell:a.cell.slice(),done:a.done,owner:a.owner,label:facilityLabel[a.kind]??'設施'});
 }
 return [...ids.values()].filter(a=>!dupes.has(a.id)).sort((a,b)=>Number(a.done)-Number(b.done)||a.id-b.id);
}
// Revalidate the exact source row, not the current ordinal if stock rank
// changes or a facility is replaced during the tap. No unknown/depleted row.
export function exactSurveyTarget(shown,now,key,row){
 if(!row||!admitted(shown)||!admitted(now)||shown.session!==now.session||!Number.isSafeInteger(row.id)||!validCell(shown,row.cell)||!validCell(now,row.cell))return null;
 if(key==='sites'){
  const valid=s=>actualSurveySites(s).find(a=>a.id===row.id&&a.kind===row.kind&&cellKey(a.cell)===cellKey(row.cell));
  const a=valid(shown),b=valid(now);return a&&b?b:null;
 }
 const i=RESOURCE_MARKERS.findIndex(m=>m.key===key);if(i<0)return null;
 const valid=s=>{const rows=(s.stocks??[]).filter(a=>a.id===row.id&&validNum(a.left)&&a.left>0&&validCell(s,a.cell));return rows.length===1&&rows[0].kind===i&&rows[0].kind===row.kind&&cellKey(rows[0].cell)===cellKey(row.cell)?rows[0]:null;};
 const a=valid(shown),b=valid(now);return a&&b?b:null;
}
'''
CSS=r'''
/* R16 live survey: larger tab targets, compact individual native rows. */
.vc-r16-survey{background:#0d1916;border:1px solid #615337;box-sizing:border-box;padding:5px;flex-shrink:0;min-width:0;display:grid;gap:5px}
.vc-r16-survey h3{margin:0;color:#e9d494;font:720 12px/1.25 system-ui,sans-serif;letter-spacing:.035em}
.vc-r16-filters{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px}
.vc-atlas-card .vc-r16-filters button{min-width:0;padding:3px 1px;font-size:10px;overflow-wrap:anywhere;border-top:2px solid var(--r16-resource,#b39a69)}
.vc-atlas-card .vc-r16-filters button[aria-pressed=true]{background:#d8bd7f;color:#17241c;border-color:#f3e2ae}
.vc-r16-survey-summary{color:#cdd9be;font-size:10px;font-weight:500;line-height:1.3}
.vc-r16-survey-list{display:grid;gap:3px}
.vc-atlas-card .vc-r16-survey-row{display:grid;grid-template-columns:23px minmax(0,1fr) auto;align-items:center;gap:5px;text-align:left;min-height:44px;padding:4px 6px}
.vc-r16-survey-row .vc-r16-badge{border:1px solid var(--r16-resource,#ac9868);border-radius:50%;width:21px;height:21px;display:grid;place-items:center;color:#f4e2aa;font-size:11px}
.vc-r16-survey-row strong{display:block;color:#f4dfab;font-size:11px}
.vc-r16-survey-row small{display:block;color:#acc6ad;font-size:10px}
.vc-r16-survey-row .vc-r16-locate{color:#e6c97e;font-size:10px;white-space:nowrap}
.vc-r16-survey-row[hidden]{display:none!important}
.vc-r16-survey-empty{font-size:10px;color:#c1cbb5;line-height:1.3}
'''

UI_MOUNT=r''' const survey=elem('section','vc-r16-survey'),surveyTitle=elem('h3','','目前可見資源與設施'),filters=elem('div','vc-r16-filters'),surveySummary=elem('div','vc-r16-survey-summary'),surveyList=elem('div','vc-r16-survey-list'),surveyEmpty=elem('div','vc-r16-survey-empty');
 const surveyFilters=new Map(),surveyRows=[];
 for(const [k,label,color] of [...RESOURCE_MARKERS.map(m=>[m.key,m.label,m.color]),['sites','設施','#bda77b']]){
  const b=button(label,'');b.style.setProperty('--r16-resource',color);filters.append(b);surveyFilters.set(k,b);
 }
 for(let i=0;i<3;i++){
  const b=button('','vc-r16-survey-row'),badge=elem('span','vc-r16-badge',String(i+1)),body=elem('span'),name=elem('strong'),facts=elem('small'),locate=elem('span','vc-r16-locate','定位 ›');
  body.append(name,facts);b.append(badge,body,locate);b.hidden=true;b.disabled=true;surveyList.append(b);surveyRows.push({b,badge,name,facts,row:null,key:null,press:null});
 }
 survey.append(surveyTitle,filters,surveySummary,surveyList,surveyEmpty);
'''
UI_PAINT=r''' function paintSurvey(s,q){
  for(const [k,b] of surveyFilters)b.setAttribute('aria-pressed',String(k===surveyKey));
  const group=q.brief?.resources.find(r=>r.key===surveyKey),marker=RESOURCE_MARKERS.find(m=>m.key===surveyKey);
  const rows=surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];
  if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 先列未完成工程，最多三幢';
  else surveySummary.textContent=marker.label+' · 可見 '+(group?.visibleCount??0)+' 處／'+(group?.visibleLeft??0).toLocaleString('zh-HK')+' 份 · 三個最接近參照點';
  surveyEmpty.hidden=rows.length>0;surveyEmpty.textContent=surveyKey==='sites'?'未見己方設施':q.brief?.reference?'未見此類可用存量':'先選擇有實際位置的參照點。';
  for(const [i,n] of surveyRows.entries()){
   const r=rows[i];n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice()}:null;n.key=r?surveyKey:null;n.b.hidden=!r;n.b.disabled=!r;
   if(!r)continue;
   n.b.style.setProperty('--r16-resource',marker?.color??'#bda77b');n.name.textContent=surveyKey==='sites'?r.label+' #'+r.id:marker.label+' #'+r.id;
   n.facts.textContent=surveyKey==='sites'?(r.done?'已完成':'未完成'):r.left.toLocaleString('zh-HK')+' 份 · '+r.distance.toFixed(1)+'m'+(r.near?' · 近域':'');
  }
 }
'''


def atlas(s):
    s=once(s,'./compatibility-supply-brief-r15.mjs','./compatibility-supply-brief-r16.mjs')
    s=once(s,'{nativeSupplyBrief,drawSupplyMap}','{nativeSupplyBrief,drawSupplyMap,drawSurveyChoices}')
    s=once(s,'function layout(target)',ATLAS_FN+'\nfunction layout(target)')
    s=once(s,'return {home:keep,selected:', 'return {surveySites:actualSurveySites(s),home:keep,selected:')
    s=once(s,'const sel=new Set(s.hud.selected),selected=owned.filter(a=>sel.has(a.id));','const sel=new Set(s.hud.selected),selected=owned.filter(a=>sel.has(a.id)&&validNum(a.hp)&&a.hp>0);')
    s=once(s,'`;\nexport function mountStrategicAtlas(',CSS+'\n`;\nexport function mountStrategicAtlas(')
    s=once(s,"overlay.dataset.atlasNavigation='r15-native-current'","overlay.dataset.atlasNavigation='r16-native-current-survey'")
    s=once(s,"title.append(elem('strong','','即時戰術導航'),elem('small','','資源分布 · 目前可見地形；選擇目標後返回戰場。'))","title.append(elem('strong','','戰場資源總覽'),elem('small','','即時戰術導航 · 僅目前可見資源及設施。'))")
    s=once(s,"legend.append(elem('span','','金圈：近域 · 金框：鏡頭 · ◇：參照點'));","legend.append(elem('span','','金圈：近域 · 金框：鏡頭 · ◇：參照點 · ①②③：資源位置'));")
    s=once(s,' side.append(stat,modeLine,briefBox,actions);',UI_MOUNT+' side.append(stat,modeLine,briefBox,actions,survey);')
    s=once(s,"let shown=null,session=null,lastKey='',origin='home',finger=null;","let shown=null,session=null,modeSession=null,lastKey='',origin='home',surveyKey='food',finger=null;")
    s=once(s,' function paint(s){',UI_PAINT+'\n function paint(s){')
    s=once(s,'if(q.brief)drawSupplyMap(ctx,s,q.brief,large.width);','if(q.brief){drawSupplyMap(ctx,s,q.brief,large.width);drawSurveyChoices(ctx,s,q.brief,surveyKey,large.width);}')
    s=once(s,'const key=JSON.stringify([origin,layout(q.home)','const key=JSON.stringify([origin,surveyKey,q.surveySites,q.brief?.resources.map(r=>[r.visibleLeft,r.alternatives]),q.brief?.anchorName,layout(q.home)')
    s=once(s,"origin==='selected'?'已選 #'+q.brief.anchorId:'鏡頭'","origin==='selected'?q.brief.anchorName+' #'+q.brief.anchorId+'（已選）':'鏡頭'")
    s=once(s," row('home',q.home,"," paintSurvey(s,q);\n  row('home',q.home,")
    s=once(s,"session=shown.session;origin='home';overlay.hidden=false;","session=shown.session;if(modeSession!==session){modeSession=session;origin='home';surveyKey='food';}overlay.hidden=false;")
    s=once(s," close.addEventListener('click',e=>{if(e.isTrusted)dismiss(true);});",""" for(const [k,b] of surveyFilters)b.addEventListener('click',e=>{if(!e.isTrusted||overlay.hidden||!allowed()||surveyKey===k)return;surveyKey=k;lastKey='';paint(shown);});
 for(const n of surveyRows){
  const sig=()=>n.row?JSON.stringify([n.key,n.row.id,n.row.kind,n.row.cell,session]):null;
  n.b.addEventListener('pointerdown',e=>{n.press=e.isTrusted&&e.isPrimary&&allowed()&&!n.b.disabled?{id:e.pointerId,x:e.clientX,y:e.clientY,key:sig()}:null;});
  n.b.addEventListener('pointercancel',()=>{n.press=null;});
  n.b.addEventListener('pointermove',e=>{if(n.press&&e.pointerId===n.press.id&&Math.hypot(e.clientX-n.press.x,e.clientY-n.press.y)>9)n.press=null;});
  n.b.addEventListener('click',e=>{const old=n.press;n.press=null;if(!e.isTrusted||overlay.hidden||!allowed()||n.b.disabled||!n.row)return;
   if(e.detail!==0&&(!old||old.key!==sig()||Math.hypot(e.clientX-old.x,e.clientY-old.y)>9)){foot.textContent='目標位置已更新，請按目前顯示再選。';return;}
   const target=exactSurveyTarget(shown,client.snapshot,n.key,n.row);if(!target){foot.textContent='資源或設施已變動，請重新查看。';return;}dispatch({cell:target.cell},'survey-'+n.key+'-'+target.id);
  });
 }
 close.addEventListener('click',e=>{if(e.isTrusted)dismiss(true);});""")
    return s


def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-strategic-atlas-r16.mjs':atlas((d/'compatibility-strategic-atlas-r15.mjs').read_text()).encode(),
            'runtime/compatibility-supply-brief-r16.mjs':supply((d/'compatibility-supply-brief-r15.mjs').read_text()).encode()}
