#!/usr/bin/env python3
"""Exact additive R53 source overlay for detailed reused 4P hall. No asset copies/export/browser/publish."""
from pathlib import Path
import hashlib,json,argparse
HERE=Path(__file__).resolve().parent
PINS={'parallel-full-stage-receipt-r48.json':'204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5','frontier-six-r48-parallel-full-pilot.html':'76149d8e4a13e852d808d430398bd2fdbc4600cbe98ef9b28f48c80ce790dd3b','runtime/boot_verified_parallel_r48_full.mjs':'4ea89fde045c1fb9754fb09dc57b1fe47df02c1fc6c85edb346072952ca93fbf','runtime/compatibility-parallel-host-r48-full.mjs':'901c188962dbcc149e28587d880683589832f9f252065883e53a269555e502f8','runtime/compatibility-parallel-scene-r48-masonry.mjs':'5f71de5a97185a7c4f34c21bf2608cc046d110fd5c43e3e7209e01153114e04a','runtime/original-warden-great-hall-geometry-bartizan.mjs':'5ea0054dafa7f3de80757499161b4851578ccc9eab8ce7e165a59b9fe05bb40c','assets/tevy/castle-keep-lod1.glb':'8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f','assets/tevy/timber-frame-house-lod1.glb':'af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d','parallel-pilot-manifest-r46.json':'2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3'}
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R53 exact scene anchor '+a[:150])
 return s.replace(a,b,1)
def transform(s):
 s=once(s,"import {loadSixKeepMasonry} from './compatibility-parallel-keep-masonry-r48.mjs';","import {loadSixKeepMasonry} from './compatibility-parallel-keep-masonry-r48.mjs';\nimport {createSixWardenHall,disposeSixWardenHall,createSixWardenAdmission} from './compatibility-parallel-warden-hall-r53.mjs';")
 s=once(s,"async function acquireSettlement(k){","const donorRequests=new Map();\n function acquireSettlement(k){if(!donorRequests.has(k))donorRequests.set(k,loadSettlement(k));return donorRequests.get(k);}\n async function loadSettlement(k){")
 s=once(s,"const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock});","const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock}),hallAdmission=createSixWardenAdmission({current,fitRigidStock});")
 s=once(s,"disposeValue(t,key){if(key==='actor:","disposeValue(t,key){if(key==='settlement:warden-hall-r53'){disposeSixWardenHall(t);return;}if(key==='actor:")
 s=once(s,"stockFitCache.clear();courtAdmission.clear();ground.visible=false","stockFitCache.clear();courtAdmission.clear();hallAdmission.clear();ground.visible=false")
 s=once(s,"masonryProof=null,masonryCandidateStatus=null,oreProof=null","masonryProof=null,masonryCandidateStatus=null,hallFit=null,hallProof=null,hallCandidateStatus=null,oreProof=null")
 # R48 compound remains the baseline until the fully source-qualified richer
 # hall and full native fit have actually completed. No changed simulation.
 a="""       }catch(e){courtCandidateStatus='R45_KEEP_COURT_FIT_RETAINED_BASELINE';}
      }
     }
    }else if(kind==='stocks'){"""
 b="""       }catch(e){courtCandidateStatus='R45_KEEP_COURT_FIT_RETAINED_BASELINE';}
      }
      const h=pool.request('settlement:warden-hall-r53',async()=>{const [keepTemplate,houseTemplate]=await Promise.all([acquireSettlement('town_center'),acquireSettlement('housing')]);return createSixWardenHall({T,keepTemplate,houseTemplate});});
      hallCandidateStatus=h.state;
      if(h.state==='ready')try{const f=hallAdmission.qualify(a,r,id,mask,h.value);hallCandidateStatus=f.classification;if(f.ok){t=h.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;hallFit=f;hallProof=t.hallProof;courtFit=null;courtProof=null;masonryProof=null;courtCandidateStatus='R53_EXISTING_AUTHORED_HALL_PREFERRED';masonryCandidateStatus='R48_MASONRY_RETAINED_FALLBACK_NOT_RENDERED';}}catch(e){hallCandidateStatus='R53_FULL_FIT_RETAINED_R48_BASELINE';}
     }
    }else if(kind==='stocks'){"""
 s=once(s,a,b)
 s=once(s,"if(courtFit){need(courtFit.ok&&courtFit.sourceSha===assetSha&&courtFit.nativeWorld.every((v,i)=>v===r.world[i])&&courtFit.nativeYaw===r.yaw,'exact current compound fit identity');}","if(hallFit||courtFit){const f=hallFit??courtFit;need(f.ok&&f.sourceSha===assetSha&&f.nativeWorld.every((v,i)=>v===r.world[i])&&f.nativeYaw===r.yaw,'exact current authored hall or compound fit identity');}")
 s=once(s,"fullStaticBounds:courtFit?courtFit.wholeBoundsFits:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:courtFit?courtFit.ok&&!courtFit.componentBoundsRejectedCount:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:courtFit?courtFit.ok&&courtFit.componentBoundsRejectedCount>0:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,","fullStaticBounds:(hallFit??courtFit)?(hallFit??courtFit).wholeBoundsFits:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:(hallFit??courtFit)?(hallFit??courtFit).ok&&!(hallFit??courtFit).componentBoundsRejectedCount:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:(hallFit??courtFit)?(hallFit??courtFit).ok&&(hallFit??courtFit).componentBoundsRejectedCount>0:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,")
 s=once(s,"...(masonryCandidateStatus?{masonryCandidateStatus}:{}),...(oreProof?","...(masonryCandidateStatus?{masonryCandidateStatus}:{}),...(hallFit&&hallProof?{actualR53ExistingWardenHall:{...hallProof,actualFitNotYetWitnessed:false,actualCurrentNativeFit:hallFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualKeepId:id}}:{}),...(hallCandidateStatus?{hallCandidateStatus}:{}),...(oreProof?")
 s=once(s,"actualR48ParallelKeepMasonry:{nativeProfile:","actualR53ExistingWardenHall:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedKeepIds:rend.filter(row=>row.actualR53ExistingWardenHall).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR53ExistingWardenHall).map(row=>({id:row.id,...row.actualR53ExistingWardenHall})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR53ExistingWardenHall).map(row=>({id:row.id,status:row.hallCandidateStatus??'baseline'})),fitCache:hallAdmission.read(),actualDrawCallsNotMeasured:true},actualR48ParallelKeepMasonry:{nativeProfile:")
 # Generic existing-material report must not attribute an unrelated Tevy
 # grade to a replacement hall using separately bound donor materials.
 s=once(s,"!row.actualR45SixKeepCourt&&!row.actualR46SixOreOutcrop","!row.actualR45SixKeepCourt&&!row.actualR53ExistingWardenHall&&!row.actualR46SixOreOutcrop")
 return s
