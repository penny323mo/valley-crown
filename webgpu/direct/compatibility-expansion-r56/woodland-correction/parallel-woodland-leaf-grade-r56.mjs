/** R56 distinct candidate: source-coloured foliage transmission approximation.
 * Original KTX2 albedo/alpha/normal, vertex colour, geometry, UV and source fit
 * retained. No new asset bytes, added triangles, texture generation or ambient
 * lighting changes. A lower alpha threshold explicitly changes tested coverage.
 * Anchored source analysis, NOT an actual render or visual-pass claim. */
import {R56_LEAF_PINS as P} from './leaf-correction-pins-r56.mjs';
export const R56_LEAF_PROFILE='r56-authentic-leaf-source-coverage-and-daylight/1';
const need=(v,m)=>{if(!v)throw Error('R56 woodland correction '+m);};
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>Number.isFinite(v)&&Math.abs(v-b[i])<1e-6);
const dims=t=>[t?.image?.width??t?.mipmaps?.[0]?.width,t?.image?.height??t?.mipmaps?.[0]?.height];
const cache=new WeakMap();
export function applyR56LeafGrade(T,m,pin,family){
 if(family.alphaMode!=='MASK')return null;
 const p=P[m.name];need(p&&pin.sha256===p.sourceSha&&family.name===m.name&&family.alphaMode==='MASK'&&pin.images.some(i=>i.name===family.colorImage&&i.sha256===p.sourceKTX2Sha),'exact original audited leaf family');
 if(cache.has(m)){const old=cache.get(m);need(old.p===p&&readR56LeafGrade(m)?.actualCorrectionVerified,'shared leaf material still exact');return readR56LeafGrade(m);}
 need(m.isMeshStandardMaterial&&m.map?.isTexture&&m.normalMap?.isTexture&&eq(dims(m.map),p.dimensions)&&eq(dims(m.normalMap),family.normalDimensions)&&m.map.colorSpace===T.SRGBColorSpace&&m.normalMap.colorSpace===T.NoColorSpace&&m.alphaTest===p.originalAlphaCutoff&&m.side===T.DoubleSide&&m.transparent===false&&m.depthWrite&&m.vertexColors===true&&eq(m.color.toArray(),[1,1,1])&&eq(m.emissive.toArray(),[0,0,0])&&!m.emissiveMap,'exact original source opacity/material before grade');
 // Deliberately retain the original RGBA map and its continuous alpha, not
 // manufactured alpha artwork. A measured lower alpha cut improves projected
 // coverage. Surface gain and source-map emissive approximate thin leaf light
 // transport on the back face; not physical emissive foliage nor true GI.
 const before={color:m.color.toArray(),alphaTest:m.alphaTest,emissive:m.emissive.toArray(),emissiveIntensity:m.emissiveIntensity};
 const identity={map:m.map,normalMap:m.normalMap,alphaMap:m.alphaMap,side:m.side,normalScale:m.normalScale.toArray(),vertexColors:m.vertexColors};
 m.color.setRGB(...p.diffuseLinearGain);m.alphaTest=p.correctedAlphaCutoff;m.emissiveMap=m.map;m.emissive.setRGB(...p.sourceColoredEmissionLinear);m.emissiveIntensity=p.emissiveIntensity;m.needsUpdate=true;
 cache.set(m,{p,before,identity});const result=readR56LeafGrade(m);need(result.actualCorrectionVerified,'exact applied leaf shade and original alpha/map identity');return result;
}
export function readR56LeafGrade(m){
 const c=cache.get(m);if(!c)return null;const {p,before,identity:i}=c;
 const valid=m.map===i.map&&m.normalMap===i.normalMap&&m.alphaMap===i.alphaMap&&m.side===i.side&&eq(m.normalScale.toArray(),i.normalScale)&&m.vertexColors===i.vertexColors&&m.emissiveMap===i.map&&m.transparent===false&&m.depthWrite&&m.alphaTest===p.correctedAlphaCutoff&&eq(m.color.toArray(),p.diffuseLinearGain)&&eq(m.emissive.toArray(),p.sourceColoredEmissionLinear)&&Math.abs(m.emissiveIntensity-p.emissiveIntensity)<1e-6;
 return {profile:R56_LEAF_PROFILE,sourceSha:p.sourceSha,sourceKTX2Sha:p.sourceKTX2Sha,sourceDecodedRGBA32Sha:p.decodedRGBA32Sha,actualAlbedoDimensions:dims(m.map),originalMaterial:before,correctedMaterial:{alphaTest:m.alphaTest,color:m.color.toArray(),emissive:m.emissive.toArray(),emissiveIntensity:m.emissiveIntensity},actualCorrectionVerified:valid,actualOriginalColorMapRetained:m.map===i.map,actualOriginalNormalMapRetained:m.normalMap===i.normalMap,actualOriginalAlphaMapRetained:m.alphaMap===i.alphaMap,actualOriginalVertexColorsRetained:m.vertexColors===i.vertexColors,actualSourceColoredEmissionMapIdentity:m.emissiveMap===i.map,actualSourceMipCoverageDiagnostic:{originalCutoff:p.originalAlphaCutoff,correctedCutoff:p.correctedAlphaCutoff,originalMip6VisibleFraction:p.originalMip6VisibleFraction,correctedMip6VisibleFraction:p.correctedMip6VisibleFraction},sourceAnalysisProxyNotRender:{originalLuma:p.sourceOriginalDiffuseProxyLuma,correctedLuma:p.correctedDiffusePlusEmissionProxyLuma},actualNewTextureObjects:0,actualExtraTriangles:0,actualMaterialDrawGroupsUnchanged:true,physicalTransmissionUnverified:true,actualRenderedImprovementUnverified:true};
}
