/** Existing licensed meadow texels, native habitat, already admitted paint gate.
 * Replace the old uniform ground-cover tint with larger coherent root/leaf
 * carpets. No new texture read, shader sampler, terrain vertex or fog gate. */
import {float,vec3,mix,smoothstep,clamp,dot} from 'three/tsl';
export function r46GroundcoverMaterial({pasture,graze,photoHue,photoClump,photoBroad,habitat,detail}){
 // Photo luminance profile provides imperfect contour detail. Broad coherent
 // wet/fallow habitat sets actual local patch distribution, not pixel noise.
 const photoContrast=clamp(dot(photoClump.sub(photoBroad),vec3(.23,.68,.09)).mul(2.45),-.30,.30);
 const cover=smoothstep(.25,.78,habitat.drift.mul(.64).add(habitat.lush.mul(.36)).add(photoContrast.mul(.27)));
 const grazed=smoothstep(.44,.80,habitat.ridge.add(detail.mul(.17))).mul(float(1).sub(cover.mul(.82)));
 const root=smoothstep(.045,.18,float(0).sub(photoContrast)).mul(cover);
 const crown=smoothstep(.015,.22,photoContrast).mul(cover);
 const leaf=mix(graze,photoHue.mul(vec3(.74,1.13,.65)),.46);
 const mat=mix(leaf.mul(vec3(.70,.86,.65)),leaf.mul(vec3(1.17,1.08,.80)),smoothstep(.12,.70,cover));
 let tone=mix(pasture,mat,cover.mul(.68));
 tone=mix(tone,mix(graze,photoHue.mul(vec3(1.07,1.06,.83)),.39),grazed.mul(.54));
 // Broad dark rosette bedding with interrupted gilded crowns uses actual
 // source contrast, never invents roads, stock, elevation or solid land.
 tone=mix(tone,tone.mul(vec3(.74,.85,.71)),root.mul(.41));
 tone=mix(tone,tone.mul(vec3(1.16,1.10,.89)),crown.mul(.33));
 return {tone,cover,root,crown};
}
