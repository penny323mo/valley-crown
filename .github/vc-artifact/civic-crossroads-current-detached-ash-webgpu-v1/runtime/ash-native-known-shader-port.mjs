/** Exact known native Ash matte-cap and native authored market roof
 * material ports. Source textures/parameters supplied only by exact audit.
 * Source arithmetic is preserved; Godot/Three BRDF parity requires real render. */
import * as T from 'three/webgpu';
import {texture,positionWorld,normalWorldGeometry,transformNormalToView,attribute,uv,vec2,vec3,float,step,mix,smoothstep,fwidth} from 'three/tsl';
const CAP='6e5944da97cffc116fcb391ca88830d6f987694f46b75423ac5ee3de41f62332',ROOF='7986fcc88dd734f989f42eb435ed34a57561c382073f7ead1c5e1113e0648251';
const check=(v,m)=>{if(!v)throw Error('HOLD actual Ash shader '+m)};
const num=(p,k)=>{const v=p[k]?.value;check(Number.isFinite(v),k+' uniform');return v};
const col=(p,k)=>{const raw=p[k]?.value,v=(k==='verge_color'&&raw===null&&p[k]?.typed===0)?[.28,.22,.15]:raw;check(Array.isArray(v)&&[3,4].includes(v.length)&&v.every(Number.isFinite),k+' source color (including source-literal unset verge default)');const c=new T.Color().setRGB(v[0],v[1],v[2],T.SRGBColorSpace);return vec3(c.r,c.g,c.b);};
const srgb=c=>mix(c.mul(12.92),c.max(0).pow(1/2.4).mul(1.055).sub(.055),step(vec3(.0031308),c));
const linear=c=>mix(c.div(12.92),c.add(.055).div(1.055).pow(2.4),step(vec3(.04045),c));
const floorPulse=(at,w)=>at.floor().mul(w).add(at.fract().min(w));
const coverage=(at,span,w)=>{const s=span.max(.001);return floorPulse(at.add(s.mul(.5)),w).sub(floorPulse(at.sub(s.mul(.5)),w)).div(s).clamp(0,1)};
const hash2=p=>{const q=vec3(p.x,p.y,p.x).mul(.1031).fract(),r=q.add(q.dot(vec3(q.y,q.z,q.x).add(33.33)));return r.x.add(r.y).mul(r.z).fract()};
const grit=p=>{const i=p.floor(),f=p.fract(),z=f.mul(f).mul(vec2(3,3).sub(f.mul(2)));return mix(mix(hash2(i),hash2(i.add(vec2(1,0))),z.x),mix(hash2(i.add(vec2(0,1))),hash2(i.add(vec2(1,1))),z.x),z.y)};
export async function portActualAshKnownShader({renderer,descriptor,textureFor,shaderBytesVerified}){
 check(renderer?.backend?.isWebGPUBackend===true&&shaderBytesVerified===true,'actual WebGPU and exact fetched shader bytes');
 const c=descriptor?.shader_code?.sha256,p=descriptor.parameters;
 if(c===CAP){
  check(descriptor.shader_path==='res://frontier_v16_crossroads_ash_matte_cap.gdshader','matte cap actual path');
  const ss=num(p,'side_scale'),cs=num(p,'cap_scale'),sr=num(p,'side_relief'),cr=num(p,'cap_relief');
  check([.20,.30].some(x=>Math.abs(x-ss)<1e-6)&&Math.abs(cs-.82)<1e-6&&Math.abs(sr-.19)<1e-6&&Math.abs(cr-.065)<1e-6,'native exact matte cap uniforms');
  const [sd,sn,cd,cn]=await Promise.all([['side_diff',true],['side_normal',false],['cap_diff',true],['cap_normal',false]].map(([k,s])=>textureFor(p[k]?.texture,s)));
  check([sd,sn,cd,cn].every(t=>t?.isTexture),'actual source photo samplers');
  const n=normalWorldGeometry.normalize(),q=positionWorld,top=smoothstep(.52,.90,n.y.max(0)),a=n.abs().pow(vec3(4,4,4)),w=a.div(a.x.add(a.y).add(a.z).max(.0001));
  const ux=vec2(q.z,q.y).mul(ss),uy=vec2(q.x,q.z).mul(ss),uz=vec2(q.x,q.y).mul(ss);
  const side=srgb(texture(sd,ux).rgb).mul(w.x).add(srgb(texture(sd,uy).rgb).mul(w.y)).add(srgb(texture(sd,uz).rgb).mul(w.z)).mul(.68).add(vec3(.74,.67,.55).mul(.32)).clamp(.10,.85);
  const tiled=vec2(q.x,q.z).mul(cs).fract(),mirrored=vec2(1,1).sub(tiled.mul(2).sub(vec2(1,1)).abs()),cu=vec2(.38,.74).add(mirrored.mul(.24));
  const weather=srgb(texture(cd,cu).rgb),mineral=weather.dot(vec3(.2126,.7152,.0722));
  const cap=vec3(.37,.35,.32).add(mineral.sub(.42).mul(.55)).add(weather.sub(vec3(mineral)).mul(.23)).clamp(.20,.57);
  const nx=texture(sn,ux).rg.mul(2).sub(1),ny=texture(sn,uy).rg.mul(2).sub(1),nz=texture(sn,uz).rg.mul(2).sub(1);
  const photo=vec3(0,nx.y,nx.x).mul(w.x).add(vec3(ny.x,0,ny.y).mul(w.y)).add(vec3(nz.x,nz.y,0).mul(w.z));
  const cx=texture(cn,cu).rg.mul(2).sub(1),sign=vec2(1,1).sub(step(vec2(.5,.5),tiled).mul(2)),ct=vec3(cx.x.mul(sign.x),0,cx.y.mul(sign.y));
  const relief=mix(photo.mul(sr),ct.mul(cr),top),worldNormal=n.add(relief.sub(n.mul(n.dot(relief)))).normalize();
  const m=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_ASH_MATTE_CAP',side:T.FrontSide,transparent:false,vertexColors:false});m.colorNode=linear(mix(side,cap,top));m.normalNode=transformNormalToView(worldNormal);m.roughnessNode=mix(.94,.99,top);m.metalnessNode=float(0);
  // Godot dielectric specular is source .055/.025. The Three BRDF is not
  // numerically identical; use bounded dielectric F0 mapping and audit actual.
  m.specularIntensityNode=mix(.055,.025,top).pow(2).mul(4);
  return {material:m,actual_source_shader:c,actual_exact_texture_arithmetic:true,actual_brdf_equivalence:false,actual_requires_rigid_world_metre_source:true};
 }
 if(c===ROOF){
  check(descriptor.shader_path==='res://frontier_roof.gdshader','actual native roof path');
  const clay=num(p,'clay');check(clay===0||clay===1,'actual roof kind');
  const code=attribute('color','vec4').rg,phase=code.y,v=uv(),meters=fwidth(v),wear=grit(v.mul(vec2(1.7,2.2)).add(vec2(phase.mul(1.8),.2))).sub(.5);
  const pitch=mix(vec2(.25,.156),vec2(.205,.155),clay),layer=v.div(pitch),foot=meters.div(pitch),detail=float(1).sub(smoothstep(.28,.83,foot.x.max(foot.y))),row=layer.y.floor(),bond=layer.x.add(row.mod(2).mul(.5));
  const overlap=coverage(layer.y,foot.y,.11).sub(.11),joint=coverage(bond,foot.x,.064).sub(.064),tile=hash2(vec2(bond.floor(),row)).sub(.5),moss=smoothstep(.56,.83,grit(v.mul(vec2(1.45,2)).add(vec2(phase,2.6))));
  const roof=col(p,'base_color').mul(float(1).add(wear.mul(.16)).add(phase.sub(.5).mul(.024)).sub(overlap.mul(.17)).add(detail.mul(tile.mul(.078).sub(joint.mul(.095))))),r=mix(roof,roof.mul(vec3(.79,.85,.76)),moss.mul(.38));
  const board=col(p,'verge_color').mul(float(.88).add(wear.add(.5).mul(.16)));
  const m=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_NATIVE_MARKET_ROOF',side:T.FrontSide,transparent:false,vertexColors:false});m.colorNode=mix(r,board,code.x);m.roughnessNode=float(.96);m.metalnessNode=float(0);m.specularIntensityNode=float(0);
  return {material:m,actual_source_shader:c,actual_exact_derivative_course_math:true,actual_requires_source_flat_color_rg_per_triangle:true,actual_brdf_equivalence:false};
 }
 throw Error('HOLD exact native Ash shader not yet ported '+c);
}
