/** Detached CPU-only map/geometry/light tests. No browser, render or device claim. */
import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import {createHash} from 'node:crypto';
const root=process.argv[2]??'/tmp/vc-r39-candidate/package',threeURL=import.meta.resolve('three/webgpu');
registerHooks({resolve(s,c,n){if(s==='three/webgpu')return {url:threeURL,shortCircuit:true};if(s==='./compatibility-r28-caster-bounds.mjs'&&c.parentURL?.includes('daylight-r40'))return {url:pathToFileURL(path.join(root,'runtime',s.slice(2))).href,shortCircuit:true};return n(s,c)}});
const old=await import(pathToFileURL(path.join(root,'runtime','compatibility-r36-crafted-masonry.mjs')).href);
const patched=process.argv[3]?pathToFileURL(path.join(process.argv[3],'runtime')+'/').href:new URL('./generated/',import.meta.url).href;
const now=await import(patched+'compatibility-r40-mason-daylight.mjs');
const {createLiveDirectedDaylight}=await import(patched+'compatibility-daylight-r40.mjs');
const T=await import('three/webgpu');
const r0=old.craftedRoofMaps(),r1=now.craftedRoofMaps(),m0=old.craftMasonryMaps(),m1=now.craftMasonryMaps();
const linear=x=>{x/=255;return x<.04045?x/12.92:((x+.055)/1.055)**2.4};
function stats(a){const ys=[];let rgb=[0,0,0],l=0;
 for(let j=0;j<a.length;j+=4){assert.equal(a[j+3],255);let y=.2126*linear(a[j])+.7152*linear(a[j+1])+.0722*linear(a[j+2]);ys.push(y);for(let k=0;k<3;k++)rgb[k]+=a[j+k];l+=y}
 ys.sort((a,b)=>a-b);return {meanRGB:rgb.map(x=>x/ys.length),meanLinearY:l/ys.length,p10:ys[Math.floor(.10*ys.length)],p90:ys[Math.floor(.90*ys.length)]};
}
let s={};
for(const [k,a,b] of [['slate',r0.slate,r1.slate],['clay',r0.clay,r1.clay],['limestone',m0.mineral,m1.mineral]]){
 assert.equal(a.length,b.length);s[k]={prior:stats(a),next:stats(b),sha256:createHash('sha256').update(b).digest('hex')};
 assert.ok(s[k].next.meanLinearY>s[k].prior.meanLinearY);assert.ok(s[k].next.p90>s[k].next.p10+.01);
}
assert.ok(s.slate.next.meanRGB[2]>s.slate.next.meanRGB[0]+15,'blue-grey not charcoal');
assert.ok(s.limestone.next.meanRGB[0]>s.limestone.next.meanRGB[2]+10,'warm limestone');
assert.ok(s.clay.next.meanRGB[0]>s.clay.next.meanRGB[2]+60,'distinct clay');
for(const k of ['slate','clay','stone','curtain','dressed','oak','daub','lead']){
 const p=[];for(let i=0;i<12;i++)for(let j=0;j<10;j++){const c=Array(3).fill(.22+i*.06),pos=[Math.sin(i)*2,j*.34,Math.cos(j)*2],n=[0,1,0];const v=now.surfaceGrade(c,pos,n,k);assert.ok(v.every(x=>x>=.02&&x<=1&&Number.isFinite(x)));p.push(v);}
 assert.ok(p.length===120);
}
const group=new T.Group(),g0=new T.BufferGeometry();
g0.setAttribute('position',new T.Float32BufferAttribute([0,.4,0,.25,.4,0,0,.4,.25],3));
g0.setAttribute('normal',new T.Float32BufferAttribute([0,1,0,0,1,0,0,1,0],3));
g0.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,0,1],2));g0.setAttribute('color',new T.Float32BufferAttribute(Array(9).fill(.55),3));g0.setIndex([0,1,2]);
const tex=new T.DataTexture(new Uint8Array([180,180,180,255]),1,1);
const donor=new T.MeshStandardMaterial({map:tex,normalMap:tex,roughnessMap:tex,vertexColors:true});
const names=['actual-original-warden-roof','r4-warden-slate','r9-warden-gateway-slate','r10-armoury-slate','actual-original-warden-lead','actual-original-warden-stone','actual-original-warden-dressed','actual-original-warden-timber','actual-original-warden-daub','actual-r270-connected-crenellated-curtain-and-arched-gatehouse','r9-warden-gateway-stone','r10-armoury-stone'];
for(const name of names){const m=new T.Mesh(g0,donor);m.name=name;group.add(m)}
const api=now.createR40MasonDaylight(),result=api.augment(group,{actualR34QualifiedTotalTriangles:36413,actualR34RoofLantern:{actualAddedTriangles:882}});
assert.equal(result.actualArchitecturalMaterialProfile,'r40-silver-slate-limewashed-ashlar');assert.equal(result.actualRoofBatches,4);assert.equal(result.actualAddedTriangles,0);assert.equal(result.actualAddedDraws,0);assert.equal(result.actualAddedTextureSamplesPerDraw,0);assert.equal(group.children.length,names.length);
for(const node of group.children){assert.deepEqual(node.geometry.getAttribute('position').array,g0.getAttribute('position').array);assert.deepEqual(node.geometry.getAttribute('normal').array,g0.getAttribute('normal').array);assert.deepEqual(node.geometry.index.array,g0.index.array);assert.ok(node.material.map&&node.material.normalMap&&node.material.roughnessMap);}
assert.equal(result.actualMasonryBatches,3);
api.dispose();tex.dispose();donor.dispose();g0.dispose();
const scene=new T.Scene(),sun=new T.DirectionalLight(),hemisphere=new T.HemisphereLight(),camera=new T.OrthographicCamera(-10,10,10,-10,.1,150);scene.add(sun,sun.target,hemisphere);camera.position.set(-15,15,12);camera.lookAt(0,0,0);camera.updateMatrixWorld(true);
const renderer={backend:{isWebGLBackend:true},shadowMap:{enabled:false}};
const apiLight=createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality:'tevy-current',shadowMapSize:512,softwareNoShadow:true});
const before=[...camera.matrixWorld.elements,...camera.projectionMatrix.elements];const receipt=apiLight.update(camera,{active:true,session:1,sequence:2,tick:3,view:{focus:[0,0,0]}});assert.deepEqual([...camera.matrixWorld.elements,...camera.projectionMatrix.elements],before);assert.equal(receipt.lighting.actualR40BalancedDaylight,true);assert.equal(receipt.lighting.solar_altitude_deg,36);assert.equal(receipt.actualR29SoftwareShadowOmitted,true);assert.equal(renderer.shadowMap.enabled,false);assert.equal(scene.children.length,3);assert.ok(sun.intensity===3&&hemisphere.intensity===1.55);
console.log(JSON.stringify({scope:'detached exact original map generators, synthetic mesh bucket and synthetic software light rig only; no browser render or device proof',mapStats:s,gradedVertices:result.actualGradedVertices,checkedPhysicalMeshBuckets:names.length,gradeSamples:960,geometryIdentity:true,materialSamplerCountUnchanged:true,lightsPreserved:3,actualSoftwareProfileShape:receipt.lighting,marker:result.actualArchitecturalMaterialProfile,passed:true},null,2));
