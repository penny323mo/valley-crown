"""R15 tactical navigation: selected-unit supply mode and bounded camera hints.
Native visibility and camera command authority, real topology, and R14 responsive
layout/gesture guards remain unchanged. No tactical path or order is generated.
"""
from pathlib import Path


def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R15 atlas anchor '+a[:100]+' count '+str(s.count(a)))
    return s.replace(a,b,1)


def transform_console(s):
    return once(s,'./compatibility-strategic-atlas-r14.mjs','./compatibility-strategic-atlas-r15.mjs')

ANCHOR=r'''// Use a real selected own actor currently on the observed terrain. Multiple
// selected units use the nearest-to-camera member, never a fictitious centroid.
// An actor which is no longer current/selected does not provide a reference.
export function selectedSupplyAnchor(s){
 const f=s?.view?.focus,selected=s?.hud?.selected;
 if(!Array.isArray(f)||f.length!==3||!f.every(finite)||!Array.isArray(selected))return null;
 const ids=new Set(selected),rows=(s.actors??[]).filter(a=>a.seat===s.seat&&Number.isSafeInteger(a.id)&&ids.has(a.id)&&current(s,a.cell)&&(!finite(a.hp)||a.hp>0));
 return rows.sort((a,b)=>distance(s,[f[0],f[2]],a.cell)-distance(s,[f[0],f[2]],b.cell)||a.id-b.id)[0]??null;
}
'''

def supply(s):
    s=once(s,"export function nativeSupplyBrief(s,origin='home'){",ANCHOR+"\nexport function nativeSupplyBrief(s,origin='home'){")
    s=once(s,"!['home','camera'].includes(origin)","!['home','camera','selected'].includes(origin)")
    s=once(s," const reference=origin==='home'?(home?physicalCenter(s.terrain,...home.cell):null):(Array.isArray(focus)&&focus.length===3&&focus.every(finite)?[focus[0],focus[2]]:null);",''' const anchor=origin==='selected'?selectedSupplyAnchor(s):null;
 const reference=origin==='home'?(home?physicalCenter(s.terrain,...home.cell):null):origin==='selected'?(anchor?physicalCenter(s.terrain,...anchor.cell):null):(Array.isArray(focus)&&focus.length===3&&focus.every(finite)?[focus[0],focus[2]]:null);''')
    s=once(s,'return {reference,origin,radius,mapCount:cap.count,','return {reference,origin,anchorId:anchor?.id??null,radius,mapCount:cap.count,')
    s=once(s," ctx.restore();\n}",''' // A distinct centre reticle differentiates the origin from the existing
 // native camera outline and resource markers. It expresses distance only.
 ctx.setLineDash([]);ctx.strokeStyle='#f1e5b7';ctx.fillStyle='#111e1a';ctx.lineWidth=1.5;ctx.beginPath();
 ctx.moveTo(p[0],p[1]-3.5);ctx.lineTo(p[0]+3.5,p[1]);ctx.lineTo(p[0],p[1]+3.5);ctx.lineTo(p[0]-3.5,p[1]);ctx.closePath();ctx.fill();ctx.stroke();
 ctx.restore();
}''')
    return s

NAV=r'''// The existing native helper caps one camera pan against logical viewport
// dimensions. Compare its exact output against the raw projected delta to
// explain whether one press can centre on a real current destination. This
// is a camera navigation hint, not pathfinding or a movement order.
export function atlasNavigationInfo(s,cell){
 if(!admitted(s)||!validCell(s,cell))return null;
 try{
  const pan=nativeCellPan(s,cell);if(!pan)return null;
  const v=s.view,[x,z]=physicalCenter(s.terrain,...cell),from=project(v,[v.focus[0],0,v.focus[2]]),to=project(v,[x,0,z]);
  if(![...from,...to,...pan].every(validNum))return null;
  const full=[to[0]-from[0],to[1]-from[1]],distance=Math.hypot(x-v.focus[0],z-v.focus[2]);
  if(!validNum(distance))return null;
  return {distance:Math.round(distance*10)/10,stepLimited:Math.hypot(full[0]-pan[0],full[1]-pan[1])>1,alreadyCentred:Math.hypot(...full)<1};
 }catch(_){return null;}
}
'''
CSS=r'''
/* R15 three reference modes fit the existing fixed-height R14 card. */
.vc-supply-mode-r13{grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}
.vc-atlas-card .vc-supply-mode-r13 button{padding:4px 3px;min-width:0;min-height:44px;line-height:1.2;overflow-wrap:anywhere}
.vc-atlas-nav-r15{color:#e9cf90;font-size:9px;line-height:1.2;font-weight:650;margin-top:2px}
.vc-atlas-mode-note-r15{color:#d9cfb1;font-size:10px;line-height:1.25}
'''

