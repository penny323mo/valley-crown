import * as T from 'three/webgpu';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const p=process.argv[2],candidate=process.argv[3],u=n=>pathToFileURL(p+'/runtime/'+n).href;
const r20=await import(u('compatibility-native-worker-workwear-r20.mjs')),r26=await import(u('compatibility-native-workwardrobe-r26.mjs')),r34=await import(candidate?pathToFileURL(candidate+'/runtime/compatibility-native-workwardrobe-r34.mjs').href:'./compatibility-native-workwardrobe-r34.mjs');
const pins=['0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7','bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66'];
const spearPins=['10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293','738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1'];
function glb(file,pin){
 const b=readFileSync(file);assert.equal(createHash('sha256').update(b).digest('hex'),pin);
 assert.equal(b.readUInt32LE(0),0x46546c67);const n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n).toString()),off=20+n+8;
 function attr(i){const a=j.accessors[i],v=j.bufferViews[a.bufferView],cls={5126:Float32Array,5123:Uint16Array,5125:Uint32Array,5121:Uint8Array}[a.componentType],count={VEC2:2,VEC3:3,VEC4:4,SCALAR:1}[a.type];assert.ok(cls&&count);const stride=v.byteStride??cls.BYTES_PER_ELEMENT*count,offset=off+(v.byteOffset??0)+(a.byteOffset??0),result=new cls(a.count*count),dv=new DataView(b.buffer,b.byteOffset,b.byteLength);
  const getter={5126:'getFloat32',5123:'getUint16',5125:'getUint32',5121:'getUint8'}[a.componentType];
  for(let k=0;k<a.count;k++)for(let c=0;c<count;c++)result[k*count+c]=dv[getter](offset+k*stride+c*cls.BYTES_PER_ELEMENT,true);
  return new T.BufferAttribute(result,count,a.normalized===true);
 }
 function geo(q){const g=new T.BufferGeometry(),names={POSITION:'position',NORMAL:'normal',TEXCOORD_0:'uv',TANGENT:'tangent',JOINTS_0:'skinIndex',WEIGHTS_0:'skinWeight',COLOR_0:'color'};
 for(const [k,i]of Object.entries(q.attributes))if(names[k])g.setAttribute(names[k],attr(i));g.setIndex(attr(q.indices));return g;}
 return {j,geo};
}
function mean(arr){return arr[0].map((x,k)=>arr.reduce((n,c)=>n+c[k],0)/arr.length);}
function rgb(attr,i){return [attr.getX(i),attr.getY(i),attr.getZ(i)]}
const out=[];
for(const team of [0,1]){
 const a=glb(p+'/assets/roles/worker-team'+team+'.glb',pins[team]),src=a.geo(a.j.meshes[0].primitives[0]),prior=r20.workwearGeometry(src,team).geometry,pos=prior.getAttribute('position'),uv=prior.getAttribute('uv');
 for(const variant of [0,1,2]){
  const x=r26.makeWorkwardrobe(prior,team,variant),y=r34.makeWorkwardrobe(prior,team,variant),old=x.geometry,next=y.geometry,oc=old.getAttribute('color'),nc=next.getAttribute('color'),bc=prior.getAttribute('color'),t0=[],t1=[],sl=[],skin=[];
  for(const k of Object.keys(prior.attributes)){if(k!=='color'){assert.deepEqual(next.getAttribute(k).array,prior.getAttribute(k).array);assert.deepEqual(old.getAttribute(k).array,next.getAttribute(k).array)}}
  assert.deepEqual(next.index.array,src.index.array);assert.deepEqual(x.counts,y.counts);assert.deepEqual(y.faceCounts,x.faceCounts);assert.deepEqual(y.changed,[0,768,212,135]);
  for(let i=0;i<pos.count;i++){
   const u=uv.getX(i),v=uv.getY(i),xx=Math.abs(pos.getX(i)),yy=pos.getY(i),shirt=u>=.75&&u<1&&v>=.25&&v<.5,garment=shirt||(u>=.25&&u<.5&&v>=.25&&v<.5)||(u>=0&&u<.25&&v>=.5&&v<.75);
   if(!garment){assert.deepEqual(rgb(nc,i),rgb(bc,i));skin.push(i)}
   if(shirt&&xx<=.18&&yy>=.91&&yy<=1.28){t0.push(rgb(oc,i));t1.push(rgb(nc,i));}
   if(shirt&&xx>=.34&&yy>.9)sl.push(rgb(nc,i));
  }
  const oldMean=mean(t0),newMean=mean(t1),sleeves=mean(sl);assert.ok(t0.length>40&&sl.length>20);assert.equal(skin.length,8125);
  // Actual up-facing visible tunic body color: opposing faction hue separation.
  const diff=team===0?newMean[2]-newMean[0]:newMean[0]-newMean[2];assert.ok(diff>.10);assert.ok(sleeves.reduce((a,b)=>a+b,0)>newMean.reduce((a,b)=>a+b,0)*1.15);
  out.push({team,variant,actualBodyVertices:pos.count,untouchedNonGarment:skin.length,garmentVertices:y.counts.slice(1),garmentFaces:y.faceCounts.slice(1),bodyTriangles:src.index.count/3,torsoSampleVertices:t0.length,sleeveSampleVertices:sl.length,oldMeanLinear:oldMean,newMeanLinear:newMean,newSleeveLinear:sleeves,dominantFactionSeparation:diff,noGeometrySkinUVIndexChange:true});
  old.dispose();next.dispose();
 }
 prior.dispose();src.dispose();
}
function genShield(text,team){let a=text.indexOf('const heraldicShieldMaterials=new Map();'),b=text.indexOf('function applyActualShieldArt',a);assert.ok(a>=0&&b>a);return new Function('T','team',text.slice(a,b)+'\nreturn detailedShieldMaps(team);')(T,team);}
const original=readFileSync(p+'/runtime/compatibility-expansion-r33-scene.mjs','utf8'),after=readFileSync(candidate?candidate+'/runtime/compatibility-expansion-r34-scene.mjs':new URL('./scene-transformed.mjs',import.meta.url),'utf8'),shields=[];
for(const team of [0,1]){
 const q=glb(p+'/assets/roles/spear-team'+team+'.glb',spearPins[team]),front=q.j.meshes.flatMap(m=>m.primitives).filter(x=>q.j.accessors[x.attributes.POSITION].count===552);assert.equal(front.length,1);const geometry=q.geo(front[0]),old=genShield(original,team),now=genShield(after,team);
 const a=old.color.image.data,b=now.color.image.data;
 const pix=(data,x,y)=>Array.from(data.subarray(4*(y*256+x),4*(y*256+x)+3));
 let changed=0,pale=0;for(let y=0;y<256;y++)for(let x=0;x<256;x++){const i=(y*256+x)*4;assert.equal(a[i+3],b[i+3]);if(a.slice(i,i+3).some((v,k)=>v!==b[i+k]))changed++;if(Math.abs(x-127)<16&&(y<37||y>218)&&b[i]>a[i]+20)pale++;}
 assert.ok(changed>25000&&pale>500);for(const maps of [old,now])for(const k of ['color','normal','packed'])assert.equal(maps[k].image.data.length,256*256*4);
 const beforeCrest=pix(a,127,127),newCrest=pix(b,127,127);assert.ok(newCrest.every((v,i)=>Math.abs(v-beforeCrest[i])<25));
 shields.push({team,actualSourceFaceVertices:geometry.getAttribute('position').count,actualSourceFaceTriangles:geometry.index.count/3,changedPixels:changed,widePaleSamplePixels:pale,oldSolarCrestRgb:beforeCrest,newSolarCrestRgb:newCrest,existingTextureDims:[256,256],sourceRigAndGeometryUntouched:true});
 geometry.dispose();for(const maps of [old,now])for(const k of ['color','normal','packed'])maps[k].dispose();
}
console.log(JSON.stringify({scope:'Actual exact authored reusable worker and spear source GLBs, detached real Three geometry and texture generation; not live rendering or iPhone quality proof',workerVariants:out,shieldVariants:shields,extraDraws:0},null,2));
