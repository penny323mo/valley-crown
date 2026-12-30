import * as T from 'three/webgpu';
import {loadSixProductionBarracks} from './complete-barracks-loader-r84.mjs';
import {loadActualCurrentStable} from './current-paid-stable-source.mjs';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
const PROFILE='vc-r84-six-paid-production-art/1';
const ck=(x,m)=>{if(!x)throw Error('R84 production HOLD '+m);};
const BARRACKS={manifest:{file:'barracks-source.json',bytes:46898,sha256:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9'},audit:{file:'independent-barracks-source-audit.json',bytes:6747,sha256:'12444aa29a709307e187590bebd3534296f8dd86154ff99740f35235fb510ab6'}};
export async function loadSixBarracks({renderer,assetBase,pinned}){
 const base=new URL('barracks/',assetBase),audit=JSON.parse(new TextDecoder().decode(await pinned(base,BARRACKS.audit)));
 return loadSixProductionBarracks({renderer,base,manifestPin:BARRACKS.manifest,independentAudit:audit,candidateEnvelopeScale:1,candidatePaidMass:false});
}
export function qualifyProduction(a,r,id,mask,t,node){
 const kind=r.kind,expect=kind==='barracks'?{cells:19,tri:4856}:{cells:31,tri:1411};
 ck(a.active&&a.proof?.profile==='vc-r46-parallel-fronts-six/1'&&a.proof?.production_profile===PROFILE&&a.terrain.hex&&a.terrain.count===6&&r.owner===0&&r.team===0&&r.done&&a.masks.get(id)===mask&&mask.length===expect.cells&&a.productionProofs?.has(id),'exact own paid complete current native authority');
 const p=a.productionProofs.get(id);ck(p.actual_native_authentic_paid_factory&&p.actual_native_factory_role===kind&&p.owner===r.owner,'actual native role source');
 const support=authorizedMask(a.terrain,mask),original=new Map(),actual=new Set();let tris=0;
 t.source.traverse(n=>{if(n.isMesh)original.set(n.name,n);});node.updateMatrixWorld(true);
 const point=new T.Vector3();node.traverse(n=>{if(!n.isMesh)return;const old=original.get(n.name),g=n.geometry;ck(old&&old.geometry===g&&old.material===n.material&&!actual.has(n.name),'same live source geometry/material');actual.add(n.name);const q=g.attributes.position,ix=g.index,N=ix?.count??q.count;for(let i=0;i<N;i+=3){const tri=[];for(let k=0;k<3;k++){point.fromBufferAttribute(q,ix?ix.getX(i+k):i+k).applyMatrix4(n.matrixWorld);tri.push([point.x,point.z]);}ck(triangleSupported(a.terrain,support,tri),'actual full live triangle support');tris++;}});
 ck(tris===expect.tri&&actual.size===original.size,'exact source geometry count');
 return {profile:PROFILE,actualNativeRole:kind,actualOwner:r.owner,actualTriangles:tris,actualCurrentNativeCells:mask.length,actualFullTriangleSupport:true,actualLiveSourceIdentity:true,actualSourceSha:t.actual_source_sha,actualNativeWorld:r.world.slice(),actualNativeYaw:r.yaw,sourceVisualEquivalenceNotClaimed:true,nativeMutation:false,public:false};
}
const STABLE_PINS={
 bytes:{file:'stable-current-site8.glb',bytes:1885264,sha256:'5beea3d1d54f057e4713591ed72b6c7ed3c903604ee7ea6bbe14e0291778ecc0'},
 auditBytes:{file:'ACTUAL-STABLE-INDEPENDENT-AUDIT.json',bytes:12184,sha256:'37487b9a902012fd32e2cd488f807a2f7897667c40aec03c78cad38dd923917a'},
 dedupAuditBytes:{file:'ACTUAL-STABLE-SEMANTIC-DEDUP.json',bytes:2922,sha256:'bff468eb957934387670b9afd2ed2f254a181519572f6723ba3eceecee744a61'},
 sourceMatrixAuditBytes:{file:'ACTUAL-STABLE-SOURCE-MATRIX.json',bytes:34781,sha256:'d61bb0e67edea6496731ca62ad3a64347a7d2ff34a96a2cd7a7c645beb0947bd'}
};
export async function loadSixStable({assetBase,pinned}){
 const base=new URL('mounted-current/',assetBase),args={};
 for(const [key,pin] of Object.entries(STABLE_PINS))args[key]=await pinned(base,pin);
 const src=await loadActualCurrentStable(args),source=src.scene,original=new Map(),geometries=new Set(),materials=new Set(),textures=new Set(),upgraded=new Map();
 source.traverse(n=>{if(!n.isMesh)return;const m=n.material;ck(!Array.isArray(m)&&m?.isMeshStandardMaterial,'exact source stable material');original.set(m.name,m);geometries.add(n.geometry);materials.add(m);for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])if(m[k])textures.add(m[k]);});
 function applyHD(value){
  if(value?.profile!=='vc-r67-original-architecture-pbr/1'||value.preset!=='balanced'||value.band!=='timber'||value.maps[0]?.image?.width!==2048||value.maps[1]?.image?.width!==1024||value.rows?.[0]?.derived!==false||value.rows[0].license!=='CC0 1.0')return false;
  const names=['Timber','Boards','Door_Wood','Boards2'];
  for(const name of names){const m=original.get(name);ck(m&&m.map&&m.normalMap&&(upgraded.get(name)===value||!upgraded.has(name)&&m.map.image.width===512&&m.normalMap.image.width===512),'exact known native stable wood semantic '+name);}
  for(const name of names)if(!upgraded.has(name)){const m=original.get(name);m.map=value.maps[0];m.normalMap=value.maps[1];m.needsUpdate=true;upgraded.set(name,value);}
  return true;
 }
 function readHD(node){
  const result=[];for(const [name,v] of upgraded){let tris=0;node.traverse(n=>{if(!n.isMesh||n.material!==original.get(name))return;ck(n.material.map===v.maps[0]&&n.material.normalMap===v.maps[1]&&n.geometry.attributes.uv,'actual live original timber UV/material identity');tris+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;});ck(tris>0,'actual bound timber triangles');result.push({sourceMaterial:name,band:'timber',sourceRows:v.rows.slice(0,2),actualLiveTextureIdentity:true,actualMapWidths:[2048,1024],actualTriangles:tris,originalDonorTextureWidth:512});}
  return result;
 }
 return {source,actual_source_sha:src.sha,actual_source_triangles:1411,applyHD,readHD,originalRoofWidth:128,dispose(){src.dispose();for(const m of materials)m.dispose();for(const g of geometries)g.dispose();for(const t of textures){t.dispose();t.image?.close?.();}}};
}
