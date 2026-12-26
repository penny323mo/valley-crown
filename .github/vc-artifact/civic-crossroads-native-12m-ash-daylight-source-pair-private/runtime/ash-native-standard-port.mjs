/** Actual native standard material source resolver, pending measured Ash
 * native acquisition. Unknown enabled material features HOLD, no fallback. */
import * as T from 'three/webgpu';
import {texture,positionLocal,positionWorld,positionView,normalLocal,normalWorldGeometry,normalViewGeometry,attribute,uv,vec2,vec3,float,step,mix,sign} from 'three/tsl';
const F=(v,m)=>{if(!v)throw Error('HOLD actual Ash native standard '+m)};
const read=(p,k)=>{F(Object.hasOwn(p,k),'missing source property '+k);return p[k].value};
const optional=(p,k,d)=>Object.hasOwn(p,k)?p[k].value:d;
const scalar=(p,k)=>{const x=read(p,k);F(Number.isFinite(x),k+' finite');return x};
const rgb=v=>{F(Array.isArray(v)&&v.length===4&&v.every(Number.isFinite),'exact source RGBA');const c=new T.Color().setRGB(v[0],v[1],v[2],T.SRGBColorSpace);return vec3(c.r,c.g,c.b)};
const linear=c=>mix(c.div(12.92),c.add(.055).div(1.055).pow(2.4),step(vec3(.04045),c));
const channel=(n,k)=>{if(k===0)return n.r;if(k===1)return n.g;if(k===2)return n.b;if(k===3)return n.a;if(k===4)return n.rgb.dot(vec3(.299,.587,.114));throw Error('HOLD native texture channel '+k)};
const side=n=>{F([0,1,2].includes(n),'native cull enum');return [T.FrontSide,T.BackSide,T.DoubleSide][n]};
function mappedNormal(coord,tn,gain){
 const n=normalViewGeometry.normalize(),dx=positionView.dFdx(),dy=positionView.dFdy(),ux=coord.dFdx(),uy=coord.dFdy(),det=ux.x.mul(uy.y).sub(ux.y.mul(uy.x)),sg=sign(det);
 const t0=dx.mul(uy.y).sub(dy.mul(ux.y)).mul(sg),b0=dy.mul(ux.x).sub(dx.mul(uy.x)).mul(sg),t=t0.sub(n.mul(n.dot(t0))),b=b0.sub(n.mul(n.dot(b0)));
 const ok=step(float(1e-8),det.abs()).mul(step(float(1e-8),t.length())).mul(step(float(1e-8),b.length()));
 return n.add(t.div(t.length().max(1e-8)).mul(tn.x).add(b.div(b.length().max(1e-8)).mul(tn.y)).mul(gain).mul(ok)).normalize();
}
export async function portActualAshStandard({renderer,materialCapture,textureFor,geometryEvidence}){
 F(renderer?.backend?.isWebGPUBackend===true,'explicit WebGPU');
 const p=materialCapture?.properties,maps=materialCapture?.textures;F(p&&maps&&geometryEvidence?.actual_source_streams_verified,'exact actual source streams/material descriptor');
 for(const k of ['clearcoat_enabled','detail_enabled','heightmap_enabled','subsurf_scatter_enabled','refraction_enabled','rim_enabled','anisotropy_enabled','backlight_enabled','uv2_triplanar','no_depth_test'])F(!optional(p,k,false),'unported actual enabled '+k);
 const transparency=scalar(p,'transparency'),filter=scalar(p,'texture_filter'),cull=scalar(p,'cull_mode');
 F([0,1,2].includes(transparency)&&Number.isInteger(filter)&&filter>=0&&filter<=5,'supported native alpha/filter');
 // Existing native role source uses per-pixel PBR. Reject actual unshaded
 // or other modes rather than converting silently to another material.
 F(optional(p,'shading_mode',1)===1&&optional(p,'depth_draw_mode',0)===0,'actual per-pixel opaque-depth source');
 const tri=read(p,'uv1_triplanar')===true,world=optional(p,'uv1_world_triplanar',false)===true,scale=read(p,'uv1_scale'),offset=read(p,'uv1_offset');
 F(scale.length===3&&offset.length===3&&scale.every(Number.isFinite)&&offset.every(Number.isFinite),'native UV transform');
 if(!tri&&Object.keys(maps).length)F(geometryEvidence.uv===true,'actual source UV stream required');
 if(read(p,'vertex_color_use_as_albedo'))F(geometryEvidence.colorRGBA===true,'actual source color RGBA required');
 const uvCoord=vec2(uv().x.mul(scale[0]).add(offset[0]),uv().y.mul(scale[1]).add(offset[1])),pos=(world?positionWorld:positionLocal).mul(vec3(...scale)).add(vec3(...offset)),ng=(world?normalWorldGeometry:normalLocal).abs().pow(float(optional(p,'uv1_triplanar_sharpness',1))),w=ng.div(ng.x.add(ng.y).add(ng.z).max(.000001)),coords=[vec2(pos.z,pos.y),vec2(pos.x,pos.z),vec2(pos.x,pos.y)];
 const load=async(k,srgb)=>maps[k]?await textureFor(maps[k],srgb,filter,optional(p,'texture_repeat',true)):null;
 const [al,no,ro,me,ao,em]=await Promise.all([load('albedo_texture',true),load('normal_texture',false),load('roughness_texture',false),load('metallic_texture',false),load('ao_texture',false),load('emission_texture',true)]);
 for(const k of Object.keys(maps))F(['albedo_texture','normal_texture','roughness_texture','metallic_texture','ao_texture','emission_texture'].includes(k),'unported actual standard map '+k);
 const sample=t=>tri?texture(t,coords[0]).mul(w.x).add(texture(t,coords[1]).mul(w.y)).add(texture(t,coords[2]).mul(w.z)):texture(t,uvCoord);
 const color=read(p,'albedo_color'),m=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_ASH_NATIVE_STANDARD',side:side(cull),transparent:transparency===1,vertexColors:false});
 let c=rgb(color);
 if(read(p,'vertex_color_use_as_albedo')){let v=attribute('color','vec4').rgb;if(read(p,'vertex_color_is_srgb'))v=linear(v);c=c.mul(v);}
 m.colorNode=al?c.mul(sample(al).rgb):c;m.opacityNode=float(color[3]);if(al&&transparency!==0)m.opacityNode=m.opacityNode.mul(sample(al).a);
 if(transparency===2)m.alphaTest=scalar(p,'alpha_scissor_threshold');
 m.roughnessNode=ro?float(scalar(p,'roughness')).mul(channel(sample(ro),scalar(p,'roughness_texture_channel'))):float(scalar(p,'roughness'));
 m.metalnessNode=me?float(scalar(p,'metallic')).mul(channel(sample(me),scalar(p,'metallic_texture_channel'))):float(scalar(p,'metallic'));
 if(ao&&read(p,'ao_enabled'))m.aoNode=channel(sample(ao),scalar(p,'ao_texture_channel'));
 if(no&&read(p,'normal_enabled')){
  const gain=float(scalar(p,'normal_scale'));
  if(tri){const q=coords.map(c=>mappedNormal(c,texture(no,c).rgb.mul(2).sub(1),gain));m.normalNode=q[0].mul(w.x).add(q[1].mul(w.y)).add(q[2].mul(w.z)).normalize();}
  else m.normalNode=mappedNormal(uvCoord,texture(no,uvCoord).rgb.mul(2).sub(1),gain);
 }
 if(optional(p,'emission_enabled',false)){m.emissiveNode=rgb(read(p,'emission')).mul(scalar(p,'emission_energy_multiplier'));if(em)m.emissiveNode=m.emissiveNode.mul(sample(em).rgb);}
 // Godot native specular coefficient vs Three dielectric F0. This is a
 // physically bounded mapping, not a claim of byte-equivalent BRDF.
 m.specularIntensityNode=float(Math.min(4,4*scalar(p,'metallic_specular')**2));
 return {material:m,actual_native_standard_descriptor:true,actual_source_texture_math:true,actual_native_brdf_equivalence:false};
}
