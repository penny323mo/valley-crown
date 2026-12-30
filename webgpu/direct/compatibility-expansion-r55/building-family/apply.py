"""Source-only composable R55 completed housing visual lane, no browser/export."""
from pathlib import Path
import hashlib
BASE='08452536507346a10e6e46cd9007ecf2ca8bf4afe2a3028214461c9b662d103a'
def transform_scene(s):
    rs=[
      ("import {loadHDWallSet,loadHDGroundSet,disposeHDTextures}", "import {createSixMatureHouse,disposeSixMatureHouse,createSixMatureHouseAdmission,bindExistingHouseStoneHD,readHouseMaterialBindings} from './compatibility-parallel-mature-house-r55.mjs';\nimport {loadHDWallSet,loadHDGroundSet,disposeHDTextures}"),
      ("const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock}),hallAdmission=createSixWardenAdmission({current,fitRigidStock});", "const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock}),hallAdmission=createSixWardenAdmission({current,fitRigidStock}),houseAdmission=createSixMatureHouseAdmission({current,fitRigidStock});\n let r55BorrowedHallStone=null;"),
      ("disposeValue(t,key){if(key==='settlement:warden-hall-r53')", "disposeValue(t,key){if(key==='settlement:mature-dormer-house-r55'){disposeSixMatureHouse(t);return;}if(key==='settlement:warden-hall-r53')"),
      ("hallAdmission.clear();ground.visible=false;", "hallAdmission.clear();houseAdmission.clear();ground.visible=false;"),
      ("masonryCandidateStatus=null,hallFit=null,", "masonryCandidateStatus=null,houseFit=null,houseProof=null,houseCandidateStatus=null,hallFit=null,"),
      ("hall.hallProof.hdCandidateStatus=hdStatus;return hall;", "hall.hallProof.hdCandidateStatus=hdStatus;r55BorrowedHallStone=hall.ownedStoneOverride;return hall;"),
      ("    }else if(kind==='stocks'){\n", """     if(kind==='sites'&&k==='settlement:housing'&&r.done===true&&mask.length===13){
      // Only this exact completed native site can admit the detailed 4P
      // source. No preview/foundation, extra paid actor or geometry change.
      const h=pool.request('settlement:mature-dormer-house-r55',async()=>{const [houseTemplate,keepTemplate]=await Promise.all([acquireSettlement('housing'),acquireSettlement('town_center')]);return createSixMatureHouse({T,houseTemplate,keepTemplate});});
      houseCandidateStatus=h.state;
      if(h.state==='ready')try{const f=houseAdmission.qualify(a,r,id,mask,h.value);houseCandidateStatus=f.classification;if(f.ok){t=h.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;houseFit=f;houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);}}catch(e){houseCandidateStatus='R55_EXACT_FIT_RETAINED_BASELINE:'+String(e);}
     }
    }else if(kind==='stocks'){
"""),
      ("const modelKey=kind==='keeps'?k+':'+assetSha:", "const modelKey=(kind==='keeps'||houseFit)?k+':'+assetSha:"),
      ("if(hallFit||courtFit){const f=hallFit??courtFit;", "if(hallFit||courtFit||houseFit){const f=hallFit??courtFit??houseFit;"),
      ("'exact current authored hall or compound fit identity'", "'exact current authored hall, compound or housing fit identity'"),
      ("if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);", "if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);\n    if(houseFit&&houseProof)houseProof={...houseProof,actualStoneBindings:readHouseMaterialBindings(t,q.node)};"),
      ("fullStaticBounds:(hallFit??courtFit)?(hallFit??courtFit).wholeBoundsFits", "fullStaticBounds:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).wholeBoundsFits"),
      ("fullRigidPieceBounds:(hallFit??courtFit)?(hallFit??courtFit).ok&&!(hallFit??courtFit).componentBoundsRejectedCount", "fullRigidPieceBounds:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).ok&&!(hallFit??courtFit??houseFit).componentBoundsRejectedCount"),
      ("fullPaddedTriangleSupport:(hallFit??courtFit)?(hallFit??courtFit).ok&&(hallFit??courtFit).componentBoundsRejectedCount>0", "fullPaddedTriangleSupport:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).ok&&(hallFit??courtFit??houseFit).componentBoundsRejectedCount>0"),
      ("...(hallCandidateStatus?{hallCandidateStatus}:{}),", "...(hallCandidateStatus?{hallCandidateStatus}:{}),...(houseFit&&houseProof?{actualR55MatureDormerHouse:{...houseProof,actualCurrentCompletedSite:true,actualFitNotYetWitnessed:false,actualCurrentNativeFit:houseFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualSiteId:id}}:{}),...(houseCandidateStatus?{houseCandidateStatus}:{}),"),
      ("actualR48ParallelKeepMasonry:{nativeProfile:a.proof.profile,", "actualR55MatureDormerHouse:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedSiteIds:rend.filter(row=>row.actualR55MatureDormerHouse).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR55MatureDormerHouse).map(row=>({id:row.id,...row.actualR55MatureDormerHouse})),fallbackSiteStatuses:rend.filter(row=>row.key==='settlement:housing'&&!row.actualR55MatureDormerHouse).map(row=>({id:row.id,status:row.houseCandidateStatus??'baseline'})),fitCache:houseAdmission.read(),actualAddedNativeEntities:0,actualDrawCallsNotMeasured:true},actualR48ParallelKeepMasonry:{nativeProfile:a.proof.profile,"),
    ]
    for old,new in rs:
        if s.count(old)!=1:raise ValueError('R55 exact single housing anchor '+old[:100]+' count '+str(s.count(old)))
        s=s.replace(old,new)
    return s
if __name__=='__main__':
    p=Path('/tmp/vc-r54-parallel-private/runtime/compatibility-parallel-scene-r54-hq.mjs');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE
    out=Path(__file__).parent/'detached-scene-r55-mature-house.mjs';out.write_text(transform_scene(raw.decode()));print(hashlib.sha256(out.read_bytes()).hexdigest())
