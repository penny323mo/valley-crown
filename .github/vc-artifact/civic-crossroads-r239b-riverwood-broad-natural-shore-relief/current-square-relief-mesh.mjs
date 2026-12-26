/**
 * Private Riverwood visual geometry only. No edits to map/collision/visibility.
 * Subdivide and weld current square relief cells using global integer lattice.
 * A continuous distance-to-edge profile prevents per-cell "pyramid" ridges.
 * Unknown terrain is a hard zero-height boundary and never becomes geometry.
 */
const assert=(p,m)=>{if(!p)throw Error('HOLD_R225_CURRENT_RELIEF '+m);};
const CLAMP=(a,b,v)=>Math.max(a,Math.min(b,v));
const smooth=(a,b,x)=>{const t=CLAMP(0,1,(x-a)/(b-a));return t*t*(3-2*t);};
const DIV=3,L=2*DIV,MAX_DISTANCE=2.125,FLUSH=.006;
function isCurrentRelief(t,q,r){
 if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return false;
 const i=(r+t.radius)*t.width+q+t.radius;
 return Boolean(t.current[i]&&t.explored[i]&&t.known[i]===3);
}
function distanceToBoundary(t,x,z){
 const m=t.cell_m,q=Math.round(x/m),r=Math.round(z/m);let d=MAX_DISTANCE;
 // Radius 4 beyond a max 2.125m blend covers every possible influencing
 // square non-relief cell for .85m pitch, including unknown boundaries.
 for(let j=-4;j<=4;j++)for(let i=-4;i<=4;i++){
  if(isCurrentRelief(t,q+i,r+j))continue;
  const dx=Math.max(0,Math.abs(x-(q+i)*m)-m*.5),dz=Math.max(0,Math.abs(z-(r+j)*m)-m*.5);
  d=Math.min(d,Math.hypot(dx,dz));
 }
 return d;
}
function height(t,x,z,naturalLandform){
 const d=distanceToBoundary(t,x,z);
 const shape=.51+.11*Math.sin(x*.35+z*.11)+.08*Math.cos(z*.29-x*.13);
 // Candidate uses actual connected obstacle interiors only. The same
 // flush boundary and no non-relief triangle remain. Retain source baseline.
 return FLUSH+Math.max(.28,shape)*(naturalLandform?1.85:1)*smooth(.015,naturalLandform?2.0:1.55,d);
}
export function smoothCurrentSquareReliefMesh(t,naturalLandform=false){
 assert(t&&t.hex===false&&t.count===4&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-.85)<1e-6,'exact current 4P square map required');
 assert([t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width),'exact authority arrays');
 const vertices=[],uv=[],index=[],cells=[],weld=new Map(),vertexLattice=[];
 function vertex(i,j){
  const key=i+':'+j;if(weld.has(key))return weld.get(key);
  const x=i*t.cell_m/L,z=j*t.cell_m/L,k=vertices.length/3;
  vertices.push(x,height(t,x,z,naturalLandform),z);uv.push(x*.54,z*.54);
  vertexLattice.push([i,j]);weld.set(key,k);return k;
 }
 for(let r=-t.radius+1;r<t.radius;r++)for(let q=-t.radius+1;q<t.radius;q++){
  if(!isCurrentRelief(t,q,r))continue;
  const start=index.length;
  for(let j=0;j<DIV;j++)for(let i=0;i<DIV;i++){
   const a=q*L-DIV+i*2,b=r*L-DIV+j*2;
   const A=vertex(a,b),B=vertex(a,b+2),C=vertex(a+2,b+2),D=vertex(a+2,b);
   if((i+j+q+r)&1)index.push(A,B,D,B,C,D);else index.push(A,B,C,A,C,D);
  }
  cells.push({q,r,start,n:index.length-start});
 }
 const pos=new Float32Array(vertices),idx=new Uint32Array(index),uvs=new Float32Array(uv),normals=new Float32Array(pos.length);
 // True shared face normals: smooth across ordinary interior cell borders.
 for(let k=0;k<idx.length;k+=3){
  const a=idx[k]*3,b=idx[k+1]*3,c=idx[k+2]*3,ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2],nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;
  assert(ny>1e-7,'nonpositive actual relief triangle');
  for(const i of [a,b,c]){normals[i]+=nx;normals[i+1]+=ny;normals[i+2]+=nz;}
 }
 for(let i=0;i<normals.length;i+=3){const m=Math.hypot(normals[i],normals[i+1],normals[i+2]);assert(m>0,'zero normal');normals[i]/=m;normals[i+1]/=m;normals[i+2]/=m;}
 // Exact placement proof all vertices inside each contributing current cell.
 for(const c of cells)for(let a=c.start;a<c.start+c.n;a++){
  const [i,j]=vertexLattice[idx[a]];assert(Math.abs(i-c.q*L)<=DIV&&Math.abs(j-c.r*L)<=DIV,'triangle leaves actual current cell');
 }
 // Boundary normals are flushed by the smooth-distance profile. Every point
 // touching a noncurrent/nonrelief square at any corner must have FLUSH y.
 let boundary=0,maxY=FLUSH;
 for(let i=0;i<pos.length;i+=3){const x=pos[i],y=pos[i+1],z=pos[i+2];maxY=Math.max(maxY,y);if(distanceToBoundary(t,x,z)<1e-4){boundary++;assert(Math.abs(y-FLUSH)<1e-5,'raised boundary');}}
 return {position:pos,normal:normals,uv:uvs,index:idx,cells,actualCurrentReliefCells:cells.length,actualReliefTriangles:idx.length/3,uniqueVertices:pos.length/3,boundaryVertices:boundary,maxHeight:maxY,divisions:DIV,unknownGeometry:false,logicalHeightUnchanged:true,actualNaturalLandform:naturalLandform};
}
