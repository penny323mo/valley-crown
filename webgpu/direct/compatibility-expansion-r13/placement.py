"""R13 native-current strategic supply atlas, 2/4/6 exact map geometry.

Read-only per-home resource distribution, genuine physical distances and nearby
visible starts. It does not regenerate maps or claim full resource balance.
Only existing trusted camera navigation requests are used. Native placement
protocol and economic commands remain unchanged.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R13 strategic supply anchor "+a[:100])
    return s.replace(a,b,1)

def transform_console(s):
    return once(s,'./compatibility-strategic-atlas-r6.mjs','./compatibility-strategic-atlas-r13.mjs')

def atlas(s):
    s=once(s,"import {RESOURCE_MARKERS} from './compatibility-stock-markers.mjs';",
        "import {RESOURCE_MARKERS} from './compatibility-stock-markers.mjs';\nimport {nativeSupplyBrief,drawSupplyMap} from './compatibility-supply-brief-r13.mjs';")
    s=once(s,"export function atlasSummary(s){","export function atlasSummary(s,origin='camera'){")
    s=once(s,"const resources=RESOURCE_MARKERS.map", "const brief=nativeSupplyBrief(s,origin);\n const resources=RESOURCE_MARKERS.map")
    s=once(s,"return {...m,index:i,count:a.length,left:a.reduce((v,r)=>v+r.left,0),target:nearest(s,a)};",
        "return {...m,index:i,count:a.length,left:a.reduce((v,r)=>v+r.left,0),target:brief?.resources[i]?.target??(origin==='camera'?nearest(s,a):null),supply:brief?.resources[i]??null};")
    s=once(s,"enemy:enemy.length,resources,flag:nearest(s,flags),flagCount:flags.length};",
        "enemy:enemy.length,resources,flag:nearest(s,flags),flagCount:flags.length,brief};")
    s=once(s,"function focusDestination(s,key){const summary=atlasSummary(s);",
        "function focusDestination(s,key,origin){const summary=atlasSummary(s,origin);")
    s=once(s,".vc-atlas-foot{font-size:10px", """ .vc-supply-mode-r13{display:grid;grid-template-columns:1fr 1fr;gap:4px;}
