#!/usr/bin/env python3
"""Pure exact anchors and own detached outputs. Never mutate active package by default."""
from pathlib import Path
import argparse,hashlib,json,shutil
SRC='rebuild/art/landscape/photo-ore-cluster.glb'
SRC_SHA='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'
SRC_BLOB='4c375e626ac029374f0cf336f11ee839c1e5e9c5'
CREDITS='assets/ash/notices/art__LANDSCAPE-CREDITS.md'
CREDITS_SHA='36171f6a2d85df8ed0dbcdb9d6659de57e18ec48e41b39c933e4edccc259d7d3'
PIN={'compatibility-six-scene-r45.mjs':'734d39912d8bcd710e85584f862cf9e91742116e6666ba5184a6d561ff6ce0d1',
     'compatibility-six-contact-r44.mjs':'37b3a6ce3e6a67c4ca35fc063252696b10dd7442cab7321d7153239dfe09fa5c',
     'compatibility-six-resource-pigment-r44.mjs':'15d6ed443fd81de4f075742d0b4922eee13c13bd1b15268f711efbec57b41b6f'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('non-unique exact anchor '+a[:160])
    return s.replace(a,b,1)
def transform_scene(s):
    s=once(s,"import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';","import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';\nimport {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';\nimport {loadSixOreOutcrop,disposeSixOreOutcrop,qualifySixOreOutcrop} from './compatibility-six-ore-outcrop-r46.mjs';")
    s=once(s,"from './compatibility-six-contact-r44.mjs'","from './compatibility-six-contact-r46.mjs'")
    s=once(s,"disposeValue(t,key){if(key==='settlement:keep-court-r45')","disposeValue(t,key){if(key==='stock:ore-outcrop-r46'){disposeSixOreOutcrop(t);return;}if(key==='settlement:keep-court-r45')")
    s=once(s,"courtCandidateStatus=null;","courtCandidateStatus=null,oreProof=null,oreCandidateStatus=null;")
    old="     mask=a.masks.get(id);if(!mask)throw Error('missing complete current stock mask');k='stock:'+r.kind;need(allowed.has(k),'no exact audited stock source');t=request(k,()=>acquire(k));assetSha=t.row.sha256;triangles=t.triangles;"
    new=old+'''
     // Inherited source remains while exact known ore asset loads or fails.
     // New variant is admitted only against the exact live native stock mask.
     if(r.kind===2&&[7,19].includes(mask.length)){
      const c=pool.request('stock:ore-outcrop-r46',()=>loadSixOreOutcrop({T,GLTFLoader,assetBase,pinned,mergeGeometries}));
      oreCandidateStatus=c.state;
      if(c.state==='ready'){
       try{
        const f=qualifySixOreOutcrop({a,r,id,mask,t:c.value,stockFitCache,current});
        oreCandidateStatus=f.status;
        if(f.ok){t=f.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;oreProof=t.proof;}
       }catch(e){oreCandidateStatus='R46_ORE_FIT_RETAINED_BASELINE';}
      }
     }'''
    s=once(s,old,new)
    s=once(s,"const modelKey=kind==='keeps'?k+':'+assetSha:k;","const modelKey=kind==='keeps'?k+':'+assetSha:kind==='stocks'?k+':'+assetSha+(oreProof?':'+oreProof.maskCells:''):k;")
    s=once(s,"...(courtCandidateStatus?{courtCandidateStatus}:{})});","...(courtCandidateStatus?{courtCandidateStatus}:{}),...(oreProof?{actualR46SixOreOutcrop:oreProof}:{}),...(oreCandidateStatus?{oreCandidateStatus}:{})});")
    s=once(s,"actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt","actualR46SixOreOutcrop:{actualAdmittedStockIds:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>({id:row.id,...row.actualR46SixOreOutcrop,fit:row.stockFit})),fallbackStockStatuses:rend.filter(row=>row.key==='stock:2'&&!row.actualR46SixOreOutcrop).map(row=>({id:row.id,status:row.oreCandidateStatus??'baseline'})),actualAddedTriangles:rend.reduce((n,row)=>n+(row.actualR46SixOreOutcrop?.addedTriangles??0),0),actualDrawCallsNotMeasured:true},actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt")
    s=once(s,"rend.filter(row=>!row.actualR45SixKeepCourt).map(row=>row.key)","rend.filter(row=>!row.actualR45SixKeepCourt&&!row.actualR46SixOreOutcrop).map(row=>row.key)")
    return s
def transform_pigment(s):
    s=once(s,"export const SIX_RESOURCE_GROUND_PROFILE=","import {exactOreGroundSource} from './compatibility-six-ore-outcrop-r46.mjs';\nexport const SIX_RESOURCE_GROUND_PROFILE=")
    s=once(s,"grades=new Map(),admitted=[],byType=","grades=new Map(),admitted=[],oreAdmitted=[],byType=")
    s=once(s,"const pin=STOCKS[row.key],native=ids.get(row.id),mask=a.masks.get(row.id);","const pin=STOCKS[row.key],native=ids.get(row.id),mask=a.masks.get(row.id);\n  const oreSource=exactOreGroundSource(row,native,mask,a.session);")
    s=once(s,"row.assetSha!==pin.sha||","(row.assetSha!==pin.sha&&!oreSource)||")
    s=once(s,"admitted.push(row.id);","admitted.push(row.id);if(oreSource)oreAdmitted.push(row.id);")
    s=once(s,"actualAdmittedStockIds:admitted,","actualAdmittedStockIds:admitted,actualR46OreOutcropAdmittedIds:oreAdmitted,")
    return s
def transform_contact(s):
    s=once(s,"from './compatibility-six-resource-pigment-r44.mjs'","from './compatibility-six-resource-pigment-r46.mjs'")
    return once(s,"row.id,row.key,row.assetSha,row.actualWorld,node.rotation.y","row.id,row.key,row.assetSha,row.actualWorld,node.rotation.y,row.actualR46SixOreOutcrop?.maskCells??null")
def stage_asset(package,src):
    package=Path(package);src=Path(src)
    assert src.stat().st_size==250652 and sha(src)==SRC_SHA
    assert sha(package/CREDITS)==CREDITS_SHA
    dest=package/'assets/landscape/photo-ore-cluster.glb'
    dest.parent.mkdir(parents=True,exist_ok=True)
    assert not dest.exists(),'refuse overwrite candidate stage source'
    shutil.copyfile(src,dest);assert sha(dest)==SRC_SHA
    return {'path':str(dest.relative_to(package)),'sha256':SRC_SHA,'bytes':250652,'inheritedCreditsSHA':CREDITS_SHA}
def detached(base,out):
    base=Path(base);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    results={}
    for name,fun in [('compatibility-six-scene-r45.mjs',transform_scene),('compatibility-six-contact-r44.mjs',transform_contact),('compatibility-six-resource-pigment-r44.mjs',transform_pigment)]:
        f=base/'runtime'/name;assert sha(f)==PIN[name],name
        dest=out/name.replace('-r45.mjs','-r46.mjs').replace('-r44.mjs','-r46.mjs')
        dest.write_text(fun(f.read_text()));results[dest.name]=sha(dest)
    runtime=Path(__file__).with_name('compatibility-six-ore-outcrop-r46.mjs')
    shutil.copyfile(runtime,out/runtime.name);results[runtime.name]=sha(out/runtime.name)
    return results
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args()
    print(json.dumps(detached(a.base,a.out),indent=2))
