import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {createR38GroundViewSubset} from './compatibility-r38-ground-view-subset.mjs';
const root=resolve(process.argv[2]),r=JSON.parse(readFileSync(process.argv[3],'utf8')).opening;
const T=await import(pathToFileURL(root+'/vendor/three/build/three.module.js').href);
const {buildKnownGeometry}=await import(pathToFileURL(root+'/runtime/compatibility-native-ground-buffers-r16.mjs').href);
const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
const N=257,R=128,cell=.85,v=r.camera;
const centers=[r.actors[0],r.actors[9]].map(a=>[Math.round(a.position[0]/cell),Math.round(a.position[2]/cell)]);
const current=new Uint8Array(N*N),known=new Uint8Array(N*N),explored=new Uint8Array(N*N);
let placed=0;
for(const center of centers){
 const rows=[];
 for(let z=-R+1;z<R;z++)for(let x=-R+1;x<R;x++)rows.push([x,z,dist([x,z],center)]);
 rows.sort((a,b)=>a[2]-b[2]||a[0]-b[0]||a[1]-b[1]);
 let n=0;
 for(const [x,z] of rows){const i=(z+R)*N+x+R;if(current[i])continue;current[i]=explored[i]=1;known[i]=(x+z)%11===0?3:1;placed++;if(++n===2813)break;}
}
assert.equal(placed,r.topology.knownCells);
const data=buildKnownGeometry({hex:false,width:N,radius:R,cell_m:cell,known,explored,current,knownCells:placed,currentCells:placed});
const g=new T.BufferGeometry();for(const [name,a,k] of [['position',data.position,3],['normal',data.normal,3],['uv',data.uv,2],['vcCell',data.vcCell,2]])g.setAttribute(name,new T.BufferAttribute(a,k));
g.setIndex(new T.BufferAttribute(data.index,1));for(const x of data.groups)g.addGroup(x.start,x.count,x.materialIndex);
const original=g.index.array.slice(),originalGroups=JSON.stringify(g.groups),p0=g.attributes.position.array.slice(),mats=Array.from({length:6},()=>new T.MeshStandardMaterial()),mesh=new T.Mesh(g,mats);mesh.receiveShadow=true;
const cam=new T.OrthographicCamera(),[,,w,h]=v.logical_rect,H=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h);
cam.left=-H*w/h/2;cam.right=-cam.left;cam.bottom=-H/2;cam.top=-cam.bottom;cam.near=v.near;cam.far=v.far;cam.matrixAutoUpdate=false;
function camera(p){cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...p,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);}
camera(v.position);
const cut=createR38GroundViewSubset(T,mesh),proof={...r.topology};
const compare=()=>{
 const padded=1.015;let checked=0,retained=0;
 const submitted=new Set();for(const gr of g.groups)for(let k=gr.start;k<gr.start+gr.count;k+=6)submitted.add(g.index.array[k]);
 for(let i=0;i<original.length;i+=6){
  const first=original[i],corners=Array.from({length:4},(_,k)=>new T.Vector3().fromBufferAttribute(g.attributes.position,first+k).project(cam));checked++;
  const whollyOutside=['x','y'].some(key=>corners.every(p=>p[key]>padded)||corners.every(p=>p[key]<-padded));
  assert.equal(submitted.has(first),!whollyOutside);if(!whollyOutside)retained++;
 }
 assert.equal(submitted.size,retained);return {checked,retained};
};
const start=cut.afterUpdate(cam,true,proof),opening=compare();assert(start.enabled);assert(start.actualOutsidePaddedClipTriangles>0);assert.equal(start.actualSubmittedGroundTriangles,opening.retained*2);
const again=cut.afterUpdate(cam,true,proof);assert(again.actualCameraClassificationReused);assert.equal(again.actualIndexUploads,start.actualIndexUploads);
const shift=centers[1].map((p,i)=>(p-centers[0][i])*cell);
camera([v.position[0]+shift[0],v.position[1],v.position[2]+shift[1]]);
const pan=cut.afterUpdate(cam,true,proof),panCheck=compare();assert(pan.enabled);assert.equal(pan.actualSubmittedGroundTriangles,panCheck.retained*2);
cut.beforeNativeRebuild();assert.deepEqual(g.index.array,original);assert.equal(JSON.stringify(g.groups),originalGroups);assert.deepEqual(g.attributes.position.array,p0);
const restart=cut.afterUpdate(cam,true,proof);assert(restart.enabled);
mesh.castShadow=true;const bypass=cut.afterUpdate(cam,true,proof);assert(!bypass.enabled);assert.deepEqual(g.index.array,original);assert.equal(JSON.stringify(g.groups),originalGroups);
mesh.castShadow=false;cut.afterUpdate(cam,true,proof);const hold=cut.afterUpdate(cam,false,proof);assert(!hold.enabled);assert.deepEqual(g.index.array,original);
console.log(JSON.stringify({pass:true,source:'R37 archived actual camera, actor start cluster centers and known/source counts; synthetic circle cells, not native actual mask',knownCells:placed,opening,panCheck,start,again,pan,bypass,hold,originalIndicesGroupsVerticesExactAfterRestore:true,actualRuntimeMeasured:false},null,2));
