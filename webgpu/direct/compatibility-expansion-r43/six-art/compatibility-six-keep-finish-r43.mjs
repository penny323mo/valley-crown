/** R43 native six-player exact Tevy keep surface finish. Source silhouette,
 * physical world size, model pose, original PBR maps, indices, position,
 * normal and UV buffers remain unchanged. Existing authored vertex colour
 * (baked source occlusion) is multiplied, not replaced by a procedural mesh.
 * One immutable source template, no new draw, sampler or vertex attribute. */
export const SIX_KEEP_FINISH_PROFILE='r43-exact-tevy-lod1-mineral-slate-finish';
export const KEEP_SHA='8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f';
const targets=Object.freeze({body_stone:{material:'stone_l1',vertices:7472,kind:'stone',materialGain:[.97,.97,.95]},body_dressed:{material:'dressed_l1',vertices:12548,kind:'dressed',materialGain:[1.10,1.10,1.04]},body_lead:{material:'lead_l1',vertices:94,kind:'roof',materialGain:[.74,1.09,1.18]}});
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(x,y,k)=>x+(y-x)*k;
const smooth=(x,a,b)=>{const v=clamp((x-a)/(b-a));return v*v*(3-2*v);};
// Local metre-space grading, so identical shared vertices remain coherent
// across stone facets. Stronger footing weathering and brighter dressed
// limestone reveal the existing actual masonry contours at RTS camera size.
// Existing grayscale baked AO remains a multiplicative factor; dark source
// vertices stay dark rather than being replaced by procedural highlights.
export function keepPigment(kind,[x,y,z],ny,source){
 const moist=(1-smooth(y,.12,1.62))*(.72+.28*Math.sin(2.13*x+1.37*z+.51)**2);
 const streak=.5+.5*Math.sin(x*4.13+Math.sin(z*2.77)*1.1+y*.84);
 const mineral=.5+.5*Math.sin(x*1.79-z*2.43+y*.71+Math.sin(z*1.31));
 const face=.92+.08*smooth(ny,-.45,.65);
 let gain;
 if(kind==='stone'){
  const t=1.02+.055*mineral-.075*streak;
  gain=[t*(1-.25*moist),t*(1-.29*moist),t*(.97-.33*moist)];
 }else if(kind==='dressed'){
  const t=1.11+.085*mineral-.035*streak;
  gain=[t*(1-.14*moist),t*(1-.15*moist),t*(.98-.20*moist)];
 }else if(kind==='roof'){
  // Blue-green weathered lead (the source's actual slate-like roof material,
  // no faction map or new banner). Preserve existing roof shape and map.
  const lip=.5+.5*Math.sin(x*3.8+z*3.13+y*1.4),bright=.94+.13*lip;
  gain=[bright*.91,bright*1.07,bright*1.09];
 }else throw Error('unknown exact six keep finish material');
 return source.map((v,j)=>clamp(v*gain[j]*face));
}
function reject(reason){return {profile:SIX_KEEP_FINISH_PROFILE,applied:false,reason,addedTriangles:0,addedDrawCalls:0,addedSamplers:0,addedVertexAttributes:0};}
export function gradeSixKeepFinish(T,result){
 if(result?.actual_source_sha!==KEEP_SHA||result.actual_source_triangles!==15600||result.wrapper?.name!=='tevy:castle-keep:1')return reject('not exact pinned keep LOD1');
 const root=result.wrapper;root.updateMatrixWorld(true);
 const nodes=new Map();let originalTriangles=0;
 root.traverse(n=>{if(!n.isMesh)return;originalTriangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;if(targets[n.name]){if(nodes.has(n.name)){nodes.set(n.name,null);return;}nodes.set(n.name,n);}});
 if(originalTriangles!==15600||nodes.size!==3)return reject('exact keep mesh/triangle contract');
 const work=[],inv=new T.Matrix4().copy(root.matrixWorld).invert();
 for(const [name,t] of Object.entries(targets)){
  const n=nodes.get(name),g=n?.geometry,m=n?.material,p=g?.getAttribute('position'),normal=g?.getAttribute('normal'),c=g?.getAttribute('color');
  if(!n||!p||!normal||!g.getAttribute('uv')||!g.index||p.count!==t.vertices||normal.count!==p.count||c?.count!==p.count||c.itemSize!==3||!c.normalized||!(c.array instanceof Uint8Array)||!m?.isMeshStandardMaterial||m.name!==t.material||!m.vertexColors||!m.map||!m.normalMap||!m.roughnessMap||!m.metalnessMap)return reject('exact source geometry/PBR contract '+name);
  const local=new T.Matrix4().multiplyMatrices(inv,n.matrixWorld),normalMat=new T.Matrix3().getNormalMatrix(local),point=new T.Vector3(),vnormal=new T.Vector3(),values=new Uint8Array(c.count*3);
  const beforeSums=[0,0,0],afterSums=[0,0,0];let changed=0;const feet=[0,0],crown=[0,0];
  for(let i=0;i<c.count;i++){
   const source=[c.getX(i),c.getY(i),c.getZ(i)];point.fromBufferAttribute(p,i).applyMatrix4(local);vnormal.fromBufferAttribute(normal,i).applyMatrix3(normalMat).normalize();
   if(![...source,point.x,point.y,point.z,vnormal.y].every(Number.isFinite))return reject('non-finite source surface '+name);
   const target=keepPigment(t.kind,[point.x,point.y,point.z],vnormal.y,source);let diff=false;
   target.forEach((x,ch)=>{const b=Math.round(x*255);values[i*3+ch]=b;beforeSums[ch]+=source[ch];afterSums[ch]+=b/255;if(b!==Math.round(source[ch]*255))diff=true;});
   if(diff)changed++;
   if(point.y<.65){feet[0]+=target[1]/Math.max(.001,source[1]);feet[1]++;}else if(point.y>2.5){crown[0]+=target[1]/Math.max(.001,source[1]);crown[1]++;}
  }
  work.push({n,g,m,values,t,changed,report:{mesh:name,material:t.material,vertices:c.count,changedVertices:changed,sourceMean:beforeSums.map(v=>v/c.count),gradedMean:afterSums.map(v=>v/c.count),footingGreenGain:feet[1]?feet[0]/feet[1]:null,upperGreenGain:crown[1]?crown[0]/crown[1]:null,previousMaterialLinear:m.color.toArray()}});
 }
 // All exact contracts validated before the immutable template is changed.
 // Replace only existing color attribute with compact normalized RGB8; no
 // additional attribute, float expansion, geometry or material instance.
 for(const w of work){
  w.g.setAttribute('color',new T.BufferAttribute(w.values,3,true));
  const v=w.report.previousMaterialLinear;w.m.color.setRGB(v[0]*w.t.materialGain[0],v[1]*w.t.materialGain[1],v[2]*w.t.materialGain[2]);
  w.report.gradedMaterialLinear=w.m.color.toArray();w.report.retainedMaps=['map','normalMap','roughnessMap','metalnessMap','aoMap'].filter(k=>w.m[k]);
 }
 return {profile:SIX_KEEP_FINISH_PROFILE,applied:true,sourceSha:KEEP_SHA,actualSourceTriangles:originalTriangles,actualGradedVertexCount:work.reduce((n,w)=>n+w.report.vertices,0),actualChangedVertices:work.reduce((n,w)=>n+w.changed,0),materialGrades:work.map(w=>w.report),nativeScaleUnchanged:true,originalPositionNormalUvIndexUntouched:true,originalPbrMapsRetained:true,sourceAoRetainedMultiplicative:true,addedTriangles:0,addedDrawCalls:0,addedSamplers:0,addedVertexAttributes:0};
}
