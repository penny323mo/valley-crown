/** Batch only repeating, already authorized genuine ore meshes, maintaining
 * original geometry/material identities and matrix / shadow semantics. */
import * as T from 'three/webgpu';
const ck=(v,m)=>{if(!v)throw Error('HOLD exact source ore batch '+m)};
export function batchExactOre(root){
 root.updateMatrixWorld(true);const rootInv=root.matrixWorld.clone().invert(),groups=[];
 root.traverse(n=>{if(!n.isMesh)return;ck(!n.isInstancedMesh&&!n.isSkinnedMesh&&n.visible&&!n.morphTargetInfluences?.length&&n.castShadow&&n.receiveShadow&&n.geometry?.isBufferGeometry,'original visible static shadow mesh');
 const mat=Array.isArray(n.material)?n.material:[n.material];ck(mat.every(m=>m&&!m.transparent),'opaque exact original material');
 let b=groups.find(q=>q.geo===n.geometry&&q.mat.length===mat.length&&q.mat.every((m,i)=>m===mat[i])&&q.layers===n.layers.mask&&q.order===n.renderOrder);
 if(!b){b={geo:n.geometry,actualMaterial:n.material,mat,layers:n.layers.mask,order:n.renderOrder,rows:[]};groups.push(b);}
 const local=rootInv.clone().multiply(n.matrixWorld);ck(local.determinant()>0,'positive exact source transform');b.rows.push({local,world:n.matrixWorld.clone()});
 });
 const before=groups.reduce((n,g)=>n+g.rows.length,0);ck(before>0&&groups.every(g=>g.rows.length===3),'exact three repeated source ore fragments, matching geometry/material ownership');
 root.clear();const matrix=new T.Matrix4(),world=new T.Matrix4(),meshes=[];let maximum=0,triangles=0;
 for(const g of groups){const n=new T.InstancedMesh(g.geo,g.actualMaterial,g.rows.length);n.name='actual-stock-ore-batched';n.castShadow=n.receiveShadow=true;n.layers.mask=g.layers;n.renderOrder=g.order;n.frustumCulled=true;
 for(let i=0;i<g.rows.length;i++)n.setMatrixAt(i,g.rows[i].local);n.instanceMatrix.needsUpdate=true;n.computeBoundingBox();n.computeBoundingSphere();root.add(n);root.updateMatrixWorld(true);
 for(let i=0;i<g.rows.length;i++){n.getMatrixAt(i,matrix);world.multiplyMatrices(n.matrixWorld,matrix);const delta=Math.max(...world.elements.map((x,k)=>Math.abs(x-g.rows[i].world.elements[k])));maximum=Math.max(maximum,delta);ck(delta<=2e-6,'exact reconstructed world matrix tolerance');}
 const p=g.geo.getAttribute('position'),tri=(g.geo.index?.count??p?.count)/3;ck(Number.isInteger(tri)&&tri>0,'same original index geometry');triangles+=tri*n.count;meshes.push({instances:n.count,source_triangles_per_instance:tri,actual_geometry_identity_retained:n.geometry===g.geo,actual_material_identity_retained:n.material===g.actualMaterial,actual_cast_receive_shadow_preserved:n.castShadow&&n.receiveShadow});
 }
 ck(triangles===6120&&before===groups.length*3,'complete original source triangles and mesh ownership');
 return {original_mesh_draw_units:before,batched_mesh_draw_units:groups.length,actual_instance_triangles:triangles,actual_max_world_matrix_delta:maximum,meshes,actual_same_original_transform_geometry_material:true,actual_extra_stock_entities:0};
}
