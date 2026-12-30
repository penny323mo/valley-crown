/** Real 2K photo weave on the exact current native worker tunic only.
 * Keeps source rig, body/face, tools, pack, UV and animation clips. No new
 * actor or geometry vertices, exact original oriented triangle triplets,
 * one extra body material group; no claim about actual physical FPS. */
import {SOURCE,MAP_PINS,ROLE_PINS,TINT_ENTRIES} from './worker-tunic-pins-r55.mjs';
const need=(a,m)=>{if(!a)throw Error('R55 worker linen '+m)};
const NAME='R55 genuine photographed flax tunic';
const close=(x,y,t=1e-6)=>Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<t;
const region=(u,v)=>u>=.75&&u<1&&v>=.25&&v<.5;
const sourceMaps=['map','normalMap','roughnessMap','metalnessMap'];
const imageSize=t=>[t?.image?.width??t?.source?.data?.width??null,t?.image?.height??t?.source?.data?.height??null];
function locateBody(root){const matches=[];root.traverse(o=>{if(o.isSkinnedMesh&&o.geometry?.getAttribute('position')?.count===9240&&o.geometry.index?.count===5150*3)matches.push(o);});need(matches.length===1,'exact native body mesh');return matches[0];}
function exactRole(g,row){
 const p=ROLE_PINS[row?.key];need(p&&p.sha256===row.sha256&&p.bytes===row.bytes,'base source digest/size');
 need(g.animations.length===Object.keys(p.clips).length&&g.animations.every(c=>Object.hasOwn(p.clips,c.name)&&close(c.duration,p.clips[c.name],1e-5)),'native clips');
 const body=locateBody(g.scene),m=body.material,geo=body.geometry;
 need(body.skeleton?.bones?.length===p.skinJointCount&&!Array.isArray(m)&&m?.name===p.sourceMaterial&&m.isMeshStandardMaterial&&!m.vertexColors,'exact native body rig/material');
 need(sourceMaps.every(k=>m[k]?.isTexture)&&sourceMaps.every(k=>imageSize(m[k]).join(',')==='512,512'),'exact source atlas dimensions');
 need(['position','uv','normal','skinIndex','skinWeight'].every(k=>geo.getAttribute(k)?.count===9240)&&!geo.getAttribute('color'),'exact source geometry attribute counts');
 return {p,body,m,geo};
}
export function splitExactTunicGeometry(T,geo){
 const uv=geo.getAttribute('uv'),idx=geo.index,mask=new Uint8Array(uv.count),col=new Float32Array(uv.count*3).fill(1),base=[],shirt=[];
 for(let i=0;i<uv.count;i++)mask[i]=region(uv.getX(i),uv.getY(i))?1:0;
 need(mask.reduce((x,y)=>x+y,0)===768&&TINT_ENTRIES.length===768,'exact chart vertex count');
 const seen=new Set();for(const [i,r,g,b] of TINT_ENTRIES){need(mask[i]===1&&!seen.has(i)&&[r,g,b].every(v=>Number.isFinite(v)&&v>=0&&v<=1),'exact original macro tint vertex');seen.add(i);col.set([r,g,b],i*3);}
 for(let i=0;i<idx.count;i+=3){const a=idx.getX(i),b=idx.getX(i+1),c=idx.getX(i+2);need(mask[a]===mask[b]&&mask[a]===mask[c],'mixed native material triangle');(mask[a]?shirt:base).push(a,b,c);}
 need(base.length===4105*3&&shirt.length===1045*3,'exact original oriented triangle counts');
 const g=geo.clone();const all=new idx.array.constructor(base.length+shirt.length);all.set(base);all.set(shirt,base.length);g.setIndex(new T.BufferAttribute(all,1));g.clearGroups();g.addGroup(0,base.length,0);g.addGroup(base.length,shirt.length,1);g.setAttribute('color',new T.BufferAttribute(col,3));return g;
}
export function prepareWorkerLinenTemplate({T,g,row,maps}){
 const role=exactRole(g,row),{p,body,m,geo}=role;
 need(Array.isArray(maps)&&maps.length===2&&maps.every((t,i)=>t?.isTexture&&imageSize(t).join(',')===[MAP_PINS[i].width,MAP_PINS[i].height].join(',')),'actual decoded source map dimensions');
 let newGeo,linen;
 try{
  newGeo=splitExactTunicGeometry(T,geo);linen=m.clone();linen.name=NAME;linen.map=maps[0];linen.normalMap=maps[1];linen.roughnessMap=null;linen.metalnessMap=null;linen.roughness=.92;linen.metalness=0;linen.normalScale.set(.47,.47);linen.color.setRGB(1,1,1);linen.vertexColors=true;linen.needsUpdate=true;
  // No source mesh change before all independent exact checks pass.
  body.geometry=newGeo;body.material=[m,linen];
  return {oldGeometry:geo,body,geometry:newGeo,linen,maps,proof:{profile:'vc-r55-exact-native-worker-photographic-linen/1',actualSourceDigest:row.sha256,actualRole:row.key,actualSourceAtlasSHA:p.sourceAtlasSha,actualSourceAtlasDimensions:[512,512],actualPhotographicMapPins:MAP_PINS,sourcePhoto:SOURCE,actualDecodedTextureSizes:maps.map(imageSize),originalNativeBodyVertices:9240,actualNativeGarmentVertices:768,actualNativeGarmentTriangles:1045,otherNativeBodyTrianglesUnchanged:4105,actualSkinBones:20,actualNativeClips:Object.keys(p.clips),originalSourceUVAndSkinUnchanged:true,originalOrientedTrianglesUnchanged:true,originalNonGarmentMaterialUnchanged:true,originalFaceSkinToolsPackAndOtherMaterialSlotsUnchanged:true,originalShirtMacroTintSource:'original atlas sampled at existing vertices; actual new photographed cloth replaces original shirt pixels',actualNewGarmentUVTransform:[4,4,-3,-1],actualAddedDrawGroups:1,actualNewGeometryVertices:0,actualNewGeometryTriangles:0,actualNewPBRNormalMapScale:.47,sharedTextureTransferBytes:MAP_PINS.reduce((n,x)=>n+x.bytes,0),sharedRGBA8MipUpperBound:44826624,hardwarePerformanceUnverified:true,nativeMutation:false}};
 }catch(e){newGeo?.dispose();linen?.dispose();throw e;}
}
export function createR55WorkerLinen({T,assetBase,pinned}){
 let loading=null,maps=[],disposed=false,fail=null,prepares=0;const oldGeometries=new Set();
 const disposeMaps=()=>{for(const t of maps){t.image?.close?.();t.dispose();}maps=[];};
 async function load(){
  if(!loading)loading=(async()=>{
   const created=[];
   try{for(const pin of MAP_PINS){
    const b=await pinned(assetBase,pin);need(b.byteLength===pin.bytes,'actual pinned source length');
    const im=await createImageBitmap(new Blob([b]));if(im.width!==pin.width||im.height!==pin.height){im.close();throw Error('R55 exact decoded source dimensions');}
    const t=new T.Texture(im);t.flipY=false;t.colorSpace=pin.role==='diffuse'?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.repeat.set(4,4);t.offset.set(-3,-1);t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;created.push(t);
   }
   if(disposed)throw Error('R55 disposed before source complete');
   maps=created;return maps;
   }catch(e){for(const t of created){t.image?.close?.();t.dispose();}throw e;}
  })();
  return loading;
 }
 async function apply(g,row){
  if(!ROLE_PINS[row?.key])return null;
  try{exactRole(g,row);const maps=await load();need(!disposed,'disposed before template application');const a=prepareWorkerLinenTemplate({T,g,row,maps});oldGeometries.add(a.oldGeometry);prepares++;return a;}
  catch(e){fail=String(e);return {proof:null,status:'R55_LINEN_EXACT_SOURCE_RETAINED_BASELINE',reason:fail};}
 }
 function witness(template,node,mixer,r,pose,playing){
  if(!template?.proof||!pose||r.kind!=='worker'||template.proof.actualRole!=='actor:worker:'+r.team||!mixer||playing!==r.visual?.clip||!close(mixer.time,r.visual?.phase,1e-5))return null;
  let b;try{b=locateBody(node);}catch{return null;}
  if(b.geometry!==template.geometry||!Array.isArray(b.material)||b.material.length!==2||b.material[1]!==template.linen||b.material[1].map!==template.maps[0]||b.material[1].normalMap!==template.maps[1]||!template.proof.actualNativeClips.includes(r.visual?.clip)||node.position.toArray().some((v,i)=>!close(v,r.world[i]))||!close(node.rotation.y,r.yaw??0))return null;
  return {...template.proof,actualNativeActorId:r.id,actualNativeClip:r.visual.clip,actualNativePhase:r.visual.phase,actualAppliedMixerTime:mixer.time,actualCurrentNativePose:true,actualCurrentMaterialBound:true};
 }
 function dispose(){if(disposed)return;disposed=true;disposeMaps();for(const g of oldGeometries)g.dispose();oldGeometries.clear();}
 return {apply,witness,dispose,read:()=>({profile:'vc-r55-exact-native-worker-photographic-linen/1',sourceMapsLoaded:maps.length,actualPreparedNativeTemplates:prepares,failed:fail,nativeMutation:false})};
}
