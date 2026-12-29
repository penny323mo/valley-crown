import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const root=process.argv[2]??'/tmp/vc-r37-candidate/package',threeURL=import.meta.resolve('three/webgpu');
registerHooks({resolve(s,c,n){return s==='three/webgpu'?{url:threeURL,shortCircuit:true}:n(s,c)}});
const imp=n=>import(pathToFileURL(path.join(root,'runtime',n)).href);
const {craftDwellingR37,craftGarrisonR37}=await imp('compatibility-r37-settlement-craft.mjs');
const {sculptDwellingR38,sculptGarrisonR38}=await import('./compatibility-r38-masons-carpenters.mjs');
const {matureHouseFrontageGeometry}=await imp('compatibility-r24-house-geometry.mjs');
const {matureGarrisonGeometry}=await imp('compatibility-r24-garrison-geometry.mjs');
const {finishGarrisonR31}=await imp('compatibility-r31-garrison-emblems.mjs');
const {triangleSupported,authorizedMask}=await imp('actual-footprint-fit.mjs');
const data=[
 ['housing',()=>craftDwellingR37(matureHouseFrontageGeometry()),sculptDwellingR38,1,9],
 ['barracks',()=>craftGarrisonR37(finishGarrisonR31(matureGarrisonGeometry())),sculptGarrisonR38,2,21]
];
const terrain={hex:false,radius:128,width:257,cell_m:.85,current:new Uint8Array(257*257).fill(1),explored:new Uint8Array(257*257).fill(1),known:new Uint8Array(257*257).fill(1)};
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const results=[];
for(const [role,base,add,rad,cnt] of data){
 const before=base(),after=add(base()),repeat=add(base());
 assert.equal(hash(after),hash(repeat));
 assert.equal(Object.keys(before.rows).join(','),Object.keys(after.rows).join(','));
 const cells=[];for(let z=-rad;z<=rad;z++)for(let x=-rad;x<=rad;x++)if(rad===1||Math.abs(x)!==2||Math.abs(z)!==2)cells.push([x+7,z-4]);
 assert.equal(cells.length,cnt);
 const mask=authorizedMask(terrain,cells);
 let n=0,added=0,fitChecks=0;
 for(const [k,r] of Object.entries(after.rows)){
  const p=before.rows[k];
  assert.deepEqual(r.positions.slice(0,p.positions.length),p.positions);
  assert.deepEqual(r.normals.slice(0,p.normals.length),p.normals);
  assert.deepEqual(r.uv.slice(0,p.uv.length),p.uv);
  assert.deepEqual(r.indices.slice(0,p.indices.length),p.indices);
  assert.equal(r.positions.length,r.normals.length);assert.equal(r.uv.length*3,r.positions.length*2);
  assert.equal(r.colors.length,r.positions.length);
  assert.ok(r.colors.every(v=>Number.isFinite(v)&&v>=0&&v<=1));
  assert.equal(r.indices.length/3,r.triangles);
  n+=r.triangles;added+=r.triangles-p.triangles;
  for(let i=p.indices.length;i<r.indices.length;i+=3){
    const pts=r.indices.slice(i,i+3).map(idx=>r.positions.slice(idx*3,idx*3+3));
    for(let a=0;a<4;a++){
      const ang=a*Math.PI/2,ctr=[7*.85,-4*.85],q=pts.map(([x,y,z])=>[ctr[0]+x*Math.cos(ang)+z*Math.sin(ang),ctr[1]-x*Math.sin(ang)+z*Math.cos(ang)]);
      assert.ok(triangleSupported(terrain,mask,q),role+' '+k+' appended triangle '+i+' turn '+a);fitChecks++;
    }
  }
 }
 assert.equal(n,after.triangles);assert.equal(added,after.triangles-before.triangles);
 const receipt=role==='housing'?after.actualR38DwellingFrontage:after.actualGatehousePrecinct.actualR38GarrisonEntrance;
 assert.equal(receipt.actualAddedTriangles,added);
 results.push({role,beforeTriangles:before.triangles,afterTriangles:after.triangles,addedTriangles:added,materialBatches:Object.keys(before.rows).length,addedTriangleSupportChecks:fitChecks,deterministicDataSha256:hash(after),authored:receipt});
}
console.log(JSON.stringify({scope:'synthetic authored mesh and existing exact native-shaped cell union; not actual gameplay, source model only',results},null,2));