def atlas(s):
    s=once(s,"import {nativeSupplyBrief,drawSupplyMap} from './compatibility-supply-brief-r13.mjs';", "import {nativeSupplyBrief,drawSupplyMap} from './compatibility-supply-brief-r15.mjs';\nimport {physicalCenter} from './actual-topology.mjs';\nimport {project} from './console-contract.mjs';")
    s=once(s,'function layout(target)',NAV+'\nfunction layout(target)')
    s=once(s,'`;\nexport function mountStrategicAtlas(',CSS+'\n`;\nexport function mountStrategicAtlas(')
    s=once(s,"overlay.dataset.atlasLayout='r14-constrained'","overlay.dataset.atlasLayout='r14-constrained';overlay.dataset.atlasNavigation='r15-native-current'")
    s=once(s,"legend.append(elem('span','','金圈：近域 · 金框：鏡頭'));","legend.append(elem('span','','金圈：近域 · 金框：鏡頭 · ◇：參照點'));")
    s=once(s,"const b=button('','vc-atlas-action'),n=elem('strong','',label),v=elem('small','','—');b.append(n,v);", "const b=button('','vc-atlas-action'),n=elem('strong','',label),v=elem('small','','—'),nav=elem('span','vc-atlas-nav-r15','');nav.hidden=true;b.append(n,v,nav);")
    s=once(s,'buttons.set(key,{b,v,target:null})','buttons.set(key,{b,v,nav,target:null})')
    s=once(s,"cameraMode=button('鏡頭附近','');", "cameraMode=button('鏡頭附近',''),selectedMode=button('部隊附近','');selectedMode.title='以最近鏡頭的可見已選己方單位為參照';")
    s=once(s,'modeLine.append(homeMode,cameraMode);','modeLine.append(homeMode,cameraMode,selectedMode);')
    s=once(s,'q.brief?.startText,q.brief?.reference]);','q.brief?.startText,q.brief?.reference,q.brief?.anchorId,s.view?.focus,s.view?.logical_rect,s.view?.orthographic_size]);')
    s=once(s,"cameraMode.setAttribute('aria-pressed',String(origin==='camera'));", "cameraMode.setAttribute('aria-pressed',String(origin==='camera'));selectedMode.setAttribute('aria-pressed',String(origin==='selected'));")
    s=once(s,"briefLine.textContent=q.brief?.reference?((origin==='home'?'主城':'鏡頭')+'周邊 '+q.brief.radius+'m · 直線距離'):(origin==='home'?'主城不在目前視野':'鏡頭位置不可核實');", "briefLine.textContent=q.brief?.reference?((origin==='home'?'主城':origin==='selected'?'已選 #'+q.brief.anchorId:'鏡頭')+'周邊 '+q.brief.radius+'m · 直線距離'):(origin==='home'?'主城不在目前視野':origin==='selected'?'請在戰場選取可見己方單位':'鏡頭位置不可核實');")
    s=once(s,'function row(k,target,text){const n=buttons.get(k);n.target=layout(target);n.b.disabled=!n.target;n.v.textContent=text;}', '''function row(k,target,text){const n=buttons.get(k);n.target=layout(target);n.b.disabled=!n.target;n.v.textContent=text;
   const nav=target?atlasNavigationInfo(s,target.cell):null;n.nav.hidden=!nav;
   n.nav.textContent=nav?(nav.alreadyCentred?'鏡頭已置中':('距鏡頭 '+nav.distance.toFixed(1)+'m · '+(nav.stepLimited?'分段定位':'一次定位'))):'';
   n.b.title=nav?.stepLimited?'超出單次鏡頭移動幅度；需重新開啟地圖定位':'僅移動鏡頭，不會命令單位';
  }''')
    s=once(s,"for(const [b,k] of [[homeMode,'home'],[cameraMode,'camera']])", "for(const [b,k] of [[homeMode,'home'],[cameraMode,'camera'],[selectedMode,'selected']])")
    s=once(s,"if(!target||(key==='selected'?n.target.id!==target.id:!sameTarget(n.target,target))){", "if(!target||!sameTarget(n.target,target)){")
    return s


def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-strategic-atlas-r15.mjs':atlas((d/'compatibility-strategic-atlas-r14.mjs').read_text()).encode(),
            'runtime/compatibility-supply-brief-r15.mjs':supply((d/'compatibility-supply-brief-r13.mjs').read_text()).encode()}
