/** Read-only R40 actual six-player visual layer. Existing native game stays
 * authoritative and visible outside this explicit preview. All assets are
 * existing licensed, digest-pinned sources. No fake world/road or unsupported
 * model substitution. The render receipt reports each omitted native item. */
import * as T from 'three/webgpu';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';
import {loadSixStoneHelm,disposeSixStoneHelm,prepareStoneSpearTemplate,eligibleNativeStoneSpear,nativeHelmWitness} from './compatibility-parallel-stone-helm-r47-art.mjs';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {createSixWoodlandRecipePool,visibleWoodlandRecipe,qualifySixWoodlandHQ,readWoodlandBindings,MAX_WOOD_TRIANGLES,MAX_WOOD_DRAW_GROUPS} from './compatibility-parallel-woodland-recipe-r92.mjs';
import {createVerifiedKTX2} from './verified-decoder-byte-pool.mjs';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {loadSixOreOutcrop,disposeSixOreOutcrop,qualifySixOreOutcrop} from './compatibility-parallel-ore-outcrop-r47-art.mjs';
import {createTevyCatalog} from './tevy-catalog-loader.mjs';
import {gradeSixKeepFinish} from './compatibility-six-keep-finish-r43.mjs';
import {disposeSixKeepCourt,createSixKeepCourtAdmission,TEVY_KEEP_SHA} from './compatibility-six-keep-court-r45.mjs';
import {loadSixKeepMasonry} from './compatibility-parallel-keep-masonry-r48.mjs';
import {createSixWardenHall,disposeSixWardenHall,createSixWardenAdmission,loadCanonicalHallStoneOverride} from './compatibility-parallel-warden-hall-r53.mjs';
import {createSixMatureHouse,disposeSixMatureHouse,createSixMatureHouseAdmission,bindExistingHouseStoneHD,readHouseMaterialBindings} from './compatibility-parallel-mature-house-r55.mjs';
import {loadHDWallSet,loadHDGroundSet,disposeHDTextures} from './hd-material-sources-r54.mjs';
import {createR54HardwareLighting} from './parallel-hardware-lighting-r54.mjs';
import {createR55WorkerLinen} from './compatibility-parallel-worker-linen-r55.mjs';
import {createSixDirectionalContactGrade} from './compatibility-parallel-contact-r55.mjs';
import {SIX_ART_PROFILE,SIX_NORMAL_PINS,SIX_LIGHT,sixGroundPigments,sixGroundMaterials,gradeSixSource} from './compatibility-six-art-r41.mjs';
import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE,current,SIX_MODEL,SIX_GEOMETRY} from './compatibility-parallel-authority-r46.mjs';
import {gradeParallelGroundR53,createParallelGroundAppearanceCacheR53} from './parallel-ground-r57-photo.mjs';
import {createRoadPhotoMaterialR57,regroupRoadPhotoR57} from './parallel-road-photo-r57.mjs';
import {createSixStockFitCache,stockArtPlacement,fitRigidStock} from './compatibility-parallel-stock-fit-r47-art.mjs';
import {proveSixLeaseGpuFrame} from './six-lease-gpu-r90.mjs';
import {createSixWorkPump,createSixAssetPool} from './compatibility-six-work-pump-r40.mjs';
import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';
import {createVisibleArtPriority} from './visible-art-priority-r92.mjs';
import {loadSixBarracks,loadSixStable,qualifyProduction} from './parallel-production-art-r84.mjs';
import {loadSixPaidStorehouse,validateSixPaidStorehouse} from './parallel-six-paid-storehouse-r83.mjs';
import {createSixEnvironmentTufts} from './parallel-current-meadow-tufts-r82.mjs';
import {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands,bindCompletedHouseArchitecture,readCompletedHouseArchitecture} from './architecture-pbr-r67-paid-plaster.mjs';
import {composeCurrentLandscape,landscapeSignature} from './parallel-landscape-r82-depth.mjs';
const CATALOG={file:'assembled-catalog.json',bytes:51688,sha256:'766c125e6e9556399f575bb2c96a98ae4920805e838bbc37acba3875df8ac381'};
const need=(v,m)=>{if(!v)throw Error('HOLD_R40_SIX_RENDER '+m)};
const finite=Number.isFinite;
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function pinned(base,row){
 const u=new URL(row.file,base);need(u.origin===location.origin&&!u.search&&!u.hash,'same-origin pinned asset');
 const r=await fetch(u,{cache:'no-store'});need(r.ok&&new URL(r.url).href===u.href,'exact asset HTTP');
 const b=await r.arrayBuffer();need(b.byteLength===row.bytes&&await digest(b)===row.sha256,'exact asset SHA');return b;
}
async function texture(base,row){
 const b=await pinned(base,row),bitmap=await createImageBitmap(new Blob([b]));
 const t=new T.Texture(bitmap);t.colorSpace=row.color===false?T.NoColorSpace:T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=2;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t;
}
function setCamera(cam,v){
 const [,,w,h]=v.logical_rect,ratio=w/h,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 cam.left=-hh*ratio/2;cam.right=hh*ratio/2;cam.top=hh/2;cam.bottom=-hh/2;cam.near=v.near;cam.far=v.far;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
function inFrustum(v,p,margin=5){
 const [,,w,h]=v.logical_rect,hh=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),d=p.map((n,i)=>n-v.position[i]),dot=a=>a.reduce((s,n,i)=>s+n*d[i],0);
 return Math.abs(dot(v.basis[0]))<=hh*w/h/2+margin&&Math.abs(dot(v.basis[1]))<=hh/2+margin;
}
function geo(a,worldAppearanceCache,roadPhotoEnabled){
 const g=sixGroundBuffers(a),z=new T.BufferGeometry();
 for(const [k,b,n] of [['position',g.position,3],['normal',g.normal,3],['uv',g.uv,2],['vcCell',g.vcCell,2]])z.setAttribute(k,new T.BufferAttribute(b,n));
 const art=composeCurrentLandscape(a,g,gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache,roadPhotoEnabled));z.setAttribute('color',new T.BufferAttribute(art.colors,3));
 const grouped=roadPhotoEnabled?regroupRoadPhotoR57(a,g,art.roadPhotoWeights):g;
 if(roadPhotoEnabled)z.setAttribute('vcRoadPhotoWeight',new T.BufferAttribute(art.roadPhotoWeights,1));
 z.setIndex(new T.BufferAttribute(grouped.index,1));for(const r of grouped.groups)z.addGroup(r.start,r.count,r.materialIndex);
 return {geometry:z,triangles:g.triangles,groups:grouped.groups,art:{...art.receipt,actualR57RoadFan:grouped.receipt??null}};
}
function staticNodeFits(n,source,t){
 n.updateMatrixWorld(true);const b=new T.Box3().setFromObject(n,true);
 return !b.isEmpty()&&fullStaticBounds(t,source,[b.min.x,b.min.z,b.max.x,b.max.z]);
}
export async function createSixScene({canvas,assetBase,pixelRatio=1,onPhase}){
 const started=performance.now(),phase=(stage,extra={})=>{try{onPhase?.({stage,elapsedMs:performance.now()-started,...extra});}catch(_){}};
 phase('renderer-create');
 need(canvas instanceof HTMLCanvasElement,'actual canvas');
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:true,antialias:true,powerPreference:'low-power'});
 let initTextures=[],environmentTufts=null,woodlandSources=null;
 try{
 phase('renderer-init');await renderer.init();need(renderer.backend?.isWebGLBackend===true&&(renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext,'actual WebGL2');
 renderer.setPixelRatio(Math.max(1,Math.min(1.5,pixelRatio)));renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=SIX_LIGHT.exposure;
 // Native direct WebGL2 canvas continues; a second scene isn't admitted as
 // optimized gameplay. Disable its shadow map rather than double native load.
 renderer.shadowMap.enabled=false;
 const scene=new T.Scene();scene.background=new T.Color(0x17201b);
 const cam=new T.OrthographicCamera();cam.matrixAutoUpdate=false;
 const sun=new T.DirectionalLight(SIX_LIGHT.sunColor,SIX_LIGHT.sunEnergy),sky=new T.HemisphereLight(SIX_LIGHT.skyColor,SIX_LIGHT.groundColor,SIX_LIGHT.skyEnergy);
 scene.add(sky,sun,sun.target);
 const group=new T.Group();scene.add(group);
 phase('catalog-fetch-verify');const catalog=JSON.parse(new TextDecoder().decode(await pinned(assetBase,CATALOG)));
 need(catalog.schema==='vc-r181-live-assembled-catalog-v1'&&catalog.actual_role_export_audited===true&&catalog.no_world_geometry===true&&catalog.public_admission===false,'exact reusable source catalog');
 phase('terrain-texture-fetch-decode');let hdGround=null,hdGroundFault=null,tex=null,groundPins=null;
 try{hdGround=await loadHDGroundSet({T,assetBase,pinned,preset:'full'});initTextures=hdGround.textures;groundPins=hdGround.pins;}
 catch(e){hdGroundFault=String(e);phase('r54-ground-hd-source-held-fallback',{reason:hdGroundFault});tex=await Promise.allSettled([texture(assetBase,catalog.textures.meadow),texture(assetBase,catalog.textures.earth),...SIX_NORMAL_PINS.map(row=>texture(assetBase,row))]);initTextures=tex.filter(x=>x.status==='fulfilled').map(x=>x.value);if(tex.slice(0,2).some(x=>x.status==='rejected'))throw tex.slice(0,2).find(x=>x.status==='rejected').reason;groundPins=[catalog.textures.meadow,catalog.textures.earth,...SIX_NORMAL_PINS];}
 const meadow=hdGround?hdGround.textures[0]:tex[0].value,earth=hdGround?hdGround.textures[1]:tex[1].value,grassNormal=hdGround?hdGround.textures[2]:tex[2].value??null,earthNormal=hdGround?hdGround.textures[3]:tex[3].value??null;
 const normalArt=groundPins.slice(2).map((p,i)=>({file:p.file,sha256:p.sha256,bytes:p.bytes,actualDecoded:!!hdGround||tex[i+2].status==='fulfilled',failure:!hdGround&&tex[i+2].status==='rejected'?String(tex[i+2].reason):null}));
 const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;
 const roadPhoto=createRoadPhotoMaterialR57(T,hdGround);if(roadPhoto.enabled)materials.push(roadPhoto.material);
 const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);
 try{environmentTufts=createSixEnvironmentTufts(T,{scene,hdGround});}catch(e){const reason=String(e);environmentTufts={update(){return {status:'held',reason,actualTufts:0,actualTriangles:0,drawBatches:0,nativeMutation:false};},clear(){},dispose(){}};}
 const r54Quality=createR54HardwareLighting({T,renderer,gl:renderer.backend.gl??renderer.backend.context,sun,ground});
 function readHDGround(){if(!hdGround)return {requestedPreset:'full',activePreset:'original-r48-exact-fallback',actualRuntimeDecoded:false,fallbackReason:hdGroundFault,actualMaterialBindings:[],nativeMutation:false};
  const consumers=[[[0,'map'],[3,'map']],[[2,'map'],[5,'map']],[[0,'normalMap']],[[2,'normalMap']]];
  const actualMaterialBindings=hdGround.pins.map((p,i)=>({role:p.role,sha256:p.sha256,width:hdGround.textures[i].image.width,height:hdGround.textures[i].image.height,consumers:consumers[i].filter(([m,k])=>ground.material?.[m]===materials[m]&&ground.material[m][k]===hdGround.textures[i]).map(([m,k])=>({materialIndex:m,property:k,actualTextureObjectIdentity:true}))}));
  const exact=actualMaterialBindings.every((r,i)=>r.consumers.length===consumers[i].length&&r.width===2048&&r.height===2048);
  return {...hdGround.proof,requestedPreset:'full',activePreset:exact?'full':'binding-unqualified',actualMaterialBindings,actualAllMaterialBindings:exact,nativeMutation:false,roadUsesMeadowPigmentNotSeparatePhoto:!roadPhoto.enabled,actualR57RoadPhoto:roadPhoto.enabled?roadPhoto.read(ground,groundArt):{enabled:false,reason:roadPhoto.reason}};}
 function readHDHall(node,t,proof){if(!proof?.actualHdStoneOverride)return proof;
  const maps=t.ownedStoneOverride?.maps,rows=[];node.traverse(n=>{if(!n.isMesh)return;const band=n.name?.slice('r53:existing-warden-'.length);if(!['stone','dressed'].includes(band)||!n.name.startsWith('r53:existing-warden-'))return;
   rows.push({band,actualLiveNodeMaterialIdentity:!!maps&&n.material.map===maps[0]&&n.material.normalMap===maps[1]&&n.material.roughnessMap===maps[2]&&n.material.aoMap===maps[2],actualMaps:maps?.map((map,i)=>({sha256:proof.actualHdStoneOverride.pins[i].sha256,width:map.image.width,height:map.image.height,textureBoundToLiveMaterial:i===0?n.material.map===map:i===1?n.material.normalMap===map:n.material.roughnessMap===map&&n.material.aoMap===map})),triangles:n.geometry.index.count/3});});
  const exact=rows.length===2&&new Set(rows.map(r=>r.band)).size===2&&rows.every(r=>r.actualLiveNodeMaterialIdentity&&r.actualMaps?.length===3&&r.actualMaps.every(m=>m.width===2048&&m.height===2048&&m.textureBoundToLiveMaterial));
  return {...proof,actualHDLiveMaterialBindings:rows,actualHDLiveMaterialBindingsExact:exact};}

 const contactGrade=createSixDirectionalContactGrade(T,{software:r54Quality.readAfterDraw().softwareConfirmed===true});
 const worldAppearanceCache=createParallelGroundAppearanceCacheR53();

 const allowed=new Map([...catalog.roles,...catalog.statics].filter(r=>r.actual_reusable_audit===true&&r.source_license_pins?.length>0&&r.world_geometry===false).map(r=>[r.key,r]));
 // Qualified exact role/stock templates reused. No generic replacement for
 // unknown kind. Warm only on actual current snapshot (derived from rows).
 let tevy=null,tevyPromise=null,keepFinish=null;
 const r55WorkerLinen=createR55WorkerLinen({T,assetBase,pinned});
 async function acquire(key){
  const r=allowed.get(key);if(!r)throw Error('no exact reusable source '+key);
  const b=await pinned(assetBase,r),g=await new GLTFLoader().parseAsync(b,new URL('.',new URL(r.file,assetBase)).href);
  need(g.scene?.isObject3D,'exact GLTF decoded');let triangles=0,skins=0;
  g.scene.traverse(x=>{if(x.isMesh){need(x.geometry?.getAttribute('position')&&x.geometry.getAttribute('normal'),'source geometry');triangles+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3;}if(x.isSkinnedMesh)skins++;});
  need(triangles>0&&Number.isInteger(triangles)&&(!r.triangles||r.triangles===triangles)&&(r.category!=='actor'||skins>0),'source triangles/skin');
  const workerLinen=await r55WorkerLinen.apply(g,r);artByKey.set(key,gradeSixSource(g.scene,key));return {source:g.scene,animations:g.animations,row:r,triangles,workerLinen};
 }
 const donorRequests=new Map();
 function acquireSettlement(k){if(!donorRequests.has(k))donorRequests.set(k,loadSettlement(k));return donorRequests.get(k);}
 async function loadSettlement(k){
  const slug={town_center:'castle-keep',housing:'timber-frame-house',market:'bakers-awning-stall'}[k];if(!slug)throw Error('no exact licensed completed settlement source');
  if(!tevyPromise)tevyPromise=createTevyCatalog({renderer,assetBase:new URL('tevy/',assetBase),decoderBase:new URL('tevy-decoders/',assetBase)}).then(t=>(tevy=t));
  const t=await tevyPromise,result=await t.get(slug,1),key='settlement:'+k;if(!artByKey.has(key)){artByKey.set(key,gradeSixSource(result.wrapper,key));if(k==='town_center')keepFinish=gradeSixKeepFinish(T,result);}return result;
 }
 const live=new Map(),helmPoseFaults=new Set(),woodlandFaults=new Set();let lastGround=null,lastSession=null,lastSize=null,disposed=false,receipt={status:'WAITING_ACTUAL_LIVE_SIX_SNAPSHOT',actualFrame:false,readOnly:true};
 let pump;
 // A small attempt-owned input projection, never the full diagnostic receipt.
 // It is committed only by the exact-latest pump's presented phase after
 // synchronous draw and its post-draw current-packet check both succeed.
 let leaseVisualHold=false;
 let inputProjection=Object.freeze({actualFrame:false,invalidated:'waiting-snapshot'}),drawBeganAt=null;
 const commitProjection=state=>{
  const q=receipt,stamp=state.rendered;
  if(!q.actualFrame||!stamp||q.session!==stamp.session||q.sequence!==stamp.sequence||q.tick!==stamp.tick)throw Error('exact input projection stamp');
  const v=q.actualCamera;
  const actualCamera=Object.freeze({logical_rect:Object.freeze(v.logical_rect.slice()),position:Object.freeze(v.position.slice()),basis:Object.freeze(v.basis.map(row=>Object.freeze(row.slice()))),orthographic_size:v.orthographic_size,keep_aspect:v.keep_aspect,near:v.near,far:v.far});
  const scope=currentProgressiveScope(q);progressive.commit(scope);visibleArt.commit(scope,q);
  canvas.style.visibility=scope.complete||leaseVisualHold?'visible':'hidden';
  inputProjection=Object.freeze({actualFrame:true,interactiveScope:scope.complete,session:q.session,sequence:q.sequence,tick:q.tick,actualCamera,rendered:Object.freeze(scope.input),missingCount:q.missing.length,progressive:progressive.read(),drawBeganAt,drawCommittedAt:performance.now()});
 };
 const stockFitCache=createSixStockFitCache();
 const courtAdmission=createSixKeepCourtAdmission({current,fitRigidStock}),hallAdmission=createSixWardenAdmission({current,fitRigidStock}),houseAdmission=createSixMatureHouseAdmission({current,fitRigidStock});
 let r55BorrowedHallStone=null;
 woodlandSources=createSixWoodlandRecipePool({T,GLTFLoader,MeshoptDecoder,createVerifiedKTX2,renderer,assetBase,pinned});
 const pool=createSixAssetPool({limit:3,onSettled(){pump?.refresh()},onPhase(state){phase('asset-preparation',{assetPool:state});},
  disposeValue(t,key){if(key.startsWith('settlement:production:')){t.dispose();return;}if(key.startsWith('settlement:storehouse:')){t.dispose();return;}if(key.startsWith('art:warden-r66:')){disposeArchitectureBand(t);return;}if(key.startsWith('stock:woodland-hq-r55:')){return;} /* shared recipe owner disposes once */if(key==='settlement:mature-dormer-house-r55'){disposeSixMatureHouse(t);return;}if(key==='settlement:warden-hall-r53'){disposeSixWardenHall(t);return;}if(key==='actor:stone-helm-r47'){disposeSixStoneHelm(t);return;}if(key==='stock:ore-outcrop-r46'){disposeSixOreOutcrop(t);return;}if(key==='settlement:keep-court-r48'){disposeSixKeepCourt(t);return;}if(!key.startsWith('settlement:'))t?.source?.traverse(n=>{if(n.isMesh){n.geometry?.dispose();for(const m of Array.isArray(n.material)?n.material:[n.material])m?.dispose();}});},
  onIdle(){if(disposed){tevy?.dispose();r55WorkerLinen.dispose();}}});
 const progressive=createProgressiveAdmission(pool),visibleArt=createVisibleArtPriority(pool,progressive);
 function clearNodes(){for(const q of live.values()){q.mixer?.stopAllAction();q.node.removeFromParent();}live.clear();}
 function invalidate(reason){inputProjection=Object.freeze({actualFrame:false,invalidated:reason,...(receipt.error?{error:receipt.error}:{})});if(!leaseVisualHold)canvas.style.visibility='hidden';const fault=receipt.error;receipt={actualFrame:false,readOnly:true,playable:false,status:fault?'HOLD_R40_SIX_DRAW_FAULT':'WAITING_ACTUAL_CURRENT_FRAME',invalidated:reason,...(fault?{error:fault}:{})};}
 function resetWorld(){environmentTufts?.clear();visibleArt.reset();progressive.reset();r54Quality.clear();clearNodes();helmPoseFaults.clear();woodlandFaults.clear();contactGrade.clear();worldAppearanceCache.clear();stockFitCache.clear();courtAdmission.clear();hallAdmission.clear();houseAdmission.clear();ground.visible=false;lastGround=null;lastSession=null;lastSize=null;}
 function request(k,load){const p=progressive.baseline(k,load);if(p.state==='ready')return p.value;if(p.state==='failed')throw Error(p.error);throw Error('asset '+p.state+' (verified source preparation pending)');}
 function actorClip(t,row){
  let clip=t.animations.find(c=>c.name===row.visual?.clip);
  if(!clip||!finite(row.visual?.phase)||row.visual.phase<0||row.visual.phase>clip.duration+1e-5)return null;
  return clip;
 }
 function applyActorPose(q,t,r){
  if(!q.mixer)return false;const c=actorClip(t,r);if(!c){q.mixer.stopAllAction();q.playing=null;return false;}
  if(q.playing!==c.name){q.mixer.stopAllAction();q.mixer.clipAction(c).play();q.playing=c.name;}q.mixer.setTime(r.visual.phase);return true;
 }
 function draw(a){
  // The pump calls this only on the newest validated packet; there are no
  // await/yield points in pose, mask, terrain or render submission.
  need(!disposed&&a?.active&&a.proof?.profile===SIX_PROFILE&&a.proof?.model===SIX_MODEL&&a.proof?.geometry===SIX_GEOMETRY&&a.proof?.saveMode==='fresh_only_codec_unqualified'&&a.proof?.currentOnlyEntities===true&&a.proof?.nativeMutation===false,'validated current explicit parallel six');
  if(lastSession!==a.session){resetWorld();lastSession=a.session;}
  let fog=[a.terrain.current_b64,a.terrain.explored_b64,a.terrain.known_terrain_b64,a.road.b64,landscapeSignature(a)];
  if(!lastGround||fog.some((b,i)=>b!==lastGround[i])){
   const g=geo(a,worldAppearanceCache,roadPhoto.enabled);ground.geometry.dispose();ground.geometry=g.geometry;groundArt=g.art;lastGround=fog;
  }
  ground.visible=true;setCamera(cam,a.view);sun.target.position.fromArray(a.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-30,44,22));
  const [,,w,h]=a.view.logical_rect;if(!lastSize||lastSize[0]!==w||lastSize[1]!==h){renderer.setSize(w,h,false);lastSize=[w,h];}
  visibleArt.begin();let wanted=new Set(),rend=[],missing=[];const woodlandBudget={triangles:0,drawGroups:0};
  const put=(id,reason,row,stockFit)=>{missing.push({id,reason,nearNativeCamera:inFrustum(a.view,row.world),actualWorld:row.world,actualYaw:row.yaw??0,...(stockFit?{stockFit}:{})});};
  for(const kind of ['keeps','actors','stocks','sites','flags'])for(const r of a.rows[kind]){
   const id=kind.replace(/s$/,'')+':'+r.id;if(!inFrustum(a.view,r.world))continue;
   if(kind==='keeps'&&!r.alive||kind==='stocks'&&r.left<=0)continue;
   let stockFit=null,fitToken=null,stockPlacement=null;
   try{
    let t,k,mask=null,assetSha,triangles,courtFit=null,courtProof=null,courtCandidateStatus=null,masonryProof=null,masonryCandidateStatus=null,houseFit=null,houseProof=null,houseCandidateStatus=null,hallFit=null,hallProof=null,hallCandidateStatus=null,oreProof=null,oreCandidateStatus=null,woodlandProof=null,woodlandCandidateStatus=null,actorBase=null,helmVariant=null,helmProof=null,helmCandidateStatus=null;
    if(kind==='actors'){
     k='actor:'+r.kind+':'+r.team;need(allowed.has(k),'no exact audited actor source');t=request(k,()=>acquire(k));assetSha=t.row.sha256;triangles=t.triangles;
     // Preserve the exact old body rig and native clips. Only one actual
     // licensed rigid Head attachment can change. Never substitute a role.
     if(k==='actor:spear:0'){
      actorBase=t;
      if(helmPoseFaults.has(id))helmCandidateStatus='R47_PREVIOUS_NATIVE_POSE_WITNESS_FALLBACK';
      else if(!eligibleNativeStoneSpear(a,r,t))helmCandidateStatus='R47_EXACT_NATIVE_ROLE_CLIP_UNQUALIFIED';
      else{
       const c=visibleArt.consider(id,'actor:stone-helm-r47',()=>loadSixStoneHelm({T,GLTFLoader,assetBase,pinned}));helmCandidateStatus=c.state;
       if(c.state==='ready'){
        if(c.value.variantError)helmCandidateStatus='R47_SOURCE_FIT_RETAINED_BASELINE:'+c.value.variantError;
        else try{helmVariant=prepareStoneSpearTemplate({T,base:t,donor:c.value,cloneSkeleton});t=helmVariant;triangles=t.triangles;helmCandidateStatus='R47_EXACT_SOURCE_HELM_PREPARED';}
        catch(e){c.value.variantError=String(e);helmCandidateStatus='R47_SOURCE_FIT_RETAINED_BASELINE:'+c.value.variantError;}
       }
      }
     }
    }else if(kind==='sites'&&['barracks','stable'].includes(r.kind)){
     mask=a.masks.get(id);need(mask&&r.owner===0&&r.team===0&&r.done===true&&a.productionProofs?.has(id)&&finite(r.yaw),'exact own current completed production role');
     k='settlement:production:'+r.kind;t=request(k,()=>r.kind==='barracks'?loadSixBarracks({renderer,assetBase,pinned}):loadSixStable({assetBase,pinned}));assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;
     for(const band of (r.kind==='barracks'?['timber','roof']:['timber'])){const art=visibleArt.consider(id,'art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')t.applyHD(art.value);}
    }else if(kind==='sites'&&r.kind==='storehouse'){
     mask=a.masks.get(id);need(mask&&r.done===true&&r.owner===0&&r.team===0&&a.storehouseProofs?.has(id)&&finite(r.yaw),'exact own live completed paid storehouse authority');
     k='settlement:storehouse:'+r.team;t=request(k,()=>loadSixPaidStorehouse({renderer,base:new URL('completed-storehouse/',assetBase),manifestPin:{file:'storehouse-source-manifest.json',bytes:2033,sha256:'d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c'},team:r.team}));
     assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;
    }else if(kind==='sites'||kind==='keeps'){
     if(kind==='sites'&&!r.done)throw Error('no six-player incomplete site art qualification');
     if(r.team!==0)throw Error('no exact six-player faction settlement source');
     mask=a.masks.get(id);if(!mask||!finite(r.yaw))throw Error('missing complete current settlement mask / yaw');
     k='settlement:'+(kind==='keeps'?'town_center':r.kind);need(['town_center','housing','market'].includes(k.slice(11)),'no exact licensed settlement source');t=request(k,()=>acquireSettlement(k.slice(11)));assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;
     // Base source is available first. Candidate asynchronously loads
     // only after native current keep admission; never delays baseline.
     if(kind==='keeps'){
      // Detailed authored hall is preferred from the first exact eligible
      // visible frame. Do not buy time with an obsolete court download.
      // Preflight mirrors native hall scope only; full actual template/fit
      // qualification below still controls admission.
      const hallEligible=r.alive===true&&r.team===0&&Array.isArray(r.world)&&r.world.length===3&&r.world.every(finite)&&finite(r.yaw)&&mask===a.masks.get(id)&&mask.length===60&&new Set(mask.map(c=>c.join(','))).size===60&&mask.every(c=>current(a.terrain,c));
      let allowCourt=!hallEligible;
      hallCandidateStatus=hallEligible?'R70_WAITING_CURRENT_VISIBLE_AUTHORED_HALL':'R70_HALL_NATIVE_SCOPE_INELIGIBLE';
      courtCandidateStatus='R70_OLDER_COURT_NOT_REQUESTED_WHILE_HALL_ELIGIBLE';masonryCandidateStatus=courtCandidateStatus;
      if(hallEligible){
       const h=visibleArt.consider(id,'settlement:warden-hall-r53',async()=>{const [keepTemplate,houseTemplate]=await Promise.all([acquireSettlement('town_center'),acquireSettlement('housing')]);let stoneOverride=null,hdStatus='R54_FULL_2K_PENDING';try{stoneOverride=await loadCanonicalHallStoneOverride({T,assetBase,pinned,loadHDWallSet,disposeHDTextures});hdStatus='R54_FULL_2K_EXACT_RUNTIME_DECODED';}catch(e){hdStatus='R54_HD_HELD_ORIGINAL_TEVY_STONE:'+String(e);}const hall=createSixWardenHall({T,keepTemplate,houseTemplate,stoneOverride});hall.hallProof.hdCandidateStatus=hdStatus;r55BorrowedHallStone=hall.ownedStoneOverride;return hall;});
       hallCandidateStatus=h.state;
       if(h.state==='failed'){allowCourt=true;hallCandidateStatus='R70_HALL_SOURCE_FAILED:'+String(h.error);}
       if(h.state==='ready'){
        let f=null;
        try{f=hallAdmission.qualify(a,r,id,mask,h.value);hallCandidateStatus=f.classification;allowCourt=!f.ok;}catch(e){allowCourt=true;hallCandidateStatus='R70_HALL_EXACT_FIT_FAILED:'+String(e);}
        if(f?.ok){
         t=h.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;hallFit=f;hallProof=t.hallProof;
         courtCandidateStatus='R53_EXISTING_AUTHORED_HALL_PREFERRED';masonryCandidateStatus='R70_OLDER_COURT_NOT_REQUESTED_FOR_ADMITTED_HALL';
         for(const band of ['timber','roof','daub']){const art=visibleArt.consider(id,'art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')try{bindArchitectureBand(t,art.value);}catch(e){hallCandidateStatus='R70_HALL_ADMITTED_WITH_ORIGINAL_BAND:'+band+':'+String(e);}}
        }
       }
      }
      if(allowCourt){
       const c=visibleArt.consider(id,'settlement:keep-court-r48',()=>loadSixKeepMasonry({T,GLTFLoader,assetBase,pinned}));
       masonryCandidateStatus=c.state==='ready'?(c.value.masonryError??'R48_MATERIAL_TEMPLATE_READY'):c.state;courtCandidateStatus=c.state;
       if(c.state==='ready')try{const f=courtAdmission.qualify(a,r,id,mask,c.value);courtCandidateStatus=f.classification;if(f.ok){
        t=c.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;courtFit=f;courtProof=t.proof;
        if(t.masonryProof?.applied===true&&t.masonryProof?.sameOriginVerifiedAtRuntime===true&&t.masonryProof?.actualRuntimeDecoded===true){masonryProof=t.masonryProof;masonryCandidateStatus='R48_EXACT_CURRENT_STONE_KEEP_MASONRY_ADMITTED';}
       }}catch(e){courtCandidateStatus='R45_KEEP_COURT_FIT_RETAINED_BASELINE';}
      }
     }
     if(kind==='sites'&&k==='settlement:housing'&&r.done===true&&mask.length===13){
      // Only this exact completed native site can admit the detailed 4P
      // source. No preview/foundation, extra paid actor or geometry change.
      const h=visibleArt.consider(id,'settlement:mature-dormer-house-r55',async()=>{const [houseTemplate,keepTemplate]=await Promise.all([acquireSettlement('housing'),acquireSettlement('town_center')]);return createSixMatureHouse({T,houseTemplate,keepTemplate});});
      houseCandidateStatus=h.state;
      if(h.state==='ready')try{const f=houseAdmission.qualify(a,r,id,mask,h.value);houseCandidateStatus=f.classification;if(f.ok){t=h.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;houseFit=f;houseProof=t.proof;bindExistingHouseStoneHD(T,t,r55BorrowedHallStone);for(const band of ['timber','daub']){const art=visibleArt.consider(id,'art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')bindCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,value:art.value});}}}catch(e){houseCandidateStatus='R55_EXACT_FIT_RETAINED_BASELINE:'+String(e);}
     }
    }else if(kind==='stocks'){
     mask=a.masks.get(id);if(!mask)throw Error('missing complete current stock mask');k='stock:'+r.kind;need(allowed.has(k),'no exact audited stock source');t=request(k,()=>acquire(k));assetSha=t.row.sha256;triangles=t.triangles;
     // Inherited source remains while exact known ore asset loads or fails.
     // New variant is admitted only against the exact live native stock mask.
     if(r.kind===1&&mask.length===19&&!woodlandFaults.has(id)){
      const wantedRecipe=visibleWoodlandRecipe(a,r,woodlandBudget);
      if(wantedRecipe.name&&mask.every(c=>current(a.terrain,c))){
       const w=visibleArt.consider(id,'stock:woodland-hq-r55:'+wantedRecipe.name,()=>woodlandSources.load(wantedRecipe.name));woodlandCandidateStatus=w.state;
       if(w.state==='ready')try{const f=qualifySixWoodlandHQ({a,r,id,mask,t:w.value,stockFitCache,current,budget:woodlandBudget});woodlandCandidateStatus=f.status;if(f.ok){t=f.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;woodlandProof=t.proof;}}catch(e){woodlandCandidateStatus='R55_SOURCE_FIT_RETAINED_BASELINE:'+String(e);}
      }else woodlandCandidateStatus='R92_CURRENT_WOOD_MASK_OR_BUDGET_RETAINED_BASELINE';
     }
     if(r.kind===2&&[7,19].includes(mask.length)){
      const c=visibleArt.consider(id,'stock:ore-outcrop-r46',()=>loadSixOreOutcrop({T,GLTFLoader,assetBase,pinned,mergeGeometries}));
      oreCandidateStatus=c.state;
      if(c.state==='ready'){
       try{
        const f=qualifySixOreOutcrop({a,r,id,mask,t:c.value,stockFitCache,current});
        oreCandidateStatus=f.status;
        if(f.ok){t=f.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;oreProof=t.proof;}
       }catch(e){oreCandidateStatus='R46_ORE_FIT_RETAINED_BASELINE';}
      }
     }
    }else{throw Error('six-player flag footprint and exact source not yet qualified');}
    if(kind==='stocks'){
     // Request has returned a verified immutable source before cache lookup;
     // authority has supplied only an exact current native source mask.
     stockPlacement=stockArtPlacement({kind:r.kind,sourceSha:assetSha,nativeYaw:r.yaw});
     fitToken=stockFitCache.lookup({session:a.session,id,sourceSha:assetSha,world:r.world,yaw:r.yaw??0,kind:r.kind,nativeYawAbsent:r.yaw===undefined,terrain:a.terrain,mask});
     stockFit=fitToken.result;
     if(!fitToken.admissible||stockFit&&!stockFit.ok)throw Error('stock support '+stockFit.classification);
    }
    const modelKey=(kind==='keeps'||houseFit)?k+':'+assetSha:kind==='stocks'?k+':'+assetSha+(oreProof?':'+oreProof.maskCells:''):helmVariant?k+':r47-authored-helm':k;
    let q=live.get(id);
    if(q&&q.key!==modelKey){q.mixer?.stopAllAction();q.node.removeFromParent();live.delete(id);q=null;}
    if(!q){const n=kind==='actors'?cloneSkeleton(t.source):t.wrapper?t.wrapper.clone(true):t.source.clone(true);q={node:n,key:modelKey,mixer:kind==='actors'&&t.animations.length?new T.AnimationMixer(n):null};group.add(n);live.set(id,q);}
    q.node.position.fromArray(r.world);q.node.rotation.y=stockPlacement?stockPlacement.renderedYaw:finite(r.yaw)?r.yaw:0;
    if(kind==='stocks'){
     stockFit=stockFitCache.evaluate(fitToken,q.node,a.terrain,mask);
     if(!stockFit.ok)throw Error('stock support '+stockFit.classification);
    }else if(mask){const sig=JSON.stringify([r.world,r.yaw??0,mask]);if(q.fitSig!==sig){if(kind==='sites'&&['barracks','stable'].includes(r.kind)){q.productionProof=qualifyProduction(a,r,id,mask,t,q.node);q.productionFullBounds=staticNodeFits(q.node,mask,a.terrain);}else if(r.kind==='storehouse'){q.storehouseProof=validateSixPaidStorehouse(a,r,id,mask,t,q.node);q.storehouseFullBounds=staticNodeFits(q.node,mask,a.terrain);}else if(hallFit||courtFit||houseFit){const f=hallFit??courtFit??houseFit;need(f.ok&&f.sourceSha===assetSha&&f.nativeWorld.every((v,i)=>v===r.world[i])&&f.nativeYaw===r.yaw,'exact current authored hall, compound or housing fit identity');}else if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');q.fitSig=sig;}}
    let pose=applyActorPose(q,t,r);
    if(helmVariant){
     helmProof=nativeHelmWitness(q.node,q.mixer,r,helmVariant,pose,q.playing);
     if(!helmProof){
      // No changed helmet without exact current native animation witness.
      // Retain the original actor immediately, do not omit this native unit.
      helmCandidateStatus='R47_NATIVE_POSE_WITNESS_RETAINED_BASELINE';
      if(helmPoseFaults.size<512)helmPoseFaults.add(id);
      q.mixer?.stopAllAction();q.node.removeFromParent();live.delete(id);helmVariant=null;t=actorBase;triangles=t.triangles;
      const n=cloneSkeleton(t.source);q={node:n,key:k,mixer:t.animations.length?new T.AnimationMixer(n):null};group.add(n);live.set(id,q);
      q.node.position.fromArray(r.world);q.node.rotation.y=finite(r.yaw)?r.yaw:0;pose=applyActorPose(q,t,r);
     }
    }
    if(woodlandProof){const witness=readWoodlandBindings(T,q.node,t.woodlandVariant);if(!witness.actualLiveGeometryMaterialIdentity||!witness.actualLiveOriginalPBRBindingsExact||!witness.actualR56WoodlandCorrection?.actualAllLeafMaterialCorrectionsExact){woodlandFaults.add(id);throw Error('R55 actual live original geometry/material binding hold');}woodlandProof={...woodlandProof,...witness};}
    if(hallFit&&hallProof)hallProof={...readHDHall(q.node,t,hallProof),actualR67Architecture:readArchitectureBands(t,q.node)};
    if(houseFit&&houseProof){const hd=readCompletedHouseArchitecture({a,r,id,mask,fit:houseFit,template:t,node:q.node}),stone=readHouseMaterialBindings(t,q.node);houseProof={...houseProof,actualStoneBindings:{...stone,otherBandsRemainExactOriginalDonor:hd.actualBoundBands.length===0,actualAdditionalUpgradedBands:hd.actualBoundBands},actualR67HousingArchitecture:hd};}
    const vp=new T.Vector3().fromArray(r.world).project(cam);
    const actualViewportCenter=[vp.x,vp.y,vp.z];
    const workerLinenProof=kind==='actors'?r55WorkerLinen.witness(t.workerLinen,q.node,q.mixer,r,pose,q.playing):null;
    wanted.add(id);rend.push({id,key:k,assetSha,triangles,...(q.productionProof?{actualR84PaidProduction:{...q.productionProof,actualBoundSharedHD:t.readHD(q.node),...(r.kind==='stable'?{originalCeramicRoofWidth:t.originalRoofWidth,ceramicRoofHD:false}:{})}}:{}),...(r.kind==='storehouse'&&q.storehouseProof?{actualR83PaidStorehouse:q.storehouseProof}:{ }),...(workerLinenProof?{actualR55WorkerLinen:workerLinenProof}:{}),...(t.workerLinen?.status?{workerLinenCandidateStatus:t.workerLinen.status}:{}),
     fullStaticBounds:q.productionProof?q.productionFullBounds===true:r.kind==='storehouse'?q.storehouseFullBounds===true:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).wholeBoundsFits:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).ok&&!(hallFit??courtFit??houseFit).componentBoundsRejectedCount:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:(hallFit??courtFit??houseFit)?(hallFit??courtFit??houseFit).ok&&(hallFit??courtFit??houseFit).componentBoundsRejectedCount>0:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,
     actualNativePose:pose,actualWorld:r.world,actualYaw:r.yaw??0,...(stockPlacement?{actualStockPlacement:stockPlacement}:{}),actualViewportCenter,
     centerOnScreen:actualViewportCenter.every(n=>finite(n)&&n>=-1&&n<=1),...(stockFit?{stockFit}:{}),...(courtFit?{actualR45SixKeepCourt:{...courtProof,fit:courtFit}}:{}),...(courtCandidateStatus?{courtCandidateStatus}:{}),...(masonryProof?{actualR48KeepMasonry:{...masonryProof,actualCurrentNativeFit:courtFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualKeepId:id}}:{}),...(masonryCandidateStatus?{masonryCandidateStatus}:{}),...(hallFit&&hallProof?{actualR53ExistingWardenHall:{...hallProof,actualFitNotYetWitnessed:false,actualCurrentNativeFit:hallFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualKeepId:id}}:{}),...(hallCandidateStatus?{hallCandidateStatus}:{}),...(houseFit&&houseProof?{actualR55MatureDormerHouse:{...houseProof,actualCurrentCompletedSite:true,actualFitNotYetWitnessed:false,actualCurrentNativeFit:houseFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualSiteId:id}}:{}),...(houseCandidateStatus?{houseCandidateStatus}:{}),...(woodlandProof?{actualR55Woodland:woodlandProof}:{}),...(woodlandCandidateStatus?{woodlandCandidateStatus}:{}),...(oreProof?{actualR46SixOreOutcrop:oreProof}:{}),...(oreCandidateStatus?{oreCandidateStatus}:{}),...(helmProof?{actualR47SixStoneSpearHelm:helmProof}:{}),...(helmCandidateStatus?{helmCandidateStatus}:{})});
   }catch(e){put(id,String(e),r,stockFit);}
  }
  for(const [id,x] of live)if(!wanted.has(id)){x.mixer?.stopAllAction();x.node.removeFromParent();live.delete(id);}
  // Exact latest packet gate enforced by the synchronous pump; async asset
  // work never mutates a scene pose or makes an old snapshot visible.
  const environmentArt=environmentTufts.update(a,rend);
  const contact=contactGrade.apply(a,ground.geometry,rend,live);
  if(leaseVisualHold&&missing.length)throw Error('R90 incomplete current replacement; restore native before presenting');
  r54Quality.update(a,rend,live);renderer.info.reset();renderer.render(scene,cam);
  const gl=renderer.backend.gl??renderer.backend.context;need(!gl.isContextLost(),'lost WebGL2 context');
  receipt={actualR82Environment:environmentArt,actualR55WorkerLinen:r55WorkerLinen.read(),actualR56WoodlandCorrection:{profile:'r56-authentic-leaf-source-coverage-and-daylight/1',actualCorrectedStockIds:rend.filter(x=>x.actualR55Woodland?.actualR56WoodlandCorrection?.actualAllLeafMaterialCorrectionsExact).map(x=>x.id),actualFallbackGreenStockIds:rend.filter(x=>x.key==='stock:1'&&!x.actualR55Woodland).map(x=>x.id),actualNativeGeometryUnchanged:true,actualVisualImprovementUnverified:true},actualR55Woodland:{profile:'r55-original-tevy-multispecies-current-woodlot/1',actualAdmittedStockIds:rend.filter(x=>x.actualR55Woodland).map(x=>x.id),actualSourceRows:rend.filter(x=>x.actualR55Woodland).map(x=>({id:x.id,...x.actualR55Woodland,fit:x.stockFit})),actualFallbackStockStatuses:rend.filter(x=>x.key==='stock:1'&&!x.actualR55Woodland).map(x=>({id:x.id,status:x.woodlandCandidateStatus??'baseline'})),actualCandidateTriangles:rend.reduce((n,x)=>n+(x.actualR55Woodland?x.triangles:0),0),actualCandidatePrimitiveGroups:rend.reduce((n,x)=>n+(x.actualR55Woodland?.sourcePrimitiveDrawGroups??0),0),actualAddedTriangles:rend.reduce((n,x)=>n+(x.actualR55Woodland?.addedTriangles??0),0),maxCandidateTriangles:MAX_WOOD_TRIANGLES,maxCandidatePrimitiveGroups:MAX_WOOD_DRAW_GROUPS,nativeMutation:false,actualDrawCallsNotMeasured:true},actualR54HardwareLighting:r54Quality.readAfterDraw(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',actualR54HdGround:readHDGround(),readOnly:true,playable:false,fullArtQualified:false,actualFrame:true,session:a.session,sequence:a.sequence,tick:a.tick,backend:'webgl2',actualMapCount:6,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualR47ParallelArt:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,nativeSaveMode:a.proof.saveMode,exactCurrentOnly:true,nativeMutation:false,oreAdmittedIds:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>row.id),helmAdmittedActorIds:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>row.id)},actualNativeCurrentRoadCells:a.road.count,actualNativeKnownBlockedHighlandCells:a.road.highlands,actualNativeCurrentBlockedHighlandCells:a.road.currentHighlands,actualCamera:a.view,actualKnownCells:a.terrain.knownCells,actualCurrentCells:a.terrain.currentCells,actualTerrainTriangles:a.terrain.knownCells*6,unknownGeometry:false,nativeDrawLease:false,rendered:rend,missing,withheld:a.withheld,actualNoRoadCourtFabrication:true,nativeMutation:false,public:false,actualR42SixContact:contact,actualR44SixResourceGround:contact.actualResourceGround,actualR43SixKeepFinish:rend.some(row=>row.key==='settlement:town_center'&&row.assetSha===TEVY_KEEP_SHA)&&keepFinish?{...keepFinish,actualAdmittedKeepIds:rend.filter(row=>row.key==='settlement:town_center'&&row.assetSha===TEVY_KEEP_SHA).map(row=>row.id)}:null,actualR45SixKeepCourt:{actualAdmittedKeepIds:rend.filter(row=>row.actualR45SixKeepCourt).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR45SixKeepCourt).map(row=>({id:row.id,...row.actualR45SixKeepCourt})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR45SixKeepCourt).map(row=>({id:row.id,status:row.courtCandidateStatus??'baseline'})),fitCache:courtAdmission.read()},actualR53ExistingWardenHall:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedKeepIds:rend.filter(row=>row.actualR53ExistingWardenHall).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR53ExistingWardenHall).map(row=>({id:row.id,...row.actualR53ExistingWardenHall})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR53ExistingWardenHall).map(row=>({id:row.id,status:row.hallCandidateStatus??'baseline'})),fitCache:hallAdmission.read(),actualDrawCallsNotMeasured:true},actualR55MatureDormerHouse:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedSiteIds:rend.filter(row=>row.actualR55MatureDormerHouse).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR55MatureDormerHouse).map(row=>({id:row.id,...row.actualR55MatureDormerHouse})),fallbackSiteStatuses:rend.filter(row=>row.key==='settlement:housing'&&!row.actualR55MatureDormerHouse).map(row=>({id:row.id,status:row.houseCandidateStatus??'baseline'})),fitCache:houseAdmission.read(),actualAddedNativeEntities:0,actualDrawCallsNotMeasured:true},actualR48ParallelKeepMasonry:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedKeepIds:rend.filter(row=>row.actualR48KeepMasonry).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR48KeepMasonry).map(row=>({id:row.id,...row.actualR48KeepMasonry})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR48KeepMasonry).map(row=>({id:row.id,status:row.masonryCandidateStatus??'baseline'})),actualDrawCallsNotMeasured:true},actualR46SixOreOutcrop:{actualAdmittedStockIds:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>({id:row.id,...row.actualR46SixOreOutcrop,fit:row.stockFit})),fallbackStockStatuses:rend.filter(row=>row.key==='stock:2'&&!row.actualR46SixOreOutcrop).map(row=>({id:row.id,status:row.oreCandidateStatus??'baseline'})),actualAddedTriangles:rend.reduce((n,row)=>n+(row.actualR46SixOreOutcrop?.addedTriangles??0),0),actualDrawCallsNotMeasured:true},actualR47SixStoneSpearHelm:{actualAdmittedActorIds:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>({id:row.id,...row.actualR47SixStoneSpearHelm})),fallbackActorStatuses:rend.filter(row=>row.key==='actor:spear:0'&&!row.actualR47SixStoneSpearHelm).map(row=>({id:row.id,status:row.helmCandidateStatus??'baseline'})),actualAddedTriangles:rend.reduce((n,row)=>n+(row.actualR47SixStoneSpearHelm?.addedTriangles??0),0),actualDrawCallsNotMeasured:true},actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt,actualNormalMaps:normalArt,actualColorSource:groundPins.slice(0,2).map(p=>p.sha256),actualLighting:{sun:sun.intensity,sunColor:sun.color.toArray(),sky:sky.intensity,skyColor:sky.color.toArray(),groundColor:sky.groundColor.toArray(),exposure:renderer.toneMappingExposure,shadowMap:renderer.shadowMap.enabled},admittedMaterialGrades:[...new Set(rend.filter(row=>!row.actualR45SixKeepCourt&&!row.actualR53ExistingWardenHall&&!row.actualR46SixOreOutcrop).map(row=>row.key))].map(key=>artByKey.get(key)).filter(row=>row?.gradedMaterialCount>0),addedTriangles:0,addedDrawCalls:0}};
 }
 pump=createSixWorkPump({draw,invalidate,enqueue:cb=>requestAnimationFrame(cb),onPhase(state){
  if(state.stage==='draw')drawBeganAt=performance.now();
  if(state.stage==='presented'){
   try{commitProjection(state)}catch(e){progressive.reset();if(!leaseVisualHold)canvas.style.visibility='hidden';inputProjection=Object.freeze({actualFrame:false,error:String(e),invalidated:'projection-commit-fault'});}
  }
  phase(state.stage,{pump:state,assetPool:pool.read()});
 },onFault(fault){inputProjection=Object.freeze({actualFrame:false,error:fault.message,invalidated:'draw-fault'});receipt={...receipt,status:'HOLD_R40_SIX_DRAW_FAULT',actualFrame:false,error:fault.message};}});
 phase('waiting-snapshot');
 return {setLeaseVisualHold(v){leaseVisualHold=v===true;},proveLeaseGpuFrame(p){return proveSixLeaseGpuFrame({renderer,canvas,projection:p,readProjection:()=>inputProjection});},sync(a){if(disposed)return;if(!a?.active){pump.clear();resetWorld();receipt={status:'WAITING_ACTUAL_LIVE_SIX_SNAPSHOT',actualFrame:false,readOnly:true,playable:false};return;}pump.submit(a);},
   readInputProjection(){
    const gl=renderer.backend.gl??renderer.backend.context;
    return disposed||gl.isContextLost()?Object.freeze({actualFrame:false,error:'WebGL2 context unavailable',invalidated:'context-lost-or-disposed'}):inputProjection;
   },
   read(){return structuredClone({...receipt,diagnostics:{...pump.read(),assetPool:pool.read(),stockFitCache:stockFitCache.read(),progressive:progressive.read(),actualR92VisibleArtPriority:visibleArt.read(),actualR92WoodlandStreaming:woodlandSources.read()}})},
   clear(){pump.clear();resetWorld();receipt={status:'WAITING_ACTUAL_LIVE_SIX_SNAPSHOT',actualFrame:false,readOnly:true,playable:false};},
   dispose(){if(disposed)return;disposed=true;pump.dispose();resetWorld();pool.dispose();woodlandSources?.dispose();environmentTufts?.dispose();ground.geometry.dispose();materials.forEach(m=>m.dispose());for(const t of initTextures){t.image?.close?.();t.dispose();}renderer.dispose();canvas.style.visibility='hidden';}}
 }catch(e){woodlandSources?.dispose();environmentTufts?.dispose();for(const t of initTextures){t.image?.close?.();t.dispose();}try{renderer.dispose();}catch(_){}canvas.style.visibility='hidden';phase('init-fault',{error:String(e)});throw e;}
}
