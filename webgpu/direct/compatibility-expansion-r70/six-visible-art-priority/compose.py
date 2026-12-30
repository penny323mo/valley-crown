#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='9250329f95baac2567836616aa963534004bb886852ab6d1542fe1b49356b0f2'
s=raw.decode()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
one("import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';","import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';\nimport {createVisibleArtPriority} from './visible-art-priority-r70.mjs';")
one("const scope=currentProgressiveScope(q);progressive.commit(scope);","const scope=currentProgressiveScope(q);progressive.commit(scope);visibleArt.commit(scope,q);")
one("const progressive=createProgressiveAdmission(pool);","const progressive=createProgressiveAdmission(pool),visibleArt=createVisibleArtPriority(pool,progressive);")
one("function resetWorld(){progressive.reset();","function resetWorld(){visibleArt.reset();progressive.reset();")
one("let wanted=new Set(),rend=[],missing=[];","visibleArt.begin();let wanted=new Set(),rend=[],missing=[];")
# All optional source requests now frame-local candidates. Existing pool
# entries are reused immediately. New requests only from exact commit.
assert s.count('progressive.optional(')==8,s.count('progressive.optional(')
s=s.replace('progressive.optional(','visibleArt.consider(id,')
lo=s.index("     if(kind==='keeps'){\n      const c=visibleArt")
hi=s.index("     if(kind==='sites'&&k==='settlement:housing'",lo)
s=s[:lo]+'''     if(kind==='keeps'){
      // Detailed authored hall is preferred from the first exact eligible
      // visible frame. Do not buy time with an obsolete court download.
      // Preflight mirrors native hall scope only; full actual template/fit
      // qualification below still controls admission.
      const hallEligible=r.alive===true&&r.team===0&&Array.isArray(r.world)&&r.world.length===3&&r.world.every(finite)&&finite(r.yaw)&&mask===a.masks.get(id)&&mask.length===60&&new Set(mask.map(c=>c.join(','))).size===60&&mask.every(c=>current(a.terrain,c));
      let allowCourt=!hallEligible;
      hallCandidateStatus=hallEligible?'R70_WAITING_CURRENT_VISIBLE_AUTHORED_HALL':'R70_HALL_NATIVE_SCOPE_INELIGIBLE';
      courtCandidateStatus='R70_OLDER_COURT_NOT_REQUESTED_WHILE_HALL_ELIGIBLE';masonryCandidateStatus=courtCandidateStatus;
      if(hallEligible){
       const h=visibleArt.consider(id,'settlement:warden-hall-r53',async()=>{const [keepTemplate,houseTemplate]=await Promise.all([acquireSettlement('town_center'),acquireSettlement('housing')]);let stoneOverride=null,hdStatus='R54_FULL_2K_PENDING';try{stoneOverride=await loadCanonicalHallStoneOverride({T,assetBase,pinned,loadHDWallSet,disposeHDTextures});hdStatus='R54_FULL_2K_EXACT_RUNTIME_DECODED';}catch(e){hdStatus='R54_HD_HELD_ORIGINAL_TEVY_STONE:'+String(e);}const hall=createSixWardenHall({T,keepTemplate,houseTemplate,stoneOverride});hall.hallProof.hdCandidateStatus=hdStatus;r55BorrowedHallStone=hall.ownedStoneOverride;return hall;});
       hallCandidateStatus=h.state;
       if(h.state==='failed'){allowCourt=true;hallCandidateStatus='R70_HALL_SOURCE_FAILED:'+String(h.error);}
       if(h.state==='ready'){
        let f=null;
        try{f=hallAdmission.qualify(a,r,id,mask,h.value);hallCandidateStatus=f.classification;allowCourt=!f.ok;}catch(e){allowCourt=true;hallCandidateStatus='R70_HALL_EXACT_FIT_FAILED:'+String(e);}
        if(f?.ok){
         t=h.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;hallFit=f;hallProof=t.hallProof;
         courtCandidateStatus='R53_EXISTING_AUTHORED_HALL_PREFERRED';masonryCandidateStatus='R70_OLDER_COURT_NOT_REQUESTED_FOR_ADMITTED_HALL';
         for(const band of ['timber','roof','daub']){const art=visibleArt.consider(id,'art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')try{bindArchitectureBand(t,art.value);}catch(e){hallCandidateStatus='R70_HALL_ADMITTED_WITH_ORIGINAL_BAND:'+band+':'+String(e);}}
        }
       }
      }
      if(allowCourt){
       const c=visibleArt.consider(id,'settlement:keep-court-r48',()=>loadSixKeepMasonry({T,GLTFLoader,assetBase,pinned}));
       masonryCandidateStatus=c.state==='ready'?(c.value.masonryError??'R48_MATERIAL_TEMPLATE_READY'):c.state;courtCandidateStatus=c.state;
       if(c.state==='ready')try{const f=courtAdmission.qualify(a,r,id,mask,c.value);courtCandidateStatus=f.classification;if(f.ok){
        t=c.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;courtFit=f;courtProof=t.proof;
        if(t.masonryProof?.applied===true&&t.masonryProof?.sameOriginVerifiedAtRuntime===true&&t.masonryProof?.actualRuntimeDecoded===true){masonryProof=t.masonryProof;masonryCandidateStatus='R48_EXACT_CURRENT_STONE_KEEP_MASONRY_ADMITTED';}
       }}catch(e){courtCandidateStatus='R45_KEEP_COURT_FIT_RETAINED_BASELINE';}
      }
     }
'''+s[hi:]
one("stockFitCache:stockFitCache.read(),progressive:progressive.read()","stockFitCache:stockFitCache.read(),progressive:progressive.read(),actualR70VisibleArtPriority:visibleArt.read()")
out.mkdir(parents=True,exist_ok=True);p=out/'compatibility-parallel-scene-r70-visible-priority.mjs';p.write_text(s)
if out.resolve()!=Path(__file__).with_name('runtime').resolve():shutil.copy2(Path(__file__).with_name('runtime')/'visible-art-priority-r70.mjs',out/'visible-art-priority-r70.mjs')
print(hashlib.sha256(p.read_bytes()).hexdigest())
