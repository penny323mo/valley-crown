/** Detached exact source geometry + raster proof, not a live capture. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??new URL('generated',import.meta.url).pathname;
const mod=n=>import(pathToFileURL(base+'/runtime/'+n));
const T=await import(pathToFileURL(base+'/node_modules/three/build/three.webgpu.js'));
const old=await mod('compatibility-forest-floor-r36.mjs'),next=await mod('compatibility-forest-floor-r38.mjs');
const oldGrass=await mod('sward-bank-r34.mjs'),newGrass=await mod('sward-bank-r38.mjs');
const width=257,radius=128,m=.85,current=new Uint8Array(width*width),explored=current.slice(),known=current.slice(),ix=(x,z)=>(z+radius)*width+x+radius;
for(let z=-13;z<=13;z++)for(let x=-13;x<=13;x++){current[ix(x,z)]=explored[ix(x,z)]=known[ix(x,z)]=1;}
const blocked=[[-3,0],[4,-3],[5,-2],[6,0],[5,1]];
current[ix(...blocked[0])]=0;known[ix(...blocked[1])]=2;explored[ix(...blocked[2])]=0;
const terrain={width,radius,cell_m:m,hex:false,current,explored,known};
const q={ox:-12,oz:-12,w:25,h:25,a:new Uint8Array(25*25*4)},qi=(x,z)=>((z-q.oz)*q.w+x-q.ox)*4;
for(let z=-12;z<=12;z++)for(let x=-12;x<=12;x++)q.a[qi(x,z)]=255;
q.a[qi(...blocked[3])+1]=255;q.a[qi(...blocked[4])+2]=255;
const cells=[];for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)cells.push([x,z]);
const source={species:'beech',source_sha256:'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00'};
const sy=.11,height=(24.62909507751465+.20000000298023224)*sy;
function tree(x,z,angle){const M=new T.Matrix4().compose(new T.Vector3(x,.20000000298023224*sy,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),angle),new T.Vector3(sy,sy,sy));return {...source,height,matrix:M.toArray()};}
const tree0=tree(0,0,.4),trees=[tree0,tree(-.7,-.7,.96),tree(.65,-.6,2.4),tree(-.65,.6,1),tree(.65,.7,.5)];
const stock={id:7,kind:1,left:140,owner:0,cell:[0,0],world:[0,0,0]},stockArt={...stock,cells};
const s={active:true,lineage:3,seat:0,terrain,stocks:[stock],stock_art_current:{schema:'vc-r188-current-stock-art/1',rows:[stockArt]}};
const woods={status:'PRIVATE_CURRENT_WOODS',held:[],rendered:[{stock:7,wood_left:140,cells:25,trees,all_source_geometry_inside_actual_mask:true}]};
function metrics(f){const evalTree=f.crown(tree0,stockArt);let mean=0,n=0,weighted=0,far=0,near=0,peak=0,rootFar=0;const d=Math.hypot(28,19);
 for(let z=-5;z<=5;z+=.05)for(let x=-5;x<=5;x+=.05){const [l,g,r]=evalTree(x,z);assert([l,g,r].every(v=>Number.isFinite(v)&&v>=0&&v<=1));const direction=(x*28-z*19)/d;mean+=g;weighted+=g*direction;n++;far+=direction>1.5?g:0;near+=direction< -1.5?g:0;peak=Math.max(peak,g);if(Math.hypot(x,z)>1.5)rootFar+=r;}
 const out=f.computeCurrentWoodlandFloor(s,q,woods),support=out.support,coverage=out.coverage;
 let forbiddenChecks=0;
 for(let z=q.oz;z<q.oz+q.h;z++)for(let x=q.ox;x<q.ox+q.w;x++){
  const i=(z-q.oz)*112+x-q.ox,forbidden=!current[ix(x,z)]||!explored[ix(x,z)]||known[ix(x,z)]!==1||q.a[qi(x,z)+1]||q.a[qi(x,z)+2];
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){
   const o=(((z-q.oz)*3+dz)*336+(x-q.ox)*3+dx)*4;
   assert.equal(coverage[o+3],support[i*4]);
   if(forbidden){assert.deepEqual(Array.from(coverage.slice(o,o+4)),[0,0,0,0]);forbiddenChecks++;}
  }
 }
 return {singleTreeSamples:n,averageShadow:mean/n,projectedCentroidMetres:weighted/mean,farShadowIntegral:far,oppositeShadowIntegral:near,peak,rootFar,actualRasterSupport:out.proof.actualSupportCells,actualShadeTexels:out.proof.actualR11WoodlandStratifiedSupport.actualCanopySubpixels,forbiddenChecks};
}
const oldShade=metrics(old),newShade=metrics(next);
assert(newShade.projectedCentroidMetres>oldShade.projectedCentroidMetres+.4);assert(newShade.farShadowIntegral>oldShade.farShadowIntegral*1.45);assert.equal(newShade.rootFar,oldShade.rootFar);
const oldG=oldGrass.buildR34Sward(),newG=newGrass.buildR38Sward();
assert.equal(oldG.index.count,newG.index.count);assert(newG.boundingBox.max.y>oldG.boundingBox.max.y*1.5);
let bounds=0,adaptive=0;
for(let a=0;a<Math.PI*2;a+=.07)for(const x of [-.085,0,.085])for(const z of [-.085,0,.085])for(const scale of [.82,1,1.3]){
 const M=new T.Matrix4().compose(new T.Vector3(x,.015,z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),a),new T.Vector3(scale,scale,scale));
 const fit=()=>{const b=newG.boundingBox.clone().applyMatrix4(M);return b.min.x>=-.425+1e-5&&b.max.x<=.425-1e-5&&b.min.z>=-.425+1e-5&&b.max.z<=.425-1e-5;};
 for(let i=0;i<2&&!fit();i++){M.scale(new T.Vector3(.82,1,.82));adaptive++;}
 assert(fit());bounds++;
}
let change=0,unchangedFamily=0;
for(let i=0;i<=100;i++)for(let w=0;w<=10;w++)for(let d=0;d<=10;d++){
 const a=oldGrass.r34SwardChance(i/100,w/10,d/10),b=newGrass.r38SwardChance(i/100,w/10,d/10);
 assert(b.chance>=0&&b.chance<=1);assert.equal(a.family,b.family);unchangedFamily++;if(Math.abs(a.chance-b.chance)>.15)change++;
}
const result={scope:'Detached exact source procedural mesh and synthetic native-current clipped woodland fixture. No actual browser or phone proof.',oldShade,newShade,grass:{oldTriangles:oldG.index.count/3,newTriangles:newG.index.count/3,oldHeight:oldG.boundingBox.max.y,newHeight:newG.boundingBox.max.y,geometryCellFitChecks:bounds,adaptiveScaleSteps:adaptive,unchangedFamily,sourceChanceChanges:change},newDrawBatches:0,newTextureBindings:0};
console.log(JSON.stringify(result,null,2));
