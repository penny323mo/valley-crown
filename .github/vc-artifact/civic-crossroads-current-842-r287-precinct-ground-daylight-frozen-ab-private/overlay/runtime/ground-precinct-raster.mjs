/** Private current-only settlement precinct material. Native paid footprint and
 * actual visible near-ground triangles are the sole spatial authority.
 * No mesh displacement, props, new path, or resource/physics writes. */
import {CONTACT,rasterGroundContact} from './ground-contact-raster.mjs';
const F=CONTACT.samplesPerCell,N=CONTACT.atlasSide/F,SIDE=CONTACT.atlasSide,R=1.16;
const smooth=(x)=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
const key=(x,z)=>x+','+z;
function dist(p,poly){let inside=false,best=Infinity;
 for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz,u=L?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/L)):0;best=Math.min(best,(a[0]+u*dx-p[0])**2+(a[1]+u*dz-p[1])**2);if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;}
 return inside?0:Math.sqrt(best);
}
function edgeDistance(p,edges){let best=Infinity;for(const e of edges){const [a,b]=e,dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz,u=L?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/L)):0;best=Math.min(best,(a[0]+u*dx-p[0])**2+(a[1]+u*dz-p[1])**2);}return Math.sqrt(best);}
export function rasterSettledPrecinct({origin,size,cell_m,authority,roots,resourceCells=[]}){
 const [ox,oz]=origin,[w,h]=size;if(![ox,oz,w,h].every(Number.isSafeInteger)||w<1||h<1||w>N||h>N||Math.abs(cell_m-.85)>1e-6||authority.length!==w*h*4||!Array.isArray(roots)||roots.length>24)throw Error('HOLD exact precinct inputs');
 if(authority.some(x=>x!==0&&x!==255))throw Error('HOLD exact precinct authority channels');
 const deny=new Set(resourceCells.map(c=>{if(!Array.isArray(c)||c.length!==2||!c.every(Number.isSafeInteger))throw Error('HOLD exact resource mask cells');return key(...c)}));
 const polygons=[],names=new Set(),occupied=new Set();let visits=0;const rgba=new Uint8Array(SIDE*SIDE*4),step=cell_m/F;
 const inCrop=(x,z)=>x>=ox&&z>=oz&&x<ox+w&&z<oz+h,ai=(x,z)=>((z-oz)*w+x-ox)*4;
 const sample=(x,z)=>[(ox-.5)*cell_m+(x+.5)*step,(oz-.5)*cell_m+(z+.5)*step];
 // Extra material only on current, unreserved/unpaid/ungated ground and
 // outside genuine currently-authorized stock masks. Original red contact unchanged.
 const allowed=(x,z)=>{const cx=ox+Math.floor(x/F),cz=oz+Math.floor(z/F),i=ai(cx,cz);return inCrop(cx,cz)&&authority[i]===255&&authority[i+1]===0&&authority[i+2]===0&&authority[i+3]===0&&!deny.has(key(cx,cz));};
 for(const root of roots){
  if(typeof root.id!=='string'||names.has(root.id)||!Array.isArray(root.cells)||!root.cells.length||!Array.isArray(root.polygons))throw Error('HOLD exact precinct source root');names.add(root.id);
  const m=new Set();for(const c of root.cells){if(!Array.isArray(c)||c.length!==2||!c.every(Number.isSafeInteger)||m.has(key(...c)))throw Error('HOLD exact paid root cell');const k=key(...c);m.add(k);occupied.add(k);if(inCrop(...c)&&authority[ai(...c)]!==255)throw Error('HOLD paid root missing current authority');}
  // Build exact perimeter from existing native occupied cells. No stamp
  // outside physical footprint, no new art authority or inferred yard.
  const edge=[];for(const [cx,cz]of root.cells){const x=cx*cell_m,z=cz*cell_m,d=.5*cell_m;for(const [dx,dz,a,b]of [[1,0,[x+d,z-d],[x+d,z+d]],[-1,0,[x-d,z-d],[x-d,z+d]],[0,1,[x-d,z+d],[x+d,z+d]],[0,-1,[x-d,z-d],[x+d,z-d]]])if(!m.has(key(cx+dx,cz+dz)))edge.push([a,b]);}
  for(const [cx,cz]of root.cells){if(!inCrop(cx,cz))continue;for(let v=0;v<F;v++)for(let u=0;u<F;u++){const x=(cx-ox)*F+u,z=(cz-oz)*F+v;if(!allowed(x,z))continue;const d=edgeDistance(sample(x,z),edge);const k=Math.round(255*smooth(d/.24));rgba[(z*SIDE+x)*4+2]=Math.max(rgba[(z*SIDE+x)*4+2],k);}}
  for(const poly of root.polygons){if(!Array.isArray(poly)||!poly.length||poly.some(p=>!Array.isArray(p)||p.length!==2||p.some(v=>!Number.isFinite(v))))throw Error('HOLD exact near-ground polygon');polygons.push(poly);if(polygons.length>CONTACT.maxNearTriangles)throw Error('HOLD bounded near-ground source polygons');const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]),px=v=>Math.floor((v/cell_m-ox+.5)*F),pz=v=>Math.floor((v/cell_m-oz+.5)*F),x0=Math.max(0,px(Math.min(...xs)-R)),x1=Math.min(w*F-1,px(Math.max(...xs)+R)),z0=Math.max(0,pz(Math.min(...zs)-R)),z1=Math.min(h*F-1,pz(Math.max(...zs)+R));
   for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){if(++visits>CONTACT.maxSamples)throw Error('HOLD bounded precinct raster cost');if(!allowed(x,z))continue;const d=dist(sample(x,z),poly);if(d>=R)continue;const k=Math.round(255*smooth(1-d/R));rgba[(z*SIDE+x)*4+1]=Math.max(rgba[(z*SIDE+x)*4+1],k);}
  }
 }
 const original=rasterGroundContact({origin,size,cell_m,authority,polygons});
 let broad=0,footprint=0,broadOutsideFootprint=0,noncurrent=0,nonAuthorized=0,redChanged=0;
 for(let z=0;z<SIDE;z++)for(let x=0;x<SIDE;x++){const i=(z*SIDE+x)*4;rgba[i]=original.pixels[i/4];if(rgba[i]!==original.pixels[i/4])redChanged++;if(rgba[i+1]||rgba[i+2]){if(x>=w*F||z>=h*F||!allowed(x,z)){nonAuthorized++;if(x>=w*F||z>=h*F||authority[ai(ox+Math.floor(x/F),oz+Math.floor(z/F))]!==255)noncurrent++;}const cell=key(ox+Math.floor(x/F),oz+Math.floor(z/F));if(rgba[i+1]){broad++;if(!occupied.has(cell))broadOutsideFootprint++;}if(rgba[i+2]){footprint++;if(!occupied.has(cell))nonAuthorized++;}}}
 if(noncurrent||nonAuthorized||redChanged)throw Error('HOLD precinct exact masks');
 return {pixels:rgba,changed:original.changed,noncurrent:original.noncurrent,visits:original.visits,precinct:{actualBroadContactSamples:broad,actualNativeFootprintSamples:footprint,actualNearGeometrySamplesOutsideFootprint:broadOutsideFootprint,actualBroaderContactMaxMetres:R,actualNativeFootprintCells:occupied.size,actualSourceTrianglesOnly:true,actualOriginalRedByteExact:true,actualNoncurrentChanged:noncurrent,actualUnauthorizedChanged:nonAuthorized,actualVisits:visits,actualNativeNoGeometryCollisionOrStockMutation:true,actualNewRoadOrYardAuthority:false}};
}
