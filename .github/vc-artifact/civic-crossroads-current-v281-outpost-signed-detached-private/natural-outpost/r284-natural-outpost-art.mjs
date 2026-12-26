/** Private exact original licensed role-specific R284 natural outpost presentation.
 * No new resource entities, model/collision/visibility edits, or hidden mesh.
 * Only six typed actual legacy attached sources; no generic fallback. */
import * as T from 'three/webgpu';
import {texture,positionLocal,normalWorldGeometry,dot,vec3,float,sin,smoothstep,mix} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createVerifiedKTX2} from './verified-decoder-byte-pool.mjs';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
const ck=(v,m)=>{if(!v)throw Error('HOLD mature typed outpost source '+m)},sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join(''),same=(a,b,e=1e-6)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>Number.isFinite(x)&&Number.isFinite(b[i])&&Math.abs(x-b[i])<=e);
const LICENSE='36171f6a2d85df8ed0dbcdb9d6659de57e18ec48e41b39c933e4edccc259d7d3';
const DONORS=[
 {file:'statics/stock-0.glb',key:'stock:0',bytes:471224,sha:'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',tris:584,bounds:[[-.7156005822869947,0,-.5729988967101798],[.6047408854274572,.6200000047683716,.6184170258682871]],source:'Shapespark CC0 Bush-01 exact authentic three-shrub source plus original authored fruit'},
 {file:'european-beech-lod2.glb',bytes:450368,sha:'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',tris:5708,bounds:[[-6.452722309848433,-.20000000298023224,-7.259529873475451],[7.825581311008101,24.62909507751465,8.206341549500841]],source:'Tevy European Beech creator CC0-1.0'},
 {file:'statics/stock-2.glb',key:'stock:2',bytes:1477493,sha:'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',tris:2040,bounds:[[-.8892677000367503,0,-.9234692775049966],[.5524272125391337,.7799999408375697,.7250792176543492]],source:'Rico Cilliers Poly Haven Boulder 01 CC0, original game-authored three-rock deposit composition'},
 {file:'norway-spruce-lod2.glb',bytes:507592,sha:'2dbb026f880470e94924e9eb99acba144a7486ecc27908487235a1558b91285f',tris:2520,bounds:[[-5.2835910783091915,-.15000000596046448,-4.417302390150654],[4.71921806195177,20.122289657592773,5.548733969740498]],source:'Tevy Norway Spruce creator CC0-1.0'}
];
const P={
 40:[{height:.588,x:0,z:0,yaw:Math.PI/2}],
 43:[{source:3,height:1.275,x:-.28,z:-.16,yaw:.22},{source:1,height:1.05,x:.31,z:-.12,yaw:1.57},{source:3,height:.87,x:.04,z:.29,yaw:2.12}],
 44:[{height:.804,x:0,z:0,yaw:Math.PI}],
 46:[{height:.588,x:0,z:0,yaw:Math.PI/2}],
 47:[{source:3,height:1.275,x:-.28,z:-.16,yaw:.22},{source:1,height:1.05,x:.31,z:-.12,yaw:1.57},{source:3,height:.87,x:.04,z:.29,yaw:2.12}],
 48:[{height:.804,x:0,z:0,yaw:Math.PI/2}]
};
const roleFor=id=>({40:0,43:1,44:2,46:0,47:1,48:2})[id],LEAF={spruce_needles_lod2:{ambient:.43,directional:.56,linearMean:.04221441754303646,decoded:'9fb3caa7c512aaec6ac4af5aa57af12a98c8a75514e9041afe0db02d5e6cacd1'},beech_leaves_lod2:{ambient:.28,directional:.39,linearMean:.08664476798558733,decoded:'a79b6f095eee242382648f78644a7e811786c9d183dbee8539e978bf56a401cc'}};
function portIronOutcrop(src){
 let port=null;src.root.traverse(n=>{if(!n.isMesh)return;const m=n.material;
 ck(!port&&!Array.isArray(m)&&m.isMeshStandardMaterial&&m.name==='boulder_01'&&m.map&&m.normalMap&&m.roughnessMap&&m.side===T.DoubleSide&&!m.transparent&&m.alphaTest===0&&m.metalness===0,'exact iron source PBR family');
 port=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_WEATHERED_IRON_SOURCE',map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,side:m.side,transparent:m.transparent,depthTest:m.depthTest,depthWrite:m.depthWrite,opacity:m.opacity,alphaTest:m.alphaTest,toneMapped:m.toneMapped});
 const sample=texture(m.map).rgb,luma=dot(sample,vec3(.23,.68,.09)),P=positionLocal;
 // Two oblique fractured mineral seams localized to existing authored rock surface.
 // Sample coordinates are exact original source mesh local meters; no geometry,
 // UV, global color or light change. Iron seam roughness/metallic are bounded.
 const d1=P.y.sub(.14).sub(P.x.mul(.30)).add(P.z.mul(.11)).add(sin(P.z.mul(18)).mul(.018)).add(sin(P.x.mul(27)).mul(.010)).abs();
 const d2=P.y.sub(.37).sub(P.x.mul(.21)).sub(P.z.mul(.07)).add(sin(P.z.mul(16).add(1.7)).mul(.016)).abs();
 const distance=d1.min(d2),vein=float(1).sub(smoothstep(.012,.038,distance)),extent=float(1).sub(smoothstep(.034,.069,distance)),rim=extent.mul(float(1).sub(vein));
 const iron=vec3(.065,.085,.095).add(luma.mul(vec3(.34,.40,.44))),oxidized=sample.mul(vec3(1.06,.69,.45));
 port.colorNode=mix(mix(sample,oxidized,rim.mul(.50)),iron,vein.mul(.92));
 port.roughnessNode=mix(texture(m.roughnessMap).g.mul(m.roughness),float(.42),vein);port.metalnessNode=vein.mul(.48);
 ck(port.map===m.map&&port.normalMap===m.normalMap&&port.normalScale.equals(m.normalScale)&&port.roughnessMap===m.roughnessMap,'original iron texture/normal identity');n.material=port;
 });ck(port,'exact iron material port');return port;
}

