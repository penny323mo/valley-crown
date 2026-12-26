/** Strict physical support for actual visual geometry. No collider, no gameplay
 * permission, no new footprint. A boundary not uniquely owned is fail-closed.
 */
import {cellPolygon,domain,uniqueCell,fractionalCell,physicalCenter,cellIndex} from './actual-topology.mjs';
const key=([q,r])=>q+','+r,eps=1e-8;
export function authorizedMask(t,cells){
 if(!Array.isArray(cells)||!cells.length)throw Error('actual current footprint missing');
 const seen=new Set();for(const c of cells){const i=cellIndex(t,...c);if(i<0||!t.current[i]||!t.explored[i]||![1,2,3].includes(t.known[i])||seen.has(key(c)))throw Error('actual incomplete/non-current footprint');seen.add(key(c));}return seen;
}
function overlap(a,b,inclusive=false){
 const axes=[];for(const poly of [a,b])for(let j=0;j<poly.length;j++){const u=poly[j],v=poly[(j+1)%poly.length],dx=v[0]-u[0],dz=v[1]-u[1],l=Math.hypot(dx,dz);if(l>1e-12)axes.push([-dz/l,dx/l]);}
 if(!axes.length)return false;
 for(const [x,z] of axes){const A=a.map(p=>p[0]*x+p[1]*z),B=b.map(p=>p[0]*x+p[1]*z);if(inclusive?Math.max(...A)<Math.min(...B)-eps||Math.max(...B)<Math.min(...A)-eps:Math.max(...A)<Math.min(...B)+eps||Math.max(...B)<Math.min(...A)+eps)return false;}
 return true;
}
function candidateCells(t,vertices){
 const f=vertices.map(([x,z])=>fractionalCell(t,x,z)),q0=Math.floor(Math.min(...f.map(x=>x[0])))-1,q1=Math.ceil(Math.max(...f.map(x=>x[0])))+1,r0=Math.floor(Math.min(...f.map(x=>x[1])))-1,r1=Math.ceil(Math.max(...f.map(x=>x[1])))+1;
 if((q1-q0+1)*(r1-r0+1)>4096)throw Error('unbounded actual geometric support');
 const out=[];for(let r=r0;r<=r1;r++)for(let q=q0;q<=q1;q++){if(domain(t,q,r))out.push([q,r]);else{
  // Physical off-map cells also have a mathematical polygon, only for overlap
  // rejection; never add them to renderer geometry.
  const T={...t,radius:Math.max(t.radius,Math.abs(q)+1,Math.abs(r)+1,Math.abs(q+r)+1)};out.push([q,r,T]);
 }}return out;
}
export function triangleSupported(t,mask,vertices){
 if(!Array.isArray(vertices)||vertices.length!==3||vertices.some(p=>p.length!==2||p.some(n=>!Number.isFinite(n))))return false;
 for(const p of vertices){const q=uniqueCell(t,...p);if(!q||!mask.has(key(q)))return false;}
 const [a,b,c]=vertices,area=Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]));
 // Projected vertical faces can produce a line or point. Inclusive overlap is
 // conservative for a line; it cannot bridge a hole between assigned cells.
 const degenerate=area<1e-10;
 for(const [q,r,T=t] of candidateCells(t,vertices)){
  if(overlap(vertices,cellPolygon(T,q,r),degenerate)&&(!domain(t,q,r)||!mask.has(key([q,r]))))return false;
 }
 return true;
}
export function aabbSupported(t,mask,min,max){
 if(!Array.isArray(min)||!Array.isArray(max)||min.length!==2||max.length!==2||min.some((x,i)=>!Number.isFinite(x)||!Number.isFinite(max[i])||x>=max[i]))return false;
 const [x,z]=min,[X,Z]=max,poly=[[x,z],[X,z],[X,Z],[x,Z]];
 for(const p of poly){const q=uniqueCell(t,...p);if(!q||!mask.has(key(q)))return false;}
 for(const [q,r,T=t] of candidateCells(t,poly))if(overlap(poly,cellPolygon(T,q,r),true)&&(!domain(t,q,r)||!mask.has(key([q,r]))))return false;
 return true;
}
export function rotateAxial(q,r,steps){
 if(!Number.isSafeInteger(q)||!Number.isSafeInteger(r)||!Number.isSafeInteger(steps))throw Error('integer axial rotation');
 for(let i=0;i<(steps%6+6)%6;i++)[q,r]=[-r,q+r];return [q,r];
}
