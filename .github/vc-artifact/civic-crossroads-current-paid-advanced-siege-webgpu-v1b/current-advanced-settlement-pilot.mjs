/** Exact real paid farm + smithy workshop current source. No crop proxy,
 * hidden stock, model mutation, or additional selectable building. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
const SRC={
 workshop:['siege-workshop.glb',460472,'ce1c27ae3ea7a893dd04b121a56a7589e614fe7bcf6a16d7f11d18ad0ccf08d3',2053],
 wheat:['realm-drilled-wheat.glb',97748,'b2da39f0ccbd584bdb4f13a14d5b79f971808d14235efb521ada157fee65d96b',252],
 soil:['realm-furrows-diffuse.jpg',80141,'86d3f3fe1d2475966890d7a2c827ed627430f081ca08f2d2b84bcdf3d82d06be'],
 normal:['realm-furrows-normal.jpg',192978,'7f2df6139063e8f718547763ca73978e7e6c2799562340e1f4f31706d9a49255']};
const ck=(v,m)=>{if(!v)throw Error('HOLD actual advanced settlement '+m)},hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function exact(base,key){const q=SRC[key],u=new URL(q[0],base);ck(u.origin===location.origin,'exact local source');const r=await fetch(u,{cache:'no-store'});ck(r.ok,'source HTTP');const b=await r.arrayBuffer();ck(b.byteLength===q[1]&&await hash(b)===q[2],'exact source bytes');return b;}
function triangles(root,test=()=>true){
 let num=0;root.updateMatrixWorld(true);const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
 root.traverse(n=>{if(!n.isMesh)return;ck(!n.isInstancedMesh&&!n.isSkinnedMesh,'static actual source geometry');const g=n.geometry,p=g.getAttribute('position'),idx=g.index,count=idx?.count??p.count;ck(count%3===0,'actual triangle layout');for(let i=0;i<count;i+=3){const ids=[0,1,2].map(j=>idx?idx.getX(i+j):i+j);a.fromBufferAttribute(p,ids[0]).applyMatrix4(n.matrixWorld);b.fromBufferAttribute(p,ids[1]).applyMatrix4(n.matrixWorld);c.fromBufferAttribute(p,ids[2]).applyMatrix4(n.matrixWorld);ck(test(a,b,c,n)!==false,'actual authorized full source triangle');num++;}});return num;
}
export async function createActualAdvancedSettlement({renderer,assetBase,entityGroup}){
 ck(renderer.backend?.isWebGPUBackend===true&&renderer.backend.device?.queue?.onSubmittedWorkDone,'explicit actual WebGPU only');const base=new URL(assetBase,location.href),loader=new GLTFLoader();
 const workshop=(await loader.parseAsync(await exact(base,'workshop'),'./')).scene,wheat=(await loader.parseAsync(await exact(base,'wheat'),'./')).scene;
 ck(triangles(workshop)===2053&&triangles(wheat)===252,'actual licensed original source triangles');
 const maps=[];for(const k of ['soil','normal']){const b=await exact(base,k),im=await createImageBitmap(new Blob([b],{type:'image/jpeg'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),t=new T.Texture(im);t.colorSpace=k==='soil'?T.SRGBColorSpace:T.NoColorSpace;t.flipY=false;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;maps.push({t,im});}
 const soil=new T.MeshStandardMaterial({map:maps[0].t,normalMap:maps[1].t,normalScale:new T.Vector2(.28,.28),roughness:.96,metalness:0,color:new T.Color().setRGB(1.06,1.01,.92)});
 const wx=[];wheat.traverse(n=>{if(n.isMesh)wx.push(n)});ck(wx.length===1&&!Array.isArray(wx[0].material)&&wx[0].material.alphaTest===.5&&wx[0].material.map&&wx[0].material.normalMap,'original licensed alpha masked wheat material');
 const crop=wx[0].material.clone();crop.alphaTest=.5;crop.transparent=false;crop.color.setRGB(.86,.92,.78);crop.roughness=.91;crop.normalScale.set(.34,.34);wx[0].material=crop;wx[0].castShadow=false;wx[0].receiveShadow=true;
 const floorGeo=new T.PlaneGeometry(3.90,2.90);floorGeo.rotateX(-Math.PI/2);const marginGeo=new T.PlaneGeometry(4.24,4.24);marginGeo.rotateX(-Math.PI/2);
 // Actual photographed original cultivated furrows projected only within
 // square paid mask. Native headland procedural shader not claimed equal;
 // this explicit source-preserving scanned-soil margin is candidate.
 const margin=soil.clone();margin.color.setRGB(.79,.74,.64);margin.normalScale.set(.12,.12);
 const live=new Map();function clear(id){const n=live.get(id);if(n){n.node.removeFromParent();live.delete(id);}}let session=null;
 return{sync(s){if(!s.active||s.lineage!==3||s.terrain.hex||s.terrain.width!==257){for(const id of live.keys())clear(id);return{status:'HOLD_ADVANCED_SETTLEMENT_SCOPE',rendered:[],held:[]};}if(session!==s.session){for(const id of live.keys())clear(id);session=s.session;}
 const valid=new Set(),rendered=[],held=[];for(const row of s.sites){if(!['farm','siege_workshop'].includes(row.kind)||!row.done)continue;try{const id='site:'+row.id,mask=authorizedMask(s.terrain,row.footprint);ck(mask.size===(row.kind==='farm'?25:21)&&row.world?.length===3&&mask.has(row.cell.join(','))&&row.yaw===0,'actual complete physical current footprint and native original orientation');
 const fp=JSON.stringify([row.kind,row.world,row.footprint,row.yaw]);let r=live.get(id);if(r&&r.fp!==fp){clear(id);r=null;}if(!r){const node=new T.Group();node.name='actual-advanced-paid:'+id;node.position.fromArray(row.world);node.rotation.y=row.yaw;
 if(row.kind==='siege_workshop'){const n=workshop.clone(true);n.scale.setScalar(.36);n.traverse(x=>{if(x.isMesh){x.castShadow=x.receiveShadow=true;}});node.add(n);}
 else{const m=new T.Mesh(marginGeo,margin);m.position.y=.021;m.castShadow=false;m.receiveShadow=true;const f=new T.Mesh(floorGeo,soil);f.position.y=.045;f.castShadow=false;f.receiveShadow=true;node.add(m,f,wheat.clone(true));}
 const tri=triangles(node,(a,b,c)=>triangleSupported(s.terrain,mask,[[a.x,a.z],[b.x,b.z],[c.x,c.z]]));ck(tri===(row.kind==='farm'?256:2053),'all actual source geometry and exact paid footprint');r={fp,node,tri};live.set(id,r);}
 valid.add(id);if(!r.node.parent)entityGroup.add(r.node);rendered.push({id,kind:row.kind,triangles:r.tri,actual_current_mask_cells:mask.size,actual_full_triangle_sat:true,source_sha256:row.kind==='farm'?SRC.wheat[2]:SRC.workshop[2],actual_native_paid_world:row.world,actual_native_yaw:row.yaw,crop_stock_proxy:false,actual_selectable_entities_added:0,actual_native_shader_equivalence:false});
 }catch(e){clear('site:'+row.id);held.push({id:row.id,kind:row.kind,reason:String(e)});}}for(const id of live.keys())if(!valid.has(id))clear(id);return{status:held.length?'HOLD_ADVANCED_SETTLEMENT':'PRIVATE_ACTUAL_ADVANCED_SETTLEMENT',rendered,held,public:false};},dispose(){for(const id of live.keys())clear(id);for(const x of maps){x.t.dispose();x.im.close();}crop.dispose();soil.dispose();margin.dispose();floorGeo.dispose();marginGeo.dispose();}};
}
