"""R3 true native 2/4/6 topology presentation foundation.
Adds physical minimap raster, camera polygon/pan projection and mesh adapter.
Never enables an unqualified title, changes native input/model, or infers hidden cells.
"""
from pathlib import Path

MODULE_PATH='runtime/compatibility-native-map-topology.mjs'
MODULE=r'''import {MAPS,actualTerrain,physicalCenter,cellIndex,cellPolygon,uniqueCell,minimapTransform,buildKnownGeometry} from "./actual-topology.mjs";
import {project} from "./console-contract.mjs";
const finite=Number.isFinite,integer=Number.isSafeInteger;
const fail=m=>{throw Error("HOLD native map topology: "+m);};
const fogPalette=[["#4d6a42","#376a83","#8f805f"],["#253325","#1d313c","#40392b"]];
const topologyCount=t=>Object.entries(MAPS).find(([,m])=>t?.radius===m.radius&&t.width===m.width&&t.hex===m.hex)?.[0];
export function mapCapability(s){
  const n=Number(topologyCount(s?.terrain));
  if(!s?.active||s.lineage!==3||s.seat!==0||!n||Math.abs(s.terrain.cell_m-.85)>1e-6)return {ready:false,reason:"exact native Timber geometry unavailable"};
  // Current 4P route already enforces this wire. 2P/6P must additionally
  // carry the explicit R190/count provenance; never trust dimensions alone.
  if(n!==4)try{actualTerrain(s,n);}catch(e){return {ready:false,count:n,reason:String(e)};}
  const a=s.settlement_authority;
  if(a?.schema!=="vc-r183-settlement-authority/1"||a.eligible!==true)return {ready:false,count:n,reason:"native current settlement authority unavailable"};
  return {ready:true,count:n,hex:s.terrain.hex,renderQualified:n===4,sourceOnly:n!==4};
}
export function mapTopology(s){
  const cap=mapCapability(s);if(!cap.ready)fail(cap.reason);
  const t=s.terrain,n=t.width*t.width;
  if(![t.current,t.explored,t.known].every(a=>a?.length===n))fail("exact decoded terrain arrays unavailable");
  return t;
}
export function mapCellCurrent(t,c){const i=Array.isArray(c)&&c.length===2?cellIndex(t,...c):-1;return i>=0&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
export function mapTransform(s,width,height){
  const t=mapTopology(s),m=minimapTransform(t,width,height);
  return {terrain:t,cell:c=>m.worldToPixel(...physicalCenter(t,...c)),world:m.worldToPixel,pick:m.pixelToCell,bounds:m.bounds};
}
export function paintNativeMapTerrain(s,canvas){
  const t=mapTopology(s),width=canvas.width,height=canvas.height,m=mapTransform(s,width,height),ctx=canvas.getContext("2d");
  ctx.fillStyle="#0e1618";ctx.fillRect(0,0,width,height);
  const paths=Array.from({length:6},()=>new Path2D());let explored=0,current=0,domain=0;
  // Genuine square/axial native polygons; no rectangle raster pretending to
  // be six-player geometry. All unexplored/illegal cells remain solid ink.
  for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
    const i=cellIndex(t,q,r);if(i<0)continue;domain++;
    const k=t.known[i];if(!t.explored[i]||![1,2,3].includes(k))continue;
    explored++;const present=!!t.current[i];if(present)current++;
    const path=paths[k-1+(present?0:3)],poly=cellPolygon(t,q,r).map(([x,z])=>m.world(x,z));
    path.moveTo(...poly[0]);for(const p of poly.slice(1))path.lineTo(...p);path.closePath();
  }
  for(let i=0;i<6;i++){ctx.fillStyle=fogPalette[i>=3?1:0][i%3];ctx.fill(paths[i]);}
  return {explored,current,domain,percentKnown:100*explored/domain,count:Number(topologyCount(t)),hex:t.hex};
}
export function mapPan(s,px,py,width,height){
  if(![px,py,width,height].every(finite)||width<=0||height<=0||px<0||py<0||px>=width||py>=height)return null;
  const m=mapTransform(s,width,height),t=m.terrain,cell=m.pick(px,py);
  // Preserve native visibility restriction: cannot expose unseen terrain.
  if(!cell||!mapCellCurrent(t,cell))return null;
  const [x,z]=physicalCenter(t,...cell),v=s.view;
  const destination=project(v,[x,0,z]),focus=project(v,[v.focus[0],0,v.focus[2]]);
  const pan=destination.map((p,i)=>p-focus[i]),[, ,w,h]=v.logical_rect;
  const scale=Math.min(1,.94*w/Math.max(1,Math.abs(pan[0])),.94*h/Math.max(1,Math.abs(pan[1])));
  return {cell,pan:pan.map(x=>x*scale)};
}
export function nativeKnownGeometry(s,count){
  // Future 2/6 renderer hook. Explicit authoritative encoded native arrays,
  // no synthetic snapshot, preserve unknown terrain and true physical basis.
  const cap=mapCapability(s);if(!cap.ready||count!==cap.count)fail("native topology not admitted");
  const t=actualTerrain(s,count),out=buildKnownGeometry(t);
  return {...out,actualMapCount:count,actualNativeMapBasis:true,actualRendererQualified:cap.renderQualified};
}
export function physicalBoundsCurrent(s,min,max,footprint){
  const t=mapTopology(s);
  if(!Array.isArray(min)||!Array.isArray(max)||min.length!==2||max.length!==2||![...min,...max].every(finite)||min.some((v,i)=>v>max[i])||max.some((v,i)=>v-min[i]>64))return false;
  if(Array.isArray(footprint)&&footprint.length&&!footprint.every(c=>mapCellCurrent(t,c)))return false;
  // Conservative world-AABB-vs-real-cell SAT bound around a static draw.
  // Outside-domain vertices fail closed, never disclose through map edge.
  const corners=[[min[0],min[1]],[max[0],min[1]],[max[0],max[1]],[min[0],max[1]]];
  if(corners.some(([x,z])=>!uniqueCell(t,x,z)))return false;
  const m=t.cell_m,rr=t.hex?Math.sqrt(3)/2:1;
  const rz0=Math.floor(min[1]/(m*rr))-2,rz1=Math.ceil(max[1]/(m*rr))+2;
  const overlap=poly=>{
    const project=(p,axis)=>p[0]*axis[0]+p[1]*axis[1];
    const axes=[[1,0],[0,1],...poly.map((p,i)=>{const q=poly[(i+1)%poly.length];return [q[1]-p[1],p[0]-q[0]];})];
    return axes.every(axis=>{const A=poly.map(p=>project(p,axis)),B=corners.map(p=>project(p,axis));return Math.max(...A)>=Math.min(...B)-1e-8&&Math.max(...B)>=Math.min(...A)-1e-8;});
  };
  for(let r=rz0;r<=rz1;r++){
    const a=Math.floor(min[0]/m-(t.hex?r/2:0))-2,b=Math.ceil(max[0]/m-(t.hex?r/2:0))+2;
    for(let q=a;q<=b;q++){
      if(cellIndex(t,q,r)<0)continue;
      if(overlap(cellPolygon(t,q,r))&&!mapCellCurrent(t,[q,r]))return false;
    }
  }return true;
}
'''

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('map anchor mismatch: '+a[:100])
    return s.replace(a,b,1)

