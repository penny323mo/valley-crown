/** Exact source-scoped TSL presentation port for native construction soil.
 * Source ground world phase, original measured texture pixels, actual geometry.
 * No simulation, no payment, no inferred halted state; source-only until GPU QA. */
import * as T from 'three/webgpu';
import {positionWorld,uniform,vec2,vec3,float,texture,mix,sin,dot,clamp,floor,fract} from 'three/tsl';
const C=(v,m)=>{if(!v)throw Error('HOLD actual construction soil '+m)};
export const ACTUAL_CONSTRUCTION_SHADER_SHA256='fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb';
export const EXACT_EXISTING_EARTH_PNG_SHA256='25900218d94eaba1d7ab76b33ea9e342cebccf3c8a7d5f19c4737f7d2dc2eece';
export const ACTUAL_NATIVE_DECODED_RGB_SHA256='b399a40e8d4c6aad6fb7592739fd156fb73ab9e228afaa050ada20640bc6738a';
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
export async function createActualConstructionSoil({earthPngBytes,actualSourceShaderSha256,actualHalted}){
 C(actualSourceShaderSha256===ACTUAL_CONSTRUCTION_SHADER_SHA256&&typeof actualHalted==='boolean','exact native source/actual halted boolean');C(earthPngBytes instanceof ArrayBuffer&&await H(earthPngBytes)===EXACT_EXISTING_EARTH_PNG_SHA256,'exact existing decoded-identical source earth PNG');
 const bitmap=await createImageBitmap(new Blob([earthPngBytes],{type:'image/png'}));C(bitmap.width===512&&bitmap.height===512,'actual native source pixel dimensions');
 const tex=new T.Texture(bitmap);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.anisotropy=4;tex.needsUpdate=true;
 const halted=uniform(actualHalted?1:0);const hash2=p=>fract(sin(dot(p,vec2(89.15,44.73))).mul(47915.9));
 const broad=p=>{const i=floor(p),f0=fract(p),f=f0.mul(f0).mul(vec2(3).sub(f0.mul(2)));return mix(mix(hash2(i),hash2(i.add(vec2(1,0))),f.x),mix(hash2(i.add(vec2(0,1))),hash2(i.add(vec2(1,1))),f.x),f.y)};
 const p=positionWorld.xz,stone=texture(tex,p.mul(.91)).rgb,wear=broad(p.mul(.7)).add(broad(p.mul(2.8)).mul(.28));const earth=mix(vec3(.25,.20,.145),vec3(.49,.415,.30),clamp(wear.mul(.76),0,1));const albedo=mix(earth,stone.mul(vec3(.76,.72,.66)),.48);const colorNode=mix(albedo,vec3(.39,.26,.135),halted.mul(.15));
 const material=new T.MeshPhysicalNodeMaterial({name:'VC_ACTUAL_NATIVE_CONSTRUCTION_SOIL_PORT',side:T.DoubleSide,transparent:false,roughness:.97,metalness:0});material.colorNode=colorNode;material.roughnessNode=float(.97);material.metalnessNode=float(0);material.specularIntensityNode=float(0);
 return {material,sourceShaderSha256:ACTUAL_CONSTRUCTION_SHADER_SHA256,sourceEarthSha256:EXACT_EXISTING_EARTH_PNG_SHA256,actualHalted,actualNativeBRDFEquivalence:false,actualSourceColorAlgebraPreserved:true,setHalted(actual){C(typeof actual==='boolean','actual halted state only');halted.value=actual?1:0},dispose(){material.dispose();tex.dispose();bitmap.close()}};
}
