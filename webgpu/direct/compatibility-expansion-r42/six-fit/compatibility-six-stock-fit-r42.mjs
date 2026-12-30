/** Exact current-hex admission for unchanged digest-pinned stock geometry.
 * Per-component padded world XZ bounds, then padded projected triangle hull
 * supersets for failed components only. Exact R39 native hex-mask coverage.
 * One audited fixed local art yaw for pinned woodland, only if native row has
 * NO yaw; native world center, native mask, gameplay, geometry and scale never
 * change. No arbitrary per-ID rotation or fog broadening.
 */
import {current,fullStaticBounds} from './compatibility-six-authority-r39.mjs';
import {cellPolygon} from './actual-topology.mjs';

export const STOCK_FIT_REVISION='r42-rigid-component-padded-triangles-wood-art-yaw/1';
const finite=Number.isFinite,integer=Number.isSafeInteger;
const cellKey=c=>c.join(',');
export const WOOD_SOURCE_SHA='67cca69dc00f907cf54f9866d60b4aec68b58fc5f0fc52837ba4e2ca71285ea0';
export const WOOD_LOCAL_ART_YAW=-20*Math.PI/180;
export function stockArtPlacement({kind,sourceSha,nativeYaw}){
 require(nativeYaw===undefined||finite(nativeYaw),'invalid explicit native stock yaw');
 const yawAbsent=nativeYaw===undefined;
 const artLocalYaw=yawAbsent&&kind===1&&sourceSha===WOOD_SOURCE_SHA?WOOD_LOCAL_ART_YAW:0;
 return {nativeYawAbsent:yawAbsent,nativeYaw:yawAbsent?null:nativeYaw,artLocalYaw,renderedYaw:(nativeYaw??0)+artLocalYaw,
  placementRevision:artLocalYaw!==0?'r42-pinned-wood-fixed-minus20/1':'native-yaw-or-default/1'};
}

