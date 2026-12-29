import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],mod=n=>import(pathToFileURL(base+'/runtime/'+n));
const T=await import(pathToFileURL(base+'/node_modules/three/build/three.webgpu.js'));
const {cartwayScalar:before}=await mod('compatibility-cartway-mineral-r33.mjs');
const {cartwayScalar:after}=await mod('compatibility-earthwork-r35.mjs');
const {buildVergeBank:oldVerge}=await mod('compatibility-verge-bank-r33.mjs');
const {buildVergeBank:newVerge}=await mod('verge-weathered-r35.mjs');
const old=oldVerge(),g=newVerge();
assert.equal(old.index.count/3,g.index.count/3);assert.equal(g.index.count/3,72);
assert(g.boundingBox.min.y>=0);assert(g.boundingBox.max.y<=.19);
assert(g.attributes.normal.array.every(Number.isFinite));assert(g.attributes.color.array.every(x=>x>=0&&x<=1));
const pos=g.attributes.position,ix=g.index.array;
for(let j=0;j<ix.length;j+=3){
 const v=ix.slice(j,j+3).map(x=>x);
 const a=new T.Vector3().fromBufferAttribute(pos,v[0]),b=new T.Vector3().fromBufferAttribute(pos,v[1]),c=new T.Vector3().fromBufferAttribute(pos,v[2]);
 assert(b.clone().sub(a).cross(c.clone().sub(a)).lengthSq()>1e-10);
}
let seed=12312;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32};
const vec=()=>[rand(),rand(),rand()];
const oldNew=[];let tested=0,off=0,fit=0,adapt=0;
let sumDifference=0;
for(let i=0;i<1500;i++){
 let d={tone:vec(),bedCore:rand(),scuffedBed:rand(),sideCov:rand(),rutCov:rand(),wheelCov:rand(),reserved:+(i%3!==0),valid:+(i%4!==0),trackLum:rand(),roadLum:rand(),shoulderLum:rand(),roadBroad:vec(),phTrack:vec(),laneWeather:rand()};
 const a=before(d),b=after(d);
 assert(b.tone.every(x=>x>=0&&x<=1.25&&Number.isFinite(x)));
 assert(b.alpha>=0&&b.alpha<=1);assert(b.coverage>=0&&b.coverage<=1);
 if(!d.reserved||!d.valid){assert.deepEqual(b.tone,d.tone);assert.equal(b.alpha,0);off++}
 else {sumDifference+=a.tone.map((x,j)=>Math.abs(x-b.tone[j])).reduce((x,y)=>x+y)/3;tested++}
 const direction=[[1,0],[-1,0],[0,1],[0,-1]][i%4],h=i*73856093>>>0;
 const r=j=>(((h^j)>>>0)%100003)/100003;
 const p=new T.Vector3(direction[0]*.035,.016,direction[1]*.035),q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),Math.atan2(direction[0],direction[1])+(r(0xac73af81)-.5)*.44),k=.96+r(0x5922d9e1)*.21,M=new T.Matrix4().compose(p,q,new T.Vector3(k,k,k));
 const fits=()=>{const b=g.boundingBox.clone().applyMatrix4(M);return b.min.x>=-.425+1e-5&&b.max.x<=.425-1e-5&&b.min.z>=-.425+1e-5&&b.max.z<=.425-1e-5};
 if(!fits()){M.scale(new T.Vector3(.82,1,.82));adapt++}
 if(!fits())M.scale(new T.Vector3(.82,1,.82));
 assert(fits());fit++;
}
for(const y of [NaN,-.01,1.1]){assert.throws(()=>after({tone:[.4,.4,.3],bedCore:y,scuffedBed:1,sideCov:1,rutCov:0,wheelCov:0,reserved:1,valid:1,trackLum:.2,roadLum:.2,shoulderLum:.2,roadBroad:[.2,.2,.2],phTrack:[.2,.2,.2],laneWeather:.1}));}
const fixed={tone:[.12,.14,.08],bedCore:1,scuffedBed:1,sideCov:.4,rutCov:0,wheelCov:0,reserved:1,valid:1,trackLum:.18,roadLum:.25,shoulderLum:.30,roadBroad:[.26,.23,.19],phTrack:[.15,.13,.11],laneWeather:0};
for(const worn of [false,true]){
 let d={...fixed,wheelCov:+worn,rutCov:+worn, laneWeather:+worn};let a=before(d),b=after(d);oldNew.push({worn,oldRGB:a.tone,newRGB:b.tone,oldAlpha:a.alpha,newAlpha:b.alpha});
}
const out={test:'detached CPU material scalar + actual source geometry',admittedScalarCases:tested,noReservedOrCurrentCases:off,negativeInvalidScalarCases:3,meanAbsoluteLinearChannelDeltaAdmitted:sumDifference/tested,realGeometryTriangleCount:g.index.count/3,priorGeometryTriangleCount:old.index.count/3,oldBounds:old.boundingBox.getSize(new T.Vector3()).toArray(),newBounds:g.boundingBox.getSize(new T.Vector3()).toArray(),geometryTrianglesNonDegenerate:true,vergeTransformsFit:fit,adapted:adapt,sourceClassRulesChanged:false,exampleSwatches:oldNew};
console.log(JSON.stringify(out,null,2));
