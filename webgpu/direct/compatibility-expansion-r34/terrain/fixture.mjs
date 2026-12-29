import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const base=process.argv[2],receipt=JSON.parse(fs.readFileSync(process.argv[3]));
const mod=async f=>import(pathToFileURL(base+'/runtime/'+f));
const T=await import(pathToFileURL(base+'/node_modules/three/build/three.webgpu.js'));
const {refineR34MatureCrown}=await mod('grove-crown-r34.mjs');
const {crown}=await mod('compatibility-forest-floor-r34.mjs');
const {buildR34Sward,r34SwardChance}=await mod('sward-bank-r34.mjs');
const oldFactory=(await mod('compatibility-ecological-verges-r33.mjs')).createCurrentTufts,newFactory=(await mod('compatibility-ecological-verges-r34.mjs')).createCurrentTufts;
const P={
 pine:[[-4.46623420715332,-.15000000596046448,-5.837009059748724],[6.324289798736572,20.800319230701646,4.828376876673773]],
 spruce:[[-5.2835910783091915,-.15000000596046448,-4.417302390150654],[4.71921806195177,20.122289657592773,5.548733969740498]],
 beech:[[-6.452722309848433,-.20000000298023224,-7.259529873475451],[7.825581311008101,24.62909507751465,8.206341549500841]]
};
const o=receipt.opening,rows=o.woodland.actualRows,groups=o.woods.rendered,stats=[];let trees=0,expanded=0,sum=0,areaRatio=0,shifts=0,triangleCount=0,negatives=0;
for(const g of groups){
 const cells=rows.find(q=>q.stock===g.stock).actualSupportCells,mask=new Set(cells.map(c=>c.join(','))),m=.85;
 const center=[(Math.min(...cells.map(c=>c[0]))+Math.max(...cells.map(c=>c[0])))*m/2,(Math.min(...cells.map(c=>c[1]))+Math.max(...cells.map(c=>c[1])))*m/2],row={world:[center[0],0,center[1]],cells};
 const all=g.trees.map(t=>({...t,matrix:[...t.matrix]}));
 let widths=[];
 for(let j=0;j<all.length;j++){
  const a=all[j],before=new T.Matrix4().fromArray(a.matrix),otherRoots=all.filter((_,i)=>i!==j).map(t=>[t.matrix[12],t.matrix[14]]),[lo,hi]=P[a.species];
  const fits=M=>{const b=new T.Box3(new T.Vector3(...lo),new T.Vector3(...hi)).applyMatrix4(M);for(let z=Math.ceil(b.min.z/m-.5-1e-5);z<=Math.floor(b.max.z/m+.5+1e-5);z++)for(let x=Math.ceil(b.min.x/m-.5-1e-5);x<=Math.floor(b.max.x/m+.5+1e-5);x++)if(!mask.has([x,z].join(',')))return false;return true};
  assert(fits(before));assert.doesNotThrow(()=>crown(a,row));
  const r=refineR34MatureCrown({matrix:before,kind:a.species,center,otherRoots,fits});
  assert(fits(r.matrix));assert(r.width>=1&&r.width<=1.4&&Math.hypot(r.dx,r.dz)<=.290001);
  for(const [x,z] of otherRoots)assert(Math.hypot(r.matrix.elements[12]-x,r.matrix.elements[14]-z)+1e-6>=Math.min(.52,Math.hypot(before.elements[12]-x,before.elements[14]-z)));
  assert.equal(r.matrix.elements[13],before.elements[13]);assert.equal(r.matrix.elements[5],before.elements[5]);
  Object.assign(a,{matrix:r.matrix.toArray(),actualR34OriginalCrownMatrix:before.toArray(),actualR34CrownWidth:r.width,actualR34RootShift:[r.dx,r.dz]});
  assert.doesNotThrow(()=>crown(a,row));
  // Reject forged delta and actual out-of-bounds crowns (the original source
  // support is independently reapplied in forest-floor material validation).
  assert.throws(()=>crown({...a,actualR34RootShift:[.5,0]},row));negatives++;
  const bad=a.matrix.slice();bad[12]+=20;assert.throws(()=>crown({...a,matrix:bad},row));negatives++;
  const no=refineR34MatureCrown({matrix:before,kind:a.species,center,otherRoots,fits:()=>false});assert.equal(no.width,1);assert.deepEqual(no.matrix.toArray(),before.toArray());
  trees++;expanded+=Number(r.width>1);sum+=r.width;areaRatio+=r.width*r.width;shifts+=Number(Math.hypot(r.dx,r.dz)>0);triangleCount+=a.triangles;widths.push(r.width);
 }
 stats.push({stock:g.stock,widths});
}
// Real Three.js instanced foliage through both exact modules on same synthetic
// admitted terrain crop (not a live game or screenshot).
function fixture(factory){
 const scene=new T.Scene(),pilot=factory({scene,renderer:{backend:{isWebGLBackend:true}}});
 const w=41,h=41,ox=-20,oz=-20,tW=257,R=128,current=new Uint8Array(tW*tW),known=new Uint8Array(tW*tW),explored=new Uint8Array(tW*tW),A=new Uint8Array(w*h*4),D=new Uint8Array(w*h*4),Rr=new Uint8Array(w*h*36);
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
  const cx=x+ox,cz=z+oz,j=(cz+R)*tW+cx+R,i=(z*w+x)*4;
  current[j]=explored[j]=1;known[j]=1;A[i]=255;D[i+2]=Math.round((.50+.42*Math.sin(x*.13)*Math.cos(z*.19))*255);D[i+3]=Math.round((.25+.18*Math.sin(x*.18+z*.22))*255);
 }
 const b64=x=>Buffer.from(x).toString('base64'),s={active:true,session:1,terrain:{hex:false,width:tW,radius:R,cell_m:.85,current,explored,known,current_b64:b64(current),explored_b64:b64(explored),known_terrain_b64:b64(known)},terrain_art_current:{origin:[ox,oz],size:[w,h],authority_b64:b64(A),design_b64:b64(D),road_b64:b64(Rr)},keeps:[],stocks:[],flags:[],sites:[]};
 const ev=pilot.update(s,{status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN'});assert.equal(ev.status,'PRIVATE_ACTUAL_CURRENT_TUFTS');
 const g=scene.children[0].geometry,bb=g.boundingBox,dim=bb.getSize(new T.Vector3()).toArray();const M=new T.Matrix4();
 for(const shape of scene.children)for(let j=0;j<shape.count;j++){
  shape.getMatrixAt(j,M);const b=shape.geometry.boundingBox.clone().applyMatrix4(M),cx=Math.round(M.elements[12]/.85),cz=Math.round(M.elements[14]/.85);
  assert(b.min.x>=cx*.85-.425-1e-5&&b.max.x<=cx*.85+.425+1e-5&&b.min.z>=cz*.85-.425-1e-5&&b.max.z<=cz*.85+.425+1e-5);
 }
 const out={ev,dim,tri:g.index.count/3};
 // hide on lost current authority (status wrong)
 pilot.update({...s,active:false},{status:'HOLD_CURRENT'});assert(scene.children.every(m=>m.count===0));pilot.dispose();return out
}
const old=fixture(oldFactory),next=fixture(newFactory);
assert(next.tri<=old.tri);assert(next.ev.actualTriangles<=old.ev.actualTriangles);assert(next.ev.drawBatches<=old.ev.drawBatches);
assert(next.dim[0]>old.dim[0]||next.dim[2]>old.dim[2]);assert(next.dim[1]<old.dim[1]);
const g=buildR34Sward();assert.equal(g.index.count/3,63);g.dispose();
assert(r34SwardChance(.1,.5,.2).chance<.03);assert(r34SwardChance(.85,.5,.2).chance>.9);
console.log(JSON.stringify({scope:'six actual R33 opening native grove receipts, exact source aggregate bounds checked; detached real Three current grass crop, no live browser',trees,expanded,sumWidth:sum,meanCrownWidthGain:(sum/trees-1),meanCanopyProjectedAreaGain:(areaRatio/trees-1),rootShifts:shifts,triangleCountUnchanged:triangleCount,negativeTamperChecks:negatives,groups:stats,meadowBefore:{dim:old.dim,tri:old.tri,count:old.ev.actualTufts,actualTriangles:old.ev.actualTriangles,batches:old.ev.drawBatches},meadowAfter:{dim:next.dim,tri:next.tri,count:next.ev.actualTufts,actualTriangles:next.ev.actualTriangles,batches:next.ev.drawBatches},allNativeCellBounds:true,noGameplayOrResourceChange:true,noHiddenGeometry:true,liveGame:false},null,2))
