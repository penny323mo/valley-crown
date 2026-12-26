from pathlib import Path
import sys,hashlib
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes();assert H(b)=='85cee23ab29dfd0f90e2679c7ebeb9a26622d194d2c9e99d47ca4ede3542e0a1';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('candidateFile,packetFile,','candidateFile,boundaryFile,packetFile,')
R('packet=R(packetFile),candidate=R(candidateFile);','packet=R(packetFile),candidate=R(candidateFile),boundary=R(boundaryFile);')
R("A.equal(H(candidate),'7fb0ae68e2a29f7493d0e9145d8f32c71faa5fa2a70fef815e6e8621bf2c3482');","A.equal(H(candidate),'df24f3cd93e118bec1fcdb3c46c71d89be9ffe49308d6355610dc27989edcdce');A.equal(H(boundary),'354d82c052efaf8b743dcf44acb1d89819ca4fda68fcea413404960d5b87f1f1');")
R('vc-count-current-organic-road-frozen-native-ab/1','vc-count-current-physical-connected-road-frozen-native-ab/1')
R('candidate_sha256:H(candidate),','candidate_sha256:H(candidate),boundary_source_sha256:H(boundary),')
R("actualNewOrganicRoadCountArt:terrainArt?.actualOrganicCountRoad===true","actualNewOrganicRoadCountArt:terrainArt?.actualConnectedRoadContinuity===true")
R("else if(f==='runtime/current-terrain-pbr-count-organic-candidate.mjs')b=candidate;","else if(f==='runtime/current-terrain-pbr-count-organic-candidate.mjs')b=candidate;else if(f==='runtime/current-physical-connected-road-continuity.mjs')b=boundary;")
R('const evidence=scene.sync(q,1000),gpu=await scene.firstFrameEvidence();window.__frozenScene=scene;','''const evidence=scene.sync(q,1000),gpu=await scene.firstFrameEvidence();window.__frozenScene=scene;
  let independentlyRebuiltRoadBoundary=null;if(arm==='new'){const U=await import('/runtime/current-terrain-authority.mjs'),V=await import('/runtime/current-physical-connected-road-continuity.mjs'),p=V.buildCurrentRoadContinuity(U.validateCountAwareArt(q,count)),h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',p.data)),x=>x.toString(16).padStart(2,'0')).join('');independentlyRebuiltRoadBoundary={bytes:p.data.length,sha256:h,receipt:p.receipt};}''')
R('return{evidence,gpu,health:scene.deviceHealth(),','return{evidence,gpu,independentlyRebuiltRoadBoundary,health:scene.deviceHealth(),')
R("for(const k of ['actualOrganicCountRoad','actualRoadReliefSameCellAnalytic','actualUnknownAndNonReservedUnchanged']){A.equal(newTerrain[k],true);delete newTerrain[k];}","""for(const k of ['actualConnectedRoadContinuity','actualRoadSourceGrainOriginal']){A.equal(newTerrain[k],true);delete newTerrain[k];}
const boundaryProof=neu.independentlyRebuiltRoadBoundary,roadProof=newTerrain.roadContinuity;A.equal(old.independentlyRebuiltRoadBoundary,null);same(boundaryProof.receipt,roadProof);A.equal(boundaryProof.bytes,602112);A.equal(boundaryProof.sha256,{2:'1717e8770997924d8e6f73d0be5d4be90858622c18477930518f1468bf23b7ff',6:'b7b5e106bff43fd99d1cd5729155d780e66d9e34cc9334456585a45866e602ff'}[count]);
same([roadProof.actual_admitted_native_road_cells,roadProof.actual_internal_shared_edges,roadProof.actual_shared_edges_nonzero,roadProof.actual_external_boundary_edges,roadProof.actual_shared_edge_samples_exact,roadProof.actual_exterior_zero_samples,roadProof.actual_max_edge_byte_delta],count===2?[258,424,418,184,7208,3128,0]:[101,230,229,146,3910,2482,0]);same(roadProof.actual_components,[count===2?258:101]);
A(roadProof.actual_source_current_only&&roadProof.actual_source_new_road_cells===0&&roadProof.actual_geometry_unchanged&&roadProof.actual_visibility_unchanged&&roadProof.actual_no_cross_cell_gpu_sampling);delete newTerrain.roadContinuity;""")
R("bitmap=new Uint8Array(844*390);","bitmap=new Uint8Array(844*390),grainMask=new Uint8Array(844*390);")
R('function covered(p,poly){','function covered(p,poly,margin=2.5){')
R('<=2.5**2)near=true;', '<=margin**2)near=true;')
R('for(let j=t;j<bb;j++)for(let i=l;i<rr;i++)if(covered([i+.5,j+.5],poly))bitmap[j*844+i]=1;','''const cp=project([X,0,Z]),grainPoly=poly.map(p=>[cp[0]+(p[0]-cp[0])*.60,cp[1]+(p[1]-cp[1])*.60]);
 for(let j=t;j<bb;j++)for(let i=l;i<rr;i++){if(covered([i+.5,j+.5],poly))bitmap[j*844+i]=1;if(covered([i+.5,j+.5],grainPoly,0))grainMask[j*844+i]=1;}
''')
R('let changed=0,inside=0,outside=0,roiPixels=0,nonblank=','let changed=0,inside=0,outside=0,edgeBandChanged=0,roiPixels=0,nonblank=')
R('if(hit)inside++;else outside++;','if(hit){inside++;if(!grainMask[y*844+x])edgeBandChanged++;}else outside++;')
R('rec.pixel={changedOver12:changed,','''const lum=(a,i)=>.2126*a[i*4]+.7152*a[i*4+1]+.0722*a[i*4+2];const grain=[0,0];let grainPixels=0;
for(let y=1;y<389;y++)for(let x=1;x<843;x++){const i=y*844+x,j=[i-845,i-844,i-843,i-1,i,i+1,i+843,i+844,i+845];if(!j.every(p=>grainMask[p]))continue;grainPixels++;for(let k=0;k<2;k++){const a=im[k].data,mu=j.reduce((n,p)=>n+lum(a,p),0)/9;grain[k]+=Math.abs(lum(a,i)-mu);}}
const grainMean=grain.map(v=>v/Math.max(1,grainPixels));const grainRatio=grainMean[1]/Math.max(.0001,grainMean[0]);rec.pixel={actual_cell_interior_grain_mask_sha256:H(Buffer.from(grainMask)),actual_cell_interior_grain_pixels:grainPixels,actual_cell_interior_grain_luma_mean:grainMean,actual_cell_interior_grain_ratio:grainRatio,actual_edge_band_changed_pixels:edgeBandChanged,changedOver12:changed,''')
R('A(inside>=150&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))&&nonblank.every(s=>s.size>60));','A(inside>=150&&edgeBandChanged>=Math.ceil(inside*.5)&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))&&nonblank.every(s=>s.size>60)&&grainPixels>=100&&grainRatio>=.82&&grainRatio<=1.4);')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
