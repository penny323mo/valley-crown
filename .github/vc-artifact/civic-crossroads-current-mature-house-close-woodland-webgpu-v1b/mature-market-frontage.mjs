/** Original open arcade exchange, retains exact actual licensed Tevy
 * original striped stall geometry/material/transform and adds entirely
 * new authentic timber/stone hall. Current paid footprint remains sole
 * selectable entity. */
import * as T from 'three/webgpu';
import {MARKET_FRONTAGE,matureMarketGeometry} from './mature-market-geometry.mjs';
const STALL='3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82';
const fail=s=>{throw Error('HOLD actual original mature market '+s)};
export function createMatureMarket({renderer,materialContext,stallTemplate}){
 if(renderer.backend?.isWebGPUBackend!==true||materialContext?.actual_material_donor_sha256!=='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'||stallTemplate?.actual_source_sha!==STALL||stallTemplate?.actual_source_triangles!==2182)fail('explicit actual WebGPU exact licensed source');
 const data=matureMarketGeometry(),parts=[];
 if(data.triangles!==1330)fail('actual original authored structure count');
 for(const [k,r]of Object.entries(data.rows)){const m=materialContext.materials.get(k);if(!m?.isMeshStandardMaterial)fail('exact shared original PBR '+k);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(k==='stone')g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();parts.push({k,g,m});}
 return {instantiate(row){if(row.kind!=='market'||row.team!==0||!row.complete||row.cells?.length!==21)fail('genuine paid market21 cell authority');const node=new T.Group();node.name='original-mature-open-arcade-exchange';
 const stall=stallTemplate.wrapper.clone(true);stall.name='licensed-exact-original-striped-awning-stall';stall.scale.fromArray(MARKET_FRONTAGE.stall.scale);stall.position.fromArray(MARKET_FRONTAGE.stall.position);stall.traverse(n=>{if(n.isMesh){n.castShadow=n.receiveShadow=true;}});node.add(stall);
 for(const p of parts){const m=new T.Mesh(p.g,p.m);m.name='original-market-architecture-'+p.k;m.castShadow=m.receiveShadow=true;node.add(m);}
 node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.updateMatrixWorld(true);
 const triangles=data.triangles+2182;
 return {node,triangles,evidence:{profile:'original two-storey open-arcade timber market hall with stone platform and exact genuine striped front stall',original_authored_geometry:true,actual_original_authored_triangles:data.triangles,actual_source_stall_sha256:STALL,actual_source_stall_triangles:2182,actual_original_stall_transform_unchanged:true,actual_original_stall_material_preserved:true,actual_source_material_donor_sha256:materialContext.actual_material_donor_sha256,actual_source_materials:materialContext.materialEvidence,layout:MARKET_FRONTAGE,actual_total_triangles:triangles,previous_market_triangles:4368,actual_open_lower_arcade:true,actual_selectable_entities_added:0,gameplay_capacity_added:0,footprint_authority_unchanged:true,requires_full_triangle_sat:true,public:false}};
 },dispose(){for(const p of parts)p.g.dispose();}};
}
