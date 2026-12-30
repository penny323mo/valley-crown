/** Detached exact native axial geometry CPU test; no browser, no screenshot. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createSixContactGrade,SIX_CONTACT_PROFILE} from './compatibility-six-contact-r42.mjs';
const root=process.argv[2];assert(root);const imp=x=>import(pathToFileURL(path.join(root,x)).href);
const T=await imp('vendor/three/build/three.module.js'),{buildR20KnownGeometry}=await imp('runtime/compatibility-r20-native-ground-cache.mjs'),{sixGroundPigments}=await imp('runtime/compatibility-six-art-r41.mjs');
const R=168,W=337,M=.85;const idx=(q,r)=>(r+R)*W+q+R;
const terrain={hex:true,radius:R,width:W,cell_m:M,current:new Uint8Array(W*W),explored:new Uint8Array(W*W),known:new Uint8Array(W*W),knownCells:0,currentCells:0};
for(let r=-25;r<=25;r++)for(let q=-25;q<=25;q++){
 const i=idx(q,r);terrain.explored[i]=1;terrain.known[i]=q===2&&r===1?2:1;terrain.knownCells++;
 if(q!==-2||r!==0){terrain.current[i]=1;terrain.currentCells++;}
}
const a={session:1,terrain,masks:new Map([['keep:0',[[0,0]]],['stock:1',[[5,0]]],['stock:2',[[0,-2]]]])};
function ground(){const d=buildR20KnownGeometry(terrain),g=new T.BufferGeometry();
 for(const [k,b,n] of [['position',d.position,3],['normal',d.normal,3],['uv',d.uv,2],['vcCell',d.vcCell,2]])g.setAttribute(k,new T.BufferAttribute(b,n));
 g.setAttribute('color',new T.BufferAttribute(sixGroundPigments(a,d).colors,3));g.setIndex(new T.BufferAttribute(d.index,1));for(const r of d.groups)g.addGroup(r.start,r.count,r.materialIndex);return g;
}
const g=ground(),color=g.getAttribute('color'),base=color.array.slice(),p=g.attributes.position.array.slice(),n=g.attributes.normal.array.slice(),i=g.index.array.slice(),u=g.attributes.uv.array.slice(),c=g.attributes.vcCell.array.slice();
function make(id,key,world,size){const root=new T.Group();root.position.fromArray(world);const mesh=new T.Mesh(new T.BoxGeometry(...size),new T.MeshStandardMaterial());mesh.position.y=size[1]*.5;root.add(mesh);return {row:{id,key,assetSha:'a'.repeat(64),actualWorld:world},root,mesh};}
const keep=make('keep:0','settlement:town_center',[0,0,0],[3,4,3]),wood=make('stock:1','stock:1',[4.25,0,0],[2,3,2]),actor=make('actor:0','actor:worker:0',[0,0,1],[2,3,2]),omitted=make('stock:2','stock:2',[-.85,0,-1.472],[2,3,2]);
const live=new Map([keep,wood,actor,omitted].map(x=>[x.row.id,{node:x.root}]));
const contact=createSixContactGrade(T),checks={};const test=(n,f)=>{f();checks[n]=true};
let first,second;
const rows=[keep.row,wood.row,actor.row];
test('admitted_static_only_and_visible_shading',()=>{first=contact.apply(a,g,rows,live);assert.deepEqual(first.admittedCasterIds,['keep:0','stock:1']);assert(first.actualShadedVertices>0);assert(first.deepestLinearPigmentAttenuation>.20&&first.deepestLinearPigmentAttenuation<=.32);assert.equal(first.addedDrawCalls,0);assert.equal(first.addedTriangles,0);assert.equal(first.addedSamplers,0);assert(first.actualLocalEvaluationCount<color.count*.25);});
test('actual_ground_buffers_unchanged',()=>{assert.deepEqual(g.attributes.position.array,p);assert.deepEqual(g.attributes.normal.array,n);assert.deepEqual(g.index.array,i);assert.deepEqual(g.attributes.uv.array,u);assert.deepEqual(g.attributes.vcCell.array,c);assert(first.actualSourceGeometryUntouched);});
test('explored_only_and_water_exact_pigments',()=>{for(let v=0;v<c.length/2;v++)if(c[v*2]===-2&&c[v*2+1]===0||c[v*2]===2&&c[v*2+1]===1)assert.deepEqual(color.array.subarray(v*3,v*3+3),base.subarray(v*3,v*3+3));});
test('directional_cast_and_base_retention',()=>{const read=(q,r)=>{for(let v=0;v<c.length/2;v+=7)if(c[v*2]===q&&c[v*2+1]===r)return color.array[v*3]/base[v*3];};assert(read(2,-1)<read(-2,1));assert.equal(read(20,20),1);});
test('cache_hit_reuses_source_bounds_and_color_upload',()=>{const ver=color.version,img=color.array.slice();second=contact.apply(a,g,rows,live);assert(second.cacheHit);assert.equal(second.actualSourceBoundsScans,first.actualSourceBoundsScans);assert.equal(color.version,ver);assert.deepEqual(color.array,img);});
test('removed_model_restores_without_compounding',()=>{const r=contact.apply(a,g,[],live);assert.equal(r.actualShadedVertices,0);assert.deepEqual(color.array,base);const again=contact.apply(a,g,rows,live);assert.equal(again.deepestLinearPigmentAttenuation,first.deepestLinearPigmentAttenuation);});
test('ineligible_current_mask_refuses_shadow',()=>{terrain.current[idx(5,0)]=0;const r=contact.apply({...a,terrain:{...terrain}},g,rows,live);assert.deepEqual(r.admittedCasterIds,['keep:0']);terrain.current[idx(5,0)]=1;});
test('new_geometry_and_reset_reuse_safe',()=>{contact.clear();const next=ground(),r=contact.apply(a,next,rows,live);assert.equal(r.actualShadedVertices,first.actualShadedVertices);assert.equal(r.cacheHit,false);assert.equal(r.profile,SIX_CONTACT_PROFILE);});
const summary={schema:'vc-r42-six-contact-detached/1',scope:'actual inherited Three CPU classes and native axial geometry function on synthetic current/explored fixture; source bounds box fixtures; not browser, real visual proof or hardware FPS',checks,pass:Object.values(checks).every(Boolean),passCount:Object.keys(checks).length,first,cache:second,geometryVertices:color.count};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(summary,null,2)+'\n');console.log(JSON.stringify(summary,null,2));