function portThinLeaf(m,cache,proof){
 if(m.alphaTest<=0)return m;
 const p=LEAF[m.name];ck(p&&m.isMeshStandardMaterial&&!m.transparent&&m.side===T.DoubleSide&&Math.abs(m.alphaTest-.5)<1e-5&&m.map&&m.normalMap&&m.map.channel===0&&m.map.colorSpace===T.SRGBColorSpace&&m.normalMap.colorSpace===T.NoColorSpace&&!m.emissiveMap&&m.emissive.r===0&&m.emissive.g===0&&m.emissive.b===0,'exact original leaf PBR family');
 if(cache.has(m))return cache.get(m);
 const leaf=new T.MeshStandardNodeMaterial({name:m.name,color:m.color.clone(),map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,aoMap:m.aoMap,aoMapIntensity:m.aoMapIntensity,alphaMap:m.alphaMap,alphaTest:m.alphaTest,opacity:m.opacity,side:m.side,transparent:m.transparent,depthWrite:m.depthWrite,depthTest:m.depthTest,vertexColors:m.vertexColors,premultipliedAlpha:m.premultipliedAlpha,alphaToCoverage:m.alphaToCoverage,toneMapped:m.toneMapped});
 // Original fixed live daylight = normalized (-28,0,19) at 42 degrees.
 // Original albedo retained for ordinary diffuse/alpha; bounded source-color
 // transport through either face of the thin leaf, including shadowed cards.
 const daylight=vec3(-.6149343399471349,.6691306063588582,.41727687353555576);
 const incidence=dot(normalWorldGeometry,daylight).abs().clamp(0,1),scatter=float(p.ambient).add(incidence.mul(p.directional));
 leaf.emissiveNode=texture(m.map).rgb.mul(vec3(m.color.r,m.color.g,m.color.b)).mul(scatter).mul(vec3(1.00,1.03,.84));
 ck(leaf.map===m.map&&leaf.normalMap===m.normalMap&&leaf.alphaTest===m.alphaTest&&leaf.side===m.side&&leaf.normalScale.equals(m.normalScale),'leaf source PBR opacity/normal preserved');
 cache.set(m,leaf);proof.push({family:m.name,source_decoded_rgba_sha256:p.decoded,actual_source_alpha_visible_linear_luma:p.linearMean,alpha_test:m.alphaTest,original_source_albedo:true,original_source_normal:true,original_source_alpha:true,thin_transmission_ambient:p.ambient,thin_transmission_directional:p.directional,maximum_scatter:p.ambient+p.directional});return leaf;
}

