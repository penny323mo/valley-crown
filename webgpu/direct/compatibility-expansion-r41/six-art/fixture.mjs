import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {SIX_ART_PROFILE,SIX_NORMAL_PINS,SIX_LIGHT,groundPigment,sixGroundPigments,sixGroundMaterials,gradeSixSource} from './compatibility-six-art-r41.mjs';
const base=process.argv[2];if(!base)throw Error('exact inherited six-player package required');
const T=await import(pathToFileURL(path.join(base,'vendor/three/build/three.module.js')).href);
const checks={};const test=(name,f)=>{f();checks[name]=true;};
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
test('exact_existing_licensed_normal_bytes',()=>{for(const p of SIX_NORMAL_PINS){const b=fs.readFileSync(path.join(base,'assets',p.file));assert.equal(b.length,p.bytes);assert.equal(hash(b),p.sha256);assert.equal(p.color,false);}});
const values=[];
test('world_scale_meadow_is_continuous_and_green_weighted',()=>{
 for(let x=-10;x<=10;x++)for(let z=-10;z<=10;z++){
  const t=groundPigment(x,z,1),near=groundPigment(x+1e-5,z-1e-5,1);
  assert(t.every(Number.isFinite));assert(t[1]>t[0]&&t[1]>t[2]);assert(t.every((n,i)=>Math.abs(n-near[i])<1e-4));values.push(t);
 }
 const red=values.map(v=>v[0]);assert(Math.max(...red)-Math.min(...red)>.12);
});
test('native_material_types_stay_distinct',()=>{assert.notDeepEqual(groundPigment(2,2,1),groundPigment(2,2,2));assert.notDeepEqual(groundPigment(2,2,2),groundPigment(2,2,3));});
const n=7,known=new Uint8Array(9),explored=new Uint8Array(9);known[4]=1;explored[4]=1;
const a={terrain:{radius:1,width:3,knownCells:1,known,explored}};
const g={position:new Float32Array(n*3),vcCell:new Float32Array(n*2),index:new Uint32Array([0,1,2]),normal:new Float32Array(n*3)};
test('exact_axial_immutable_positions_indices',()=>{const p=g.position.slice(),i=g.index.slice(),v=g.vcCell.slice(),normal=g.normal.slice();const x=sixGroundPigments(a,g);assert.equal(x.colors.length,21);assert.equal(x.receipt.actualVertexColorCount,7);assert.equal(x.receipt.addedGeometryTriangles,0);assert.deepEqual(g.position,p);assert.deepEqual(g.index,i);assert.deepEqual(g.vcCell,v);assert.deepEqual(g.normal,normal);});
test('unknown_ground_rejected',()=>{explored[4]=0;assert.throws(()=>sixGroundPigments(a,g),/unknown ground/);explored[4]=1;});
const photo=new T.Texture(),earth=new T.Texture(),norm=new T.Texture(),normEarth=new T.Texture(),mats=sixGroundMaterials(T,photo,earth,norm,normEarth);
test('six_native_material_slots_and_actual_normals',()=>{assert.equal(mats.length,6);assert(mats.every(m=>m.vertexColors));assert.equal(mats[0].map,photo);assert.equal(mats[0].normalMap,norm);assert.equal(mats[2].normalMap,normEarth);assert(!mats[3].normalMap);assert.equal(mats[4].isMeshBasicMaterial,true);assert.equal(mats[5].isMeshBasicMaterial,true);assert.equal(sixGroundMaterials(T,photo,earth,null,null)[0].normalMap,null);});
function model(name,color,alphaTest=0){
 const g=new T.BoxGeometry(),mat=new T.MeshStandardMaterial({name,map:photo,normalMap:norm,alphaTest});mat.color.setRGB(...color);const mesh=new T.Mesh(g,mat),root=new T.Group();root.add(mesh);return {root,g,mesh,mat};
}
test('source_keep_grade_retains_geometry_maps_and_pose',()=>{const v=model('stone_l1',[.5,.5,.5]);const p=v.g.attributes.position.array.slice(),i=v.g.index.array.slice(),n=v.g.attributes.normal.array.slice(),matrix=v.mesh.matrix.clone();const q=gradeSixSource(v.root,'settlement:town_center');assert.equal(q.gradedMaterialCount,1);assert(v.mat.color.r>.60);assert.equal(v.mat.map,photo);assert.equal(v.mat.normalMap,norm);assert.deepEqual(v.g.attributes.position.array,p);assert.deepEqual(v.g.index.array,i);assert.deepEqual(v.g.attributes.normal.array,n);assert.deepEqual(v.mesh.matrix,matrix);assert.strictEqual(q.addedDrawCalls,0);});
test('stock_source_canopy_cutout_kept',()=>{const v=model('',[1,1,1],.5);const q=gradeSixSource(v.root,'stock:1');assert.equal(q.gradedMaterialCount,1);assert(v.mat.color.g>v.mat.color.r);assert.equal(v.mat.alphaTest,.5);assert.equal(v.mat.map,photo);});
test('actual_iron_source_balanced_no_role_swap',()=>{const v=model('boulder_01',[.6038273,1.0696099,1.9551147]);gradeSixSource(v.root,'stock:2');assert(v.mat.color.b<1.3&&v.mat.color.b>v.mat.color.r);assert.equal(v.mat.map,photo);});
test('unclassified_or_actor_atlas_never_recoloured',()=>{for(const [name,key] of [['unknown_l1','settlement:town_center'],['Mobile single PBR atlas','actor:worker:1']]){const v=model(name,[.5,.5,.5]);assert.equal(gradeSixSource(v.root,key).gradedMaterialCount,0);assert.deepEqual(v.mat.color.toArray(),[.5,.5,.5]);}});
const receipt={scope:'detached six art/material checks using existing Three CPU classes; exact existing normal SHA pins; no browser, screenshot, performance or native playability proof',profile:SIX_ART_PROFILE,checks,passCount:Object.keys(checks).length,pass:true,sourceMeadowLinearMultiplierRange:[0,1,2].map(i=>[Math.min(...values.map(v=>v[i])),Math.max(...values.map(v=>v[i]))]),normalBytes:SIX_NORMAL_PINS.reduce((n,p)=>n+p.bytes,0),light:SIX_LIGHT};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify(receipt,null,2));
