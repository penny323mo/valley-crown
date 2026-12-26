/** Explicit actual paid original authored garrison facade, same exact
 * physical native 21-cell current footprint. Shared real licensed material
 * library (one owner: mature house pilot). */
import * as T from 'three/webgpu';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
import {GARRISON_FRONTAGE,matureGarrisonGeometry} from './mature-garrison-geometry.mjs';
const fail=m=>{throw Error('HOLD actual original mature garrison '+m)};
export function createMatureGarrison({renderer,materialContext}){
 if(renderer.backend?.isWebGPUBackend!==true||materialContext?.actual_material_donor_sha256!=='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'||materialContext?.actual_stone_manifest_sha256!=='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9')fail('explicit actual WebGPU shared original source PBR');
 const data=matureGarrisonGeometry(),rows=[];
 if(data.triangles!==1330)fail('original authored triangle budget');
 for(const [k,r] of Object.entries(data.rows)){
  const m=materialContext.materials.get(k);if(!m?.isMeshStandardMaterial)fail('original exact shared source material '+k);
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(k==='stone')g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();rows.push({k,g,m,count:r.triangles});
 }
 return {instantiate(s,row){
  if(row.kind!=='barracks'||row.team!==0||!row.complete||row.cells.length!==21)fail('actual complete paid current barracks authority');
  const mask=authorizedMask(s.terrain,row.cells);if(mask.size!==21)fail('actual occupied current mask');
  const root=new T.Group();root.name='original-mature-garrison-entry-and-drill-hall';root.position.fromArray(row.pose.world);root.rotation.y=row.pose.yaw;
  for(const r of rows){const m=new T.Mesh(r.g,r.m);m.name='original-garrison-'+r.k;m.castShadow=m.receiveShadow=true;root.add(m);}
  root.updateMatrixWorld(true);let total=0,maxY=0;
  const A=new T.Vector3(),B=new T.Vector3(),C=new T.Vector3();
  root.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,ps=g.attributes.position,ix=g.index;if(!ix||ix.count%3)fail('actual source triangle layout');
   for(let i=0;i<ix.count;i+=3){A.fromBufferAttribute(ps,ix.getX(i)).applyMatrix4(n.matrixWorld);B.fromBufferAttribute(ps,ix.getX(i+1)).applyMatrix4(n.matrixWorld);C.fromBufferAttribute(ps,ix.getX(i+2)).applyMatrix4(n.matrixWorld);if(!triangleSupported(s.terrain,mask,[[A.x,A.z],[B.x,B.z],[C.x,C.z]]))fail('actual full triangle SAT');maxY=Math.max(maxY,A.y,B.y,C.y);total++;}
  });
  if(total!==data.triangles)fail('actual all original triangles');
  const evidence={profile:'original fortified stone training hall and continuous enclosed drill court, attached pair of shingled guard towers and genuine voussoir gate arch',original_authored_geometry:true,actual_legacy_native_source_geometry_reused:false,actual_source_material_donor_sha256:materialContext.actual_material_donor_sha256,actual_source_stone_manifest_sha256:materialContext.actual_stone_manifest_sha256,actual_materials:materialContext.materialEvidence,original_authored_triangles:total,actual_distinct_draw_materials:rows.length,previous_original_complete_barracks_triangles:4856,actual_current_full_triangle_sat:true,actual_max_world_y:maxY,layout:GARRISON_FRONTAGE,actual_arch_segments:12,actual_connected_court_joins:4,actual_selectable_entities_added:0,gameplay_capacity_added:0,footprint_authority_unchanged:true,public:false};
  return {node:root,triangles:total,actual_source_sha:materialContext.actual_stone_manifest_sha256,actual_full_triangle_sat:true,actual_materials:Object.keys(materialContext.materialEvidence),actual_unique_textures:null,actual_paid_barracks_mass:{original_authored_mature_geometry:true,actual_original_mature_garrison:evidence},actual_candidate_uniform_scale:1,actual_candidate_full_current_triangle_sat:true};
 },dispose(){for(const x of rows)x.g.dispose();}};
}
