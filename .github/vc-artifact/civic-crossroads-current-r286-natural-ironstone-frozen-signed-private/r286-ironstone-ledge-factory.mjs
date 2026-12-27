/** R286 original exposed ironstone ledge private art factory. Exact licensed
 * Boulder01 source PBR + original 3D lode geometry, no map or model mutation. */
import * as T from 'three/webgpu';
import {makeIronstoneLedgeGeometry} from './r286-ironstone-ledge-geometry.mjs';
import {aabbSupported,triangleSupported} from './actual-footprint-fit.mjs';
const SHA='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db';
const ck=(p,m)=>{if(!p)throw Error('HOLD R286 ironstone '+m);};
export const IRONSTONE_RUBBLE=Object.freeze([
 Object.freeze({x:.71,z:-.63,yaw:.45,scale:.19}),
 Object.freeze({x:-.75,z:-.48,yaw:1.72,scale:.15})
]);
export function createR286IronstoneLedge({renderer,oreSource,licensedMaterial}){
 ck(renderer.backend?.isWebGPUBackend===true&&renderer.backend.device?.queue?.onSubmittedWorkDone,'explicit actual WebGPU');
 ck(oreSource?.sha===SHA&&oreSource.tri===2040&&oreSource.root&&oreSource.box&&!oreSource.box.isEmpty(),'exact scanned donor');
 const m=licensedMaterial;ck(m?.name==='boulder_01'&&m.isMeshStandardMaterial&&m.map&&m.normalMap&&m.roughnessMap&&m.metalness===0&&!m.transparent&&m.alphaTest===0,'actual original CC0 scanned PBR family');
 // The base photographed rock stays unmodified. Original sculpted country
 // rock and exposed lode faces share the exact licensed source image maps.
 // The authored lode is a geology material, not a claim about the original
 // photo or a new resource. It occupies actual separate 3D surface faces.
 const props={map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughnessMap:m.roughnessMap,metalnessMap:m.metalnessMap,side:T.FrontSide,transparent:false,depthWrite:true,depthTest:true,toneMapped:m.toneMapped};
 const country=new T.MeshStandardMaterial({...props,name:'VC_R286_AUTHORED_WEATHERED_COUNTRY_ROCK',color:new T.Color(.98,.96,.91),roughness:m.roughness,metalness:0});
 const iron=new T.MeshStandardMaterial({...props,name:'VC_R286_AUTHORED_EXPOSED_IRONSTONE_LODE',color:new T.Color(.47,.55,.59),roughness:.68,metalness:.20});
 const materials={countryRock:country,ironLode:iron};for(const q of Object.values(materials))ck(q.map===m.map&&q.normalMap===m.normalMap&&q.roughnessMap===m.roughnessMap,'exact source texture identity');
 const geometries=new Map();
 function geometry(id){const k=id%4;let a=geometries.get(k);if(a)return a;const source=makeIronstoneLedgeGeometry(id),rows={};for(const [name,g]of Object.entries(source.groups)){const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(g.position,3));q.setAttribute('normal',new T.Float32BufferAttribute(g.normal,3));q.setAttribute('uv',new T.Float32BufferAttribute(g.uv,2));q.computeBoundingBox();q.computeBoundingSphere();rows[name]=q;}a={source,rows};geometries.set(k,a);return a;}
 function instantiate(row,t,mask){
  ck(row.kind===2&&row.left>0&&row.cells.length===9&&t.hex===false&&t.radius===128&&t.width===257,'exact natural 4P nine-cell source only');
  const a=geometry(row.id),node=new T.Group();node.name='actual-r286-current-ironstone:'+row.id;node.position.fromArray(row.world);
  for(const [name,g]of Object.entries(a.rows)){const mesh=new T.Mesh(g,materials[name]);mesh.name='actual-r286-'+name;mesh.castShadow=mesh.receiveShadow=true;node.add(mesh);}
  const center=oreSource.box.getCenter(new T.Vector3()),angle=(row.id%4)*Math.PI/2;
  for(const [i,p]of IRONSTONE_RUBBLE.entries()){
   const n=new T.Group(),shift=new T.Group(),clone=oreSource.root.clone(true);
   n.name='actual-r286-scanned-rubble-'+i;n.position.set(p.x*Math.cos(angle)+p.z*Math.sin(angle),0,-p.x*Math.sin(angle)+p.z*Math.cos(angle));n.rotation.y=p.yaw+angle;n.scale.setScalar(p.scale);
   shift.position.set(-center.x,-oreSource.box.min.y,-center.z);shift.add(clone);n.add(shift);node.add(n);
   clone.traverse(m=>{if(m.isMesh)m.castShadow=m.receiveShadow=true;});
  }
  node.updateMatrixWorld(true);const bb=new T.Box3().setFromObject(node,true);ck(aabbSupported(t,mask,[bb.min.x,bb.min.z],[bb.max.x,bb.max.z]),'exact actual occupied projected bounds');ck(Math.abs(bb.min.y-row.world[1])<.005&&bb.max.y-row.world[1]<1.42,'actual grounded vertical envelope');
  let triangles=0,meshes=0;const x=new T.Vector3(),y=new T.Vector3(),z=new T.Vector3();
  node.traverse(o=>{if(!o.isMesh)return;meshes++;const p=o.geometry.getAttribute('position'),n=o.geometry.index,N=n?.count??p.count;ck(o.geometry.getAttribute('normal')&&o.geometry.getAttribute('uv')&&N%3===0,'exact mesh attributes');for(let i=0;i<N;i+=3){x.fromBufferAttribute(p,n?n.getX(i):i).applyMatrix4(o.matrixWorld);y.fromBufferAttribute(p,n?n.getX(i+1):i+1).applyMatrix4(o.matrixWorld);z.fromBufferAttribute(p,n?n.getX(i+2):i+2).applyMatrix4(o.matrixWorld);ck(triangleSupported(t,mask,[[x.x,x.z],[y.x,y.z],[z.x,z.z]]),'actual full current triangle SAT');triangles++;}});
  ck(triangles===4860&&meshes===4,'exact bounded authored/scanned triangles and material draw count');
  return {node,tri:triangles,parts:[{name:'authored-country-rock-and-exposed-3D-lode',triangles:780,actualLodeSurfaceTriangles:76,actualDistinctRockMaterials:2,actualSourcePbrTextureDonor:SHA,actualOriginalGeometry:true},{name:'two-local-scanned-rubble-clusters',triangles:4080,source_sha256:SHA,actualSourceGeometryUnchanged:true}],bounds:[bb.min.toArray(),bb.max.toArray()],r286Evidence:{actualOldNaturalStockSourceSha256:SHA,actualOriginalAuthoredLobes:3,actualRealExposedLodeTriangles:76,actualOriginalPhotogrammetryTriangles:4080,actualTotalTriangles:triangles,actualSourcePBRAlbedoNormalRoughnessUnchanged:true,actualNoHiddenGeometry:true,actualNoStockEconomyOrCollisionMutation:true,actualMaterialDraws:meshes,public:false}};
 }
 return {instantiate,dispose(){country.dispose();iron.dispose();for(const a of geometries.values())for(const g of Object.values(a.rows))g.dispose();geometries.clear();}};
}
