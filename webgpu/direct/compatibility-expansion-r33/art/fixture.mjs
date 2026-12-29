import * as T from '/tmp/vc-r32-candidate/package/vendor/three/build/three.webgpu.js';
import {createCurrentTufts as create} from './generated/runtime/compatibility-ecological-verges-r33.mjs';
import assert from 'node:assert/strict';
const W=257,R=128,sz=40,ox=-20,oz=-20;
const t={hex:false,width:W,radius:R,cell_m:.85,current:new Uint8Array(W*W),explored:new Uint8Array(W*W),known:new Uint8Array(W*W)};
for(let z=-20;z<20;z++)for(let x=-20;x<20;x++){const idx=(z+R)*W+x+R;t.current[idx]=t.explored[idx]=t.known[idx]=1;}
const A=new Uint8Array(sz*sz*4),D=new Uint8Array(A.length),road=new Uint8Array(sz*sz*36);
const pos=(x,z)=>((z-oz)*sz+(x-ox))*4;
for(let z=-20;z<20;z++)for(let x=-20;x<20;x++){const i=pos(x,z);A[i]=255;D[i+2]=128;D[i+3]=64;if(x===3){A[i+1]=255;for(let yy=0;yy<3;yy++)for(let xx=0;xx<3;xx++){road[((z-oz)*3+yy)*sz*3*4+((x-ox)*3+xx)*4]=100;}}}
const syncB64=()=>{t.current_b64=Buffer.from(t.current).toString('base64');t.explored_b64=Buffer.from(t.explored).toString('base64');t.known_terrain_b64=Buffer.from(t.known).toString('base64');};syncB64();
const s={active:true,session:1,terrain:t,keeps:[],sites:[],flags:[],stocks:[],settlement_authority:{rows:[]}};
const addWood=(id,x,z)=>{const stock={id,kind:1,owner:-1,left:100,cell:[x,z],world:[x*.85,0,z*.85]};s.stocks.push(stock);const cells=[];for(let dz=-2;dz<=2;dz++)for(let dx=-2;dx<=2;dx++)cells.push([x+dx,z+dz]);return{...stock,cells};};
s.stock_art_current={schema:'vc-r188-current-stock-art/1',rows:[addWood(1,-12,-12),addWood(2,-12,0),addWood(3,-12,12),addWood(4,12,-12),addWood(5,12,12)]};
const bytes=x=>Buffer.from(x).toString('base64');
s.terrain_art_current={origin:[ox,oz],size:[sz,sz],authority_b64:bytes(A),design_b64:bytes(D),road_b64:bytes(road)};
const scene=new T.Scene(),pilot=create({renderer:{backend:{isWebGLBackend:true}},scene}),ev={status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN'};
const data=pilot.update(s,ev);
assert.equal(data.actualR33LowRoadsideBanks.actualVergeTriangles,72);
assert.ok(data.actualR33LowRoadsideBanks.actualVergeClumps>0);
const vergeMesh=scene.children[2]; const vergeBox=vergeMesh.geometry.boundingBox; assert.ok(vergeBox.max.x-vergeBox.min.x>.5&&vergeBox.max.y<.33);
console.log(JSON.stringify({actualRoadsideTemplateTriangles:vergeMesh.geometry.index.count/3,actualLocalBounds:[vergeBox.min.toArray(),vergeBox.max.toArray()],actualNativeGuard:data.actualR33LowRoadsideBanks}));
console.log(JSON.stringify(data.actualR31EcologicalVerge));
assert.equal(data.status,'PRIVATE_ACTUAL_CURRENT_TUFTS');
assert.ok(data.actualR31EcologicalVerge.actualBrackenClumps>0&&data.actualR31EcologicalVerge.actualCartwayClumps>0);
assert.equal(data.actualR31EcologicalVerge.actualBrackenTemplateTriangles,132);
assert.equal(data.actualR31EcologicalVerge.actualBrokenCartwayVergeTemplateTriangles,72);
assert.ok(data.actualR31EcologicalVerge.actualWoodlandTriangleCeiling<=104*126);
assert.equal(scene.children.length,5);
for(const mesh of scene.children){for(let i=0;i<mesh.count;i++){const m=new T.Matrix4();mesh.getMatrixAt(i,m);const bp=mesh.geometry.boundingBox.clone().applyMatrix4(m);let cx=Math.round(m.elements[12]/.85),cz=Math.round(m.elements[14]/.85);assert.ok(bp.min.x>=cx*.85-.425-1e-5&&bp.max.x<=cx*.85+.425+1e-5&&bp.min.z>=cz*.85-.425-1e-5&&bp.max.z<=cz*.85+.425+1e-5);assert.equal(t.current[(cz+R)*W+cx+R],1);}}
assert.equal(pilot.update(s,ev).reused,true);
s.stocks=[];s.stock_art_current={schema:'vc-r188-current-stock-art/1',rows:[]};
assert.equal(pilot.update(s,ev).actualR31EcologicalVerge.actualBrackenClumps,0);
t.current.fill(0);syncB64();const hidden=pilot.update(s,ev);assert.equal(hidden.actualTufts,0);assert.equal(hidden.actualR31EcologicalVerge.actualCartwayClumps,0);assert.equal(hidden.actualTriangles,0);
pilot.dispose();assert.equal(scene.children.length,0);
console.log('fixture passed: actual Three geometries, authored shape counts, instance bounds, current-only and finite-stock removal, no cached stale vegetation');
