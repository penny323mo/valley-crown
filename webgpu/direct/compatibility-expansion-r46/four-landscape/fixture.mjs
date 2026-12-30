import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],generated=process.argv[3],temp=fs.mkdtempSync('/tmp/vc-r46-groundcover-fixture-');
const checks=[];const ck=(n,b)=>{assert(b,n);checks.push(n)};
try{
 fs.mkdirSync(path.join(temp,'node_modules'));fs.symlinkSync(path.join(base,'vendor/three'),path.join(temp,'node_modules/three'));
 for(const f of ['meadow-turf-r39.mjs','compatibility-ecological-verges-r39.mjs','verge-weathered-r35.mjs','landscape-fields-r39.mjs','habitat-bank-r36.mjs'])fs.copyFileSync(path.join(base,'runtime',f),path.join(temp,f));
 for(const f of ['compatibility-groundcover-r46.mjs','compatibility-groundcover-palette-r46.mjs','compatibility-groundcover-material-r46.mjs','compatibility-ecological-verges-r46.mjs','compatibility-expansion-r46-groundcover-terrain.mjs'])fs.copyFileSync(path.join(generated,f),path.join(temp,f));
 const T=await import(pathToFileURL(path.join(base,'vendor/three/build/three.webgpu.js')));
 const {vec3,float}=await import(pathToFileURL(path.join(base,'vendor/three/build/three.tsl.js')));
 const {buildR39MeadowTurf}=await import(pathToFileURL(path.join(temp,'meadow-turf-r39.mjs')));
 const {buildR46Groundcover}=await import(pathToFileURL(path.join(temp,'compatibility-groundcover-r46.mjs')));
 const {r46GroundcoverMaterial}=await import(pathToFileURL(path.join(temp,'compatibility-groundcover-material-r46.mjs')));
 const old=buildR39MeadowTurf(),hw=buildR46Groundcover(false),sw=buildR46Groundcover(true);
 function area(g){const p=g.attributes.position,ix=g.index;let total=0;for(let i=0;i<ix.count;i+=3){const a=ix.getX(i),b=ix.getX(i+1),c=ix.getX(i+2);total+=Math.abs((p.getX(b)-p.getX(a))*(p.getZ(c)-p.getZ(a))-(p.getX(c)-p.getX(a))*(p.getZ(b)-p.getZ(a)))/2}return total}
 function convexArea(g){const p=g.attributes.position,pts=[...Array(p.count)].map((_,i)=>[p.getX(i),p.getZ(i)]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const cross=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);const h=[];for(const x of pts){while(h.length>1&&cross(h.at(-2),h.at(-1),x)<=0)h.pop();h.push(x)}const n=h.length;for(const x of pts.slice(0,-1).reverse()){while(h.length>n&&cross(h.at(-2),h.at(-1),x)<=0)h.pop();h.push(x)}h.pop();return Math.abs(h.reduce((v,x,i)=>v+x[0]*h[(i+1)%h.length][1]-x[1]*h[(i+1)%h.length][0],0))/2}
 function stats(g){return {triangles:g.index.count/3,vertices:g.attributes.position.count,projectedTriangleArea_m2:area(g),projectedConvexHullArea_m2:convexArea(g),bounds:g.boundingBox.min.toArray().concat(g.boundingBox.max.toArray())}}
 const statsList={r39:stats(old),r46hardware:stats(hw),r46software:stats(sw)};
 ck('same 63-triangle hardware template and 54-triangle software template',hw.index.count===189&&sw.index.count===162&&old.index.count===189);
 ck('three rosettes and 9 broad folded leaves in both explicit profiles',hw.userData.actualR46GroundcoverSource.rosettes===3&&sw.userData.actualR46GroundcoverSource.rosettes===3&&hw.userData.actualR46GroundcoverSource.broadLeaves===9&&sw.userData.actualR46GroundcoverSource.broadLeaves===9);
 ck('actual projected leaf fan area grows versus R39',area(hw)>area(old)*1.08&&area(sw)>area(old)*1.04);
 ck('all real geometry vertices and palette finite/within linear 0..1', [hw,sw].every(g=>Array.from(g.attributes.position.array).every(Number.isFinite)&&Array.from(g.attributes.color.array).every(v=>v>=0&&v<=1)));
 const checksGraph=r46GroundcoverMaterial({pasture:vec3(.15,.27,.1),graze:vec3(.2,.3,.12),photoHue:vec3(.4,.32,.14),photoClump:vec3(.37,.31,.14),photoBroad:vec3(.3,.29,.1),habitat:{drift:float(.6),lush:float(.7),ridge:float(.2)},detail:float(.14)});
 ck('vendored actual TSL graph constructed from 4 existing photo signals',Object.values(checksGraph).every(v=>v?.isNode));
 const {createCurrentTufts:current}=await import(pathToFileURL(path.join(temp,'compatibility-ecological-verges-r46.mjs'))),{createCurrentTufts:previous}=await import(pathToFileURL(path.join(temp,'compatibility-ecological-verges-r39.mjs')));
 const radius=128,width=257,N=36,ox=-18,oz=-18,grid=width*width,currentMap=new Uint8Array(grid),explored=new Uint8Array(grid),known=new Uint8Array(grid),A=new Uint8Array(N*N*4),D=new Uint8Array(N*N*4),R=new Uint8Array(N*N*36);
 const gi=(x,z)=>(z+radius)*width+x+radius,ai=(x,z)=>((z-oz)*N+x-ox)*4,b64=a=>Buffer.from(a).toString('base64');
 for(let z=oz;z<oz+N;z++)for(let x=ox;x<ox+N;x++){const i=gi(x,z),j=ai(x,z);currentMap[i]=explored[i]=known[i]=1;A[j]=255;D[j+2]=Math.round((.6+.28*Math.sin(x*.24+z*.18))*255);D[j+3]=40}
 // Unknown outside and one hidden 3×3 island; native reserved painted strip
 // and paid occupied area. Exact expected eligibility checked from actual
 // instance positions and current neighbour guard.
 for(let z=-2;z<=0;z++)for(let x=-2;x<=0;x++){currentMap[gi(x,z)]=0;A[ai(x,z)]=0;D[ai(x,z)+2]=D[ai(x,z)+3]=0}
 for(let z=-8;z<=8;z++){let j=ai(6,z);A[j+1]=255;for(let yy=0;yy<3;yy++)for(let xx=0;xx<3;xx++)R[(((z-oz)*3+yy)*N*3+(6-ox)*3+xx)*4]=120}
 for(let z=3;z<=5;z++)for(let x=3;x<=5;x++)A[ai(x,z)+2]=255;
 const s={active:true,session:1,terrain:{hex:false,width,radius,cell_m:.85,current:currentMap,explored,known,current_b64:b64(currentMap),explored_b64:b64(explored),known_terrain_b64:b64(known)},terrain_art_current:{origin:[ox,oz],size:[N,N],authority_b64:b64(A),design_b64:b64(D),road_b64:b64(R)},keeps:[],stocks:[],sites:[],flags:[]};
 const actual={status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN'},renderer={backend:{isWebGLBackend:true}};
 const scenes=[],receipts={};
 for(const [kind,f,software] of [['baseline',previous,false],['hardware',current,false],['software',current,true]]){
  const scene=new T.Scene(),pilot=f({renderer,scene,software});scenes.push(pilot);const result=pilot.update(s,actual);assert.equal(result.status,'PRIVATE_ACTUAL_CURRENT_TUFTS',JSON.stringify(result));receipts[kind]=result;
  if(kind!=='baseline'){
   ck(kind+' exact current-cell eligibility and existing five meshes',scene.children.length===5&&result.allGeometryWithinOwnCurrentCell&&result.actualR46ConnectedGroundcover.software===software);
   let pass=true,count=0;
   for(const mesh of scene.children)for(let i=0;i<mesh.count;i++){
    const m=new T.Matrix4();mesh.getMatrixAt(i,m);const v=new T.Vector3().setFromMatrixPosition(m),x=Math.round(v.x/.85),z=Math.round(v.z/.85),b=mesh.geometry.boundingBox.clone().applyMatrix4(m);
    pass&&=currentMap[gi(x,z)]===1&&A[ai(x,z)]===255&&!A[ai(x,z)+1]&&!A[ai(x,z)+2]&&!A[ai(x,z)+3]&&b.min.x>=x*.85-.425-1e-6&&b.max.x<=x*.85+.425+1e-6&&b.min.z>=z*.85-.425-1e-6&&b.max.z<=z*.85+.425+1e-6;count++;
   }
   ck(kind+' actual detached instance matrices fit current unpainted cells',pass&&count>20);
   const h=pilot.update({...s,active:false},actual);ck(kind+' invalid scope hides every instance',h.status==='HOLD_CURRENT_TUFTS'&&scene.children.every(m=>m.count===0));
  }
 }
 ck('unchanged instance selection and draw ceilings, software triangles lower',receipts.hardware.actualTufts===receipts.baseline.actualTufts&&receipts.software.actualTufts===receipts.baseline.actualTufts&&receipts.hardware.drawBatches===receipts.baseline.drawBatches&&receipts.software.actualTriangles<receipts.baseline.actualTriangles&&receipts.hardware.actualTriangles===receipts.baseline.actualTriangles);
 for(const v of scenes)v.dispose();for(const g of [old,hw,sw])g.dispose();
 console.log(JSON.stringify({pass:true,checks:checks.length,cases:checks,metrics:statsList,detachedInstanceCounts:Object.fromEntries(Object.entries(receipts).map(([k,r])=>[k,{tufts:r.actualTufts,triangles:r.actualTriangles,drawBatches:r.drawBatches,eligible:r.eligibleCells}])),scope:'actual vendored Three CPU geometry, test-data native masks/instancing, and TSL graph construction; not shader compile, game screenshot, native match or hardware'},null,2));
}finally{fs.rmSync(temp,{recursive:true,force:true})}
