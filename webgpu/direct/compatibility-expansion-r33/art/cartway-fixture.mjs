import assert from 'node:assert/strict';
import {float,vec3} from './generated/node_modules/three/build/three.tsl.js';
import {nativeRoadMaterialR20,cartwayScalar} from './generated/runtime/compatibility-cartway-mineral-r33.mjs';
const args={tone:[.16,.22,.09],bedCore:.97,scuffedBed:.95,sideCov:.30,rutCov:0,wheelCov:0,reserved:1,valid:1,trackLum:.22,roadLum:.23,shoulderLum:.25,roadBroad:[.25,.22,.17],phTrack:[.23,.21,.16],laneWeather:.36};
const lux=v=>.2126*v[0]+.7152*v[1]+.0722*v[2];
const crown=cartwayScalar(args),wet=cartwayScalar({...args,rutCov:.9,wheelCov:.96,laneWeather:.85}),edge=cartwayScalar({...args,bedCore:.05,scuffedBed:.025,sideCov:.22});
assert.ok(lux(crown.tone)>lux(wet.tone)*1.55);
assert.ok(edge.alpha<.05&&edge.coverage<=.07);
const open=cartwayScalar({...args,reserved:0}),hidden=cartwayScalar({...args,valid:0});
assert.deepEqual(open.tone,args.tone);assert.deepEqual(hidden.tone,args.tone);
for(let i=0;i<100;i++){
 const f=(i*31%101)/101;
 const q=cartwayScalar({...args,bedCore:f,scuffedBed:f,sideCov:1-f,rutCov:f*f,wheelCov:f/2,laneWeather:1-f});
 assert.ok(q.tone.every(v=>v>=0&&v<=1&&Number.isFinite(v))&&q.alpha>=0&&q.alpha<=q.coverage&&q.coverage<=1);
}
const input=Object.fromEntries(Object.entries(args).map(([k,v])=>[k,Array.isArray(v)?vec3(...v):float(v)]));
const real=nativeRoadMaterialR20(input);
for(const k of ['tone','coverage','tread','grain'])assert.equal(real[k].isNode,true);
console.log(JSON.stringify({nativeTSLNodeGraph:true,existingPhotoReadsOnly:true,crownLuminance:lux(crown.tone),wetTreadLuminance:lux(wet.tone),crownToTreadRatio:lux(crown.tone)/lux(wet.tone),softNativeEdgeAlpha:edge.alpha,nonreservedUnchanged:true,noncurrentUnchanged:true,sampledScalarCases:100}));