const primitiveTopology=new WeakMap();
const require=(x,m)=>{if(!x)throw Error(m)};
const bound=()=>[Infinity,Infinity,-Infinity,-Infinity];
function expand(b,x,z){
 b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],z);b[2]=Math.max(b[2],x);b[3]=Math.max(b[3],z);
}
// Pad all piece sides by 10 micrometres, including degenerate edge/point
// projections. For pieces only use stable local area and relative tolerance,
// not the prior 1e-7 absolute tolerance (could exceed a tiny piece's area).
const PAD=1e-5;
function padded(b){return [b[0]-PAD,b[1]-PAD,b[2]+PAD,b[3]+PAD];}
function area(p){let sum=0;for(let i=1;i+1<p.length;i++)sum+=(p[i][0]-p[0][0])*(p[i+1][1]-p[0][1])-(p[i][1]-p[0][1])*(p[i+1][0]-p[0][0]);return Math.abs(sum)/2;}
function clip(poly,A,B){
 const cross=p=>(B[0]-A[0])*(p[1]-A[1])-(B[1]-A[1])*(p[0]-A[0]);
 const out=[];
 for(let i=0;i<poly.length;i++){
  const a=poly[i],b=poly[(i+1)%poly.length],u=cross(a),v=cross(b),inside=u<=0,other=v<=0;
  if(inside)out.push(a);
  if(inside!==other){const f=u/(u-v);out.push([a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])]);}
 }
 return out;
}
function strictPolygonFit(points,polygons){
 const bounds=bound();for(const p of points)expand(bounds,...p);const [x,z,X,Z]=bounds;
 const subject=points.map(p=>[p[0]-x,p[1]-z]),want=area(subject);
 if(!finite(want)||!(want>0))return false;
 let covered=0;
 for(const poly of polygons){
  if(poly.every(p=>p[0]<x)||poly.every(p=>p[0]>X)||poly.every(p=>p[1]<z)||poly.every(p=>p[1]>Z))continue;
  const q=poly.map(p=>[p[0]-x,p[1]-z]);let part=subject;
  for(let i=0;i<q.length&&part.length;i++)part=clip(part,q[i],q[(i+1)%q.length]);
  covered+=area(part);
 }
 return Math.abs(covered-want)<=want*1e-9;
}
function strictPieceFit([x,z,X,Z],polygons){return strictPolygonFit([[x,z],[X,z],[X,Z],[x,Z]],polygons);}
// Conservative convex hull of the projected triangle Minkowski-summed with
// a PAD square. This contains every projected face, edge and point, even a
// fully degenerate projection. No vertex-only approximation or exposed seam.
function paddedHull(points){
 const expanded=[];
 for(const [x,z] of points)for(const dx of [-PAD,PAD])for(const dz of [-PAD,PAD])expanded.push([x+dx,z+dz]);
 const xs=expanded.sort((a,b)=>a[0]-b[0]||a[1]-b[1]),unique=xs.filter((p,i)=>!i||p[0]!==xs[i-1][0]||p[1]!==xs[i-1][1]);
 const cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
 const lower=[],upper=[];
 for(const p of unique){while(lower.length>=2&&cross(lower.at(-2),lower.at(-1),p)<=0)lower.pop();lower.push(p);}
 for(const p of unique.slice().reverse()){while(upper.length>=2&&cross(upper.at(-2),upper.at(-1),p)<=0)upper.pop();upper.push(p);}
 return lower.slice(0,-1).concat(upper.slice(0,-1));
}
function exactPieceFit(input,polygons){
 const {part,coords}=input,point=i=>[coords[i*2],coords[i*2+1]];
 let checks=0,failures=0;
 // All triangles measured, including projected degenerate faces. Include
 // unreferenced vertices conservatively as padded points too.
 const referenced=new Set();
 for(const abc of part.triangles){for(const i of abc)referenced.add(i);checks++;if(!strictPolygonFit(paddedHull(abc.map(point)),polygons))failures++;}
 for(const i of part.vertices)if(!referenced.has(i)){checks++;if(!strictPolygonFit(paddedHull([point(i)]),polygons))failures++;}
 return {checks,failures,ok:checks>0&&failures===0};
}
// Exact same-position welding joins UV/normal-split vertices. Distinct source
// primitives are rigid independently, even where their seams touch. Include
// all vertices, even if unused; never silently discard a source triangle.
function components(geometry){
 let old=primitiveTopology.get(geometry);
 const p=geometry?.getAttribute?.('position'),ix=geometry?.index;
 require(p?.itemSize===3&&integer(p.count)&&p.count>0&&p.count<=1e6,'unsupported rigid POSITION');
 require(!geometry?.morphAttributes?.position?.length,'morphed stock source unsupported');
 const n=ix?ix.count:p.count;
 require(integer(n)&&n>0&&n%3===0&&n<=3e6,'non-triangular rigid primitive');
 if(old&&old.p===p&&old.pVersion===p.version&&old.ix===ix&&old.ixVersion===ix?.version&&old.n===n)return old.parts;
 const parent=new Int32Array(p.count),rank=new Uint8Array(p.count);
 for(let i=0;i<p.count;i++)parent[i]=i;
 function find(i){while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i];}return i;}
 function join(i,j){i=find(i);j=find(j);if(i===j)return;if(rank[i]<rank[j])parent[i]=j;else{parent[j]=i;if(rank[i]===rank[j])rank[i]++;}}
 const seam=new Map();
 for(let i=0;i<p.count;i++){
  let xyz=[p.getX(i),p.getY(i),p.getZ(i)];
  require(xyz.every(finite),'nonfinite stock vertex');
  const key=xyz.join(',');if(seam.has(key))join(i,seam.get(key));else seam.set(key,i);
 }
 for(let i=0;i<n;i+=3){
  const abc=ix?[ix.getX(i),ix.getX(i+1),ix.getX(i+2)]:[i,i+1,i+2];
  require(abc.every(j=>integer(j)&&j>=0&&j<p.count),'invalid stock triangle index');
  join(abc[0],abc[1]);join(abc[0],abc[2]);
 }
 const pieces=new Map();for(let i=0;i<p.count;i++){let k=find(i);if(!pieces.has(k))pieces.set(k,{vertices:[],triangles:[]});pieces.get(k).vertices.push(i);}
 for(let i=0;i<n;i+=3){const abc=ix?[ix.getX(i),ix.getX(i+1),ix.getX(i+2)]:[i,i+1,i+2];pieces.get(find(abc[0])).triangles.push(abc);}
 const parts=[...pieces.values()];primitiveTopology.set(geometry,{p,pVersion:p.version,ix,ixVersion:ix?.version,n,parts});return parts;
}
export function rigidStockBounds(node){
 require(node?.isObject3D&&typeof node.traverse==='function','rigid stock object absent');
 node.updateWorldMatrix(true,true);
 const pieces=[],inputs=[],whole=bound();let meshes=0,vertices=0;
 node.traverse(m=>{
  require(!m.isSkinnedMesh&&!m.isInstancedMesh&&!m.isBatchedMesh&&!m.isLine&&!m.isPoints&&!m.isSprite,'unsupported dynamic/renderable stock primitive');
  if(!m.isMesh)return;
  require(!m.morphTargetInfluences?.length,'morphed stock mesh unsupported');
  const g=m.geometry,p=g?.getAttribute?.('position'),e=m.matrixWorld?.elements;
  require(e?.length===16&&e.every(finite)&&e[3]===0&&e[7]===0&&e[11]===0&&e[15]===1,'non-affine stock transform');
  meshes++;
  const coords=new Float64Array(p.count*2);
  for(const part of components(g)){
   const b=bound();
   for(const i of part.vertices){
    const x=p.getX(i),y=p.getY(i),z=p.getZ(i),X=e[0]*x+e[4]*y+e[8]*z+e[12],Z=e[2]*x+e[6]*y+e[10]*z+e[14];
    require(finite(X)&&finite(Z),'nonfinite transformed stock vertex');expand(b,X,Z);expand(whole,X,Z);coords[i*2]=X;coords[i*2+1]=Z;vertices++;
   }
   pieces.push(padded(b));inputs.push({part,coords});
  }
 });
 require(meshes>0&&vertices>0&&pieces.length>0,'empty decoded rigid stock source');
 return {pieces,inputs,whole,meshes,vertices};
}
function eligible(t,mask){
 return Array.isArray(mask)&&mask.length>0&&mask.length<=256&&mask.every(c=>Array.isArray(c)&&c.length===2&&c.every(integer)&&current(t,c))&&new Set(mask.map(cellKey)).size===mask.length;
}
function supportSignature(mask){return mask.map(cellKey).sort().join(';');}
export function fitRigidStock(node,terrain,mask){
 if(!eligible(terrain,mask))return {ok:false,classification:'CURRENT_NATIVE_MASK_INELIGIBLE',wholeBoundsFits:null,pieceCount:0,pieceChecks:0,failedPieceCount:0};
 try{
  const b=rigidStockBounds(node);
  const wholeBoundsFits=fullStaticBounds(terrain,mask,b.whole),failures=[],polygons=mask.map(c=>cellPolygon(terrain,...c));
  // If the whole rectangle fits, its component boxes fit too except padded
  // degenerate axes: check all anyway, including these strict supersets.
  let failedPieceCount=0,componentBoundsRejectedCount=0,triangleFallbackChecks=0,triangleFallbackFailed=0,triangleFallbackRescuedPieces=0;
  for(let i=0;i<b.pieces.length;i++)if(!strictPieceFit(b.pieces[i],polygons)){
   componentBoundsRejectedCount++;
   const exact=exactPieceFit(b.inputs[i],polygons);triangleFallbackChecks+=exact.checks;triangleFallbackFailed+=exact.failures;
   if(exact.ok)triangleFallbackRescuedPieces++;
   else{failedPieceCount++;if(failures.length<12)failures.push({piece:i,bounds:b.pieces[i],triangleChecks:exact.checks,triangleFailures:exact.failures});}
  }
  const ok=failedPieceCount===0;
  return {ok,classification:ok?(componentBoundsRejectedCount?'PADDED_TRIANGLES_FIT_WITH_COMPONENT_GAPS':wholeBoundsFits?'WHOLE_AND_PIECES_FIT':'PIECES_FIT_WITH_WHOLE_GAP'):'PADDED_TRIANGLES_OUTSIDE_CURRENT_NATIVE_SUPPORT',
   wholeBoundsFits,pieceCount:b.pieces.length,pieceChecks:b.pieces.length,failedPieceCount,failedPieces:failures,componentBoundsRejectedCount,triangleFallbackChecks,triangleFallbackFailed,triangleFallbackRescuedPieces,meshCount:b.meshes,vertexCount:b.vertices,wholeBounds:b.whole};

 }catch(e){
  return {ok:false,classification:'UNSUPPORTED_RIGID_SOURCE',error:String(e),wholeBoundsFits:null,pieceCount:0,pieceChecks:0,failedPieceCount:0};
 }
}
/** Immutable exact-source cache; checked before stock clone, not before current
 * sight authorization. Cache coordinate set is exact, not size/hash heuristic.
 * Terrain outside that source mask cannot alter coverage; EVERY member must
 * still be current/explored/known for a cache hit. Session/pose/source/revision
 * changes cannot reuse even a negative result. */
