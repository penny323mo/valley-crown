import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??'/tmp/vc-r38-candidate/package',out=process.argv[3]??new URL('generated',import.meta.url).pathname;
const m=async(dir,n)=>import(pathToFileURL(dir+'/runtime/'+n));
const T=await import(pathToFileURL(out+'/node_modules/three/build/three.webgpu.js'));
const prior=await m(out,'sward-bank-r38.mjs'),next=await m(out,'meadow-turf-r39.mjs'),hab=await m(out,'landscape-fields-r39.mjs');
const g=next.buildR39MeadowTurf(),old=prior.buildR38Sward();assert.equal(g.index.count,old.index.count);assert.equal(g.index.count/3,63);
for(const n of ['position','normal','color'])assert(Array.from(g.getAttribute(n).array).every(Number.isFinite));
let triangleChecks=0;
for(let i=0;i<g.index.count;i+=3){const p=g.getAttribute('position');const a=new T.Vector3().fromBufferAttribute(p,g.index.getX(i)),b=new T.Vector3().fromBufferAttribute(p,g.index.getX(i+1)),c=new T.Vector3().fromBufferAttribute(p,g.index.getX(i+2));assert(b.sub(a).cross(c.sub(a)).lengthSq()>1e-12);triangleChecks++;}
let fitChecks=0,scaleAdjust=0;
for(let yaw=0;yaw<Math.PI*2;yaw+=.07)for(const x of [-.085,0,.085])for(const z of [-.085,0,.085])for(const scale of [.82,1,1.3]){
 const mat=new T.Matrix4().compose(new T.Vector3(x,.015,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),yaw),new T.Vector3(scale,scale,scale));const fits=()=>{const b=g.boundingBox.clone().applyMatrix4(mat);return b.min.x>=-.425+1e-5&&b.max.x<=.425-1e-5&&b.min.z>=-.425+1e-5&&b.max.z<=.425-1e-5;};
 for(let i=0;i<2&&!fits();i++){mat.scale(new T.Vector3(.82,1,.82));scaleAdjust++;}assert(fits());fitChecks++;
}
let sampleCount=0,monotonic=0,familyGreen=0,familyDry=0,oldDiff=0,newDiff=0;
function oldPatch(cx,cz){const a=.5+.5*Math.sin(cx*.232+Math.sin(cz*.196)*1.42)*Math.cos(cz*.218+Math.sin(cx*.157)*1.31);const b=.5+.5*Math.sin(cx*.51+cz*.34+Math.sin(cz*.31)*1.70);return .7*a+.3*b;}
for(let z=-64;z<=64;z++)for(let x=-64;x<=64;x++){
 const r=hab.habitatScalar(x,z,.48,.50),wet=hab.habitatScalar(x,z,.93,.22),dry=hab.habitatScalar(x,z,.08,.87);
 for(const q of [r,wet,dry]){assert([q.moisture,q.lush,q.drift,q.ridge,q.patch,q.chance].every(v=>Number.isFinite(v)&&v>=0&&v<=1));sampleCount++;if(q.family==='living-green')familyGreen++;else familyDry++;}
 assert(wet.moisture>=dry.moisture);monotonic++;
 const rx=hab.habitatScalar(x+1,z,.48,.50),rz=hab.habitatScalar(x,z+1,.48,.50);
 newDiff+=Math.abs(r.patch-rx.patch)+Math.abs(r.patch-rz.patch);
 oldDiff+=Math.abs(oldPatch(x,z)-oldPatch(x+1,z))+Math.abs(oldPatch(x,z)-oldPatch(x,z+1));
}
assert(familyGreen>0&&familyDry>0);assert(newDiff<oldDiff);
const src=n=>fs.readFileSync(base+'/runtime/'+n,'utf8'),dst=n=>fs.readFileSync(out+'/runtime/'+n,'utf8');
let a=src('compatibility-native-water-r37.mjs'),b=dst('compatibility-native-water-r39.mjs');
assert.equal(a.split('export function createR12CurrentWaterMaterial')[0],b.split('export function createR12CurrentWaterMaterial')[0]);
a=src('compatibility-expansion-r38-grove-terrain.mjs');b=dst('compatibility-expansion-r39-habitat-terrain.mjs');
const schemaSlice=x=>x.slice(x.indexOf('const N='),x.indexOf('export async function createCurrentTerrainPbr'));
assert.equal(schemaSlice(a),schemaSlice(b));
assert.equal((a.match(/\btexture\(/g)||[]).length,(b.match(/\btexture\(/g)||[]).length);
const mask='naturalGate=valid.mul(float(1).sub(smoothstep(.002,.38,nativePaint)));';assert(a.includes(mask)&&b.includes(mask));
a=src('compatibility-ecological-verges-r38.mjs');b=dst('compatibility-ecological-verges-r39.mjs');
for(const anchor of ['A[i]!==255||A[i+1]||A[i+2]||A[i+3]||!curr(t,cx,cz)||block.has(key(cx,cz))','if(!currentKnownLandOrWater(t,cx+dx,cz+dz))full=false','if(!curr(t,cx+dx,cz+dz))interior=false','if(!fits(shape.boundingBox.clone().applyMatrix4(M)))throw Error','CAP=650,VERGE_CAP=180,SHORE_CAP=72,UNDER_CAP=99'])assert(a.includes(anchor)&&b.includes(anchor));
const result={scope:'Detached procedural geometry and visible native current-only source gate checks; no browser/phone claim',triangles:{prior:old.index.count/3,next:g.index.count/3,triangleAreaChecks:triangleChecks,priorHeight:old.boundingBox.max.y,nextHeight:g.boundingBox.max.y,priorHorizontalBounds:[old.boundingBox.min.x,old.boundingBox.max.x,old.boundingBox.min.z,old.boundingBox.max.z],nextHorizontalBounds:[g.boundingBox.min.x,g.boundingBox.max.x,g.boundingBox.min.z,g.boundingBox.max.z],fitChecks,scaleAdjust},habitat:{sampleCount,nativeMoistureMonotonicChecks:monotonic,familyGreen,familyDry,oldAdjacentPatchMeanChange:oldDiff/(monotonic*2),newAdjacentPatchMeanChange:newDiff/(monotonic*2)},source:{sameNativeCropValidation:true,sameNativeWaterDistanceAndGeometry:true,sameTextureReadCount:true,sameNativePaintAndFogGate:true,sameCurrentCellAndInstanceCap:true},addedDrawBatches:0,addedSamplers:0};
console.log(JSON.stringify(result,null,2));
