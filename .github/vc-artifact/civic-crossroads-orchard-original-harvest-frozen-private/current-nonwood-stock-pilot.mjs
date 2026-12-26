/** Source-only original current food/iron stock presentation, no new resource,
 * quantity, occupancy, collision, model authority or hidden map data. */
import * as T from 'three/webgpu';
import {texture,positionLocal,dot,vec3,float,sin,smoothstep,mix} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {MAPS,cellIndex,physicalCenter} from './actual-topology.mjs';
import {authorizedMask,aabbSupported,triangleSupported} from './actual-footprint-fit.mjs';
const Apple={file:'apple-tree-lod2.glb',bytes:482968,sha:'d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100',source:4398,real:3366,zero:1032,bounds:[[-2.614549398422241,-.20000000298023224,-2.113589064284073],[2.6977665424346924,4.809567453724481,2.87397146582236]]};
const OLD={berry:{key:'stock:0',sha:'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',tris:584},ore:{key:'stock:2',sha:'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',tris:2040}};
const dec={'basis_transcoder.js':[57529,'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],'basis_transcoder.wasm':[527333,'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],'meshopt_decoder.module.js':[28989,'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47']};
const ck=(x,m)=>{if(!x)throw Error('HOLD nonwood '+m)},eq=(a,b,e=1e-5)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((n,i)=>Number.isFinite(n)&&Math.abs(n-b[i])<=e),hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactly(u,n,h){ck(u.origin===location.origin,'origin');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'asset HTTP');const b=await r.arrayBuffer();ck(b.byteLength===n&&await hash(b)===h,'asset source bytes');return b;}
function triangleWalk(root,fn){let total=0;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();root.updateMatrixWorld(true);root.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,p=g.getAttribute('position'),normal=g.getAttribute('normal'),uv=g.getAttribute('uv'),idx=g.index,N=idx?.count??p?.count;const mats=Array.isArray(n.material)?n.material:[n.material];ck(!n.isSkinnedMesh&&p&&normal&&mats.every(m=>!m?.map||!!uv)&&N%3===0,'actual static attributes');for(let i=0;i<N;i+=3){const ids=[0,1,2].map(k=>idx?idx.getX(i+k):i+k);a.fromBufferAttribute(p,ids[0]).applyMatrix4(n.matrixWorld);b.fromBufferAttribute(p,ids[1]).applyMatrix4(n.matrixWorld);c.fromBufferAttribute(p,ids[2]).applyMatrix4(n.matrixWorld);ck(fn(a,b,c,n,ids)!==false,'triangle geometry');total++;}});return total;}
function sourceTemplate(row,expected){ck(row?.scene&&row.row?.sha256===expected.sha&&row.row?.triangles===expected.tris&&row.row?.actual_reusable_audit&&!row.row.world_geometry,'actual prior source identity');const clone=row.scene.clone(true);ck(triangleWalk(clone,()=>true)===expected.tris,'actual prior source triangles');const box=new T.Box3().setFromObject(clone,true);ck(!box.isEmpty()&&box.min.y>=-.005&&box.max.y>0,'grounded donor bounds');return {root:clone,box,tri:expected.tris,sha:expected.sha};}
function applePrototype(g){ck(g.animations.length===0,'static orchard source');const root=g.scene;root.updateMatrixWorld(true);const box=new T.Box3().setFromObject(root,true);ck(eq(box.min.toArray(),Apple.bounds[0],.002)&&eq(box.max.toArray(),Apple.bounds[1],.002),'exact creator bounds');const rows=[],counts=new Map(),keepIndex=new Map(),u=new T.Vector3(),v=new T.Vector3();let zero=0;
 root.traverse(n=>{if(!n.isMesh)return;const m=n.material;ck(!Array.isArray(m)&&m.isMeshStandardMaterial&&m.map&&!m.transparent,'actual apple materials');const name=m.name,leaf=name==='apple_leaves_lod2',fruit=name==='apple_lod2',bark=name==='apple_bark_lod2';ck(leaf||fruit||bark,'creator material identity');ck(!!m.normalMap===!fruit&&!m.roughnessMap&&!m.metalnessMap&&!m.aoMap&&Math.abs(m.alphaTest-(leaf?.5:0))<1e-6&&m.side===(leaf||fruit?T.DoubleSide:T.FrontSide),'creator map/alpha contract');ck(n.geometry.index,'exact indexed donor');keepIndex.set(n,[]);counts.set(n,{material:name,source:0,zero:0,kept:0});});
 const all=triangleWalk(root,(a,b,c,n,ids)=>{const r=counts.get(n);r.source++;const cross=u.subVectors(b,a).cross(v.subVectors(c,a));const length=cross.length();if(length===0){ck(r.material==='apple_lod2','zero triangle only fruit');r.zero++;zero++;}else{ck(length>=1e-10,'near-zero source triangle');keepIndex.get(n).push(...ids);r.kept++;}return true;});
 ck(all===Apple.source&&zero===Apple.zero&&counts.size===4,'exact source zero-only removal count');for(const[n,r]of counts){if(r.zero){const before=n.geometry;n.geometry=before.clone();n.geometry.setIndex(keepIndex.get(n));before.dispose();}rows.push(r);}ck(triangleWalk(root,()=>true)===Apple.real&&rows.filter(x=>x.zero).length===1,'real filtered topology');return {root,box,tri:Apple.real,sha:Apple.sha,repair:{source_triangles:all,exact_zero_removed:zero,nonzero_triangles_retained:Apple.real,parts:rows,source_materials_unchanged:true}};
}
// Only the exact authorized iron photogrammetry template receives a local
// mineral material. Existing licensed base/normal/roughness textures stay;
// authored iron/oxide surface strata do not create geometry, quantity or ore.
function portIronOutcrop(src){
 let port=null;src.root.traverse(n=>{if(!n.isMesh)return;const m=n.material;
 ck(!port&&!Array.isArray(m)&&m.isMeshStandardMaterial&&m.name==='boulder_01'&&m.map&&m.normalMap&&m.roughnessMap&&m.side===T.DoubleSide&&!m.transparent&&m.alphaTest===0&&m.metalness===0,'exact iron source PBR family');
 port=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_WEATHERED_IRON_SOURCE',map:m.map,normalMap:m.normalMap,normalMapType:m.normalMapType,normalScale:m.normalScale.clone(),roughness:m.roughness,roughnessMap:m.roughnessMap,metalness:m.metalness,metalnessMap:m.metalnessMap,side:m.side,transparent:m.transparent,depthTest:m.depthTest,depthWrite:m.depthWrite,opacity:m.opacity,alphaTest:m.alphaTest,toneMapped:m.toneMapped});
 const sample=texture(m.map).rgb,luma=dot(sample,vec3(.23,.68,.09)),P=positionLocal;
 const strata=sin(P.y.mul(13.1).add(P.x.mul(4.3)).add(sin(P.z.mul(6.7)).mul(.55)));
 const vein=smoothstep(.70,.96,strata).mul(smoothstep(.045,.18,luma)).mul(.76);
 const oxide=smoothstep(.18,.72,strata).mul(float(1).sub(vein)).mul(.34);
 const rock=sample.mul(vec3(.89,.95,1.00)),oxidized=sample.mul(vec3(1.04,.69,.42)),iron=sample.mul(vec3(.56,.64,.67)).add(vec3(.020,.024,.026));
 port.colorNode=mix(mix(rock,oxidized,oxide),iron,vein);
 port.roughnessNode=mix(texture(m.roughnessMap).g.mul(m.roughness),float(.60),vein);port.metalnessNode=vein.mul(.24);
 ck(port.map===m.map&&port.normalMap===m.normalMap&&port.normalScale.equals(m.normalScale)&&port.roughnessMap===m.roughnessMap,'original iron texture/normal identity');n.material=port;
 });ck(port,'exact iron material port');return port;
}
// Original decorative orchard harvest station. One visual group with locally
// authored solid geometry, no quantity inference or separate stock/selection.
async function authoredHarvestPrototype(){
 const pos=[],nor=[],col=[];
 function add(g,p,r,hex){
  if(g.index){const v=g.toNonIndexed();g.dispose();g=v;}
  const m=new T.Matrix4().compose(new T.Vector3(...p),new T.Quaternion().setFromEuler(new T.Euler(...r)),new T.Vector3(1,1,1));g.applyMatrix4(m);
  const a=g.getAttribute('position'),n=g.getAttribute('normal'),c=new T.Color(hex);
  ck(a&&n&&a.count===n.count&&a.count%3===0,'original harvest geometry');
  for(let i=0;i<a.count;i++){pos.push(a.getX(i),a.getY(i),a.getZ(i));nor.push(n.getX(i),n.getY(i),n.getZ(i));col.push(c.r,c.g,c.b);}g.dispose();
 }
 const box=(p,d,c)=>add(new T.BoxGeometry(...d),p,[0,0,0],c);
 // Raised four-foot harvest slat chest with visible separated timber boards.
 const wood=[0x795537,0x966c46,0x65482e,0xa47d54];
 for(const x of [-.14,.48])for(const z of [-.20,.20])box([x,.055,z],[.065,.11,.065],wood[2]);
 for(let i=0;i<5;i++)box([.17,.13,-.19+i*.095],[.67,.035,.075],wood[i%4]);
 for(let i=0;i<3;i++){
  const y=.205+i*.087;for(const z of [-.21,.21])box([.17,y,z],[.71,.064,.035],wood[(i+(z>0?1:0))%4]);
  for(const x of [-.18,.52])box([x,y,0],[.035,.064,.42],wood[(i+(x>0?2:0))%4]);
 }
 for(const x of [-.18,.52])for(const z of [-.21,.21])box([x,.25,z],[.052,.30,.052],wood[2]);
 // Hand-woven open gathering basket. Rounded bands and vertical willow ribs.
 const bx=-.47,bz=.025;
 add(new T.CylinderGeometry(.145,.115,.035,12),[bx,.06,bz],[0,0,0],0x866640);
 for(let i=0;i<6;i++)add(new T.TorusGeometry(.135+i*.012,.013,4,12),[bx,.083+i*.035,bz],[Math.PI/2,0,0],i%2?0xb79959:0x96723e);
 for(let i=0;i<12;i++){const a=i*Math.PI/6;add(new T.CylinderGeometry(.009,.009,.205,5),[bx+Math.cos(a)*.164,.177,bz+Math.sin(a)*.164],[0,0,0],0x795a33);}
 // Decorative 3D ripe fruit is not a display of model quantity.
 const fruit=[[.02,.285,-.09],[.16,.29,.02],[.32,.285,-.09],[.40,.28,.09],[.08,.29,.15],[-.49,.265,.01],[-.41,.25,.08],[-.52,.25,-.06]];
 fruit.forEach((p,i)=>add(new T.SphereGeometry(.057,8,5),p,[0,0,0],[0xa64029,0xa94d2c,0xd07331,0x8d3528][i%4]));
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeBoundingBox();g.computeBoundingSphere();
 const mesh=new T.Mesh(g,new T.MeshStandardMaterial({name:'VC_ORIGINAL_HARVEST_TIMBER_WILLOW_FRUIT',vertexColors:true,roughness:.84,metalness:0})),root=new T.Group();root.add(mesh);
 const box3=new T.Box3().setFromObject(root,true),tri=triangleWalk(root,()=>true);ck(tri>=500&&tri<=2000,'bounded original harvest source');
 const sha=await hash(new TextEncoder().encode('vc-original-harvest-slat-chest-open-willow-basket-solid-fruit/1'));
 return {root,box:box3,tri,sha,authored:true,dispose(){g.dispose();mesh.material.dispose();}};
}
function relativeOffset(x,z,a){return [x*Math.cos(a)+z*Math.sin(a),-x*Math.sin(a)+z*Math.cos(a)];}
function cameraNear(v,p){const [,,w,h]=v.logical_rect,d=p.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0),r=w/h,high=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/r;return Math.abs(dot(v.basis[0]))<=high*r/2+4&&Math.abs(dot(v.basis[1]))<=high/2+4;}
function place(src,{x,z,yaw,scale,ys=scale}){const root=new T.Group(),n=src.root.clone(true),center=src.box.getCenter(new T.Vector3());n.position.x-=center.x;n.position.z-=center.z;n.position.y-=src.box.min.y;root.add(n);root.position.set(x,0,z);root.rotation.y=yaw;root.scale.set(scale,ys,scale);return root;}
function groupPlan(parts,row,t,mask){const root=new T.Group();root.position.fromArray(row.world);for(const p of parts){const n=place(p.src,p);n.name='nonwood-art:'+p.name;root.add(n);}root.updateMatrixWorld(true);const bb=new T.Box3().setFromObject(root,true);if(!aabbSupported(t,mask,[bb.min.x,bb.min.z],[bb.max.x,bb.max.z]))return null;let tri=0;try{tri=triangleWalk(root,(a,b,c)=>triangleSupported(t,mask,[[a.x,a.z],[b.x,b.z],[c.x,c.z]]));}catch{return null;}const expected=parts.reduce((n,p)=>n+p.src.tri,0);ck(tri===expected,'all full source triangles');root.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});return{node:root,tri,parts:parts.map(({src,...p})=>({...p,source_sha256:src.sha,triangles:src.tri,...(src.repair?{actual_source_zero_face_repair:src.repair}:{}),...(src.authored?{actual_original_authored_decorative_geometry:true,source_identity_kind:"original_geometry_contract_not_downloaded_asset"}:{})})),bounds:[bb.min.toArray(),bb.max.toArray()]};}
export async function createCurrentNonwoodStockPilot({renderer,entityGroup,templates,assetBase,decoderBase,mapCount,expectedBackend="webgpu"}){
 ck(MAPS[mapCount]&&["webgpu","webgl2"].includes(expectedBackend),'explicit private backend/count');const backend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":"unknown";ck(backend===expectedBackend,'actual renderer backend mismatch; no fallback');if(backend==="webgpu")ck(renderer.backend.device?.queue?.onSubmittedWorkDone,'actual WebGPU device/queue');else ck((renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext,'actual WebGL2 context');const ab=new URL(assetBase,location.href),db=new URL(decoderBase,location.href);ck(ab.pathname.endsWith('/')&&db.pathname.endsWith('/'),'exact local asset directories');for(const[n,p]of Object.entries(dec))await exactly(new URL(n,db),...p);await MeshoptDecoder.ready;const ktx=new KTX2Loader().setTranscoderPath(db.href).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);const apple=applePrototype(await loader.parseAsync(await exactly(new URL(Apple.file,ab),Apple.bytes,Apple.sha),'./')),berry=sourceTemplate(templates.get(OLD.berry.key),OLD.berry),ore=sourceTemplate(templates.get(OLD.ore.key),OLD.ore);const orePort=portIronOutcrop(ore),harvest=await authoredHarvestPrototype();
 let session=null,seq=-1,last=null;const live=new Map();const clear=id=>{const r=live.get(id);if(r){r.node.removeFromParent();live.delete(id);}};const reset=()=>{for(const id of live.keys())clear(id);};
 function plan(row,t,mask){
  const large=row.cells.length>=19,rot=(row.id%4)*Math.PI/2,tries=[0,Math.PI/2,Math.PI,3*Math.PI/2];
  // Each part is exact real source geometry inside one actual stock, never a
  // separate gameplay object. All transforms pass the original SAT in groupPlan.
  const piece=(src,name,x,z,yaw,scale,ys,angle)=>{const [px,pz]=relativeOffset(x,z,angle);return {name,src,x:px,z:pz,yaw,scale,ys};};
  if(row.kind===0){
   for(const scale of large?[.52,.47,.42,.37,.33]:[.36,.33,.30,.27])for(const density of [1,.91,.82])for(const yaw of tries){
    const a=yaw+rot,reach=large?.78:.53,bs=(large?.92:.70)*density;
    const p=groupPlan([
     piece(apple,'mature-orchard-apple',0,-.18,a,scale,scale*1.28,a),
     piece(berry,'berry-perimeter-a',reach,.37,a+.32,bs,bs*1.39,a),
     piece(berry,'berry-perimeter-b',-reach,.34,a-1.13,bs*.89,bs*1.27,a),
     piece(harvest,'original-harvest-slats-willow-ripe-fruit',0,large?1.02:.78,a,large?1.13:.88,large?1.13:.88,a)
    ],row,t,mask);if(p)return p;
   }
  }else{
   for(const scale of large?[1.48,1.35,1.22,1.1,.98]:[1.10,1.00,.92,.84,.76])for(const yaw of tries){
    const a=yaw+rot,reach=large?.78:.53;
    const p=groupPlan([
     piece(ore,'weathered-main-iron-slab',-.15,-.10,a,scale,scale*1.30,a),
     piece(ore,'fractured-iron-shoulder',reach,.35,a+1.07,scale*.49,scale*.66,a),
     piece(ore,'weathered-iron-fragment',reach*.82,-.49,a-.86,scale*.36,scale*.42,a)
    ],row,t,mask);if(p)return p;
   }
  }return null;
 }
 return{sync(s){const a=s?.nonwood_stock_art_current,t=s?.terrain,g=MAPS[mapCount];if(!s?.active||s.lineage!==3||s.seat!==0||t?.hex!==g.hex||t.radius!==g.radius||t.width!==g.width||Math.abs(t.cell_m-.85)>1e-6||a?.schema!=='vc-r210-current-nonwood-stock-art/1'||!Array.isArray(a.rows)){reset();session=null;seq=-1;last=null;return {status:'HOLD_NONWOOD_CURRENT_AUTHORITY',rendered:[],held:[]};}if(s.session!==session){reset();session=s.session;seq=-1;}if(s.sequence<=seq)return last;seq=s.sequence;
 const eligible=new Set(),rendered=[],held=[],seen=new Set();let tri=0,culled=0;for(const row of a.rows){try{ck(Number.isSafeInteger(row.id)&&!seen.has(row.id)&&[0,2].includes(row.kind)&&row.left>0,'positive exact natural stock');seen.add(row.id);const r=s.stocks.find(v=>v.id===row.id);ck(r&&r.kind===row.kind&&r.left===row.left&&r.owner===row.owner&&eq(r.cell,row.cell)&&eq(r.world,row.world),'same authorized stock identity');const mask=authorizedMask(t,row.cells);ck(mask.has(row.cell.join(','))&&eq(physicalCenter(t,...row.cell),[row.world[0],row.world[2]],1e-4)&&row.world[1]===0,'actual center');if(!cameraNear(s.view,row.world)){culled++;continue;}ck(rendered.length<24,'bounded near-camera stock count');const fingerprint=JSON.stringify([row.kind,row.world,row.cells]);let p=live.get(row.id);if(p?.fingerprint!==fingerprint){clear(row.id);p=null;}if(!p){p=plan(row,t,mask);ck(p,'no actual full footprint resource fit');p.fingerprint=fingerprint;live.set(row.id,p);}ck(tri+p.tri<=96000,'bounded source tri budget');tri+=p.tri;eligible.add(row.id);if(!p.node.parent)entityGroup.add(p.node);rendered.push({id:'stock:'+row.id,stock:row.id,kind:row.kind,actual_left:row.left,actual_owner:row.owner,actual_current_mask_cells:row.cells.length,actual_center:row.world,actual_full_triangle_sat:true,triangles:p.tri,parts:p.parts,actual_world_bounds:p.bounds});}catch(e){clear(row.id);held.push({id:row.id,kind:row.kind,error:String(e)});}}for(const id of live.keys())if(!eligible.has(id))clear(id);last={status:held.length?'HOLD_SOME_CURRENT_NONWOOD':'PRIVATE_CURRENT_NONWOOD_ART',rendered,held,culled,actual_rendered_triangles:tri,actual_backend:backend,requested_backend:expectedBackend,actual_no_backend_fallback:true,actual_finite_visibility:true,source_model_mutation:false,actual_stock_count_changed:false,actualResourceClusterCandidate:{scope:'private exact authored current food/iron cluster',actual_food_source_materials_unchanged:true,actual_iron_source_albedo_normal_roughness_textures_unchanged:true,actual_iron_weathered_material_port:true,actual_stock_semantics_unchanged:true,maximum_parts_per_stock:4,actual_original_mature_orchard_harvest_station:true,actual_decorative_fruit_not_quantity:true,actual_private_candidate:true,visual_admission:false},public:false};return last;},dispose(){reset();orePort.dispose();harvest.dispose();ktx.dispose();apple.root.traverse(n=>{if(n.isMesh){n.geometry.dispose();n.material.dispose();}});}};
}
