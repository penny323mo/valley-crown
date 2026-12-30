import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??'/tmp/vc-r46-qualified/package',gen=process.argv[3]??path.join(path.dirname(new URL(import.meta.url).pathname),'generated/runtime'),tmp=fs.mkdtempSync('/tmp/vc-r47-water-fixture-');
const checks=[],ck=(name,ok)=>{assert.ok(ok,name);checks.push(name)},sha=b=>createHash('sha256').update(b).digest('hex');
try{
 fs.mkdirSync(path.join(tmp,'node_modules'));fs.symlinkSync(path.join(base,'vendor/three'),path.join(tmp,'node_modules/three'));
 for(const f of ['actual-topology.mjs','compatibility-native-ground-buffers-r16.mjs','compatibility-native-water-r19.mjs','compatibility-r21-sparse-shore.mjs','compatibility-r38-ground-view-subset.mjs'])fs.copyFileSync(path.join(base,'runtime',f),path.join(tmp,f));
 for(const f of ['compatibility-water-material-r47.mjs','compatibility-water-evidence-r47.mjs'])fs.copyFileSync(path.join(gen,f),path.join(tmp,f));
 const T=await import(pathToFileURL(path.join(base,'vendor/three/build/three.webgpu.js')));
 const W=await import(pathToFileURL(path.join(tmp,'compatibility-water-material-r47.mjs')));
 const E=await import(pathToFileURL(path.join(tmp,'compatibility-water-evidence-r47.mjs')));
 const {buildKnownGeometry}=await import(pathToFileURL(path.join(tmp,'compatibility-native-ground-buffers-r16.mjs')));
 const {createR21ShoreUpdater}=await import(pathToFileURL(path.join(tmp,'compatibility-r21-sparse-shore.mjs')));
 const {createR38GroundViewSubset}=await import(pathToFileURL(path.join(tmp,'compatibility-r38-ground-view-subset.mjs')));
 const photo=fs.readFileSync(path.join(base,'assets/terrain-pbr/track_photo.jpg')),credit=JSON.parse(fs.readFileSync(path.join(base,'assets/terrain-pbr/MEADOW-PHOTO-PROVENANCE.json'),'utf8')).track_photo;
 ck('existing exact CC0 tracked photo source',sha(photo)===W.R47_SEDIMENT_SHA&&photo.length===W.R47_SEDIMENT_BYTES&&credit.author==='Rob Tuytel'&&credit.license==='CC0 1.0'&&credit.derived_sha256===W.R47_SEDIMENT_SHA);
 const tex=new T.Texture();tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;
 const source={schema:W.R47_SOURCE_SCHEMA,sha256:W.R47_SEDIMENT_SHA,bytes:photo.length,borrowedExistingVerifiedTexture:true,photo:tex};
 ck('borrowed exact texture descriptor gate',W.validR47SedimentSource(source)&&!W.validR47SedimentSource({...source,sha256:'wrong'})&&!W.validR47SedimentSource({...source,photo:new T.Texture()}));
 const water=W.createR47CurrentWaterMaterial(source);
 ck('actual vendored Three TSL graph built, opaque and no geometry shader',water.colorNode?.isNode&&water.normalNode?.isNode&&water.roughnessNode?.isNode&&!water.transparent&&!water.positionNode&&!water.vertexNode&&water.userData.actualR47WaterSource.oneAdditionalSamplerBindingInWaterMaterial===1);
 ck('no depth-based hidden/far shoreline treatment',Object.values(W.r47ShoreWeights(1.7)).every(v=>v===0)&&Object.values(W.r47ShoreWeights(0)).every(v=>v===1)&&W.r47ShoreWeights(.65).silt>0&&W.r47ShoreWeights(1.05).silt===0&&W.r47ShoreWeights(.25).contact===0);
 let prev=W.r47ShoreWeights(0);for(let d=.01;d<=1.7;d+=.01){const r=W.r47ShoreWeights(d);assert(Object.keys(r).every(k=>r[k]>=0&&r[k]<=prev[k]+1e-12));prev=r}
 ck('all reference shore pigment bands bounded monotonic',true);
 function packet(rows,seq=1){
  const width=257,radius=128,current=new Uint8Array(width*width),explored=new Uint8Array(width*width),known=new Uint8Array(width*width);
  const grid=(q,r)=>(r+128)*257+q+128;
  for(const [x,z,k,c] of rows){const i=grid(x,z);known[i]=k;explored[i]=128;current[i]=c?255:0}
  const B=a=>Buffer.from(a).toString('base64');
  return {active:true,lineage:3,seat:0,session:1,sequence:seq,tick:seq,terrain:{hex:false,width,radius,cell_m:.85,current,explored,known,current_b64:B(current),explored_b64:B(explored),known_terrain_b64:B(known),knownCells:rows.length,currentCells:rows.filter(r=>r[3]).length}};
 }
 function geo(s){
  const d=buildKnownGeometry(s.terrain),g=new T.BufferGeometry();
  for(const [k,a,n] of [['position',d.position,3],['normal',d.normal,3],['uv',d.uv,2],['vcCell',d.vcCell,2]])g.setAttribute(k,new T.BufferAttribute(a,n));
  g.setIndex(new T.BufferAttribute(d.index,1));for(const a of d.groups)g.addGroup(a.start,a.count,a.materialIndex);return {g,d};
 }
 function geometryFingerprint(g){return JSON.stringify({position:Array.from(g.attributes.position.array),norm:Array.from(g.attributes.normal.array),uv:Array.from(g.attributes.uv.array),vc:Array.from(g.attributes.vcCell.array),index:Array.from(g.index.array),groups:g.groups})}
 const dry=packet([[0,0,1,true],[1,0,1,true],[2,0,2,false]]);
 const da=geo(dry),du=createR21ShoreUpdater(T),dBefore=geometryFingerprint(da.g),ds=du.apply(da.g,dry),det=E.createR47WaterEvidence(),baseline=new T.MeshStandardMaterial();
 let dryR=det.read(dry,da.g,ds,baseline,{enabled:false});
 ck('only explored hidden water is dry; new water graph never needed',ds.actualCurrentWaterVertices===0&&!E.hasR47NativeCurrentWater(dry,ds)&&dryR.status==='DRY_NO_NATIVE_CURRENT_WATER'&&dryR.additionalWaterSamplerReadsInCurrentDraw===0);
 ck('dry ground and explored memory group unchanged',geometryFingerprint(da.g)===dBefore&&da.g.groups.some(x=>x.materialIndex===4)&&!da.g.groups.some(x=>x.materialIndex===1));
 // Current water at 0,0 and 1,0, native land at -1 and 2.
 // Far current water at 15,0 has only explored (hidden) land at 16,0.
 // Another water cell at -7,0 is explored only, never current.
 const wet=packet([[0,0,2,true],[1,0,2,true],[-1,0,1,true],[2,0,3,true],[0,1,1,true],[15,0,2,true],[16,0,1,false],[-7,0,2,false]],2);
 const wa=geo(wet),before=geometryFingerprint(wa.g),shore=createR21ShoreUpdater(T).apply(wa.g,wet);
 ck('actual existing sparse shore updater admits exact water/current land',shore.actualCurrentWaterVertices===12&&shore.actualShallowWaterVertices>0&&shore.actualShallowWaterVertices<12&&E.hasR47NativeCurrentWater(wet,shore));
 const vc=wa.g.attributes.vcCell,d=wa.g.attributes.vcShoreDepth;
 let far=0,hidden=0;
 for(let i=0;i<vc.count;i++)if(vc.getY(i)===0&&vc.getX(i)===15){assert(Math.abs(d.getX(i)-1.7)<1e-5);far++}else if(vc.getY(i)===0&&vc.getX(i)===-7){assert(Math.abs(d.getX(i)-1.7)<1e-5);hidden++}
 ck('far current water with hidden bank and explored-only water both get cap',far===4&&hidden===4);
 ck('shore adds only existing scalar attrs, zero source geometry/index/group change',geometryFingerprint(wa.g)===before);
 const e=E.createR47WaterEvidence(),full=e.read(wet,wa.g,shore,water,{enabled:false});
 ck('exact full source group receipt is not screen admission',full.status==='R47_CURRENT_WATER_SOURCE_GROUP_UNCLIPPED'&&full.actualSubmittedCurrentWaterCells===3&&!full.actualUserVisibleWaterProven&&full.actualPhysicalDisplayMeasured===false);
 ck('one borrowed sampler/read only in qualified water draw receipt',full.configuredPhotoSampleNodes===1&&full.actualNoAddedDrawGeometryOrTerrainAuthority&&full.actualNoNewTextureAllocation);
 const fallback=e.read(wet,wa.g,shore,baseline,{enabled:false});
 ck('baseline material remains explicit fallback, no R47 claim',fallback.status==='CURRENT_WATER_BASELINE_FALLBACK'&&!fallback.configuredLazyR47Material);
 const mats=[new T.MeshStandardMaterial(),water,new T.MeshStandardMaterial(),new T.MeshStandardMaterial(),new T.MeshStandardMaterial(),new T.MeshStandardMaterial()];
 const mesh=new T.Mesh(wa.g,mats),cam=new T.OrthographicCamera(-2,2,2,-2,.1,50);cam.position.set(0,20,0);cam.up.set(0,0,-1);cam.lookAt(0,0,0);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 const cull=createR38GroundViewSubset(T,mesh),ground={knownCells:wa.d.knownCells,triangles:wa.d.triangles,nativeMapGeometry:{coordinateSpace:'square_xz'}};
 const subset=cull.afterUpdate(cam,true,ground);
 const cut=e.read(wet,wa.g,shore,water,subset),cutAgain=e.read(wet,wa.g,shore,water,subset);
 ck('actual existing R38 camera group compaction excludes far current water',subset.enabled&&cut.status==='R47_CURRENT_WATER_PADDED_CAMERA_SUBMISSION'&&cut.actualSubmittedCurrentWaterCells===2&&cut.actualSourceCurrentWaterCells===3&&cut.actualSubmittedShallowWaterVertices===shore.actualShallowWaterVertices);
 ck('cached exact group audit only same index/depth/fog identity',cutAgain.actualCachedExactGroupAudit===true);
 cam.position.set(60,20,60);cam.lookAt(60,0,60);cam.updateMatrixWorld(true);
 const off=cull.afterUpdate(cam,true,ground),notSubmitted=e.read(wet,wa.g,shore,water,off);
 ck('camera moved away retains source but no water submission, no pixel claim',off.enabled&&notSubmitted.status==='CURRENT_WATER_NOT_IN_SUBMITTED_GROUPS'&&notSubmitted.actualSubmittedCurrentWaterCells===0&&notSubmitted.actualUserVisibleWaterProven===false);
 cull.beforeNativeRebuild();ck('original native groups/index restored exactly',geometryFingerprint(wa.g)===before);
 // Force mismatched current authority for detached negative verification.
 const corrupt=packet([[0,0,2,false],[1,0,2,true],[-1,0,1,true],[2,0,3,true],[0,1,1,true],[15,0,2,true],[16,0,1,false],[-7,0,2,false]],3);
 const bad=e.read(corrupt,wa.g,shore,water,{enabled:false});
 ck('current-mask mismatch HOLD; no hidden water claim',bad.status==='HOLD_WATER_SCOPE'&&!bad.visualAdmission);
 ck('wrong native lineage held',e.read({...wet,lineage:2},wa.g,shore,water,{enabled:false}).status==='HOLD_WATER_SCOPE');
 for(const m of [...mats,baseline])m.dispose();da.g.dispose();wa.g.dispose();tex.dispose();
 console.log(JSON.stringify({pass:true,checks:checks.length,cases:checks,detachedSyntheticCounts:{dryCurrentWater:dryR.actualSourceCurrentWaterCells,fullCurrentWater:full.actualSourceCurrentWaterCells,fullShallowVertices:full.actualSubmittedShallowWaterVertices,paddedCameraSubmitted:cut.actualSubmittedCurrentWaterCells,offCameraSubmitted:notSubmitted.actualSubmittedCurrentWaterCells},scope:'exact vendored TSL graph construction and actual existing R21/R38 algorithms on explicit synthetic validation cells only; no browser/GPU shader compile/native render/physical display or actual water-bearing gameplay; no generated screenshot'},null,2));
}finally{fs.rmSync(tmp,{recursive:true,force:true})}
