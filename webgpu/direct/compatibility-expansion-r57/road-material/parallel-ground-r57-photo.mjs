/** R53 parallel meadow/road grade. Presentation only: retain exact native
 * current-road reservation, fog and known axial fan; no simulated terrain,
 * road extension, height, mesh, new material, texture, sampler or draw group.
 * The source photos remain the already-pinned meadow/earth and normal maps.
 */
import {cellIndex} from './actual-topology.mjs';
import {SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL} from './compatibility-parallel-authority-r46.mjs';

export const R53_PARALLEL_GROUND='r53-native-road-feather-and-world-warp/1';
const near=[[0,1],[1,0],[1,-1],[0,-1],[-1,0],[-1,1]];
// Polygon order from actual-topology: top,+x top,+x bottom,bottom,-x bottom,-x top.
const cornerNeighbors=[[0,5],[1,0],[1,2],[3,2],[4,3],[4,5]];
const clamp=(x,lo=0,hi=1)=>Math.max(lo,Math.min(hi,x));
const mix=(a,b,t)=>a+(b-a)*t, smooth=x=>x*x*(3-2*x);
const need=(v,m)=>{if(!v)throw Error('HOLD_R53_PARALLEL_GROUND '+m)};
function hash(i,j,s){
 let t=Math.imul(i|0,0x45d9f3b)^Math.imul(j|0,0x19660d)^Math.imul(s,0x27d4eb2d);
 t=Math.imul(t^(t>>>16),0x85ebca6b);return ((t^(t>>>13))>>>0)/4294967295;
}
function noise(x,z,s){
 const i=Math.floor(x),j=Math.floor(z),f=smooth(x-i),g=smooth(z-j);
 return mix(mix(hash(i,j,s),hash(i+1,j,s),f),mix(hash(i,j+1,s),hash(i+1,j+1,s),f),g);
}
// UV of a single existing photo layer (and its existing normal map): smooth
// bounded world-coordinate displacement, no tile IDs or random island seams.
// Rotated axes + differing scales + two independent waves resist visible repeats.
// The norm of the summed displacement derivatives is bounded below base
// singular value, avoiding foldover even at negative or distant world coords.
export function groundUvR53(x,z){
 const u=.906307787*x-.422618262*z,v=.422618262*x+.906307787*z;
 return [.235*u+.19*Math.sin(v*.34),.251*v+.17*Math.sin(u*.29+v*.13)];
}
// Broad nonperiodic meadow/short-turf modulation over the existing R41
// multiple-scale fields; not height, terrain or collision. Same exact world position gives the same plain pigment even
// at a road boundary; current/explored material grouping stays authoritative.
function meadowField(x,z){
 const u=.762*x-.648*z,v=.648*x+.762*z;
 return noise(u*.067+7.2,v*.067-4.3,53);
}
export function meadowMultipliersR53(x,z){
 const field=meadowField(x,z),dry=smooth(clamp((field-.16)/.68)),value=.95+field*.10;
 return [mix(.82,1.19,dry)*value,mix(.94,1.07,dry)*value,mix(1.10,.92,dry)*value];
}
// Scene-local bounded cache of appearance-only world coordinates and gains.
// Never caches road, terrain code, fog, native entities, height or color after
// road/contact grading. Exact fan index maps to stable native world position.
export const R53_APPEARANCE_CACHE_MAX_CELLS=12288;
export function createParallelGroundAppearanceCacheR53(capacity=R53_APPEARANCE_CACHE_MAX_CELLS){
  need(Number.isSafeInteger(capacity)&&capacity>0&&capacity<=R53_APPEARANCE_CACHE_MAX_CELLS,'bounded appearance cache capacity');
  const W=337,STRIDE=7*5;let slots=null,data=null,session=null,used=0;
  function clear(){if(slots)slots.fill(0);used=0;session=null;}
  function prepare(s,index,position,first){
   if(session!==s){clear();session=s;}
   if(!slots){slots=new Int32Array(W*W);data=new Float32Array(capacity*STRIDE);}
   const hit=slots[index];if(hit!==0)return {offset:(hit-1)*STRIDE,reused:true};
   if(used===capacity)return {offset:-1,reused:false};
   const slot=used++,offset=slot*STRIDE;
   for(let j=0;j<7;j++){
    const i=(first+j)*3,x=position[i],z=position[i+2],o=offset+j*5;
    const u=.906307787*x-.422618262*z,v=.422618262*x+.906307787*z;
    data[o]=.235*u+.19*Math.sin(v*.34);data[o+1]=.251*v+.17*Math.sin(u*.29+v*.13);
    const field=meadowField(x,z),dry=smooth(clamp((field-.16)/.68)),value=.95+field*.10;
    data[o+2]=mix(.82,1.19,dry)*value;data[o+3]=mix(.94,1.07,dry)*value;data[o+4]=mix(1.10,.92,dry)*value;
   }
   slots[index]=slot+1;return {offset,reused:false};
  }
  return {prepare,clear,get data(){return data;},read(){return {capacity,cachedCells:used,allocatedBytes:(slots?.byteLength??0)+(data?.byteLength??0),maximumBytes:W*W*4+capacity*STRIDE*4,onlyPureUvAndMeadowGains:true};}};
 }
