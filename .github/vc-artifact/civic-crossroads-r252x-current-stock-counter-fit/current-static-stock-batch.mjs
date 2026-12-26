/** Private genuine Riverwood currently admitted static stock draw batching.
 * No new entities, geometry, material, scale, transforms or authority. */
import * as T from 'three/webgpu';
const C=(v,m)=>{if(!v)throw Error('HOLD exact current static stock batch '+m)};
const P={'stock:0':{sha:'93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767',tri:584},'stock:2':{sha:'d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db',tri:2040}};
const visible=n=>{for(let x=n;x;x=x.parent)if(!x.visible)return false;return true};
const tri=g=>{const n=(g.index?.count??g.attributes.position.count)/3;C(Number.isInteger(n)&&n>0,'triangles');return n};
export function createCurrentStaticStockBatch(parent){
 C(parent?.isGroup,'live entity group');const layer=new T.Group();layer.name='actual-current-static-stock-batches';parent.add(layer);let prior=null,hidden=[],meshes=[];
 function begin(){for(const n of hidden)n.visible=true;layer.visible=false;}
 function reset(){begin();for(const n of meshes){n.removeFromParent();n.dispose()}meshes=[];hidden=[];prior=null}
 function sync(s,rows){
  C(s?.active&&s.lineage===4&&s.seat===0&&(s.riverwood_live?.actual_product_scope===true||s.riverwood_frozen?.schema)&&Array.isArray(rows),'exact current Riverwood role');
  C(rows.length<=32&&new Set(rows.map(r=>r.id)).size===rows.length,'bounded current stock IDs');parent.updateMatrixWorld(true);layer.updateMatrixWorld(true);const inv=layer.matrixWorld.clone().invert(),groups=[],ids=[],inventory=[];
  for(const {id,row,native}of rows){
   const pin=P[row.key];C(pin&&id==='stock:'+native.id&&native.left>0&&row.template.sha256===pin.sha&&row.template.triangles===pin.tri&&!row.mixer&&row.node.parent===parent&&visible(row.node),'actual already-qualified current positive finite stock source');
   let sum=0,parts=0;row.node.updateWorldMatrix(true,true);row.node.traverse(n=>{if(!n.isMesh||!visible(n))return;parts++;sum+=tri(n.geometry);C(!n.isInstancedMesh&&!n.isSkinnedMesh&&!n.morphTargetInfluences?.length&&n.geometry?.isBufferGeometry,'exact static source only');const material=Array.isArray(n.material)?n.material:[n.material];C(material.every(m=>m&&!m.transparent),'exact opaque materials, alphaTest preserved');
    let g=groups.find(q=>q.geo===n.geometry&&q.mat.length===material.length&&q.mat.every((x,i)=>x===material[i])&&q.layers===n.layers.mask&&q.order===n.renderOrder&&q.cast===n.castShadow&&q.receive===n.receiveShadow&&q.cull===n.frustumCulled);
    if(!g){g={geo:n.geometry,mat:material,actualMaterial:n.material,layers:n.layers.mask,order:n.renderOrder,cast:n.castShadow,receive:n.receiveShadow,cull:n.frustumCulled,rows:[]};groups.push(g)}
    const world=n.matrixWorld.clone(),local=inv.clone().multiply(world);C(local.determinant()>0,'positive same original transform');g.rows.push({id,n,world,local});
   });C(sum===pin.tri&&parts>0,'complete exact original source triangle inventory');ids.push(id);inventory.push({id,kind:row.key,actual_source_sha256:pin.sha,source_triangles:sum,source_meshes:parts,left:native.left});
  }
  const batch=groups.filter(g=>g.rows.length>1&&new Set(g.rows.map(x=>x.id)).size>1),sig=batch.map(g=>[g.geo.uuid,g.mat.map(x=>x.uuid),g.rows.map(x=>[x.id,x.n.uuid,x.local.toArray()])]);const fp=JSON.stringify(sig);
  const unchanged=prior?.fingerprint===fp&&meshes.length===batch.length;
  const result=unchanged?prior.evidence:null;
  if(!unchanged){reset();let removed=0,sourceTriangles=0,maxWorldDelta=0;const audits=[];
   try{for(const g of batch){const n=new T.InstancedMesh(g.geo,g.actualMaterial,g.rows.length);n.name='actual-current-stock-static-batch';n.userData.actualStockOriginalWorldMatrices=g.rows.map(x=>x.world.toArray());n.castShadow=g.cast;n.receiveShadow=g.receive;n.layers.mask=g.layers;n.renderOrder=g.order;n.frustumCulled=g.cull;
    for(let i=0;i<g.rows.length;i++)n.setMatrixAt(i,g.rows[i].local);n.instanceMatrix.needsUpdate=true;n.computeBoundingBox();n.computeBoundingSphere();layer.add(n);meshes.push(n);layer.updateWorldMatrix(true,true);
    const mat=new T.Matrix4(),world=new T.Matrix4();for(let i=0;i<g.rows.length;i++){n.getMatrixAt(i,mat);world.multiplyMatrices(n.matrixWorld,mat);const delta=Math.max(...world.elements.map((v,k)=>Math.abs(v-g.rows[i].world.elements[k])));maxWorldDelta=Math.max(maxWorldDelta,delta);C(delta<=2e-6,'same exact source world matrix tolerance');hidden.push(g.rows[i].n);}
    C(n.geometry===g.geo&&n.material===g.actualMaterial&&n.castShadow===g.cast&&n.receiveShadow===g.receive,'original geometry and material and shadow flags identity');removed+=g.rows.length;sourceTriangles+=g.rows.length*tri(g.geo);audits.push({ids:g.rows.map(x=>x.id),instances:g.rows.length,source_triangles_per_instance:tri(g.geo),geometry_identity:true,material_identity:true,cast_receive_shadow_preserved:true});
   }
   prior={fingerprint:fp,evidence:{actual_same_original_geometry_material:true,actual_max_world_matrix_delta:maxWorldDelta,actual_batched_source_triangles:sourceTriangles,actual_original_draw_units_replaced:removed,actual_batched_draw_units:meshes.length,actual_source_meshes_removed:removed,actual_source_entities_added:0,groups:audits}};
   }catch(e){reset();throw e;}
  }
  for(const n of hidden){C(n.parent&&n.isMesh,'actual current original role still attached');n.visible=false;}layer.visible=true;
  return {...(result??prior?.evidence??{}),status:'PRIVATE_CURRENT_EXACT_STOCK_BATCH',source_identity_rows:inventory,actual_current_stock_ids:ids,actual_current_snapshot_sequence:s.sequence,actual_current_only_after_existing_full_geometry_gate:true,actual_no_model_change:true,actual_reused_batch:unchanged,public:false};
 }
 return {begin,sync,clear:reset,dispose(){reset();layer.removeFromParent();}};
}
