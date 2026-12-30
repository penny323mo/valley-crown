/** Exact current Stone compound surface rehabilitation, not new geometry or
 * native authority. Existing source-photo wall albedo/normal/ARM are licensed
 * CC0 material overrides; original Vinish decoded asset is checked first. */
import {loadSixKeepCourt,disposeSixKeepCourt,COMPOUND_PIN} from './compatibility-six-keep-court-r45.mjs';
export const MASONRY_PROFILE='r48-parallel-keep-original-uv-photo-masonry/1';
export const PINS=Object.freeze([
 Object.freeze({kind:'diffuse',file:'fort-masonry-r48/modular_fort_01_wall_diff_1k.jpg',bytes:89095,sha256:'1f23f1c2579db66f7ab6fe2761a386088d6d08a3be14658291c16bbd3e2674d1',color:true,width:512,height:512}),
 Object.freeze({kind:'normal',file:'fort-masonry-r48/modular_fort_01_wall_nor_gl_1k.jpg',bytes:97986,sha256:'116100efedc8f990668d3cfae1a333f1abe7ec6db320ffa9ac480572a03d156f',color:false,width:512,height:512}),
 Object.freeze({kind:'arm',file:'fort-masonry-r48/modular_fort_01_wall_arm_1k.jpg',bytes:70614,sha256:'4cfe98a10168a9dc121314606226bc040fd6e2b307c28d0913f209fa62604a9d',color:false,width:512,height:512}),
]);
export const CREDIT=Object.freeze({creator:'Rico Cilliers / Poly Haven',asset:'Modular Fort 01',license:'CC0-1.0',source:'https://polyhaven.com/a/modular_fort_01',licenseURL:'https://creativecommons.org/publicdomain/zero/1.0/',repositorySource:'rebuild/art/fort/FORT_CURTAIN_BASTION_PROVENANCE.json',repositorySourceSha:'581dc2f9992b39ed8454c1ec5d3553372896651091043433b0532760bcb74911',existingNotice:'assets/ash/notices/art__ASSET-CREDITS.md',existingNoticeSha:'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e'});
const TARGETS=Object.freeze({Stone:Object.freeze({triangles:4264,vertices:5868,uvScale:.38,color:[1.32,1.45,1.62],normalScale:.82,aoIntensity:.62}),Stone_Trim:Object.freeze({triangles:1361,vertices:1746,uvScale:.24,color:[1.62,1.73,1.90],normalScale:.68,aoIntensity:.48})});
const req=(v,m)=>{if(!v)throw Error('R48 exact masonry '+m);};
const positiveFinite=x=>Number.isFinite(x)&&x>0;
function enumerateMaterials(root){const rows=[];root.traverse(n=>{if(n.isMesh)rows.push(n);});return rows;}
function gatherTextures(root){const ts=new Set(),images=new Set();for(const n of enumerateMaterials(root)){for(const k in n.material){const t=n.material[k];if(t?.isTexture){ts.add(t);if(t.image)images.add(t.image);}}}return {ts,images};}
export function configureTexture(T,image,row){
 req(image&&image.width===row.width&&image.height===row.height,'exact decoded image dimensions '+row.kind);
 const t=new T.Texture(image);t.colorSpace=row.color?T.SRGBColorSpace:T.NoColorSpace;
 // GLTFLoader binds authored texcoord0 with flipY=false. Keep source UV
 // orientation, only reduce its positive sampling density on these 2 rows.
 t.flipY=false;t.channel=0;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=2;t.needsUpdate=true;return t;
}
async function loadTexture(T,assetBase,pinned,row){
 const b=await pinned(assetBase,row); // existing same-origin SHA/length check
 const bitmap=await createImageBitmap(new Blob([b],{type:'image/jpeg'}));
 try{return configureTexture(T,bitmap,row);}catch(e){bitmap.close?.();throw e;}
}
function disposeTextures(textures){
 const images=new Set();for(const t of new Set(textures)){if(!t)continue;if(t.image)images.add(t.image);t.dispose();}
 for(const im of images)im.close?.();
}
export function gradeKeepMasonry(T,t,textures,{runtimeVerified=false}={}){
 req(t?.actual_source_sha===COMPOUND_PIN.sha256&&t.actual_source_triangles===8570&&t.uniformScale===1.6&&t.wrapper?.name==='r45:licensed-stone-keep-compound','exact immutable geometry template');
 const sourceProof=t.proof;req(sourceProof?.actualOriginalMapsRetained===true&&sourceProof?.actualOriginalNormalsRetained===true&&sourceProof?.actualSourceTrianglesUnchanged===true&&sourceProof.sourceMaterialRows?.length===23&&sourceProof.actualExistingStoneBannerTint?.nativeTeamColor==='#71a8bb','original decoded material/source witness');
 req(textures.length===PINS.length&&new Set(textures).size===PINS.length&&textures.every((x,i)=>x?.isTexture&&x.image?.width===PINS[i].width&&x.image?.height===PINS[i].height&&x.colorSpace===(PINS[i].color?T.SRGBColorSpace:T.NoColorSpace)&&x.flipY===false&&x.channel===0&&x.wrapS===T.RepeatWrapping&&x.wrapT===T.RepeatWrapping),'exact texture material bindings');
 const meshes=enumerateMaterials(t.wrapper), work=[],oldMaps=new Set(),oldImages=new Set();
 req(meshes.length===23&&!meshes.some(n=>Array.isArray(n.material)||!n.material?.isMeshStandardMaterial),'exact original primitive rows');
 for(const [name,config] of Object.entries(TARGETS)){
  const target=meshes.filter(n=>n.material.name===name),src=sourceProof.sourceMaterialRows.filter(r=>r.name===name);
  req(target.length===1&&src.length===1&&src[0].triangles===config.triangles&&src[0].map===true&&src[0].normalMap===false&&src[0].roughnessMap===false&&src[0].metalnessMap===false&&src[0].aoMap===false,'one exact original albedo-only '+name);
  const n=target[0],g=n.geometry,m=n.material,uv=g.attributes.uv,p=g.attributes.position,normal=g.attributes.normal;
  req(g.index?.count===config.triangles*3&&p.count===config.vertices&&normal.count===p.count&&uv?.count===p.count&&uv.itemSize===2&&uv.array instanceof Float32Array&&m.map?.isTexture&&!m.normalMap&&!m.roughnessMap&&!m.aoMap&&!m.metalnessMap&&m.metalness===0,'exact decoded geometry and material '+name);
  req(positiveFinite(config.uvScale)&&config.uvScale<1,'positive coarsening only');
  const uvArray=new Float32Array(uv.count*2), oldBounds=[Infinity,Infinity,-Infinity,-Infinity];
  for(let i=0;i<uv.count;i++){
   const u=uv.getX(i),v=uv.getY(i);req(Number.isFinite(u)&&Number.isFinite(v),'finite authored texcoords');
   uvArray[2*i]=u*config.uvScale;uvArray[2*i+1]=v*config.uvScale;oldBounds[0]=Math.min(oldBounds[0],u);oldBounds[1]=Math.min(oldBounds[1],v);oldBounds[2]=Math.max(oldBounds[2],u);oldBounds[3]=Math.max(oldBounds[3],v);
  }
  req(oldBounds[0]<-1&&oldBounds[1]<-1&&oldBounds[2]>1&&oldBounds[3]>1,'authored repeating UV extent '+name);
  // No face selection, position, index, normal or UV topology changes:
  // the existing positive repeat coordinates are scaled uniformly.
  const attribute=new T.BufferAttribute(uvArray,2), report={material:name,triangles:config.triangles,vertices:uv.count,uvScale:config.uvScale,originalUVBounds:oldBounds,scaledUVBounds:oldBounds.map(x=>x*config.uvScale),nativeMetresUnchanged:true,previousMaterialLinear:m.color.toArray(),materialLinear:config.color,normalStrength:config.normalScale,aoIntensity:config.aoIntensity,roughnessFactor:1,metalnessFactor:0,originalMapReplaced:true,actualSourceMaps:{map:PINS[0].sha256,normalMap:PINS[1].sha256,roughnessMap:PINS[2].sha256,aoMap:PINS[2].sha256},sharedARMChannels:{ao:'R',roughness:'G',metalness:'unused B (stone deliberately nonmetal)'}};
  work.push({g,m,attribute,report,config});oldMaps.add(m.map);if(m.map.image)oldImages.add(m.map.image);
 }
 // All validation and allocation done before changing the immutable source.
 for(const w of work){
  const {g,m,attribute,config}=w;
  g.setAttribute('uv',attribute);
  m.map=textures[0];m.normalMap=textures[1];m.normalScale.set(config.normalScale,config.normalScale);
  m.roughnessMap=textures[2];m.aoMap=textures[2];m.aoMapIntensity=config.aoIntensity;
  m.roughness=1;m.metalness=0;m.color.setRGB(...config.color);m.needsUpdate=true;
 }
 // Original two albedo maps are no longer needed unless another retained
 // material references the identical texture or underlying decoded image.
 const live=gatherTextures(t.wrapper);for(const old of oldMaps)if(!live.ts.has(old))old.dispose();
 for(const im of oldImages)if(!live.images.has(im))im.close?.();
 const proof={profile:MASONRY_PROFILE,applied:true,sourceSha:COMPOUND_PIN.sha256,sourceTriangles:8570,sourcePrimitives:23,actualReboundMaterialRows:work.map(w=>w.report),actualReboundTriangles:5625,actualReboundVertices:7614,actualRetainedOtherPrimitiveRows:21,originalMapsDecodedBeforeRemap:true,originalPositionNormalIndexAndTransformUnchanged:true,existingUVTopologyUnchanged:true,uvDensityChanged:true,teamBannerTintUnchanged:true,sourceGeometryUnchanged:true,nativeFitUnchanged:true,nativeMutation:false,addedGeometry:0,addedTriangles:0,addedDrawCalls:0,actualDrawCallsNotMeasured:true,distinctNewTextureObjects:3,sharedTextureBytes:PINS.reduce((n,x)=>n+x.bytes,0),actualTextureBindings:PINS.map(x=>({...x})),sameOriginVerifiedAtRuntime:runtimeVerified===true,actualRuntimeDecoded:runtimeVerified===true,sourceAuthorship:CREDIT,scope:'exact original compound decoded, two photo material overrides only; renderer/pixels not independently proven by template preparation'};
 t.proof={...sourceProof,actualOriginalMapsRetained:false,actualOriginalMapContractDecodedBeforeRemap:true,actualR48Masonry:proof};t.masonryProof=proof;return proof;
}
export async function loadSixKeepMasonry(args){
 const {T,assetBase,pinned}=args,t=await loadSixKeepCourt(args);
 // Load against a verified actual compound request, never global or in a
 // dry/hidden map. R45 compound remains prior source if art preparation fails.
 const q=await Promise.allSettled(PINS.map(row=>loadTexture(T,assetBase,pinned,row)));
 const textures=q.filter(r=>r.status==='fulfilled').map(r=>r.value);
 if(textures.length!==PINS.length){disposeTextures(textures);t.masonryError='R48 exact photo material unavailable; unmodified R45 compound';return t;}
 try{gradeKeepMasonry(T,t,textures,{runtimeVerified:true});return t;}
 catch(e){disposeTextures(textures);disposeSixKeepCourt(t);throw Error('R48 material admission held: '+String(e));}
}
