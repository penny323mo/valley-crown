/** R44 resource-admitted terrain detail, not path/road/terrain reclassification.
 * Native current full stock masks and only exact admitted source assets anchor
 * woodland litter, forage soil and mineral weathering. Reuse ground vertices. */
import {exactWoodlandGroundSource} from './compatibility-parallel-woodland-r55.mjs';
import {exactOreGroundSource} from './compatibility-parallel-ore-outcrop-r47-art.mjs';
export const SIX_RESOURCE_GROUND_PROFILE='r44-native-stock-mask-biome-pigment';
const STOCKS=Object.freeze({
 'stock:0':Object.freeze({sha:'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',kind:0,gain:[.98,.77,.58]}),
 'stock:1':Object.freeze({sha:'67cca69dc00f907cf54f9866d60b4aec68b58fc5f0fc52837ba4e2ca71285ea0',kind:1,gain:[.82,.48,.41]}),
 'stock:2':Object.freeze({sha:'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',kind:2,gain:[1.07,.77,.71]})
});
const clamp=(v)=>Math.max(0,Math.min(1,v)),smooth=v=>v*v*(3-2*v);
const neighbors=[[0,0],[1,0],[-1,0],[0,1],[0,-1],[1,-1],[-1,1]];
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>Number.isFinite(x)&&Math.abs(x-b[i])<1e-5);
export function sixResourcePigments(a,g,rendered,cellMap){
 const {radius:R,width:W,cell_m:M,current,known,explored}=a.terrain;
 const ids=new Map(a.rows.stocks.map(s=>['stock:'+s.id,s])),occupied=new Set();
 for(const [id,mask] of a.masks)for(const [q,r] of mask)occupied.add((r+R)*W+q+R);
 const pos=g.getAttribute('position'),ci=(q,r)=>(r+R)*W+q+R;
 const valid=(q,r)=>Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=R;
 const root=Math.sqrt(3)*.5*M,grades=new Map(),admitted=[],oreAdmitted=[],woodlandAdmitted=[],byType={'stock:0':0,'stock:1':0,'stock:2':0};
 let evaluated=0;
 const rows=rendered.filter(row=>STOCKS[row.key]).sort((x,y)=>x.id.localeCompare(y.id));
 for(const row of rows){
  const pin=STOCKS[row.key],native=ids.get(row.id),mask=a.masks.get(row.id);
  const oreSource=exactOreGroundSource(row,native,mask,a.session),woodSource=exactWoodlandGroundSource(row,native,mask,a.session);
  // Render admission alone is insufficient: the row must still be exact
  // current authority with support and the pinned source, not a proxy.
  if(!native||native.kind!==pin.kind||!(native.left>0)||(row.assetSha!==pin.sha&&!oreSource&&!woodSource)||
   !eq(native.world,row.actualWorld)||!row.stockFit?.ok||
   !(row.fullStaticBounds||row.fullRigidPieceBounds||row.fullPaddedTriangleSupport)||
   !mask?.length||!mask.every(([q,r])=>valid(q,r)&&current[ci(q,r)]&&explored[ci(q,r)]))continue;
  const own=new Set(mask.map(([q,r])=>ci(q,r))),touched=new Set();
  admitted.push(row.id);if(oreSource)oreAdmitted.push(row.id);if(woodSource)woodlandAdmitted.push(row.id);
  for(const [q,r] of mask){
   // A bounded one-cell feather, only on current known meadow. Never paint
   // other exact model occupancy or remembered/unknown cells.
   const cx=M*(q+r*.5),cz=root*r;
   for(const [dq,dr] of neighbors){
    const Q=q+dq,Z=r+dr,k=ci(Q,Z),first=cellMap.get(k);
    if(!valid(Q,Z)||first===undefined||!current[k]||!explored[k]||known[k]!==1||(!own.has(k)&&occupied.has(k)))continue;
    for(let v=first;v<first+7;v++){
     const x=pos.getX(v),z=pos.getZ(v),dist=Math.hypot(x-cx,z-cz)/M;
     // Native axial spacing is M: the smooth kernel reaches no farther
     // than a neighbor and gives exact same continuous pigment at shared
     // eligible vertices (except intentional exclusion of occupied cells).
     const fall=1-smooth(clamp((dist-.58)/.65)),strength=Math.min(.91,.91*fall);
     evaluated++;
     if(strength<.025)continue;
     const previous=grades.get(v);
     if(!previous||strength>previous.strength){
      grades.set(v,{strength,key:row.key,gain:pin.gain,sourceId:row.id});
     }
     touched.add(v);
    }
   }
  }
  byType[row.key]+=touched.size;
 }
 const actualUniqueByType={'stock:0':0,'stock:1':0,'stock:2':0};
 for(const t of grades.values())actualUniqueByType[t.key]++;
 return {grades,receipt:{profile:SIX_RESOURCE_GROUND_PROFILE,actualAdmittedStockIds:admitted,actualR46OreOutcropAdmittedIds:oreAdmitted,actualR55WoodlandAdmittedIds:woodlandAdmitted,actualDressedVertices:grades.size,actualUniqueVerticesByStockType:actualUniqueByType,actualCandidateVerticesByType:byType,actualLocalEvaluations:evaluated,onlyCurrentKnownMeadow:true,onlyNativeCurrentStockMaskAndOneCellFeather:true,otherNativeOccupancyExcluded:true,terrainTypeUnchanged:true,sourceGeometryUnchanged:true,addedTriangles:0,addedDrawCalls:0,addedSamplers:0}};
}
