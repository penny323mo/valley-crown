/** Exact actual Ash signal-cote and native ground shader port. Native source
 * texture/surface proof mandatory; BRDF/pixel equivalence awaits actual GPU. */
import * as T from 'three/webgpu';
import {texture,positionLocal,positionWorld,positionView,normalLocal,normalViewGeometry,attribute,uv,vec2,vec3,float,step,mix,smoothstep,sign} from 'three/tsl';
const ROLE='bcfdaf9f64103d31e26549f6ce3f0f1df9865696ab05596641e2eeb99757404f',GROUND='bf28e6a5fa181e87e2783df99c88272f22e3e6ef1874c6230efb7d590f81a92d';
const V=(x,m)=>{if(!x)throw Error('HOLD actual Ash additional shader '+m)};
const linear=c=>mix(c.div(12.92),c.add(.055).div(1.055).pow(2.4),step(vec3(.04045),c));
function projectedNormal(coord,tn,gain){
 const n=normalViewGeometry.normalize(),dx=positionView.dFdx(),dy=positionView.dFdy(),ux=coord.dFdx(),uy=coord.dFdy(),det=ux.x.mul(uy.y).sub(ux.y.mul(uy.x)),s=sign(det);
 const t0=dx.mul(uy.y).sub(dy.mul(ux.y)).mul(s),b0=dy.mul(ux.x).sub(dx.mul(uy.x)).mul(s);
 const t=t0.sub(n.mul(n.dot(t0))),b=b0.sub(n.mul(n.dot(b0)));
 const ok=step(float(1e-8),det.abs()).mul(step(float(1e-8),t.length())).mul(step(float(1e-8),b.length()));
 return n.add(t.div(t.length().max(1e-8)).mul(tn.x).add(b.div(b.length().max(1e-8)).mul(tn.y)).mul(gain).mul(ok)).normalize();
}
export async function portActualAshSignal({renderer,descriptor,textureFor,shaderBytesVerified,geometryEvidence}){
 V(renderer?.backend?.isWebGPUBackend===true&&shaderBytesVerified&&descriptor.shader_code.sha256===ROLE&&descriptor.shader_path==='res://frontier_realm_role_finish.gdshader','exact native signal-cote source');
 V(geometryEvidence.uv&&geometryEvidence.colorRGBA&&geometryEvidence.flatRoleUV,'actual flat role-coded source UV and color');
 const p=descriptor.parameters,scale=p.physical_model_scale?.value;V(Number.isFinite(scale)&&Math.abs(scale-.48)<1e-6,'actual .48 signal-cote model scale');
 const [sm,wm,rm,sn,wn,rn,arm]=await Promise.all([['stone_base',true,5],['wood_base',true,1],['roof_base',true,1],['stone_normal',false,5],['wood_normal',false,1],['roof_normal',false,1],['stone_arm',false,5]].map(([k,s,f])=>textureFor(p[k].texture,s,f,true)));
 V([sm,wm,rm,sn,wn,rn,arm].every(x=>x?.isTexture),'actual seven source texture maps');
 const tag=uv().x,q=positionLocal,n=normalLocal.abs(),x=step(n.z,n.x),y=step(float(.55),n.y),plane=mix(mix(vec2(q.x,q.y),vec2(q.z,q.y),x),vec2(q.x,q.z),y);
 const st=float(1).sub(step(float(.5),tag)),wo=step(float(.5),tag).mul(float(1).sub(step(float(1.5),tag))),rf=step(float(1.5),tag).mul(float(1).sub(step(float(2.5),tag)));
 const tile=mix(mix(float(1.30),float(1.05),wo),float(1.55),st),coord=plane.mul(scale).div(tile),foot=coord.dFdx().length().max(coord.dFdy().length()),coverage=float(1).sub(smoothstep(.045,.14,foot)),paint=attribute('color','vec4').rgb.max(0).pow(2.2);
 const mat=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_ASH_SIGNAL_COTE',side:T.DoubleSide,transparent:false,vertexColors:false});
 mat.colorNode=paint.add(texture(sm,coord).rgb.sub(paint).mul(st).mul(.68)).add(texture(wm,coord).rgb.sub(paint).mul(wo).mul(.58).mul(coverage)).add(texture(rm,coord).rgb.sub(paint).mul(rf).mul(.62).mul(coverage));
 const a=texture(arm,coord);mat.aoNode=float(1).add(a.r.sub(1).mul(.60).mul(st));mat.roughnessNode=float(.96).add(mix(float(.92),a.g,.55).sub(.96).mul(st)).add(float(.88).sub(.96).mul(wo.add(rf)));mat.metalnessNode=float(0);mat.specularIntensityNode=float(4*.06**2);
 const tn=texture(sn,coord).rgb.mul(2).sub(1).mul(st).add(texture(wn,coord).rgb.mul(2).sub(1).mul(wo)).add(texture(rn,coord).rgb.mul(2).sub(1).mul(rf));mat.normalNode=projectedNormal(coord,tn,st.mul(.23).add(wo.mul(.19).add(rf.mul(.20)).mul(coverage)));
 return {material:mat,actual_source_shader:ROLE,actual_exact_texture_arithmetic:true,actual_native_brdf_equivalence:false};
}
// Exact per-instance authorization mask. The original native house apron extends
// beyond the paid footprint; unlike native cosmetics, never display this outside
// current admitted cells. Source surface geometry itself is unchanged.
export function portActualAshGround({renderer,descriptor,shaderBytesVerified,row,terrain}){
 V(renderer?.backend?.isWebGPUBackend===true&&shaderBytesVerified&&descriptor.shader_code.sha256===GROUND&&descriptor.shader_path==='','exact native ground shader source');
 V(terrain.hex===false&&Math.abs(terrain.cell_m-.85)<1e-6&&row.cells.length>0,'exact actual square footprint');
 const v=descriptor.parameters?.treatment,mode=v?.typed===0&&v.value===null?0:v?.value;V(mode===0||mode===1,'exact native treatment or literal source default');
 const min=[Math.min(...row.cells.map(c=>c[0])),Math.min(...row.cells.map(c=>c[1]))],max=[Math.max(...row.cells.map(c=>c[0])),Math.max(...row.cells.map(c=>c[1]))],w=max[0]-min[0]+1,h=max[1]-min[1]+1;
 const maskBytes=new Uint8Array(w*h);for(const [x,z] of row.cells)maskBytes[(z-min[1])*w+x-min[0]]=255;
 const mask=new T.DataTexture(maskBytes,w,h,T.RedFormat,T.UnsignedByteType);mask.minFilter=mask.magFilter=T.NearestFilter;mask.wrapS=mask.wrapT=T.ClampToEdgeWrapping;mask.generateMipmaps=false;mask.flipY=false;mask.colorSpace=T.NoColorSpace;mask.needsUpdate=true;
 const wp=positionWorld.xz,cell=wp.div(.85).add(.5).floor(),off=cell.sub(vec2(...min)),allowed=step(0,off.x).mul(step(0,off.y)).mul(float(1).sub(step(w,off.x))).mul(float(1).sub(step(h,off.y))).mul(texture(mask,off.add(.5).div(vec2(w,h))).r);
 const p=uv().mul(2).sub(1),variation=float(.55).add(wp.x.mul(7.3).add(wp.y.mul(4.8)).sin().mul(.20)).add(wp.y.mul(13.3).sub(wp.x.mul(15.1)).sin().mul(.15));
 const rect=p.x.abs().max(p.y.abs()),sh=float(1).sub(smoothstep(.56,.95,rect.add(variation.mul(.05)))),radial=float(1).sub(smoothstep(.12,.94,p.mul(vec2(.93,1)).length()));
 const mat=new T.MeshBasicNodeMaterial({name:'ACTUAL_ASH_SOURCE_CURRENT_GROUND',side:T.DoubleSide,transparent:true,depthWrite:false,toneMapped:false,forceSinglePass:true});
 if(mode===0){mat.colorNode=linear(vec3(.055,.047,.036));mat.opacityNode=sh.mul(.48).mul(allowed);}
 else{const damp=vec3(.19,.155,.117),spacing=wp.y.mul(13).add(wp.x.mul(7)).sin().mul(.07),track=float(1).sub(smoothstep(.05,.21,p.x.add(spacing).abs().sub(.26).abs())).mul(radial),blend=variation.mul(.62).add(track.mul(.38));mat.colorNode=linear(mix(damp.mul(.67),damp.mul(1.15),blend));mat.opacityNode=radial.mul(float(.30).add(track.mul(.25))).mul(allowed);}
 return {material:mat,mask,actual_source_shader:GROUND,actual_exact_current_ground_clipped:true,actual_native_pixel_equivalence:false};
}