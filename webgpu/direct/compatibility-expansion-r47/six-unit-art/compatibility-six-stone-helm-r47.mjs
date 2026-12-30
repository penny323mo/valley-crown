/** Genuine existing licensed Vinish helmet only. Stone spear's exact native
 * actor/body/skin/gear and clips retained. No donor body, sword, animation,
 * gameplay, actor creation or guessed motion. */
export const HELM_PROFILE='r47-vinish-stone-spear-kettle-helm/1';
export const HELM_PIN=Object.freeze({file:'roles/donor-man-at-arms.glb',bytes:1255176,sha256:'bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'});
export const SPEAR_PIN=Object.freeze({sha256:'10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293',triangles:8545,helmetTriangles:316});
export const CREDITS=Object.freeze({creator:'Vinish.Dev',asset:'Man-at-Arms',license:'CC BY 4.0',sourceURL:'https://vinish.dev/free-3d-models/knights',originalURL:'https://vinish-models.pages.dev/knights/man-at-arms.glb',licenseURL:'https://creativecommons.org/licenses/by/4.0/',notice:'assets/licenses/art/frontier_donor/ASSET-CREDITS.txt',changes:'Existing reduced and atlased licensed donor. R47 retains only exact rigid Head armour shell/brim/rim triangles, .92 fixed fit to original Stone spear Head socket; original donor body, face, sword and animations excluded.'});
const MAPS=['map','normalMap','roughnessMap','metalnessMap'],NAME='r47:authored-kettle-helmet';
const need=(v,m)=>{if(!v)throw Error('R47 Stone helm '+m);},finite=Number.isFinite;
const close=(a,b,tol=1e-5)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>finite(x)&&Math.abs(x-b[i])<tol);
const FIT=Object.freeze({scale:.92,brimY:1.744,sourceBrimY:1.662,targetZ:-.005});
const CLIPS=Object.freeze({attack:1,death:1.5,hit:.4166666567325592,idle:2.4166667461395264,walk:.8333333134651184});
export function inspectHelm(bytes){
 const b=new DataView(bytes);need(b.byteLength===HELM_PIN.bytes&&b.getUint32(0,true)===0x46546c67&&b.getUint32(4,true)===2&&b.getUint32(8,true)===b.byteLength&&b.getUint32(16,true)===0x4e4f534a,'exact donor GLB header');
 const j=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,b.getUint32(12,true))));
 need(j.meshes.length===1&&j.meshes[0].name==='Man_At_Arms'&&j.meshes[0].primitives.length===1&&j.skins.length===1&&j.skins[0].joints.length===17&&j.nodes[j.skins[0].joints[4]].name==='Head','exact source articulated donor');
 const p=j.meshes[0].primitives[0],m=j.materials[p.material];
 need(j.accessors[p.indices].count===6199*3&&Object.keys(p.attributes).sort().join(',')==='JOINTS_0,NORMAL,POSITION,TEXCOORD_0,WEIGHTS_0'&&j.accessors[p.attributes.POSITION].count===12346,'source triangle/attributes');
 need(j.images.map(x=>x.name).join(',')==='normal,base,metal-rough'&&j.images.every(x=>x.mimeType==='image/png'&&Number.isSafeInteger(x.bufferView)&&!x.uri),'original embedded atlas maps');
 need(m.name==='Mobile single PBR atlas'&&m.normalTexture&&m.pbrMetallicRoughness.baseColorTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture&&!m.occlusionTexture,'original PBR source');
 return {mesh:j.meshes[0].name,sourceTriangles:6199,headJointIndex:4,sourceAtlasImageNames:j.images.map(x=>x.name),sourceMapKeys:MAPS,sourceMaterial:m.name,donorAnimations:j.animations.map(x=>x.name)};
}
const getters=['getX','getY','getZ','getW'];
function headWeight(g,v,i){const joints=g.attributes.skinIndex,weights=g.attributes.skinWeight;return getters.reduce((n,k)=>n+(joints[k](v)===i?weights[k](v):0),0);}
function triangleComponents(g,idx){
 const p=g.attributes.position,parents=new Map(),weld=new Map();
 function find(i){if(!parents.has(i))parents.set(i,i);let v=i;while(parents.get(v)!==v)v=parents.get(v);while(parents.get(i)!==i){const k=parents.get(i);parents.set(i,v);i=k;}return v;}
 function union(a,b){a=find(a);b=find(b);if(a!==b)parents.set(b,a);}
 for(const v of idx){find(v);const key=[p.getX(v),p.getY(v),p.getZ(v)].map(x=>Math.round(x*100000)).join(',');if(weld.has(key))union(v,weld.get(key));else weld.set(key,v);}
 for(let i=0;i<idx.length;i+=3){union(idx[i],idx[i+1]);union(idx[i+1],idx[i+2]);}
 const components=new Map();
 for(let i=0;i<idx.length;i+=3){const key=find(idx[i]);if(!components.has(key))components.set(key,[]);components.get(key).push(...idx.slice(i,i+3));}
 return [...components.values()].map(c=>c.length/3).sort((a,b)=>b-a);
}
export function extractAuthoredHelm(T,root,doc){
 const meshes=[];root.traverse(n=>{if(n.isMesh)meshes.push(n);});
 const m=meshes[0],g=m?.geometry;need(meshes.length===1&&m.isSkinnedMesh&&g.index.count===6199*3&&g.attributes.position.count===12346&&m.skeleton.bones[4]?.name==='Head'&&m.material?.isMeshStandardMaterial&&m.material.name===doc.sourceMaterial,'exact decoded skinned donor');
 const uv=g.attributes.uv,selected=[];
 for(let i=0;i<g.index.count;i+=3){
  const ids=[g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2)];
  if(ids.every(v=>headWeight(g,v,4)>.999&&Math.abs(uv.getX(v)-.5078125)<1e-7&&Math.abs(uv.getY(v)-.2578125)<1e-7))selected.push(...ids);
 }
 need(selected.length===1840*3&&triangleComponents(g,selected).join(',')==='1120,432,288','exact rigid helmet shell+brim+rim islands, no face/armour/body');
 const remap=new Map(),positions=[],normals=[],uvs=[],indices=[];
 for(const v of selected){
  if(!remap.has(v)){
   remap.set(v,remap.size);
   positions.push(...getters.slice(0,3).map(k=>g.attributes.position[k](v)));normals.push(...getters.slice(0,3).map(k=>g.attributes.normal[k](v)));uvs.push(uv.getX(v),uv.getY(v));
  }
  indices.push(remap.get(v));
 }
 const geometry=new T.BufferGeometry();geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));geometry.setAttribute('normal',new T.Float32BufferAttribute(normals,3));geometry.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));geometry.setIndex(indices);geometry.computeBoundingBox();
 const bounds=[geometry.boundingBox.min.toArray(),geometry.boundingBox.max.toArray()];
 need(close(bounds[0],[-.20851429,1.6576071,-.21288812])&&close(bounds[1],[.20851429,1.8257715,.22916228]),'exact extracted original helm local bounds');
 return {geometry,material:m.material,sourceGeometry:g,sourceBounds:bounds,sourceTriangles:1840,sourceComponentTriangles:[1120,432,288],sourceVertexCount:remap.size};
}
export async function loadSixStoneHelm({T,GLTFLoader,assetBase,pinned}){
 const bytes=await pinned(assetBase,HELM_PIN),doc=inspectHelm(bytes),g=await new GLTFLoader().parseAsync(bytes,new URL('.',new URL(HELM_PIN.file,assetBase)).href);
 let t;
 try{
  t=extractAuthoredHelm(T,g.scene,doc);
  need(MAPS.every(k=>t.material[k]?.isTexture)&&!t.material.aoMap,'original decoded material maps');
  // Atlas is an exact constant steel swatch on the extracted triangles.
  // Do not claim detailed normal texture variation across this helmet.
  t.proof={profile:HELM_PROFILE,donorSha:HELM_PIN.sha256,donorBytes:HELM_PIN.bytes,sourceTriangles:1840,sourceComponentTriangles:t.sourceComponentTriangles,sourceVertexCount:t.sourceVertexCount,sourceBounds:t.sourceBounds,sourceCredit:CREDITS,sourceMapKeys:MAPS,sourceAtlasConstantUV:[.5078125,.2578125],actualOriginalMapsRetained:true,sourceUVAndNormalsRetained:true,sourceOnlyHelmetNoDonorBodyOrAnimation:true,sourceOriginalMaterialName:t.material.name,sourceDrawMeshCount:1};
  return t;
 }catch(e){if(t)disposeSixStoneHelm(t);else g.scene.traverse(n=>{if(n.isMesh){n.geometry?.dispose();n.material?.dispose();}});throw e;}
 finally{g.scene.traverse(n=>{if(n.isMesh)n.geometry?.dispose();});}
}
function coverScalp(geometry,body){
 const p=body.geometry.attributes.position,upper=[];
 for(let i=0;i<p.count;i++)if(p.getY(i)>=1.74&&p.getY(i)<1.95&&Math.abs(p.getX(i))<.2){need(headWeight(body.geometry,i,6)>.999,'upper scalp not exact rigid Head');upper.push([p.getX(i),p.getY(i),p.getZ(i)]);}
 need(upper.length===130,'exact original upper scalp vertex count');
 const v=geometry.attributes.position,index=geometry.index,tri=[];
 for(let i=0;i<index.count;i+=3){
  const ids=[index.getX(i),index.getX(i+1),index.getX(i+2)],a=ids.map(j=>[v.getX(j),v.getY(j),v.getZ(j)]);
  const d=(a[1][2]-a[2][2])*(a[0][0]-a[2][0])+(a[2][0]-a[1][0])*(a[0][2]-a[2][2]);if(Math.abs(d)>1e-10)tri.push({a,d});
 }
 let min=Infinity;
 for(const [x,y,z] of upper){let top=-Infinity;for(const {a,d} of tri){
  const u=((a[1][2]-a[2][2])*(x-a[2][0])+(a[2][0]-a[1][0])*(z-a[2][2]))/d,w=((a[2][2]-a[0][2])*(x-a[2][0])+(a[0][0]-a[2][0])*(z-a[2][2]))/d,k=1-u-w;
  if(Math.min(u,w,k)>=-1e-5)top=Math.max(top,u*a[0][1]+w*a[1][1]+k*a[2][1]);
 }need(finite(top)&&top-y>.003,'upper scalp lacks authored helmet top-ray coverage');min=Math.min(min,top-y);}
 return {upperScalpVertices:upper.length,aboveScalpTopRays:upper.length,minimumTopRayClearanceBodyUnits:min,scope:'upper rigid Head vertex rays upward to donor shell only; not full face/limb collision proof'};
}
export function prepareStoneSpearTemplate({T,base,donor,cloneSkeleton}){
 need(base.row?.key==='actor:spear:0'&&base.row.sha256===SPEAR_PIN.sha256&&base.triangles===SPEAR_PIN.triangles&&donor.proof?.donorSha===HELM_PIN.sha256,'exact native Stone spear body and donor identity');
 need(base.animations.length===Object.keys(CLIPS).length&&base.animations.every(c=>Object.hasOwn(CLIPS,c.name)&&Math.abs(c.duration-CLIPS[c.name])<1e-5&&!c.tracks.some(t=>t.name.includes('_MeshInstance3D_7'))),'all original native source clips unchanged, no removed attachment track');
 if(donor.variant)return donor.variant;
 const root=cloneSkeleton(base.source);root.updateMatrixWorld(true);
 const candidates=[];root.traverse(n=>{if(n.isSkinnedMesh&&n.geometry.index?.count===4981*3)candidates.push(n);});
 const body=candidates[0],head=body?.skeleton?.bones[6],old=head?.children.find(n=>n.name==='_MeshInstance3D_7');
 need(candidates.length===1&&body.skeleton.bones.length===25&&head?.name==='Head'&&head.children.length===1&&old?.isMesh&&!old.isSkinnedMesh&&old.geometry.index?.count===316*3,'exact old Stone helmet / animated Head socket');
 const bs=new T.Vector3();body.getWorldScale(bs);need(close(bs.toArray(),[.761600011253357,.761600011253357,.761600011253357]),'exact inherited body render scale');
 const oldBounds=new T.Box3().setFromObject(old,true);const oldSize=oldBounds.getSize(new T.Vector3()).toArray();
 need(close(oldSize,[.1641895220221549,.16679040783258743,.20791678719271133]),'exact old native template helmet dimensions');
 const transform=new T.Matrix4().compose(new T.Vector3(0,FIT.brimY-FIT.sourceBrimY*FIT.scale,FIT.targetZ),new T.Quaternion(),new T.Vector3(FIT.scale,FIT.scale,FIT.scale));
 const fitted=donor.geometry.clone().applyMatrix4(transform),coverage=coverScalp(fitted,body);
 const bodyToHead=head.matrixWorld.clone().invert().multiply(body.matrixWorld);fitted.applyMatrix4(bodyToHead);fitted.computeBoundingSphere();
 // The original body/skin/materials, prop_spear, prop_shield and every other
 // child are untouched. Exactly one old rigid attachment replaced.
 head.remove(old);const helm=new T.Mesh(fitted,donor.material);helm.name=NAME;head.add(helm);root.updateMatrixWorld(true);
 const newBounds=new T.Box3().setFromObject(helm,true),newSize=newBounds.getSize(new T.Vector3()).toArray();
 let triangles=0;root.traverse(n=>{if(n.isMesh)triangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;});
 need(triangles===SPEAR_PIN.triangles-SPEAR_PIN.helmetTriangles+1840&&newSize[0]>oldSize[0]*1.65,'one authentic wider source helmet replaces procedural mesh');
 donor.variant={source:root,animations:base.animations,row:base.row,triangles,geometry:fitted,proof:{...donor.proof,baseSourceSha:SPEAR_PIN.sha256,assetShaScope:'native body GLB source retained, donor SHA separately provided',baseSourceTriangles:SPEAR_PIN.triangles,oldHelmetTriangles:316,actualActorTriangles:triangles,addedTriangles:1524,oldHelmetSourceWorldSize:oldSize,newHelmetSourceWorldSize:newSize,fit:FIT,coverage,oldAttachmentRemoved:old.name,nativeSocket:'Head',nativeRigClipsRetained:Object.keys(CLIPS),nativeSpearAndShieldAndBodyPreserved:true,noNewActorOrNativeMutation:true,nativeRenderScaleUnchanged:true,addedSourceMeshDrawSlots:0,actualDrawCallsNotMeasured:true}};
 return donor.variant;
}
export function eligibleNativeStoneSpear(a,row,base){
 const v=row.visual,c=base.animations.find(x=>x.name===v?.clip);
 return Boolean(a.active&&a.rows?.actors?.includes(row)&&row.kind==='spear'&&row.team===0&&v?.faction==='wardens'&&v.native_farmer===false&&c&&Object.hasOwn(CLIPS,c.name)&&finite(v.phase)&&v.phase>=0&&v.phase<=c.duration+1e-5&&typeof v.playing==='boolean'&&finite(v.speed)&&v.speed>=0);
}
export function nativeHelmWitness(node,mixer,row,variant,pose,playing){
 if(!pose||!mixer||row.kind!=='spear'||row.team!==0)return null;
 const v=row.visual,clip=variant.animations.find(c=>c.name===v?.clip),helm=node.getObjectByName(NAME),head=helm?.parent;
 if(!clip||playing!==clip.name||head?.name!=='Head'||helm.geometry!==variant.geometry||node.rotation.y!==(row.yaw??0)||!close(node.position.toArray(),row.world)||!finite(mixer.time)||Math.abs(mixer.time-v.phase)>1e-5)return null;
 const action=mixer.existingAction(clip);if(!action||!finite(action.time))return null;
 const endpointWrap=Math.abs(v.phase-clip.duration)<1e-5&&Math.abs(action.time)<1e-5;
 if(!endpointWrap&&Math.abs(action.time-v.phase)>1e-5)return null;
 node.updateMatrixWorld(true);const headMatrix=head.matrixWorld.elements.slice(),helmMatrix=helm.matrixWorld.elements.slice();
 if(!headMatrix.every(finite)||!helmMatrix.every(finite)||!close(headMatrix,helmMatrix))return null;
 return {...variant.proof,nativeActorId:row.id,nativeActorKind:row.kind,nativeTeam:row.team,nativeFaction:v.faction,nativeWorld:row.world.slice(),nativeYaw:row.yaw??0,nativeClip:v.clip,nativePhase:v.phase,nativePlaying:v.playing,nativeSpeed:v.speed,actualAppliedMixerTime:mixer.time,actualActionTime:action.time,clipEndpointWrapped:endpointWrap,exactNativeClipAndPhase:true,actualHeadWorldMatrix:headMatrix,actualHelmWorldMatrix:helmMatrix,actualHeadAttachment:true};
}
export function disposeSixStoneHelm(t){
 t?.geometry?.dispose();t?.variant?.geometry?.dispose();
 const m=t?.material,seen=new Set(),images=new Set();if(m){for(const k in m){const tex=m[k];if(tex?.isTexture&&!seen.has(tex)){seen.add(tex);if(tex.image?.close)images.add(tex.image);tex.dispose();}}m.dispose();}for(const image of images)image.close();
}
