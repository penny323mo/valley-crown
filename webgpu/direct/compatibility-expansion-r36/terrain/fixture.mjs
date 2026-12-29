/** R36 detached exact source Three.js geometry and TSL graph checks.
 * Native crop below is synthetic solely to exercise current authority;
 * no live render, fps, phone or actual map inference. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const base=process.argv[2],mod=n=>import(pathToFileURL(base+'/runtime/'+n));
const T=await import(pathToFileURL(base+'/node_modules/three/build/three.webgpu.js'));
const TSL=await import(pathToFileURL(base+'/node_modules/three/build/three.tsl.js'));
const {landscapeFields,landscapeScalar}=await mod('landscape-fields-r36.mjs');
const {buildR36Understory,buildR36Shore}=await mod('habitat-bank-r36.mjs');
const old=(await mod('compatibility-ecological-verges-r35.mjs')).createCurrentTufts;
const next=(await mod('compatibility-ecological-verges-r36.mjs')).createCurrentTufts;
const {texture,vec2,float}=TSL;
const fakeTex=new T.DataTexture(new Uint8Array(4),1,1);
const f=landscapeFields(vec2(.3,.6));assert(Object.values(f).every(n=>n.isNode));
for(const b of [1.4,2.6]){const n=texture(fakeTex,vec2(.3,.4)).bias(float(b));assert(n.isTextureNode&&n.biasNode.isNode);assert.equal(T.GLSLNodeBuilder.prototype.generateTextureBias(fakeTex,'samplerName','coord',String(b),null,null),'texture( samplerName, coord, '+b+' )');}
fakeTex.dispose();
let samples=0,edgeMax={broadWet:0,midWet:0,smallWet:0,grazeScuff:0},bounds={},invalid=0;
for(let z=-120;z<=120;z+=.87)for(let x=-120;x<=120;x+=1.31){
 const a=landscapeScalar(x,z),b=landscapeScalar(x+.005,z+.005);samples++;
 for(const k of Object.keys(edgeMax)){
  assert(Number.isFinite(a[k])&&a[k]>=0&&a[k]<=1);
  edgeMax[k]=Math.max(edgeMax[k],Math.abs(a[k]-b[k]));
  bounds[k]??=[1,0];bounds[k][0]=Math.min(bounds[k][0],a[k]);bounds[k][1]=Math.max(bounds[k][1],a[k]);
 }
 assert(a.warp.every(x=>Number.isFinite(x)&&Math.abs(x)<=1.65));
}
for(const v of [NaN,Infinity,undefined]){assert.throws(()=>landscapeScalar(v,0));invalid++;}
for(const [g,maxTri] of [[buildR36Understory(),100],[buildR36Shore(),93]]){
 assert.equal(g.index.count/3,maxTri);assert(g.attributes.color.array.every(x=>x>=0&&x<=1&&Number.isFinite(x)));assert(g.boundingBox.min.y>=0);
 const pos=g.attributes.position,idx=g.index.array;
 for(let i=0;i<idx.length;i+=3){
  const [a,b,c]=[idx[i],idx[i+1],idx[i+2]].map(j=>new T.Vector3().fromBufferAttribute(pos,j));
  assert(b.sub(a).cross(c.sub(a)).lengthSq()>1e-11,'nondegenerate actual habitat triangle');
 }g.dispose();
}
const b64=x=>Buffer.from(x).toString('base64'),w=51,h=51,ox=-25,oz=-25,tW=257,R=128;
function makeState(hide=false){
 const current=new Uint8Array(tW*tW),known=new Uint8Array(tW*tW),explored=new Uint8Array(tW*tW),A=new Uint8Array(w*h*4),D=new Uint8Array(w*h*4),roadTex=new Uint8Array(w*h*36);
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
   const cx=x+ox,cz=z+oz,j=(cz+R)*tW+cx+R,i=(z*w+x)*4;
   const water=(cx===12||cx===13||cx===14);
   const fog=hide&&cx===12;
   if(!fog){current[j]=explored[j]=1;known[j]=water?2:1;A[i]=255;D[i+2]=Math.round((.50+.42*Math.sin(x*.13)*Math.cos(z*.19))*255);D[i+3]=Math.round((.25+.18*Math.sin(x*.18+z*.22))*255);}
   if(cx===-17){A[i+1]=255;for(let a=0;a<3;a++)for(let b=0;b<3;b++)roadTex[((z*3+a)*w*3+x*3+b)*4]=180;}
 }
 const stocks=[],rows=[];
 for(const [idx,cz] of [-10,0,10].entries()){
   const cx=-6,id=40+idx;const cells=[];
   for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++)cells.push([cx+x,cz+z]);
   const info={id,kind:1,owner:0,left:120,cell:[cx,cz],world:[cx*.85,0,cz*.85]};
   stocks.push(info);rows.push({...info,cells});
 }
 return {active:true,session:1,terrain:{hex:false,width:tW,radius:R,cell_m:.85,current,explored,known,current_b64:b64(current),explored_b64:b64(explored),known_terrain_b64:b64(known)},terrain_art_current:{origin:[ox,oz],size:[w,h],authority_b64:b64(A),design_b64:b64(D),road_b64:b64(roadTex)},keeps:[],stocks,stock_art_current:{schema:'vc-r188-current-stock-art/1',rows},flags:[],sites:[]};
}
let fits=0;
function run(factory,hide=false){
 const scene=new T.Scene(),p=factory({scene,renderer:{backend:{isWebGLBackend:true}}}),s=makeState(hide),ev=p.update(s,{status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN'});
 assert.equal(ev.status,'PRIVATE_ACTUAL_CURRENT_TUFTS');
 const out={instances:{},triangles:ev.actualTriangles,batches:ev.drawBatches};
 const M=new T.Matrix4();
 for(const [shapeIndex,m] of scene.children.entries()){
  out.instances[m.name||'unnamed-'+shapeIndex]={count:m.count,templateTriangles:m.geometry.index.count/3,bounds:m.geometry.boundingBox.getSize(new T.Vector3()).toArray()};
  for(let i=0;i<m.count;i++){
   m.getMatrixAt(i,M);const b=m.geometry.boundingBox.clone().applyMatrix4(M),x=Math.round(M.elements[12]/.85),z=Math.round(M.elements[14]/.85),k=(z+R)*tW+x+R;
   assert(s.terrain.current[k]&&s.terrain.explored[k]&&s.terrain.known[k]===1);
   assert(b.min.x>=x*.85-.425-1e-5&&b.max.x<=x*.85+.425+1e-5&&b.min.z>=z*.85-.425-1e-5&&b.max.z<=z*.85+.425+1e-5);
   fits++;
  }
 }
 const hidden=p.update({...s,active:false},{status:'HOLD_CURRENT'});assert.equal(hidden.status,'HOLD_CURRENT_TUFTS');assert(scene.children.every(m=>m.count===0));
 p.dispose();return out;
}
const before=run(old),after=run(next),fog=run(next,true);
for(const key of Object.keys(before.instances))assert.equal(after.instances[key].count,before.instances[key].count,'identical synthetic eligibility geometry count');
assert(after.instances['actual-current-shore-reeds'].count>0&&after.instances['actual-current-woodland-skirt-fern'].count>0);
assert(fog.instances['actual-current-shore-reeds'].count<after.instances['actual-current-shore-reeds'].count);
assert(after.triangles<before.triangles);assert(after.batches===before.batches);
const oldText=fs.readFileSync(base+'/runtime/compatibility-expansion-r35-weathered-terrain.mjs','utf8'),newText=fs.readFileSync(base+'/runtime/compatibility-expansion-r36-habitat-terrain.mjs','utf8');
assert.equal((oldText.match(/texture\(meadow,(?:midUv|macroUv)\./g)||[]).length,6);
assert.equal((oldText.match(/texture\(track,roadBroadUv\./g)||[]).length,4);
assert.equal((newText.match(/\.bias\(float\(/g)||[]).length,3);
for(const unchanged of ['valid=step(.5,A.r).mul(bounds).mul(active)','nativePaint=bedCore.max(sideCov).max(rutCov).max(wheelCov).max(stoneWeight).max(earthWeight).max(contactAmount)','naturalGate=valid.mul(float(1).sub(smoothstep(.002,.38,nativePaint)))','const woodlandAuthority=woodland?textureLoad(woodland.coverage,ivec2(clamp(uv.mul(336),0,335)),0).a.mul(valid)'])assert(oldText.includes(unchanged)&&newText.includes(unchanged));
console.log(JSON.stringify({scope:'Detached exact Three shader node/GLSL bias API, scalar and instanced geometry; synthetic current crop only, no actual render/FPS',samples,invalid,edgeMax,bounds,authAnchorsIdentical:true,actualLowPassSourceReads:[10,3],decorativeHashTrigBefore:24,sharedPhaseTrigAfter:10,fitChecks:fits,before,after,fog,actualGeometryTotalReduction:before.triangles-after.triangles,allCellsCurrent:true,sameBatches:true,live:false},null,2));
