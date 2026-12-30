"""Composable exact source patch. R54 frozen stage is never mutated."""
from pathlib import Path
import hashlib
BASE='08452536507346a10e6e46cd9007ecf2ca8bf4afe2a3028214461c9b662d103a'
ROOT=Path('/tmp/vc-r54-parallel-private/runtime')
HERE=Path(__file__).resolve().parent

def exact_replace(s,old,new):
 if s.count(old)!=1:raise ValueError('R55 woodland exact single anchor: '+old)
 return s.replace(old,new)

def transform_resource_pigment(s):
 replacements=[
 ("import {exactOreGroundSource}","import {exactWoodlandGroundSource} from './compatibility-parallel-woodland-r55.mjs';\nimport {exactOreGroundSource}"),
 ("oreAdmitted=[],byType=", "oreAdmitted=[],woodlandAdmitted=[],byType="),
 ("const oreSource=exactOreGroundSource(row,native,mask,a.session);", "const oreSource=exactOreGroundSource(row,native,mask,a.session),woodSource=exactWoodlandGroundSource(row,native,mask,a.session);"),
 ("(row.assetSha!==pin.sha&&!oreSource)","(row.assetSha!==pin.sha&&!oreSource&&!woodSource)"),
 ("if(oreSource)oreAdmitted.push(row.id);","if(oreSource)oreAdmitted.push(row.id);if(woodSource)woodlandAdmitted.push(row.id);"),
 ("actualR46OreOutcropAdmittedIds:oreAdmitted,","actualR46OreOutcropAdmittedIds:oreAdmitted,actualR55WoodlandAdmittedIds:woodlandAdmitted,")]
 for old,new in replacements:s=exact_replace(s,old,new)
 return s

def transform_contact(s):
 s=exact_replace(s,"from './compatibility-parallel-resource-pigment-r47-art.mjs'", "from './compatibility-parallel-resource-pigment-r55.mjs'")
 old="from './compatibility-parallel-contact-r47-art.mjs'"
 if old in s:s=exact_replace(s,old,"from './compatibility-parallel-contact-r55-woodland.mjs'")
 return s

def transform_scene(s):
 replacements=[
 ("import {loadSixOreOutcrop,","import {loadSixWoodlandHQ,disposeSixWoodlandHQ,qualifySixWoodlandHQ,readWoodlandBindings,MAX_WOOD_TRIANGLES,MAX_WOOD_DRAW_GROUPS} from './compatibility-parallel-woodland-r55.mjs';\nimport {createVerifiedKTX2} from './verified-decoder-byte-pool.mjs';\nimport {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';\nimport {loadSixOreOutcrop,"),
 ("const live=new Map(),helmPoseFaults=new Set();", "const live=new Map(),helmPoseFaults=new Set(),woodlandFaults=new Set();"),
 ("disposeValue(t,key){if(key===", "disposeValue(t,key){if(key==='stock:woodland-hq-r55'){disposeSixWoodlandHQ(t);return;}if(key==="),
 ("helmPoseFaults.clear();contactGrade.clear();", "helmPoseFaults.clear();woodlandFaults.clear();contactGrade.clear();"),
 ("let wanted=new Set(),rend=[],missing=[];", "let wanted=new Set(),rend=[],missing=[];const woodlandBudget={triangles:0,drawGroups:0};"),
 ("oreCandidateStatus=null,actorBase", "oreCandidateStatus=null,woodlandProof=null,woodlandCandidateStatus=null,actorBase"),
 ("if(r.kind===2&&[7,19].includes(mask.length)){", """if(r.kind===1&&mask.length===19&&!woodlandFaults.has(id)){
      const w=pool.request('stock:woodland-hq-r55',()=>loadSixWoodlandHQ({T,GLTFLoader,MeshoptDecoder,createVerifiedKTX2,renderer,assetBase,pinned}));woodlandCandidateStatus=w.state;
      if(w.state==='ready')try{const f=qualifySixWoodlandHQ({a,r,id,mask,t:w.value,stockFitCache,current,budget:woodlandBudget});woodlandCandidateStatus=f.status;if(f.ok){t=f.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;woodlandProof=t.proof;}}catch(e){woodlandCandidateStatus='R55_SOURCE_FIT_RETAINED_BASELINE:'+String(e);}
     }
     if(r.kind===2&&[7,19].includes(mask.length)){"""),
 ("if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);", """if(woodlandProof){const witness=readWoodlandBindings(T,q.node,t.woodlandVariant);if(!witness.actualLiveGeometryMaterialIdentity||!witness.actualLiveOriginalPBRBindingsExact){woodlandFaults.add(id);throw Error('R55 actual live original geometry/material binding hold');}woodlandProof={...woodlandProof,...witness};}
    if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);"""),
 ("...(oreProof?{actualR46SixOreOutcrop:oreProof}:{}),", "...(woodlandProof?{actualR55Woodland:woodlandProof}:{}),...(woodlandCandidateStatus?{woodlandCandidateStatus}:{}),...(oreProof?{actualR46SixOreOutcrop:oreProof}:{}),"),
 ("actualR54HardwareLighting:r54Quality.readAfterDraw(),", "actualR55Woodland:{profile:'r55-original-tevy-multispecies-current-woodlot/1',actualAdmittedStockIds:rend.filter(x=>x.actualR55Woodland).map(x=>x.id),actualSourceRows:rend.filter(x=>x.actualR55Woodland).map(x=>({id:x.id,...x.actualR55Woodland,fit:x.stockFit})),actualFallbackStockStatuses:rend.filter(x=>x.key==='stock:1'&&!x.actualR55Woodland).map(x=>({id:x.id,status:x.woodlandCandidateStatus??'baseline'})),actualCandidateTriangles:rend.reduce((n,x)=>n+(x.actualR55Woodland?x.triangles:0),0),actualCandidatePrimitiveGroups:rend.reduce((n,x)=>n+(x.actualR55Woodland?.sourcePrimitiveDrawGroups??0),0),actualAddedTriangles:rend.reduce((n,x)=>n+(x.actualR55Woodland?.addedTriangles??0),0),maxCandidateTriangles:MAX_WOOD_TRIANGLES,maxCandidatePrimitiveGroups:MAX_WOOD_DRAW_GROUPS,nativeMutation:false,actualDrawCallsNotMeasured:true},actualR54HardwareLighting:r54Quality.readAfterDraw(),")]
 for old,new in replacements:s=exact_replace(s,old,new)
 return s

if __name__=='__main__':
 p=ROOT/'compatibility-parallel-scene-r54-hq.mjs';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE
 outputs=[('detached-scene-r55-woodland.mjs',transform_scene(raw.decode())),('compatibility-parallel-resource-pigment-r55.mjs',transform_resource_pigment((ROOT/'compatibility-parallel-resource-pigment-r47-art.mjs').read_text())),('compatibility-parallel-contact-r55-woodland.mjs',transform_contact((ROOT/'compatibility-parallel-contact-r47-art.mjs').read_text()))]
 for name,out in outputs:
  f=HERE/name;f.write_text(out);print(name,hashlib.sha256(f.read_bytes()).hexdigest())
