/** Original count-specific presentation only. No terrain, resources, pathing, picking or rules changed. */
import * as T from 'three/webgpu';
import {actualTerrain,cellIndex,physicalCenter,strictInterior,fractionalCell} from './actual-topology.mjs';
import {validateCountAwareArt} from './current-terrain-authority.mjs';
const CAP=512,key=(q,r)=>q+','+r,hash=(q,r)=>((Math.imul(q,73856093)^Math.imul(r,19349663))>>>0),rand=h=>((h>>>0)%100003)/100003,check=(v,m)=>{if(!v)throw Error('HOLD original count understory '+m)};
function adjacent(t){return t.hex?[[1,0],[-1,0],[0,1],[0,-1],[1,-1],[-1,1]]:[[1,0],[-1,0],[0,1],[0,-1]];}
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
function addCells(t,set,rows){for(const c of rows){check(Array.isArray(c)&&c.length===2&&cellIndex(t,...c)>=0,'physical source cell');set.add(key(...c));}}
export function planCountUnderstory(s,mapCount){
 const t=actualTerrain(s,mapCount),a=validateCountAwareArt(s,mapCount),p=s.terrain_art_current,road=new Set(),wood=new Set(),block=new Set(),neighbors=adjacent(t);
 const current=(q,r)=>{const i=cellIndex(t,q,r);return i>=0&&t.current[i]>0&&t.explored[i]>0&&t.known[i]===1;};
 const stocks=s.stocks.filter(x=>x.left>0),authorized=[...s.stock_art_current.rows,...s.nonwood_stock_art_current.rows];
 for(const row of authorized){const native=stocks.find(x=>x.id===row.id);check(native&&native.kind===row.kind&&native.left===row.left&&native.owner===row.owner&&eq(native.cell,row.cell)&&row.cells.every(c=>current(...c)),'actual current stock');addCells(t,block,row.cells);if(row.kind===1)addCells(t,wood,row.cells);}
 // Only hide additional decoration around partially visible stock, never publish its undisclosed mask.
 for(const row of stocks){if(!authorized.some(a=>a.id===row.id)){for(let dr=-3;dr<=3;dr++)for(let dq=-3;dq<=3;dq++){const q=row.cell[0]+dq,r=row.cell[1]+dr;if(current(q,r))block.add(key(q,r));}}}
 for(const row of s.settlement_authority.rows){check(row.cells.every(c=>current(...c)),'actual current settlement');addCells(t,block,row.cells);}
 for(const row of s.sites){if(row.footprint)addCells(t,block,row.footprint);}
 for(const row of s.keeps){if(row.alive&&!s.settlement_authority.rows.some(x=>x.kind==='town_center'&&x.id===row.id)){for(let dr=-5;dr<=5;dr++)for(let dq=-5;dq<=5;dq++){const q=row.cell[0]+dq,r=row.cell[1]+dr;if(current(q,r))block.add(key(q,r));}}}
 for(const row of s.flags){for(let dr=-1;dr<=1;dr++)for(let dq=-1;dq<=1;dq++){const q=row.cell[0]+dq,r=row.cell[1]+dr;if(current(q,r))block.add(key(q,r));}}
 for(let z=0;z<a.h;z++)for(let x=0;x<a.w;x++){const i=(z*a.w+x)*4;if(a.a[i]===255&&a.a[i+1]===255)road.add(key(a.ox+x,a.oz+z));}
 const v=s.view,range=v.orthographic_size,aspect=v.logical_rect[2]/v.logical_rect[3];check(Number.isFinite(range)&&range>0&&Number.isFinite(aspect)&&aspect>0&&v.basis.length===3&&v.focus.length===3,'actual camera');
 const candidates=[];let eligible=0;
 for(let z=0;z<a.h;z++)for(let x=0;x<a.w;x++){
  const i=(z*a.w+x)*4,q=a.ox+x,r=a.oz+z;if(a.a[i]!==255||a.a[i+1]||a.a[i+2]||a.a[i+3]||!current(q,r)||block.has(key(q,r))||!neighbors.every(([dq,dr])=>current(q+dq,r+dr)))continue;
  const [px,pz]=physicalCenter(t,q,r),vx=px-v.focus[0],vz=pz-v.focus[2],projX=vx*v.basis[0][0]+vz*v.basis[0][2],projY=vx*v.basis[1][0]+vz*v.basis[1][2];if(Math.abs(projX)>range*aspect*.5+1||Math.abs(projY)>range*.5+1)continue;
  eligible++;const atRoad=neighbors.some(([dq,dr])=>road.has(key(q+dq,r+dr))),atWood=neighbors.some(([dq,dr])=>wood.has(key(q+dq,r+dr))),h=hash(q,r),patch=rand(hash(Math.floor(q/4),Math.floor(r/4))^0x51ca9f33),wet=a.d[i+2]/255,density=atWood?.90:atRoad?.72:.045+.15*wet+.23*Math.max(0,(patch-.48)/.52);
  if(rand(h)>=density)continue;const scale=(atWood?1.02:atRoad?.94:.76)+rand(h^0xff1234aa)*.20,yaw=rand(h^0xc13fa9a9)*Math.PI*2,dx=(rand(h^0x918f1234)-.5)*.09,dz=(rand(h^0x571abf34)-.5)*.09;
  candidates.push({cell:[q,r],world:[px+dx,.012,pz+dz],scale,yaw,atRoad,atWood,score:rand(h)});
 }
 candidates.sort((a,b)=>Number(b.atWood)-Number(a.atWood)||Number(b.atRoad)-Number(a.atRoad)||a.score-b.score||a.cell[1]-b.cell[1]||a.cell[0]-b.cell[0]);
 return {terrain:t,plans:candidates.slice(0,CAP),eligible,roadCells:road.size,woodCells:wood.size,blockedCells:block.size};
}
// Same original atmospheric flora family as admitted R269b, with tapered
// bent leaves in 9 varied radial directions. No source image or third-party model.
function createGeometry(){const positions=[],colors=[],indices=[];const base=new T.Color(0x4b5834),middle=new T.Color(0x788c4f),tip=new T.Color(0xa3ad6b);for(let i=0;i<9;i++){const angle=i*Math.PI*2/9+.21,s=Math.sin(angle),c=Math.cos(angle),bx=s*(.052+.014*(i%3)),bz=c*(.052+.014*(i%3)),bend=.078+.017*(i%3),height=.18+.042*(i%4),width=.026+.006*(i%2),n=positions.length/3;const p=(d,y,u)=>[bx+s*d+c*u,y,bz+c*d-s*u];for(const z of [p(0,.002,-width),p(0,.002,width),p(bend*.22,height*.42,-width*.72),p(bend*.22,height*.42,width*.72),p(bend*.63,height*.76,-width*.38),p(bend*.63,height*.76,width*.38),p(bend,height,0)])positions.push(...z);for(const z of [base,base,middle,middle,tip,tip,tip])colors.push(z.r,z.g,z.b);indices.push(n,n+1,n+2,n+1,n+3,n+2,n+2,n+3,n+4,n+3,n+5,n+4,n+4,n+5,n+6);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(indices);g.computeVertexNormals();g.computeBoundingBox();return g;}
export function createCountUnderstory({renderer,scene,mapCount}){
 check(renderer.backend?.isWebGPUBackend===true,'explicit actual WebGPU only');const g=createGeometry(),material=new T.MeshStandardMaterial({name:'VC_CURRENT_COUNT_AUTHORED_UNDERSTORY',vertexColors:true,side:T.DoubleSide,roughness:.98,metalness:0}),mesh=new T.InstancedMesh(g,material,CAP);
 mesh.count=0;mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=true;mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.raycast=()=>{};scene.add(mesh);
 const pos=g.attributes.position,V=new T.Vector3(),M=new T.Matrix4(),Q=new T.Quaternion(),P=new T.Vector3(),S=new T.Vector3();let last=null;
 return {update(s,terrainEvidence){mesh.count=0;last=null;try{check(s.active&&terrainEvidence?.status==='PRIVATE_LIVE_CURRENT_PBR_TERRAIN','actual active current terrain');const r=planCountUnderstory(s,mapCount);let tested=0;for(const row of r.plans){P.fromArray(row.world);Q.setFromAxisAngle(new T.Vector3(0,1,0),row.yaw);S.setScalar(row.scale);M.compose(P,Q,S);for(let j=0;j<pos.count;j++){V.fromBufferAttribute(pos,j).applyMatrix4(M);const f=fractionalCell(r.terrain,V.x,V.z);check(strictInterior(r.terrain,f[0]-row.cell[0],f[1]-row.cell[1]),'actual transformed geometry leaves own physical cell');tested++;}mesh.setMatrixAt(mesh.count++,M);}
 mesh.instanceMatrix.needsUpdate=true;last={status:'PRIVATE_ACTUAL_CURRENT_COUNT_UNDERSTORY',sourceSequence:s.sequence,mapCount,eligible:r.eligible,roadCells:r.roadCells,woodCells:r.woodCells,blockedCells:r.blockedCells,instances:mesh.count,shoulder:r.plans.filter(x=>x.atRoad).length,woodland:r.plans.filter(x=>x.atWood).length,triangles:mesh.count*g.index.count/3,verticesTested:tested,drawBatches:mesh.count?1:0,actualPlans:r.plans,physicalAllVerticesInsideCurrentOwnCell:true,receiveShadow:true,castShadow:false,decorativeNeverPickable:true,noResourceOrTerrainChanges:true};return last;}catch(e){mesh.count=0;return{status:'HOLD_CURRENT_COUNT_UNDERSTORY',error:String(e)}}},hide(){mesh.count=0;last=null;},dispose(){scene.remove(mesh);mesh.dispose();material.dispose();g.dispose();}};
}