.vc-atlas-card .vc-supply-mode-r13 button{min-height:44px;white-space:normal;font-size:11px;}
.vc-atlas-card .vc-supply-mode-r13 button[aria-pressed="true"]{color:#171c14;background:linear-gradient(155deg,#e0c68b,#b59a5c);border-color:#eecf88;box-shadow:inset 0 1px #fff5c4;}
.vc-supply-brief-r13{background:#0b1615;border-left:2px solid #b59a5c;padding:5px 7px;color:#d9dfc1;font-size:11px;line-height:1.4;}
.vc-supply-brief-r13 strong{color:#f4dd9b;}
.vc-atlas-foot{font-size:10px""")
    s=once(s,"title.append(elem('strong','','即時戰術導航'),elem('small','','現時可見地形；選擇目標後返回戰場。'));",
        "title.append(elem('strong','','即時戰術導航'),elem('small','','資源分布 · 目前可見地形；選擇目標後返回戰場。'));")
    s=once(s,"side.append(stat,actions);", """const modeLine=elem('div','vc-supply-mode-r13'),homeMode=button('主城供應',''),cameraMode=button('鏡頭附近','');
 modeLine.append(homeMode,cameraMode);
 const briefBox=elem('div','vc-supply-brief-r13'),briefLine=elem('strong'),briefNote=elem('div');briefBox.append(briefLine,briefNote);
 side.append(stat,modeLine,briefBox,actions);""")
    s=once(s,"let shown=null,session=null,lastKey='';","let shown=null,session=null,lastKey='',origin='home';")
    s=once(s,"function paint(s){const q=atlasSummary(s);if(!q){dismiss();return;}",
        "function paint(s){const q=atlasSummary(s,origin);if(!q){dismiss();return;}")
    s=once(s,"ctx.imageSmoothingEnabled=false;ctx.drawImage(map,0,0,256,256);",
        "ctx.imageSmoothingEnabled=false;ctx.drawImage(map,0,0,256,256);if(q.brief)drawSupplyMap(ctx,s,q.brief,large.width);")
    s=once(s,"const key=JSON.stringify([layout(q.home),layout(q.selected),q.selectedCount,q.owned,q.enemy,q.resources.map(r=>[r.count,r.left,layout(r.target)]),q.flagCount,layout(q.flag)]);",
        "const key=JSON.stringify([origin,layout(q.home),layout(q.selected),q.selectedCount,q.owned,q.enemy,q.resources.map(r=>[r.count,r.left,layout(r.target),r.supply?.nearCount,r.supply?.nearLeft,r.supply?.distance]),q.flagCount,layout(q.flag),q.brief?.startText,q.brief?.reference]);")
    s=once(s,"  function row(k,target,text)", """  homeMode.setAttribute('aria-pressed',String(origin==='home'));cameraMode.setAttribute('aria-pressed',String(origin==='camera'));
  briefLine.textContent=q.brief?.reference?((origin==='home'?'主城':'鏡頭')+'周邊 '+q.brief.radius+'m · 直線距離'):(origin==='home'?'主城不在目前視野':'鏡頭位置不可核實');
  briefNote.textContent=q.brief?.startText??'未能核實開局位置；並非完整公平性審核。';
  function row(k,target,text)""")
    s=once(s,"for(const r of q.resources)row(r.key,r.target,r.count?r.count+' 處 · 餘量 '+r.left.toLocaleString('zh-HK'):'目前未見');",
        """for(const r of q.resources){
   const b=r.supply;
   row(r.key,r.target,b?.target?('近域 '+b.nearCount+' 處 · '+b.nearLeft.toLocaleString('zh-HK')+' 份｜最近 '+b.distance.toFixed(1)+'m'):(r.count?'可見 '+r.count+' 處 · 參照點未核實':'目前未見'));
  }""")
    s=once(s,"open.addEventListener('click',e=>{if(!e.isTrusted||!allowed())return;resetGesture();session=shown.session;",
        """for(const [b,k] of [[homeMode,'home'],[cameraMode,'camera']])b.addEventListener('click',e=>{if(!e.isTrusted||overlay.hidden||!allowed()||origin===k)return;origin=k;lastKey='';paint(shown);});
 open.addEventListener('click',e=>{if(!e.isTrusted||!allowed())return;resetGesture();session=shown.session;origin='home';""")
    s=once(s,"const target=focusDestination(client.snapshot,key);","const target=focusDestination(client.snapshot,key,origin);")
    s=once(s,"只顯示目前可見目標；遠距離每次只移動一段，未探索位置不會洩漏。","資源近域只計目前可見儲量；金圈／虛線不是可走路徑。點目標只移動鏡頭；不可由未探索區判斷公平。")
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-strategic-atlas-r13.mjs':atlas((d/'compatibility-strategic-atlas-r6.mjs').read_text()).encode(),
            'runtime/compatibility-supply-brief-r13.mjs':JS.encode()}

JS=r'''
// Real current native rows only; no fog leakage, player spawn invention,
// placement decision, or gameplay write. Source-only on exact 2/6 terrain.
import {mapCapability,mapCellCurrent,mapTransform} from './compatibility-native-map-topology-r6.mjs';
import {physicalCenter} from './actual-topology.mjs';
import {RESOURCE_MARKERS} from './compatibility-stock-markers.mjs';
const finite=Number.isFinite, radius=18;
const point=c=>Array.isArray(c)&&c.length===2&&c.every(Number.isSafeInteger);
const current=(s,c)=>point(c)&&mapCellCurrent(s.terrain,c);
const metric=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const round1=n=>Math.round(n*10)/10;
const distance=(s,ref,cell)=>metric(ref,physicalCenter(s.terrain,...cell));

export function nativeSupplyBrief(s,origin='home'){
 const cap=mapCapability(s);
 if(!cap.ready||s?.hud?.lifecycle_state!=='battle'||s.input_allowed!==true||s.hud.pending||!['home','camera'].includes(origin))return null;
 const t=s.terrain,n=t.width*t.width;if(![t.current,t.explored,t.known].every(a=>a?.length===n))return null;
 const keeps=(s.keeps??[]).filter(r=>Number.isSafeInteger(r.id)&&r.alive===true&&current(s,r.cell)),home=keeps.find(r=>r.id===s.seat)??null,focus=s.view?.focus;
 const reference=origin==='home'?(home?physicalCenter(s.terrain,...home.cell):null):(Array.isArray(focus)&&focus.length===3&&focus.every(finite)?[focus[0],focus[2]]:null);
 const team=Number.isInteger(home?.team)?home.team:null;
 const other=home&&team!==null?keeps.filter(r=>r.id!==home.id&&Number.isInteger(r.team)):[],ally=other.filter(r=>r.team===team),rival=other.filter(r=>r.team!==team);
 const nearestKeep=rows=>home&&rows.length?round1(Math.min(...rows.map(r=>distance(s,physicalCenter(s.terrain,...home.cell),r.cell)))):null;
 const allyDist=nearestKeep(ally),rivalDist=nearestKeep(rival);
 const startText='可見存活主城 '+keeps.length+'/'+cap.count+(team!==null?'｜盟友 '+(allyDist===null?'未見':allyDist.toFixed(1)+'m')+'｜敵方 '+(rivalDist===null?'未見':rivalDist.toFixed(1)+'m'):'｜陣營未核實');
 const stocks=(s.stocks??[]).filter(r=>Number.isSafeInteger(r.id)&&finite(r.left)&&r.left>0&&current(s,r.cell));
 const resources=RESOURCE_MARKERS.map((m,i)=>{
   const visible=stocks.filter(r=>r.kind===i),rows=reference?visible.map(r=>({r,d:distance(s,reference,r.cell)})).sort((a,b)=>a.d-b.d||a.r.id-b.r.id):[];
   const near=rows.filter(q=>q.d<=radius+1e-8),first=rows[0];
   return {key:m.key,visibleCount:visible.length,nearestVisible:!!first,nearCount:near.length,nearLeft:near.reduce((v,q)=>v+q.r.left,0),target:first?.r??null,distance:first?round1(first.d):null};
 });
 return {reference,origin,radius,mapCount:cap.count,topology:cap.hex?'axial':'square',sourceOnly:cap.sourceOnly===true,startText,resources,currentKeeps:keeps.length};
}

export function drawSupplyMap(ctx,s,brief,side){
 if(!brief?.reference||!finite(side)||side<=0)return;
 const m=mapTransform(s,side,side),p=m.world(...brief.reference),e=m.world(brief.reference[0]+brief.radius,brief.reference[1]);
 if(!p.every(finite)||!e.every(finite))return;
 ctx.save();
 // Circle indicates metric range only; a dotted link is never a walkable path.
 ctx.strokeStyle='#e8cd8cc9';ctx.lineWidth=1;ctx.setLineDash([3,3]);ctx.beginPath();ctx.arc(p[0],p[1],Math.abs(e[0]-p[0]),0,Math.PI*2);ctx.stroke();
 for(const [i,r] of brief.resources.entries()){
   if(!r.target||!current(s,r.target.cell))continue;
   const q=m.cell(r.target.cell);ctx.strokeStyle=RESOURCE_MARKERS[i].color;ctx.setLineDash([2,3]);ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke();
   ctx.setLineDash([]);ctx.beginPath();ctx.arc(q[0],q[1],5,0,Math.PI*2);ctx.stroke();
 }
 ctx.restore();
}
'''
