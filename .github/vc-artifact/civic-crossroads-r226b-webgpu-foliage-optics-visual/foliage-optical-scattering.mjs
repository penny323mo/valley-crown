/** Opt-in physical light scattering on the exact licensed original masked
 * leaves only. No different albedo/opacity/geometry/wind or resource state. */
import * as T from 'three/webgpu';
import {materialColor,float} from 'three/tsl';
const F={
 beech:{name:'beech_leaves_lod2',specular:.16,attenuation:.15,scale:2.5,distortion:.32,ambient:.075,power:2.15},
 spruce:{name:'spruce_needles_lod2',specular:.12,attenuation:.105,scale:2.15,distortion:.29,ambient:.060,power:2.2},
 pine:{name:'pine_needles_lod2',specular:.12,attenuation:.115,scale:2.3,distortion:.30,ambient:.060,power:2.2}
};
export function createFoliageOpticalMaterial({source,species,renderer}){
 const a=F[species],ck=(x,m)=>{if(!x)throw Error('HOLD actual original foliage optical '+m)};ck(renderer.backend?.isWebGPUBackend===true&&typeof T.MeshSSSNodeMaterial==='function','explicit actual experimental SSS WebGPU only');
 ck(a&&source.name===a.name&&source.isMeshPhysicalMaterial===true&&source.map&&source.normalMap&&source.side===T.DoubleSide&&!source.transparent&&source.opacity===1&&Math.abs(source.alphaTest-.5)<1e-6,'exact original leaf mask/material');
 ck(Math.abs(source.roughness-.8)<1e-6&&source.metalness===0&&Math.abs(source.specularIntensity-a.specular)<1e-6&&source.specularColor?.toArray().every(x=>Math.abs(x-1)<1e-6),'exact original leaf PBR/specular');
 ck(!source.roughnessMap&&!source.metalnessMap&&!source.aoMap&&!source.alphaMap&&!source.emissiveMap&&source.emissive?.toArray().every(x=>x===0)&&source.transmission===0&&source.clearcoat===0&&source.sheen===0&&!source.specularIntensityMap&&!source.specularColorMap,'actual absent other optical channels');
 const material=new T.MeshSSSNodeMaterial({name:'VC_R226_REAL_LEAF_SSS_'+species,color:source.color.clone(),map:source.map,normalMap:source.normalMap,normalMapType:source.normalMapType,normalScale:source.normalScale.clone(),roughness:source.roughness,metalness:source.metalness,ior:source.ior,specularIntensity:source.specularIntensity,specularColor:source.specularColor.clone(),opacity:source.opacity,side:source.side,alphaTest:source.alphaTest,transparent:false,vertexColors:source.vertexColors,depthWrite:source.depthWrite,depthTest:source.depthTest,alphaToCoverage:source.alphaToCoverage,fog:source.fog,toneMapped:source.toneMapped});
 // Use actual source texture-driven diffuse spectral color as scattering
 // color rather than a fixed green tint. Three's original direct lighting
 // model modulates this by current real light direction and attenuation;
 // no glowing emissive layer, no altered alpha edges or geometry.
 material.thicknessColorNode=materialColor.rgb;
 material.thicknessDistortionNode=float(a.distortion);material.thicknessAmbientNode=float(a.ambient);material.thicknessAttenuationNode=float(a.attenuation);material.thicknessPowerNode=float(a.power);material.thicknessScaleNode=float(a.scale);
 ck(material.useSSS&&material.map===source.map&&material.normalMap===source.normalMap&&material.alphaTest===source.alphaTest&&material.side===source.side&&material.roughness===source.roughness&&material.specularIntensity===source.specularIntensity&&material.color.equals(source.color),'material transfer exact');
 return{material,proof:{species,source_material:source.name,actual_source_alpha_test:source.alphaTest,actual_source_roughness:source.roughness,actual_source_specular:source.specularIntensity,original_base_map_same:true,original_normal_map_same:true,original_opacity_and_side_same:true,actual_direct_light_scattering:true,new_emissive_light:false,coefficients:{distortion:a.distortion,ambient:a.ambient,attenuation:a.attenuation,power:a.power,scale:a.scale},original_geometry_unchanged:true,public:false}};
}