export function createSixStockFitCache({limit=96}={}){
 require(integer(limit)&&limit>0&&limit<=512,'invalid fit-cache bound');
 const cache=new Map(),metrics={hits:0,negativeHits:0,positiveHits:0,misses:0,evictions:0,rejectedEligibility:0,tests:0};
 function lookup({session,id,sourceSha,world,yaw,kind,nativeYawAbsent=false,terrain,mask}){
  if(!(integer(session)&&session>0&&[0,1,2].includes(kind)&&typeof nativeYawAbsent==='boolean'&&typeof id==='string'&&/^stock:\d+$/.test(id)&&typeof sourceSha==='string'&&/^[a-f0-9]{64}$/.test(sourceSha)&&Array.isArray(world)&&world.length===3&&world.every(finite)&&finite(yaw)&&terrain?.hex===true&&terrain.width===337&&terrain.radius===168&&finite(terrain.cell_m)&&eligible(terrain,mask))){
   metrics.rejectedEligibility++;return {admissible:false,result:{ok:false,classification:'CURRENT_NATIVE_MASK_INELIGIBLE',wholeBoundsFits:null,pieceCount:0,pieceChecks:0,failedPieceCount:0}};
  }
  const placement=stockArtPlacement({kind,sourceSha,nativeYaw:nativeYawAbsent?undefined:yaw});
  const maskSignature=supportSignature(mask),pose={world:world.slice(),yaw};
  const key=JSON.stringify([STOCK_FIT_REVISION,session,id,sourceSha,pose,placement,terrain.hex,terrain.width,terrain.radius,terrain.cell_m,maskSignature]);
  const identity={revision:STOCK_FIT_REVISION,session,id,sourceSha,pose,placement,maskCells:mask.length,maskSignature};
  if(cache.has(key)){
   const result=cache.get(key);cache.delete(key);cache.set(key,result);
   metrics.hits++;metrics[result.ok?'positiveHits':'negativeHits']++;
   return {admissible:true,key,identity,result,hit:true};
  }
  metrics.misses++;return {admissible:true,key,identity,result:null,hit:false};
 }
 function evaluate(token,node,terrain,mask){
  require(token?.admissible&&token.key&&token.identity,'fit identity absent');
  // Current eligibility is repeated at evaluation, even though synchronous
  // caller cannot yield between lookup/clone/evaluation.
  require(eligible(terrain,mask)&&supportSignature(mask)===token.identity.maskSignature,'fit mask changed before evaluate');
  const p=node?.position,expected=token.identity.pose.world;
  require(p&&[p.x,p.y,p.z].every((n,i)=>n===expected[i])&&node.rotation?.y===token.identity.placement.renderedYaw,'rendered stock root pose differs from exact fit identity');
  if(token.result)return token.result;
  metrics.tests++;
  const result={...fitRigidStock(node,terrain,mask),...token.identity};
  if(cache.size>=limit){cache.delete(cache.keys().next().value);metrics.evictions++;}
  cache.set(token.key,result);return result;
 }
 function clear(){cache.clear();}
 function read(){return {...metrics,size:cache.size,limit,revision:STOCK_FIT_REVISION};}
 return {lookup,evaluate,clear,read};
}
