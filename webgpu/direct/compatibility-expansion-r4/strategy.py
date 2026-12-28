"""R4 current-authority tactical atlas. Actual camera navigation only.
No map generation, hidden-state memory, new gameplay action, pause, or deployment.
"""
MODULE='runtime/compatibility-strategic-atlas-r4.mjs'
JS=r'''import {current,minimapRows,boundedMinimapPan} from './console-contract.mjs';
import {mapCapability,mapCellCurrent,mapTransform,mapPan} from './compatibility-native-map-topology.mjs';
import {RESOURCE_MARKERS} from './compatibility-stock-markers.mjs';
const elem=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
const button=(text,cls)=>{const b=elem('button',cls,text);b.type='button';return b;};
const validNum=Number.isFinite;
function admitted(s){const c=mapCapability(s);return c.ready&&c.renderQualified&&s.hud?.lifecycle_state==='battle'&&s.input_allowed===true&&!s.hud.pending;}
const validCell=(s,c)=>Array.isArray(c)&&c.length===2&&(s.terrain.hex?mapCellCurrent(s.terrain,c):current(s.terrain,c));
const cellKey=c=>c.join(',');
function nearest(s,rows){const f=s.view.focus,m=s.terrain.cell_m;return rows.slice().sort((a,b)=>Math.hypot(a.cell[0]*m-f[0],a.cell[1]*m-f[2])-Math.hypot(b.cell[0]*m-f[0],b.cell[1]*m-f[2])||a.id-b.id)[0]??null;}
// Read actual current rows only. A resource count is the sum of the exact
// visible non-depleted native rows, not a forecast or hidden enemy economy.
export function atlasSummary(s){
 if(!admitted(s))return null;
 const keep=(s.keeps??[]).find(a=>a.id===s.seat&&a.alive&&validCell(s,a.cell))??null;
 const owned=(s.actors??[]).filter(a=>a.seat===s.seat&&validCell(s,a.cell));
 const sel=new Set(s.hud.selected),selected=owned.filter(a=>sel.has(a.id));
 const resources=RESOURCE_MARKERS.map((m,i)=>{const a=(s.stocks??[]).filter(r=>r.kind===i&&validNum(r.left)&&r.left>0&&validCell(s,r.cell));return {...m,index:i,count:a.length,left:a.reduce((v,r)=>v+r.left,0),target:nearest(s,a)};});
 const flags=(s.flags??[]).filter(a=>validCell(s,a.cell));
 const team=owned.find(a=>Number.isInteger(a.team))?.team??keep?.team;
 const enemy=(s.actors??[]).filter(a=>Number.isInteger(team)&&Number.isInteger(a.team)&&a.team!==team&&validCell(s,a.cell));
 return {home:keep,selected:nearest(s,selected),selectedCount:selected.length,owned:owned.length,enemy:enemy.length,resources,flag:nearest(s,flags),flagCount:flags.length};
}
function layout(target){if(!target)return null;return {id:target.id,cell:target.cell.slice()};}
function sameTarget(a,b){return !!a&&!!b&&a.id===b.id&&cellKey(a.cell)===cellKey(b.cell);}
function focusDestination(s,key){const summary=atlasSummary(s);if(!summary)return null;if(key==='home')return summary.home;if(key==='selected')return summary.selected;if(key==='flag')return summary.flag;return summary.resources.find(q=>q.key===key)?.target??null;}
// Preserve camera protocol's bounded delta. Far objectives are approached by
// one explicit user action; no timers, repeated request, or direct cell move.
export function atlasTarget(s,px,py,side){
 if(!admitted(s)||![px,py,side].every(validNum)||side<=0||px<0||py<0||px>=side||py>=side)return null;
 if(s.terrain.hex){try{return mapPan(s,px,py,side,side)}catch(_){return null;}}
 const t=s.terrain,cell=[Math.floor(px*t.width/side)-t.radius,Math.floor(py*t.width/side)-t.radius];
 return validCell(s,cell)?{cell,pan:boundedMinimapPan(s.view,t,cell)}:null;
}
const CSS=`
.vc-battle .vc-atlas-launch{width:100%;min-height:44px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;border:1px solid #826c46;border-radius:3px;background:linear-gradient(180deg,#354139,#172423);color:#f4e3ab;font:700 10px/1.1 system-ui,sans-serif;cursor:pointer;padding:3px 1px;touch-action:manipulation;}
.vc-battle .vc-atlas-launch .vc-atlas-mini-key{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:2px 4px;font-size:8px;font-weight:500;color:#d8dbc0;}
.vc-battle .vc-atlas-launch:disabled,.vc-atlas-card button:disabled{opacity:.42;cursor:default;}
.vc-battle .vc-strategic-atlas{position:absolute;inset:0;z-index:90;pointer-events:auto;background:#07100fd9;display:grid;place-items:center;touch-action:none;padding:max(5px,env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) max(5px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left));box-sizing:border-box;}
.vc-battle .vc-strategic-atlas[hidden]{display:none;}
.vc-atlas-card{width:min(720px,100%);height:min(98%,430px);box-sizing:border-box;display:grid;grid-template-rows:auto minmax(0,1fr) auto;gap:6px;padding:8px;border:1px solid #b3975e;outline:1px solid #293b31;outline-offset:-4px;background:radial-gradient(ellipse at 25% 0%,#2d443b,#101d1b 78%);box-shadow:0 8px 44px #000b;color:#d9dec4;font:12px/1.25 system-ui,sans-serif;border-radius:5px;}
.vc-atlas-head{display:flex;align-items:center;justify-content:space-between;gap:6px;min-height:44px;}
.vc-atlas-head strong{font-size:18px;color:#f2db9d;letter-spacing:.08em;}
.vc-atlas-head small{display:block;font-size:10px;color:#b5bcab;}
.vc-atlas-card button{border:1px solid #866e48;border-radius:4px;background:linear-gradient(155deg,#32423a,#132420);min-height:44px;color:#e9ddb4;font:600 11px/1.2 system-ui,sans-serif;touch-action:manipulation;padding:4px 6px;}
.vc-atlas-close{min-width:52px;}
.vc-atlas-grid{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:8px;min-height:0;overflow:hidden;}
.vc-atlas-mapbox{position:relative;min-height:0;min-width:0;display:grid;place-items:center;background:#0b1614;border:1px solid #6c5a3c;}
.vc-atlas-map{height:100%;width:100%;max-height:100%;max-width:100%;object-fit:contain;display:block;touch-action:none;cursor:crosshair;image-rendering:auto;}
.vc-atlas-sidebar{min-width:0;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:5px;}
.vc-atlas-sub{display:flex;justify-content:space-between;align-items:center;gap:5px;font-size:10px;color:#bfcab6;white-space:normal;}
.vc-atlas-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;}
.vc-atlas-action{text-align:left;display:flex;flex-direction:column;justify-content:center;min-width:0;}
.vc-atlas-action strong{font:700 12px/1.2 system-ui,sans-serif;color:#f1dca1;}
.vc-atlas-action small{display:block;font-weight:500;font-size:10px;color:#c1cdb9;margin-top:2px;white-space:normal;}
.vc-atlas-foot{font-size:10px;color:#c5c0a2;min-height:13px;white-space:normal;}
@media(orientation:portrait){.vc-atlas-card{height:min(98%,680px)}.vc-atlas-grid{grid-template-columns:1fr;grid-template-rows:minmax(0,1fr) auto}.vc-atlas-mapbox{min-height:128px}.vc-atlas-sidebar{max-height:190px}.vc-atlas-actions{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-height:320px) and (orientation:landscape){.vc-atlas-card{padding:4px;gap:3px}.vc-atlas-head strong{font-size:15px}.vc-atlas-head small{display:none}.vc-atlas-foot{font-size:9px}}
`;
export function mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture}){
 const oldCaption=mapbox.querySelector('.vc-minimap-caption');const open=button('', 'vc-atlas-launch');open.setAttribute('aria-label','展開即時戰術圖');open.append(elem('span','','戰術圖 ▣'));
 const mini=elem('span','vc-atlas-mini-key');for(const r of RESOURCE_MARKERS){const t=elem('span','',(({circle:'●',triangle:'▲',diamond:'◆'})[r.shape])+r.label);t.style.color=r.color;mini.append(t);}open.append(mini);
 if(oldCaption)oldCaption.replaceWith(open);else mapbox.append(open);
 const style=elem('style');style.textContent=CSS;host.append(style);
 const overlay=elem('section','vc-strategic-atlas');overlay.hidden=true;overlay.setAttribute('role','dialog');overlay.setAttribute('aria-label','即時戰術導航');const card=elem('div','vc-atlas-card'),head=elem('header','vc-atlas-head'),title=elem('div');title.append(elem('strong','','即時戰術導航'),elem('small','','現時可見地形；選擇目標後返回戰場。'));const close=button('關閉','vc-atlas-close');head.append(title,close);
 const grid=elem('div','vc-atlas-grid'),mapwrap=elem('div','vc-atlas-mapbox'),large=elem('canvas','vc-atlas-map');large.width=large.height=256;large.setAttribute('role','img');large.setAttribute('aria-label','目前可見戰術地圖；金線為當前鏡頭；點擊可移動鏡頭');mapwrap.append(large);
 const side=elem('div','vc-atlas-sidebar'),stat=elem('div','vc-atlas-sub'),a1=elem('span'),a2=elem('span');stat.append(a1,a2);const actions=elem('div','vc-atlas-actions'),buttons=new Map();
 for(const [key,label] of [['home','主城'],['selected','已選部隊'],['food','糧食'],['wood','木材'],['iron','鐵礦'],['flag','戰略據點']]){const b=button('','vc-atlas-action'),n=elem('strong','',label),v=elem('small','','—');b.append(n,v);b.disabled=true;actions.append(b);buttons.set(key,{b,v,target:null});}
 const foot=elem('div','vc-atlas-foot','只顯示目前可見目標；遠距離每次只移動一段，未探索位置不會洩漏。');side.append(stat,actions);grid.append(mapwrap,side);card.append(head,grid,foot);overlay.append(card);host.append(overlay);
 let shown=null,session=null,lastKey='';
 const allowed=()=>shown&&available()&&admitted(shown)&&admitted(client.snapshot)&&client.snapshot.session===shown.session&&sameVisibleCamera();
 function dismiss(focus=false){overlay.hidden=true;session=null;lastKey='';resetGesture();if(focus)open.focus({preventScroll:true});}
 function paint(s){const q=atlasSummary(s);if(!q){dismiss();return;}
  const ctx=large.getContext('2d',{alpha:false});ctx.imageSmoothingEnabled=false;ctx.drawImage(map,0,0,256,256);
  const key=JSON.stringify([layout(q.home),layout(q.selected),q.selectedCount,q.owned,q.enemy,q.resources.map(r=>[r.count,r.left,layout(r.target)]),q.flagCount,layout(q.flag)]);if(key===lastKey)return;lastKey=key;
  a1.textContent='我方可見 '+q.owned+' · 已選 '+q.selectedCount;a2.textContent='敵軍可見 '+q.enemy;
  function row(k,target,text){const n=buttons.get(k);n.target=layout(target);n.b.disabled=!n.target;n.v.textContent=text;}
  row('home',q.home,q.home?'返回主城方向':'主城未在目前視野');row('selected',q.selected,q.selectedCount?q.selectedCount+' 個可見單位':'未有可見選取');row('flag',q.flag,q.flagCount?q.flagCount+' 處目前可見':'未有可見據點');
  for(const r of q.resources)row(r.key,r.target,r.count?r.count+' 處 · 餘量 '+r.left.toLocaleString('zh-HK'):'目前未見');
 }
 function dispatch(target,detail){if(!allowed()||!target||!validCell(shown,target.cell)||!validCell(client.snapshot,target.cell))return;
  // Recompute against current camera after exact same-visible-camera check;
  // no native command or selection bypass. Same current cell on both frames.
  const pan=shown.terrain.hex?target.pan:boundedMinimapPan(client.snapshot.view,client.snapshot.terrain,target.cell);
  if(!Array.isArray(pan)||pan.length!==2||!pan.every(validNum))return;
  dismiss();if(Math.hypot(...pan)<1)return;try{const rid=client.camera(pan,1);onGesture({type:'strategic-atlas-camera',request_id:rid,source:detail,cell:target.cell,pan});}catch(e){onHold(String(e));}
 }
 open.addEventListener('click',e=>{if(!e.isTrusted||!allowed())return;resetGesture();session=shown.session;overlay.hidden=false;lastKey='';paint(shown);close.focus({preventScroll:true});});
 close.addEventListener('click',e=>{if(e.isTrusted)dismiss(true);});
 overlay.addEventListener('keydown',e=>{if(e.isTrusted&&e.key==='Escape'){e.preventDefault();dismiss(true);}});
 overlay.addEventListener('click',e=>{if(e.isTrusted&&e.target===overlay)dismiss(true);});
 for(const [key,n] of buttons)n.b.addEventListener('click',e=>{if(!e.isTrusted||!allowed()||n.b.disabled||!n.target)return;const target=focusDestination(client.snapshot,key);if(!target||(key==='selected'?n.target.id!==target.id:!sameTarget(n.target,target))){foot.textContent='目標已變動，請按目前顯示再選。';return;}dispatch({cell:target.cell},key);});
 let finger=null;large.addEventListener('pointerdown',e=>{if(!e.isTrusted||!e.isPrimary||!allowed())return;finger={id:e.pointerId,x:e.clientX,y:e.clientY,session:shown.session};large.setPointerCapture(e.pointerId);});
 large.addEventListener('pointercancel',()=>{finger=null;});large.addEventListener('lostpointercapture',()=>{finger=null;});
 large.addEventListener('pointerup',e=>{const f=finger;finger=null;if(!e.isTrusted||!e.isPrimary||!f||f.id!==e.pointerId||!allowed()||f.session!==shown.session||Math.hypot(e.clientX-f.x,e.clientY-f.y)>9)return;
  // object-fit: contain preserves the native square map centered in canvas.
  const r=large.getBoundingClientRect(),side=Math.min(r.width,r.height);if(side<=0)return;const x=e.clientX-r.left-(r.width-side)/2,y=e.clientY-r.top-(r.height-side)/2;dispatch(atlasTarget(shown,x,y,side),'map');});
 return {sync(s){shown=s;open.disabled=!allowed();if(!overlay.hidden){if(session!==s.session||!admitted(s)||!available()){dismiss();return;}paint(s);}},hide(){dismiss();shown=null;open.disabled=true;},dispose(){dismiss();overlay.remove();style.remove();open.remove();}};
}
'''
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R4 atlas exact anchor '+a[:100])
 return s.replace(a,b,1)
def transform_console(s):
 s='import {mountStrategicAtlas} from "./compatibility-strategic-atlas-r4.mjs";\n'+s
 s=once(s,' function sync(s,r){\n',' const atlas=mountStrategicAtlas({host,mapbox,map,client,available,sameVisibleCamera,onGesture,onHold,resetGesture});\n function sync(s,r){\n')
 s=once(s,'if(!s?.active){host.hidden=true;resetGesture();return;}','if(!s?.active){atlas.hide();host.hidden=true;resetGesture();return;}')
 s=once(s,'buttons();drawMap(s);lifeButtonsNow(s);','buttons();drawMap(s);atlas.sync(s);lifeButtonsNow(s);')
 s=once(s,'hide(){cancelNativeTouch();placement?.clear();host.hidden=true;resetGesture();},dispose(){nativeTouch=null;','hide(){atlas.hide();cancelNativeTouch();placement?.clear();host.hidden=true;resetGesture();},dispose(){atlas.dispose();nativeTouch=null;')
 return s
def overlay(package):return {MODULE:JS.encode()}
