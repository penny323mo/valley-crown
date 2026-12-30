/** Source-only exact original geometry; no current native paid site/render. */
import fs from 'node:fs';import crypto from 'node:crypto';import assert from 'node:assert/strict';
const base='/workspace/scratch/539b1a9434de/vc-r82-exact-six-stage/stage';
const {cellPolygon}=await import(base+'/runtime/actual-topology.mjs');
const {triangleSupported}=await import(base+'/runtime/actual-footprint-fit.mjs');
const t={hex:true,radius:168,width:337,cell_m:.85};
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const rot=(p,a)=>[p[0]*Math.cos(a)-p[1]*Math.sin(a),p[0]*Math.sin(a)+p[1]*Math.cos(a)];
function overlap(a,b){for(const poly of [a,b])for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],dx=q[0]-p[0],dz=q[1]-p[1],l=Math.hypot(dx,dz),axis=[-dz/l,dx/l],A=a.map(p=>p[0]*axis[0]+p[1]*axis[1]),B=b.map(p=>p[0]*axis[0]+p[1]*axis[1]);if(Math.max(...A)<Math.min(...B)-.00001||Math.max(...B)<Math.min(...A)-.00001)return false;}return true;}
function mask(hx,hz){const corners=[[-hx,-hz],[hx,-hz],[hx,hz],[-hx,hz]],turn=Array.from({length:6},(_,i)=>corners.map(p=>rot(p,i*Math.PI/3)));let cells=[];for(let r=-4;r<=4;r++)for(let q=-4;q<=4;q++)if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=4&&turn.some(s=>overlap(cellPolygon(t,q,r),s)))cells.push([q,r]);return cells;}
function scope(kind,halves,triangles,pins){
 const cells=mask(...halves),keys=new Set(cells.map(c=>c.join(','))),tested=[];
 for(let i=0;i<6;i++){const a=i*Math.PI/3,failed=triangles.filter(tr=>!triangleSupported(t,keys,tr.map(p=>rot(p,a)))).length;tested.push({yaw_degrees:i*60,failed});}
 const pts=triangles.flat();return {kind,native_dims_m:halves.map(x=>x*2),mask_cells:cells.length,axial_cells:cells,pins,triangles:triangles.length,bounds:[Math.min(...pts.map(p=>p[0])),Math.min(...pts.map(p=>p[1])),Math.max(...pts.map(p=>p[0])),Math.max(...pts.map(p=>p[1]))],tested};
}
const b=fs.readFileSync(base+'/assets/barracks/geometry.bin'),raw=fs.readFileSync(base+'/assets/barracks/barracks-source.json'),m=JSON.parse(raw),bar=[];
assert(sha(b)===m.geometry_sha256);
for(const s of m.surfaces){const ps=s.streams.position,ix=s.streams.index,mat=s.local_matrix;for(let i=0;i<ix.count;i+=3){const tri=[];for(let k=0;k<3;k++){const n=b.readInt32LE(ix.offset+4*(i+k)),x=b.readFloatLE(ps.offset+12*n),y=b.readFloatLE(ps.offset+12*n+4),z=b.readFloatLE(ps.offset+12*n+8);tri.push([mat[0]*x+mat[4]*y+mat[8]*z+mat[12],mat[2]*x+mat[6]*y+mat[10]*z+mat[14]]);}bar.push(tri);}}assert(bar.length===m.triangles);
const bytes=fs.readFileSync(base+'/assets/mounted-current/stable-current-site8.glb'),n=bytes.readUInt32LE(12),j=JSON.parse(bytes.subarray(20,20+n)),bin=bytes.subarray(28+n),stable=[];
const read=(idx,i,k=0)=>{const a=j.accessors[idx],v=j.bufferViews[a.bufferView],len={5126:4,5125:4,5123:2,5121:1}[a.componentType],dim=a.type==='VEC3'?3:1,off=(v.byteOffset??0)+(a.byteOffset??0)+i*(v.byteStride??len*dim)+k*len;return a.componentType===5126?bin.readFloatLE(off):len===4?bin.readUInt32LE(off):len===2?bin.readUInt16LE(off):bin.readUInt8(off);};
for(const node of j.nodes.filter(x=>x.mesh!==undefined)){for(const prim of j.meshes[node.mesh].primitives){const pos=prim.attributes.POSITION,indices=prim.indices,N=j.accessors[indices].count;for(let i=0;i<N;i+=3){let tr=[];for(let k=0;k<3;k++){const u=read(indices,i+k);tr.push([read(pos,u,0)*node.scale[0]+node.translation[0],read(pos,u,2)*node.scale[2]+node.translation[2]]);}stable.push(tr);}}}assert(stable.length===1411);
console.log(JSON.stringify({scope:'detached exact 4P licensed source geometry against source-derived R75 native six compact role-mask algorithm; no live paid six site or GPU',rows:[scope('barracks',[1.54,.92],bar,{manifest:sha(raw),geometry:sha(b)}),scope('stable',[1.84,1.21],stable,{glb:sha(bytes)})]},null,2));
