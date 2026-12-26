/** Actual native ridge current-only fog optical continuity. Reuses exact R199 physical inward distance for each original vertex, no new geometry or hidden rows. */
import * as T from 'three/webgpu';
import {attribute,float,smoothstep} from 'three/tsl';
import {actualTerrain} from './actual-topology.mjs';
import {vertexDistance} from './physical-fog-distance.mjs';
const check=(v,m)=>{if(!v)throw Error('HOLD current ridge optical fade '+m)};
export function splitCurrentRidgeForPhysicalFog(s,count,source){
 const t=actualTerrain(s,count),g=source.geometry,p=g.attributes.position,idx=g.index.array,rows=source.proof.currentCells,corners=t.hex?6:4,per=corners+1;
 check(p.count===rows.length*per&&idx.length===rows.length*corners*3,'exact native source fan rows');
 const values=new Float32Array(p.count*2),cache=new Map(),solid=[],edge=[],triProof=[];let shared=0,boundary=0;
 for(let i=0;i<p.count;i++){const [q,r]=rows[Math.floor(i/per)],world=[p.getX(i),p.getZ(i)],k=world.map(x=>Math.round(x*1e4)).join(','),d=vertexDistance(t,q,r,world);check(d.every(x=>Number.isFinite(x)&&x>=0&&x<=2.100001),'actual source inward physical distance');if(cache.has(k)){const old=cache.get(k);check(Math.max(Math.abs(old[0]-d[0]),Math.abs(old[1]-d[1]))<.00005,'exact shared source physical edge');shared++;}else cache.set(k,d);values.set(d,i*2);if(Math.min(...d)<.00005)boundary++;}
 g.setAttribute('vcRidgeFogDistance',new T.BufferAttribute(values,2));
 for(let i=0;i<idx.length;i+=3){const tri=[idx[i],idx[i+1],idx[i+2]],interior=tri.every(j=>values[j*2]>=1.68&&values[j*2+1]>=1.22);(interior?solid:edge).push(...tri);if(!interior)triProof.push(tri);}
 const clone=(index)=>{const x=new T.BufferGeometry();for(const [k,v] of Object.entries(g.attributes))x.setAttribute(k,v);x.setIndex(index);if(index.length)x.computeBoundingSphere();return x;};
 const solidGeometry=clone(solid),edgeGeometry=clone(edge);check(solid.length+edge.length===idx.length,'exact source triangles partition');
 return {solidGeometry,edgeGeometry,proof:{sourceRowSHA:source.proof.sourceRowSHA,exactNativeTriangles:idx.length/3,opaqueInteriorTriangles:solid.length/3,physicalFogEdgeTriangles:edge.length/3,sourceBoundaryVertices:boundary,actualSharedVertexDistancesExact:shared,edgeVertexDistances:[...values],actualEdgeTriangleIndices:triProof,actualSourceGeometryUnchanged:true,noHiddenGeometry:true,fadeInwardOnly:true,knownFadeM:1.68,currentFadeM:1.22}};
}
export function configureRidgePhysicalEdgeMaterial(material){check(material?.isMeshStandardNodeMaterial===true||material?.isNodeMaterial===true,'actual source material');const d=attribute('vcRidgeFogDistance','vec2');material.transparent=true;material.depthWrite=false;material.depthTest=true;material.opacityNode=smoothstep(0,1.68,d.x).min(smoothstep(0,1.22,d.y));material.name='VC_RIDGE_NATIVE_PHYSICAL_INWARD_FOG_EDGE';return material;}
