
import {actualTerrain,cellPolygon,physicalCenter,cellIndex} from './actual-topology.mjs';
import {exactMapCount,validateNativeGroundArt} from './compatibility-native-ground-r16.mjs';
import {buildKnownGeometry as square} from './compatibility-native-ground-buffers-r16.mjs';
const need=(x,m)=>{if(!x)throw Error("HOLD R20 native topology "+m)};
const exact=(a,b)=>a?.length===b?.length&&a.every((v,i)=>v===b[i]);
function groupIndex(t,q,r){const i=cellIndex(t,q,r),k=t.known[i];return i>=0&&t.explored[i]&&[1,2,3].includes(k)?k-1+(t.current[i]?0:3):-1;}
function visibleCells(t){
 const n=Array(6).fill(0);let k=0,v=0;
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
   const g=groupIndex(t,q,r);if(g<0)continue;n[g]++;k++;if(g<3)v++;
 }
 need(k===t.knownCells&&v===t.currentCells,"native known/current count");
 return n;
}
function drawGroups(counts,per){let start=0;const groups=[],write=new Uint32Array(6);for(let i=0;i<6;i++){write[i]=start;const count=counts[i]*per;if(count)groups.push({start,count,materialIndex:i});start+=count;}return {groups,write,total:start};}
function finishIndex(index,write,groups,base,g,hex){
 let i=write[g];if(hex){for(let j=0;j<6;j++){index[i++]=base;index[i++]=base+1+j;index[i++]=base+1+(j+1)%6;}}else{index[i++]=base;index[i++]=base+1;index[i++]=base+2;index[i++]=base;index[i++]=base+2;index[i++]=base+3;}
 write[g]=i;
}
function verify(n,write,groups){need(groups.every(g=>write[g.materialIndex]===g.start+g.count)&&groups.reduce((s,g)=>s+g.count,0)===n,"draw-group closure");}
// Exact R7 true axial fan (same native centers, winding, y/uv, vertex order).
// Allocate final typed buffers only; avoid converting large intermediate JS arrays.
export function buildR20KnownGeometry(t){
 if(!t.hex)return square(t);
 const counts=visibleCells(t),{groups,write,total}=drawGroups(counts,18),cells=t.knownCells;
 const position=new Float32Array(cells*21),normal=new Float32Array(cells*21),uv=new Float32Array(cells*14),vcCell=new Float32Array(cells*14),index=new Uint32Array(total);
 let v=0;
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  const g=groupIndex(t,q,r);if(g<0)continue;
  const [cx,cz]=physicalCenter(t,q,r),poly=cellPolygon(t,q,r),y=(g%3+1)===2?-.04:0,base=v;
  for(const [x,z] of [[cx,cz],...poly]){position[v*3]=x;position[v*3+1]=y;position[v*3+2]=z;normal[v*3+1]=1;uv[v*2]=x*.32;uv[v*2+1]=z*.32;vcCell[v*2]=q;vcCell[v*2+1]=r;v++;}
  finishIndex(index,write,groups,base,g,true);
 }
 need(v===cells*7,"axial vertex closure");verify(index.length,write,groups);
 return {position,normal,uv,vcCell,index,groups,knownCells:cells,currentCells:t.currentCells,triangles:cells*6,unknownGeometry:false,hex:true};
}
function authorized(s){
 const count=exactMapCount(s),t=actualTerrain(s,count),a=s.settlement_authority;
 need(a?.schema==='vc-r183-settlement-authority/1'&&a.eligible===true,"native settlement authority");
 if(count!==4)validateNativeGroundArt(s,count);
 return {count,t};
}
// A genuine native snapshot can request source preparation; that does not
// authorize a different host or game route. Presentation materials and full
// terrain/stock/building authority still need independent qualification.
export function sourceTopologyReceipt(s){
 const {count,t}=authorized(s);
 return {actualMapCount:count,coordinateSpace:t.hex?'axial_qr':'square_xz',knownCells:t.knownCells,currentCells:t.currentCells,actualRendererQualified:count===4,sourceOnly:count!==4,fullStackHeld:count!==4,typedExactFan:t.hex,public:false};
}
function proof(t,count,groups){const per=t.hex?18:6,cells=Array(6).fill(0);
 for(const g of groups){need(g.count%per===0,"whole material cell");cells[g.materialIndex]=g.count/per;}
 need(cells.reduce((a,b)=>a+b,0)===t.knownCells&&cells.slice(0,3).reduce((a,b)=>a+b,0)===t.currentCells,"group authority totals");
 return {knownCells:t.knownCells,triangles:t.knownCells*(t.hex?6:2),unknownRendered:false,flatLogicalGround:true,nativeMapGeometry:{actualMapCount:count,coordinateSpace:t.hex?'axial_qr':'square_xz',nativeCurrentCells:t.currentCells,nativeKnownCells:t.knownCells,nativeExactCellAttribute:true,actualRendererQualified:count===4,unknownGeometry:false,public:false},groupCells:cells};
}
// Reuse only immutable known topology/terrain-type bytes within the same
// native session, proven byte-equal. Current-only changes rebuild the exact
// material-group indices in place (no old group draw, no unknown geometry).
// Caller owns disposal of replaced geometry; this cache owns no mesh.
export function createR20GroundCache(T){
 let c=null,builds=0,regroups=0,reusedBytes=0,r42OptimizedRegroups=0,r42DomainAvoided=0;
 return {rebuild(s){
  const {count,t}=authorized(s),same=c&&c.session===s.session&&c.count===count&&exact(c.known,t.known)&&exact(c.explored,t.explored);
  let geometry,groups,bytes=0;
  if(same){
   geometry=c.geometry;const ia=geometry.index,vc=geometry.getAttribute('vcCell'),verts=t.hex?7:4;
   // Preserve the exact full actualTerrain() authority scan above, and the
   // exact equality of known/explored bytes. Only the *redundant* regroup
   // domain scan is removed for current-only 4P square changes. Geometry
   // vertices already enumerate every admitted cell, in original order.
   // Group IDs computed once and reused during index write, not guessed.
   let counts,classified=null;
   if(count===4&&!t.hex){
     need(vc.count===t.knownCells*verts,"reuse exact topology size");
     counts=new Uint32Array(6);classified=new Uint8Array(t.knownCells);let k=0,current=0;
     for(let v=0;v<vc.count;v+=verts){const q=vc.getX(v),r=vc.getY(v),g=groupIndex(t,q,r);need(g>=0,"reuse known cell still present");classified[k++]=g;counts[g]++;if(g<3)current++;}
     need(k===t.knownCells&&current===t.currentCells,"native known/current count");
     r42OptimizedRegroups++;r42DomainAvoided+=(2*t.radius-1)**2;
   }else counts=visibleCells(t);
   const draw=drawGroups(counts,t.hex?18:6);groups=draw.groups;
   need(ia.count===draw.total&&vc.count===t.knownCells*verts,"reuse exact topology size");
   for(let v=0,k=0;v<vc.count;v+=verts,k++){const g=classified?classified[k]:groupIndex(t,vc.getX(v),vc.getY(v));need(g>=0,"reuse known cell still present");finishIndex(ia.array,draw.write,groups,v,g,t.hex);}
   verify(ia.count,draw.write,groups);ia.needsUpdate=true;geometry.clearGroups();for(const g of groups)geometry.addGroup(g.start,g.count,g.materialIndex);
   bytes=['position','normal','uv','vcCell'].reduce((n,k)=>n+geometry.getAttribute(k).array.byteLength,0);
   regroups++;reusedBytes+=bytes;
  }else{
   const g=buildR20KnownGeometry(t);geometry=new T.BufferGeometry();for(const [name,buf,n] of [['position',g.position,3],['normal',g.normal,3],['uv',g.uv,2],['vcCell',g.vcCell,2]])geometry.setAttribute(name,new T.BufferAttribute(buf,n));
   geometry.setIndex(new T.BufferAttribute(g.index,1));groups=g.groups;for(const a of groups)geometry.addGroup(a.start,a.count,a.materialIndex);
   c={session:s.session,count,known:t.known.slice(),explored:t.explored.slice(),geometry};builds++;
  }
  return {geometry,...proof(t,count,groups),actualR20GroundTopology:{actualRendererRouteUnchanged:true,actualTypedSquare:true,actualTypedTrueAxialSourceOnly:count===6,actualCurrentOnlyIndexRegroup:!!same,actualGeometryBuilds:builds,actualIndexRegroups:regroups,actualStaticVertexBytesRetainedThisPass:bytes,actualR42KnownCellRegroup:{nativeSession:s.session,nativeSequence:s.sequence,nativeTick:s.tick??null,actualCumulativeOptimizedRegroups:r42OptimizedRegroups,actualCumulativeRedundantFullDomainProbesAvoided:r42DomainAvoided,enabled:!!same&&count===4&&!t.hex,actualRedundantFullDomainProbeAvoided:!!same&&count===4&&!t.hex?(2*t.radius-1)**2:0,actualExactKnownCellsClassifiedOnce:!!same&&count===4&&!t.hex?t.knownCells:0,fullNativeTerrainValidationRetained:true,noUnknownTerrainOrIndexOrderChange:true},actualCumulativeStaticVertexBytesRetained:reusedBytes,exactKnownAndExploredBytes:true,noUnknownTerrain:true,fullStackHeldFor2Or6:count!==4}};
 },clear(){c=null;}};
}
// Shore pass recomputes authoritative current data on every rebuild; retain
// the existing GPU attribute object if lengths match, instead of orphaning
// its buffer when only indices changed.
export function retainR20ShoreAttributes(geometry,old){
 for(const name of ['vcShoreDepth','vcBankDistance']){
  const before=old[name],after=geometry.getAttribute(name);
  if(before&&after&&before.array.length===after.array.length){before.array.set(after.array);before.needsUpdate=true;geometry.setAttribute(name,before);}
 }
}
