from pathlib import Path
import sys,hashlib
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes()
assert H(b)=='f598020d0c71101fd2db0bd6d763c69c58fd4e870136194fb18719368a0af7d6'
s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('0b9fa5a01d58dd22a1de9f6fcc97250a2634927eabfaa061ec4b9c200c21eb2e','7fb0ae68e2a29f7493d0e9145d8f32c71faa5fa2a70fef815e6e8621bf2c3482')
R('vc-count-current-five-canopy-frozen-native-ab/1','vc-count-current-organic-road-frozen-native-ab/1')
R("prior_count_renderer_source_sha256:O.added['runtime/current-woods-pilot-count.mjs'].sha256","prior_count_terrain_source_sha256:O.added['runtime/current-terrain-pbr-r199.mjs'].sha256")
R('const server=http.createServer','''const baselineScene=R(path.join(overlay,'runtime/dynamic-battle-scene-count-safe.mjs'));A.equal(H(baselineScene),'ab6be3d0ae65ac3d9063a501104de98bc9be0d9d82620a2dedfa51e202b26d29');
let sceneText=baselineScene.toString();A.equal(sceneText.split('./current-terrain-pbr-r199.mjs').length,2);A.equal(sceneText.split('actualNewOrganicRoadCountArt:false').length,2);
sceneText=sceneText.replace('./current-terrain-pbr-r199.mjs','./current-terrain-pbr-count-organic-candidate.mjs').replace('actualNewOrganicRoadCountArt:false','actualNewOrganicRoadCountArt:terrainArt?.actualOrganicCountRoad===true');
const sceneCandidate=Buffer.from(sceneText);rec.derived_scene_sha256=H(sceneCandidate);
const server=http.createServer''')
R("else if(f==='runtime/current-woods-pilot-count-candidate.mjs')b=candidate;","else if(f==='runtime/current-terrain-pbr-count-organic-candidate.mjs')b=candidate;else if(f==='runtime/dynamic-battle-scene-count-road-candidate.mjs')b=sceneCandidate;")
R("import('/runtime/dynamic-battle-scene-count-safe.mjs')","import(arm==='new'?'/runtime/dynamic-battle-scene-count-road-candidate.mjs':'/runtime/dynamic-battle-scene-count-safe.mjs')")
R("w=await import(arm==='new'?'/runtime/current-woods-pilot-count-candidate.mjs':'/runtime/current-woods-pilot-count.mjs')","w=await import('/runtime/current-woods-pilot-count.mjs')")
R("createWoods:o=>w.createCurrentWoodsPilot({...o,...(arm==='new'?{composition:'mature-five-canopy'}:{})})","createWoods:w.createCurrentWoodsPilot")
R("'currentTerrainArt',","")
R("const [ow,nw]=ee.map(e=>e.currentWoodsArt);same(ow.rendered.map(r=>[r.id,r.wood_left,r.cells]),nw.rendered.map(r=>[r.id,r.wood_left,r.cells]));A(nw.matureFiveCanopy&&!nw.budgetFallback&&nw.actualLeafThinDaylight.length===3&&nw.rendered.every(r=>r.trees.length===5&&r.all_source_geometry_inside_actual_mask));A(ow.rendered.every(r=>r.trees.length===(count===2?3:2)));","same(ee[0].currentWoodsArt,ee[1].currentWoodsArt);const oldTerrain={...ee[0].currentTerrainArt},newTerrain={...ee[1].currentTerrainArt};for(const k of ['actualOrganicCountRoad','actualRoadReliefSameCellAnalytic','actualUnknownAndNonReservedUnchanged']){A.equal(newTerrain[k],true);delete newTerrain[k];}same(oldTerrain,newTerrain);A.equal(ee[0].actualNewOrganicRoadCountArt,false);A.equal(ee[1].actualNewOrganicRoadCountArt,true);")
R("const sum=a=>a.rendered.reduce((n,r)=>n+r.triangles,0);rec.geometry={priorSourceTriangles:sum(ow),candidateSourceTriangles:sum(nw),oldDraws:ee[0].draws,newDraws:ee[1].draws};A(sum(nw)>sum(ow)&&sum(nw)<=180000);A(ee[1].draws<=ee[0].draws+4); // existing species instance batches only","rec.geometry={oldDraws:ee[0].draws,newDraws:ee[1].draws,exact_terrain_triangles:ee[0].terrain.triangles};same(ee[0].draws,ee[1].draws);")
start=s.index('const v=old.camera,ratio=')
end=s.index('let changed=0,inside=0,outside=0,roiPixels=0,nonblank=',start)
s=s[:start]+'''const v=old.camera,ratio=v.logical_rect[2]/v.logical_rect[3],high=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
function project(p){const d=p.map((n,j)=>n-v.position[j]),dot=b=>b.reduce((sum,x,j)=>sum+x*d[j],0);return [844*(.5+dot(v.basis[0])/(high*ratio)),390*(.5-dot(v.basis[1])/high)];}
const actual=JSON.parse(packet.toString()),ta=actual.terrain_art_current,[ox,oz]=ta.origin,[w,h]=ta.size,a=Buffer.from(ta.authority_b64,'base64'),road=Buffer.from(ta.road_b64,'base64'),m=.85,hex=count===6,bitmap=new Uint8Array(844*390);
const d0=m/2,d1=m/(2*Math.sqrt(3)),offsets=hex?[[0,2*d1],[d0,d1],[d0,-d1],[0,-2*d1],[-d0,-d1],[-d0,d1]]:[[-d0,-d0],[-d0,d0],[d0,d0],[d0,-d0]];
let supportedCells=0;
function covered(p,poly){let sign=0,ok=true,near=false;for(let i=0;i<poly.length;i++){const u=poly[i],v=poly[(i+1)%poly.length],dx=v[0]-u[0],dy=v[1]-u[1],x=p[0]-u[0],y=p[1]-u[1],cross=dx*y-dy*x;if(Math.abs(cross)>1e-8){let q=Math.sign(cross);if(sign&&q!==sign)ok=false;sign=q;}const t=Math.min(1,Math.max(0,(x*dx+y*dy)/(dx*dx+dy*dy)));if((x-t*dx)**2+(y-t*dy)**2<=2.5**2)near=true;}return ok||near;}
for(let z=0;z<h;z++)for(let x=0;x<w;x++){let nonzero=false;for(let j=0;j<3;j++)for(let i=0;i<3;i++){const b=((z*3+j)*w*3+x*3+i)*4;nonzero||=road.subarray(b,b+4).some(k=>k>0);}if(!nonzero)continue;const k=(z*w+x)*4;A(a[k]===255&&a[k+1]===255);supportedCells++;
 const q=ox+x,r=oz+z,X=m*(q+(hex?.5*r:0)),Z=m*(hex?Math.sqrt(3)*.5*r:r),poly=offsets.map(([dx,dz])=>project([X+dx,0,Z+dz]));
 const l=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[0])))-3),rr=Math.min(844,Math.ceil(Math.max(...poly.map(p=>p[0])))+3),t=Math.max(0,Math.floor(Math.min(...poly.map(p=>p[1])))-3),bb=Math.min(390,Math.ceil(Math.max(...poly.map(p=>p[1])))+3);
 for(let j=t;j<bb;j++)for(let i=l;i<rr;i++)if(covered([i+.5,j+.5],poly))bitmap[j*844+i]=1;
}
A(supportedCells===(count===2?258:101));A(bitmap.some(x=>x));'''+s[end:]
R('hit=rois.some(([l,t,r,b])=>x>=l&&x<r&&y>=t&&y<b);','hit=bitmap[y*844+x]>0;')
R('actual_projected_grove_and_direct_solar_shadow_roi:rois,roiPixels,inside,outside','actual_projected_current_nonzero_native_road_cells:supportedCells,roi_mask_sha256:H(Buffer.from(bitmap)),roiPixels,inside,outside')
R('A(inside>=350&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))','A(inside>=150&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
