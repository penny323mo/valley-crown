import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import path from 'node:path';import os from 'node:os';import {pathToFileURL,fileURLToPath} from 'node:url';import {performance} from 'node:perf_hooks';
const root=path.dirname(fileURLToPath(import.meta.url));
const [base,layoutFile,nativeProofFile]=process.argv.slice(2);const deps=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r53-parallel-terrain-fixture-'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),sha=p=>hash(fs.readFileSync(p)),imp=p=>import(pathToFileURL(path.join(base,'runtime',p)).href),same=(a,b,e=2e-5)=>a.length===b.length&&a.every((v,i)=>Math.abs(v-b[i])<=e);
const digestArray=a=>hash(Buffer.from(a.buffer,a.byteOffset,a.byteLength)),nr=168,w=337,sz=w*w,area=(c,r)=>{const rows=[];for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++)if(Math.max(Math.abs(x),Math.abs(y),Math.abs(x+y))<=r)rows.push([x+c[0],y+c[1]]);return rows;};
const bytes=a=>Buffer.from(a).toString('base64'),dist=c=>Math.max(Math.abs(c[0]),Math.abs(c[1]),Math.abs(c[0]+c[1])),idx=c=>(c[1]+nr)*w+c[0]+nr;
const selected=Object.create(null);const tests={};function test(k,f){f();tests[k]=true;}function throws(f){assert.throws(f,/HOLD/);}
try{
 for(const f of ['actual-topology.mjs','compatibility-parallel-authority-r46.mjs'])fs.symlinkSync(path.join(base,'runtime',f),path.join(deps,f));
 fs.copyFileSync(path.join(root,'parallel-ground-r53.mjs'),path.join(deps,'parallel-ground-r53.mjs'));
 const {createSixAuthority,sixGroundBuffers,SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL}=await imp('compatibility-parallel-authority-r46.mjs');
 const {sixGroundPigments}=await imp('compatibility-six-art-r41.mjs'),{gradeParallelGround}=await imp('parallel-ground-r46.mjs');
 const {gradeParallelGroundR53,groundUvR53,exactRoadWeightsR53,createParallelGroundAppearanceCacheR53}=await import(pathToFileURL(path.join(deps,'parallel-ground-r53.mjs')).href);
 const layout=JSON.parse(fs.readFileSync(layoutFile)),manifestFile=path.join(base,'parallel-pilot-manifest-r46.json'),manifest=JSON.parse(fs.readFileSync(manifestFile));
 test('source_layout_manifest_native_proof_exact',()=>{
  assert.equal(sha(layoutFile),'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557');assert.equal(sha(nativeProofFile),'c34df2b4d426beef6891296dcde611f25e5336ab09fefd0768b8d29797328f5a');
  assert.equal(sha(manifestFile),'2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3');
  assert.equal(layout.schema,SIX_GEOMETRY);assert.equal(layout.model_identity,SIX_MODEL);assert.equal(manifest.pack.sha256,'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b');
 });
 const cur=new Uint8Array(sz),explored=new Uint8Array(sz),known=new Uint8Array(sz),road=new Uint8Array(sz),arteries=new Set(),ridges=new Set(layout.terrain_ridge_cells.map(idx));
 for(let r=-nr;r<=nr;r++)for(let q=-nr;q<=nr;q++)if(dist([q,r])>=nr)known[idx([q,r])]=255;
 // Source's exact artery geometry: native GDScript reserves axial radius-one
 // around each point of all six seat authored paths. This is the same source
 // rule, NOT a captured native packet/fog state from the browser.
 for(const seat of layout.seats)for(const route of seat.routes)for(const c of route)for(const cell of area(c,1)){assert(dist(cell)<nr);arteries.add(idx(cell));}
 // Deliberately synthetic current/explored areas at three actual seat origins
 // and one actual authored ridge. Current subset narrower than explored.
 const region=[...layout.seats.slice(0,3).map(s=>({c:s.keep,n:31,e:34})),{c:layout.terrain_ridge_cells[0],n:4,e:8}];
 for(const x of region)for(const c of area(x.c,x.e)){if(dist(c)>=nr)continue;const i=idx(c);explored[i]=1;known[i]=ridges.has(i)?3:1;if(dist([c[0]-x.c[0],c[1]-x.c[1]])<=x.n)cur[i]=1;}
 for(const i of arteries)if(cur[i]&&known[i]===1)road[i]=1;
 function wire(C=cur,E=explored,K=known,R=road){
  return {schema:'vc-crossroads-render/1',active:true,session:1,sequence:1,lineage:46,seat:0,tick:1,paused:false,input_allowed:true,winner:-1,
   six_authority:{profile:SIX_PROFILE,native_direct_scene:true,native_current_only_art:true,host_native_draw_lease:false,count:6,geometry:SIX_GEOMETRY,model:SIX_MODEL,save_mode:'fresh_only_codec_unqualified',coordinate_space:'axial_qr',cell_basis_world_xz:[[.85,0],[.425,.85*Math.sqrt(3)/2]]},
   terrain:{hex:true,radius:nr,width:w,cell_m:.85,current_b64:bytes(C),explored_b64:bytes(E),known_terrain_b64:bytes(K)},
   view:{logical_rect:[0,0,1168,540],position:[0,50,0],focus:[0,0,0],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:31,keep_aspect:1,near:.05,far:360},
   actors:[],sites:[],stocks:[],keeps:[],flags:[],hud:{bank:[0,0,0],selected:[]},
   settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true,rows:[],road_current_b64:bytes(R),road_encoding:{none_or_not_current:0,actual_current_reserved_artery:1}}};
 }
 const a=createSixAuthority().validate(wire()),g=sixGroundBuffers(a),baseColors=sixGroundPigments(a,g);
 const baselineG=sixGroundBuffers(a),old=gradeParallelGround(a,baselineG,sixGroundPigments(a,baselineG));
 const source={position:digestArray(g.position),normal:digestArray(g.normal),index:digestArray(g.index),vcCell:digestArray(g.vcCell),groups:JSON.stringify(g.groups),road:digestArray(a.road.bytes),current:digestArray(a.terrain.current),known:digestArray(a.terrain.known),explored:digestArray(a.terrain.explored)};
 const oldUv=digestArray(g.uv),t0=performance.now(),art=gradeParallelGroundR53(a,g,baseColors),elapsedMs=performance.now()-t0,r=art.receipt.actualR53ParallelGround;
 const neutralWire=wire(cur,explored,known,new Uint8Array(sz)),noRoadA=createSixAuthority().validate(neutralWire),gg=sixGroundBuffers(noRoadA),noRoad=gradeParallelGroundR53(noRoadA,gg,sixGroundPigments(noRoadA,gg));
 test('native_exact_fan_buffers_groups_and_authority_unchanged',()=>{
  for(const key of ['position','normal','index','vcCell'])assert.equal(digestArray(g[key]),source[key]);
  assert.equal(JSON.stringify(g.groups),source.groups);for(const key of ['current','known','explored'])assert.equal(digestArray(a.terrain[key]),source[key]);assert.equal(digestArray(a.road.bytes),source.road);
  assert.equal(g.triangles,a.terrain.knownCells*6);assert.equal(r.addedTriangles,0);assert.equal(r.addedMaterialGroups,0);assert.equal(r.addedDrawCalls,0);assert.equal(r.addedSamplers,0);
  assert.notEqual(digestArray(g.uv),oldUv);
 });
 let boundary=0,interior=0,changedRoadVertices=0,nonRoadVertices=0,highlandVertices=0,maxBoundaryColorError=0;
 const verts=new Map();const coord=(x,z)=>Math.round(x*1e4)+','+Math.round(z*1e4);let sharedPairs=0,maxSeamColor=0,maxSeamUv=0,painted=0;
 for(let first=0;first<g.position.length/3;first+=7){
  const q=g.vcCell[first*2],z=g.vcCell[first*2+1],i=idx([q,z]),weights=exactRoadWeightsR53(a,q,z).weights;
  for(let k=0;k<7;k++){
   const v=first+k,at=v*3,uv=v*2,C=Array.from(art.colors.slice(at,at+3)),B=Array.from(noRoad.colors.slice(at,at+3)),UV=Array.from(g.uv.slice(uv,uv+2));
   if(known[i]===3){highlandVertices++;assert(same(C,Array.from(old.colors.slice(at,at+3)),1e-7));}
   if(road[i]===0){nonRoadVertices++;assert(same(C,B,1e-7));assert.equal(weights[k],0);}
   else if(weights[k]===0){boundary++;maxBoundaryColorError=Math.max(maxBoundaryColorError,...C.map((x,j)=>Math.abs(x-B[j])));assert(same(C,B,1e-7));}
   else {painted++;const delta=Math.max(...C.map((x,j)=>Math.abs(x-B[j])));if(delta>1e-4)changedRoadVertices++;if(weights[k]===1)interior++;}
   if(k!==0&&known[i]===1){
    const id=coord(g.position[at],g.position[at+2]),prev=verts.get(id);
    if(prev&&same(prev.pos,[g.position[at],g.position[at+2]],1e-4)){
     sharedPairs++;maxSeamColor=Math.max(maxSeamColor,...C.map((x,j)=>Math.abs(x-prev.C[j])));maxSeamUv=Math.max(maxSeamUv,...UV.map((x,j)=>Math.abs(x-prev.UV[j])));assert(same(C,prev.C));assert(same(UV,prev.UV));
    }else verts.set(id,{C,UV,pos:[g.position[at],g.position[at+2]]});
   }
  }
 }
 test('road_boundary_corners_exact_meadow_and_only_current_cells_painted',()=>{
  assert(a.road.count>0&&boundary>0&&interior>0&&nonRoadVertices>0&&highlandVertices>0);
  assert.equal(boundary,r.actualFeatheredBoundaryVertices);assert.equal(interior,r.actualSharedInteriorRoadVertices);
  assert.equal(maxBoundaryColorError,0);assert.equal(painted,changedRoadVertices);assert.equal(r.currentRoadVertices,a.road.count*7);
  assert.equal(digestArray(g.uv),digestArray(gg.uv));
 });
 test('shared_same_plain_world_corner_uv_and_color_no_road_seam',()=>{assert(sharedPairs>1000);assert(maxSeamColor<2e-5&&maxSeamUv<2e-5);});
 test('previous_actual_highland_pigment_retained',()=>{assert.equal(highlandVertices,a.road.highlands*7);assert.equal(art.receipt.actualR46ParallelGround.currentBlockedHighlandVertices,a.road.currentHighlands*7);});
 test('hidden_or_nonplain_road_rejected_and_wrong_profile_held',()=>{
  const hidden=[...arteries].find(i=>explored[i]&&!cur[i]&&known[i]===1);assert(Number.isInteger(hidden));
  const bad=road.slice();bad[hidden]=1;throws(()=>createSixAuthority().validate(wire(cur,explored,known,bad)));
  const f=sixGroundBuffers(a);throws(()=>gradeParallelGroundR53({...a,road:{...a.road,bytes:bad}},f,sixGroundPigments(a,f)));
  const q=sixGroundBuffers(a);throws(()=>gradeParallelGroundR53({...a,proof:{...a.proof,model:'wrong'}},q,sixGroundPigments(a,q)));
 });
 test('current_road_fog_removal_no_retained_old_pigment',()=>{
  const sample=road.findIndex(v=>v===1);assert(sample!==-1);const c=cur.slice(),B=road.slice();c[sample]=0;B[sample]=0;
  const a2=createSixAuthority().validate(wire(c,explored,known,B)),g2=sixGroundBuffers(a2),p=gradeParallelGroundR53(a2,g2,sixGroundPigments(a2,g2));
  const first=g2.vcCell.findIndex((v,i)=>i%2===0&&idx([v,g2.vcCell[i+1]])===sample)/2;assert(first>=0);assert(same(Array.from(p.colors.slice(first*3,first*3+21)),Array.from(noRoad.colors.slice(first*3,first*3+21)),1e-7));
  assert.equal(p.receipt.actualR53ParallelGround.actualCurrentRoadCells,a.road.count-1);
 });
 test('synthetic_water_branch_unmodified_nonroad',()=>{
  // Separate artificial unit case to qualify branch only, not source map water.
  const i=known.findIndex((v,i)=>v===1&&cur[i]&&!road[i]),K=known.slice();assert(i>=0);K[i]=2;const aw=createSixAuthority().validate(wire(cur,explored,K,road)),gw=sixGroundBuffers(aw),b=sixGroundPigments(aw,gw),col=b.colors.slice(),uv=gw.uv.slice();
  const artw=gradeParallelGroundR53(aw,gw,b);const first=gw.vcCell.findIndex((v,j)=>j%2===0&&idx([v,gw.vcCell[j+1]])===i)/2;assert(first>=0);
  assert.deepEqual(artw.colors.slice(first*3,first*3+21),col.slice(first*3,first*3+21));assert.deepEqual(gw.uv.slice(first*2,first*2+14),uv.slice(first*2,first*2+14));
 });
 const cache=createParallelGroundAppearanceCacheR53(),cg=sixGroundBuffers(a),cp=sixGroundPigments(a,cg),ca0=performance.now(),coldCacheArt=gradeParallelGroundR53(a,cg,cp,cache),coldCacheMs=performance.now()-ca0;
 const warmG=sixGroundBuffers(a),warmBase=sixGroundPigments(a,warmG),ca1=performance.now(),warmCacheArt=gradeParallelGroundR53(a,warmG,warmBase,cache),warmCacheMs=performance.now()-ca1;
 test('appearance_cache_bounded_exact_and_pure_across_road_change',()=>{
  const C=coldCacheArt.receipt.actualR53ParallelGround.appearanceCache,W=warmCacheArt.receipt.actualR53ParallelGround.appearanceCache;
  assert.equal(C.newAppearanceCells,a.terrain.knownCells);assert.equal(C.cachedAppearanceHits,0);
  assert.equal(W.cachedAppearanceHits,a.terrain.knownCells);assert.equal(W.newAppearanceCells,0);assert.equal(W.uncachedAppearanceCells,0);
  assert(W.allocatedBytes<=W.maximumBytes&&W.maximumBytes<2200000);
  for(const [G,A] of [[cg,coldCacheArt],[warmG,warmCacheArt]]){assert.equal(digestArray(G.uv),digestArray(g.uv));assert.equal(digestArray(A.colors),digestArray(art.colors));}
  const sample=road.findIndex(x=>x===1),c=cur.slice(),B=road.slice();c[sample]=0;B[sample]=0;
  const a2=createSixAuthority().validate(wire(c,explored,known,B)),g2=sixGroundBuffers(a2),p=gradeParallelGroundR53(a2,g2,sixGroundPigments(a2,g2),cache);
  const first=g2.vcCell.findIndex((v,i)=>i%2===0&&idx([v,g2.vcCell[i+1]])===sample)/2;assert(first>=0);
  assert(same(Array.from(p.colors.slice(first*3,first*3+21)),Array.from(noRoad.colors.slice(first*3,first*3+21)),1e-7));
  assert.equal(p.receipt.actualR53ParallelGround.appearanceCache.cachedAppearanceHits,a2.terrain.knownCells);
  // Capacity fallback and session clearance without another full fan run.
  const small=createParallelGroundAppearanceCacheR53(2);
  for(let i=0;i<3;i++){const c=small.prepare(1,i,g.position,i*7);assert.equal(c.offset<0,i===2);}
  assert.equal(small.read().cachedCells,2);assert.equal(small.prepare(1,0,g.position,0).reused,true);
  small.clear();assert.equal(small.read().cachedCells,0);assert.equal(small.prepare(2,0,g.position,0).reused,false);
 });
 const phase=[];let minDet=Infinity,maxDet=-Infinity;const eps=.001;
 for(let x=-120;x<=120;x+=7)for(let z=-120;z<=120;z+=11){
  const p=groundUvR53(x,z),U=groundUvR53(x+eps,z),V=groundUvR53(x,z+eps),Q=groundUvR53(x+3.125,z);
  const d=((U[0]-p[0])*(V[1]-p[1])-(U[1]-p[1])*(V[0]-p[0]))/(eps*eps);
  minDet=Math.min(minDet,d);maxDet=Math.max(maxDet,d);
  phase.push(Math.hypot(Q[0]-p[0]-Math.round(Q[0]-p[0]),Q[1]-p[1]-Math.round(Q[1]-p[1])));
 }
 test('bounded_continuous_photo_uv_no_fold_and_break_old_nominal_repeat',()=>{assert(minDet>0);assert(Math.min(...phase)>.12);assert(Math.max(...phase)-Math.min(...phase)>.08);});
 const out={schema:'vc-r53-parallel-ground-detached-fixture/1',scope:'Actual pinned source layout + radius-one authored artery rule, SYNTHETIC fog/native wire accepted by unchanged native-authority decoder, CPU buffer proof only. NOT actual browser/native readback, rendered pixel quality, FPS or deployment.',nativeProofSha256:sha(nativeProofFile),layoutSha256:sha(layoutFile),manifestSha256:sha(manifestFile),nativePackSha256:manifest.pack.sha256,checks:tests,passes:Object.keys(tests).length,pass:true,
  syntheticSourceDerived:{wholeSourceArteryCells:arteries.size,knownCells:a.terrain.knownCells,currentCells:a.terrain.currentCells,currentRoadCells:a.road.count,knownBlockedHighlandCells:a.road.highlands,currentBlockedHighlandCells:a.road.currentHighlands,vertices:g.position.length/3,triangles:g.triangles},
  sourceBufferProof:{maxBoundaryColorError,paintedRoadVertices:painted,changedRoadVertices,actualBoundaryFanCornerVertices:boundary,actualInteriorSharedFanCornerVertices:interior,nonRoadVertices,sharedPlainCornerPairs:sharedPairs,maxSeamColor,maxSeamUv,sampledJacobianDeterminant:[minDet,maxDet],sampledPreviousRepeatOffsetPhaseDistance:[Math.min(...phase),Math.max(...phase)]},gradeReceipt:r,detachedNodeGradeMs:Math.round(elapsedMs*1000)/1000,detachedCacheGradeMs:{cold:Math.round(coldCacheMs*1000)/1000,warm:Math.round(warmCacheMs*1000)/1000},warmAppearanceCache:warmCacheArt.receipt.actualR53ParallelGround.appearanceCache,performanceScope:'Single CPU source fixture timing, not actual browser rendering or phone performance'};
 fs.writeFileSync(path.join(root,'fixture-result.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify({passes:out.passes,syntheticSourceDerived:out.syntheticSourceDerived,sourceBufferProof:out.sourceBufferProof,detachedNodeGradeMs:out.detachedNodeGradeMs,detachedCacheGradeMs:out.detachedCacheGradeMs,warmAppearanceCache:out.warmAppearanceCache},null,2));
}finally{fs.rmSync(deps,{recursive:true,force:true});}