def compose(base,out):
 base,out=Path(base),Path(out);assert not out.exists() and not out.resolve().is_relative_to(base.resolve())
 for n,v in PINS.items():assert h(base/n)==v,n
 a=json.loads((base/'parallel-full-stage-receipt-r48.json').read_text());assert a['native_pack']['sha256']=='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b' and a['native_identity_unchanged']
 scene=transform((base/'runtime/compatibility-parallel-scene-r48-masonry.mjs').read_text())
 host=once((base/'runtime/compatibility-parallel-host-r48-full.mjs').read_text(),"import('./compatibility-parallel-scene-r48-masonry.mjs')","import('./compatibility-parallel-scene-r53-warden.mjs')")
 boot=once((base/'runtime/boot_verified_parallel_r48_full.mjs').read_text(),"from './compatibility-parallel-host-r48-full.mjs'","from './compatibility-parallel-host-r53-warden.mjs'")
 html=once((base/'frontier-six-r48-parallel-full-pilot.html').read_text(),"import('./runtime/boot_verified_parallel_r48_full.mjs')","import('./runtime/boot_verified_parallel_r53_warden.mjs')")
 html=once(html,'Parallel Fronts R48 Tactical Masonry Pilot','Parallel Fronts R53 Existing Warden Hall Pilot')
 files={'runtime/compatibility-parallel-scene-r53-warden.mjs':scene,'runtime/compatibility-parallel-host-r53-warden.mjs':host,'runtime/boot_verified_parallel_r53_warden.mjs':boot,'runtime/compatibility-parallel-warden-hall-r53.mjs':(HERE/'compatibility-parallel-warden-hall-r53.mjs').read_text(),'frontier-six-r53-warden-pilot.html':html}
 out.mkdir(parents=True)
 for n,s in files.items():p=out/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
 r={'schema':'vc-r53-existing-warden-hall-detached-overlay/1','private':True,'public':False,'browser':False,'new_native_export':False,'assetCopies':0,'runtimeExtraHouseDonorFetchMaxBytesIfNotAlreadyLoaded':751972,'native_pack_unchanged':a['native_pack'],'native_manifest_sha256':PINS['parallel-pilot-manifest-r46.json'],'native_identity_unchanged':True,'prior_stage_sha256':PINS['parallel-full-stage-receipt-r48.json'],'base_pins':PINS,'route':'frontier-six-r53-warden-pilot.html','new_files':{n:{'bytes':(out/n).stat().st_size,'sha256':h(out/n)}for n in files},'old_route_unchanged':all(h(base/n)==v for n,v in PINS.items()),'scope':'Detached additive source only; same native R46 pack. Existing R48 masonry fallback remains; no claimed browser or playability.'}
 (out/'compose-receipt.json').write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args();print(json.dumps(compose(a.base,a.out),indent=2))

# Optional HD-specific transform for the R54 integrated stage. Input is the
# result of transform() above, not the original R48 scene. Other independent
# terrain/lighting transformations can commute unless they replace this exact
# import or loader anchor. Do not call compose() to stage large assets.
def transform_hd(s):
 s=once(s,"import {createSixWardenHall,disposeSixWardenHall,createSixWardenAdmission} from './compatibility-parallel-warden-hall-r53.mjs';","import {createSixWardenHall,disposeSixWardenHall,createSixWardenAdmission,loadCanonicalHallStoneOverride} from './compatibility-parallel-warden-hall-r53.mjs';\nimport {loadHDWallSet,disposeHDTextures} from './hd-material-sources-r54.mjs';")
 s=once(s,"const [keepTemplate,houseTemplate]=await Promise.all([acquireSettlement('town_center'),acquireSettlement('housing')]);return createSixWardenHall({T,keepTemplate,houseTemplate});","const [keepTemplate,houseTemplate]=await Promise.all([acquireSettlement('town_center'),acquireSettlement('housing')]);let stoneOverride=null,hdStatus='R54_FULL_2K_PENDING';try{stoneOverride=await loadCanonicalHallStoneOverride({T,assetBase,pinned,loadHDWallSet,disposeHDTextures});hdStatus='R54_FULL_2K_EXACT_RUNTIME_DECODED';}catch(e){hdStatus='R54_HD_HELD_ORIGINAL_TEVY_STONE:'+String(e);}const hall=createSixWardenHall({T,keepTemplate,houseTemplate,stoneOverride});hall.hallProof.hdCandidateStatus=hdStatus;return hall;")
 return s
