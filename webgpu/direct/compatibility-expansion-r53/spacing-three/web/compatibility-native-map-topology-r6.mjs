import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
import {MAPS,actualTerrain,physicalCenter,cellIndex,cellPolygon,uniqueCell,minimapTransform,buildKnownGeometry} from "./actual-topology.mjs";
import {project} from "./console-contract.mjs";
const finite=Number.isFinite,integer=Number.isSafeInteger;
const fail=m=>{throw Error("HOLD native map topology: "+m);};
const fogPalette=[["#4d6a42","#376a83","#8f805f"],["#253325","#1d313c","#40392b"]];
const topologyCount=t=>Object.entries(MAPS).find(([,m])=>t?.radius===m.radius&&t.width===m.width&&t.hex===m.hex)?.[0];
const capabilityCache=new WeakMap();
export function mapCapability(s){
  if(s&&capabilityCache.has(s))return capabilityCache.get(s);
  const value=checkCapability(s);if(s&&typeof s==="object")capabilityCache.set(s,value);return value;
}
function checkCapability(s){
  const n=Number(topologyCount(s?.terrain));
  if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||!n||Math.abs(s.terrain.cell_m-.85)>1e-6)return {ready:false,reason:"exact native Timber geometry unavailable"};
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
  if(!t.hex){
    const side=2*t.radius-1,raw=canvas.ownerDocument.createElement("canvas");raw.width=raw.height=side;
    const gx=raw.getContext("2d",{alpha:false}),data=gx.createImageData(side,side);let explored=0,current=0;
    const rgb=[[77,106,66],[55,106,131],[143,128,95],[37,51,37],[29,49,60],[64,57,43]];
    for(let row=0;row<side;row++)for(let col=0;col<side;col++){
      const i=(row+1)*t.width+col+1,j=(row*side+col)*4,k=t.known[i],known=t.explored[i]&&[1,2,3].includes(k);
      const present=known&&!!t.current[i];if(known)explored++;if(present)current++;
      const color=known?rgb[k-1+(present?0:3)]:[14,22,24];
      data.data[j]=color[0];data.data[j+1]=color[1];data.data[j+2]=color[2];data.data[j+3]=255;
    }
    gx.putImageData(data,0,0);
    const extent=(t.radius-.5)*t.cell_m,lo=m.world(-extent,-extent),hi=m.world(extent,extent);
    ctx.imageSmoothingEnabled=false;ctx.drawImage(raw,lo[0],lo[1],hi[0]-lo[0],hi[1]-lo[1]);
    return {explored,current,domain:side*side,percentKnown:100*explored/(side*side),count:Number(topologyCount(t)),hex:false};
  }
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
  const pan=nativeCellPan(s,cell);return pan?{cell,pan}:null;
}
export function nativeCellPan(s,cell){
  const t=mapTopology(s);if(!mapCellCurrent(t,cell))return null;
  const v=s.view;if(!v||!Array.isArray(v.focus)||v.focus.length!==3||!v.focus.every(finite)||!Array.isArray(v.logical_rect)||v.logical_rect.length!==4||!v.logical_rect.every(finite)||v.logical_rect[2]<=0||v.logical_rect[3]<=0)return null;
  const [x,z]=physicalCenter(t,...cell);
  const destination=project(v,[x,0,z]),focus=project(v,[v.focus[0],0,v.focus[2]]);
  const pan=destination.map((p,i)=>p-focus[i]),[, ,w,h]=v.logical_rect;
  const scale=Math.min(1,.94*w/Math.max(1,Math.abs(pan[0])),.94*h/Math.max(1,Math.abs(pan[1])));
  const result=pan.map(x=>x*scale);return result.every(finite)?result:null;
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

// Shared marker identity and coordinate basis, incl. axial map domain.
export function nativeMinimapRows(s){
  const t=mapTopology(s),rows=[];
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags],["actor",s.actors]]) {
    if(!Array.isArray(list))continue;
    for(const a of list)if(mapCellCurrent(t,a.cell)&&!(kind==="keep"&&!a.alive)&&!(kind==="stock"&&a.left<=0))rows.push({kind,id:a.id,cell:a.cell,team:Number.isInteger(a.team)?a.team:null,own:kind==="actor"?a.seat===s.seat:kind==="keep"?a.id===s.seat:a.owner===s.seat});
  }
  return rows;
}
// Exact nearest currently visible native row in metric world coordinates.
export function nearestCurrentRow(s,rows){
  const t=mapTopology(s),f=s.view?.focus;if(!Array.isArray(f)||f.length!==3||!f.every(finite))return null;
  const d=a=>{const p=physicalCenter(t,...a.cell);return Math.hypot(p[0]-f[0],p[1]-f[2]);};
  return rows.filter(a=>mapCellCurrent(t,a.cell)).slice().sort((a,b)=>d(a)-d(b)||a.id-b.id)[0]??null;
}
