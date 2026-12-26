/** Private Ash fortress close material candidate. Existing qualified body/trim
 * geometry, CC0 source photos, and actual physical source-derived cavity only.
 * No product enablement, no sphere/prop/scale, no fog/render fallback. */
import * as T from 'three/webgpu';
import {texture,positionWorld,positionLocal,normalWorldGeometry,transformNormalToView,attribute,vec2,vec3,float,step,mix,smoothstep} from 'three/tsl';
const F=(x,m)=>{if(!x)throw Error('HOLD Ash actual masonry '+m)};
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(n=>n.toString(16).padStart(2,'0')).join('');
const CAP='6e5944da97cffc116fcb391ca88830d6f987694f46b75423ac5ee3de41f62332',G='bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81',AO='28daf08fac18938fbdbc1ee0acc3b0fad23d861ce6060eecfbaf7d25534789f4';
const ROWS=[
 {surface:0,name:'Sandstone',vertices:9277,triangles:2266,offset:0,bytes:37108,sha:'4fb02fdca6faf57bac26c7faf9ae680ef19d410eb2ab9c1df7bd5984e17ae9db',p:'daf2801971c95174f79d17c4aa545decc9b684b20af9ff5de515e4c344d96ff0',n:'a06ada488886cbecbd3edd57fb4ddc2314df8f5e3d787d2c011aa87308476456',i:'5591a3c6315ca35960bd4db1ec42712b114ca675e729115eca653f05542664bb'},
 {surface:1,name:'Sand_Trim',vertices:1577,triangles:923,offset:37108,bytes:6308,sha:'6a271ad654268c292c98dca9c687f2a0f4203b8d664da15719c1ff7d69a391a6',p:'dbfa407788e4cea4294f5b4c792aed7ce128a0965cb66bf8fb986bf5fe765a1a',n:'0f863f8de272b0a03ecd1ccaa5041e3a849cafaf2a65402c832509d7b7815e9c',i:'0463180a610d0266146f06d461b2f5b04ac88019eb13659b481c229d92232cf8'}
];
const P={wallDiff:'7faf1a4468a934f1619a52ff5b9035ffb27e87043253a00e619360757347732c',wallNormal:'2c92e7f59a4a2dbd715f40b47bc34f4ee3fbc4dded8179b5060fcf77b4209f00',trimDiff:'a4ad81873eed41ed6f37157f7bf770186a5909eab09164477124b242b246c54f',trimNormal:'654b35e8ebba5391ff1018c528b3898cabcd2fe02f6b08b198e77befa0e78ef9'};
export async function loadActualAshFortressCavity(base){
 const root=new URL(base,location.href);F(root.origin===location.origin&&root.pathname.endsWith('/'),'same-origin exact AO authority');
 async function fetchExact(n){const r=await fetch(new URL(n,root),{cache:'no-store'});F(r.ok,'AO source file '+n);return r.arrayBuffer();}
 const [mraw,b]=await Promise.all([fetchExact('ash-fortress-cavity-ao.json'),fetchExact('ash-fortress-cavity-ao.bin')]),m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(mraw));
 F(m.schema==='vc-ash-fortress-source-cavity-ao/1'&&m.private&&!m.public&&m.actual_geometry_source_sha256===G&&m.actual_geometry_unchanged&&m.actual_local_vertex_attribute_only&&m.actual_no_new_occluder&&m.actual_body_triangles===5360&&m.source_degenerate_occluders_ignored===0&&m.unique_vertex_normal_pairs===10851&&m.rays_tested===173616&&m.ray_samples_per_vertex===16&&m.radius_m===.58&&m.rows.length===2&&m.bytes===43416&&m.sha256===AO&&b.byteLength===m.bytes&&await H(b)===AO,'physical source AO payload');
 const arrays=new Map();for(const r of ROWS){const n=m.rows.find(x=>x.surface===r.surface);F(n&&n.source_name===r.name&&n.vertices===r.vertices&&n.triangles===r.triangles&&n.offset===r.offset&&n.bytes===r.bytes&&n.sha256===r.sha&&n.source_position_sha256===r.p&&n.source_normal_sha256===r.n&&n.source_index_sha256===r.i,'exact source AO row');const raw=b.slice(r.offset,r.offset+r.bytes);F(await H(raw)===r.sha,'actual per-surface cavity bytes');const d=new DataView(raw),v=Float32Array.from({length:r.vertices},(_,i)=>d.getFloat32(i*4,true));F(v.every(x=>Number.isFinite(x)&&x>=.27999&&x<=1),'actual finite cavity samples');arrays.set(r.surface,v);}
 return {arrays,manifestSha256:await H(mraw),aoSha256:AO,sourceGeometrySha256:G,actualPhysicalRays:m.rays_tested};
}
const srgb=c=>mix(c.mul(12.92),c.max(0).pow(1/2.4).mul(1.055).sub(.055),step(vec3(.0031308),c));
const linear=c=>mix(c.div(12.92),c.add(.055).div(1.055).pow(2.4),step(vec3(.04045),c));
const mirrored=x=>float(1).sub(x.fract().mul(2).sub(1).abs());
const mirrorSign=x=>float(1).sub(step(.5,x.fract()).mul(2));
export async function makeActualAshFortressMasonry({renderer,descriptor,textureFor,geometryEvidence,geometry,surface,cavity}){
 const r=ROWS.find(x=>x.surface===surface.surface);F(renderer?.backend?.isWebGPUBackend===true&&r&&surface.source_name===r.name&&surface.vertices===r.vertices&&surface.triangles===r.triangles&&surface.streams.position.sha256===r.p&&surface.streams.normal.sha256===r.n&&surface.streams.index.sha256===r.i&&geometryEvidence.actual_source_streams_verified&&descriptor.shader_code.sha256===CAP&&descriptor.shader_path==='res://frontier_v16_crossroads_ash_matte_cap.gdshader','explicit exact castle-only source geometry/material');
 F(cavity?.sourceGeometrySha256===G&&cavity.aoSha256===AO&&geometry.getAttribute('position').count===r.vertices&&!geometry.hasAttribute('ashFortCavityAO'),'exact source vertex attribute append only');
 geometry.setAttribute('ashFortCavityAO',new T.BufferAttribute(cavity.arrays.get(r.surface),1));const p=descriptor.parameters,trim=r.surface===1;
 const exact=(k,sha)=>{const t=p[k]?.texture?.exact_top_texture;F(t?.sha256===sha&&t.width===512&&t.height===512,'exact existing source photo '+k)};
 exact('side_diff',trim?P.trimDiff:P.wallDiff);exact('side_normal',trim?P.trimNormal:P.wallNormal);exact('cap_diff',P.trimDiff);exact('cap_normal',P.trimNormal);
 const [sd,sn,cd,cn]=await Promise.all([['side_diff',true],['side_normal',false],['cap_diff',true],['cap_normal',false]].map(([k,s])=>textureFor(p[k].texture,s)));
 F([sd,sn,cd,cn].every(x=>x?.isTexture),'exact actual source textures only');
 const n=normalWorldGeometry.normalize(),q=positionWorld,height=positionLocal.y,top=smoothstep(.52,.90,n.y.max(0)),a=n.abs().pow(vec3(4,4,4)),w=a.div(a.x.add(a.y).add(a.z).max(.0001));
 // Original photos are not generic tiling bricks. The actual wall image
 // includes a whole upper streaked facade; actual trim image is a strip
 // atlas of ledges, block courses and weathered lower stone.
 // Sample physical course fields, with continuous mirrored seams.
 function rubble(v){const z=v.y.mul(.31),uv=vec2(v.x.mul(.20),float(.45).add(mirrored(z).mul(.43))),baseuv=vec2(v.x.mul(.22),float(.81).add(mirrored(v.y.mul(.55)).mul(.14))),base=float(1).sub(smoothstep(.06,.34,height));
  const col=mix(srgb(texture(sd,uv).rgb),srgb(texture(sd,baseuv).rgb),base.mul(.78)).mul(.88).add(vec3(.72,.65,.54).mul(.12));
  const ns=texture(sn,uv).rg.mul(2).sub(1),bn=texture(sn,baseuv).rg.mul(2).sub(1);
  return {col,xy:mix(vec2(ns.x,ns.y.mul(mirrorSign(z))),vec2(bn.x,bn.y.mul(mirrorSign(v.y.mul(.55)))),base.mul(.78))};}
 function blocks(v,isTop){const scale=isTop?.66:2.65,low=isTop?.382:.394,span=isTop?.355:.108,z=v.y.mul(scale),uv=vec2(v.x.mul(.47),float(low).add(mirrored(z).mul(span)));
  const c=srgb(texture(cd,uv).rgb),nm=texture(cn,uv).rg.mul(2).sub(1);
  // Only real paving/coping stone is darker than vertical trim, not a scene brightness change.
  return {col:isTop?c.mul(.91):c,xy:vec2(nm.x,nm.y.mul(mirrorSign(z)))};}
 const sx=(trim?blocks(vec2(q.z,q.y),false):rubble(vec2(q.z,q.y))),sy=(trim?blocks(vec2(q.x,q.z),false):rubble(vec2(q.x,q.z))),sz=(trim?blocks(vec2(q.x,q.y),false):rubble(vec2(q.x,q.y))),cap=blocks(vec2(q.x,q.z),true);
 const side=sx.col.mul(w.x).add(sy.col.mul(w.y)).add(sz.col.mul(w.z)),photo=vec3(0,sx.xy.y,sx.xy.x).mul(w.x).add(vec3(sy.xy.x,0,sy.xy.y).mul(w.y)).add(vec3(sz.xy.x,sz.xy.y,0).mul(w.z));
 const capT=vec3(cap.xy.x,0,cap.xy.y),relief=mix(photo.mul(trim?.32:.27),capT.mul(.18),top),worldNormal=n.add(relief.sub(n.mul(n.dot(relief)))).normalize();
 const m=new T.MeshPhysicalNodeMaterial({name:'ACTUAL_ASH_LOCAL_MASONRY_'+r.name,side:T.FrontSide,transparent:false,vertexColors:false});
 m.colorNode=linear(mix(side,cap.col,top).clamp(.08,.90));m.normalNode=transformNormalToView(worldNormal);
 m.roughnessNode=mix(.94,.99,top);m.metalnessNode=float(0);m.specularIntensityNode=mix(.055,.025,top).pow(2).mul(4);
 // Geometry-grounded accessibility applies to indirect ambient only; no
 // fake baked black lines or direct illumination/exposure changes.
 m.aoNode=mix(float(1),attribute('ashFortCavityAO','float'),float(.68));
 return {material:m,actualPrivateMasonryCandidate:true,sourceGeometrySha256:G,sourceShaderSha256:CAP,sourceSurface:r.surface,actualCavityAttributeSha256:r.sha,actualSourceTextureHashes:P,actualNewMaterialInterpretation:true,actualGeometryChanged:false,actualIndirectCavityOnly:true};
}
