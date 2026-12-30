/** Detached exact GLB triangles vs source-derived native 6-rotation axial
 * role mask; not a paid live native site or browser/GPU test. */
import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const base='/workspace/scratch/539b1a9434de/vc-r82-exact-six-stage/stage';
const {cellPolygon,physicalCenter}=await import(base+'/runtime/actual-topology.mjs');
const {triangleSupported}=await import(base+'/runtime/actual-footprint-fit.mjs');
const t={hex:true,radius:168,width:337,cell_m:.85};
const ht=1.45,corners=[[-ht,-ht],[ht,-ht],[ht,ht],[-ht,ht]];
const rotate=(p,a)=>[p[0]*Math.cos(a)-p[1]*Math.sin(a),p[0]*Math.sin(a)+p[1]*Math.cos(a)];
const turn=Array.from({length:6},(_,i)=>corners.map(p=>rotate(p,i*Math.PI/3)));
function overlap(a,b){for(const poly of [a,b])for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],dx=q[0]-p[0],dz=q[1]-p[1],l=Math.hypot(dx,dz),axis=[-dz/l,dx/l],A=a.map(p=>p[0]*axis[0]+p[1]*axis[1]),B=b.map(p=>p[0]*axis[0]+p[1]*axis[1]);if(Math.max(...A)<Math.min(...B)-.00001||Math.max(...B)<Math.min(...A)-.00001)return false;}return true;}
let cells=[];for(let r=-4;r<=4;r++)for(let q=-4;q<=4;q++)if(Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r))<=4&&turn.some(s=>overlap(cellPolygon(t,q,r),s)))cells.push([q,r]);
let mask=new Set(cells.map(c=>c.join(','))),team=[];
for(let owner=0;owner<2;owner++){
 const raw=fs.readFileSync(base+'/assets/completed-storehouse/team'+owner+'.glb'),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=raw.subarray(28+n),mesh=j.meshes[0],root=j.nodes[1],read=(idx,i,k=0)=>{const a=j.accessors[idx],v=j.bufferViews[a.bufferView],bytes={5126:4,5125:4,5123:2,5121:1}[a.componentType],dim=a.type==='VEC3'?3:1,offset=(v.byteOffset??0)+(a.byteOffset??0)+i*(v.byteStride??bytes*dim)+k*bytes;return a.componentType===5126?bin.readFloatLE(offset):bytes===4?bin.readUInt32LE(offset):bytes===2?bin.readUInt16LE(offset):bin.readUInt8(offset);};
 let triangles=[];for(const prim of mesh.primitives){const pos=prim.attributes.POSITION,indices=prim.indices,N=j.accessors[indices].count;for(let i=0;i<N;i+=3){let tr=[];for(let k=0;k<3;k++){const u=read(indices,i+k);tr.push([read(pos,u,0)*root.scale[0]+root.translation[0],read(pos,u,2)*root.scale[2]+root.translation[2]]);}triangles.push(tr);}}
 assert(triangles.length===2428);
 let tested=[];for(let i=0;i<6;i++){let a=i*Math.PI/3,failed=triangles.filter(tr=>!triangleSupported(t,mask,tr.map(p=>rotate(p,a)))).length;tested.push({yaw_degrees:i*60,triangles:2428,failed});}
 team.push({team:owner,sha256:crypto.createHash('sha256').update(raw).digest('hex'),bounds:{min_x:Math.min(...triangles.flat().map(p=>p[0])),max_x:Math.max(...triangles.flat().map(p=>p[0])),min_z:Math.min(...triangles.flat().map(p=>p[1])),max_z:Math.max(...triangles.flat().map(p=>p[1]))},tested});
}
console.log(JSON.stringify({scope:'detached exact source GLB geometry against source-derived R75 native role mask; no actual paid site, renderer, or GPU',map:6,cell_m:.85,mask_cells:cells.length,axial_cells:cells,source_native_dims:[2.9,2.9],team},null,2));
