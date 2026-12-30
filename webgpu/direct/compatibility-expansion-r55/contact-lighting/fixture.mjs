import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
const here=path.dirname(fileURLToPath(import.meta.url)),root='/tmp/vc-r54-parallel-private',rt=root+'/runtime';
const hash=b=>createHash('sha256').update(b).digest('hex'),imp=p=>import(pathToFileURL(p).href);
const T=await imp(root+'/vendor/three/build/three.module.js');
const {buildExactHallGeometry}=await imp(rt+'/compatibility-parallel-warden-hall-r53.mjs');
const {physicalCenter,cellIndex}=await imp(rt+'/actual-topology.mjs');
const {buildR20KnownGeometry}=await imp(rt+'/compatibility-r20-native-ground-cache.mjs');
const {createSixContactGrade}=await imp(rt+'/compatibility-parallel-contact-r47-art.mjs');
const {projectStaticCast,sampleStaticCast,r55CastLimits}=await imp(here+'/parallel-projected-static-shadow-r55.mjs');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'r55-light-fixture-'));
try{
 for(const f of ['compatibility-parallel-contact-r55.mjs','parallel-projected-static-shadow-r55.mjs'])fs.copyFileSync(here+'/'+f,tmp+'/'+f);
 for(const f of ['compatibility-parallel-contact-r47-art.mjs','compatibility-parallel-resource-pigment-r47-art.mjs'])fs.symlinkSync(rt+'/'+f,tmp+'/'+f);
 const {createSixDirectionalContactGrade}=await imp(tmp+'/compatibility-parallel-contact-r55.mjs');
 const raw=fs.readFileSync('/tmp/vc-r54-parallel-hq-smoke/receipt.json'),layoutBytes=fs.readFileSync('/tmp/vc-r46-native-route-proof/project/candidate-layout.json'),sourceBytes=fs.readFileSync(rt+'/original-warden-great-hall-geometry-bartizan.mjs');
 const pins={raw:'04229b774b1d001a2671c7454d10659d491e60c4a74eab2100c9a7b67db76abf',layout:'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557',source:'5ea0054dafa7f3de80757499161b4851578ccc9eab8ce7e165a59b9fe05bb40c'};
 assert.equal(hash(raw),pins.raw);assert.equal(hash(layoutBytes),pins.layout);assert.equal(hash(sourceBytes),pins.source);
 const receipt=JSON.parse(raw),layout=JSON.parse(layoutBytes),r=receipt.preview_before.presentation.renderer.rendered.find(x=>x.id==='keep:0');
 assert.equal(r.triangles,4158);assert.equal(r.assetSha,pins.source);assert.equal(r.actualR53ExistingWardenHall.actualCurrentNativeFit.maskCells,60);
 const t=buildExactHallGeometry(T),node=t.wrapper;node.position.fromArray(r.actualWorld);node.rotation.y=r.actualYaw;node.updateWorldMatrix(true,true);
 const checks={},check=(k,v)=>{assert.ok(v,k);checks[k]=true;};
 const start=performance.now(),cast=projectStaticCast(node,r),cpu=performance.now()-start;
 check('exact actual R54 authored hall source triangles and transform',cast.ok&&cast.triangles===4158&&cast.sourceSha===r.assetSha&&cast.actualMeshCount===7);
 check('bounded local source silhouette and raster caps',cast.actualRasterBytes===cast.w*cast.h*4&&cast.w<=r55CastLimits.maxSide&&cast.h<=r55CastLimits.maxSide&&cast.actualRasterPixelTests<=r55CastLimits.maxPixelTests&&cast.actualRasterCoverageSamples>0&&cast.actualProjectedNondegenerateTriangles>3800);
 // Show directional extension beyond actual world AABB, not a circle
 // centered on an arbitrary native cell. No image/render here.
 const B=new T.Box3().setFromObject(node,true);
 let far=0,forward=0,backward=0,coverage=0;
 for(let j=0;j<cast.h;j++)for(let i=0;i<cast.w;i++){const x=cast.x0+(i+.5)*cast.step,z=cast.z0+(j+.5)*cast.step,v=sampleStaticCast(x,z,cast);if(v>.1){coverage++;if(x>B.max.x+.35||z<B.min.z-.35)forward++;if(x<B.min.x-.6||z>B.max.z+.6)backward++;far=Math.max(far,x-B.max.x,B.min.z-z);}}
 check('actual directed triangle silhouette extends away from physical sun',forward>20&&far>1&&forward>backward*4);
 check('physical source triangle closure rejects mismatched receipt',!projectStaticCast(node,{...r,triangles:r.triangles+1}).ok);
 const fake=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshStandardMaterial({alphaTest:.5}));
 fake.rotation.x=-Math.PI/2;fake.position.y=2;fake.updateWorldMatrix(true,true);
 const canopy=projectStaticCast(fake,{id:'stock:99',key:'stock:1',triangles:2,assetSha:'synthetic-test'});check('alpha-cutout is lighter explicit approximation',canopy.ok&&canopy.actualCutoutOrTranslucentTriangles===2&&Math.max(...canopy.samples)<=.46+1e-6);
 // Source-derived exact six-player 60-cell keep mask; fog fixture is explicitly
 // synthetic, local current subset around this real pose, not runtime evidence.
 const seat=layout.seats.find(x=>x.seat===0),mask=layout.keep_local_cells.map(([q,z])=>[q+seat.keep[0],z+seat.keep[1]]),masks=new Map([['keep:0',mask]]);
 check('actual keep world matches exact source native cell',mask.length===60&&physicalCenter({hex:true,cell_m:.85},...seat.keep).every((x,i)=>Math.abs(x-r.actualWorld[i*2])<1e-5));
 function terrain(fog=false){
  const t={hex:true,width:337,radius:168,cell_m:.85,current:new Uint8Array(337*337),known:new Uint8Array(337*337),explored:new Uint8Array(337*337),knownCells:0,currentCells:0},inside=new Set(mask.map(c=>c.join(',')));
  for(let q=seat.keep[0]-18;q<=seat.keep[0]+18;q++)for(let z=seat.keep[1]-18;z<=seat.keep[1]+18;z++){
   const i=cellIndex(t,q,z);if(i<0)continue;const [x,y]=physicalCenter(t,q,z),s=sampleStaticCast(x,y,cast),isMask=inside.has([q,z].join(','));
   // Split projected outside-mask road-side land into current, remembered,
   // one unknown slice, and water. Keep exact occupied cells always current.
   let unknown=fog&&!isMask&&s>.08&&((q+z)%4+4)%4===0,remember=fog&&!isMask&&s>.08&&((q+z)%4+4)%4===1,water=fog&&!isMask&&s>.08&&((q+z)%4+4)%4===2;
   if(unknown)continue;
   t.known[i]=water?2:1;t.explored[i]=1;t.current[i]=remember?0:1;t.knownCells++;t.currentCells+=t.current[i];
  }
  for(const c of mask){const i=cellIndex(t,...c);assert.equal(t.current[i],1);}
  return t;
 }
 function geometry(te){
  const g=buildR20KnownGeometry(te),G=new T.BufferGeometry();
  for(const [key,array,dim] of [['position',g.position,3],['normal',g.normal,3],['uv',g.uv,2],['vcCell',g.vcCell,2]])G.setAttribute(key,new T.BufferAttribute(array,dim));
  const col=new Float32Array(g.position.length);for(let i=0;i<col.length;i+=3){col[i]=.81+(i%11)*.013;col[i+1]=.92+(i%9)*.02;col[i+2]=.72+(i%3)*.01;}G.setAttribute('color',new T.BufferAttribute(col,3));G.setIndex(new T.BufferAttribute(g.index,1));for(const gr of g.groups)G.addGroup(gr.start,gr.count,gr.materialIndex);return G;
 }
 const nativeRow={id:0,alive:true,world:r.actualWorld,yaw:r.actualYaw,cell:seat.keep,team:0};
 const plan=te=>({active:true,session:1,proof:{profile:'vc-r46-parallel-fronts-six/1',currentOnlyEntities:true},terrain:te,masks,rows:{keeps:[nativeRow],sites:[],stocks:[]}});
 const te=terrain(false),g=geometry(te),baseline=geometry(te),base=Float32Array.from(g.attributes.color.array),hashGeometry=g=>Object.fromEntries(['position','normal','uv','vcCell'].map(k=>[k,hash(Buffer.from(g.attributes[k].array.buffer))]).concat([['index',hash(Buffer.from(g.index.array.buffer))],['groups',hash(JSON.stringify(g.groups))]]));
 const geoBefore=hashGeometry(g),fogBefore=hash(Buffer.concat([Buffer.from(te.current),Buffer.from(te.explored),Buffer.from(te.known)])),live=new Map([['keep:0',{node}]]),q=createSixDirectionalContactGrade(T,{software:true}),old=createSixContactGrade(T);
 const a=plan(te),x=q.apply(a,g,[r],live),y=old.apply(a,baseline,[r],live),z=x.actualR55StaticDirectionalShade;
 check('real source admitted current projection with no drawing additions',z.actualAdmittedCasterIds.join(',')==='keep:0'&&z.actualProjectedShadeVertices>0&&z.actualProjectedCasterSources[0].triangles===4158&&z.addedTriangles===0&&z.addedDrawCalls===0&&z.addedSamplers===0);
 check('R53 source terrain arrays/index UV groups and native fog unchanged',JSON.stringify(geoBefore)===JSON.stringify(hashGeometry(g))&&fogBefore===hash(Buffer.concat([Buffer.from(te.current),Buffer.from(te.explored),Buffer.from(te.known)])));
 let intensified=0,retained=0;
 for(let i=0;i<g.attributes.color.array.length;i++){const u=g.attributes.color.array[i],v=baseline.attributes.color.array[i];assert.ok(u<=v+1e-7);if(u<v-1e-6)intensified++;else retained++;}
 check('new real directional shadow extends beyond previous radial shade preserving base',intensified>100&&retained>100&&z.deepestProjectedLinearAttenuation>y.deepestLinearPigmentAttenuation);
 const after=hash(Buffer.from(g.attributes.color.array.buffer));
 const cached=q.apply(a,g,[r],live);check('same exact current source and geometry cached without accumulation',cached.cacheHit&&cached.actualR55StaticDirectionalShade.actualNewCastScansThisApply===0&&after===hash(Buffer.from(g.attributes.color.array.buffer)));
 const te2=terrain(true),g2=geometry(te2),b2=Float32Array.from(g2.attributes.color.array),a2=plan(te2),rm=q.apply(a2,g2,[r],live),c2=g2.attributes.color.array,cells=g2.attributes.vcCell;
 let remember=0,water=0,unknown=0,changed=0,syntheticUnknownCells=te.knownCells-te2.knownCells;
 for(let v=0;v<cells.count;v++){const ix=cellIndex(te2,cells.getX(v),cells.getY(v)),diff=[0,1,2].some(k=>Math.abs(c2[v*3+k]-b2[v*3+k])>1e-7);
  if(!te2.explored[ix])unknown++;
  if(!te2.current[ix]){remember++;assert.equal(diff,false);}else if(te2.known[ix]===2){water++;assert.equal(diff,false);}else if(diff)changed++;
 }
 check('no projected shade leaks to any remembered or water fan or unknown geometry',remember>0&&water>0&&syntheticUnknownCells>0&&unknown===0&&changed>0&&rm.actualR55StaticDirectionalShade.actualProjectedShadeVertices>0);
 const g3=geometry(te),b3=Float32Array.from(g3.attributes.color.array);
 let bad=plan(te);bad={...bad,rows:{keeps:[{...nativeRow,alive:false}],sites:[],stocks:[]}};
 const excluded=q.apply(bad,g3,[r],live);check('unmatched native actual visible caster rejected by directional authority',excluded.actualR55StaticDirectionalShade.actualAdmittedCasterIds.length===0);
 const removed=q.apply(a,g3,[],new Map());check('removed casters restore exactly original meadow/road base',removed.actualR55StaticDirectionalShade.actualProjectedShadeVertices===0&&Buffer.from(g3.attributes.color.array.buffer).equals(Buffer.from(b3.buffer)));
 const ghw=geometry(te),hw=createSixDirectionalContactGrade(T,{software:false}),h=hw.apply(a,ghw,[r],live);
 check('hardware/unknown path retains exact R47 source tint and no new cast work',!h.actualR55StaticDirectionalShade&&Buffer.from(ghw.attributes.color.array.buffer).equals(Buffer.from(baseline.attributes.color.array.buffer)));
 const res={pass:true,checks,total:Object.keys(checks).length,scope:'Actual pinned R54 receipt and 4158-triangle authored source geometry at exact native keep pose; source-derived keep mask; synthetic fog/current subset and material alpha fixture; no browser, GPU shadow, screenshot, hardware performance or deploy',pins,sourceRaster:{...Object.fromEntries(Object.entries(cast).filter(([k])=>k!=='samples')),sampleCPUmsSingleProjection:cpu,actualAwayFromSunSamples:forward,oppositeBeyondBoundsSamples:backward,maxExtensionBeyondSourceBoundsM:far,projectedSamplesAbovePoint1:coverage},nativeFanProof:{actualFixtureKnown:te.knownCells,actualFixtureCurrent:te.currentCells,projectedShadeVertices:z.actualProjectedShadeVertices,intensifiedColorComponents:intensified,retainedColorComponents:retained,baselineDepth:y.deepestLinearPigmentAttenuation,newProjectedDepth:z.deepestProjectedLinearAttenuation,rememberedFanVerticesUnchanged:remember,waterFanVerticesUnchanged:water,syntheticUnknownCellsWithNoFan:syntheticUnknownCells,unknownFanVertices:unknown,changedCurrentLandVertices:changed}};
 fs.writeFileSync(here+'/fixture-result.json',JSON.stringify(res,null,2)+'\n');console.log(JSON.stringify(res));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
