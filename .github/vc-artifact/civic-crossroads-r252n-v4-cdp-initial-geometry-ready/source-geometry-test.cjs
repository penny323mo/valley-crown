'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const s=fs.readFileSync(path.join(__dirname,'run-native-diagnostic.cjs'),'utf8');
const a=s.indexOf(' const REQUIRED_GEOMETRY='),b=s.indexOf(' const GEOM_EXPR=',a),d=s.indexOf(' function exactGeometry(',b),e=s.indexOf(' function cssImage(',d),f=s.indexOf(' async function timedCapture(',e);
assert(a>=0&&b>a&&d>b&&e>d&&f>e);
const body=s.slice(a,b)+s.slice(d,e)+s.slice(e,f);
let source;class FakePNG{constructor({width,height}){this.width=width;this.height=height;this.data=Buffer.alloc(width*height*4)}}FakePNG.sync={read:()=>source,write:x=>x};
const api=vm.runInNewContext(body+';({exactGeometry,cssImage,REQUIRED_GEOMETRY})',{assert,PNG:FakePNG,W:2,VH:2,Buffer});
const good=JSON.parse(JSON.stringify(api.REQUIRED_GEOMETRY));
// cross-realm deep equality requires matching values; use JSON local context.
const checking=vm.runInNewContext(body+';({exactGeometry,REQUIRED_GEOMETRY})',{assert:{deepEqual:(a,b)=>assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)))},PNG:FakePNG,W:2,VH:2,Buffer});
checking.exactGeometry(good);
let negatives=0;for(const k of ['viewport','dpr','canvas','rect','visible']){const x=JSON.parse(JSON.stringify(good));x[k]=Array.isArray(x[k])?x[k].map(n=>n+1):typeof x[k]==='number'?x[k]+1:'hidden';assert.throws(()=>checking.exactGeometry(x));negatives++;}
const a0=Buffer.from([10,40,90,255,30,60,120,255,80,20,15,255,200,150,100,255]);source={width:2,height:2,data:a0};const identity={source:'actual CSS identity fixture pointer'};assert.equal(api.cssImage(identity).bytes,identity);
source={width:6,height:6,data:Buffer.alloc(144)};for(let y=0;y<6;y++)for(let x=0;x<6;x++){const k=(Math.floor(y/3)*2+Math.floor(x/3))*4;for(let c=0;c<4;c++)source.data[(y*6+x)*4+c]=a0[k+c];}
const result=api.cssImage({});assert.deepEqual(result.bytes.data,a0);assert.equal(result.method,'CDP-backing-3x3-box-average-round-nearest');
assert(s.includes('age=tapStarted-capturedAtMs')&&s.includes('if(age<0||age>10000)')&&s.includes('superseded_no_tap:!used')&&s.includes("same-CDP-queue-exact-before-after"));
const between=s.slice(s.indexOf("if(age<0||age>10000)"),s.indexOf("await cdp.send('Input.dispatchTouchEvent'"));assert(!between.includes('fs.writeFileSync')&&!between.includes('geometryRaw'));
const readinessCode=s.slice(s.indexOf(' function geometryReady('),s.indexOf(' receipt.actualInitialGeometrySamples=[]'));const readiness=vm.runInNewContext(body+readinessCode+';({geometryReady,REQUIRED_GEOMETRY})',{assert:{deepEqual:(a,b)=>assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)))},PNG:FakePNG,W:2,VH:2,Buffer});assert(!readiness.geometryReady({viewport:[844,390],dpr:3,canvas:[300,150],rect:[0,0,300,150],visible:'visible'})&&readiness.geometryReady(good));
console.log(JSON.stringify({actual_initial_300x150_rejected:true,exact_initial_ready_admitted:true,source_only:true,actual_browser:false,exact_geometry_positive:1,geometry_negative_cases:negatives,synthetic_backing_pixel_identity: true,source_css_conversion_method:'prior exact 3x3 box average round-nearest',strict_age_from_actual_capture_completion_ms:10000,no_raw_send_after_stale:true,source_sha256:crypto.createHash('sha256').update(s).digest('hex'),public:false}));
