/** R82 physically continuous, broad ground colour and explored-memory
 * frontier grading. No new terrain geometry/category/occupancy, source
 * textures, sampler, material, camera or fog authority. */
import {cellIndex,physicalCenter} from './actual-topology.mjs';
import {composeCurrentLandscape as prior,landscapeSignature} from './parallel-landscape-r66.mjs';
export {landscapeSignature};
export const PROFILE='vc-r82-known-landscape-depth/1';
const clamp=x=>Math.max(0,Math.min(1,x)),ss=x=>{x=clamp(x);return x*x*(3-2*x);},mix=(a,b,t)=>a+(b-a)*t;
const ring=n=>{const a=[];for(let r=-n;r<=n;r++)for(let q=-n;q<=n;q++)if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=n)a.push([q,r]);return a;};
const LOCAL=ring(2),WOOD=ring(5);
const hash=(q,r,s)=>{let n=Math.imul(q,0x45d9f3b)^Math.imul(r,0x119de1f3)^Math.imul(s,0x27d4eb2d);n=Math.imul(n^(n>>>16),0x85ebca6b);return ((n^(n>>>13))>>>0)/4294967295;};
function noise(x,z,s){const i=Math.floor(x),j=Math.floor(z),u=ss(x-i),v=ss(z-j);return mix(mix(hash(i,j,s),hash(i+1,j,s),u),mix(hash(i,j+1,s),hash(i+1,j+1,s),u),v);}
const distance=(x,z,pts)=>{let d=Infinity;for(const [u,v] of pts)d=Math.min(d,(x-u)**2+(z-v)**2);return Math.sqrt(d);};
function nativeWood(a){
 const t=a.terrain,field=new Map(),ids=[];
 for(const row of a.rows.stocks??[]){
  const cells=a.masks.get('stock:'+row.id);
  if(row.kind!==1||row.left<=0||!cells?.length||!cells.every(([q,r])=>{const i=cellIndex(t,q,r);return i>=0&&t.current[i]&&t.explored[i]&&t.known[i]===1;}))continue;
  ids.push(row.id);
  for(const [q,r] of cells){
   const pt=physicalCenter(t,q,r);
   for(const [dq,dr] of WOOD){
    const i=cellIndex(t,q+dq,r+dr);
    if(i<0||!t.current[i]||!t.explored[i]||t.known[i]!==1)continue;
    let x=field.get(i);if(!x)field.set(i,x=[]);x.push(pt);
   }
  }
 }
 return {field,ids:ids.sort((a,b)=>a-b)};
}
export function composeCurrentLandscape(a,g,input){
 const base=prior(a,g,input),t=a.terrain,c=base.colors,n=g.position.length/3;
 const wood=nativeWood(a);
 let current=0,memory=0,forest=0,frontier=0,wide=0,maxDark=0;
 for(let f=0;f<n;f+=7){
  const q=g.vcCell[f*2],r=g.vcCell[f*2+1],i=cellIndex(t,q,r);
  if(i<0||!t.explored[i])throw Error('R82 known fan outside exact explored set');
  // No query of unseen terrain type; only source fog bytes and physical
  // positions for an adjacent boundary. Never reveal any unseen model.
  const now=!!t.current[i],unknown=[],invisible=[],visible=[];
  for(const [dq,dr] of LOCAL){
   const j=cellIndex(t,q+dq,r+dr),p=physicalCenter(t,q+dq,r+dr);
   if(j<0||!t.explored[j])unknown.push(p);
   if(j>=0&&t.current[j])visible.push(p);else invisible.push(p);
  }
  const trees=wood.field.get(i)??[];
  for(let k=0;k<7;k++){
   const v=f+k,h=v*3,x=g.position[h],z=g.position[h+2],road=base.roadPhotoWeights?.[v]??0;
   // A shallow transition INSIDE the known region only: retain complete
   // exact binary classifications; memory stays visibly darker.
   const knownEdge=ss((distance(x,z,unknown)-.25)/1.55);
   const currentEdge=now?ss((distance(x,z,invisible)-.25)/1.35):ss((distance(x,z,visible)-.25)/1.35);
   const fog=now?mix(.86,1,currentEdge):mix(.70,.93,1-currentEdge)*mix(.42,1,knownEdge);
   if(!now){memory++;if(knownEdge<.99||currentEdge<.99)frontier++;}
   else {current++;if(currentEdge<.99)frontier++;}
   maxDark=Math.max(maxDark,1-fog);
   let gain=[fog,fog,fog];
   if(now&&t.known[i]===1){
    // Correlated broad 6–18 metre glade patches, not independent tiny
    // pixels. This grade works on original decoded 2K ground textures.
    const u=.8*x-.6*z,w=.6*x+.8*z;
    const valley=ss((noise(u*.063+19,w*.063-6,82)*.73+noise(u*.142,w*.142,83)*.27-.23)/.57);
    const meadow=ss((valley-.52)/.48),shade=1-valley;
    const floor=trees.length?ss((3.4-distance(x,z,trees))/2.8)*(1-road):0;
    const tonal=[mix(.78,1.16,valley)*mix(1,.91,shade),mix(.88,1.13,valley),mix(.94,.79,meadow)];
    gain=gain.map((v,j)=>v*mix(tonal[j]*mix(1,[.65,.74,.65][j],floor),1,road));
    if(floor>.05)forest++;if(valley>.65||valley<.35)wide++;
   }
   for(let j=0;j<3;j++)c[h+j]*=gain[j];
  }
 }
 return {...base,receipt:{...base.receipt,actualR82LandscapeDepth:{profile:PROFILE,actualCurrentVertices:current,actualExploredOnlyVertices:memory,actualFrontierGradedVertices:frontier,actualBroadGroundGradeVertices:wide,actualNativeWoodFloorVertices:forest,actualCurrentWoodMaskIds:wood.ids,maxFogGradeDarkening:maxDark,knownGeometryOnly:true,unknownGeometryAdded:false,nativeFogBytesUnchanged:true,nativeTerrainTypesUnchanged:true,nativeCameraUnchanged:true,sourceTextureAndNormalIdentityPreserved:true,newTextureObjects:0,newDrawCalls:0,newTriangles:0,decorativeCollisionClaim:false,nativeMutation:false,actualVisualImprovementUnverified:true}}};
}
