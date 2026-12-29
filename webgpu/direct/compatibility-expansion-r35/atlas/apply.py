"""R35: fixed strategic atlas navigation, independently scrollable results.
Retains native current-row/visible-camera guards and does not mutate old routes.
"""
from pathlib import Path

def one(s,a,b):
    n=s.count(a)
    if n!=1: raise ValueError(f'R35 atlas anchor {a[:100]!r}: {n}')
    return s.replace(a,b,1)

CSS=r"""
/* R35: map mode navigation belongs to the dialog chrome, not the scrolling
   resource list. A tab and its first row remain in the operable viewport.
   Only the result list scrolls; 44px minimum for every touch target. */
.vc-atlas-card{grid-template-rows:minmax(44px,auto) auto minmax(0,1fr) auto;gap:5px}
.vc-atlas-card .vc-r16-filters{grid-template-columns:repeat(8,minmax(0,1fr));gap:4px;min-width:0}
.vc-atlas-card .vc-r16-filters button{min-height:44px;min-width:0;line-height:1.12;font-size:11px;flex-shrink:0}
.vc-atlas-card .vc-r16-filters button strong{font-size:12px}
.vc-atlas-card .vc-atlas-sidebar{min-height:0;overflow:hidden;display:flex;flex-direction:column;gap:4px}
.vc-atlas-card .vc-r16-survey{flex:1 1 0;min-height:0;overflow:hidden;grid-template-rows:auto minmax(0,1fr);align-content:start}
.vc-atlas-card .vc-r16-survey-summary{min-height:13px;grid-row:1;line-height:1.23}
.vc-atlas-card .vc-r16-survey-list,.vc-atlas-card .vc-r16-survey>.vc-atlas-actions,.vc-atlas-card .vc-r16-survey-empty{grid-row:2;min-height:0;align-content:start;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;touch-action:pan-y;scrollbar-width:thin;scrollbar-color:#968251 transparent;-webkit-overflow-scrolling:touch}
.vc-atlas-card .vc-r16-survey-list{grid-auto-rows:minmax(44px,auto)}
.vc-atlas-card .vc-r16-survey>.vc-atlas-actions{grid-auto-rows:minmax(44px,auto)}
.vc-atlas-card .vc-supply-mode-r13[hidden]{display:none!important}
.vc-atlas-card .vc-r16-survey-row{box-sizing:border-box;min-height:44px}
.vc-atlas-card .vc-r16-survey-row strong,.vc-atlas-card .vc-r16-survey-row small{overflow-wrap:anywhere}
.vc-atlas-card .vc-atlas-head{min-width:0}
.vc-atlas-card .vc-r17-atlas-title>.vc-atlas-sub{min-height:12px}
.vc-atlas-card .vc-atlas-foot{padding-inline:2px}
@media(orientation:portrait){
 .vc-atlas-card .vc-r16-filters{grid-template-columns:repeat(4,minmax(0,1fr))}
 .vc-atlas-card .vc-atlas-grid{grid-template-rows:minmax(80px,1fr) minmax(0,220px)}
}
@media(max-height:365px) and (orientation:landscape){
 .vc-atlas-card{gap:3px;padding:4px}
 .vc-atlas-card .vc-r16-filters{gap:3px}
 .vc-atlas-card .vc-r16-filters button strong{font-size:10px}
 .vc-atlas-card .vc-r16-survey-summary{font-size:10px}
 .vc-atlas-card .vc-atlas-foot{font-size:9px}
}
@media(max-height:260px) and (orientation:landscape){
 .vc-atlas-card .vc-atlas-foot{display:none}
 .vc-atlas-card .vc-atlas-head strong{font-size:13px}
 .vc-atlas-card .vc-r17-atlas-title>.vc-atlas-sub{font-size:9px;gap:1px 6px}
 .vc-atlas-card .vc-atlas-grid{gap:4px}
 .vc-atlas-card .vc-r16-survey-summary{font-size:9px}
}
"""

