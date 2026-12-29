"""R17 compact tactical atlas, exact R16 base.

The three nearest live resource rows now precede all optional detail. Compact
landscape and portrait keep large controls; the old redundant nearest cards
are replaced by one optional shortcuts layer. No additional native authority.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R17 atlas anchor "+a[:100]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_console(s):
    return once(s,'./compatibility-strategic-atlas-r16.mjs','./compatibility-strategic-atlas-r17.mjs')

CSS=r'''
/* R17: show reference, filter, and three exact survey targets on one pane.
   The previous six summary cards forced users to scroll past them first.
   No touch target below 44px; short viewports retain a usable scroll fallback. */
.vc-atlas-card{max-width:760px;grid-template-rows:minmax(44px,auto) minmax(0,1fr) auto;gap:4px;padding:6px}
.vc-atlas-head{min-height:44px}
.vc-atlas-head strong{font-size:17px;letter-spacing:.045em}
.vc-atlas-head>.vc-r17-atlas-title{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}
.vc-r17-atlas-title>.vc-atlas-sub{display:flex;flex-wrap:wrap;justify-content:flex-start;gap:1px 12px;line-height:1.2}
.vc-atlas-grid{gap:6px;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr)}
.vc-atlas-mapbox{grid-template-rows:minmax(0,1fr) auto auto}
.vc-atlas-mapbox>.vc-supply-brief-r13{border-left:0;border-top:1px solid #615337;text-align:center;padding:3px 5px;font-size:10px;line-height:1.25}
.vc-atlas-mapbox>.vc-supply-brief-r13 strong{display:block;font-size:11px;white-space:normal}
.vc-atlas-legend-r14{font-size:9px;padding:2px 4px;gap:2px 7px}
.vc-atlas-sidebar{gap:4px}
.vc-r16-survey{padding:4px;gap:4px;display:grid;min-width:0}
.vc-r16-survey h3{display:none}
.vc-r16-filters{grid-template-columns:repeat(5,minmax(0,1fr));gap:3px}
.vc-atlas-card .vc-r16-filters button{display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.1;gap:2px;min-height:44px;padding:2px 1px;white-space:normal;overflow-wrap:normal}
.vc-r16-filters button strong{font-size:11px;color:inherit;white-space:nowrap}
.vc-r16-filters button small{font-size:9px;color:#c9d2b7;white-space:nowrap}
.vc-r16-filters button[aria-pressed=true] small{color:#3b4b34}
.vc-r16-survey-summary{font-size:11px;line-height:1.22;min-height:13px;white-space:normal}
.vc-r16-survey-list{gap:3px}
.vc-atlas-card .vc-r16-survey-row{grid-template-columns:22px minmax(0,1fr) minmax(44px,auto);gap:4px;padding:3px 5px;min-height:44px}
.vc-r16-survey-row strong{font-size:12px;line-height:1.15}
.vc-r16-survey-row small{font-size:10px;line-height:1.15}
.vc-r16-survey-row .vc-r16-locate{font-size:10px;line-height:1.15;text-align:right;font-weight:700;white-space:normal}
.vc-r16-survey-row[hidden],.vc-r16-survey-list[hidden],.vc-atlas-actions[hidden],.vc-r16-survey-empty[hidden]{display:none!important}
.vc-r16-survey>.vc-atlas-actions{grid-template-columns:1fr;gap:3px}
.vc-r16-survey>.vc-atlas-actions .vc-atlas-action{min-height:44px;display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-rows:auto auto;gap:1px 4px;padding:3px 6px;align-content:center}
.vc-r16-survey>.vc-atlas-actions .vc-atlas-action strong{grid-column:1}
.vc-r16-survey>.vc-atlas-actions .vc-atlas-action small{grid-column:1;grid-row:2;margin-top:0}
.vc-r16-survey>.vc-atlas-actions .vc-atlas-action .vc-atlas-nav-r15{grid-column:2;grid-row:1/span 2;align-self:center;text-align:right}
.vc-atlas-foot{font-size:10px;min-height:12px}
@media(orientation:portrait){
 .vc-atlas-card{max-height:760px}
 .vc-atlas-grid{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(100px,1fr) minmax(0,290px)}
}
@media(max-height:365px) and (orientation:landscape){
 .vc-atlas-card{gap:2px;padding:4px}
 .vc-atlas-sidebar,.vc-r16-survey{gap:3px}
 .vc-r16-survey{padding:3px}
 .vc-atlas-foot{font-size:9px}
 .vc-atlas-mapbox>.vc-supply-brief-r13{font-size:9px}
}
'''

PAINT_SURVEY=r''' function paintSurvey(s,q){
  const quick=surveyKey==='locate',group=q.brief?.resources.find(r=>r.key===surveyKey),marker=RESOURCE_MARKERS.find(m=>m.key===surveyKey);
  for(const [k,n] of surveyFilters){
   n.b.setAttribute('aria-pressed',String(k===surveyKey));
   const g=q.brief?.resources.find(r=>r.key===k);
   n.count.textContent=k==='sites'?q.surveySites.length+' 幢':k==='locate'?'鏡頭':(g?.visibleCount??0)+' 處';
  }
  surveyList.hidden=quick;actions.hidden=!quick;
  const rows=quick?[]:surveyKey==='sites'?q.surveySites.slice(0,3):group?.alternatives??[];
  if(quick)surveySummary.textContent='快捷定位 · 只移動鏡頭';
  else if(surveyKey==='sites')surveySummary.textContent=q.surveySites.length+' 幢己方設施 · 未完成工程優先';
  else surveySummary.textContent=marker.label+' ｜ '+(group?.visibleCount??0)+' 處 · '+(group?.visibleLeft??0).toLocaleString('zh-HK')+' 份 ｜ 近域 '+(group?.nearCount??0)+' 處';
  surveyEmpty.hidden=quick||rows.length>0;surveyEmpty.textContent=surveyKey==='sites'?'未見己方設施':q.brief?.reference?'未見此類可用存量':'先選擇有實際位置的參照點。';
  for(const [i,n] of surveyRows.entries()){
   const r=rows[i];n.row=r?{id:r.id,kind:r.kind,cell:r.cell.slice()}:null;n.key=r?surveyKey:null;n.b.hidden=!r;n.b.disabled=!r;
   if(!r)continue;
   const nav=atlasNavigationInfo(s,r.cell);n.locate.textContent=nav?.alreadyCentred?'已置中':nav?.stepLimited?'分段 ›':'定位 ›';
   n.b.title=nav?.stepLimited?'超出單次鏡頭移動幅度；需再次開啟地圖定位':'只移動鏡頭，不會命令單位';
   n.b.style.setProperty('--r16-resource',marker?.color??'#bda77b');n.name.textContent=surveyKey==='sites'?r.label+' #'+r.id:marker.label+' #'+r.id;
   n.facts.textContent=surveyKey==='sites'?(r.done?'已完成':'未完成')+(nav?' · 鏡頭 '+nav.distance.toFixed(1)+'m':''):r.left.toLocaleString('zh-HK')+' 份 · '+r.distance.toFixed(1)+'m'+(r.near?' · 近域':'');
  }
 }
'''

def atlas(s):
    s=once(s,'overlay.dataset.atlasLayout=\'r14-constrained\';overlay.dataset.atlasNavigation=\'r16-native-current-survey\'',"overlay.dataset.atlasLayout='r17-compact-three-row';overlay.dataset.atlasNavigation='r17-native-current-survey'")
    s=once(s,'\n`;\nexport function mountStrategicAtlas(',CSS+'\n`;\nexport function mountStrategicAtlas(')
    s=once(s,"title=elem('div');title.append(elem('strong','','戰場資源總覽'),elem('small','','即時戰術導航 · 僅目前可見資源及設施。'))","title=elem('div','vc-r17-atlas-title');title.append(elem('strong','','戰場資源總覽'))")
    s=once(s,"stat.append(a1,a2);const actions","stat.append(a1,a2);title.append(stat);const actions")
    s=once(s,"[['home','主城'],['selected','已選部隊'],['food','糧食'],['wood','木材'],['iron','鐵礦'],['flag','戰略據點']]","[['home','主城'],['selected','已選部隊'],['flag','戰略據點']]")
    s=once(s,'buttons.set(key,{b,v,nav,target:null})','buttons.set(key,{b,v,nav,target:null,press:null})')
    s=once(s,"const foot=elem('div','vc-atlas-foot','資源近域只計目前可見儲量；金圈／虛線不是可走路徑。點目標只移動鏡頭；不可由未探索區判斷公平。')","const foot=elem('div','vc-atlas-foot','僅目前可見資料 · 距離為直線，非可行路徑 · 點目標只移動鏡頭。')")
    s=once(s,"briefBox.append(briefLine,briefNote);","briefBox.append(briefLine,briefNote);mapwrap.append(briefBox);")
    s=once(s,"...RESOURCE_MARKERS.map(m=>[m.key,m.label,m.color]),['sites','設施','#bda77b']","...RESOURCE_MARKERS.map(m=>[m.key,m.label,m.color]),['sites','設施','#bda77b'],['locate','捷徑','#d5b778']")
    s=once(s,"const b=button(label,'');b.style.setProperty('--r16-resource',color);filters.append(b);surveyFilters.set(k,b);","const b=button('',''),labelNode=elem('strong','',label),count=elem('small','','—');b.append(labelNode,count);b.style.setProperty('--r16-resource',color);filters.append(b);surveyFilters.set(k,{b,count});")
    s=once(s,'surveyRows.push({b,badge,name,facts,row:null,key:null,press:null})','surveyRows.push({b,badge,name,facts,locate,row:null,key:null,press:null})')
    s=once(s,'survey.append(surveyTitle,filters,surveySummary,surveyList,surveyEmpty);\n side.append(stat,modeLine,briefBox,actions,survey);','actions.hidden=true;survey.append(surveyTitle,filters,surveySummary,surveyList,actions,surveyEmpty);\n side.append(modeLine,survey);')
    a=s.index(' function paintSurvey(s,q){');b=s.index('\n function paint(s){',a)
    s=s[:a]+PAINT_SURVEY+s[b:]
    # The old nearest-resource action buttons are superseded by individually
    # revalidated real rows. No hide-with-fake-totals or duplicate controls.
    a=s.index('  for(const r of q.resources){\n   const b=r.supply;');b=s.index('\n }\n function dispatch',a)
    s=s[:a]+s[b:]
    s=once(s,"for(const [k,b] of surveyFilters)b.addEventListener('click',","for(const [k,n] of surveyFilters)n.b.addEventListener('click',")
    # Same target and session across touch. Bound shortcut target movement
    # independently of the dynamic resource row handling inherited from R16.
    s=once(s,"for(const [key,n] of buttons)n.b.addEventListener('click',e=>{if(!e.isTrusted||!allowed()||n.b.disabled||!n.target)return;const target=focusDestination(client.snapshot,key,origin);if(!target||!sameTarget(n.target,target)){foot.textContent='目標已變動，請按目前顯示再選。';return;}dispatch({cell:target.cell},key);});",r"""for(const [key,n] of buttons){
  const sig=()=>n.target?JSON.stringify([session,origin,key,n.target.id,n.target.cell]):null;
  n.b.addEventListener('pointerdown',e=>{n.press=e.isTrusted&&e.isPrimary&&allowed()&&!n.b.disabled?{id:e.pointerId,x:e.clientX,y:e.clientY,sig:sig()}:null;});
  n.b.addEventListener('pointercancel',()=>{n.press=null;});
  n.b.addEventListener('pointermove',e=>{if(n.press&&e.pointerId===n.press.id&&Math.hypot(e.clientX-n.press.x,e.clientY-n.press.y)>9)n.press=null;});
  n.b.addEventListener('click',e=>{const old=n.press;n.press=null;if(!e.isTrusted||overlay.hidden||surveyKey!=='locate'||!allowed()||n.b.disabled||!n.target)return;
   if(e.detail!==0&&(!old||old.sig!==sig()||Math.hypot(e.clientX-old.x,e.clientY-old.y)>9)){foot.textContent='目標已變動，請按目前顯示再選。';return;}
   const target=focusDestination(client.snapshot,key,origin);if(!target||!sameTarget(n.target,target)){foot.textContent='目標已變動，請按目前顯示再選。';return;}
   dispatch({cell:target.cell},key);
  });
 }""")
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-strategic-atlas-r17.mjs':atlas((d/'compatibility-strategic-atlas-r16.mjs').read_text()).encode()}
