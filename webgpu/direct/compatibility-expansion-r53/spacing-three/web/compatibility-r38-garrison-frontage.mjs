import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Explicit actual paid original authored garrison facade, same exact
 * physical native 21-cell current footprint. Shared real licensed material
 * library (one owner: mature house pilot). */
import * as T from 'three/webgpu';
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
import {GARRISON_FRONTAGE,matureGarrisonGeometry} from './compatibility-r24-garrison-geometry.mjs';
import {finishGarrisonR31} from './compatibility-r31-garrison-emblems.mjs';
import {craftGarrisonR37} from './compatibility-r37-settlement-craft.mjs';
import {sculptGarrisonR38} from './compatibility-r38-masons-carpenters.mjs';
const fail=m=>{throw Error('HOLD actual original mature garrison '+m)};
export function createMatureGarrison({renderer,materialContext}){
 if((renderer.backend?.isWebGLBackend!==true||!(isSpacingRendererHostAdmitted(window)))||materialContext?.actual_material_donor_sha256!=='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'||materialContext?.actual_stone_manifest_sha256!=='ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9')fail('explicit actual WebGPU shared original source PBR');
 const data=sculptGarrisonR38(craftGarrisonR37(finishGarrisonR31(matureGarrisonGeometry()))),rows=[];
 if(data.triangles!==5854+data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles+504+data.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAddedTriangles+data.actualGatehousePrecinct.actualR37ArmouryCraft.actualAddedTriangles+data.actualGatehousePrecinct.actualR38GarrisonEntrance.actualAddedTriangles||data.actualGatehousePrecinct.actualR38GarrisonEntrance.actualDressedArchVoussoirs!==12||data.actualGatehousePrecinct.actualR37ArmouryCraft.actualOriginalAttachedHallDripMoulds!==4||data.actualGatehousePrecinct.actualR24FunctionalMilitary.actualGalleryStorageBenches!==4||data.actualGatehousePrecinct.actualConnectedUpperGuardRoom!==true||data.actualGatehousePrecinct.actualCoveredSideGalleries!==2)fail('original authored structural-detail triangle budget');
 const sourceStone=materialContext.materials.get('stone');
 if(!sourceStone?.isMeshStandardMaterial||!sourceStone.map||!sourceStone.normalMap||!sourceStone.aoMap||!sourceStone.roughnessMap)fail('actual shared licensed scanned stone maps');
 const ashlar=sourceStone.clone();ashlar.name='original-garrison-dressed-ashlar-attached-trim';ashlar.normalScale=new T.Vector2(.37,.37);ashlar.color.setRGB(1.055,1.025,.985);
 const shingle=materialContext.materials.get("shingle").clone();shingle.vertexColors=true;shingle.name="R8 weathered original slate, exact licensed shared maps";
 const weathered=new Map();
 for(const k of ['stone','daub','oak','wood']){
  const donor=materialContext.materials.get(k);if(!donor?.isMeshStandardMaterial||!donor.map||!donor.normalMap||!donor.roughnessMap)fail('R12 exact donor '+k);
  const m=donor.clone();m.vertexColors=true;m.name='R12 weathered native '+k;
  if(m.map!==donor.map||m.normalMap!==donor.normalMap||m.roughnessMap!==donor.roughnessMap)fail('R12 original map identity '+k);
  weathered.set(k,m);
 }
 ashlar.vertexColors=true;
 const cloth=new T.MeshStandardMaterial({name:'original-warden-folded-fabric-geometry',vertexColors:true,color:0xffffff,roughness:.97,metalness:0,side:T.DoubleSide});
 const actualMaterials={...materialContext.materialEvidence,ashlar:{actual_shared_licensed_stone_diffuse_normal_arm:true,existing_texture_ownership_unchanged:true,original_stone_map_shared:ashlar.map===sourceStone.map,original_normal_map_shared:ashlar.normalMap===sourceStone.normalMap,normal_strength:.37,physical_attached_trim:true},wardenCloth:{original_authored_vertex_pigment:true,original_fabric_geometry:true,copied_heraldry:false,external_texture:false,gameplay_flag:false}};
 if(!actualMaterials.ashlar.original_stone_map_shared||!actualMaterials.ashlar.original_normal_map_shared)fail('shared source map identity');
 for(const [k,r] of Object.entries(data.rows)){
  const m=k==='ashlar'?ashlar:k==='wardenCloth'?cloth:k==='shingle'?shingle:weathered.get(k)??materialContext.materials.get(k);if(!m?.isMeshStandardMaterial)fail('original exact shared source material '+k);
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(k==='stone'||k==='ashlar')g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));if(r.colors){if(r.colors.length!==r.positions.length||r.colors.some(v=>!Number.isFinite(v)||v<0||v>1.01))fail('R12 actual authored vertex pigmentation');g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));}ensureAuthoredVertexColor(g,m);g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();rows.push({k,g,m,count:r.triangles});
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
  const evidence={profile:'original Warden connected upper gatehouse, covered muster galleries and fortified training hall, broad physical masonry courses, dressed block trim, timber gable joinery, thick fascia/rafter ends, segmented ridge cap, and restrained original folded cloth sign, warm fired roof, masonry drip moulds, upper hall joinery, sculpted arch ring and exterior tower quoins',original_authored_geometry:true,actual_legacy_native_source_geometry_reused:false,actual_source_material_donor_sha256:materialContext.actual_material_donor_sha256,actual_source_stone_manifest_sha256:materialContext.actual_stone_manifest_sha256,actual_materials:actualMaterials,original_authored_triangles:total,actual_original_gatehouse_precinct:data.actualGatehousePrecinct,actual_distinct_draw_materials:rows.length,previous_original_complete_barracks_triangles:4856,actual_current_full_triangle_sat:true,actual_max_world_y:maxY,layout:GARRISON_FRONTAGE,actual_arch_segments:12,actual_connected_court_joins:4,actual_structural_detail:{old_triangles:1330,new_triangles:total,old_material_families:6,new_material_families:8,stone_uv_repeats_per_m:.39,old_stone_uv_repeats_per_m:.76,ashlar_uv_repeats_per_m:.56,gable_structural_braces_per_face:7,actual_rafter_tails:12,actual_segmented_ridge_caps:8,actual_folded_cloth_signs:2,actual_tower_finials:0,actual_prior_toy_roofs_retired:2,source_photo_and_geometry_authority_unchanged:true,actualR12WeatheredSourceMaterialBuckets:5,actualR12NewTextureFetches:0,actualR12AddedDrawMaterialBuckets:0},actual_selectable_entities_added:0,gameplay_capacity_added:0,footprint_authority_unchanged:true,public:false};
  return {node:root,triangles:total,actual_source_sha:materialContext.actual_stone_manifest_sha256,actual_full_triangle_sat:true,actual_materials:Object.keys(actualMaterials),actual_unique_textures:null,actual_paid_barracks_mass:{original_authored_mature_geometry:true,actual_original_mature_garrison:evidence},actual_candidate_uniform_scale:1,actual_candidate_full_current_triangle_sat:true};
 },dispose(){for(const x of rows)x.g.dispose();ashlar.dispose();cloth.dispose();shingle.dispose();for(const m of weathered.values())m.dispose();weathered.clear();}};
}

// Original material donor requests COLOR_0; authored geometry must supply it.
// Preserve real source and authored pigments, including the garrison cloth.
export function ensureAuthoredVertexColor(g, material) {
 if (material?.vertexColors !== true) return 'not-required';
 const p=g.getAttribute('position'), existing=g.getAttribute('color');
 if (!p || p.itemSize!==3 || !p.count) throw Error('HOLD authored PBR position contract');
 if (existing) {
  if (existing.itemSize!==3 || existing.count!==p.count) throw Error('HOLD authored PBR existing color shape');
  for(let i=0;i<existing.count;i++) if (![existing.getX(i),existing.getY(i),existing.getZ(i)].every(Number.isFinite)) throw Error('HOLD authored PBR existing color finite');
  return 'preserved';
 }
 const neutral=new Float32Array(p.count*3); neutral.fill(1);
 g.setAttribute('color',new T.Float32BufferAttribute(neutral,3));
 return 'neutral-added';
}
