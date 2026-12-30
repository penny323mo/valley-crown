import {makeStartupRollback,sequentialOwned} from "./r93-startup-lifetime.mjs";
/** Original art direction, actual CC0 sources. One visual keep compound,
 * never extra houses/market/entities, capacity, or input authority. */
import * as T from 'three/webgpu';
const SRC={keep:['8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f',15600],ward:['be0ed9e3f126adf698ac0a1eeecc067e55adc6bba2e4dedbd607c0bdd69c328f',2054],service:['dce7eeee518c16ecbe70eef40a49346df152d4c2a44f0653f1cbe234e61d303f',1160]};
const TEX={court_diff:['37f59cb579c4f9bc991a4be85c607cc261c8a541523ad073926fdd91edbfcede',516456,true],court_normal:['4fb4c8b4df1e34fefe35865e12ffa4c8173238d5ce2196077466cddc56d833ae',534293,false],court_arm:['775e83ff4dd188fa5ef6cbeeb3718ef09c954e9b9d6a4b18b55bb16b9f822e7b',373002,false]};
// Gate faces local +Z (same exact native yaw). Keep mass shifts back; two
// service dependencies flank a clear 2m+ courtyard entrance. Roof and
// awning are existing source geometry, not faux rectangles or extra sites.
export const COURT_LAYOUT=Object.freeze({keep:{scale:1.12,x:0,z:-.78},ward:{scale:.94,x:-2.02,z:2.68},service:{scale:.76,x:2.04,z:2.67},paving:{width:5.75,depth:2.77,z:2.03,y:.011}});
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactTex(base,n,p){const u=new URL(n+'.png',base);if(u.origin!==location.origin)throw Error('HOLD court material source origin');const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw Error('HOLD actual court source');const b=await r.arrayBuffer();if(b.byteLength!==p[1]||await hash(b)!==p[0])throw Error('HOLD actual court source bytes');const url=URL.createObjectURL(new Blob([b]));let t;try{t=await new T.TextureLoader().loadAsync(url)}finally{URL.revokeObjectURL(url)}t.colorSpace=p[2]?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.needsUpdate=true;return t;}
function pin(t,n){if(t.actual_source_sha!==SRC[n][0]||t.actual_source_triangles!==SRC[n][1]||!t.wrapper?.isObject3D)throw Error('HOLD exact court donor '+n)}
export async function createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase,sharedCourtPool=null}){
 const rollback=makeStartupRollback();try{
 const ward=await catalog.get('timber-frame-house',2),service=await catalog.get('bakers-awning-stall',2);
 const leases=await sequentialOwned(Object.entries(TEX).map(([n,p])=>async()=>{if(sharedCourtPool)return sharedCourtPool.acquire({name:n+".png",sha:p[0],bytes:p[1],color:p[2],load:()=>exactTex(terrainAssetBase,n,p)});const texture=await exactTex(terrainAssetBase,n,p);return {texture,release:()=>texture.dispose()};}),x=>x.release());
 rollback.own("exact court texture leases",()=>{for(const x of leases)x.release();});const tx=leases.map(x=>x.texture);pin(keepTemplate,'keep');pin(ward,'ward');pin(service,'service');if(!ward.actual_lod2_house_creator_no_normal_or_ao||ward.actual_lod2_house_creator_material_contract?.length!==9)throw Error('HOLD exact actual source LOD2 house material contract');
 const [map,normalMap,orm]=tx,mat=new T.MeshStandardMaterial({name:'R207_COURT_ACTUAL_PAVER',map,normalMap,roughnessMap:orm,metalnessMap:orm,aoMap:orm,roughness:1,metalness:1,normalScale:new T.Vector2(.58,.58),side:T.FrontSide});
 rollback.own("court material",()=>mat.dispose());
 const {width:w,depth:d,z,y}=COURT_LAYOUT.paving;
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-w/2,y,z-d/2,-w/2,y,z+d/2,w/2,y,z+d/2,w/2,y,z-d/2],3));g.setAttribute('normal',new T.Float32BufferAttribute([0,1,0,0,1,0,0,1,0,0,1,0],3));g.setAttribute('uv',new T.Float32BufferAttribute([-w/4.8,(z-d/2)/2.4,-w/4.8,(z+d/2)/2.4,w/4.8,(z+d/2)/2.4,w/4.8,(z-d/2)/2.4],2));g.setIndex([0,1,2,0,2,3]);rollback.own("court geometry",()=>g.dispose());
 rollback.commit();return {instantiate(row){if(row.kind!=='town_center'||row.team!==0||!row.complete||row.cells?.length!==81)throw Error('HOLD current square keep scope');const root=new T.Group();root.name='actual-keep-court:'+row.key;root.position.fromArray(row.pose.world);root.rotation.y=row.pose.yaw;
 const parts={},B={};for(const [n,t] of Object.entries({keep:keepTemplate,ward,service})){const k=COURT_LAYOUT[n],x=t.wrapper.clone(true);x.name='keep-court-art:'+n;x.scale.setScalar(k.scale);x.position.set(k.x,0,k.z);x.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.userData.keepCourtDecoration=true;}});x.updateMatrixWorld(true);B[n]=new T.Box3().setFromObject(x,true);root.add(x);parts[n]=x;}
 const pavement=new T.Mesh(g,mat);pavement.name='keep-court-art:paving';pavement.receiveShadow=true;pavement.castShadow=false;pavement.userData.keepCourtDecoration=true;root.add(pavement);
 // Strict separation between three actual loaded volumes. No reclassification
 // of overlap into fake walls. Central path stays clear between annexes.
 for(const a of Object.keys(parts))for(const b of Object.keys(parts))if(a<b&&B[a].intersectsBox(B[b]))throw Error('HOLD court donor clash '+a+'/'+b);
 if(B.service.min.x-B.ward.max.x<1.75)throw Error('HOLD court interior path');root.updateMatrixWorld(true);
 const sourceTriangles=Object.values(SRC).reduce((n,x)=>n+x[1],0),pavingTriangles=g.index.count/3;if(sourceTriangles!==18814||pavingTriangles!==2)throw Error("HOLD exact court named source triangle sum");return {node:root,qualified_source_triangles:sourceTriangles,qualified_total_triangles:sourceTriangles+pavingTriangles,evidence:{scope:'single real occupied keep visual compound, no extra entity/command',source_sha256:SRC,paver_sha256:TEX,layout:COURT_LAYOUT,actual_annex_clearance_m:B.service.min.x-B.ward.max.x,actual_parts:3,actual_source_triangles:sourceTriangles,actual_ward_material_contract:ward.actual_lod2_house_creator_material_contract,actual_ward_source_normal_ao_omitted_by_creator:true,authored_paving_triangles:pavingTriangles,requiresSameFullTriangleSAT:true,keep_authority_unchanged:true,selectable_entities_added:0,public:false}};
 },dispose(){g.dispose();mat.dispose();for(const x of leases)x.release()}};
 }catch(e){rollback.rollback(e);throw e;}
}
