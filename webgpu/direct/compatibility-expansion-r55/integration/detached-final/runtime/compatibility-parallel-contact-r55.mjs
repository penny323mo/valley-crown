/** R55 software-only directional projected static geometry shade, retaining
 * the R47 exact contact and resource-ground pigments and native cell gating.
 * Actual current admitted source triangles projected to y=0; soft CPU mask,
 * cutout alpha approximation, no GPU shadow claims or new scene draws.
 * Art-only ambient/contact shade on the exact known axial ground vertices.
 * Derive soft proxies from only admitted, exact decoded current static model
 * bounds. Keep native occupancy, fog, pose and source geometry unchanged. No
 * shadow map, new geometry, textures, samplers or draw calls. This is an
 * approximate ground pigment, not a physical per-triangle cast shadow. */
import {projectStaticCast,sampleStaticCast,R55_CAST_PROFILE,r55CastLimits} from './parallel-projected-static-shadow-r55.mjs';
import {createSixContactGrade as createBaselineContact} from './compatibility-parallel-contact-r55-woodland.mjs';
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
const exact=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>Number.isFinite(x)&&x===b[i]);
const shadowKind=id=>id.startsWith('keep:')?'keeps':id.startsWith('site:')?'sites':id.startsWith('stock:')?'stocks':null;
function shadowAuthority(a,row,node,mask){
 const k=shadowKind(row.id);if(!a.active||a.proof?.profile!=='vc-r46-parallel-fronts-six/1'||a.proof?.currentOnlyEntities!==true||!k||!row.assetSha||!node||!mask?.length)return false;
 const raw=a.rows?.[k]?.find(x=>String(x.id)===row.id.slice(row.id.indexOf(':')+1));if(!raw||!exact(raw.world,row.actualWorld)||!exact(raw.world,node.position.toArray())||(k==='keeps'&&raw.alive!==true)||(k==='sites'&&(raw.done!==true||row.key!=='settlement:'+raw.kind))||(k==='stocks'&&(raw.left<=0||row.key!=='stock:'+raw.kind||row.stockFit?.ok!==true)))return false;
 if(k!=='stocks'&&raw.yaw!==row.actualYaw)return false;
 const {width:W,radius:R,current,known,explored}=a.terrain;
 return (row.fullStaticBounds||row.fullRigidPieceBounds||row.fullPaddedTriangleSupport)&&mask.every(([q,r])=>Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=R&&current[(r+R)*W+q+R]&&explored[(r+R)*W+q+R]&&[1,3].includes(known[(r+R)*W+q+R]));
}
export function createSixDirectionalContactGrade(T,{software=false}={}){
 // Never modify default/hardware behavior; require positive confirmed software
 // from the actual WebGL renderer readback before using this lane.
 if(software!==true)return createBaselineContact(T);
 let geom=null,base=null,cellMap=null,dirty=new Set(),last='',lastTerrain=null,sourceCache=new Map(),receipt=null;
 let calls=0,rebuilds=0,sourceScans=0,shadowScans=0;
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
  const eligible=[],next=new Map();let newCastBudget=30000,newCastScans=0,castScanDeferred=0;
  // Stable priority preserves settlement and woodland before smaller stock.
  const rows=rendered.slice().sort((x,y)=>{const rank=r=>r.id.startsWith('keep:')?0:r.id.startsWith('site:')?1:r.key==='stock:1'?2:3;return rank(x)-rank(y)||x.id.localeCompare(y.id);});
  for(const row of rows){
   if(!staticGrade(row.key)||!a.masks.has(row.id))continue;
   const node=live.get(row.id)?.node;if(!node)continue;
   // The qualified renderer has already required exact source support and
   // current mask; independently refuse absent/non-current mask cells here.
   const mask=a.masks.get(row.id);if(!mask.length||!mask.every(([q,r])=>current[(r+R)*W+q+R]))continue;
   const key=JSON.stringify([row.id,row.key,row.assetSha,row.actualWorld,node.rotation.y,row.actualR46SixOreOutcrop?.maskCells??null]);
   let record=sourceCache.get(row.id);
   if(!record||record.key!==key||record.node!==node){record={key,node,p:proxy(row,node,T),cast:null};sourceScans++;}
   const authorized=shadowAuthority(a,row,node,mask);
   if(!authorized||eligible.length>=64){record.cast=null;}
   else if(!record.cast){
    if(!Number.isSafeInteger(row.triangles)||row.triangles<=0||row.triangles>r55CastLimits.maxTriangles)record.cast={ok:false,reason:'source triangle cap'};
    else if(row.triangles<=newCastBudget&&newCastScans<8){record.cast=projectStaticCast(node,row);newCastBudget-=row.triangles;newCastScans++;shadowScans++;}
    else castScanDeferred++;
   }
   next.set(row.id,record);if(record.p)eligible.push(record);
  }
  sourceCache=next;
  eligible.sort((a,b)=>a.key.localeCompare(b.key));
  const signature=JSON.stringify([a.session,...eligible.map(x=>[x.key,x.cast?.ok??null,x.node.id])]);
  if(last===signature&&lastTerrain===a.terrain&&receipt)return {...receipt,cacheHit:true,applyCalls:calls,actualSourceBoundsScans:sourceScans,actualR55StaticDirectionalShade:{...receipt.actualR55StaticDirectionalShade,actualCastSourceScans:shadowScans,actualCastScansDeferred:castScanDeferred,actualNewCastScansThisApply:newCastScans}};
  last=signature;lastTerrain=a.terrain;rebuilds++;
  // Restore exactly the earlier base pigments, never compound shades.
  const had=dirty.size;
  for(const v of dirty){const i=v*3;color.array[i]=base[i];color.array[i+1]=base[i+1];color.array[i+2]=base[i+2];}
  dirty.clear();
  let evaluations=0,deepest=0;
  const attenuation=new Map(),projectedAttenuation=new Map(),root=Math.sqrt(3)*.5*M;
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
     if(first===undefined||!current[ci]||!a.terrain.explored[ci]||![1,3].includes(known[ci]))continue;
     for(let v=first;v<first+7;v++){
      const px=pos.getX(v),pz=pos.getZ(v);if(px<x||px>X||pz<z||pz>Z)continue;
      const t=contactValue(px,pz,p);evaluations++;if(t<.008)continue;
      // Overlapping sources max-combine; forests don't turn black.
      if(t>(attenuation.get(v)??0))attenuation.set(v,t);
     }
    }
   }
  }
  // Projected cast mask is evaluated only on existing native current land
  // fans inside each bounded caster support. No extra geometry or fog write.
  let castEvals=0,castDeepest=0;
  for(const {cast:p} of eligible){if(!p?.ok)continue;
   const [x,z,X,Z]=p.bounds,pad=M,loR=Math.max(-R,Math.floor((z-pad)/root)),hiR=Math.min(R,Math.ceil((Z+pad)/root));
   for(let r=loR;r<=hiR;r++){
    const loQ=Math.max(-R,Math.floor((x-pad)/M-r*.5)),hiQ=Math.min(R,Math.ceil((X+pad)/M-r*.5));
    for(let q=loQ;q<=hiQ;q++){
     if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))>R)continue;
     const ci=(r+R)*W+q+R,first=cellMap.get(ci);
     if(first===undefined||!current[ci]||!a.terrain.explored[ci]||![1,3].includes(known[ci]))continue;
     for(let v=first;v<first+7;v++){const px=pos.getX(v),pz=pos.getZ(v);if(px<x||px>X||pz<z||pz>Z||Math.abs(pos.getY(v))>1e-5)continue;
      const t=sampleStaticCast(px,pz,p);castEvals++;if(t<.012)continue;
      if(t>(projectedAttenuation.get(v)??0))projectedAttenuation.set(v,t);
      // Max-combine contact and directional shade; no additive blacks.
      if(t>(attenuation.get(v)??0))attenuation.set(v,t);
      castDeepest=Math.max(castDeepest,t);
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
  const castRows=eligible.filter(x=>x.cast?.ok).map(x=>{const {samples,...q}=x.cast;return q;});
  receipt.actualR55StaticDirectionalShade={profile:R55_CAST_PROFILE,softwareConfirmed:true,approximateProjectedGroundOnly:true,actualAdmittedCasterIds:castRows.map(x=>x.id),actualProjectedCasterSources:castRows,actualExplicitFallbackCasterReasons:eligible.filter(x=>x.cast&&!x.cast.ok).map(x=>({id:x.p.id,reason:x.cast.reason})),actualCastSourceScans:shadowScans,actualNewCastScansThisApply:newCastScans,actualCastScansDeferred:castScanDeferred,actualProjectedShadeVertices:projectedAttenuation.size,actualProjectedLocalEvaluations:castEvals,deepestProjectedLinearAttenuation:castDeepest,actualRasterCacheBytes:castRows.reduce((n,p)=>n+p.actualRasterBytes,0),boundedLimits:r55CastLimits,existingContactAndResourcePigmentsRetained:true,onlyNativeCurrentKnownExploredLand:true,actualSourceGeometryUntouched:true,textureCutoutApproximationNotPhysicalShadowMap:true,nativeMutation:false,addedTriangles:0,addedDrawCalls:0,addedSamplers:0,physicalPerformanceUnmeasured:true};
  return receipt;
 }
 return {apply,clear};
}