async function exact(u,n,h){ck(u.origin===location.origin,'same origin donor');const r=await fetch(u,{cache:'no-store',redirect:'error'});ck(r.ok,'source response');const b=await r.arrayBuffer();ck(b.byteLength===n&&await sha(b)===h,'exact licensed source bytes');return b;}
function walk(root,callback){root.updateMatrixWorld(true);let total=0;const matrices=[],v=[new T.Vector3(),new T.Vector3(),new T.Vector3()];root.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,p=g.attributes.position,ix=g.index,N=ix?.count??p?.count;ck(p&&g.attributes.normal&&!n.isSkinnedMesh&&N%3===0&&n.matrixWorld.elements.every(Number.isFinite),'actual source geometry finite');matrices.push({mesh:n,matrix:n.matrixWorld.clone()});for(let j=0;j<N;j+=3){const tri=v.map((q,k)=>q.fromBufferAttribute(p,ix?ix.getX(j+k):j+k).applyMatrix4(n.matrixWorld).toArray());ck(tri.flat().every(Number.isFinite),'actual source triangle finite');callback?.(tri,n);total++;}});return {total,matrices};}
function source(row,d){const root=row.scene.clone(true),box=new T.Box3().setFromObject(root,true),count=walk(root).total;ck(row.row.sha256===d.sha&&row.row.triangles===d.tris&&row.row.actual_reusable_audit&&!row.row.world_geometry&&row.row.source_license_pins.some(x=>x.sha256===LICENSE&&x.bytes===1829)&&count===d.tris&&same(box.min.toArray(),d.bounds[0],.002)&&same(box.max.toArray(),d.bounds[1],.002),'exact existing role donor '+d.key);return {root,box,d};}
function validateMounted(root,proof){root.updateWorldMatrix(true,true);return proof.matrices.every(q=>same(q.mesh.matrixWorld.elements,q.matrix.elements,1e-9));}
export async function createMatureTypedOutpostArt({renderer,templates,woodlandBase,decoderBase}){
 ck(renderer.backend?.isWebGPUBackend===true&&templates instanceof Map,'explicit private WebGPU source');
 const berry=source(templates.get('stock:0'),DONORS[0]),ore=source(templates.get('stock:2'),DONORS[2]),iron=portIronOutcrop(ore);
 const bb=new URL(woodlandBase,location.href),ktx=await createVerifiedKTX2(renderer,decoderBase),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),leafProof=[],leafCache=new Map();
 const loadTree=async(d,slug,n,h,names)=>{
  const metadata=JSON.parse(new TextDecoder().decode(await exact(new URL(slug+'.metadata.json',bb),n,h)));ck(metadata.slug===slug&&metadata.license==='CC0-1.0','actual creator CC0 metadata '+slug);
  const g=await loader.parseAsync(await exact(new URL(d.file,bb),d.bytes,d.sha),'./'),tree={root:g.scene,box:new T.Box3().setFromObject(g.scene,true),d};
  ck(!g.animations.length&&walk(g.scene).total===d.tris&&same(tree.box.min.toArray(),d.bounds[0],.002)&&same(tree.box.max.toArray(),d.bounds[1],.002),'exact decoded licensed tree source '+slug);
  const families=new Set();tree.root.traverse(n=>{if(n.isMesh){const m=n.material;ck(!Array.isArray(m)&&m.isMeshStandardMaterial&&m.map&&m.normalMap&&names.includes(m.name),'actual tree PBR/alpha families '+slug);families.add(m.name);n.material=portThinLeaf(m,leafCache,leafProof);}});ck(families.size===names.length,'exact source material family count '+slug);return tree;
 };
 const beech=await loadTree(DONORS[1],'european-beech',2355,'169703434cb2784e44de5a85b1476db350e038ba29cb8346a97fb33d905a9227',['beech_bark_lod2','beech_leaves_lod2']),spruce=await loadTree(DONORS[3],'norway-spruce',2240,'e1b34c502cc0f25d5ed60839cefb2388c840354966427b6ed797eeba1c532f71',['spruce_bark_lod2','spruce_needles_lod2']);
 ck(leafProof.length===2,'exact separate beech and spruce leaf optical source families');
 const sources=[berry,beech,ore,spruce];
 return {actualRoleSpecificMatureOutpost:true,instantiate(s,r,raw){
  ck(r.state==='native_owned_current_full'&&r.actual_support_full_current&&r.native_marker_visible&&raw.id===r.id&&raw.kind===r.kind&&raw.left>0&&raw.owner>=0&&raw.owner===r.owner&&roleFor(r.id)===r.kind&&P[r.id]&&same(r.native_root_scale,[r.kind===1?.4:1,r.kind===1?.4:1,r.kind===1?.4:1],1e-5),'exact full-current typed legacy attachment');
  ck(r.actual_current_support_cells.length===(r.kind===1?5:8),'actual native support size');
  const mask=authorizedMask(s.terrain,r.actual_current_support_cells),root=new T.Group(),a=sources[r.kind],k=r.native_root_scale[0],donorParts=[];
  root.position.fromArray(raw.world);root.scale.fromArray(r.native_root_scale);root.name='ACTUAL_MATURE_OUTPOST_'+r.id;
  for(const p of P[r.id]){const part=sources[p.source??r.kind],box=part.box,sz=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3()),placement=new T.Group(),shift=new T.Group(),clone=part.root.clone(true);donorParts.push({sha256:part.d.sha,source:part.d.source,triangles:part.d.tris,height:p.height,offset:[p.x,p.z],yaw:p.yaw});placement.position.set(p.x/k,0,p.z/k);placement.rotation.y=p.yaw;placement.scale.setScalar(p.height/sz.y/k);shift.position.set(-center.x,-box.min.y,-center.z);shift.add(clone);placement.add(shift);root.add(placement);clone.traverse(n=>{if(n.isMesh){n.castShadow=r.kind!==1;n.receiveShadow=true;n.raycast=()=>{};}});}
  const fit=walk(root,tri=>ck(triangleSupported(s.terrain,mask,tri.map(p=>[p[0],p[2]])),'actual physical support SAT all source triangles'));
  ck(fit.total===[584,10748,2040][r.kind]&&validateMounted(root,fit),'actual candidate geometry/real finite transforms');
  const bb=new T.Box3().setFromObject(root,true);ck(Math.abs(bb.min.y-raw.world[1])<.002&&bb.max.y-raw.world[1]<=[.59,1.283,.82][r.kind]+.002,'preserved native marker vertical scale');
  return {root,proof:fit,validateMounted:()=>validateMounted(root,fit),evidence:{profile:'private-r284-original-natural-outpost-composition',actualSourceDonorSha256:a.d.sha,actualSourceDonorName:a.d.source,actualSourceDonorParts:donorParts,actualSourceTriangles:fit.total,actualFullCurrentTriangleSAT:true,actualFiniteMeshWorldMatrices:true,actualNativeRootScale:r.native_root_scale,actualSameNativeSupportCells:r.actual_current_support_cells.length,actualRootHeight:bb.max.y-bb.min.y,actualWorldBounds:[bb.min.toArray(),bb.max.toArray()],actualSourceMaterialPort:r.kind===2?'original exact licensed boulder source geometry/UV/texture with localized dual oblique iron fracture seams':r.kind===1?'exact licensed spruce and beech PBR alpha and authored current thin transmission':'original authentic licensed shrub and fruit materials unchanged',actualNoGenericFallback:true,actualNoNewGameplayOrCollision:true,actualShadowCastProfilePreserved:r.kind!==1,actualTriangleBudget:fit.total,actualIronLocalizedMaterial:r.kind===2?{sourceMeshGeometryAndUVUnchanged:true,originalPBRMapsUnchanged:true,sourceLocalSeams:2,cpuAreaWeightedCore:.15900799498257465,cpuAreaWeightedExtent:.34083147017510607,sourceTriangleQuadratureSamples:42840,maxMetalness:.48,coreRoughness:.42,globalTint:false}:null,public:false}};
 },dispose(){iron.dispose();const geos=new Set(),mats=new Set(),textures=new Set();for(const tree of [beech,spruce])tree.root.traverse(n=>{if(n.isMesh){geos.add(n.geometry);mats.add(n.material);for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap','alphaMap'])if(n.material[k])textures.add(n.material[k]);}});for(const m of leafCache.keys())mats.add(m);for(const g of geos)g.dispose();for(const m of mats)m.dispose();for(const t of textures)t.dispose();ktx.dispose();}};
}
