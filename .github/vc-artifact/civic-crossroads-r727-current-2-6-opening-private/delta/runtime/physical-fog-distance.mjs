/** CPU exact physical inward fog distance on real known cell vertices.
 * The sole source inputs are authorized current/explored/known masks. */
import {actualTerrain,domain,cellIndex,cellPolygon,physicalCenter} from './actual-topology.mjs';
export const FOG_CAP=2.10;
const known=(t,q,r)=>{const i=cellIndex(t,q,r);return i>=0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
const current=(t,q,r)=>{const i=cellIndex(t,q,r);return i>=0&&known(t,q,r)&&t.current[i]>0;};
function segment(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],k=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz)));return Math.hypot(p[0]-a[0]-k*dx,p[1]-a[1]-k*dz);}
function polygonOutside(t,q,r){const T=domain(t,q,r)?t:{...t,radius:Math.max(t.radius,Math.abs(q)+1,Math.abs(r)+1,Math.abs(q+r)+1)};return cellPolygon(T,q,r);}
function polyDist(p,poly){let d=FOG_CAP;for(let i=0;i<poly.length;i++)d=Math.min(d,segment(p,poly[i],poly[(i+1)%poly.length]));return d;}
// Three axial rings suffice at cap2.10m: fourth ring nearest center >=2.94m,
// minus two maximum physical Voronoi radii (<.982m) is still >1.95m;
// include ring4 for the explicit 2.10m cap, retaining exact continuous shared edges.
export function vertexDistance(t,q,r,p,ring=4){
 if(!known(t,q,r))throw Error('HOLD fog geometry on unknown cell');
 let kd=FOG_CAP,cd=current(t,q,r)?FOG_CAP:0;
 for(let dr=-ring;dr<=ring;dr++)for(let dq=-ring;dq<=ring;dq++){
  if(dq===0&&dr===0||t.hex&&Math.abs(dq+dr)>ring)continue;
  const Q=q+dq,R=r+dr,k=known(t,Q,R),c=current(t,Q,R);if(k&&(c||cd===0))continue;
  const [x,z]=physicalCenter(t,Q,R),bound=t.cell_m*(t.hex?1/Math.sqrt(3):Math.SQRT2*.5);if(Math.hypot(p[0]-x,p[1]-z)-bound>=Math.max(k?0:kd,c?0:cd))continue;
  const d=polyDist(p,polygonOutside(t,Q,R));if(!k)kd=Math.min(kd,d);if(!c)cd=Math.min(cd,d);
 }
 return [kd,cd];
}
export function buildPhysicalFogDistance(s,count,data){
 const t=actualTerrain(s,count);if(count!==2&&count!==6)throw Error('HOLD explicit count-aware fog');
 const pos=data.position,cell=data.vcCell;if(pos.length/3!==cell.length/2)throw Error('HOLD exact vcCell geometry');const out=new Float32Array(pos.length/3*2),cache=new Map();let boundary=0;
 for(let i=0;i<pos.length/3;i++){
  const q=cell[i*2],r=cell[i*2+1];if(!known(t,q,r))throw Error('HOLD fog geometry contains unknown');
  const p=[pos[i*3],pos[i*3+2]],key=p.map(x=>Math.round(x*1e4)).join(',');let d=cache.get(key);
  // Known distance is globally continuous. Current-lost distance is zero on
  // explored-only geometry, and also exactly zero at a neighboring current edge.
  if(!d){d=vertexDistance(t,q,r,p);cache.set(key,d);}else if(!current(t,q,r)&&d[1]>.00005){throw Error('HOLD inconsistent shared current fog edge');}
  out.set(d,i*2);if(d[0]<.00005)boundary++;
 }
 return {distance:out,vertices:out.length/2,uniquePhysicalVertices:cache.size,boundaryVertices:boundary,knownCells:t.knownCells,currentCells:t.currentCells,unknownGeometry:false};
}