def transform_atlas(s):
    ed=lambda a,b: None
    s=one(s,'\n`;\nexport function mountStrategicAtlas','\n'+CSS+'\n`;\nexport function mountStrategicAtlas')
    s=one(s,"overlay.dataset.atlasLayout='r28-field-atlas';overlay.dataset.atlasNavigation='r33-current-scout-frontier-report'", "overlay.dataset.atlasLayout='r35-fixed-filter-rail';overlay.dataset.atlasNavigation='r35-active-scout-frontier-report';overlay.dataset.atlasScoutSamples='0';overlay.dataset.atlasScoutMsTotal='0';overlay.dataset.atlasScoutMsMax='0'")
    s=one(s,'actions.hidden=true;survey.append(surveyTitle,filters,surveySummary,surveyList,actions,surveyEmpty);','actions.hidden=true;filters.setAttribute("role","group");filters.setAttribute("aria-label","戰術圖分類");survey.append(surveyTitle,surveySummary,surveyList,actions,surveyEmpty);')
    s=one(s,'card.append(head,grid,foot)','card.append(head,filters,grid,foot)')
    s=one(s,"let shown=null,session=null,modeSession=null,lastKey='',origin='home',surveyKey='food',finger=null;", "let shown=null,session=null,modeSession=null,lastKey='',origin='home',surveyKey='food',finger=null;let scoutSamples=0,scoutTotalMs=0,scoutMaxMs=0;")
    s=one(s,"const quick=surveyKey==='locate',group=q.brief?.resources.find(r=>r.key===surveyKey),marker=RESOURCE_MARKERS.find(m=>m.key===surveyKey);", "const quick=surveyKey==='locate',group=q.brief?.resources.find(r=>r.key===surveyKey),marker=RESOURCE_MARKERS.find(m=>m.key===surveyKey);\n  // Reference modes affect resource distances only; no irrelevant row above scout results.\n  modeLine.hidden=!marker;")
    s=one(s,"k==='scout'?(q.scout?q.scout.count+' 格':'未核實')", "k==='scout'?(surveyKey==='scout'?(q.scout?q.scout.count+' 格':'未核實'):'探索')")
    s=one(s,"q.scout=scoutFrontier(s);", """// Only the active Scout tab needs the whole-map edge traversal.
  // No stale report is retained for a different snapshot or inactive tab.
  q.scout=null;
  if(surveyKey==='scout'){
   const start=performance.now();q.scout=scoutFrontier(s);
   const ms=performance.now()-start;scoutSamples++;scoutTotalMs+=ms;scoutMaxMs=Math.max(scoutMaxMs,ms);
   overlay.dataset.atlasScoutSamples=String(scoutSamples);
   overlay.dataset.atlasScoutMsTotal=scoutTotalMs.toFixed(2);
   overlay.dataset.atlasScoutMsMax=scoutMaxMs.toFixed(2);
  }""")
    s=one(s,"side.scrollTop=0;lastKey='';paint(shown)", "surveyList.scrollTop=0;actions.scrollTop=0;lastKey='';paint(shown)")
    s=one(s,"function dismiss(focus=false){overlay.hidden=true;", "function dismiss(focus=false){overlay.hidden=true;for(const n of surveyRows){delete n.b.dataset.atlasTargetId;delete n.b.dataset.atlasTargetCell;delete n.b.dataset.atlasTargetKind;}")

    s=one(s,"surveyKey=k;lastKey='';paint(shown);", "surveyKey=k;surveyList.scrollTop=0;actions.scrollTop=0;lastKey='';paint(shown);")
    # Evidence identifies the exact row currently represented in the UI;
    # hidden rows must not retain stale or unknown coordinates.
    s=one(s,"n.b.hidden=!r;n.b.disabled=!r;\n   if(!r)continue;", "n.b.hidden=!r;n.b.disabled=!r;\n   if(!r){delete n.b.dataset.atlasTargetId;delete n.b.dataset.atlasTargetCell;delete n.b.dataset.atlasTargetKind;continue;}\n   n.b.dataset.atlasTargetId=String(r.id);n.b.dataset.atlasTargetCell=JSON.stringify(r.cell);n.b.dataset.atlasTargetKind=surveyKey;")

    return s

def transform_console(s):
    return one(s,'./compatibility-strategic-atlas-r33.mjs','./compatibility-strategic-atlas-r35.mjs')

def overlay(src):
    src=Path(src)
    return {'runtime/compatibility-strategic-atlas-r35.mjs':transform_atlas((src/'runtime/compatibility-strategic-atlas-r33.mjs').read_text()).encode()}
