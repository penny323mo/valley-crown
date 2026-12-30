import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??'/tmp/vc-r43-qualified/package',here=path.dirname(new URL(import.meta.url).pathname);
const temp=fs.mkdtempSync('/tmp/vc-r44-road-fixture-');
try{
 fs.mkdirSync(path.join(temp,'node_modules'));
 fs.symlinkSync(path.join(base,'vendor/three'),path.join(temp,'node_modules/three'));
 const old='compatibility-earthwork-r37.mjs',next='compatibility-earthwork-r44.mjs';
 fs.copyFileSync(path.join(base,'runtime',old),path.join(temp,old));fs.copyFileSync(path.join(here,next),path.join(temp,next));
 const {cartwayScalar:previous}=await import(pathToFileURL(path.join(temp,old)));
 const {cartwayScalar:current,nativeRoadMaterialR20}=await import(pathToFileURL(path.join(temp,next)));
 const {float,vec3}=await import(pathToFileURL(path.join(base,'vendor/three/build/three.tsl.js')));
 const samples=JSON.parse(fs.readFileSync(path.join(here,'source-samples.json'),'utf8'));
 assert.equal(samples.source_sha256,'cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08');
 const i0={tone:[.12,.20,.08],bedCore:1,scuffedBed:1,sideCov:0,rutCov:0,wheelCov:0,reserved:1,valid:1,trackLum:.23,roadLum:.21,shoulderLum:.20,roadBroad:[.25,.22,.13],phTrack:[.28,.19,.13],laneWeather:.30};
 const checks=[];function check(name,b){assert(b,name);checks.push(name)}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),lum=c=>.25*c[0]+.65*c[1]+.10*c[2];
 for(const [name,change] of [['unknown/noncurrent',{valid:0}],['unreserved',{reserved:0}],['empty support',{bedCore:0,scuffedBed:0,sideCov:0,rutCov:1,wheelCov:1}]]){
  const x=current({...i0,...change});check(name+' exact unmodified incoming tone',eq(x.tone,i0.tone)&&x.alpha===0&&x.coverage===0);
 }
 const a=current(i0),b=current({...i0,rutCov:1,wheelCov:1}),c=current({...i0,rutCov:1,wheelCov:1,laneWeather:1});
 check('native wheel channels—not invented axis—darken existing road',lum(b.tone)<lum(a.tone)&&lum(b.body)<lum(a.body));
 check('rain changes native wheel material only',lum(c.tone)<lum(b.tone));
 check('native verge fades at low bed cover',current({...i0,bedCore:.14,scuffedBed:.14,sideCov:.19}).alpha<.15);
 const t=Object.fromEntries(Object.entries(i0).map(([k,v])=>[k,Array.isArray(v)?vec3(...v):float(v)]));
 const graph=nativeRoadMaterialR20(t);
 check('actual vendored Three TSL node construction',Object.values(graph).every(x=>x?.isNode));
 const rows=[];let coverageEqual=true,alphaEqual=true,finite=true;
 for(const s of samples.detached_samples){
  const a={...i0,trackLum:lum(s.track),roadLum:lum(s.broad),shoulderLum:lum(s.shoulder),roadBroad:s.broad,phTrack:s.track};
  const p=previous(a),q=current(a),pw=previous({...a,rutCov:1,wheelCov:1}),qw=current({...a,rutCov:1,wheelCov:1});
  rows.push({r37_crown_luma:lum(p.tone),r44_crown_luma:lum(q.tone),r37_wheel_luma:lum(pw.tone),r44_wheel_luma:lum(qw.tone)});
  for(const e of [a,{...a,valid:0},{...a,reserved:0},{...a,bedCore:.15,scuffedBed:.18,sideCov:.44,rutCov:.25,wheelCov:.1},{...a,rutCov:1,wheelCov:1}]){
   const p=previous(e),q=current(e);coverageEqual&&=p.coverage===q.coverage;alphaEqual&&=p.alpha===q.alpha;finite&&=q.tone.every(x=>Number.isFinite(x)&&x>=0&&x<=1);
  }
 }
 check('180 exact native coverage and blend alpha identities',coverageEqual&&alphaEqual);
 check('180 representative detached source photo colors finite and bounded',finite);
 const avg=k=>rows.reduce((n,r)=>n+r[k],0)/rows.length;
 const metrics=Object.fromEntries(Object.keys(rows[0]).map(k=>[k,avg(k)]));
 metrics.r37_crown_minus_wheel=metrics.r37_crown_luma-metrics.r37_wheel_luma;
 metrics.r44_crown_minus_wheel=metrics.r44_crown_luma-metrics.r44_wheel_luma;
 check('source color samples show increased crown/actual wheel value contrast',metrics.r44_crown_minus_wheel>metrics.r37_crown_minus_wheel*1.25);
 console.log(JSON.stringify({pass:true,checks:checks.length,cases:checks,sample_count:rows.length,metrics,scope:'detached scalar tests on exact licensed track-photo samples and actual vendored TSL graph creation; no shader compile, browser scene, screenshot or phone proof'},null,2));
}finally{fs.rmSync(temp,{recursive:true,force:true});}
