/** Current finite food stock clearing. Only deterministic presentation vertices;
 * strict original current authority mask and actual triangle support are mandatory. */
import {triangleSupported} from './actual-footprint-fit.mjs';
import {cellIndex} from './actual-topology.mjs';
export function planActualOrchardClearing(row,t,mask){
 if(row.kind!==0||row.left<=0||row.world?.[1]!==0||!row.cells.every(c=>[1,3].includes(t.known[cellIndex(t,...c)])))return null;
 const small=row.cells.length<19,N=20,phase=(row.id%17)*.37;
 for(const rad of small?[1.22,1.16,1.10,1.04,.98,.92,.86,.80,.74,.68]:[1.94,1.84,1.72,1.6,1.48])for(const yaw of [.013,.137,.261,.419]){
  const vertices=[[0,0]],alpha=[.75],triangles=[];
  const rings=[.55,.83,1],opacities=[.71,.30,0];
  for(let k=0;k<rings.length;k++)for(let i=0;i<N;i++){const a=i*Math.PI*2/N+yaw,rr=rad*rings[k]*(1+.08*Math.sin(a*3+phase)+.045*Math.cos(a*5-phase));vertices.push([Math.fround(Math.cos(a)*rr),Math.fround(Math.sin(a)*rr*.86)]);alpha.push(opacities[k]);}
  for(let i=0;i<N;i++){const j=(i+1)%N;triangles.push([0,1+j,1+i]);for(let k=0;k<2;k++){const a=1+k*N,b=a+N;triangles.push([a+i,a+j,b+j],[a+i,b+j,b+i]);}}
  if(!triangles.every(ids=>triangleSupported(t,mask,ids.map(i=>[vertices[i][0]+row.world[0],vertices[i][1]+row.world[2]]))))continue;
  return {vertices,alpha,triangles,radius:rad,yaw,actualFullTriangleSAT:true,actualCurrentDryCellsOnly:true,sourceStock:row.id,cells:row.cells.length};
 }
 return null;
}
