"""R47 exact private current paid stable routing, independent source lane."""
from pathlib import Path
import hashlib,sys
HERE=Path(__file__).resolve().parent
PINS={'runtime/compatibility-expansion-r46-scene.mjs':'88007c819a95e52c6b68005b482d1a2c65362875ebac4828fa169a03071794ca','runtime/current-paid-stable-source.mjs':'662a55d1c831aa75c4359e8ffd40ee53921256086bb25ded6ac77f7f73805ec8','runtime/compatibility-r12-stage-parallel.mjs':'262b629e480b775f6b462fcdde7f14cba0dd16f3928545dfa877d2ba03c7b7ce','runtime/native-construction-source-art-contract.mjs':'59b95d0293ea729baef87bd08e23f4f674a5f9fdb67cfd592e0eee7378e1975a','runtime/compatibility-construction-progress-geometry.mjs':'07f92892fbbcddff012dc0f996b4fab658250be37a43c81c743ed3136b0b420c','runtime/actual-footprint-fit.mjs':'fbfe938423ea927408632fbcb9ab83e534f054766ea6f9882f7b7d4ea7874eb3','assets/mounted-current/stable-current-site8.glb':'5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0','assets/mounted-current/ACTUAL-STABLE-INDEPENDENT-AUDIT.json':'37487b9a902012fd32e2cd488f807a2f7897667c40aec03c78cad38dd923917a','assets/mounted-current/ACTUAL-STABLE-SEMANTIC-DEDUP.json':'bff468eb957934387670b9afd2ed2f254a181519572f6723ba3eceecee744a61','assets/mounted-current/ACTUAL-STABLE-SOURCE-MATRIX.json':'d61bb0e67edea6496731ca62ad3a64347a7d2ff34a96a2cd7a7c645beb0947bd','assets/mounted-current/ASSET-CREDITS.md':'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e','assets/construction-stage/actual-stage-prototypes-v2.json':'2753c2cc050604490c541916c08ea2d233190e072a63e7f7771bbe4c45417c80'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R47 stable source anchor {a[:90]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_scene(s):
 s=one(s,'import {loadActualCurrentStable,mountCurrentStable,verifyCurrentStableFit} from "./current-paid-stable-source.mjs";','import {loadActualCurrentStable,mountCurrentStable,verifyCurrentStableFit} from "./current-paid-stable-source.mjs";\nimport {createR47StableLane} from "./compatibility-paid-stable-r47.mjs";')
 s=one(s,'const stableSource=privateActualMountedSources?await loadActualCurrentStable(privateActualMountedSources.stable):null;','''const stableSource=privateActualMountedSources?await loadActualCurrentStable(privateActualMountedSources.stable):null;
 const r47StableEnabled=explicitCastleGL&&actualBackend==="webgl2"&&candidateNativeConstructionSourceArt&&candidateNativeConstructionProgressArt&&!privateActualMountedSources;
 const r47Stable=createR47StableLane({enabled:r47StableEnabled,readPinned:row=>pinned(assetBase,row),load:loadActualCurrentStable,mount:mountCurrentStable});''')
 s=one(s,'const barracksArt=barracksPilot?.sync(s)??null,barracksIds=','r47Stable.warm(s);\n  const barracksArt=barracksPilot?.sync(s)??null,barracksIds=')
 s=one(s,"stageArtV2&&kind==='site'&&!a.done&&['housing','barracks'].includes(a.kind)&&a.construction_art_pose?.construction_progress","stageArtV2&&kind==='site'&&!a.done&&(['housing','barracks'].includes(a.kind)||r47StableEnabled&&a.kind==='stable')&&a.construction_art_pose?.construction_progress")
 s=one(s,"   if(stableSource&&kind==='site'&&a.kind==='stable'){",'''   if(r47StableEnabled&&kind==='site'&&a.kind==='stable'&&a.done){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,3].some(y=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
    const decision=r47Stable.classify(s,a);
    if(decision.status!=='ready'){
      discard(id);if(near)missing.push({id,kind:'actual-r47-complete-stable-held',reason:decision.status});continue;
    }
    let r=live.get(id);const sig=decision.scope.key;
    if(r&&(r.key!=='actual-r47-paid-licensed-stable'||r.fitSig!==sig)){discard(id);r=null;}
    if(!r){try{const q=r47Stable.create(s,a);entityGroup.add(q.node);r={node:q.node,key:'actual-r47-paid-licensed-stable',fitSig:sig,stable47Marker:q.marker};live.set(id,r);}
      catch(e){discard(id);if(near)missing.push({id,kind:'actual-r47-complete-stable-fit-held',reason:String(e)});continue;}}
    current.add(id);staticRows.push({id,kind:r.key,yaw:a.yaw,actual_source_sha256:r.stable47Marker.actualTeamSourceSha,actual_full_paid_site_triangle_support:true,actualR47LicensedStable:r.stable47Marker});continue;
   }
   if(stableSource&&kind==='site'&&a.kind==='stable'){''')
 s=one(s,'lastEvidence={actualR36FoliageViewCull,','lastEvidence={actualR47StableSource:r47Stable.read(),actualR36FoliageViewCull,')
 s=one(s,'stableSource?.dispose();stageArt?.dispose();','stableSource?.dispose();r47Stable.dispose();stageArt?.dispose();')
 return s
def overlay(src):
 src=Path(src)
 for n,h in PINS.items():
  if hashlib.sha256((src/n).read_bytes()).hexdigest()!=h:raise ValueError('exact R47 paid stable source '+n)
 return {'runtime/compatibility-paid-stable-r47.mjs':(HERE/'compatibility-paid-stable-r47.mjs').read_bytes()}
if __name__=='__main__':
 src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
 for n,b in overlay(src).items():(out/Path(n).name).write_bytes(b)
 (out/'scene-candidate.mjs').write_text(transform_scene((src/'runtime/compatibility-expansion-r46-scene.mjs').read_text()))
