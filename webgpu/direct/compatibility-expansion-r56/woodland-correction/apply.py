"""R56 exact new source-only correction. No R55 frozen stage/source mutation."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
ROOT=Path('/tmp/vc-r55-parallel-private/runtime')
WOOD_SHA='e93be155bf7c5e1113eb9aee88b2343e264103f43832153aebd544c8f7f7c8d8'
SCENE_SHA='a5615ec8f77f47b12b101acacc09b8f177c390318c346d41edaa23f3150586f6'
def patch(s,old,new):
 if s.count(old)!=1:raise ValueError('R56 woodland correction exact anchor '+old)
 return s.replace(old,new)
def transform_woodland(s):
 replacements=[
 ("import {WOODLAND_PINS as P}","import {applyR56LeafGrade,readR56LeafGrade,R56_LEAF_PROFILE} from './parallel-woodland-leaf-grade-r56.mjs';\nimport {WOODLAND_PINS as P}"),
 ("if(family.alphaMode==='MASK')need(Math.abs(m.alphaTest-family.alphaCutoff)<1e-6&&(!family.doubleSided||m.side===T.DoubleSide),'original alpha leaf silhouette');else need(m.alphaTest===0,'original bark material');", "if(family.alphaMode==='MASK'){if(!readR56LeafGrade(m))need(Math.abs(m.alphaTest-family.alphaCutoff)<1e-6&&(!family.doubleSided||m.side===T.DoubleSide),'original alpha leaf silhouette before correction');}else need(m.alphaTest===0,'original bark material');\n  const correction=applyR56LeafGrade(T,m,pin,family);if(family.alphaMode==='MASK')need(correction?.actualCorrectionVerified===true,'R56 actual leaf material correction required or old green fallback');"),
 ("actualOriginalSourceMaps:true,actualVertexColors:true});tris+=", "actualOriginalSourceMaps:true,actualVertexColors:true,originalSourceAlphaCutoff:family.alphaCutoff,...(correction?{actualR56LeafCorrection:correction}:{})});tris+="),
 ("actualVertexColors:m.vertexColors===true});}});", "actualVertexColors:m.vertexColors===true,...(readR56LeafGrade(m)?{actualR56LeafCorrection:readR56LeafGrade(m)}:{})});}});"),
 ("const exact=identities&&rows.every(r=>expected.some(q=>q.family===r.family&&eq(q.actualAlbedoDimensions,r.actualAlbedoDimensions)&&eq(q.actualNormalDimensions,r.actualNormalDimensions)&&q.alphaMask===r.alphaMask&&q.alphaCutoff===r.alphaCutoff)&&r.actualOriginalSourceMaps&&r.actualVertexColors);", "const leafRows=rows.filter(r=>r.alphaMask),corrected=leafRows.length===qualified.trees.length&&leafRows.every(r=>r.actualR56LeafCorrection?.actualCorrectionVerified===true&&r.actualR56LeafCorrection.actualOriginalColorMapRetained&&r.actualR56LeafCorrection.actualOriginalNormalMapRetained&&r.actualR56LeafCorrection.actualOriginalAlphaMapRetained&&r.actualR56LeafCorrection.actualSourceColoredEmissionMapIdentity&&r.actualR56LeafCorrection.actualOriginalVertexColorsRetained);\n const exact=identities&&corrected&&rows.every(r=>expected.some(q=>q.family===r.family&&eq(q.actualAlbedoDimensions,r.actualAlbedoDimensions)&&eq(q.actualNormalDimensions,r.actualNormalDimensions)&&q.alphaMask===r.alphaMask&&q.alphaCutoff===r.alphaCutoff)&&r.actualOriginalSourceMaps&&r.actualVertexColors);"),
 ("actualLiveOriginalPBRBindingsExact:exact,actualLiveMaterials:rows};", "actualLiveOriginalPBRBindingsExact:exact,actualLiveMaterials:rows,actualR56WoodlandCorrection:{profile:R56_LEAF_PROFILE,actualLeafFamilies:leafRows.map(r=>({family:r.family,...r.actualR56LeafCorrection})),actualAllLeafMaterialCorrectionsExact:corrected,originalGeometryAndSourceMapsRetained:identities,actualRenderedImprovementUnverified:true,nativeMutation:false}};"),
 ("actualOriginalEmbeddedPBRRetained:true,actualDrawCallsNotMeasured:true", "actualOriginalEmbeddedPBRRetained:true,actualR56MaterialFactorsAndAlphaThresholdIntentionallyAltered:true,actualDrawCallsNotMeasured:true")]
 for old,new in replacements:s=patch(s,old,new)
 return s

def transform_scene(s):
 s=patch(s,"from './compatibility-parallel-woodland-r55.mjs'", "from './compatibility-parallel-woodland-corrected-r56.mjs'")
 s=patch(s,"if(!witness.actualLiveGeometryMaterialIdentity||!witness.actualLiveOriginalPBRBindingsExact)","if(!witness.actualLiveGeometryMaterialIdentity||!witness.actualLiveOriginalPBRBindingsExact||!witness.actualR56WoodlandCorrection?.actualAllLeafMaterialCorrectionsExact)")
 s=patch(s,"actualR55Woodland:{profile:'r55-original-tevy-multispecies-current-woodlot/1',", "actualR56WoodlandCorrection:{profile:'r56-authentic-leaf-source-coverage-and-daylight/1',actualCorrectedStockIds:rend.filter(x=>x.actualR55Woodland?.actualR56WoodlandCorrection?.actualAllLeafMaterialCorrectionsExact).map(x=>x.id),actualFallbackGreenStockIds:rend.filter(x=>x.key==='stock:1'&&!x.actualR55Woodland).map(x=>x.id),actualNativeGeometryUnchanged:true,actualVisualImprovementUnverified:true},actualR55Woodland:{profile:'r55-original-tevy-multispecies-current-woodlot/1',")
 return s

def transform_scene_green_fallback(s):
 # Distinct simple fail-safe if user rejects the corrected visual candidate.
 # Exact R54 baseline wood stock load already performed before this branch.
 s=patch(s,"if(r.kind===1&&mask.length===19&&!woodlandFaults.has(id)){", "if(r.kind===1){woodlandCandidateStatus='R56_PRIOR_REAL_GREEN_BASELINE_RETAINED';}\n     if(false&&r.kind===1&&mask.length===19&&!woodlandFaults.has(id)){")
 return s

if __name__=='__main__':
 a=(ROOT/'compatibility-parallel-woodland-r55.mjs').read_bytes();b=(ROOT/'compatibility-parallel-scene-r55-visual.mjs').read_bytes();assert hashlib.sha256(a).hexdigest()==WOOD_SHA and hashlib.sha256(b).hexdigest()==SCENE_SHA
 outputs={'compatibility-parallel-woodland-corrected-r56.mjs':transform_woodland(a.decode()),'detached-scene-r56-corrected.mjs':transform_scene(b.decode()),'detached-scene-r56-green-fallback.mjs':transform_scene_green_fallback(b.decode())}
 for name,s in outputs.items():
  p=HERE/name;p.write_text(s);print(name,hashlib.sha256(p.read_bytes()).hexdigest())
