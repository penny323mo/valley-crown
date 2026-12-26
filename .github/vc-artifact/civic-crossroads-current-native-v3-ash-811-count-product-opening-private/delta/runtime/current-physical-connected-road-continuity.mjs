/** Actual current connected-road surface, CPU shared-edge contract.
 * Every source endpoint is reconstructed solely from already transmitted
 * finite current reserved same-cell samples. No model/route mutations.
 */
import {sampleCenters,SUPPORT} from './same-cell-detail.mjs';
const STRIDE=12,N=112,zero=()=>[0,0,0,0],same=(a,b)=>a.every((v,i)=>v===b[i]);
const ck=(b,m)=>{if(!b)throw Error('HOLD current road continuity '+m)};
export const ROAD_BOUNDARY_STRIDE=STRIDE;
export function roadPolygonLocal(hex){
 return hex?[[0,1/Math.sqrt(3)],[.5,1/(2*Math.sqrt(3))],[.5,-1/(2*Math.sqrt(3))],[0,-1/Math.sqrt(3)],[-.5,-1/(2*Math.sqrt(3))],[-.5,1/(2*Math.sqrt(3))]]:[[-.5,-.5],[-.5,.5],[.5,.5],[.5,-.5]];
}
function vertexKeys(hex,q,r){
 const raw=hex?[[0,2],[1,1],[1,-1],[0,-2],[-1,-1],[-1,1]]:[[-1,-1],[-1,1],[1,1],[1,-1]];
 return raw.map(([x,z])=>hex?((2*q+r+x)+','+(3*r+z)):((2*q+x)+','+(2*r+z)));
}
const ekey=(u,v)=>u<v?u+'|'+v:v+'|'+u;
const mid=(a,b)=>[(a[0]+b[0])*.5,(a[1]+b[1])*.5];
const physical=(hex,q,r)=>[q+(hex?.5*r:0),r*(hex?Math.sqrt(3)*.5:1)];
function minChannels(rows){return rows.length?Array.from({length:4},(_,k)=>Math.max(0,Math.min(255,Math.floor(Math.min(...rows.map(r=>r[k]))+1e-8)))):zero()}
export function buildCurrentRoadContinuity(q){
 ck(q&&typeof q.hex==='boolean'&&Number.isInteger(q.w)&&Number.isInteger(q.h)&&q.w>0&&q.h>0&&q.w<=N&&q.h<=N&&q.a.length===q.w*q.h*4&&q.r.length===q.w*q.h*36,'validated exact crop');
 const hex=q.hex,poly=roadPolygonLocal(hex),faces=poly.length,expectedIncident=hex?3:4,samples=sampleCenters(hex).map(s=>({...s,p:physical(hex,s.q,s.r)})),verts=new Map(),edges=new Map(),nodes=[];
 ck(samples.length===(hex?7:9),'exact same-cell source support');
 function boundarySample(x,z,p){
  let sum=0,v=zero();
  for(const c of samples){const dx=p[0]-c.p[0],dz=p[1]-c.p[1],w=Math.max(0,1-(dx*dx+dz*dz)/(SUPPORT*SUPPORT))**2,j=((z*3+c.iy)*q.w*3+x*3+c.ix)*4;sum+=w;for(let k=0;k<4;k++)v[k]+=w*q.r[j+k]}
  ck(sum>0,'kernel physical coverage');return v.map(a=>a/sum);
 }
 const push=(m,k,row)=>{let a=m.get(k);if(!a)m.set(k,a=[]);a.push(row)};
 for(let z=0;z<q.h;z++)for(let x=0;x<q.w;x++){
  const a=(z*q.w+x)*4;let any=false;for(let j=0;j<3;j++)for(let i=0;i<3;i++){const k=((z*3+j)*q.w*3+x*3+i)*4;any||=q.r.subarray(k,k+4).some(v=>v>0)}
  if(!any)continue;ck(q.a[a]===255&&q.a[a+1]===255,'no noncurrent/nonreserved source channel');
  const keys=vertexKeys(hex,q.ox+x,q.oz+z),node={x,z,keys,edges:[]};nodes.push(node);
  for(let i=0;i<faces;i++){const j=(i+1)%faces,ek=ekey(keys[i],keys[j]);node.edges.push(ek);push(verts,keys[i],{node,i,value:boundarySample(x,z,poly[i])});push(edges,ek,{node,i,value:boundarySample(x,z,mid(poly[i],poly[j]))});}
 }
 const vvalues=new Map(),evalues=new Map();
 for(const [k,a]of verts){ck(a.length<=expectedIncident,'invalid physical vertex incidence');vvalues.set(k,a.length===expectedIncident?minChannels(a.map(r=>r.value)):zero())}
 let shared=0,sharedNonzero=0,boundary=0;
 for(const[k,a]of edges){ck(a.length===1||a.length===2,'invalid physical edge incidence');const v=a.length===2?minChannels(a.map(r=>r.value)):zero();evalues.set(k,v);if(a.length===2){shared++;if(v.some(x=>x>0))sharedNonzero++}else boundary++;}
 const data=new Uint8Array(N*N*STRIDE*4),addr=(n,k)=>(n.z*N*STRIDE+n.x*STRIDE+k)*4;
 for(const n of nodes)for(let i=0;i<faces;i++){data.set(vvalues.get(n.keys[i]),addr(n,2*i));data.set(evalues.get(n.edges[i]),addr(n,2*i+1));}
 const at=(n,k)=>Array.from(data.subarray(addr(n,k),addr(n,k)+4));
 function sampleEdge(n,i,t){const j=(i+1)%faces;const [a,b,c]=[at(n,i*2),at(n,i*2+1),at(n,j*2)];const u=t<=.5?t*2:(t-.5)*2;return (t<=.5?a:b).map((x,k)=>x*(1-u)+(t<=.5?b:c)[k]*u)}
 let checks=0,maxDelta=0,zeroBoundarySamples=0;
 for(const a of edges.values())for(let j=0;j<=16;j++){const t=j/16,p=sampleEdge(a[0].node,a[0].i,t);if(a.length===2){const b=a[1];ck(a[0].node.keys[a[0].i]===b.node.keys[(b.i+1)%faces],'opposite shared edge orientation');const v=sampleEdge(b.node,b.i,1-t);maxDelta=Math.max(maxDelta,...p.map((x,k)=>Math.abs(x-v[k])));ck(same(p,v),'edge continuity exact');checks++;}else{ck(p.every(x=>x===0),'exterior edge must be exact zero');zeroBoundarySamples++;}}
 // Connectivity of admitted physical source cells, independent from pathing.
 const nei=new Map(nodes.map(n=>[n,[]]));for(const a of edges.values())if(a.length===2){nei.get(a[0].node).push(a[1].node);nei.get(a[1].node).push(a[0].node)}
 const todo=new Set(nodes),components=[];while(todo.size){const start=todo.values().next().value,stack=[start];todo.delete(start);let size=0;while(stack.length){const n=stack.pop();size++;for(const k of nei.get(n))if(todo.delete(k))stack.push(k)}components.push(size)}components.sort((a,b)=>b-a);
 return {data,receipt:{schema:'vc-current-physical-connected-road-continuity/1',actual_admitted_native_road_cells:nodes.length,actual_internal_shared_edges:shared,actual_shared_edges_nonzero:sharedNonzero,actual_external_boundary_edges:boundary,actual_shared_edge_samples_exact:checks,actual_exterior_zero_samples:zeroBoundarySamples,actual_max_edge_byte_delta:maxDelta,actual_components:components,actual_source_current_only:true,actual_source_new_road_cells:0,actual_geometry_unchanged:true,actual_visibility_unchanged:true,actual_no_cross_cell_gpu_sampling:true}}
}
