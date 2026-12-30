#!/usr/bin/env python3
"""Exact R46 scene anchors; outputs only detached R47 module and source asset stage helper."""
from pathlib import Path
import argparse,hashlib,json,shutil
SOURCE='rebuild/art/frontier_donor/man-at-arms.glb'
SOURCE_SHA='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'
SOURCE_BLOB='10edac939d2c9e774ff12bc8bade1dd3d35c1166'
CREDITS='assets/licenses/art/frontier_donor/ASSET-CREDITS.txt'
CREDITS_SHA='398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3'
BASE='compatibility-six-scene-r46.mjs'
BASE_SHA='182d5ab79e62bb9d5347a5901f54798fc655e9dd47309af3b34a636d6fca0f2a'
SPEAR_SHA='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('missing/non-unique exact anchor '+a[:140])
    return s.replace(a,b,1)
def transform_scene(s):
    s=once(s,"import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';","import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';\nimport {loadSixStoneHelm,disposeSixStoneHelm,prepareStoneSpearTemplate,eligibleNativeStoneSpear,nativeHelmWitness} from './compatibility-six-stone-helm-r47.mjs';")
    s=once(s,"const live=new Map();let lastGround","const live=new Map(),helmPoseFaults=new Set();let lastGround")
    s=once(s,"disposeValue(t,key){if(key==='stock:ore-outcrop-r46')","disposeValue(t,key){if(key==='actor:stone-helm-r47'){disposeSixStoneHelm(t);return;}if(key==='stock:ore-outcrop-r46')")
    s=once(s,"function resetWorld(){clearNodes();contactGrade.clear();","function resetWorld(){clearNodes();helmPoseFaults.clear();contactGrade.clear();")
    s=once(s," function draw(a){",""" function applyActorPose(q,t,r){
  if(!q.mixer)return false;const c=actorClip(t,r);if(!c){q.mixer.stopAllAction();q.playing=null;return false;}
  if(q.playing!==c.name){q.mixer.stopAllAction();q.mixer.clipAction(c).play();q.playing=c.name;}q.mixer.setTime(r.visual.phase);return true;
 }
 function draw(a){""")
    s=once(s,"oreProof=null,oreCandidateStatus=null;","oreProof=null,oreCandidateStatus=null,actorBase=null,helmVariant=null,helmProof=null,helmCandidateStatus=null;")
    old="     k='actor:'+r.kind+':'+r.team;need(allowed.has(k),'no exact audited actor source');t=request(k,()=>acquire(k));assetSha=t.row.sha256;triangles=t.triangles;"
    new=old+'''
     // Preserve the exact old body rig and native clips. Only one actual
     // licensed rigid Head attachment can change. Never substitute a role.
     if(k==='actor:spear:0'){
      actorBase=t;
      if(helmPoseFaults.has(id))helmCandidateStatus='R47_PREVIOUS_NATIVE_POSE_WITNESS_FALLBACK';
      else if(!eligibleNativeStoneSpear(a,r,t))helmCandidateStatus='R47_EXACT_NATIVE_ROLE_CLIP_UNQUALIFIED';
      else{
       const c=pool.request('actor:stone-helm-r47',()=>loadSixStoneHelm({T,GLTFLoader,assetBase,pinned}));helmCandidateStatus=c.state;
       if(c.state==='ready'){
        if(c.value.variantError)helmCandidateStatus='R47_SOURCE_FIT_RETAINED_BASELINE:'+c.value.variantError;
        else try{helmVariant=prepareStoneSpearTemplate({T,base:t,donor:c.value,cloneSkeleton});t=helmVariant;triangles=t.triangles;helmCandidateStatus='R47_EXACT_SOURCE_HELM_PREPARED';}
        catch(e){c.value.variantError=String(e);helmCandidateStatus='R47_SOURCE_FIT_RETAINED_BASELINE:'+c.value.variantError;}
       }
      }
     }'''
    s=once(s,old,new)
    s=once(s,"(oreProof?':'+oreProof.maskCells:''):k;","(oreProof?':'+oreProof.maskCells:''):helmVariant?k+':r47-authored-helm':k;")
    old="    let pose=false;\n    if(q.mixer){const c=actorClip(t,r);if(c){if(q.playing!==c.name){q.mixer.stopAllAction();q.mixer.clipAction(c).play();q.playing=c.name;}q.mixer.setTime(r.visual.phase);pose=true;}else{q.mixer.stopAllAction();q.playing=null;}}"
    new="""    let pose=applyActorPose(q,t,r);
    if(helmVariant){
     helmProof=nativeHelmWitness(q.node,q.mixer,r,helmVariant,pose,q.playing);
     if(!helmProof){
      // No changed helmet without exact current native animation witness.
      // Retain the original actor immediately, do not omit this native unit.
      helmCandidateStatus='R47_NATIVE_POSE_WITNESS_RETAINED_BASELINE';
      if(helmPoseFaults.size<512)helmPoseFaults.add(id);
      q.mixer?.stopAllAction();q.node.removeFromParent();live.delete(id);helmVariant=null;t=actorBase;triangles=t.triangles;
      const n=cloneSkeleton(t.source);q={node:n,key:k,mixer:t.animations.length?new T.AnimationMixer(n):null};group.add(n);live.set(id,q);
      q.node.position.fromArray(r.world);q.node.rotation.y=finite(r.yaw)?r.yaw:0;pose=applyActorPose(q,t,r);
     }
    }"""
    s=once(s,old,new)
    s=once(s,"...(oreCandidateStatus?{oreCandidateStatus}:{})});","...(oreCandidateStatus?{oreCandidateStatus}:{}),...(helmProof?{actualR47SixStoneSpearHelm:helmProof}:{}),...(helmCandidateStatus?{helmCandidateStatus}:{})});")
    s=once(s,"actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt","actualR47SixStoneSpearHelm:{actualAdmittedActorIds:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>({id:row.id,...row.actualR47SixStoneSpearHelm})),fallbackActorStatuses:rend.filter(row=>row.key==='actor:spear:0'&&!row.actualR47SixStoneSpearHelm).map(row=>({id:row.id,status:row.helmCandidateStatus??'baseline'})),actualAddedTriangles:rend.reduce((n,row)=>n+(row.actualR47SixStoneSpearHelm?.addedTriangles??0),0),actualDrawCallsNotMeasured:true},actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt")
    return s
def stage_asset(package,src):
    package,src=Path(package),Path(src)
    assert src.stat().st_size==1255176 and sha(src)==SOURCE_SHA
    assert sha(package/CREDITS)==CREDITS_SHA
    assert sha(package/'assets/roles/spear-team0.glb')==SPEAR_SHA
    dest=package/'assets/roles/donor-man-at-arms.glb';assert not dest.exists(),'never overwrite existing source'
    shutil.copyfile(src,dest);assert sha(dest)==SOURCE_SHA
    return {'path':str(dest.relative_to(package)),'sha256':SOURCE_SHA,'bytes':1255176,'inheritedCreditsSHA':CREDITS_SHA,'oldBodySHA':SPEAR_SHA}
def detached(base,out):
    base,out=Path(base),Path(out);out.mkdir(parents=True,exist_ok=True)
    f=base/'runtime'/BASE;assert sha(f)==BASE_SHA
    dest=out/BASE.replace('-r46.mjs','-r47.mjs');dest.write_text(transform_scene(f.read_text()))
    own=Path(__file__).with_name('compatibility-six-stone-helm-r47.mjs');shutil.copyfile(own,out/own.name)
    return {p.name:sha(p) for p in [dest,out/own.name]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args();print(json.dumps(detached(a.base,a.out),indent=2))
