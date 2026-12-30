/** R47 current-only shoreline candidate.
 * Dormant on exact 4P Timber plain map. No alpha/refraction screen reads,
 * real water flow/depth/reflection claim, displacement, geometry, or new
 * texture decode. The prior native-current vcShoreDepth remains authoritative
 * for ONLY visual proximity to visible land (not physical depth).
 */
import * as T from 'three/webgpu';
import {positionWorld,attribute,time,vec2,vec3,color,sin,cos,dot,mix,smoothstep,float,normalMap,texture,clamp} from 'three/tsl';
export const R47_SEDIMENT_SHA='cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08';
export const R47_SEDIMENT_BYTES=157672;
export const R47_SOURCE_SCHEMA='vc-r47-shared-pbr-track-photo/1';
export const R47_WATER_SCHEMA='vc-r47-photo-silt-water/1';
export const R47_DEPTH=Object.freeze({cap:1.7,shoalStart:.09,shoalEnd:1.42,siltStart:.025,siltEnd:1.02,contactStart:.015,contactEnd:.23});
export function validR47SedimentSource(source){
 return source?.schema===R47_SOURCE_SCHEMA&&source.sha256===R47_SEDIMENT_SHA&&source.bytes===R47_SEDIMENT_BYTES&&source.borrowedExistingVerifiedTexture===true&&source.photo?.isTexture===true&&source.photo.colorSpace===T.SRGBColorSpace&&source.photo.wrapS===T.RepeatWrapping&&source.photo.wrapT===T.RepeatWrapping;
}
// Pure reference of the shared shore thresholds, not GPU/pixel evaluation.
const ease=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
export function r47ShoreWeights(d){if(!Number.isFinite(d))return {shoal:0,silt:0,contact:0};return {shoal:1-ease(R47_DEPTH.shoalStart,R47_DEPTH.shoalEnd,d),silt:1-ease(R47_DEPTH.siltStart,R47_DEPTH.siltEnd,d),contact:1-ease(R47_DEPTH.contactStart,R47_DEPTH.contactEnd,d)};}
export function createR47CurrentWaterMaterial(source){
 if(!validR47SedimentSource(source))throw Error('HOLD R47 exact borrowed CC0 sediment source');
 // Two interlocking long fronts and low-frequency cloud streaks. Direction
 // is purely surface shading, not an inference about actual current flow.
 const P=positionWorld.xz,depth=attribute('vcShoreDepth','float');
 const u=dot(P,vec2(.910,.415)),v=dot(P,vec2(-.415,.910));
 const a=v.mul(3.30).add(sin(u.mul(.62)).mul(.75)).add(time.mul(.68));
 const b=v.mul(6.35).sub(u.mul(.47)).add(sin(u.mul(1.13)).mul(.43)).sub(time.mul(.89));
 const crestWave=sin(a).mul(.72).add(sin(b).mul(.28));
 const cloud=sin(u.mul(.205).add(cos(v.mul(.137)).mul(.82))).mul(.5).add(.5);
 const t=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
 const deep=t(.032,.126,.166),reflected=t(.405,.546,.563),waterGreen=t(.154,.346,.291);
 const ochreSilt=t(.548,.424,.254),darkBed=t(.276,.224,.147),foamLight=t(.801,.857,.800);
 // Distances from the exact visible land-cell polygon only. Far/unknown
 // edges get cap 1.7 and therefore zero shoal/sediment/contact terms.
 const shoal=float(1).sub(smoothstep(R47_DEPTH.shoalStart,R47_DEPTH.shoalEnd,depth));
 const silt=float(1).sub(smoothstep(R47_DEPTH.siltStart,R47_DEPTH.siltEnd,depth));
 const contact=float(1).sub(smoothstep(R47_DEPTH.contactStart,R47_DEPTH.contactEnd,depth));
 const crest=smoothstep(.34,.91,crestWave),trough=smoothstep(.23,.84,float(0).sub(crestWave));
 const skyRibbon=smoothstep(.26,.84,cloud);
 // One filtered existing source sample. This is dry-path photograph
 // reused as visual mineral/grit under tinted shallows, not a photo of
 // this water or actual underwater geometry. No additional GPU texture
 // allocation; one sampler binding/read in the water draw only.
 const photo=texture(source.photo,vec2(u.mul(.32),v.mul(.29)).add(vec2(.37,.19))).bias(float(1.35)).rgb;
 const grain=dot(photo,vec3(.25,.65,.10));
 const mineral=smoothstep(.095,.335,grain);
 let bed=mix(mix(darkBed,ochreSilt,mineral),photo.mul(vec3(.94,.77,.55)),.48);
 bed=bed.mul(float(.83).add(mineral.mul(.18)));
 // Reflection retained in the shallow film; photo pigment never bleeds
 // to deep/unknown water. Broken contact shimmer, not a geometric foam strip.
 let shade=mix(deep,reflected,skyRibbon.mul(.67).add(crest.mul(.12)));
 shade=mix(shade,mix(waterGreen,reflected,skyRibbon.mul(.23)),shoal.mul(.91));
 shade=mix(shade,bed,silt.mul(float(.86).sub(crest.mul(.17))));
 const openFoil=crest.mul(skyRibbon.mul(.64).add(.36)).mul(float(1).sub(silt.mul(.68)));
 const edgeFoil=contact.mul(smoothstep(.59,.94,crestWave.mul(.5).add(.5))).mul(smoothstep(.13,.37,grain));
 shade=shade.mul(float(1).sub(trough.mul(.14)));
 shade=mix(shade,foamLight,clamp(openFoil.mul(.27).add(edgeFoil.mul(.31)),0,.36));
 const m=new T.MeshStandardNodeMaterial({name:'VC_R47_CURRENT_NATIVE_PHOTO_SILT_WATER',side:T.DoubleSide});
 m.colorNode=shade;
 m.roughnessNode=mix(mix(float(.285),float(.55),shoal),float(.19),crest.mul(.64));
 m.metalness=.025;
 const nx=cos(a).mul(.115).add(cos(b).mul(.047)),nz=cos(b).mul(.111).sub(cos(a).mul(.022));
 m.normalNode=normalMap(vec3(nx.add(.5),nz.add(.5),1),vec2(.43,.43));
 // Keep old marker name meaningful for existing evidence consumers; new
 // scope is distinct and no R39 rendered pixel claim is carried over.
 m.userData.actualR37RiverSurface={sameCurrentShoreDepthMetres:R47_DEPTH.cap,siltNearMetres:R47_DEPTH.siltEnd,elongatedSpecularRippleAndDepthReflection:true,foliageAndNavigabilityUnchanged:true,noAddedSamplerDrawOrGeometry:false,noAddedDrawOrGeometry:true,r47SupersedesR39:true,phonePerformanceUnmeasured:true};
 m.userData.actualR47WaterSource={schema:R47_WATER_SCHEMA,photoSHA:R47_SEDIMENT_SHA,photoBytes:R47_SEDIMENT_BYTES,photoAuthor:'Rob Tuytel',photoLicense:'CC0 1.0',actualBorrowedExistingVerifiedTexture:true,oneAdditionalSamplerBindingInWaterMaterial:1,oneFilteredPhotoSampleNode:1,actualCompiledWaterSamplerReadsUnmeasured:true,noNewTextureDecodeAllocationOrDraw:true,noGeometryOrRoadChange:true,depthCapMetres:R47_DEPTH.cap,shoalEndMetres:R47_DEPTH.shoalEnd,siltEndMetres:R47_DEPTH.siltEnd,contactEndMetres:R47_DEPTH.contactEnd,actualPhysicalDepthOrFlowOrReflection:false,visualAdmission:false};
 return m;
}