function roadTone(x,z){
 const mottled=noise(x*.274+3.1,z*.274-5.9,11),grain=noise((x+z)*.82,(z-x)*.82,37);
 return .87+.16*mottled+.07*grain;
}
function exactRoad(a,q,r){
 const i=cellIndex(a.terrain,q,r);
 return i>=0&&a.road.bytes[i]===1&&!!a.terrain.current[i]&&!!a.terrain.explored[i]&&a.terrain.known[i]===1;
}
/** Blend in the existing native fan only. All boundary vertices shared with
 * any non-road or non-current cell have exactly zero road weight. A shared
 * interior corner of three current road cells gets the same full pigment
 * from all three; no painted hex boundary or inferred unseen lane.
 */
export function exactRoadWeightsR53(a,q,r){
 if(!exactRoad(a,q,r))return {weights:[0,0,0,0,0,0,0],neighborCount:0};
 const flags=near.map(([dq,dr])=>exactRoad(a,q+dq,r+dr)),n=flags.filter(Boolean).length;
 const center=.56+.42*n/6;
 return {weights:[center,...cornerNeighbors.map(([j,k])=>flags[j]&&flags[k]?1:0)],neighborCount:n};
}
/** Mutates only already-owned new fan UV buffer and colors, never native
 * source arrays, position/index/normal, cell identities, groups or assets. */
