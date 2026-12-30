import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
import * as T from 'three/webgpu';
import {CONTACT,clipGround,rasterGroundContact} from './ground-contact-raster.mjs';
const visibleNode=n=>{for(let v=n;v;v=v.parent)if(!v.visible)return false;return true;},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sourceCurrent=(t,c)=>{const r=t.radius,i=(c[1]+r)*t.width+c[0]+r;return Math.max(Math.abs(c[0]),Math.abs(c[1]))<r&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
export function createArchitectureContactTexture({renderer}){
 if(renderer.backend?.isWebGLBackend!==true||!(isSpacingRendererHostAdmitted(window)))throw Error('HOLD explicitly actual WebGPU architecture contact');
 const side=CONTACT.atlasSide,tex=new T.DataTexture(new Uint8Array(side*side),side,side,T.RedFormat,T.UnsignedByteType);tex.wrapS=tex.wrapT=T.ClampToEdgeWrapping;tex.colorSpace=T.NoColorSpace;tex.flipY=false;tex.generateMipmaps=false;tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true;
 const cache=new WeakMap();let prior=null;
 function clear(){if(prior){tex.image.data.fill(0);tex.needsUpdate=true;}prior=null;}
 function extract(node){const cached=cache.get(node);if(cached)return cached;let tested=0;const polygons=[],vec=[new T.Vector3(),new T.Vector3(),new T.Vector3()];node.updateMatrixWorld(true);
  node.traverse(n=>{if(!n.isMesh||!visibleNode(n))return;if(n.isSkinnedMesh||n.isInstancedMesh||!n.geometry?.attributes?.position)throw Error('HOLD actual static architecture source');const p=n.geometry.attributes.position,ix=n.geometry.index,N=ix?.count??p.count;if(N%3)throw Error('HOLD actual triangle source');for(let i=0;i<N;i+=3){const tri=vec.map((v,j)=>v.fromBufferAttribute(p,ix?ix.getX(i+j):i+j).applyMatrix4(n.matrixWorld).toArray());tested++;if(tri.every(p=>p[1]>CONTACT.height))continue;const poly=clipGround(tri);if(poly.length)polygons.push(poly);}});const q={polygons,tested};cache.set(node,q);return q;
 }
 return{texture:tex,clear,update(s,validated,groups,rendered){
  if(!validated||!s.active||s.terrain.hex){clear();return {status:'HOLD_CONTACT_AUTHORITY'};}
  const rows=new Map((s.settlement_authority?.rows??[]).filter(r=>r.complete&&r.team===0).map(r=>[r.key,r])),rmap=new Map(rendered.filter(r=>r.actual_full_triangle_sat===true).map(r=>[r.id,r]));
  const inputs=[];for(const node of groups.children){const id=node.userData?.actualArchitectureContactKey;if(!id||!visibleNode(node))continue;
   const row=rows.get(id),r=rmap.get(id);if(!row||!r||!row.cells?.every(c=>sourceCurrent(s.terrain,c))||!same(row.pose.world,r.world)||row.pose.yaw!==r.yaw||Math.max(...node.position.toArray().map((q,i)=>Math.abs(q-row.pose.world[i])))>1e-5)throw Error('HOLD exact paid/current artwork contact identity');
   inputs.push({id,node,source:extract(node),rendered:r});}
  if(inputs.length>24)throw Error('HOLD bounded actual contact source count');
  const sourceKey=inputs.map(x=>x.node.uuid).join('|'),art=s.terrain_art_current,authority=art?.authority_b64;
  if(prior?.session===s.session&&prior.sourceKey===sourceKey&&prior.authority===authority&&same(prior.origin,art.origin)&&same(prior.size,art.size))return {...prior.evidence,actual_texture_reused:true};
  const q=rasterGroundContact({origin:art.origin,size:art.size,cell_m:s.terrain.cell_m,authority:validated.a,polygons:inputs.flatMap(x=>x.source.polygons)});
  tex.image.data.set(q.pixels);tex.needsUpdate=true;const evidence={status:'PRIVATE_ACTUAL_ARCHITECTURE_CONTACT',actual_scene_roots:inputs.map(x=>({id:x.id,complete_geometry_triangles:x.source.tested,source_ground_polygons:x.source.polygons.length})),actual_current_samples:q.changed,noncurrent_changed:q.noncurrent,actual_raster_visits:q.visits,actual_texture_reused:false,physical_near_ground_height:CONTACT.height,physical_contact_radius:CONTACT.radius,actual_model_or_camera_mutation:false,public:false};prior={session:s.session,sourceKey,authority,origin:art.origin.slice(),size:art.size.slice(),evidence};return evidence;
 },dispose(){clear();tex.dispose();}};
}
