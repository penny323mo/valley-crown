"""R22 exact fallback static bounds caching and live actor-owned retirement.
Only renderer CPU/resource ownership changes. Current native cell visibility
is checked at every snapshot. No geometry/PII/network/state mutation.
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R22 exact startup anchor "+str(s.count(a))+": "+a[:100])
    return s.replace(a,b,1)

MOD=r'''
// Cache only the world cell interval of directly cloned, unanimated native
// source statics. Root world matrix and grid scale must still match exactly.
// Re-check ALL current native footprint and visual-bound cells every call.
function exactMatrix(a,b){
 return a&&b&&a.length===16&&b.length===16&&a.every((x,i)=>Number.isFinite(x)&&x===b[i]);
}
// Content identity is cryptographically pinned; the digest is part of the
// HTTP cache key. Cached bytes MUST still pass byte length and SHA. Never
// reuse an older unversioned response or bypass source checks.
export function createR22PinnedAssetReader({fetcher,digest,getOrigin}){
 const proof={actualPinCacheEligibleRequests:0,actualPinCacheVerifiedReads:0,actualPinCacheVerifiedPayloadBytes:0,actualPinCacheFailures:0,actualPinCacheMode:"force-cache",actualPinCacheDigestQuery:true,measuredHttpCacheHits:null,measuredNetworkBytesSaved:null};
 return {
  async read(base,row){
   const u=new URL(row.file,base);
   if(u.origin!==getOrigin()||!Number.isSafeInteger(row.bytes)||row.bytes<1||!/^[a-f0-9]{64}$/.test(row.sha256))throw Error("HOLD invalid exact role asset pin "+row.file);
   u.searchParams.set("vc_asset_sha256",row.sha256);proof.actualPinCacheEligibleRequests++;
   try{
    const r=await fetcher(u,{cache:"force-cache",redirect:"error"});
    if(!r.ok)throw Error("HOLD missing actual asset "+row.file);
    const b=await r.arrayBuffer();
    if(b.byteLength!==row.bytes||await digest(b)!==row.sha256)throw Error("HOLD actual asset byte identity "+row.file);
    proof.actualPinCacheVerifiedReads++;proof.actualPinCacheVerifiedPayloadBytes+=b.byteLength;return b;
   }catch(e){proof.actualPinCacheFailures++;throw e;}
  },
  evidence(){return {...proof};}
 };
}
export function createR22StaticBounds(T,visible){
 const cache=new WeakMap(),proof={actualStaticWholeFootprintChecks:0,actualStaticBoxTraversals:0,actualStaticBoxTraversalReuses:0,actualStaticNativeBoundCellsChecked:0,actualStaticCurrentFootprintCheckedEverySnapshot:true,actualStaticSourceGeometryUnchanged:true};
 const requiredBox=new T.Box3();
 function measured(s,a,row,allowCache){
  const node=row.node,m=s.terrain.cell_m;
  let prior=allowCache?cache.get(node):null;
  // Updating only the root ancestry does not traverse unchanged children.
  node.updateWorldMatrix(true,false);
  const mat=node.matrixWorld.elements;
  if(prior&&prior.cellM===m&&exactMatrix(prior.matrix,mat)){proof.actualStaticBoxTraversalReuses++;return prior.range;}
  node.updateWorldMatrix(true,true);
  requiredBox.setFromObject(node);
  proof.actualStaticBoxTraversals++;
  const b=requiredBox;
  const range=b.isEmpty()?null:[Math.ceil(b.min.x/m-.5-1e-6),Math.floor(b.max.x/m+.5+1e-6),Math.ceil(b.min.z/m-.5-1e-6),Math.floor(b.max.z/m+.5+1e-6)];
  if(allowCache&&Number.isFinite(m)&&m>0&&mat.every(Number.isFinite)&&(!range||range.every(Number.isFinite)))cache.set(node,{matrix:mat.slice(),cellM:m,range});
  return range;
 }
 return {
  check(s,a,row){
   if(a.footprint?.length&&!a.footprint.every(c=>visible(s,c)))return false;
   proof.actualStaticWholeFootprintChecks++;
   const range=measured(s,a,row,row.r22ImmutableStatic===true&&!row.mixer);
   if(!range)return false;
   const [minX,maxX,minZ,maxZ]=range;
   for(let z=minZ;z<=maxZ;z++)for(let x=minX;x<=maxX;x++){
    proof.actualStaticNativeBoundCellsChecked++;
    if(!visible(s,[x,z]))return false;
   }
   return true;
  },
  evidence(){return {...proof};}
 };
}
function skeletons(root){
 const result=new Set();
 root.traverse(node=>{if(node.isSkinnedMesh===true&&node.skeleton)result.add(node.skeleton);});
 return result;
}
// Never dispose template/shared source skeletons, geometry, materials or
// textures here. The actual SkeletonUtils clone allocates per-actor skeletons.
export function createR22ActorRetirement(){
 const proof={actualRetiredOwnedActorClones:0,actualRetiredOwnedSkeletons:0,actualRetiredBoneTextures:0,actualRetiredBoneTexturePayloadBytes:0,actualUncachedActorMixers:0,actualSharedTemplateResourcesDisposedByActorRetirement:0,measuredGpuMemoryFreed:false};
 const owns=new WeakMap(),sourceSkeletons=new WeakMap();
 return {
  register(node,source){
   let template=sourceSkeletons.get(source);
   if(!template){template=skeletons(source);sourceSkeletons.set(source,template);}
   const isolated=[...skeletons(node)].filter(s=>!template.has(s));
   // A source bone reference would indicate incorrect clone ownership.
   const sourceBones=new Set([...template].flatMap(s=>s.bones));
   const independent=isolated.filter(s=>s.bones.every(b=>!b||!sourceBones.has(b)));
   owns.set(node,independent);
  },
  retire(row){
   const {node,mixer}=row,owned=owns.get(node);
   if(!owned)return false;
   owns.delete(node);
   if(mixer){mixer.stopAllAction();mixer.uncacheRoot(node);proof.actualUncachedActorMixers++;}
   proof.actualRetiredOwnedActorClones++;
   for(const skeleton of owned){
    const tex=skeleton.boneTexture;
    if(tex){proof.actualRetiredBoneTextures++;proof.actualRetiredBoneTexturePayloadBytes+=tex.image?.data?.byteLength??0;}
    skeleton.dispose();proof.actualRetiredOwnedSkeletons++;
   }
   return true;
  },
  evidence(){return {...proof};}
 };
}
'''
def transform_scene(s):
    s=once(s,'import {createR21ShoreUpdater} from "./compatibility-r21-sparse-shore.mjs";','import {createR21ShoreUpdater} from "./compatibility-r21-sparse-shore.mjs";\nimport {createR22StaticBounds,createR22ActorRetirement,createR22PinnedAssetReader} from "./compatibility-r22-live-resource-ownership.mjs";')
    # Keep exact length/SHA source authority, but immutable same-origin URLs
    # now include the SHA itself, allowing browser HTTP cache reuse.
    s=once(s,'''async function pinned(base,row){
 const u=new URL(row.file,base);if(u.origin!==location.origin)throw Error("HOLD external role asset");
 const r=await fetch(u,{cache:"no-store"});if(!r.ok)throw Error("HOLD missing actual asset "+row.file);
 const b=await r.arrayBuffer();if(b.byteLength!==row.bytes||await digest(b)!==row.sha256)throw Error("HOLD actual asset byte identity "+row.file);return b;
}''','const r22PinnedAssetReader=createR22PinnedAssetReader({fetcher:(u,o)=>fetch(u,o),digest,getOrigin:()=>location.origin});\nasync function pinned(base,row){return r22PinnedAssetReader.read(base,row);}')
    # Replace only the exact helper; no change to native visible predicate.
    start=s.index('function wholeStaticCurrent(s,a,row){')
    end=s.index('\nasync function bitmapTexture',start)
    old=s[start:end]
    expected='''function wholeStaticCurrent(s,a,row){
 if(a.footprint?.length&&!a.footprint.every(c=>visible(s,c)))return false;
 row.node.updateWorldMatrix(true,true);
 const b=new T.Box3().setFromObject(row.node),m=s.terrain.cell_m;
 if(b.isEmpty())return false;
 for(let z=Math.ceil(b.min.z/m-.5-1e-6);z<=Math.floor(b.max.z/m+.5+1e-6);z++)for(let x=Math.ceil(b.min.x/m-.5-1e-6);x<=Math.floor(b.max.x/m+.5+1e-6);x++)if(!visible(s,[x,z]))return false;
 return true;
}'''
    if old!=expected: raise ValueError("R22 exact static check source changed")
    s=once(s,expected,'')
    s=once(s,'const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T);','const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T);\n const r22StaticBounds=createR22StaticBounds(T,visible),r22ActorRetirement=createR22ActorRetirement();')
    s=once(s,'const row={node,key,mixer,clips,playing:null,previous:null,template:t.row,unitDetail:t.unitDetail,nativeExactCurrentClip:false,nativeFallbackPaused:false};live.set(id,row);return row;','const row={node,key,mixer,clips,playing:null,previous:null,template:t.row,unitDetail:t.unitDetail,nativeExactCurrentClip:false,nativeFallbackPaused:false,r22ImmutableStatic:t.row.category==="static"&&!mixer};if(t.row.category==="actor")r22ActorRetirement.register(node,t.scene);live.set(id,row);return row;')
    s=once(s,'function discard(id){const g=live.get(id);if(!g)return;g.mixer?.stopAllAction();g.mounted?.dispose();g.constructionStage?.dispose();g.node.removeFromParent();live.delete(id);}', 'function discard(id){const g=live.get(id);if(!g)return;if(!r22ActorRetirement.retire(g))g.mixer?.stopAllAction();g.mounted?.dispose();g.constructionStage?.dispose();g.node.removeFromParent();live.delete(id);}')
    s=once(s,'if(!wholeStaticCurrent(s,a,row))','if(!r22StaticBounds.check(s,a,row))')
    s=once(s,'lastEvidence={actualR15Selection:r15Selected,','lastEvidence={actualR22PinnedAssetCache:r22PinnedAssetReader.evidence(),actualR22StaticBounds:r22StaticBounds.evidence(),actualR22ActorRetirement:r22ActorRetirement.evidence(),actualR15Selection:r15Selected,')
    return s
def overlay(p):
    return {'runtime/compatibility-r22-live-resource-ownership.mjs':MOD.encode()}