def transform_console(s):
    # All active 4P maps keep existing square-raster path; actual 2/6 packet
    # can now use correct projection when future integrated route is qualified.
    s='import {mapCapability,mapTransform,mapPan,paintNativeMapTerrain} from "./compatibility-native-map-topology.mjs";\n'+s
    s=once(s,'const fogKey=[s.session,t.known_terrain_b64,t.explored_b64,t.current_b64].join("|");',
      'const cap=mapCapability(s),usePhysical=cap.ready&&cap.count!==4;if((t.hex||t.radius!==128||t.width!==257)&&!cap.ready){c.fillStyle="#0e1618";c.fillRect(0,0,size,size);mapCoverage.textContent="未核實原生地圖座標，暫停地圖顯示";return;}\n  const fogKey=[s.session,cap.count,t.known_terrain_b64,t.explored_b64,t.current_b64].join("|");')
    s=once(s,'const mm=make("canvas");mm.width=mm.height=t.width;const x=mm.getContext("2d"),data=x.createImageData(t.width,t.width);let exploredCount=0,currentCount=0;',
      '''const mm=make("canvas");mm.width=mm.height=usePhysical?size:t.width;
   if(usePhysical){const q=paintNativeMapTerrain(s,mm);mapCoverage.textContent="已探索 "+q.explored.toLocaleString("zh-HK")+" 格 · "+q.percentKnown.toFixed(1)+"% · 目前可見 "+q.current.toLocaleString("zh-HK")+" 格";drawMap.terrain=mm;paintKey=fogKey;}
   else {const x=mm.getContext("2d"),data=x.createImageData(t.width,t.width);let exploredCount=0,currentCount=0;''')
    s=once(s,'mapCoverage.textContent="已探索 "+exploredCount.toLocaleString("zh-HK")+" 格 · 目前可見 "+currentCount.toLocaleString("zh-HK")+" 格";',
      'mapCoverage.textContent="已探索 "+exploredCount.toLocaleString("zh-HK")+" 格 · "+(100*exploredCount/((2*t.radius-1)**2)).toFixed(1)+"% · 目前可見 "+currentCount.toLocaleString("zh-HK")+" 格";')
    s=once(s,'x.putImageData(data,0,0);drawMap.terrain=mm;paintKey=fogKey;',
      'x.putImageData(data,0,0);drawMap.terrain=mm;paintKey=fogKey;}')
    s=once(s,'const coord=([x,z])=>[(x+r+.5)*size/t.width,(z+r+.5)*size/t.width];',
      'const mf=usePhysical?mapTransform(s,size,size):null;const coord=([x,z])=>mf?mf.cell([x,z]):[(x+r+.5)*size/t.width,(z+r+.5)*size/t.width];')
    s=once(s,'const xy=coord([p[0]/t.cell_m,p[2]/t.cell_m]);',
      'const xy=mf?mf.world(p[0],p[2]):coord([p[0]/t.cell_m,p[2]/t.cell_m]);')
    s=once(s,'if(x<0||x>=1||z<0||z>=1)return;const cell=',
      'if(x<0||x>=1||z<0||z>=1)return;const cap=mapCapability(snapshot);if(cap.ready&&cap.count!==4){if(!client.snapshot?.input_allowed||client.snapshot.session!==snapshot.session||!sameVisibleCamera())return;const p=mapPan(snapshot,x*map.width,z*map.height,map.width,map.height);if(!p)return;const rid=client.camera(p.pan,1);onGesture({type:"minimap-pan-bounded",request_id:rid,pan:p.pan});return;}if(t.hex)return;const cell=')
    return s

def overlay(package=None):
    return {MODULE_PATH:MODULE.encode()}
