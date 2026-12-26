/** Optional static authored court batch. Only identical actual decoded
 * material object and compatible geometry attribute/flags. No mesh deleted
 * until every merged member vertex/material/range is independently checked.
 * Each authoritative keep remains its own root, selection/pose/SAT unchanged. */
import * as T from 'three/webgpu';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const ck=(p,m)=>{if(!p)throw Error('HOLD_EXACT_COURT_BATCH '+m)};
const near=(a,b,e)=>Math.abs(a-b)<=e;
function ownVisible(n,root){for(let q=n;q&&q!==root;q=q.parent)if(!q.visible)return false;return true;}
function count(g){const n=g.index?.count??g.attributes.position?.count;ck(Number.isInteger(n)&&n%3===0,'exact triangle count');return n/3;}
function signature(n){const g=n.geometry,m=n.material;if(!g?.isBufferGeometry||!m?.isMeshStandardMaterial||Array.isArray(m)||m.transparent||n.isSkinnedMesh||n.isInstancedMesh||n.morphTargetInfluences?.length||Object.keys(g.morphAttributes??{}).length||g.groups.length>0||g.drawRange.start!==0||Number.isFinite(g.drawRange.count)&&g.drawRange.count!==(g.index?.count??g.attributes.position?.count))return null;
 const attrs=Object.entries(g.attributes).sort(([a],[b])=>a.localeCompare(b));if(!attrs.length||!g.attributes.position||!g.attributes.normal||attrs.some(([k,v])=>!v.isBufferAttribute||v.isInterleavedBufferAttribute||!['position','normal','uv','uv1','uv2','tangent','color'].includes(k)))return null;
 if(attrs.some(([k,v])=>['position','normal','tangent'].includes(k)&&v.array.constructor!==Float32Array))return null;
 return JSON.stringify([m.uuid,n.castShadow,n.receiveShadow,n.renderOrder,n.frustumCulled,n.layers.mask,!!g.index,attrs.map(([k,v])=>[k,v.itemSize,v.normalized,v.array.constructor.name])]);
}
export function batchExactCourtRoot(root){
 root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),groups=new Map(),all=[];let beforeTriangles=0,beforeMeshes=0;
 root.traverse(n=>{if(!n.isMesh||!ownVisible(n,root))return;beforeMeshes++;beforeTriangles+=count(n.geometry);const k=signature(n);if(!k)return;const mat=new T.Matrix4().multiplyMatrices(inv,n.matrixWorld);ck(mat.determinant()>0,'positive transform');const a=groups.get(k)??[];a.push({n,mat});groups.set(k,a);});
 const changes=[];let removed=0,added=0,sourceVertices=0,maxPositionError=0,maxNormalError=0,sourceTriangles=0;const tmp=new T.Vector3(),actual=new T.Vector3(),world=new T.Vector3(),expected=new T.Vector3();
 try{for(const entries of groups.values()){
  if(entries.length<2)continue;
  const clones=[];for(const e of entries){const g=e.n.geometry.clone();g.applyMatrix4(e.mat);clones.push(g);}
  const merged=mergeGeometries(clones,false);ck(merged?.isBufferGeometry,'exact compatible merge');let off=0,ioff=0,tris=0;
  for(let i=0;i<entries.length;i++){
   const {n,mat}=entries[i],g=n.geometry,c=clones[i];ck(n.material===entries[0].n.material,'actual identical decoded material object');
   for(const [k,attr] of Object.entries(c.attributes)){const b=merged.attributes[k];ck(b&&b.itemSize===attr.itemSize&&b.normalized===attr.normalized&&b.array.constructor===attr.array.constructor,'exact attribute identity');for(let j=0;j<attr.array.length;j++)ck(b.array[off*attr.itemSize+j]===attr.array[j],'exact transformed attribute value '+k);}
   const pos=g.attributes.position,normal=g.attributes.normal,bpos=merged.attributes.position,bnormal=merged.attributes.normal,NM=new T.Matrix3().getNormalMatrix(mat);
   for(let j=0;j<pos.count;j++){
    expected.fromBufferAttribute(pos,j).applyMatrix4(mat);actual.fromBufferAttribute(bpos,off+j);const pErr=expected.distanceTo(actual);maxPositionError=Math.max(maxPositionError,pErr);ck(pErr<=2e-6,'actual root-local positions preserved');expected.fromBufferAttribute(normal,j).applyNormalMatrix(NM);actual.fromBufferAttribute(bnormal,off+j);const nErr=expected.distanceTo(actual);maxNormalError=Math.max(maxNormalError,nErr);ck(nErr<=2e-6,'actual transformed normals preserved');
   }
   if(g.index){for(let j=0;j<g.index.count;j++)ck(merged.index.getX(ioff+j)===g.index.getX(j)+off,'exact indexed winding');ioff+=g.index.count;}
   off+=pos.count;sourceVertices+=pos.count;tris+=count(g);
  }
  ck(count(merged)===tris&&merged.attributes.position.count===off,'exact merged geometry totals');sourceTriangles+=tris;
  merged.computeBoundingBox();merged.computeBoundingSphere();const n=new T.Mesh(merged,entries[0].n.material);n.name='actual-static-court-batch:'+changes.length;n.castShadow=entries[0].n.castShadow;n.receiveShadow=entries[0].n.receiveShadow;n.renderOrder=entries[0].n.renderOrder;n.frustumCulled=entries[0].n.frustumCulled;n.layers.mask=entries[0].n.layers.mask;n.userData.keepCourtDecoration=true;
  changes.push({entries,n,clones,triangles:tris,material:entries[0].n.material.name,vertices:off});removed+=entries.length;added++;
 }
 // Do not mutate source hierarchy until every compatible batch gate passed.
 ck(changes.length>0&&removed>added,'actual repeat-material batch exists');for(const q of changes){for(const e of q.entries)e.n.removeFromParent();root.add(q.n);for(const g of q.clones)g.dispose();}
 root.updateMatrixWorld(true);let afterMeshes=0,afterTriangles=0;root.traverse(n=>{if(n.isMesh&&ownVisible(n,root)){afterMeshes++;afterTriangles+=count(n.geometry);}});
 ck(afterTriangles===beforeTriangles&&afterMeshes===beforeMeshes-removed+added,'exact actual court mesh inventory');
 return {evidence:{sourceTriangles:beforeTriangles,actualAfterTriangles:afterTriangles,sourceMeshes:beforeMeshes,actualAfterMeshes:afterMeshes,actualSourceMaterialIdentity:true,actualOriginalIndexedWinding:true,actualTransformedAttributeBytesEqual:true,actualRootLocalMaxPositionError:maxPositionError,actualRootLocalMaxNormalError:maxNormalError,actualBatchSourceTriangles:sourceTriangles,actualBatchSourceVertices:sourceVertices,groups:changes.map(q=>({material:q.material,sourceMeshes:q.entries.length,triangles:q.triangles,vertices:q.vertices})),noNewEntity:true,noSourceAssetMutation:true},dispose(){for(const q of changes)q.n.geometry.dispose();}};
 }catch(e){for(const q of changes){q.n.geometry.dispose();for(const g of q.clones)g.dispose();}throw e;}
}
