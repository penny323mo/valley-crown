import assert from 'node:assert/strict';
import fs from 'node:fs';import crypto from 'node:crypto';import path from 'node:path';import {pathToFileURL} from 'node:url';
import * as T from 'three/webgpu';
import {registerHooks} from 'node:module';
const threeURL=import.meta.resolve('three/webgpu');registerHooks({resolve(specifier,context,next){if(specifier==='three/webgpu')return {url:threeURL,shortCircuit:true};return next(specifier,context);}});
import {createR35ArchitectureFinishes,authoredRoofMaps,surfaceGrade} from './compatibility-r35-architectural-finishes.mjs';
const source=process.argv[2]??'/tmp/vc-r34-candidate/package',receipt=process.argv[3]??'/tmp/vc-r34-smoke/receipt.json';
const imp=n=>import(pathToFileURL(path.join(source,'runtime',n)).href);
const [{buildWardenHall},{createTownPrecinct},{buildR9Gatehouse},{buildR10Armoury},{buildCurtainWorks},{createR34HallLantern}]=await Promise.all(['original-warden-great-hall-geometry-bartizan.mjs','compatibility-r4-town-precinct.mjs','compatibility-r9-gatehouse.mjs','compatibility-r10-armoury.mjs','compatibility-r19-curtain-works.mjs','compatibility-r34-hall-lantern.mjs'].map(imp));
const prior=JSON.parse(fs.readFileSync(receipt)).opening.settlement.rendered.find(x=>x.id==='keep:0'),e=prior.actual_keep_court;
assert.equal(prior.triangles,36413);assert.equal(prior.actual_full_triangle_sat,true);assert.equal(prior.actual_current_occupied_cells,81);
const root=new T.Group(),material=new Map(),geom=new Set();
function mesh(name,r,matKey,vertex=true){
 let m=material.get(matKey);if(!m){m=new T.MeshStandardMaterial({vertexColors:vertex,map:new T.Texture(),normalMap:new T.Texture(),roughnessMap:new T.Texture()});material.set(matKey,m)}
 const g=new T.BufferGeometry(),p=r.positions??r.p??r.pos,n=r.normals??r.n??r.normal,c=r.color??r.col;
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(vertex)g.setAttribute('color',new T.Float32BufferAttribute(c,3));if(r.indices)g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();geom.add(g);const q=new T.Mesh(g,m);q.name=name;q.castShadow=q.receiveShadow=true;root.add(q);
}
for(const [k,r]of Object.entries(buildWardenHall().materials))mesh('actual-original-warden-'+k,r,k);
const precinct=createTownPrecinct();precinct.augment(root,e);
for(const [k,r]of buildR9Gatehouse().rows)mesh('r9-warden-gateway-'+k,r,k==='slate'?'roof':k);
for(const [k,r]of buildR10Armoury(...e.actualR10Armoury.actualExactWardLocalEnvelope).rows)mesh('r10-armoury-'+k,r,k==='slate'?'roof':k);
mesh('actual-r270-connected-crenellated-curtain-and-arched-gatehouse',buildCurtainWorks(),'curtain',false);
const lan=createR34HallLantern();lan.augment(root,e);
const before=new Map();root.traverse(m=>{if(m.isMesh)before.set(m.name,{g:m.geometry,m:m.material})});
const peer=root.clone(true);
const act=createR35ArchitectureFinishes(),stats=act.augment(root,e),peerStats=act.augment(peer,e);assert.equal(peerStats,stats);
const sha=v=>crypto.createHash('sha256').update(v).digest('hex');
const raw=authoredRoofMaps(),raw2=authoredRoofMaps(),maps={};
for(const k of['slate','clay','normal','rough']){
 assert.deepEqual(raw[k],raw2[k]);assert.equal(raw[k].length,256*256*4);
 const mins=[255,255,255],maxs=[0,0,0],means=[0,0,0];
 for(let i=0;i<raw[k].length;i+=4)for(let c=0;c<3;c++){const v=raw[k][i+c];mins[c]=Math.min(mins[c],v);maxs[c]=Math.max(maxs[c],v);means[c]+=v/(256*256)}
 maps[k]={sha256:sha(raw[k]),min:mins,max:maxs,mean:means};
}
assert.ok(maps.slate.mean[2]>maps.slate.mean[0]*1.5,'actual cool mineral color');
assert.ok(maps.clay.mean[0]>maps.clay.mean[2]*2,'actual warmer clay');
assert.ok(maps.normal.min[2]>220&&maps.normal.max[0]-maps.normal.min[0]>30,'physically bounded varying tangent relief');
assert.ok(surfaceGrade([1,1,1],[0,.02,0],[1,0,0],'curtain')[0]<surfaceGrade([1,1,1],[0,1.6,0],[1,0,0],'curtain')[0],'ground patina more pronounced');
let checked=0,changed=0,meshes=0,tri=0,roofTextures=new Set();
for(const [name,x]of before){
 const m=root.getObjectByName(name),g=m.geometry,other=peer.getObjectByName(name);assert.ok(m?.isMesh);assert.equal(other.geometry,g);assert.equal(other.material,m.material);meshes++;
 for(const key of['position','normal','uv'])assert.deepEqual(g.getAttribute(key).array,x.g.getAttribute(key).array,name+' exact '+key);
 assert.deepEqual(g.index?.array,x.g.index?.array,name+' exact index');
 assert.equal(m.castShadow,true);assert.equal(m.receiveShadow,true);tri+=(g.index?.count??g.attributes.position.count)/3;
 if(g!==x.g){changed++;checked+=g.getAttribute('position').count;}
 const finish=stats.actualFinishes.find(o=>o.name===name);if(finish){
  if(finish.newRoofPbr){assert.equal(m.material.map.colorSpace,T.SRGBColorSpace);assert.equal(m.material.normalMap.colorSpace,T.NoColorSpace);assert.equal(m.material.roughnessMap.colorSpace,T.NoColorSpace);assert.equal(m.material.map.wrapS,T.RepeatWrapping);assert.equal(m.material.map.generateMipmaps,true);assert.equal(m.material.metalness,0);roofTextures.add(m.material.map);roofTextures.add(m.material.normalMap);roofTextures.add(m.material.roughnessMap);}
  else for(const key of['map','normalMap','roughnessMap'])assert.equal(m.material[key],x.m[key],name+' donor retained '+key);
 }
}
assert.equal(roofTextures.size,4);assert.equal(checked,stats.actualGradedVertices);assert.equal(changed,stats.actualFinishes.length);assert.equal(stats.actualAddedDraws,0);
assert.throws(()=>act.augment(root,e),/identical immutable/);
assert.throws(()=>act.augment(new T.Group(),{...e,actualR34QualifiedTotalTriangles:0}),/exact R34/);
let disposedSource=0;for(const {g,m} of before.values()){g.addEventListener('dispose',()=>disposedSource++);m.addEventListener('dispose',()=>disposedSource++);for(const t of[m.map,m.normalMap,m.roughnessMap])if(t)t.addEventListener('dispose',()=>disposedSource++);}act.dispose();assert.equal(disposedSource,0);
console.log(JSON.stringify({sameResourceObjectsAcrossIndependentKeeps:true,noOriginalSharedResourceDisposed:true,scope:'actual R34 keep receipt and original authored source geometry subset (hall, R4, gatehouse, armoury at actual native bounds and curtain); reconstructed material fixture, not browser raster',actualR34PriorFullKeepTriangles:prior.triangles,actualR34PriorFullNativeSAT:prior.actual_full_triangle_sat,subsetTriangles:tri,meshCount:meshes,checkedVertices:checked,noncolorGeometryUnchanged:true,deterministicMaps:maps,stats},null,2));
lan.dispose();precinct.dispose();for(const g of geom)g.dispose();for(const m of material.values())m.dispose();
