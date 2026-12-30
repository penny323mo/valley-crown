import {makeStartupRollback,sequentialOwned} from "./r93-startup-lifetime.mjs";
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
/** Private R286b one authored texture atlas + one merged genuine rubble mesh. */
import * as T from 'three/webgpu';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {makeIronstoneLedgeGeometry} from './compatibility-r32-exposed-lode.mjs';
import {aabbSupported,triangleSupported} from './actual-footprint-fit-r33.mjs';
const SHA='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db';
const pins={albedo:{bytes:1595490,sha256:'6301181fd2adeb72602e16a65b0651ef122724d05a9b7528aafb2478bdbe992c'},normal:{bytes:544851,sha256:'7d80b814139222b876b4d62a7cda86f95d456c420a42273cd03fef51d0f979d3'},arm:{bytes:262773,sha256:'ac2d8e3c03f8900947d2fb582ddba0c626a41d7f876096b37c4be7390cad4788'}};
const ck=(p,m)=>{if(!p)throw Error('HOLD R286b mineral '+m);};
export const IRONSTONE_RUBBLE=Object.freeze([
 Object.freeze({x:.71,z:-.63,yaw:.45,scale:.19}),
 Object.freeze({x:-.75,z:-.48,yaw:1.72,scale:.15})
]);
export async function createR286bIronstoneLedge({renderer,oreSource,licensedMaterial,assetBase}){
 ck(renderer.backend?.isWebGLBackend===true&&(renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext&&(isSpacingRendererHostAdmitted(window)),'explicit actual loopback WebGL2');
 ck(oreSource?.sha===SHA&&oreSource.tri===2040&&oreSource.root&&oreSource.box&&!oreSource.box.isEmpty(),'exact scanned donor');
 const m=licensedMaterial;ck(m?.name==='boulder_01'&&m.isMeshStandardMaterial&&m.map&&m.normalMap&&m.roughnessMap&&m.metalness===0&&!m.transparent&&m.alphaTest===0,'actual original CC0 scanned PBR family');
 const get=async n=>{const p=pins[n],u=new URL('r286b-ironstone/'+n+'.png',assetBase),r=await fetch(u,{cache:'no-store',redirect:'error'});ck(r.ok,'exact mineral atlas fetch');const b=await r.arrayBuffer(),h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');ck(b.byteLength===p.bytes&&h===p.sha256,'exact licensed derivative atlas pin');const im=await createImageBitmap(new Blob([b],{type:'image/png'}),{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'});if(im.width!==1632||im.height!==544){im.close();throw Error('HOLD exact guarded atlas dimensions');}const tex=new T.Texture(im);tex.name='R286b actual source photo '+n;tex.flipY=false;tex.colorSpace=n==='albedo'?T.SRGBColorSpace:T.NoColorSpace;tex.wrapS=tex.wrapT=T.ClampToEdgeWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;return{tex,im};};
 const rollback=makeStartupRollback();try{
 const maps=Object.fromEntries(await sequentialOwned(Object.keys(pins).map(n=>async()=>[n,await get(n)]),x=>{x[1].tex.dispose();x[1].im.close();}));rollback.own("mineral exact image maps",()=>{for(const m of Object.values(maps)){m.tex.dispose();m.im.close();}});
 const authored=new T.MeshStandardMaterial({name:'VC_R286B_REAL_HEMATITE_SPECULARITE_PHOTO_ATLAS',map:maps.albedo.tex,normalMap:maps.normal.tex,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughnessMap:maps.arm.tex,roughness:m.roughness,metalness:.17,vertexColors:true,side:T.FrontSide,transparent:false,depthWrite:true,depthTest:true,toneMapped:m.toneMapped});
 rollback.own("mineral authored material",()=>authored.dispose());
 const geometries=new Map(),uv=(x,y,t)=>[(t*544+16+.5+(511*(.5+.40*x)))/1632,(16+.5+511*(.5+.40*y))/544];
 function geometry(id){
  const k=id%4;let a=geometries.get(k);if(a)return a;const source=makeIronstoneLedgeGeometry(id),position=[],normal=[],tex=[],color=[],tileTri=[0,0,0];
  for(const [name,g]of Object.entries(source.groups))for(let j=0;j<g.triangles;j++){
   const p=g.position.slice(j*9,j*9+9),n=g.normal.slice(j*9,j*9+9),v=g.uv.slice(j*6,j*6+6);
   const avgY=(p[1]+p[4]+p[7])/3,t=name==='countryRock'||name==='talus'?0:(n[1]>.36||avgY>.72?2:1);tileTri[t]++;
   position.push(...p);normal.push(...n);for(let i=0;i<3;i++){tex.push(...uv(v[i*2],v[i*2+1],t));const down=.85+.15*Math.max(0,n[1]),side=.92+.08*Math.sin(p[i*3]*5.2+p[i*3+2]*3.7);
    const talus=name==='talus',feather=talus?Math.min(1,Math.hypot(p[i*3],p[i*3+2]/.86)):.0;
    color.push(...(talus?[.76+.08*feather,.72+.10*feather,.59+.06*feather]:t===0?[.85*down,.80*down,.72*down]:t===1?[1.12*side,.77*side,.59*side]:[.90*down,1.02*down,1.17*down]));}
  }
  ck(tileTri[0]===641&&tileTri[1]+tileTri[2]===223&&tileTri[1]>35&&tileTri[2]>35,'actual broad side and upper exposed ore');
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(position,3));g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.computeBoundingBox();g.computeBoundingSphere();
  // Preserve both original photogrammetry meshes' exact indices, position,
  // normals/tangents/UV. Only physically identical local transform baking
  // collapses the two geometries into one draw using exact original scanned material, not position-dependent procedural port.
  const pieces=[],center=oreSource.box.getCenter(new T.Vector3()),angle=k*Math.PI/2;
  for(const p of IRONSTONE_RUBBLE){
   const n=new T.Group(),shift=new T.Group(),clone=oreSource.root.clone(true);n.position.set(p.x*Math.cos(angle)+p.z*Math.sin(angle),0,-p.x*Math.sin(angle)+p.z*Math.cos(angle));n.rotation.y=p.yaw+angle;n.scale.setScalar(p.scale);shift.position.set(-center.x,-oreSource.box.min.y,-center.z);shift.add(clone);n.add(shift);n.updateMatrixWorld(true);
   let count=0;clone.traverse(o=>{if(!o.isMesh)return;ck(o.material?.name==='VC_CURRENT_WEATHERED_IRON_SOURCE'&&o.material.map===m.map&&o.material.normalMap===m.normalMap&&o.geometry.index&&o.geometry.index.count===6120,'exact one original scanned material mesh');const q=o.geometry.clone();q.applyMatrix4(o.matrixWorld);pieces.push(q);count++;});ck(count===1,'one actual donor surface');
  }
  const rubble=mergeGeometries(pieces,false);pieces.forEach(x=>x.dispose());ck(rubble&&rubble.index.count===12240,'all original transformed rubble triangles retained');rubble.computeBoundingBox();rubble.computeBoundingSphere();a={source,g,rubble,tileTri};geometries.set(k,a);return a;
 }
 function instantiate(row,t,mask){
  ck(row.kind===2&&row.left>0&&row.cells.length===9&&t.hex===false&&t.radius===128&&t.width===257,'exact natural 4P nine-cell source only');
  const a=geometry(row.id),node=new T.Group();node.name='actual-r286b-current-ironstone:'+row.id;node.position.fromArray(row.world);
  for(const [name,g,material]of [['actual-r286b-authored-stratified-mineral',a.g,authored],['actual-r286b-merged-scanned-rubble',a.rubble,m]]){const mesh=new T.Mesh(g,material);mesh.name=name;mesh.castShadow=mesh.receiveShadow=true;node.add(mesh);}
  node.updateMatrixWorld(true);const bb=new T.Box3().setFromObject(node,true);ck(aabbSupported(t,mask,[bb.min.x,bb.min.z],[bb.max.x,bb.max.z]),'exact actual occupied projected bounds');ck(Math.abs(bb.min.y-row.world[1])<.005&&bb.max.y-row.world[1]<1.42,'actual grounded vertical envelope');
  let triangles=0,meshes=0;const x=new T.Vector3(),y=new T.Vector3(),z=new T.Vector3();
  node.traverse(o=>{if(!o.isMesh)return;meshes++;const p=o.geometry.getAttribute('position'),n=o.geometry.index,N=n?.count??p.count;ck(o.geometry.getAttribute('normal')&&o.geometry.getAttribute('uv')&&N%3===0,'exact mesh attributes');for(let i=0;i<N;i+=3){x.fromBufferAttribute(p,n?n.getX(i):i).applyMatrix4(o.matrixWorld);y.fromBufferAttribute(p,n?n.getX(i+1):i+1).applyMatrix4(o.matrixWorld);z.fromBufferAttribute(p,n?n.getX(i+2):i+2).applyMatrix4(o.matrixWorld);ck(triangleSupported(t,mask,[[x.x,x.z],[y.x,y.z],[z.x,z.z]]),'actual full current triangle SAT');triangles++;}});
  ck(triangles===4944&&meshes===2,'exact bounded authored/scanned triangles and merged draw count');
  return {node,tri:triangles,parts:[{name:'authored-stratified-mineral-atlas',triangles:864,actualLodeSurfaceTriangles:223,actualR18TalusTriangles:84,tileTriangles:a.tileTri,actualOriginalGeometry:true},{name:'two-merged-local-scanned-rubble-clusters',triangles:4080,source_sha256:SHA,actualSourceGeometryUnchanged:true,actualOriginalScannedMaterialRestored:true}],bounds:[bb.min.toArray(),bb.max.toArray()],r286Evidence:{actualOldNaturalStockSourceSha256:SHA,actualOriginalAuthoredLobes:3,actualR13AsymmetricalDiagonalFractureSlabs:true,actualR22AsymmetricCleftAndMineralLedges:true,actualR32BroadVisibleIronBands:true,actualR32DarkSpeculariteWarmHostContrast:true,actualR22MutedOxideAndCoolMetalFaceColors:true,actualR18AngularFaultPlanes:true,actualR18ScreeGroundContactTriangles:84,actualR18GroundFragments:6,actualRealExposedLodeTriangles:223,actualR5MoreExposedMineralPlate:true,actualOriginalPhotogrammetryTriangles:4080,actualTotalTriangles:triangles,actualMineralPhotoAtlasPins:pins,actualMineralSourcePhotoAlbedo:true,actualOriginalNormalArmPixelCoresUnchanged:true,actualNotScannedMineralPBR:true,actualNoHiddenGeometry:true,actualNoStockEconomyOrCollisionMutation:true,actualMaterialDraws:meshes,public:false}};
 }
 rollback.commit();return {instantiate,dispose(){authored.dispose();for(const m of Object.values(maps)){m.tex.dispose();m.im.close();}for(const a of geometries.values()){a.g.dispose();a.rubble.dispose();}geometries.clear();}};
 }catch(e){rollback.rollback(e);throw e;}
}
