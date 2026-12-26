/** Private real Three r188 reusable licensed asset loader. No world snapshot,
 * no automatic production swap. Exact local files + verified decoder bytes.
 * Must be called only in actual initialized WebGPU test. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const row={
 'castle-keep':{kind:'town_center',bounds:[5.2,4.0],reference:[[-16.200000762939453,-.051032018543613944,-12.099382381623732],[16.200000762939453,27.800761895926904,12.300126783047503]],lods:{1:[1209296,'8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f',15600,68],2:[255268,'21db454fa55190e229c1997e2bdb34815f1b787b7d0bab9cb64858be9ee225a7',5336,0]}},
 'timber-frame-house':{kind:'housing',bounds:[2.2,1.8],reference:[[-5.5,-.020293076873979743,-3.448720861413341],[7.596738338470459,10.419811248779297,4.1733434993754255]],lods:{1:[751972,'af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d',10946,37],2:[135500,'be0ed9e3f126adf698ac0a1eeecc067e55adc6bba2e4dedbd607c0bdd69c328f',2054,0]}},
 'bakers-awning-stall':{kind:'market',bounds:[2.7,2.0],reference:[[-1.2599524426955773,0,-.5700177736949866],[1.2599524426955773,2.5269999504089355,.7874532528591102]],lods:{1:[92032,'3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82',2182,268],2:[38640,'dce7eeee518c16ecbe70eef40a49346df152d4c2a44f0653f1cbe234e61d303f',1160,138]}}
};
const decoderPins={
 'basis_transcoder.js':[57529,'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],
 'basis_transcoder.wasm':[527333,'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],
 'meshopt_decoder.module.js':[28989,'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47']
};
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exact(url,p){if(url.origin!==location.origin)throw Error('external source forbidden');const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('exact asset HTTP');const b=await r.arrayBuffer();if(b.byteLength!==p[0]||await sha(b)!==p[1])throw Error('exact asset source byte identity');return b}
export async function createTevyCatalog({renderer,assetBase,decoderBase}){
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const d=new URL(decoderBase,location.href);if(!d.pathname.endsWith('/'))throw Error('immutable local decoder directory path required');
 // Use exactly the bytes already verified above the Three decoder boundary.
 // The isolated manager only substitutes the two known decoder URLs. No
 // global fetch/cache mutation or GLTF/other source interception.
 const decoderURLs=new Map(),used=new Set();
 let ktx,started=false;
 try {
  for(const [name,p] of Object.entries(decoderPins)){
   const url=new URL(name,d),bytes=await exact(url,p);
   if(name==='basis_transcoder.js'||name==='basis_transcoder.wasm'){
    const blob=URL.createObjectURL(new Blob([bytes],{type:name.endsWith('.wasm')?'application/wasm':'text/javascript'}));
    decoderURLs.set(url.href,blob);
   }
  }
  await MeshoptDecoder.ready;
  const manager=new T.LoadingManager();
  manager.setURLModifier(url=>{
   if(!decoderURLs.has(url))throw Error('unexpected scoped KTX2 decoder URL');
   used.add(url);return decoderURLs.get(url);
  });
  ktx=new KTX2Loader(manager).setTranscoderPath(d.href);
  ktx.detectSupport(renderer);
  started=true;
  await ktx.init(); // r188 actual FileLoader obtains both exact Blob bytes once.
  if(used.size!==2||!Array.from(decoderURLs.keys()).every(url=>used.has(url)))throw Error('exact decoder byte reuse not observed');
  manager.setURLModifier(undefined); // normal verified GLB embedded texture loading resumes after initialization.
 }catch(err){if(started)ktx.dispose();throw err}
 finally{for(const url of decoderURLs.values())URL.revokeObjectURL(url)}
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),loaded=new Map();
 async function get(slug,lod=1){
  const meta=row[slug],pin=meta?.lods[lod];if(!pin)throw Error('unknown exact licensed source/LOD');
  const id=slug+':'+lod;if(loaded.has(id))return loaded.get(id);
  const url=new URL(slug+'-lod'+lod+'.glb',assetBase),buf=await exact(url,pin),g=await loader.parseAsync(buf,'./');
  const root=g.scene;root.updateMatrixWorld(true);
  const exactHouseLOD2=slug==="timber-frame-house"&&lod===2&&pin[1]==="be0ed9e3f126adf698ac0a1eeecc067e55adc6bba2e4dedbd607c0bdd69c328f",sourceMaterialRows=new Map();let triangleCount=0,degenerate=0,materialMaps=0;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),v1=new T.Vector3(),v2=new T.Vector3();
  root.traverse(n=>{
   if(!n.isMesh)return;
   const p=n.geometry.getAttribute('position'),ib=n.geometry.index;if(!p||!n.geometry.getAttribute('normal'))throw Error('actual decoded source missing geometry');
   const N=ib?.count??p.count;if(N%3)throw Error('nontri source');
   triangleCount+=N/3;
   for(let i=0;i<N;i+=3){a.fromBufferAttribute(p,ib?ib.getX(i):i).applyMatrix4(n.matrixWorld);b.fromBufferAttribute(p,ib?ib.getX(i+1):i+1).applyMatrix4(n.matrixWorld);c.fromBufferAttribute(p,ib?ib.getX(i+2):i+2).applyMatrix4(n.matrixWorld);if(v1.subVectors(b,a).cross(v2.subVectors(c,a)).length()<1e-10)degenerate++;}
   for(const m of Array.isArray(n.material)?n.material:[n.material]){if(m.map&&m.normalMap&&m.roughnessMap)materialMaps++;if(exactHouseLOD2){if(!m?.isMeshStandardMaterial)throw Error('HOLD exact LOD2 source material type');const v={name:m.name,basecolor:!!m.map,normal:!!m.normalMap,metallicRoughness:!!m.roughnessMap&&!!m.metalnessMap,occlusion:!!m.aoMap};const prior=sourceMaterialRows.get(m.name);if(prior&&JSON.stringify(prior)!==JSON.stringify(v))throw Error('HOLD conflicting source LOD2 material');sourceMaterialRows.set(m.name,v);if(m.name==='dark_l2'&&(Math.abs(m.roughness-.800000011920929)>1e-6||m.metalness!==0||m.color.toArray().some((x,i)=>Math.abs(x-[.0043914420530200005,.004024717025458813,.0036765073891729116][i])>1e-6)))throw Error('HOLD exact LOD2 dark material factors');}}
   n.castShadow=true;n.receiveShadow=true;
  });
  if(triangleCount!==pin[2])throw Error('actual loaded GLB triangle evidence changed');
  if(exactHouseLOD2){const names=['dark_l2','daub_l2','dressed_l2','oak_l2','plank_l2','shingle_l2','stone_l2','thatch_l2','wood_l2'];if(materialMaps!==0||sourceMaterialRows.size!==9||!names.every(name=>{const v=sourceMaterialRows.get(name),tex=name!=='dark_l2';return v&&v.basecolor===tex&&v.metallicRoughness===tex&&!v.normal&&!v.occlusion;}))throw Error('HOLD exact creator LOD2 nine-material texture contract');}else if(!materialMaps)throw Error('actual loaded GLB PBR evidence changed');
  const sourceBounds=new T.Box3().setFromObject(root),[lo,hi]=meta.reference;
  // Both LODs share exact LOD1 scale and origin; never independently inflate
  // reduced LODs. LOD2 house silhouette differs, so DO NOT switch LODs in
  // gameplay until actual screen-space and pick test.
  const scale=Math.min(meta.bounds[0]/(hi[0]-lo[0]),meta.bounds[1]/(hi[2]-lo[2]));
  const wrapper=new T.Group();wrapper.name='tevy:'+slug+':'+lod;root.scale.multiplyScalar(scale);
  root.position.set(-scale*(lo[0]+hi[0])*.5,-scale*lo[1],-scale*(lo[2]+hi[2])*.5);wrapper.add(root);
  wrapper.updateMatrixWorld(true);const fitted=new T.Box3().setFromObject(wrapper);
  if(fitted.min.x<-meta.bounds[0]/2-.002||fitted.max.x>meta.bounds[0]/2+.002||fitted.min.z<-meta.bounds[1]/2-.002||fitted.max.z>meta.bounds[1]/2+.002||fitted.min.y<-.003)throw Error('actual source fit outside declared game envelope');
  const result={kind:meta.kind,wrapper,actual_source_sha:pin[1],actual_source_triangles:triangleCount,actual_source_degenerate_cpu_reference:pin[3],actual_render_loader_degenerate:degenerate,actual_pbr_map_mesh_materials:materialMaps,...(exactHouseLOD2?{actual_lod2_house_creator_material_contract:[...sourceMaterialRows.values()],actual_lod2_house_creator_no_normal_or_ao:true}:{}),sourceBounds:[sourceBounds.min.toArray(),sourceBounds.max.toArray()],actual_candidate_bounds:[fitted.min.toArray(),fitted.max.toArray()],uniformScale:scale,actual_full_occupied_mask_qualified:false,visual_admission:false};
  loaded.set(id,result);return result;
 }
 return {get,dispose(){for(const {wrapper} of loaded.values())wrapper.traverse(n=>{if(n.isMesh){n.geometry.dispose();for(const m of Array.isArray(n.material)?n.material:[n.material])m.dispose()}});ktx.dispose()}};
}
