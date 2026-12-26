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
function arr(v){return v.isInterleavedBufferAttribute?v.data.array:v.array;}
function raw(v,j,k){return v.isInterleavedBufferAttribute?v.data.array[j*v.data.stride+v.offset+k]:v.array[j*v.itemSize+k];}
function decoded(v,j,k){return [v.getX,v.getY,v.getZ,v.getW][k].call(v,j);}
function signature(n){const g=n.geometry,m=n.material;if(!g?.isBufferGeometry||!m?.isMeshStandardMaterial||Array.isArray(m)||m.transparent||n.isSkinnedMesh||n.isInstancedMesh||n.morphTargetInfluences?.length||Object.keys(g.morphAttributes??{}).length||g.groups.length>0||g.drawRange.start!==0||Number.isFinite(g.drawRange.count)&&g.drawRange.count!==(g.index?.count??g.attributes.position?.count))return null;
 const attrs=Object.entries(g.attributes).sort(([a],[b])=>a.localeCompare(b));if(!attrs.length||!g.attributes.position||!g.attributes.normal||attrs.some(([k,v])=>!(v.isBufferAttribute||v.isInterleavedBufferAttribute)||!['position','normal','uv','uv1','uv2','tangent','color'].includes(k)||v.itemSize<1||v.itemSize>4))return null;
 // Exact runtime meshopt glTF quantized vectors are normalized integer
 // interleaves, not Float32. Decode only XYZ/directions into new Float32
 // root-local buffers (GPU sees the same normalized source values), copy
 // raw UV/color typed bytes and normalization semantics unchanged.
 return JSON.stringify([m.uuid,n.castShadow,n.receiveShadow,n.renderOrder,n.frustumCulled,n.layers.mask,!!g.index,attrs.map(([k,v])=>[k,v.itemSize,v.normalized,arr(v).constructor.name])]);
}
function decodeTransform(g,mat){const out=new T.BufferGeometry(),nM=new T.Matrix3().getNormalMatrix(mat),v=new T.Vector3();for(const [k,a] of Object.entries(g.attributes)){
 const transformed=['position','normal','tangent'].includes(k),C=transformed?Float32Array:arr(a).constructor,d=new C(a.count*a.itemSize),outNorm=transformed?false:a.normalized;
 for(let j=0;j<a.count;j++){
  if(transformed){v.fromBufferAttribute(a,j);if(k==='position')v.applyMatrix4(mat);else if(k==='normal')v.applyNormalMatrix(nM);else v.transformDirection(mat);d[j*a.itemSize]=v.x;d[j*a.itemSize+1]=v.y;d[j*a.itemSize+2]=v.z;if(a.itemSize===4)d[j*a.itemSize+3]=decoded(a,j,3);}
  else for(let k=0;k<a.itemSize;k++)d[j*a.itemSize+k]=raw(a,j,k);
 }
 const b=new T.BufferAttribute(d,a.itemSize,outNorm);if(!transformed)for(let j=0;j<a.count;j++)for(let k=0;k<a.itemSize;k++)ck(raw(a,j,k)===raw(b,j,k)&&decoded(a,j,k)===decoded(b,j,k),'exact raw/decoded UV/color component');
 out.setAttribute(k,b);
 }
 if(g.index){const ix=new (arr(g.index).constructor)(g.index.count);for(let j=0;j<ix.length;j++)ix[j]=g.index.getX(j);out.setIndex(new T.BufferAttribute(ix,1));}return out;
}
export function batchExactCourtRoot(root){
 root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),groups=new Map(),all=[];let beforeTriangles=0,beforeMeshes=0,quantizedSourceVertices=0;const inventory=[];
 root.traverse(n=>{if(!n.isMesh||!ownVisible(n,root))return;beforeMeshes++;beforeTriangles+=count(n.geometry);const k=signature(n);inventory.push({name:n.name,material:n.material?.name??null,uuid:n.material?.uuid??null,eligible:!!k,attrs:Object.fromEntries(Object.entries(n.geometry.attributes).map(([a,v])=>[a,[arr(v).constructor.name,v.itemSize,v.normalized,!!v.isInterleavedBufferAttribute]])),groups:n.geometry.groups.length,indexed:!!n.geometry.index,meshFlags:[n.castShadow,n.receiveShadow,n.renderOrder,n.frustumCulled,n.layers.mask]});if(!k)return;const mat=new T.Matrix4().multiplyMatrices(inv,n.matrixWorld);ck(mat.determinant()>0,'positive transform');const a=groups.get(k)??[];a.push({n,mat});groups.set(k,a);});
 const changes=[];let removed=0,added=0,sourceVertices=0,maxPositionError=0,maxNormalError=0,sourceTriangles=0;const tmp=new T.Vector3(),actual=new T.Vector3(),world=new T.Vector3(),expected=new T.Vector3();
 try{for(const entries of groups.values()){
  if(entries.length<2)continue;
  const clones=[];for(const e of entries){const source=e.n.geometry;const g=decodeTransform(source,e.mat);if(source.attributes.position.normalized||source.attributes.normal.normalized||source.attributes.position.isInterleavedBufferAttribute)quantizedSourceVertices+=source.attributes.position.count;clones.push(g);}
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
 ck(changes.length>0&&removed>added,'actual repeat-material batch exists '+JSON.stringify(inventory));for(const q of changes){for(const e of q.entries)e.n.removeFromParent();root.add(q.n);for(const g of q.clones)g.dispose();}
 root.updateMatrixWorld(true);let afterMeshes=0,afterTriangles=0;root.traverse(n=>{if(n.isMesh&&ownVisible(n,root)){afterMeshes++;afterTriangles+=count(n.geometry);}});
 ck(afterTriangles===beforeTriangles&&afterMeshes===beforeMeshes-removed+added,'exact actual court mesh inventory');
 return {evidence:{sourceTriangles:beforeTriangles,actualAfterTriangles:afterTriangles,sourceMeshes:beforeMeshes,actualAfterMeshes:afterMeshes,actualSourceMaterialIdentity:true,actualOriginalIndexedWinding:true,actualTransformedAttributeBytesEqual:true,actualRootLocalMaxPositionError:maxPositionError,actualRootLocalMaxNormalError:maxNormalError,actualBatchSourceTriangles:sourceTriangles,actualBatchSourceVertices:sourceVertices,actualQuantizedSourceVerticesDecoded:quantizedSourceVertices,actualRawUVColorNormalizationPreserved:true,groups:changes.map(q=>({material:q.material,sourceMeshes:q.entries.length,triangles:q.triangles,vertices:q.vertices})),noNewEntity:true,noSourceAssetMutation:true},dispose(){for(const q of changes)q.n.geometry.dispose();}};
 }catch(e){for(const q of changes){q.n.geometry.dispose();for(const g of q.clones)g.dispose();}throw e;}
}
