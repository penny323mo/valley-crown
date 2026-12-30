#!/usr/bin/env python3
from pathlib import Path
import sys, hashlib, json, shutil
ROOT=Path(__file__).resolve().parent
BASE=Path('/tmp/vc-r44-six-preview/runtime')
SOURCE_GLB=Path('/tmp/vc-r39-work/native/project/art/strongholds/stone-keep-compound.glb')
GLB_SHA='f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c'
CREDITS_SHA='328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4'
def sha(b): return hashlib.sha256(b).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b,1)
def transform_scene(s):
 s=once(s,"import {createSixContactGrade}", "import {loadSixKeepCourt,disposeSixKeepCourt,createSixKeepCourtAdmission,TEVY_KEEP_SHA} from './compatibility-six-keep-court-r45.mjs';\nimport {createSixContactGrade}")
 s=once(s,"sixGroundBuffers,fullStaticBounds,SIX_PROFILE", "sixGroundBuffers,fullStaticBounds,SIX_PROFILE,current")
 s=once(s,"createSixStockFitCache,stockArtPlacement", "createSixStockFitCache,stockArtPlacement,fitRigidStock")
 s=once(s," const stockFitCache=createSixStockFitCache();"," const stockFitCache=createSixStockFitCache();\n const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock});")
 s=once(s,"disposeValue(t,key){if(!key.startsWith('settlement:'))","disposeValue(t,key){if(key==='settlement:keep-court-r45'){disposeSixKeepCourt(t);return;}if(!key.startsWith('settlement:'))")
 s=once(s,"stockFitCache.clear();ground.visible", "stockFitCache.clear();courtAdmission.clear();ground.visible")
 s=once(s,"let t,k,mask=null,assetSha,triangles;","let t,k,mask=null,assetSha,triangles,courtFit=null,courtProof=null,courtCandidateStatus=null;")
 s=once(s,"assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;\n    }else if(kind==='stocks')", """assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;
     // Base source is available first. Candidate asynchronously loads
     // only after native current keep admission; never delays baseline.
     if(kind==='keeps'){
      const c=pool.request('settlement:keep-court-r45',()=>loadSixKeepCourt({T,GLTFLoader,assetBase,pinned}));
      courtCandidateStatus=c.state;
      if(c.state==='ready'){
       try{const f=courtAdmission.qualify(a,r,id,mask,c.value);
        courtCandidateStatus=f.classification;
        if(f.ok){t=c.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;courtFit=f;courtProof=t.proof;}
       }catch(e){courtCandidateStatus='R45_KEEP_COURT_FIT_RETAINED_BASELINE';}
      }
     }
    }else if(kind==='stocks')""")
 s=once(s,"let q=live.get(id);\n    if(q&&q.key!==k)","const modelKey=kind==='keeps'?k+':'+assetSha:k;\n    let q=live.get(id);\n    if(q&&q.key!==modelKey)")
 s=once(s,"q={node:n,key:k,mixer:","q={node:n,key:modelKey,mixer:")
 s=once(s,"if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');","if(courtFit){need(courtFit.ok&&courtFit.sourceSha===assetSha&&courtFit.nativeWorld.every((v,i)=>v===r.world[i])&&courtFit.nativeYaw===r.yaw,'exact current compound fit identity');}else if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');")
 s=once(s,"fullStaticBounds:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,","fullStaticBounds:courtFit?courtFit.wholeBoundsFits:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:courtFit?courtFit.ok&&!courtFit.componentBoundsRejectedCount:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:courtFit?courtFit.ok&&courtFit.componentBoundsRejectedCount>0:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,")
 s=once(s,"...(stockFit?{stockFit}:{})});\n   }catch", "...(stockFit?{stockFit}:{}),...(courtFit?{actualR45SixKeepCourt:{...courtProof,fit:courtFit}}:{}),...(courtCandidateStatus?{courtCandidateStatus}:{})});\n   }catch")
 s=once(s,"actualR43SixKeepFinish:rend.some(row=>row.key==='settlement:town_center')&&keepFinish?{...keepFinish,actualAdmittedKeepIds:rend.filter(row=>row.key==='settlement:town_center').map(row=>row.id)}:null,","actualR43SixKeepFinish:rend.some(row=>row.key==='settlement:town_center'&&row.assetSha===TEVY_KEEP_SHA)&&keepFinish?{...keepFinish,actualAdmittedKeepIds:rend.filter(row=>row.key==='settlement:town_center'&&row.assetSha===TEVY_KEEP_SHA).map(row=>row.id)}:null,actualR45SixKeepCourt:{actualAdmittedKeepIds:rend.filter(row=>row.actualR45SixKeepCourt).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR45SixKeepCourt).map(row=>({id:row.id,...row.actualR45SixKeepCourt})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR45SixKeepCourt).map(row=>({id:row.id,status:row.courtCandidateStatus??'baseline'})),fitCache:courtAdmission.read()},")
 s=once(s,"new Set(rend.map(row=>row.key))","new Set(rend.filter(row=>!row.actualR45SixKeepCourt).map(row=>row.key))")
 return s
def stage_asset(package,src=SOURCE_GLB):
 package=Path(package);src=Path(src);assert src.is_file() and src.stat().st_size==1446116 and sha(src.read_bytes())==GLB_SHA
 credits=package/'assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt'
 assert sha(credits.read_bytes())==CREDITS_SHA
 dest=package/'assets/strongholds/stone-keep-compound.glb'
 dest.parent.mkdir(parents=True,exist_ok=True)
 assert not dest.exists() or sha(dest.read_bytes())==GLB_SHA
 if not dest.exists():shutil.copyfile(src,dest)
 return {'asset':str(dest),'sha256':GLB_SHA,'bytes':1446116,'sourceRepoPath':'rebuild/art/strongholds/stone-keep-compound.glb','sourceGitBlob':'6edcd4321e416494ecfe7e2fa6105b1b08f5ec2a','alreadyInheritedCredits':str(credits),'creditsSHA256':CREDITS_SHA}
if __name__=='__main__':
 src=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'compatibility-six-scene-r44.mjs'
 out=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'r45-scene-keep-court-candidate.mjs'
 assert sha(src.read_bytes())=='2f4eec6e2b932d78309b4f01c92621fc0fb8e9a38900b1fc27ff13f2b63433cd'
 out.write_text(transform_scene(src.read_text()))
 print(sha(out.read_bytes()))
