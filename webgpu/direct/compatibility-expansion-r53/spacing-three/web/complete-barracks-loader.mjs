import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Private explicit R196 completed barracks renderer candidate. Exact
 * source geometry stream and texture bytes, no approximation of geometry.
 * Godot→Three PBR/shader BRDF equivalence and actual images remain unqualified. */
import * as T from "three/webgpu";
import {warpPaidBarracksGeometry} from "./paid-settlement-architectural-mass.mjs";
import {texture,positionLocal,positionWorld,positionView,normalLocal,normalWorldGeometry,normalViewGeometry,attribute,uv,vec2,vec3,float,step,mix,smoothstep,sign} from "three/tsl";
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
const ROLE_SHA="bcfdaf9f64103d31e26549f6ce3f0f1df9865696ab05596641e2eeb99757404f";
const rgba=(c)=>new T.Color().setRGB(c[0],c[1],c[2],T.SRGBColorSpace);
const key=(x,z)=>x+","+z;
function fail(message){throw Error("R196 HOLD "+message);}
async function exact(base,row){
 const u=new URL(row.file,base);if(u.origin!==location.origin||!row.sha256||!Number.isSafeInteger(row.bytes))fail("source path/pin");
 const r=await fetch(u,{cache:"no-store"});if(!r.ok)fail("source HTTP "+row.file);
 const b=await r.arrayBuffer();if(b.byteLength!==row.bytes||await sha(b)!==row.sha256)fail("source bytes "+row.file);return b;
}
function channel(n,k){if(k===0)return n.r;if(k===1)return n.g;if(k===2)return n.b;if(k===3)return n.a;if(k===4)return n.rgb.dot(vec3(.299,.587,.114));fail("unsupported native texture channel "+k);}
function projectedNormal(coord,tangentNormal,gain){
 const n=normalViewGeometry.normalize(),dx=positionView.dFdx(),dy=positionView.dFdy(),ux=coord.dFdx(),uy=coord.dFdy(),det=ux.x.mul(uy.y).sub(ux.y.mul(uy.x));
 const s=sign(det),t0=dx.mul(uy.y).sub(dy.mul(ux.y)).mul(s),b0=dy.mul(ux.x).sub(dx.mul(uy.x)).mul(s);
 const t=t0.sub(n.mul(n.dot(t0))),b=b0.sub(n.mul(n.dot(b0)));
 const ok=step(float(1e-8),det.abs()).mul(step(float(1e-8),t.length())).mul(step(float(1e-8),b.length()));
 return n.add(t.div(t.length().max(1e-8)).mul(tangentNormal.x).add(b.div(b.length().max(1e-8)).mul(tangentNormal.y)).mul(gain).mul(ok)).normalize();
}
function sides(c){if(c===0)return T.FrontSide;if(c===1)return T.BackSide;if(c===2)return T.DoubleSide;fail("unsupported cull mode");}
function sampleTexture(bitmap,mode,srgb){
 const t=new T.Texture(bitmap);t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;
 t.magFilter=[0,2,4].includes(mode)?T.NearestFilter:T.LinearFilter;
 t.minFilter=mode===0?T.NearestFilter:mode===1?T.LinearFilter:[2,4].includes(mode)?T.NearestMipmapLinearFilter:T.LinearMipmapLinearFilter;
 t.generateMipmaps=mode>=2;t.anisotropy=mode>=4?4:1;t.needsUpdate=true;return t;
}
export async function loadCompleteBarracks({base,manifestPin,independentAudit,renderer,candidateEnvelopeScale=1,candidatePaidMass=false}){
 if(typeof candidatePaidMass!=="boolean"||candidatePaidMass&&(candidateEnvelopeScale!==1.15||manifestPin.sha256!=="ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9"))fail("exact alternate R214 paid mass scope");
 if(![1,1.15].includes(candidateEnvelopeScale))fail("exact opt-in conservative envelope scale");
 if(!renderer?.backend?.isWebGLBackend&&!renderer?.backend?.isWebGPUBackend)fail("actual renderer backend required");
 if(!independentAudit?.actual_geometry_texture_audit||independentAudit.public!==false||independentAudit.manifest_sha256!==manifestPin.sha256)fail("independent source audit required");
 const mb=await exact(base,manifestPin),m=JSON.parse(new TextDecoder().decode(mb));
 if(m.schema!=="vc-r196-native-barracks-local/1"||m.status!=="PRIVATE_ACTUAL_COMPLETED_BARRACKS_SOURCE"||m.key!=="site:barracks:0:complete"||m.world_geometry||m.public||m.visual_admission||m.triangles<1||m.triangles>12000||m.geometry_bytes>2*1024*1024||m.unique_texture_bytes>10*1024*1024)fail("source scope/budget");
 const geometry=await exact(base,{file:m.geometry_file,sha256:m.geometry_sha256,bytes:m.geometry_bytes});
 const bitmaps=new Map(),textures=new Map(),materials=new Map(),geometries=[];
 for(const [id,row] of Object.entries(m.textures)){
  const b=await exact(base,row),bmp=await createImageBitmap(new Blob([b],{type:"image/png"}),{colorSpaceConversion:"none",premultiplyAlpha:"none"});
  if(bmp.width!==row.width||bmp.height!==row.height)fail("actual texture dimensions");bitmaps.set(id,bmp);
 }
 function tex(id,srgb,filter){const k=id+":"+srgb+":"+filter;if(!textures.has(k)){const b=bitmaps.get(id);if(!b)fail("unbound texture "+id);textures.set(k,sampleTexture(b,filter,srgb));}return textures.get(k);}
 const map=(row,slot,srgb,filter)=>row.maps[slot]?tex(row.maps[slot],srgb,filter):null;
 function material(index){
  if(materials.has(index))return materials.get(index);
  const r=m.materials[index];if(!r)fail("unknown native material");
  let mat=new T.MeshStandardNodeMaterial({name:"VC_R196_ACTUAL_MATERIAL_"+index,side:sides(r.cull_mode),transparent:r.transparency===1});
  if(r.type==="standard"){
   if(![0,1,2].includes(r.transparency)||r.texture_filter<0||r.texture_filter>5)fail("unsupported actual PBR variant");
   const tri=r.uv1_triplanar===true,scale=vec3(...r.uv1_scale),offset=vec3(...r.uv1_offset),coord=vec2(uv().x.mul(r.uv1_scale[0]).add(r.uv1_offset[0]),uv().y.mul(r.uv1_scale[1]).add(r.uv1_offset[1]));
   const p=(r.uv1_world_triplanar?positionWorld:positionLocal).mul(scale).add(offset),n=(r.uv1_world_triplanar?normalWorldGeometry:normalLocal).abs().pow(float(r.uv1_triplanar_sharpness));
   const w=n.div(n.x.add(n.y).add(n.z).max(.000001)),coords=[vec2(p.z,p.y),vec2(p.x,p.z),vec2(p.x,p.y)];
   const get=(slot,srgb)=>map(r,slot,srgb,r.texture_filter),samp=(t)=>tri?texture(t,coords[0]).mul(w.x).add(texture(t,coords[1]).mul(w.y)).add(texture(t,coords[2]).mul(w.z)):texture(t,coord);
   const albedo=get("albedo_texture",true),color=rgba(r.albedo_color);let c=vec3(color.r,color.g,color.b);
   if(r.vertex_color_use_as_albedo){let a=attribute("color","vec4").rgb;if(r.vertex_color_is_srgb)a=a.max(0).pow(2.2);c=c.mul(a);}
   mat.colorNode=albedo?c.mul(samp(albedo).rgb):c;
   mat.opacityNode=float(r.albedo_color[3]);if(albedo&&r.transparency!==0)mat.opacityNode=mat.opacityNode.mul(samp(albedo).a);
   if(r.transparency===2)mat.alphaTest=r.alpha_scissor_threshold;
   const ro=get("roughness_texture",false),me=get("metallic_texture",false),ao=get("ao_texture",false),no=get("normal_texture",false);
   mat.roughnessNode=ro?float(r.roughness).mul(channel(samp(ro),r.roughness_texture_channel)):float(r.roughness);
   mat.metalnessNode=me?float(r.metallic).mul(channel(samp(me),r.metallic_texture_channel)):float(r.metallic);
   if(ao&&r.ao_enabled)mat.aoNode=channel(samp(ao),r.ao_texture_channel);
   if(no&&r.normal_enabled){
    if(tri){const mapped=coords.map(q=>projectedNormal(q,texture(no,q).rgb.mul(2).sub(1),float(r.normal_scale)));mat.normalNode=mapped[0].mul(w.x).add(mapped[1].mul(w.y)).add(mapped[2].mul(w.z)).normalize();}
    else mat.normalNode=projectedNormal(coord,texture(no,coord).rgb.mul(2).sub(1),float(r.normal_scale));
   }
   if(r.emission_enabled){const c=rgba(r.emission),et=get("emission_texture",true);mat.emissiveNode=vec3(c.r,c.g,c.b).mul(r.emission_energy_multiplier);if(et)mat.emissiveNode=mat.emissiveNode.mul(samp(et).rgb);}
  }else if(r.type==="role_shader"){
   if(r.shader_sha256!==ROLE_SHA||r.physical_model_scale<=0)fail("actual role shader identity");
   const tag=uv().x,p=positionLocal,n=normalLocal.abs(),x=step(n.z,n.x),y=step(float(.55),n.y);
   const plane=mix(mix(vec2(p.x,p.y),vec2(p.z,p.y),x),vec2(p.x,p.z),y);
   const st=float(1).sub(step(float(.5),tag)),wo=step(float(.5),tag).mul(float(1).sub(step(float(1.5),tag))),rf=step(float(1.5),tag).mul(float(1).sub(step(float(2.5),tag)));
   const tile=mix(mix(float(1.30),float(1.05),wo),float(1.55),st),coord=plane.mul(r.physical_model_scale).div(tile);
   const footprint=coord.dFdx().length().max(coord.dFdy().length()),coverage=float(1).sub(smoothstep(.045,.14,footprint));
   const paint=attribute("color","vec4").rgb.max(0).pow(2.2);
   const sm=map(r,"stone_base",true,5),wm=map(r,"wood_base",true,1),rm=map(r,"roof_base",true,1);
   const sn=map(r,"stone_normal",false,5),wn=map(r,"wood_normal",false,1),rn=map(r,"roof_normal",false,1),arm=map(r,"stone_arm",false,5);
   if(!sm||!wm||!rm||!sn||!wn||!rn||!arm)fail("actual role material maps");
   mat.colorNode=paint.add(texture(sm,coord).rgb.sub(paint).mul(st).mul(.68)).add(texture(wm,coord).rgb.sub(paint).mul(wo).mul(.58).mul(coverage)).add(texture(rm,coord).rgb.sub(paint).mul(rf).mul(.62).mul(coverage));
   const a=texture(arm,coord),rough=float(.96).add(mix(float(.92),a.g,.55).sub(.96).mul(st)).add(float(.88).sub(.96).mul(wo.add(rf)));
   mat.aoNode=float(1).add(a.r.sub(1).mul(.60).mul(st));mat.roughnessNode=rough;mat.metalnessNode=float(0);
   const tn=texture(sn,coord).rgb.mul(2).sub(1).mul(st).add(texture(wn,coord).rgb.mul(2).sub(1).mul(wo)).add(texture(rn,coord).rgb.mul(2).sub(1).mul(rf));
   mat.normalNode=projectedNormal(coord,tn,st.mul(.23).add(wo.mul(.19).add(rf.mul(.20)).mul(coverage)));
  }else fail("unknown actual material type");
  materials.set(index,mat);return mat;
 }
 // Authenticate the EXACT shader text separately, not merely manifest claim.
 for(const r of m.materials.filter(q=>q.type==="role_shader")){
  const u=new URL(r.shader_file,base);if(u.origin!==location.origin)fail("role shader origin");const res=await fetch(u,{cache:"no-store"});
  if(!res.ok||await sha(await res.arrayBuffer())!==ROLE_SHA)fail("exact shader source hash");
 }
 async function values(row,integer=false){
  if(row.offset%4||row.bytes!==row.count*row.components*4||row.offset+row.bytes>geometry.byteLength)fail("source stream bounds");
  const b=geometry.slice(row.offset,row.offset+row.bytes);if(await sha(b)!==row.sha256)fail("source stream SHA");
  return integer?new Int32Array(b):new Float32Array(b);
 }
 const prototype=new T.Group();prototype.name="VC_R196_COMPLETE_BARRACKS";
 let tris=0;const massRows=[];
 for(const s of m.surfaces){
  const g=new T.BufferGeometry(),p=await values(s.streams.position),n=await values(s.streams.normal),raw=await values(s.streams.index,true);
  if(p.length!==s.vertices*3||n.length!==p.length||raw.length!==s.triangles*3||!p.every(Number.isFinite)||!n.every(Number.isFinite)||!raw.every(x=>x>=0&&x<s.vertices))fail("actual native attributes");
  g.setAttribute("position",new T.BufferAttribute(p,3));g.setAttribute("normal",new T.BufferAttribute(n,3));
  for(const [slot,dim] of [["uv",2],["tangent",4],["color",4]])if(s.streams[slot]){const a=await values(s.streams[slot]);if(a.length!==s.vertices*dim||!a.every(Number.isFinite))fail("optional source attribute");g.setAttribute(slot,new T.BufferAttribute(a,dim));}
  // Native Godot faces are clockwise, Three WebGL front face CCW. Preserve
  // vertex membership, reverse only winding. Original source remains pinned.
  if(s.source_index_convention!=="godot_clockwise")fail("native winding identity");
  const index=new Uint32Array(raw.length);for(let i=0;i<raw.length;i+=3){index[i]=raw[i];index[i+1]=raw[i+2];index[i+2]=raw[i+1];}
  g.setIndex(new T.BufferAttribute(index,1));if(candidatePaidMass)massRows.push(warpPaidBarracksGeometry(g,s.local_matrix,s.node_path+":"+s.surface));g.computeBoundingBox();g.computeBoundingSphere();geometries.push(g);
  const mesh=new T.Mesh(g,material(s.material));mesh.name=s.node_path+":"+s.surface;mesh.matrixAutoUpdate=false;mesh.matrix.fromArray(s.local_matrix);mesh.castShadow=true;mesh.receiveShadow=true;prototype.add(mesh);tris+=s.triangles;
 }
 if(tris!==m.triangles)fail("source triangle count");if(candidatePaidMass&&(massRows.length!==18||massRows.reduce((n,x)=>n+x.sourceTriangles,0)!==4856||massRows.reduce((n,x)=>n+x.sourceVertices,0)!==6662))fail("R214 exact source mass surfaces");
 prototype.updateMatrixWorld(true);
 const current=(s,c)=>{const t=s.terrain,[x,z]=c,r=t.radius;if(t.hex||Math.max(Math.abs(x),Math.abs(z))>=r)return false;const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
 function triangleOverlap(a,b,c,x,z,h){
  const tri=[a,b,c],q=[[x-h,z-h],[x+h,z-h],[x+h,z+h],[x-h,z+h]],axes=[[1,0],[0,1]];
  for(let i=0;i<3;i++){const d=[tri[(i+1)%3][0]-tri[i][0],tri[(i+1)%3][1]-tri[i][1]];if(Math.hypot(...d)>1e-12)axes.push([-d[1],d[0]]);}
  for(const [u,v] of axes){const f=p=>p[0]*u+p[1]*v,ap=tri.map(f),bp=q.map(f),eps=1e-8*Math.hypot(u,v);if(Math.max(...ap)<Math.min(...bp)+eps||Math.max(...bp)<Math.min(...ap)+eps)return false;}return true;
 }
 function instantiate(s,row){
  if(!s?.active||!isAdmittedSpacingFrame(s)||s.seat!==0||s.terrain.hex||row.kind!=="barracks"||row.team!==0||!row.complete||!row.cells?.every(c=>current(s,c)))fail("actual live complete footprint");
  const p=s.sites.find(q=>q.id===row.id&&q.kind==="barracks"&&q.team===0&&q.done);
  if(!p||p.world.some((q,i)=>Math.abs(q-row.pose.world[i])>1e-5)||!Number.isFinite(row.pose.yaw)||p.footprint.length!==row.cells.length)fail("actual paid site identity");
  const mask=new Set(row.cells.map(c=>key(...c)));if(p.footprint.some(c=>!mask.has(key(...c))))fail("actual paid footprint mismatch");
  const node=prototype.clone(true);node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.scale.setScalar(candidateEnvelopeScale);node.updateMatrixWorld(true);const h=s.terrain.cell_m/2,cm=s.terrain.cell_m;
  const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();let tested=0;
  node.traverse(mesh=>{if(!mesh.isMesh)return;const q=mesh.geometry.attributes.position,ix=mesh.geometry.index;for(let i=0;i<ix.count;i+=3){
   a.fromBufferAttribute(q,ix.getX(i)).applyMatrix4(mesh.matrixWorld);b.fromBufferAttribute(q,ix.getX(i+1)).applyMatrix4(mesh.matrixWorld);c.fromBufferAttribute(q,ix.getX(i+2)).applyMatrix4(mesh.matrixWorld);
   const pts=[[a.x,a.z],[b.x,b.z],[c.x,c.z]];
   for(const t of pts){const cell=[Math.floor(t[0]/cm+.5),Math.floor(t[1]/cm+.5)];if(!mask.has(key(...cell))||!current(s,cell))fail("actual paid vertex SAT");}
   const loX=Math.ceil(Math.min(...pts.map(q=>q[0]))/cm-.5),hiX=Math.floor(Math.max(...pts.map(q=>q[0]))/cm+.5),loZ=Math.ceil(Math.min(...pts.map(q=>q[1]))/cm-.5),hiZ=Math.floor(Math.max(...pts.map(q=>q[1]))/cm+.5);
   for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++)if(triangleOverlap(...pts,x*cm,z*cm,h)&&(!mask.has(key(x,z))||!current(s,[x,z])))fail("actual paid triangle SAT");
   tested++;
  }});if(tested!==tris)fail("actual instantiated triangle count");
  return {node,actual_full_triangle_sat:true,triangles:tested,actual_source_sha:manifestPin.sha256,actual_materials:m.materials.length,actual_unique_textures:bitmaps.size,actual_source_kind:"site:barracks:0:complete",...(candidatePaidMass?{actual_paid_barracks_mass:{profile:"y*(1.08+.11*max(0,y))",actual_surface_rows:massRows,actual_source_triangle_count:4856,actual_same_xz_projection:true,actual_paid_sat:true,actual_source_materials_unchanged:true,public:false}}:{}),...(candidateEnvelopeScale!==1?{actual_candidate_uniform_scale:candidateEnvelopeScale,actual_candidate_full_current_triangle_sat:true}:{}),public:false,visual_admission:false,full_shader_equivalence:false};
 }
 return {instantiate,dispose(){for(const g of geometries)g.dispose();for(const m of materials.values())m.dispose();for(const t of textures.values())t.dispose();for(const b of bitmaps.values())b.close();}};
}
