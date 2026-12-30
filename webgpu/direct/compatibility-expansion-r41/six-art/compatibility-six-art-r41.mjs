/** Source-only presentation grading for validated native six-player geometry.
 * No new ground faces, roads, yards, stock geometry, object placement, shadows
 * or simulation. All decoded texture/asset maps and GLB source silhouettes stay
 * intact. The field is continuous world-metre pigment, not a new terrain type. */
export const SIX_ART_PROFILE='r41-axial-pasture-mineral-daylight';
export const SIX_NORMAL_PINS=Object.freeze([
 Object.freeze({file:'terrain-pbr/stone-keep-compound_grass_normal.jpg',bytes:24983,sha256:'354e16625e64b81835504de46e2a4d26f51b71b6b00a8b449a907334808693c3',color:false}),
 Object.freeze({file:'terrain-pbr/stone-keep-compound_earth_normal.jpg',bytes:23534,sha256:'4542ecbb84e6d74836fe3707946c72054df2866b4b253ecf805cf4cfca2dc4d8',color:false})
]);
export const SIX_LIGHT=Object.freeze({sunColor:0xffefdc,sunEnergy:2.72,skyColor:0xdbe7ee,groundColor:0x78876b,skyEnergy:1.48,exposure:1.025});
const lerp=(a,b,m)=>a+(b-a)*m,clamp=(a,lo=0,hi=1)=>Math.max(lo,Math.min(hi,a)),curve=x=>x*x*(3-2*x);
function hash(x,z,s){
 let n=Math.imul(x|0,374761393)+Math.imul(z|0,668265263)+Math.imul(s,1274126177)|0;
 n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;
}
function noise(x,z,s){
 const a=Math.floor(x),b=Math.floor(z),u=curve(x-a),v=curve(z-b);
 return lerp(lerp(hash(a,b,s),hash(a+1,b,s),u),lerp(hash(a,b+1,s),hash(a+1,b+1,s),u),v);
}
// Modulate the exact existing photo with broad undulating meadow tones.
// Irrational scale + rotated axes avoid periodic lines at common RTS zooms.
export function groundPigment(x,z,code){
 if(!Number.isFinite(x)||!Number.isFinite(z)||![1,2,3].includes(code))throw Error('invalid six pigment coordinate/type');
 const u=x*.843-z*.538,v=x*.538+z*.843;
 const broad=noise(u*.096,v*.096,9),middle=noise((u+1.8)*.241,(v-5.1)*.241,17);
 const fine=noise((u+2.4)*.77,(v-4.2)*.77,39),field=clamp(broad*.68+middle*.27+fine*.05);
 if(code===1){
  // Source photograph is dry golden grass; linear pigment balances its warm
  // red channel, not a replacement texture. Cool glades and pale grazed turf.
  const dry=curve(clamp((field-.20)/.70));
  const val=.86+middle*.16+fine*.03;
  return [lerp(.40,.72,dry)*val,lerp(.92,1.02,dry)*val,lerp(.70,.84,dry)*val];
 }
 if(code===2){const depth=.84+broad*.17+middle*.07;return [depth*.84,depth*.98,depth];}
 const stone=.90+broad*.14+middle*.07;return [stone,stone*.95,stone*.88];
}
// Use the immutable original six topology buffers, and only for their
// actually known cells. Identical adjoining vertices receive seamless pigment
// for a given native terrain code. No elevation/depth or geometry is invented.
export function sixGroundPigments(a,g){
 const n=g.position.length/3,colors=new Float32Array(n*3),range=Array.from({length:3},()=>[Infinity,-Infinity]),codes=[0,0,0];
 if(!Number.isInteger(n)||g.vcCell.length!==n*2||n!==a.terrain.knownCells*7)throw Error('exact axial pigment buffer identity');
 for(let i=0;i<n;i++){
  const q=g.vcCell[i*2],r=g.vcCell[i*2+1],idx=(r+a.terrain.radius)*a.terrain.width+q+a.terrain.radius;
  const code=a.terrain.known[idx];
  if(!a.terrain.explored[idx]||![1,2,3].includes(code))throw Error('unknown ground pigment');
  const col=groundPigment(g.position[i*3],g.position[i*3+2],code);colors.set(col,i*3);codes[code-1]++;
  if(code===1)col.forEach((x,j)=>{range[j][0]=Math.min(range[j][0],x);range[j][1]=Math.max(range[j][1],x);});
 }
 return {colors,receipt:{profile:SIX_ART_PROFILE,actualVertexColorCount:n,nativeTypeVertices:codes,meadowLinearMultiplierRange:codes[0]?range:null,addedGeometryTriangles:0,worldGeometryChanged:false,onlyKnownCells:true}};
}
export function sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal){
 const normal=(t,x)=>t?{normalMap:t,normalScale:new T.Vector2(x,x)}:{};
 return [
  new T.MeshStandardMaterial({map:meadow,color:0xffffff,roughness:.94,metalness:0,vertexColors:true,...normal(grassNormal,.34)}),
  new T.MeshStandardMaterial({color:0x466875,roughness:.37,metalness:.025,vertexColors:true}),
  new T.MeshStandardMaterial({map:earth,color:0xece0c9,roughness:.94,metalness:0,vertexColors:true,...normal(earthNormal,.40)}),
  new T.MeshBasicMaterial({map:meadow,color:0x68736a,vertexColors:true}),
  new T.MeshBasicMaterial({color:0x293d44,vertexColors:true}),
  new T.MeshBasicMaterial({map:earth,color:0x696760,vertexColors:true})
 ];
}
// Only existing decoded materials; once per shared source before any
// skeleton/group clone. Preserve all maps and transparency settings, no
// geometry or pose changes. Explicit source name contracts stop a speculative
// unknown material being recoloured. A bare atlas is not tinted by team.
export function gradeSixSource(root,key){
 const seen=new Set(),materials=[];root.traverse(n=>{
  if(!n.isMesh)return;
  for(const m of Array.isArray(n.material)?n.material:[n.material]){
   if(!m?.isMeshStandardMaterial||!m.color||seen.has(m))continue;seen.add(m);
   let gain=null,roughness=null,normal=null;
   const name=m.name??'';
   if(key.startsWith('settlement:')){
    if(/^(stone|dressed)_l1$/.test(name)){gain=[1.28,1.24,1.16];normal=1.12;}
    else if(/^lead_l1$/.test(name)){gain=[.87,1.10,1.27];normal=1.04;}
    else if(/^(wood|oak|plank)_l1$/.test(name)){gain=[1.14,1.07,.95];normal=1.08;}
    else if(/^daub_l1$/.test(name)){gain=[1.20,1.19,1.14];}
    else if(/^shingle_l1$/.test(name)){gain=[1.04,1.07,1.13];}
   } else if(key==='stock:0'&&m.map&&(/^branch-1-0[12]$/.test(name)||m.alphaTest>0)){
    gain=[1.14,1.07,.86];roughness=.94;
   } else if(key==='stock:1'&&m.map){
    // Exact stock tree source has one cutout canopy, trunk and understory.
    if(m.alphaTest>0){gain=[.91,1.15,.88];roughness=.96;}
    else if(m.color.r<.45&&m.color.g<.40){gain=[1.19,1.12,.96];roughness=.98;}
    else {gain=[.91,1.04,.88];roughness=.98;}
   } else if(key==='stock:2'&&name==='boulder_01'&&m.map){
    gain=[1.22,.91,.65];roughness=.90;normal=1.07;
   }
   if(!gain)continue;
   const before=m.color.toArray(),maps=['map','normalMap','aoMap','roughnessMap','metalnessMap'].filter(k=>m[k]);
   m.color.setRGB(before[0]*gain[0],before[1]*gain[1],before[2]*gain[2]);
   if(roughness!==null)m.roughness=roughness;
   if(normal!==null&&m.normalMap&&m.normalScale)m.normalScale.multiplyScalar(normal);
   materials.push({name,previousLinearColor:before,actualLinearColor:m.color.toArray(),actualRoughness:m.roughness,actualNormalScale:m.normalMap&&m.normalScale?m.normalScale.toArray():null,retainedMaps:maps,alphaTest:m.alphaTest});
  }
 });
 return {key,gradedMaterialCount:materials.length,materials,originalSourceGeometryUntouched:true,originalTextureMapsRetained:true,addedDrawCalls:0};
}
