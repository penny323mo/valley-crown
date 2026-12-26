from pathlib import Path
import sys,hashlib
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes();assert H(b)=='c1df1b2a9d0db9ff4b11c326da4cf70409bdb88a62fc44e3843f78777a13d5f8';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('candidateFile,boundaryFile,packetFile','understoryFile,packetFile')
R('candidate=R(candidateFile),boundary=R(boundaryFile)','understory=R(understoryFile)')
R("A.equal(H(R(overlayReceipt)),'89f261421257ee36ba8115bb155a1e29c8b5d0ceee944a4a2dfb3fd0b97e7be7');","A.equal(H(R(overlayReceipt)),'4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e');")
R("A.equal(H(candidate),'df24f3cd93e118bec1fcdb3c46c71d89be9ffe49308d6355610dc27989edcdce');A.equal(H(boundary),'354d82c052efaf8b743dcf44acb1d89819ca4fda68fcea413404960d5b87f1f1');","A.equal(H(understory),'994b717f4103b5b7d647d4daa8f092839d060ddff261a31da3bf1392e387e93d');")
R("schema:'vc-count-current-physical-connected-road-frozen-native-ab/1'","schema:'vc-count-current-native-understory-frozen-ab/1'")
R('candidate_sha256:H(candidate),boundary_source_sha256:H(boundary),','candidate_sha256:H(understory),')
a=s.index('const baselineScene=');b=s.index('const server=',a)
s=s[:a]+"""const baselineScene=R(path.join(overlay,'runtime/dynamic-battle-scene-count-safe.mjs'));A.equal(H(baselineScene),'fd560a10376113302d4b0a03b9d1c39b33739ade227774037b8ae45f0b0eaf3c');
let sceneText=baselineScene.toString();
function repl(a,b){A.equal(sceneText.split(a).length,2,a);sceneText=sceneText.replace(a,b);}
repl('if(newTerrain)mats[0]=newTerrain.material;','if(newTerrain)mats[0]=newTerrain.material;const understory=countAwarePilots?.createUnderstory?.({renderer,scene,mapCount})??null;let understoryArt=null;');
repl('function holdCountAware(reason){','function holdCountAware(reason){understory?.hide();');
repl('art=pilot.sync(s);woodsArt=woods.sync(s);','understoryArt=understory?.update(s,terrainArt)??null;if(understory&&understoryArt.status!=="PRIVATE_ACTUAL_CURRENT_COUNT_UNDERSTORY")return holdCountAware(understoryArt.error??understoryArt.status);art=pilot.sync(s);woodsArt=woods.sync(s);');
repl('currentTerrainArt:terrainArt,lighting,','currentTerrainArt:terrainArt,currentUnderstoryArt:understoryArt,lighting,');
repl('dispose(){nonwood?.dispose();','dispose(){understory?.dispose();nonwood?.dispose();');
const sceneCandidate=Buffer.from(sceneText);rec.derived_scene_sha256=H(sceneCandidate);
"""+s[b:]
R("else if(f==='runtime/current-terrain-pbr-count-organic-candidate.mjs')b=candidate;else if(f==='runtime/current-physical-connected-road-continuity.mjs')b=boundary;","else if(f==='runtime/current-count-understory.mjs')b=understory;")
R("await import(arm==='new'?'/runtime/dynamic-battle-scene-count-road-candidate.mjs':'/runtime/dynamic-battle-scene-count-safe.mjs')","await import('/runtime/dynamic-battle-scene-count-road-candidate.mjs')")
R("w=await import('/runtime/current-woods-pilot-count.mjs');","w=await import('/runtime/current-woods-pilot-count-mature.mjs'),r=await import('/runtime/current-terrain-pbr-count-connected.mjs'),u=await import('/runtime/current-count-understory.mjs');")
R('createWoods:w.createCurrentWoodsPilot','createWoods:o=>w.createCurrentWoodsPilot({...o,composition:"mature-five-canopy"}),createTerrain:r.createCurrentTerrainPbrR199,createUnderstory:arm==="new"?u.createCountUnderstory:null')
R("let independentlyRebuiltRoadBoundary=null;if(arm==='new')","let independentlyRebuiltRoadBoundary=null;if(true)")
a=s.index('same(ee[0].currentWoodsArt');b=s.index('const im=',a)
s=s[:a]+"""same(ee[0].currentWoodsArt,ee[1].currentWoodsArt);A(ee[0].currentWoodsArt.matureFiveCanopy&&!ee[0].currentWoodsArt.budgetFallback&&ee[0].currentWoodsArt.rendered.length===6);
same(ee[0].currentTerrainArt,ee[1].currentTerrainArt);A(ee[0].actualNewOrganicRoadCountArt&&ee[1].actualNewOrganicRoadCountArt);same(old.independentlyRebuiltRoadBoundary,neu.independentlyRebuiltRoadBoundary);A.equal(old.independentlyRebuiltRoadBoundary.sha256,{2:'1717e8770997924d8e6f73d0be5d4be90858622c18477930518f1468bf23b7ff',6:'b7b5e106bff43fd99d1cd5729155d780e66d9e34cc9334456585a45866e602ff'}[count]);
A.equal(ee[0].currentUnderstoryArt,null);const u=ee[1].currentUnderstoryArt;A.equal(u.status,'PRIVATE_ACTUAL_CURRENT_COUNT_UNDERSTORY');same([u.eligible,u.roadCells,u.woodCells,u.blockedCells,u.instances,u.shoulder,u.woodland,u.verticesTested,u.triangles],count===2?[1558,263,150,331,291,79,66,18333,13095]:[2456,240,342,680,403,102,62,25389,18135]);A(u.physicalAllVerticesInsideCurrentOwnCell&&u.noResourceOrTerrainChanges&&u.decorativeNeverPickable&&!u.castShadow&&u.receiveShadow&&u.drawBatches===1);A.equal(u.actualPlans.length,u.instances);
rec.geometry={oldDraws:ee[0].draws,newDraws:ee[1].draws,exact_terrain_triangles:ee[0].terrain.triangles,actualUnderstoryTriangles:u.triangles};A.equal(ee[1].draws,ee[0].draws+1);
"""+s[b:]
a=s.index('const actual=JSON.parse(packet.toString())');b=s.index('A(!rec.errors.length);rec.complete=true;',a)
s=s[:a]+"""const actual=JSON.parse(packet.toString()),ta=actual.terrain_art_current,[ox,oz]=ta.origin,[w,h]=ta.size,a=Buffer.from(ta.authority_b64,'base64'),bitmap=new Uint8Array(844*390),ids=new Set(),blocked=new Set([...actual.stock_art_current.rows,...actual.nonwood_stock_art_current.rows,...actual.settlement_authority.rows].flatMap(x=>x.cells.map(c=>c.join(','))));for(const row of actual.sites)for(const c of row.footprint)blocked.add(c.join(','));
for(const p of u.actualPlans){const [q,r]=p.cell,key=q+','+r,i=((r-oz)*w+q-ox)*4;A(q>=ox&&q<ox+w&&r>=oz&&r<oz+h&&!ids.has(key)&&!blocked.has(key));ids.add(key);same([...a.subarray(i,i+4)],[255,0,0,0]);const pts=[];for(const x of [-.31,.31])for(const z of [-.31,.31])for(const y of [0,.43])pts.push(project([p.world[0]+x,p.world[1]+y,p.world[2]+z]));const l=Math.max(0,Math.floor(Math.min(...pts.map(v=>v[0])))-2),rr=Math.min(844,Math.ceil(Math.max(...pts.map(v=>v[0])))+2),t=Math.max(0,Math.floor(Math.min(...pts.map(v=>v[1])))-2),bb=Math.min(390,Math.ceil(Math.max(...pts.map(v=>v[1])))+2);for(let y=t;y<bb;y++)for(let x=l;x<rr;x++)bitmap[y*844+x]=1;}
let changed=0,inside=0,outside=0,nonblank=[new Set(),new Set()];for(let i=0;i<im[0].data.length;i+=4){for(let j=0;j<2;j++){const a=im[j].data;nonblank[j].add((a[i]>>4)*256+(a[i+1]>>4)*16+(a[i+2]>>4));}if([0,1,2].some(k=>Math.abs(im[0].data[i+k]-im[1].data[i+k])>12)){changed++;if(bitmap[i/4])inside++;else outside++;}}rec.pixel={changedOver12:changed,inside,outside,palette:nonblank.map(s=>s.size),exact_current_cells:ids.size,roi_mask_sha256:H(Buffer.from(bitmap)),roiPixels:bitmap.reduce((a,b)=>a+b,0)};A(inside>=350&&outside<=Math.max(30,Math.ceil(changed*.02))&&changed<844*390*.20&&nonblank.every(x=>x.size>60));
"""+s[b:]
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
