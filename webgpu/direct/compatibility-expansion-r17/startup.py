"""R17 exact incremental presentation fog raster, no visual/native-state changes.

Dirty regions reflect only real current/known authority changes; a changed
cell can affect bounded nearest-opposite distance up to sqrt(15) cells away.
Large/scattered changes fall back to the original exact full raster. Existing
shader, geometry, camera, draw submissions and simulation stay unchanged.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R17 startup anchor count {s.count(a)}: {a[:100]}')
    return s.replace(a,b,1)

RASTER=r'''/** Exact incremental 4P neutral fog raster. The full reference path is passed
 * by the existing validated atmosphere module; no native state is altered.
 */
const N=257,S=N*N;
const offsets=Object.freeze(Array.from({length:49},(_,i)=>[i%7-3,Math.floor(i/7)-3]).map(([dx,dz])=>[dx,dz,dx*dx+dz*dz]).filter(([, ,d])=>d>0&&d<16).sort((a,b)=>a[2]-b[2]));
const db=Uint8Array.from({length:17},(_,d)=>Math.round(255*Math.min(3,Math.max(0,Math.sqrt(d)-.5))/3));
function nearest(mask,x,z,v,edge){
 for(const [dx,dz,d2] of offsets){const xx=x+dx,zz=z+dz;if(xx<0||xx>=N||zz<0||zz>=N){if(edge)return db[d2];continue;}if(mask[zz*N+xx]===v)return db[d2];}
 return db[16];
}
export function createR17IncrementalFogRaster(full){
 if(typeof full!=="function")throw Error("exact original fog raster required");
 let previousKnown=new Uint8Array(S),previousCurrent=new Uint8Array(S),knownWork=new Uint8Array(S),currentWork=new Uint8Array(S),priorSession=null,initialized=false,priorBytes=null;
 const changed=new Uint32Array(S),dirty=new Uint32Array(S),flags=new Uint8Array(S);
 let stats={actualR17FogRecomputedTexels:S,actualR17FogDirtyAuthorityCells:0,actualR17FogExactIncremental:false,actualR17FogFullFallback:true};
 const requireSource=(t,bytes)=>{if(t.hex||t.width!==N||t.radius!==128||!(Math.abs(t.cell_m-.85)<1e-6)||![t.explored,t.current,t.known].every(q=>q?.length===S)||!(bytes instanceof Uint8Array)||bytes.length!==S*4)throw Error("exact actual fog source");};
 function update(t,bytes,session){
  requireSource(t,bytes);
  // Scan exactly the same source cells as original actualMask. Fail before
  // mutating either output or cached authority if any new cell is invalid.
  let knownCount=0,currentCount=0,changedCount=0;
  for(let i=0;i<S;i++){
   const k=t.known[i],known=t.explored[i]>0&&(k===1||k===2||k===3)?1:0,cur=t.current[i]>0?1:0;
   if(cur&&!known)throw Error("bad actual current authority");
   knownWork[i]=known;currentWork[i]=cur;knownCount+=known;currentCount+=cur;
   if(known!==previousKnown[i]||cur!==previousCurrent[i])changed[changedCount++]=i;
  }
  const result={knownCount,currentCount,unknownCount:S-knownCount};
  const fallback=()=>{const r=full(t,bytes);if(r.knownCount!==knownCount||r.currentCount!==currentCount||r.unknownCount!==S-knownCount)throw Error("exact fog fallback totals mismatch");stats={actualR17FogRecomputedTexels:S,actualR17FogDirtyAuthorityCells:changedCount,actualR17FogExactIncremental:false,actualR17FogFullFallback:true};};
  if(!initialized||priorSession!==session||priorBytes!==bytes||changedCount>2200){fallback();}
  else{
   flags.fill(0);let n=0;
   // Include center (R/G authority changes), and every valid offset whose
   // squared distance <16. Original distance radius has no larger influence.
   for(let j=0;j<changedCount&&n<=S/3;j++){
    const i=changed[j],x=i%N,z=(i/N)|0;
    if(!flags[i]){flags[i]=1;dirty[n++]=i;}
    for(const [dx,dz] of offsets){const xx=x+dx,zz=z+dz;if(xx<0||xx>=N||zz<0||zz>=N)continue;const q=zz*N+xx;if(!flags[q]){flags[q]=1;dirty[n++]=q;}}
   }
   if(n>S/3){fallback();}
   else{
    for(let j=0;j<n;j++){
     const i=dirty[j],x=i%N,z=(i/N)|0,b=i*4,k=knownWork[i],c=currentWork[i];
     bytes[b]=k*255;bytes[b+1]=c*255;
     // Known inward distance treats out-of-map as unknown. Unknown outward
     // distance cannot use out-of-map as known. Both match original exactly.
     bytes[b+2]=k?nearest(knownWork,x,z,0,true):nearest(knownWork,x,z,1,false);
     bytes[b+3]=c?nearest(currentWork,x,z,0,true):0;
    }
    stats={actualR17FogRecomputedTexels:n,actualR17FogDirtyAuthorityCells:changedCount,actualR17FogExactIncremental:true,actualR17FogFullFallback:false};
   }
  }
  [previousKnown,knownWork]=[knownWork,previousKnown];[previousCurrent,currentWork]=[currentWork,previousCurrent];
  initialized=true;priorSession=session;priorBytes=bytes;
  return result;
 }
 return {update,evidence:()=>({...stats,actualR17FogTotalTexels:S,actualR17FogNativeAuthorityScan:true,actualR17FogNoNativeMutation:true,actualR17FogSameRasterShader:true})};
}
'''

def transform_scene(s):
    return once(s,'./compatibility-r12-atmosphere-exact.mjs','./compatibility-r17-atmosphere-incremental.mjs')

def atmosphere(s):
    s=once(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {createR17IncrementalFogRaster} from './compatibility-r17-fog-raster.mjs';")
    s=once(s,'let lastSession=null,lastKey=null,counts=null;','let lastSession=null,lastKey=null,counts=null;const raster=createR17IncrementalFogRaster(actualMask);')
    s=once(s,'counts=actualMask(s.terrain,b);','counts=raster.update(s.terrain,b,s.session);')
    s=once(s,"changed,ground_only:true,actualR5Atmosphere:","changed,ground_only:true,actualR17FogRaster:raster.evidence(),actualR5Atmosphere:")
    return s

def overlay(p):
    p=Path(p)
    return {
      'runtime/compatibility-r17-fog-raster.mjs':RASTER.encode(),
      'runtime/compatibility-r17-atmosphere-incremental.mjs':atmosphere((p/'runtime/compatibility-r12-atmosphere-exact.mjs').read_text()).encode(),
    }

WOOD_CACHE=r'''/** Native-authorized grove geometry memoization; geometry only, never
 * native visibility/capacity/identity authority. Caller validates current row
 * and re-applies the live camera/budget gates before each retain().
 */
export function createR17WoodGeometryCache(){
 let prior=new Map(),retained=new Map(),batch=[],previousBatch=null,computed=0,reused=0,frameComputed=0,frameReused=0;
 function begin(){retained=new Map();batch=[];frameComputed=0;frameReused=0;}
 function get(row,t,small,build){
  const key=JSON.stringify([row.id,row.cell,row.world,row.cells,t.cell_m,small]);
  const match=prior.get(row.id);
  if(match?.key===key){reused++;frameReused++;return match;}
  const plan=build();if(!plan)return null;
  computed++;frameComputed++;return {key,plan};
 }
 function retain(row,entry){retained.set(row.id,entry);batch.push(entry.key);}
 function finish(){
  const same=previousBatch!==null&&previousBatch.length===batch.length&&batch.every((key,i)=>key===previousBatch[i]);
  prior=retained;previousBatch=batch;
  return {same,actualR17GrovePlanComputes:computed,actualR17GrovePlanReuses:reused,actualR17GroveFrameComputes:frameComputed,actualR17GroveFrameReuses:frameReused,actualR17ExactGeometryBatchReuse:same,actualR17RetainedOnlyRenderedPlans:prior.size,actualR17EveryRowAuthorityRevalidated:true};
 }
 function reset(){prior.clear();retained.clear();batch=[];previousBatch=null;}
 return {begin,get,retain,finish,reset};
}
'''

def wood(s):
    s=once(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {createR17WoodGeometryCache} from './compatibility-r17-woodland-cache.mjs';")
    s=once(s,'const clear=()=>{prior=null;for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};','const r17Cache=createR17WoodGeometryCache();const clear=()=>{prior=null;r17Cache.reset();for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};')
    s=once(s,'clear();rebatches++;const rendered=[],held=[],seen=new Set();','prior=null;r17Cache.begin();const frameGeometry=[];const rendered=[],held=[],seen=new Set();')
    s=once(s,'const p=small?planSmallCurrentGrove(row,s.terrain):composition==="five-canopy"?(planCanopy(row,s.terrain)??plan(row,s.terrain)):plan(row,s.terrain);if(!p)throw Error(\'no full-mask mature tree layout\');','const cached=r17Cache.get(row,s.terrain,small,()=>small?planSmallCurrentGrove(row,s.terrain):composition==="five-canopy"?(planCanopy(row,s.terrain)??plan(row,s.terrain)):plan(row,s.terrain));const p=cached?.plan;if(!p)throw Error(\'no full-mask mature tree layout\');')
    s=once(s,'canopySourceTriangles+=tris;for(const u of p)append(u);rendered.push','canopySourceTriangles+=tris;r17Cache.retain(row,cached);frameGeometry.push(p);rendered.push')
    s=once(s,'for(const t of proto.values())for(const p of t.pieces)p.instance.instanceMatrix.needsUpdate=true;last={','const woodGeometry=r17Cache.finish();if(!woodGeometry.same){rebatches++;for(const t of proto.values())for(const p of t.pieces)p.instance.count=0;for(const p of frameGeometry)for(const u of p)append(u);for(const t of proto.values())for(const p of t.pieces)p.instance.instanceMatrix.needsUpdate=true;}last={actualR17WoodGeometry:woodGeometry,')
    s=once(s,'actualR11StaticWoodsCache:{exactAuthorityInputsReused:false,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:true}','actualR11StaticWoodsCache:{exactAuthorityInputsReused:false,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:!woodGeometry.same}')
    return s

# Keep the exact original scene contract; independently alter two imports.
_fog_scene=transform_scene
def transform_scene(s):
    return once(_fog_scene(s),'./compatibility-r16-woodland-ecology.mjs','./compatibility-r17-woodland-cached.mjs')

_fog_overlay=overlay
def overlay(p):
    p=Path(p)
    return {**_fog_overlay(p),
      'runtime/compatibility-r17-woodland-cache.mjs':WOOD_CACHE.encode(),
      'runtime/compatibility-r17-woodland-cached.mjs':wood((p/'runtime/compatibility-r16-woodland-ecology.mjs').read_text()).encode(),
    }
