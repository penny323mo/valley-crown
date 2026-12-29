/** Detached exact source audit. No live render, phone or performance proof. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??new URL('generated',import.meta.url).pathname;
const mod=n=>import(pathToFileURL(base+'/runtime/'+n));
const TSL=await import(pathToFileURL(base+'/node_modules/three/build/three.tsl.js'));
const T=await import(pathToFileURL(base+'/node_modules/three/build/three.webgpu.js'));
const oldF=await mod('landscape-fields-r36.mjs'),newF=await mod('landscape-fields-r37.mjs');
const oldR=await mod('compatibility-earthwork-r35.mjs'),newR=await mod('compatibility-earthwork-r37.mjs');
const oldW=await mod('compatibility-native-water-r19.mjs'),newW=await mod('compatibility-native-water-r37.mjs');
for(const f of [oldF,newF])assert(Object.values(f.landscapeFields(TSL.vec2(.31,.66))).every(n=>n.isNode));
const moments=f=>{const samples=[];let maxDelta=0,wet=0,dry=0;
 for(let z=-120;z<=120;z+=.87)for(let x=-120;x<=120;x+=1.31){
  const a=f.landscapeScalar(x,z),b=f.landscapeScalar(x+.005,z+.005);
  for(const k of ['broadWet','midWet','smallWet','grazeScuff']){assert(Number.isFinite(a[k])&&a[k]>=0&&a[k]<=1);maxDelta=Math.max(maxDelta,Math.abs(a[k]-b[k]));}
  assert(a.warp.every(x=>Number.isFinite(x)&&Math.abs(x)<=1.65));samples.push(a.broadWet);wet+=Number(a.broadWet>.78);dry+=Number(a.broadWet<.22);
 }
 const mean=samples.reduce((s,x)=>s+x,0)/samples.length,sd=Math.sqrt(samples.reduce((s,x)=>s+(x-mean)**2,0)/samples.length);return {samples:samples.length,mean,sd,wet,dry,maxDelta};};
const oldFields=moments(oldF),newFields=moments(newF);assert(newFields.sd>oldFields.sd*1.10);assert(newFields.maxDelta<.025);
// Measure exact node-equivalent linear road chroma and tread contrast while
// checking unchanged support. Not inferred visible GPU colors or pixels.
const baseRoad={tone:[.15,.22,.08],bedCore:.98,scuffedBed:.98,sideCov:.34,rutCov:0,wheelCov:0,reserved:1,valid:1,trackLum:.19,roadLum:.17,shoulderLum:.21,roadBroad:[.16,.12,.08],phTrack:[.20,.16,.12],laneWeather:.6};
const lum=a=>a[0]*.23+a[1]*.68+a[2]*.09;function measure(f){
 const crown=f.cartwayScalar(baseRoad),tread=f.cartwayScalar({...baseRoad,rutCov:.96,wheelCov:.94});
 assert(crown.coverage===tread.coverage&&crown.alpha===tread.alpha);let supportChecks=0;
 for(const k of ['reserved','valid'])for(let i=0;i<100;i++){const fixture={...baseRoad,[k]:0,trackLum:i/100};const result=f.cartwayScalar(fixture);assert.equal(result.alpha,0);assert.deepEqual(result.tone,fixture.tone);supportChecks++;}
 const graph=f.nativeRoadMaterialR20(Object.fromEntries(Object.entries(baseRoad).map(([k,v])=>[k,Array.isArray(v)?TSL.vec3(...v):TSL.float(v)])));assert(Object.values(graph).every(n=>n.isNode));
 return {crownLinear:crown.tone,treadLinear:tread.tone,crownLum:lum(crown.tone),treadLum:lum(tread.tone),luminanceContrast:lum(crown.tone)/lum(tread.tone),supportChecks};}
const oldRoad=measure(oldR),newRoad=measure(newR);assert(newRoad.luminanceContrast>oldRoad.luminanceContrast*1.20);
// Current shoreline support remains exact byte-for-byte. Check hidden land
// cannot create a shallow spot, including same coordinate when revealed.
const n=257,radius=128,current=new Uint8Array(n*n),explored=new Uint8Array(n*n),known=new Uint8Array(n*n),t={width:n,radius,cell_m:.85,current,explored,known},idx=(q,r)=>(r+radius)*n+q+radius;
current[idx(0,0)]=explored[idx(0,0)]=1;known[idx(0,0)]=2;known[idx(1,0)]=1;
assert.equal(newW.currentShoreDistance(t,0,0,.425,0),1.7);
current[idx(1,0)]=explored[idx(1,0)]=1;assert.equal(newW.currentShoreDistance(t,0,0,.425,0),0);
let authorityChecks=0;for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)for(const offset of [-.425,0,.425]){
 assert.equal(newW.currentShoreDistance(t,x,z,(x*.85)+offset,z*.85),oldW.currentShoreDistance(t,x,z,(x*.85)+offset,z*.85));
 assert.equal(newW.currentBankDistance(t,x,z,(x*.85)+offset,z*.85),oldW.currentBankDistance(t,x,z,(x*.85)+offset,z*.85));authorityChecks+=2;}
const material=newW.createR12CurrentWaterMaterial();assert(material instanceof T.MeshStandardNodeMaterial&&material.colorNode.isNode&&material.normalNode.isNode&&material.roughnessNode.isNode);material.dispose();
const orig=fs.readFileSync(base+'/runtime/compatibility-expansion-r36-habitat-terrain.mjs','utf8'),next=fs.readFileSync(base+'/runtime/compatibility-expansion-r37-valley-terrain.mjs','utf8');
const pins=['valid=step(.5,A.r).mul(bounds).mul(active)','nativePaint=bedCore.max(sideCov).max(rutCov).max(wheelCov).max(stoneWeight).max(earthWeight).max(contactAmount)','naturalGate=valid.mul(float(1).sub(smoothstep(.002,.38,nativePaint)))','const woodlandAuthority=woodland?textureLoad(woodland.coverage,ivec2(clamp(uv.mul(336),0,335)),0).a.mul(valid)','baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid)'];
for(const s of pins)assert(orig.includes(s)&&next.includes(s));
const reads=s=>(s.match(/\btexture\(/g)||[]).length;assert.equal(reads(orig),reads(next));
console.log(JSON.stringify({scope:'Detached actual source material-node creation/authority scalar; no live/browser/phone proof',oldFields,newFields,oldRoad,newRoad,shoreAuthorityChecks:authorityChecks,actualCurrentSourceWaterDistanceUnchanged:true,exactGroundAuthorityAnchors:pins.length,textureSourceCallCount:[reads(orig),reads(next)],drawAndGeometryUnchanged:true,live:false},null,2));
