from pathlib import Path
import sys,hashlib
p,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=p.read_bytes();assert H(b)=='c7fb4f520cfa6c78a62bf66d1fe11ef899210efd0c6303cfa7b476768e68a9b8';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('ridgeFile,packetFile,nativeReceiptFile','ridgeFile,candidateFile,edgeModuleFile,flatBaselineFile,packetFile,nativeReceiptFile')
R('ridge=R(ridgeFile),native=J(nativeReceiptFile)','ridge=R(ridgeFile),candidate=R(candidateFile),edgeModule=R(edgeModuleFile),flat=R(flatBaselineFile),native=J(nativeReceiptFile)')
R("A.equal(H(ridge),'c7601e060e4a978728127c68c2ca0e5fb32ec57a851be9c78315ffa1f06ac4bf');","""A.equal(H(ridge),'c7601e060e4a978728127c68c2ca0e5fb32ec57a851be9c78315ffa1f06ac4bf');
A.equal(H(candidate),'e691a17730adb156de245cdb9afdea185830b2397f97de52488f37391793188f');A.equal(H(edgeModule),'18308adc3d83a34e98faaa9029b7d766d0f63ec6f45116ed29dd446652c5a852');
A.equal(H(flat),{2:'59c9c0b980d41163eb07aa57336650b20c426aa0dfbfa607feac94eb3d8e20ad',6:'7413d7d3d4c484891363fe997dcab83789c00dce16eb5438b88fa94bd00aa32e'}[count]);""")
R("schema:'vc-current-native-ridge-scouted-frozen-webgpu-ab/1'","schema:'vc-current-native-ridge-scouted-frozen-webgpu-fog-edge-ab/1'")
R('candidate_sha256:H(ridge),','prior_exact_ridge_source_sha256:H(ridge),candidate_sha256:H(candidate),edge_module_sha256:H(edgeModule),prior_exact_flat_png_sha256:H(flat),')
R("else if(f==='runtime/current-native-ridge.mjs')b=ridge;","else if(f==='runtime/current-native-ridge.mjs')b=ridge;else if(f==='runtime/current-native-ridge-faded.mjs')b=candidate;else if(f==='runtime/current-native-ridge-physical-fog-edge.mjs')b=edgeModule;")
R("u=await import('/runtime/current-native-ridge.mjs');","u=await import(arm==='new'?'/runtime/current-native-ridge-faded.mjs':'/runtime/current-native-ridge.mjs');")
R('createRidge:arm==="new"?(o=>u.createActualNativeRidge({...o,assetBase:base+"native-ridge/",preparedSnapshot:q})):null','createRidge:o=>u.createActualNativeRidge({...o,assetBase:base+"native-ridge/",preparedSnapshot:q})')
a=s.index('A.equal(ee[0].currentRidgeArt,null);');b=s.index('const im=',a)
s=s[:a]+"""const oldR=ee[0].currentRidgeArt,newR={...ee[1].currentRidgeArt},edge=newR.physicalFogEdge;delete newR.physicalFogEdge;same(oldR,newR);A.equal(oldR.status,'PRIVATE_ACTUAL_CURRENT_NATIVE_RIDGE');const q=JSON.parse(packet),wire=q.native_ridge_art_current,corners=count===6?6:4;
same([oldR.currentCells.length,oldR.triangles,oldR.vertices,oldR.sourceRowSHA],[wire.current_cells,wire.current_cells*corners,wire.current_cells*(corners+1),wire.row_sha256]);A(oldR.allGeometryWithinOwnCurrentPhysicalNativeCell&&!oldR.castShadow&&oldR.sourceNoGeometryOrCollisionChanges);
same([edge.exactNativeTriangles,edge.opaqueInteriorTriangles,edge.physicalFogEdgeTriangles,edge.sourceBoundaryVertices,edge.actualSharedVertexDistancesExact],count===2?[276,144,132,35,187]:[402,156,246,53,234]);A(edge.actualSourceGeometryUnchanged&&edge.noHiddenGeometry&&edge.fadeInwardOnly&&edge.knownFadeM===1.68&&edge.currentFadeM===1.22);
rec.geometry={oldDraws:ee[0].draws,newDraws:ee[1].draws,exact_terrain_triangles:ee[0].terrain.triangles,actualRidgeTriangles:oldR.triangles,actualRidgePeak:oldR.actualPeak,edgeTriangles:edge.physicalFogEdgeTriangles};A.equal(ee[1].draws,ee[0].draws+1);
A.equal(old.png.sha256,{2:'3c5955f8ac0d75d24e1ed8cfc9a490ea813b0f6fdcbfe65bea582804a1ad73ec',6:'375009ef93bcc3c4fb97deb0c11ed67867156402dbb0037e5ced5eac06fc6267'}[count]);
"""+s[b:]
a=s.index('for(let i=0;i<r.length;i+=wire.stride)');b=s.index('A(!rec.errors.length);rec.complete=true;',a)
s=s[:a]+"""const nativePosition=[];for(let i=0;i<r.length;i+=wire.stride){const k=r.readUInt32LE(i);A(c[k]>0&&ex[k]>0&&!ids.has(k));ids.add(k);for(let j=0;j<corners+1;j++){const at=i+4+j*32;nativePosition.push(project([r.readFloatLE(at),r.readFloatLE(at+4),r.readFloatLE(at+8)]));}}A.equal(ids.size,wire.current_cells);
const distances=edge.edgeVertexDistances;A.equal(distances.length,nativePosition.length*2);for(const tri of edge.actualEdgeTriangleIndices){A(tri.length===3&&tri.every(j=>Number.isSafeInteger(j)&&j>=0&&j<nativePosition.length));A(tri.some(j=>distances[j*2]<1.68||distances[j*2+1]<1.22));const poly=tri.map(j=>nativePosition[j]),l=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[0])))-3),rr=Math.min(844,Math.ceil(Math.max(...poly.map(p=>p[0])))+3),t=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[1])))-3),bb=Math.min(390,Math.ceil(Math.max(...poly.map(p=>p[1])))+3);for(let y=t;y<bb;y++)for(let x=l;x<rr;x++)if(hit([x+.5,y+.5],poly))bitmap[y*844+x]=1;}
const flatImage=PNG.sync.read(flat);same([flatImage.width,flatImage.height],[844,390]);let changed=0,inside=0,outside=0,nonblank=[new Set(),new Set()],distance=[0,0];for(let i=0;i<im[0].data.length;i+=4){for(let j=0;j<2;j++){const a=im[j].data;nonblank[j].add((a[i]>>4)*256+(a[i+1]>>4)*16+(a[i+2]>>4));if(bitmap[i/4])for(let k=0;k<3;k++)distance[j]+=Math.abs(a[i+k]-flatImage.data[i+k]);}if([0,1,2].some(k=>Math.abs(im[0].data[i+k]-im[1].data[i+k])>12)){changed++;if(bitmap[i/4])inside++;else outside++;}}
const reduction=(distance[0]-distance[1])/Math.max(1,distance[0]);rec.pixel={changedOver12:changed,inside,outside,palette:nonblank.map(s=>s.size),exact_current_cells:ids.size,roi_mask_sha256:H(Buffer.from(bitmap)),roiPixels:bitmap.reduce((a,b)=>a+b,0),actual_edge_difference_to_prior_flat_baseline:distance,reduction};A(inside>=300&&outside<=Math.max(30,Math.ceil(changed*.02))&&reduction>=.05&&changed<844*390*.45&&nonblank.every(x=>x.size>40));
"""+s[b:]
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