export function gradeParallelGroundR53(a,g,base,appearanceCache=null,roadPhoto=false){
 need(a?.active&&a.proof?.profile===SIX_PROFILE&&a.proof.geometry===SIX_GEOMETRY&&a.proof.model===SIX_MODEL
  &&a.proof.saveMode==='fresh_only_codec_unqualified'&&a.proof.currentOnlyEntities===true&&a.proof.nativeMutation===false,
  'exact active native parallel profile');
 const t=a.terrain,{radius:R,width:W,known,current,explored}=t,n=g.position.length/3;
 need(t.hex===true&&R===168&&W===337&&Math.abs(t.cell_m-.85)<1e-6&&known.length===W*W&&current.length===W*W&&explored.length===W*W&&a.road.bytes.length===W*W,'exact axial current/known road dimensions');
 need(g.hex===true&&n===t.knownCells*7&&g.index.length===t.knownCells*18&&g.vcCell.length===n*2&&g.uv.length===n*2&&base.colors.length===n*3&&g.triangles===t.knownCells*6,'exact native fan and buffer lengths');
 // Independently check every nonzero road byte before painting any vertex.
 // This is one bounded flat 113569-byte pass, no per-vertex map search.
 let count=0;for(let i=0;i<a.road.bytes.length;i++)if(a.road.bytes[i]!==0){
  need(a.road.bytes[i]===1&&current[i]&&explored[i]&&known[i]===1,'non-current/nonplain road');
  const q=i%W-R,r=Math.floor(i/W)-R;need(cellIndex(t,q,r)===i,'off-map road');count++;
 }
 need(count===a.road.count,'road byte closure');
 const roadPhotoWeights=roadPhoto?new Float32Array(n):null,target=roadPhoto?[.94,.93,.91]:[.79,.56,.39];
 let ridgeVertices=0,currentRidgeVertices=0,roadVertices=0,roadInteriorVertices=0,roadShoulderVertices=0,
  plainVertices=0,roadCells=0,fullNeighborRoadCells=0,uvWarpedVertices=0,mapReads=0,cachedAppearanceHits=0,newAppearanceCells=0,uncachedAppearanceCells=0;
 let range=[Infinity,-Infinity],pigmentRange=[[Infinity,-Infinity],[Infinity,-Infinity],[Infinity,-Infinity]];
 for(let first=0;first<n;first+=7){
  const q=g.vcCell[first*2],r=g.vcCell[first*2+1],at=cellIndex(t,q,r),code=known[at];
  need(at>=0&&explored[at]&&[1,2,3].includes(code),'unknown native fan');
  const road=a.road.bytes[at]===1,weights=road?exactRoadWeightsR53(a,q,r):null;
  if(road){roadCells++;mapReads+=7;if(weights.neighborCount===6)fullNeighborRoadCells++;}
  // Validate the exact native fan before allowing any cache write for it.
  for(let j=0;j<7;j++){
   const i=first+j,off=i*3,uoff=i*2;
   need(g.vcCell[uoff]===q&&g.vcCell[uoff+1]===r&&Number.isFinite(g.position[off])&&Number.isFinite(g.position[off+2])&&Number.isFinite(base.colors[off])&&Number.isFinite(base.colors[off+1])&&Number.isFinite(base.colors[off+2]),'exact native fan vertex');
  }
  let cacheOffset=-1,cacheData=null;
  if(code!==2){
   const c=appearanceCache?.prepare(a.session,at,g.position,first);
   if(c&&c.offset>=0){cacheOffset=c.offset;cacheData=appearanceCache.data;if(c.reused)cachedAppearanceHits++;else newAppearanceCells++;}
   else uncachedAppearanceCells++;
  }
  for(let j=0;j<7;j++){
   const i=first+j,off=i*3,uoff=i*2,x=g.position[off],z=g.position[off+2],o=cacheOffset+j*5;
   // Water has no photo sampler; retain its UV and color verbatim.
   if(code!==2){
    if(cacheData){g.uv[uoff]=cacheData[o];g.uv[uoff+1]=cacheData[o+1];}
    else {const u=.906307787*x-.422618262*z,v=.422618262*x+.906307787*z;g.uv[uoff]=.235*u+.19*Math.sin(v*.34);g.uv[uoff+1]=.251*v+.17*Math.sin(u*.29+v*.13);}
    uvWarpedVertices++;
   }
   if(code===3){
    // Same exact legacy blocked highland mineral grade. No fabricated height.
    const wave=.5+.5*Math.sin(x*.97+z*.35)*Math.sin(z*.77-x*.29),stone=.79+.12*wave;
    base.colors[off]*=stone*.94;base.colors[off+1]*=stone*.95;base.colors[off+2]*=stone*1.06;
    ridgeVertices++;if(current[at])currentRidgeVertices++;continue;
   }
   if(code!==1)continue;
   plainVertices++;
   if(cacheData){base.colors[off]*=cacheData[o+2];base.colors[off+1]*=cacheData[o+3];base.colors[off+2]*=cacheData[o+4];}
   else {
    const field=meadowField(x,z),dry=smooth(clamp((field-.16)/.68)),value=.95+field*.10;
    base.colors[off]*=Math.fround(mix(.82,1.19,dry)*value);base.colors[off+1]*=Math.fround(mix(.94,1.07,dry)*value);base.colors[off+2]*=Math.fround(mix(1.10,.92,dry)*value);
   }
   if(road){
    roadVertices++;const w=weights.weights[j];
    if(j>0&&w===0)roadShoulderVertices++;
    else if(w===1)roadInteriorVertices++;
    if(w>0){
     const tone=roadTone(x,z);
     // HD path supplies its *own* earthy hues instead of orange-tinted meadow.
     if(roadPhotoWeights)roadPhotoWeights[i]=w;
     base.colors[off]=mix(base.colors[off],target[0]*tone,w);base.colors[off+1]=mix(base.colors[off+1],target[1]*tone,w);base.colors[off+2]=mix(base.colors[off+2],target[2]*tone,w);
     range[0]=Math.min(range[0],w);range[1]=Math.max(range[1],w);
    }
   }
   for(let k=0;k<3;k++){const s=pigmentRange[k],v=base.colors[off+k];s[0]=Math.min(s[0],v);s[1]=Math.max(s[1],v);}
  }
 }
 need(roadCells===a.road.count&&roadVertices===a.road.count*7&&ridgeVertices===a.road.highlands*7&&currentRidgeVertices===a.road.currentHighlands*7,'exact terrain grade totals');
 return {colors:base.colors,roadPhotoWeights,receipt:{...base.receipt,
  actualR46ParallelGround:{knownBlockedHighlandVertices:ridgeVertices,currentBlockedHighlandVertices:currentRidgeVertices,currentReservedRoadVertices:roadVertices,nativeHeightInvented:false,addedGeometry:0,addedDrawCalls:0,addedSamplers:0},
  actualR53ParallelGround:{
   profile:R53_PARALLEL_GROUND,nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,
   actualCurrentRoadCells:roadCells,currentRoadVertices:roadVertices,actualFeatheredBoundaryVertices:roadShoulderVertices,actualSharedInteriorRoadVertices:roadInteriorVertices,
   fullNeighborRoadCells,plainVertices,photoUvWarpVertices:uvWarpedVertices,roadWeightRange:roadCells?range:null,
   resultingPlainLinearPigmentRange:plainVertices?pigmentRange:null,boundedNeighborLookups:mapReads,
   exactNativeFanRetained:true,onlyCurrentReservedRoadPainted:true,nativeFogRetained:true,noNewRoadGeometry:true,
   existingPhotoAndNormalSamplerCountUnchanged:true,addedTriangles:0,addedMaterialGroups:0,addedDrawCalls:0,addedSamplers:0,
   physicalPerformanceUnmeasured:true,textureDomainChangedOnlyForKnownLand:true,oneNewBroadPigmentFieldOverExistingBase:true,twoUvWaveEvaluationsPerUncachedKnownLandVertex:true,
   appearanceCache:{cachedAppearanceHits,newAppearanceCells,uncachedAppearanceCells,...(appearanceCache?.read()??{disabled:true})}
  }}};
}
