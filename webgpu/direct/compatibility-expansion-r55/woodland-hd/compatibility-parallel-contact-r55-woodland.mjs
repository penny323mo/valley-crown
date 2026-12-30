/** Art-only ambient/contact shade on the exact known axial ground vertices.
 * Derive soft proxies from only admitted, exact decoded current static model
 * bounds. Keep native occupancy, fog, pose and source geometry unchanged. No
 * shadow map, new geometry, textures, samplers or draw calls. This is an
 * approximate ground pigment, not a physical per-triangle cast shadow. */
import {sixResourcePigments} from './compatibility-parallel-resource-pigment-r55.mjs';
export const SIX_CONTACT_PROFILE='r42-native-current-static-contact-pigment';
const clamp=(v,lo=0,hi=1)=>Math.max(lo,Math.min(hi,v));
const smooth=x=>x*x*(3-2*x);
const finite=Number.isFinite;
const staticGrade=k=>k.startsWith('settlement:')?[.32,.24]:k==='stock:1'?[.25,.19]:k.startsWith('stock:')?[.20,.12]:null;
const validBounds=b=>!b.isEmpty()&&[b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z].every(finite)&&b.max.x>b.min.x&&b.max.z>b.min.z&&b.max.y>b.min.y;
function proxy(row,node,T){
 const grade=staticGrade(row.key);if(!grade)return null;
 const b=new T.Box3().setFromObject(node,true);if(!validBounds(b))return null;
 const x=(b.min.x+b.max.x)*.5,z=(b.min.z+b.max.z)*.5,h=b.max.y-b.min.y;
 const rx=Math.max(.34,(b.max.x-b.min.x)*.5),rz=Math.max(.34,(b.max.z-b.min.z)*.5);
 // Same fixed scene sun offset [-30,44,22]; shade extends away from sun.
 // Capped excursion avoids a long caster beyond the native current view.
 const distance=clamp(h*.39,.12,1.85),sunLen=Math.hypot(30,22),dx=distance*30/sunLen,dz=-distance*22/sunLen;
 const contactX=rx+.48,contactZ=rz+.48,castX=rx+.55+distance*.36,castZ=rz+.55+distance*.30;
 return {id:row.id,x,z,dx,dz,contactX,contactZ,castX,castZ,grade,bounds:[Math.min(x-contactX,x+dx-castX),Math.min(z-contactZ,z+dz-castZ),Math.max(x+contactX,x+dx+castX),Math.max(z+contactZ,z+dz+castZ)]};
}
function radial(x,z,cx,cz,rx,rz){return smooth(clamp(1-Math.hypot((x-cx)/rx,(z-cz)/rz)));}
export function contactValue(x,z,p){
 return Math.max(p.grade[0]*radial(x,z,p.x,p.z,p.contactX,p.contactZ),p.grade[1]*radial(x,z,p.x+p.dx,p.z+p.dz,p.castX,p.castZ));
}
export function createSixContactGrade(T){
 let geom=null,base=null,cellMap=null,dirty=new Set(),last='',lastTerrain=null,sourceCache=new Map(),receipt=null;
 let calls=0,rebuilds=0,sourceScans=0;
 function clear(){geom=null;base=null;cellMap=null;dirty.clear();last='';lastTerrain=null;sourceCache.clear();receipt=null;}
 function apply(a,g,rendered,live){
  calls++;
  const color=g.getAttribute('color'),pos=g.getAttribute('position'),cells=g.getAttribute('vcCell');
  if(!color||!pos||!cells||!a?.terrain?.hex||color.count!==pos.count||cells.count!==pos.count||color.count!==a.terrain.knownCells*7)throw Error('exact axial contact inputs');
  const {radius:R,width:W,cell_m:M,current,known}=a.terrain;
  if(geom!==g){
   geom=g;base=color.array.slice();cellMap=new Map();dirty.clear();last='';
   for(let i=0;i<cells.count;i+=7){
    const q=cells.getX(i),r=cells.getY(i);cellMap.set((r+R)*W+q+R,i);
   }
  }
  const eligible=[],next=new Map();
  for(const row of rendered){
   if(!staticGrade(row.key)||!a.masks.has(row.id))continue;
   const node=live.get(row.id)?.node;if(!node)continue;
   // The qualified renderer has already required exact source support and
   // current mask; independently refuse absent/non-current mask cells here.
   const mask=a.masks.get(row.id);if(!mask.length||!mask.every(([q,r])=>current[(r+R)*W+q+R]))continue;
   const key=JSON.stringify([row.id,row.key,row.assetSha,row.actualWorld,node.rotation.y,row.actualR46SixOreOutcrop?.maskCells??null]);
   let record=sourceCache.get(row.id);
   if(!record||record.key!==key){record={key,p:proxy(row,node,T)};sourceScans++;}
   next.set(row.id,record);if(record.p)eligible.push(record);
  }
  sourceCache=next;
  eligible.sort((a,b)=>a.key.localeCompare(b.key));
  const signature=JSON.stringify([a.session,...eligible.map(x=>x.key)]);
  if(last===signature&&lastTerrain===a.terrain&&receipt)return {...receipt,cacheHit:true,applyCalls:calls,actualSourceBoundsScans:sourceScans};
  last=signature;lastTerrain=a.terrain;rebuilds++;
  // Restore exactly the earlier base pigments, never compound shades.
  const had=dirty.size;
  for(const v of dirty){const i=v*3;color.array[i]=base[i];color.array[i+1]=base[i+1];color.array[i+2]=base[i+2];}
  dirty.clear();
  let evaluations=0,deepest=0;
  const attenuation=new Map(),root=Math.sqrt(3)*.5*M;
  for(const {p} of eligible){
   const [x,z,X,Z]=p.bounds;
   // Query only local axial rows intersecting the source shade plus the
   // maximum native hex circumradius. No per-source whole-map scan.
   const pad=M,loR=Math.max(-R,Math.floor((z-pad)/root)),hiR=Math.min(R,Math.ceil((Z+pad)/root));
   for(let r=loR;r<=hiR;r++){
    const loQ=Math.max(-R,Math.floor((x-pad)/M-r*.5)),hiQ=Math.min(R,Math.ceil((X+pad)/M-r*.5));
    for(let q=loQ;q<=hiQ;q++){
     const ci=(r+R)*W+q+R,first=cellMap.get(ci);
     // Never paint unknown/explored-only ground or water.
     if(first===undefined||!current[ci]||![1,3].includes(known[ci]))continue;
     for(let v=first;v<first+7;v++){
      const px=pos.getX(v),pz=pos.getZ(v);if(px<x||px>X||pz<z||pz>Z)continue;
      const t=contactValue(px,pz,p);evaluations++;if(t<.008)continue;
      // Overlapping sources max-combine; forests don't turn black.
      if(t>(attenuation.get(v)??0))attenuation.set(v,t);
     }
    }
   }
  }
  const resource=sixResourcePigments(a,g,rendered,cellMap);
  // One bounded buffer update for both contact and landscape grade.
  for(const [v,grade] of resource.grades){
   const i=v*3;for(let k=0;k<3;k++)color.array[i+k]=base[i+k]*(1+(grade.gain[k]-1)*grade.strength);dirty.add(v);
  }
  for(const [v,t] of attenuation){const i=v*3;deepest=Math.max(deepest,t);color.array[i]*=(1-t);color.array[i+1]*=(1-t*.94);color.array[i+2]*=(1-t*.84);dirty.add(v);}
  if(had||dirty.size)color.needsUpdate=true;
  receipt={profile:SIX_CONTACT_PROFILE,admittedCasterIds:eligible.map(x=>x.p.id),actualShadedVertices:attenuation.size,actualResourceGround:resource.receipt,actualLocalEvaluationCount:evaluations,deepestLinearPigmentAttenuation:deepest,cacheHit:false,applyCalls:calls,actualTintRebuilds:rebuilds,actualSourceBoundsScans:sourceScans,onlyCurrentLand:true,actualSourceGeometryUntouched:true,approximateContactPigment:true,addedTriangles:0,addedDrawCalls:0,addedSamplers:0};
  return receipt;
 }
 return {apply,clear};
}
