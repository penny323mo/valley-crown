/** Native-current landscape composition; original decoded 2K photo/normal maps
 * remain bound. Only existing fan RGB modified; no geometry, sampler, collision,
 * new resource, road, fog or height. All contextual tint derives from exact
 * current native road and woodland masks, not decorative proxy placements. */
import {cellIndex,physicalCenter} from './actual-topology.mjs';
export const LANDSCAPE_PROFILE='r66-current-landscape-glades-verges-and-understory/1';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
const ring=n=>{let a=[];for(let r=-n;r<=n;r++)for(let q=-n;q<=n;q++)if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=n)a.push([q,r]);return a;};
const ROAD_RING=ring(2),WOOD_RING=ring(4);
function hash(x,z,s){let n=Math.imul(x,0x45d9f3b)^Math.imul(z,0x119de1f3)^Math.imul(s,0x27d4eb2d);n=Math.imul(n^(n>>>16),0x85ebca6b);return ((n^(n>>>13))>>>0)/4294967295;}
function noise(x,z,s){const i=Math.floor(x),j=Math.floor(z),u=smooth(x-i),v=smooth(z-j);return mix(mix(hash(i,j,s),hash(i+1,j,s),u),mix(hash(i,j+1,s),hash(i+1,j+1,s),u),v);}
function currentLand(t,q,r){const i=cellIndex(t,q,r);return i>=0&&t.current[i]&&t.explored[i]&&t.known[i]===1?i:-1;}
function exactWoodRows(a){
 const t=a.terrain,out=[];
 for(const stock of a.rows?.stocks??[]){
  if(stock.kind!==1||stock.left<=0)continue;
  const cells=a.masks.get('stock:'+stock.id);
  if(!cells?.length||!cells.every(c=>currentLand(t,...c)>=0))continue;
  out.push({id:stock.id,cells});
 }
 return out.sort((a,b)=>a.id-b.id);
}
/** Only current exact woodlot identity and mask positions are invalidation
 *  dependencies; amount, camera and actors never rebuild geometry. */
export function landscapeSignature(a){return JSON.stringify(exactWoodRows(a).map(r=>[r.id,r.cells]));}
function woodField(t,rows){
 const field=new Map();
 // Bounded 61 candidate hexes per occupied source cell. Source extents stay
 // exact; surrounding color is grass/litter tint only, not resource footprint.
 for(const {cells} of rows)for(const [sq,sr] of cells){
  const center=physicalCenter(t,sq,sr);
  for(const [dq,dr] of WOOD_RING){
   const i=currentLand(t,sq+dq,sr+dr);if(i<0)continue;
   if(!field.has(i))field.set(i,[]);
   field.get(i).push(center);
  }
 }
 return field;
}
function roadCenters(a,q,r){
 let out=[];
 for(const [dq,dr] of ROAD_RING){const i=currentLand(a.terrain,q+dq,r+dr);if(i>=0&&a.road.bytes[i]===1)out.push(physicalCenter(a.terrain,q+dq,r+dr));}
 return out;
}
function nearestDistance(x,z,centers){let best=Infinity;for(const [u,v] of centers)best=Math.min(best,(x-u)**2+(z-v)**2);return Math.sqrt(best);}
function pasture(x,z){
 // Curved glades and drier pasture islands at 3-12m scales: intentionally
 // readable at a tactical camera, not high-frequency green pixel noise.
 const u=.86*x-.51*z,v=.51*x+.86*z;
 const broad=noise(u*.092+8.3,v*.092-2.7,66);
 const edge=noise((u+.7)*.21,(v-1.6)*.21,73);
 const patch=smooth((broad*.74+edge*.26-.19)/.59);
 const tuft=smooth((noise(u*.62,v*.62,91)-.48)/.44);
 const dry=smooth((patch-.56)/.44),lush=smooth((.67-patch)/.67);
 const value=mix(.82,1.08,patch)*mix(.92,1.06,tuft);
 return [value*mix(1,1.19,dry)*mix(1,.85,lush),value*mix(1,.97,dry)*mix(1,1.08,lush),value*mix(1,.79,dry)*mix(1,.94,lush)];
}
export function composeCurrentLandscape(a,g,art){
 const t=a.terrain,c=art.colors,n=g.position.length/3;
 if(!a.active||a.proof?.currentOnlyEntities!==true||a.proof?.nativeMutation!==false||t.hex!==true||n!==t.knownCells*7||c.length!==n*3||g.vcCell.length!==n*2)throw Error('R66 exact current native landscape input required');
 const woods=exactWoodRows(a),field=woodField(t,woods);
 let vertices=0,wood=0,verge=0,road=0,read=0;
 for(let f=0;f<n;f+=7){
  const q=g.vcCell[f*2],r=g.vcCell[f*2+1],idx=currentLand(t,q,r);
  if(idx<0)continue; // explored-only fog, water, highland and unknown untouched
  const nearby=roadCenters(a,q,r),forest=field.get(idx)??[];
  read+=ROAD_RING.length;
  const isRoad=a.road.bytes[idx]===1;
  for(let j=0;j<7;j++){
   const i=f+j,k=i*3,x=g.position[k],z=g.position[k+2],p=pasture(x,z);
   const d=nearestDistance(x,z,nearby);
   // Gentle dry pressed grass close to the exact road; no dirt texture or
   // road classification outside current reserved road fans.
   const edge=smooth((1.48-d)/.92)*smooth((d-.28)/.48);
   const w=art.roadPhotoWeights?.[i]??0;
   // Do not create painted circular dirt halos; slight trampled ochre verge.
   const e=edge*(1-w),leaf=forest.length?smooth((2.25-nearestDistance(x,z,forest))/1.7)*(1-w):0;
   let gain=[p[0]*mix(1,1.11,e)*mix(1,.91,leaf),p[1]*mix(1,.88,e)*mix(1,.79,leaf),p[2]*mix(1,.79,e)*mix(1,.71,leaf)];
   // The R57 path photo appears near-white in the previous real image.
   // Reduce brightness only inside the native existing road feather. Use
   // restrained warm compact earth; road-source details stay photographic.
   gain=gain.map((v,k)=>mix(v,[.76,.70,.63][k],w));
   for(let k0=0;k0<3;k0++)c[k+k0]*=gain[k0];
   vertices++;if(leaf>.025)wood++;if(e>.025)verge++;if(isRoad&&w>0)road++;
  }
 }
 return {...art,receipt:{...art.receipt,actualR66Landscape:{profile:LANDSCAPE_PROFILE,actualCurrentLandVertices:vertices,actualWoodlandNativeMaskIds:woods.map(r=>r.id),actualUnderstoryTintVertices:wood,actualVergeTintVertices:verge,actualRoadPhotoGradeVertices:road,boundedLocalRoadLookups:read,sourceTextureAndNormalIdentityPreserved:true,addedVertices:0,addedTriangles:0,addedDrawCalls:0,addedSamplers:0,currentOnlyTint:true,nativeMutation:false,decorativeCollisionClaim:false,screenshotQualified:false}}};
}
