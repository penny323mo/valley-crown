/** Known but non-current ground only. The existing geometry groups3/4/5
 * are exact native explored terrain; no roads, resources, sites, actors,
 * remembered ridge geometry or hidden data enter this presentation. */
import * as T from 'three/webgpu';
import {positionWorld,vec2,vec3,float,texture,clamp,smoothstep,dot,mix,color} from 'three/tsl';
const ck=(q,m)=>{if(!q)throw Error('HOLD exact known explored terrain memory '+m);};
const palette=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
export function createExploredTerrainMemoryMaterials({renderer,meadow,earth}){
 ck(renderer.backend?.isWebGPUBackend===true&&meadow?.isTexture&&earth?.isTexture&&meadow.colorSpace===T.SRGBColorSpace&&earth.colorSpace===T.SRGBColorSpace,'actual private WebGPU and exact already admitted source photographs');
 const P=positionWorld.xz,Q=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // Surveyed countryside retains landscape texture but no current object
 // shadows, artificial roads, field symbols, PBR specular or current detail.
 // Muted matte memory uses actual ground photos at two physical scales.
 function remembered(tex,lo,hi,tint){
  const near=texture(tex,Q.mul(.25).add(vec2(.19,.71))).rgb;
  const broad=texture(tex,P.mul(.073).add(vec2(.47,.21))).rgb;
  const y=dot(near,vec3(.23,.68,.09)),b=dot(broad,vec3(.23,.68,.09));
  const coverage=smoothstep(.035,.37,b.mul(.72).add(y.mul(.28)));
  const grain=clamp(y.sub(b).mul(.50),-.08,.075);
  const neutral=mix(lo,hi,coverage).mul(float(1).add(grain));
  return mix(neutral,mix(palette(.23,.24,.21),tint,.48),.12);
 }
 const ground=new T.MeshBasicNodeMaterial({name:'VC_NATIVE_KNOWN_EXPLORED_ONLY_MEADOW',side:T.DoubleSide});
 ground.colorNode=remembered(meadow,palette(.20,.235,.18),palette(.385,.415,.32),palette(.33,.36,.28));
 const water=new T.MeshBasicNodeMaterial({name:'VC_NATIVE_KNOWN_EXPLORED_ONLY_WATER',side:T.DoubleSide});water.colorNode=palette(.18,.25,.27);
 const highland=new T.MeshBasicNodeMaterial({name:'VC_NATIVE_KNOWN_EXPLORED_ONLY_HIGHLAND',side:T.DoubleSide});
 highland.colorNode=remembered(earth,palette(.24,.23,.20),palette(.40,.385,.335),palette(.34,.33,.29));
 // Material group assignment remains solely native known+explored and
 // non-current. Current PBR and existing physical charcoal veil unmodified.
 return [ground,water,highland];
}
