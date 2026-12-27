import {loadCurrentCompletedStorehouse} from './current-completed-storehouse.mjs';
import {actualFlagFamilyCatalog,actualCurrentFlagPresentation} from "./current-flag-family.mjs";
import {createActualLiveAshPilot} from "./actual-live-ash-pilot.mjs";
import {createCurrentOutpostStockPilot} from "./current-outpost-stock-pilot.mjs";
import {createNativeConstructionSourceArt} from './current-native-construction-source-art.mjs';
import {createNativeConstructionStageArt} from './current-native-construction-stage.mjs';
/** Reusable role/catalog-based live Three WebGPU presentation.
 * No captured world scene, no hidden source data, no fake units or gameplay.
 * Current source assets and real assembled role exports must pass actual
 * independent catalog admission first. Godot simulation remains authoritative.
 */
import * as T from "three/webgpu";
import {loadPublicSafeMountedSources,createPublicSafeMountedActor} from "./current-public-safe-mounted-role.mjs";
import {loadActualCurrentStable,mountCurrentStable,verifyCurrentStableFit} from "./current-paid-stable-source.mjs";
import {createCurrentBarracksPilot} from "./current-barracks-pilot.mjs";
import {createCurrentNonwoodStockPilot} from './current-nonwood-stock-pilot.mjs';
import {createTevySettlementPilot} from "./tevy-pilot-coherent-warden-cluster.mjs";
import {classifyCurrentWardenMarket} from "./current-warden-market-authority.mjs";
import {createCurrentTerrainPbr} from "./current-terrain-pbr.mjs";
import {createCurrentTerrainPbr as createR193Terrain} from "./current-terrain-pbr-r193-precinct-mature-grove.mjs";
import {createCurrentFogVeil} from "./current-fog-veil.mjs";
import {createCurrentTufts} from "./current-terrain-tufts.mjs";
import {createCurrentWoodsPilot} from "./current-woods-pilot-mature-grove.mjs";
import {createActualLiveNativeRidge} from "./current-native-ridge-live.mjs";
import {createExploredTerrainMemoryMaterials} from "./current-explored-terrain-memory.mjs";
import {createLiveDirectedDaylight} from "./live-directed-daylight-precinct-proof.mjs";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {clone as cloneSkeleton} from "three/addons/utils/SkeletonUtils.js";
import {attribute,positionLocal,float,step,mix,smoothstep,sin,cos,fwidth} from "three/tsl";
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),v=>v.toString(16).padStart(2,"0")).join("");
async function pinned(base,row){
 const u=new URL(row.file,base);if(u.origin!==location.origin)throw Error("HOLD external role asset");
 const r=await fetch(u,{cache:"no-store"});if(!r.ok)throw Error("HOLD missing actual asset "+row.file);
 const b=await r.arrayBuffer();if(b.byteLength!==row.bytes||await digest(b)!==row.sha256)throw Error("HOLD actual asset byte identity "+row.file);return b;
}
function camera(cam,v){
 const [x,y,w,h]=v.logical_rect,ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 cam.left=-height*ratio/2;cam.right=height*ratio/2;cam.top=height/2;cam.bottom=-height/2;cam.near=v.near;cam.far=v.far;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
function visible(s,c){const [x,z]=c,t=s.terrain,r=t.radius;if(t.hex||Math.max(Math.abs(x),Math.abs(z))>=r)return false;const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
function exactCurrentWoodlandProjection(s,woodsArt,small=false){
 const rows=s.stock_art_current?.rows;
 if(!Array.isArray(rows)||woodsArt?.status!=="PRIVATE_CURRENT_WOODS"||woodsArt.held.length||woodsArt.canopyBudgetFallback?.length)return {valid:false,reason:"actual woodland authority or source coverage HOLD"};
 const v=s.view,[,,w,h]=v.logical_rect,aspect=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/aspect,expected=[],culled=[],seen=new Set();
 for(const row of rows){const native=s.stocks.find(a=>a.id===row.id);if(!Number.isSafeInteger(row.id)||seen.has(row.id)||row.kind!==1||row.left<=0||!native||native.kind!==1||native.left!==row.left||native.owner!==row.owner||JSON.stringify(native.cell)!==JSON.stringify(row.cell)||JSON.stringify(native.world)!==JSON.stringify(row.world)||!Array.isArray(row.cells)||!row.cells.length||new Set(row.cells.map(q=>q.join(","))).size!==row.cells.length||!row.cells.every(c=>visible(s,c)))return {valid:false,reason:"actual current finite woodland identity/mask"};seen.add(row.id);
  const d=row.world.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0);if(Math.abs(dot(v.basis[0]))<=height*aspect/2+5&&Math.abs(dot(v.basis[1]))<=height/2+5)expected.push(row);else culled.push(row);
 }
 const actual=woodsArt.rendered,expectedIds=expected.map(x=>x.id).sort((a,b)=>a-b),actualIds=actual.map(x=>x.stock).sort((a,b)=>a-b);
 const valid=JSON.stringify(expectedIds)===JSON.stringify(actualIds)&&woodsArt.outOfView===culled.length&&actual.every(r=>{const q=expected.find(x=>x.id===r.stock);return q&&r.id==="stock:"+q.id&&r.wood_left===q.left&&r.cells===q.cells.length&&r.all_source_geometry_inside_actual_mask&&(r.cells===25&&r.trees.length===5||small&&r.cells===9&&r.trees.length===3&&r.actualSmallCurrentGrove===true);});
 return {valid,actual_near_source_ids:expectedIds,actual_rendered_ids:actualIds,actual_offcamera_culled_source_ids:culled.map(x=>x.id).sort((a,b)=>a-b),actual_source_count:rows.length,no_forced_grove:true,actual_unchanged_native_stock_identity:true};
}
function currentScope(s){return s?.active&&s.lineage===3&&s.seat===0&&!s.terrain.hex&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-6;}
function cameraVisible(v,p){
 const [x,y,w,h]=v.logical_rect,d=p.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0);
 const ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 return Math.abs(dot(v.basis[0]))<=height*ratio/2+2&&Math.abs(dot(v.basis[1]))<=height/2+2;
}
function chooseClip(a,previous,clips,dt){
 // Exact current native presentation clip telemetry preferred. Existing R180
 // public packet lacks it: movement/cargo/known own mode are *derived visual
 // hints only*. Never infer hidden enemy modes, attack or gather target.
 const actual=a.visual?.clip;if(actual&&clips.has(actual))return {name:actual,phase:a.visual.phase??null,exact:true};
 const worker=a.kind==="worker",moving=previous&&Math.hypot(...a.world.map((v,i)=>v-previous[i]))>1e-4;
 let name;
 if(worker){
  if(a.mode==="build"||a.mode==="repair")name=a.mode;
  else if(moving)name=a.has_cargo?"carry_walk":"Walk";
  else name="Idle";
 }else name=moving?"walk":"idle";
 return {name:clips.has(name)?name:null,phase:null,exact:false};
}
function gearMaterial(){
 const c=attribute("color","vec4"),p=positionLocal;
 const metal=step(float(.80),c.a),leather=step(float(.45),c.a).mul(float(1).sub(metal));
 const fd=fwidth(p),pixel=fd.x.max(fd.y.max(fd.z));
 const broad=sin(p.x.mul(17).add(p.y.mul(11)).add(p.z.mul(15))).mul(sin(p.y.mul(12).sub(p.z.mul(18))));
 const fine=float(1).sub(smoothstep(.009,.034,pixel));
 const linen=cos(p.x.mul(260).add(p.z.mul(190))).mul(cos(p.y.mul(270)));
 const brushed=sin(p.y.add(p.z.mul(.30)).mul(191));
 const patina=broad.mul(mix(.13,.075,metal)),weave=fine.mul(mix(linen.mul(.047),brushed.mul(.038),metal));
 const mat=new T.MeshStandardNodeMaterial({name:"VC_REUSABLE_ACTUAL_GEAR_FAMILY",side:T.DoubleSide,transparent:false,vertexColors:false});
 mat.colorNode=c.rgb.mul(float(1).add(patina).add(weave));mat.metalnessNode=metal.mul(.39);mat.roughnessNode=mix(mix(.95,.87,leather),.73,metal);mat.opacityNode=float(1);return mat;
}
function portRoleFamilies(model){
 const port=gearMaterial();let count=0;
 model.traverse(n=>{
  if(!n.isMesh)return;const ms=Array.isArray(n.material)?n.material:[n.material],next=ms.slice();
  for(let i=0;i<ms.length;i++)if(ms[i]?.name?.includes("VC_ACTUAL_GEAR_FAMILY_NORMALIZED")){
   if(n.geometry.getAttribute("color")?.itemSize!==4)throw Error("HOLD real role RGBA family attribute missing");
   next[i]=port;count++;
  }
  n.material=Array.isArray(n.material)?next:next[0];
 });
 if(!count){port.dispose();return null;}return {material:port,source_family_sha256:"2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4",applied:count,full_shader_equivalence:false};
}
function wholeStaticCurrent(s,a,row){
 if(a.footprint?.length&&!a.footprint.every(c=>visible(s,c)))return false;
 row.node.updateWorldMatrix(true,true);
 const b=new T.Box3().setFromObject(row.node),m=s.terrain.cell_m;
 if(b.isEmpty())return false;
 for(let z=Math.ceil(b.min.z/m-.5-1e-6);z<=Math.floor(b.max.z/m+.5+1e-6);z++)for(let x=Math.ceil(b.min.x/m-.5-1e-6);x<=Math.floor(b.max.x/m+.5+1e-6);x++)if(!visible(s,[x,z]))return false;
 return true;
}
async function bitmapTexture(base,row){
 const b=await pinned(base,row),bitmap=await createImageBitmap(new Blob([b],{type:"image/png"}));const t=new T.Texture(bitmap);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return t;
}
/** catalog.roles are individually actual native exported, validated GLTF with
 * complete skins/clips; statics require actual reusable local-origin model
 * audit and exact source/license. Raw unassembled substitutes forbidden.
 * catalog.textures source real licensed texture SHA. No absolute map assets.
 */
export async function createDynamicBattle({canvas,catalog,assetBase,pixelRatio=1,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,candidateNonwood=false,candidateIronstoneLedge=false,nonwoodAssetBase=null,candidatePaidMass=false,candidateKeepCourt=false,candidateFortifiedCourt=false,candidateArchitectureContact=false,candidateMatureFortress=false,candidateMainKeepDetail=false,candidateOriginalWardenHall=false,candidateMatureHouse=false,candidateTradeHall=false,candidateMatureGarrison=false,candidateNativeConstructionStage=false,candidateNativeConstructionSourceArt=false,candidateNativeConstructionProgressArt=false,candidateCompletedStorehouse=false,completedStorehouseBase=null,completedStorehouseManifestPin=null,nativeConstructionStageBase=null,nativeConstructionStageManifestPin=null,nativeConstructionStagePrototypePin=null,privateActualMountedSources=null,privateActualAshSource=null,privateActualOutpostStockSource=null,privateActualSmallMaskedGrove=false,privateActualLiveRidgeSource=null}){
 if(catalog.schema!=="vc-r181-live-assembled-catalog-v1"||catalog.public_admission!==false||!catalog.actual_role_export_audited||!catalog.no_world_geometry)throw Error("HOLD actual assembled reusable catalog missing");
 if(!Array.isArray(catalog.roles)||catalog.roles.length<6)throw Error("HOLD missing actual reusable current roles");
 const explicitCombinedWebGPU=artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu";
 const canopy=explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-webgl2";
 const combinedBarracks=explicitCombinedWebGPU||["tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"].includes(artProfile);
 const combined=canopy||artProfile==="tevy-current-woods-layered-keep-webgl2"||combinedBarracks;
 if(typeof candidateMatureFortress!=="boolean"||candidateMatureFortress&&(!candidateFortifiedCourt||!candidateArchitectureContact||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit mature fortress complete current WebGPU candidate");
 if(typeof candidateArchitectureContact!=="boolean"||candidateArchitectureContact&&(!candidateFortifiedCourt||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit current WebGPU architecture contact");
 if(typeof candidateFortifiedCourt!=="boolean"||candidateFortifiedCourt&&(!candidateKeepCourt||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit fortified court scope");
 if(typeof candidateNonwood!=="boolean"||typeof candidatePaidMass!=="boolean"||typeof candidateKeepCourt!=="boolean"||(candidateNonwood||candidatePaidMass||candidateKeepCourt)&&(!explicitCombinedWebGPU||expectedBackend!=="webgpu")||candidateNonwood&&!nonwoodAssetBase)throw Error("HOLD explicit private R218 actual WebGPU art profile");
 if(!["baseline","tevy-current","tevy-current-webgl2","tevy-current-woods","tevy-current-woods-webgl2","tevy-current-woods-layered-keep-webgl2","tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu"].includes(artProfile)||(explicitCombinedWebGPU||["tevy-current","tevy-current-woods"].includes(artProfile))&&expectedBackend!=="webgpu"||["tevy-current-webgl2","tevy-current-woods-webgl2","tevy-current-woods-layered-keep-webgl2","tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"].includes(artProfile)&&expectedBackend!=="webgl2")throw Error("exact private art profile/backend pair required");
 if(!["webgpu","webgl2"].includes(expectedBackend))throw Error("Explicit backend arm required");
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});await renderer.init();
 const actualBackend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":"unknown";
 if(actualBackend!==expectedBackend)throw Error("HOLD requested "+expectedBackend+" but initialized "+actualBackend);
 const gl=renderer.backend.gl??renderer.backend.context;
 if(actualBackend==="webgl2"&&!(gl instanceof WebGL2RenderingContext))throw Error("HOLD WebGL2 context not actually initialized");
 const device=renderer.backend.device;let lost=null,uncaptured=[];
 if(actualBackend==="webgpu"){if(!device?.queue?.onSubmittedWorkDone)throw Error("HOLD actual WebGPU queue unavailable");device.lost.then(x=>{lost={reason:x.reason,message:x.message}});device.addEventListener("uncapturederror",x=>uncaptured.push(x.error.message));}
 renderer.setPixelRatio(pixelRatio);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;
 const scene=new T.Scene(),cam=new T.OrthographicCamera();cam.matrixAutoUpdate=false;scene.background=new T.Color(0x202621);
 const hemisphere=new T.HemisphereLight(0xe2e4cd,0x6b6553,1.0);scene.add(hemisphere);const sun=new T.DirectionalLight(0xfff3db,2);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
 const actualFlagFamily=actualFlagFamilyCatalog(catalog.statics);
 if(privateActualAshSource&&(!explicitCombinedWebGPU||actualBackend!=='webgpu'||privateActualAshSource.actualPrivateLiveAshScope!==true||privateActualAshSource.sourceCatalogSha256!=='4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa'||privateActualAshSource.actualDetachedProofSha256!=='de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89'||privateActualAshSource.public!==false))throw Error('HOLD explicit exact live Ash qualified source');
 if(privateActualOutpostStockSource&&(!explicitCombinedWebGPU||actualBackend!=='webgpu'||privateActualOutpostStockSource.actualPrivateLiveOutpostScope!==true||privateActualOutpostStockSource.sourceCatalogSha256!=='3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6'||privateActualOutpostStockSource.public!==false))throw Error('HOLD explicit exact native outpost source');
 const loader=new GLTFLoader(),templates=new Map(),live=new Map(),terrainGroup=new T.Group(),entityGroup=new T.Group();scene.add(terrainGroup,entityGroup);
 for(const r of [...catalog.roles,...catalog.statics]){
  if(!r.actual_reusable_audit||!r.source_license_pins?.length||r.world_geometry)throw Error("HOLD source asset unqualified "+r.key);
  const g=await loader.parseAsync(await pinned(assetBase,r),"./");
  if(r.category==="actor"&&(!g.animations.length||!g.scene.getObjectByProperty("isSkinnedMesh",true)))throw Error("HOLD real reusable skeleton/animation missing "+r.key);
  if(templates.has(r.key))throw Error("HOLD duplicate asset "+r.key);
  const family=r.category==="actor"?portRoleFamilies(g.scene):null;templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family});
 }
 const ash=privateActualAshSource?await createActualLiveAshPilot({renderer,base:privateActualAshSource.base,camera:cam,shadowLights:[sun],entityGroup,enabled:true}):null;
 const outpost=privateActualOutpostStockSource?await createCurrentOutpostStockPilot({renderer,entityGroup,base:privateActualOutpostStockSource.base,enabled:true}):null;
 const mountedSources=privateActualMountedSources?await loadPublicSafeMountedSources(privateActualMountedSources):null;
 const stableSource=privateActualMountedSources?await loadActualCurrentStable(privateActualMountedSources.stable):null;
 if(privateActualMountedSources&&(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualMountedSources.actualPrivateLiveScope!==true))throw Error("HOLD explicit qualified private actual mounted live scope");
 const meadow=await bitmapTexture(assetBase,catalog.textures.meadow),earth=await bitmapTexture(assetBase,catalog.textures.earth);
 // Real source photographs with authoritative layout data (never old full
 // world/road atlas). Logical ground is flat because actual where() maps y=0;
 // highland/water type authoritative, physical relief/road art HOLD pending
 // authorized height/court/road stream or deterministic art inputs.
 const mats=[
  new T.MeshStandardMaterial({map:meadow,roughness:.96,color:0xffffff}),
  new T.MeshStandardMaterial({color:0x365c65,roughness:.9}),
  new T.MeshStandardMaterial({map:earth,color:0x9e9480,roughness:1}),
  new T.MeshStandardMaterial({map:meadow,color:0x515850,roughness:1}),
  new T.MeshStandardMaterial({color:0x1c3034,roughness:1}),
  new T.MeshStandardMaterial({map:earth,color:0x4b4841,roughness:1})
 ];
 const exploredMemoryScope=privateActualLiveRidgeSource?.actualPrivateExploredTerrainMemory===true;
 if(exploredMemoryScope){
  if(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.public!==false||catalog.textures.meadow.sha256!=="2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2"||catalog.textures.earth.sha256!=="25900218d94eaba1d7ab76b33ea9e342cebccf3c8a7d5f19c4737f7d2dc2eece")throw Error("HOLD exact private known explored source");
  const memory=createExploredTerrainMemoryMaterials({renderer,meadow,earth});
  for(let i=0;i<3;i++){mats[i+3].dispose();mats[i+3]=memory[i];}
 }
 const originalTerrainMaterial=mats[0];
 const pilotGroup=new T.Group();entityGroup.add(pilotGroup);
 if(privateActualLiveRidgeSource&&(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.actualPrivateCurrentRidgeScope!==true||privateActualLiveRidgeSource.public!==false))throw Error("HOLD explicit live current native ridge scope");
 const candidateRidgeToe=privateActualLiveRidgeSource?.actualPrivateRidgeToePastureBlend===true;
 let ridge=privateActualLiveRidgeSource&&!candidateRidgeToe?await createActualLiveNativeRidge({renderer,scene,mapCount:4,assetBase:privateActualLiveRidgeSource.base}):null;
 const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 if(typeof candidateIronstoneLedge!=="boolean"||candidateIronstoneLedge&&(!candidateNonwood||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit private current natural ironstone source");
 const nonwoodGroup=new T.Group();if(candidateNonwood)entityGroup.add(nonwoodGroup);
 const nonwood=candidateNonwood?await createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4,expectedBackend,candidateIronstoneLedge}):null;
 const woodsRequested=combined||["tevy-current-woods","tevy-current-woods-webgl2"].includes(artProfile);
 const woods=woodsRequested?await createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,composition:canopy?"five-canopy":"three-tree",smallMaskedGrove:privateActualSmallMaskedGrove}):null;
 if(typeof candidateOriginalWardenHall!=="boolean"||candidateOriginalWardenHall&&!candidateMainKeepDetail)throw Error("HOLD explicit original Warden art scope");
 if(typeof candidateMainKeepDetail!=="boolean"||candidateMainKeepDetail&&!candidateMatureFortress)throw Error("HOLD explicit mature main keep detail scope");
 if(typeof candidateMatureHouse!=="boolean"||candidateMatureHouse&&(!candidatePaidMass||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit original mature paid house WebGPU candidate");
 if(typeof candidateTradeHall!=="boolean"||candidateTradeHall&&(!candidateMatureHouse||!candidatePaidMass||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit current Warden completed market WebGPU candidate");
 const pilot=artProfile!=="baseline"?await createTevySettlementPilot({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,candidateKeepScale:combined,candidatePaidMass,barracksBase,candidateKeepCourt,terrainAssetBase,candidateFortifiedCourt,candidateMatureFortress,candidateMainKeepDetail,candidateOriginalWardenHall,candidateMatureHouse,candidateTradeHall}):null;
 if(typeof candidateMatureGarrison!=="boolean"||candidateMatureGarrison&&(!candidateMatureHouse||!candidatePaidMass||!combinedBarracks||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit original complete current garrison WebGPU candidate");
 if(typeof candidateNativeConstructionStage!=="boolean"||candidateNativeConstructionStage&&(!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||expectedBackend!=="webgpu"))throw Error("HOLD explicit actual native construction stage WebGPU profile");
 const barracksPilot=combinedBarracks?await createCurrentBarracksPilot({renderer,entityGroup:pilotGroup,base:barracksBase,manifestPin:barracksManifestPin,independentAudit:barracksIndependentAudit,enabled:true,candidateEnvelopeScale:explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"?1.15:1,candidatePaidMass,candidateMatureGarrison,matureHouseMaterialContext:candidateMatureGarrison?pilot.actualMatureHouseMaterialContext():null}):null;
 const stageArt=candidateNativeConstructionStage?await createNativeConstructionStageArt({renderer,base:nativeConstructionStageBase,manifestPin:nativeConstructionStageManifestPin}):null;
 if(typeof candidateNativeConstructionSourceArt!=="boolean"||candidateNativeConstructionSourceArt&&(candidateNativeConstructionStage||!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||!nativeConstructionStagePrototypePin||expectedBackend!=="webgpu"))throw Error("HOLD explicit private native construction source art v2 profile");
 if(typeof candidateNativeConstructionProgressArt!=="boolean"||candidateNativeConstructionProgressArt&&!candidateNativeConstructionSourceArt)throw Error("HOLD explicit private native work progression scope");
 const stageArtV2=candidateNativeConstructionSourceArt?await createNativeConstructionSourceArt({renderer,base:nativeConstructionStageBase,manifestPin:nativeConstructionStageManifestPin,prototypePin:nativeConstructionStagePrototypePin,progressArt:candidateNativeConstructionProgressArt}):null;
 if(typeof candidateCompletedStorehouse!=="boolean"||candidateCompletedStorehouse&&(!candidateNativeConstructionProgressArt||!completedStorehouseBase||!completedStorehouseManifestPin||expectedBackend!=="webgpu"))throw Error("HOLD explicit actual current complete storehouse source profile");
 const storehouseSource=candidateCompletedStorehouse?await loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin}):null;
 const candidateNaturalCurrentMeadow=privateActualLiveRidgeSource?.actualPrivateNaturalCurrentMeadow===true;
 const candidateSettledPrecinct=privateActualLiveRidgeSource?.actualPrivateSettlementPrecinctGround===true,settlementSunContrast=privateActualLiveRidgeSource?.actualPrivateSettlementSunContrast===true;
 if((candidateSettledPrecinct||settlementSunContrast)&&(!candidateNaturalCurrentMeadow||!candidateArchitectureContact||!combined||!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.public!==false))throw Error("HOLD exact private current settlement precinct and daylight scope");
 if(candidateNaturalCurrentMeadow&&(!combined||!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.public!==false))throw Error("HOLD exact private current natural meadow scope");
 const privateActualWoodlandFloorSource=Object.freeze({base:new URL("forest-floor/",assetBase).href,privateScope:true,public:false});
 if(!combined||actualBackend!=="webgpu"||!privateActualLiveRidgeSource)throw Error("HOLD explicit mature grove private scope");
 const newTerrain=artProfile!=="baseline"?await (combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,candidateSettledPrecinct,privateActualWoodlandFloorSource}):null;
 if(candidateRidgeToe){if(actualBackend!=="webgpu"||!combined||!newTerrain?.actualRidgeToePastureSource||privateActualLiveRidgeSource.public!==false)throw Error("HOLD exact current terrain ridge toe source");ridge=await createActualLiveNativeRidge({renderer,scene,mapCount:4,assetBase:privateActualLiveRidgeSource.base,terrainPastureSource:newTerrain.actualRidgeToePastureSource});}
 if(newTerrain)mats[0]=newTerrain.material;
 const veil=combined?createCurrentFogVeil({renderer,scene}):null,tufts=combined?createCurrentTufts({renderer,scene}):null;
 const director=artProfile!=="baseline"?createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality:canopy?"tevy-current-canopy":"tevy-current",settlementSunContrast}):null;
 const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);
 let lastFog="",lastViewport=null,lastSession=null,lastSequence=0,lastTime=0,lastFrameTime=0,lastEvidence=null,activeScope=false;
 function rebuildTerrain(s){
  const t=s.terrain,m=t.cell_m,r=t.radius,w=t.width;
  const positions=[],uv=[],normals=[],indices=[],groups=Array.from({length:6},()=>[]);
  for(let z=-r+1;z<r;z++)for(let x=-r+1;x<r;x++){
   const i=(z+r)*w+x+r,k=t.known[i];
   if(t.explored[i]===0||![1,2,3].includes(k))continue;
   const y=k===2?-.04:0,edge=m*.5,j=positions.length/3;
   for(const [px,pz] of [[x*m-edge,z*m-edge],[x*m-edge,z*m+edge],[x*m+edge,z*m+edge],[x*m+edge,z*m-edge]]){positions.push(px,y,pz);normals.push(0,1,0);uv.push(px*.32,pz*.32);}
   const group=k-1+(t.current[i]?0:3);groups[group].push(j,j+1,j+2,j,j+2,j+3);
  }
  const geom=new T.BufferGeometry();geom.setAttribute("position",new T.Float32BufferAttribute(positions,3));geom.setAttribute("normal",new T.Float32BufferAttribute(normals,3));geom.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  for(let i=0;i<groups.length;i++){const g=groups[i],off=indices.length;indices.push(...g);if(g.length)geom.addGroup(off,g.length,i);}
  geom.setIndex(indices);terrain.geometry.dispose();terrain.geometry=geom;
  return {knownCells:positions.length/12,triangles:indices.length/3,unknownRendered:false,flatLogicalGround:true,...(exploredMemoryScope?{actualExploredTerrainMemory:{schema:"vc-native-known-explored-terrain-memory/1",actualExploredOnlyCellCountsByKnownTerrain:[groups[3].length/6,groups[4].length/6,groups[5].length/6],actualCurrentCellCountsByKnownTerrain:[groups[0].length/6,groups[1].length/6,groups[2].length/6],actualExistingGeometryUnchanged:true,actualCurrentPbrUnchangedByExploredMemory:true,actualConcurrentNaturalCurrentMeadow:privateActualLiveRidgeSource?.actualPrivateNaturalCurrentMeadow===true,actualUnknownVeilUnchanged:true,actualRememberedRoadsOrResourceArt:false,actualRememberedObjects:false,actualRememberedRidgeGeometry:false,actualSourceMeadowSHA:catalog.textures.meadow.sha256,actualSourceEarthSHA:catalog.textures.earth.sha256,public:false}}:{})};
 }
 let terrainInfo=null;
 function instantiate(key,id,a){
  const t=templates.get(key);if(!t)return null;
  const node=t.row.category==="actor"?cloneSkeleton(t.scene):t.scene.clone(true);node.name="live:"+id;entityGroup.add(node);
  node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});
  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;
  const row={node,key,mixer,clips,playing:null,previous:null,template:t.row};live.set(id,row);return row;
 }
 function discard(id){const g=live.get(id);if(!g)return;g.mixer?.stopAllAction();g.mounted?.dispose();g.constructionStage?.dispose();g.node.removeFromParent();live.delete(id);}
 const ringGeo=new T.RingGeometry(.43,.51,40),ringMat=new T.MeshBasicMaterial({color:0xf1d791,side:T.DoubleSide}),rings=new Map();
 function selection(id,a){let mark=rings.get(id);if(!mark){mark=new T.Mesh(ringGeo,ringMat);mark.rotation.x=-Math.PI/2;entityGroup.add(mark);rings.set(id,mark);}mark.visible=!!a.selected;mark.position.fromArray(a.world);mark.position.y+=.025;}
 function update(row,a,dt){
  row.node.position.fromArray(a.world);if(typeof a.yaw==="number")row.node.rotation.y=a.yaw;
  if(!row.mixer)return {clip:null,exact:false};
  const choice=chooseClip(a,row.previous,row.clips,dt);
  if(choice.name&&row.playing!==choice.name){if(row.playing)row.mixer.clipAction(row.clips.get(row.playing)).fadeOut(.1);row.mixer.clipAction(row.clips.get(choice.name)).reset().fadeIn(.1).play();row.playing=choice.name;}
  if(choice.exact&&Number.isFinite(choice.phase)&&row.playing)row.mixer.clipAction(row.clips.get(row.playing)).time=choice.phase;
  row.previous=a.world.slice();
  return choice;
 }
 return {backend:actualBackend,deviceHealth:()=>({lost:lost?{...lost}:null,uncaptured:uncaptured.slice()}),actualCurrentRidgeEvidence:()=>ridge?.evidence()??null,async firstFrameEvidence(){if(actualBackend==="webgpu")await device.queue.onSubmittedWorkDone();else gl.finish();return {actual_backend:actualBackend,actual_gpu_queue_completed:actualBackend==="webgpu",webgl2_context_confirmed:actualBackend==="webgl2",timestamps_requested:false,device_lost:lost,uncaptured_errors:uncaptured.slice()};},sync(s,now=performance.now()){
  if(!currentScope(s)){ridge?.hide();ash?.reset();outpost?.reset();veil?.hide();tufts?.hide();pilot?.sync(s);barracksPilot?.sync(s);woods?.sync(s);nonwood?.sync(s);nonwoodGroup.visible=false;pilotGroup.visible=false;woodsGroup.visible=false;for(const id of [...live.keys()])discard(id);terrainGroup.visible=false;activeScope=false;return {status:"HOLD",reason:"only actual 4P Timber current scope",rendered:false};}
  if(lastSession===s.session&&s.sequence<=lastSequence)return {status:"IGNORED_STALE_SNAPSHOT",rendered:false};
  if(lastSession!==s.session){ash?.reset();outpost?.reset();for(const id of [...live.keys()])discard(id);lastFog="";lastSession=s.session;lastTime=now;}
  lastSequence=s.sequence;terrainGroup.visible=true;activeScope=true;const dt=Math.max(0,Math.min(.1,(now-lastTime)/1000));lastTime=now;
  const fog=s.terrain.current_b64+"|"+s.terrain.explored_b64+"|"+s.terrain.known_terrain_b64;if(fog!==lastFog){terrainInfo=rebuildTerrain(s);lastFog=fog;}
  const [x,y,w,h]=s.view.logical_rect;if(!lastViewport||lastViewport[0]!==w||lastViewport[1]!==h){renderer.setSize(w,h,false);lastViewport=[w,h];}
  camera(cam,s.view);sun.target.position.fromArray(s.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-28,45,19));sun.shadow.camera.left=-26;sun.shadow.camera.right=26;sun.shadow.camera.top=26;sun.shadow.camera.bottom=-26;
  const ashArt=ash?.sync(s)??null;
  const outpostArt=outpost?.sync(s)??null;
  const art=pilot?.sync(s)??null,terrainArt=newTerrain?.update(s)??null,woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;nonwoodGroup.visible=!!nonwood;pilotGroup.visible=true;woodsGroup.visible=!!woods;
  const barracksArt=barracksPilot?.sync(s)??null,barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);
  const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);
  // Only accepted actual current timber IDs. Old food/iron and all missing/held/out-of-view wood remain original.
  const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]),nonwoodReplaced=new Set(nonwoodArt?.rendered?.map(x=>x.id)??[]);
  const current=new Set(),missing=[...(ashArt?.missing??[]),...(outpostArt?.missing??[])],actors=[],staticRows=[],withheldNonwood=[],ashRouting=[];for(const n of rings.values())n.visible=false;
  for(const a of s.actors){if(!visible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}if(mountedSources&&a.kind==='horse'){
   if(!['idle','move'].includes(a.mode)){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:'actual mounted presentation mode not qualified; no substitute'});continue;}
   if(!row){const mounted=createPublicSafeMountedActor(mountedSources,{snapshot:s,actor:a,enable:true});const node=mounted.root;node.name='live:'+id;entityGroup.add(node);node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});row={node,key,mounted};live.set(id,row);}
   row.snapshot=s;row.actor=a;const pose=row.mounted.update(s,a,dt);current.add(id);selection(id,a);actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose});continue;
  }row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}current.add(id);const pose=update(row,a,dt);selection(id,a);actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose});}
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){
   if(!visible(s,a.cell)||kind==="keep"&&!a.alive||kind==="stock"&&a.left<=0)continue;
   const id=kind+":"+a.id;
   if(outpost&&kind==='stock'){const d=outpost.classify(a);if(d?.handled){discard(id);if(d.rendered)staticRows.push({...d.rendered,kind:'actual-current-outpost-source'});if(d.missing&&!missing.some(x=>x.id===id))missing.push(d.missing);continue;}}
   if(ash&&a.team===1&&(kind==='keep'||kind==='site')){
    const d=ash.classify(s,kind,a,{actualNativeStage:!!stageArtV2,actualStableComplete:!!stableSource,actualWarehouseComplete:!!storehouseSource});
    if(d){ashRouting.push({id,handled:d.handled,delegate:d.delegate??null,reason:d.reason??null,actualMissing:d.missing??null});if(d.handled){discard(id);if(d.rendered)staticRows.push({...d.rendered,kind:'actual-current-ash-completed-source'});if(d.missing&&!missing.some(x=>x.id===d.missing.id))missing.push(d.missing);continue;}}
    if(!d||d.handled!==false||!(['actual-native-construction-v2','actual-stable-completed-source'].includes(d.delegate)||d.delegate==='actual-warehouse-completed-source'&&!!storehouseSource)){discard(id);missing.push({id,kind:'actual-ash-source-route-held',reason:'no explicit verified Ash source delegate'});continue;}
   }
   if(stageArtV2&&kind==='site'&&!a.done&&['housing','barracks','stable','market','storehouse'].includes(a.kind)){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,2].some(h=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,h,c[1]*s.terrain.cell_m])));
    let row=live.get(id);
    try{
     if(row&&(row.key!=='actual-native-construction-source-art-v2'||!row.constructionStage||!stageArtV2.canReuse(s,a,row.constructionStage))){discard(id);row=null;}
     if(!row){const sourceArt=stageArtV2.create(s,a);entityGroup.add(sourceArt.node);row={node:sourceArt.node,key:'actual-native-construction-source-art-v2',constructionStage:sourceArt};live.set(id,row);}
     current.add(id);staticRows.push({id,kind:row.key,...row.constructionStage.evidence});
    }catch(e){discard(id);if(near)missing.push({id,kind:'actual-native-construction-source-art-v2',reason:String(e)});}continue;
   }
   if(storehouseSource&&kind==='site'&&a.kind==='storehouse'&&a.done){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,2].some(y=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
    let r=live.get(id);
    try{
     if(r&&(r.key!=='actual-native-current-completed-storehouse'||!r.storehouseSource||!storehouseSource.canReuse(s,a,r.storehouseSource))){discard(id);r=null;}
     if(!r){const source=storehouseSource.mount(s,a);entityGroup.add(source.node);r={node:source.node,key:'actual-native-current-completed-storehouse',storehouseSource:source};live.set(id,r);}
     current.add(id);staticRows.push({id,kind:r.key,...r.storehouseSource.evidence});
    }catch(e){discard(id);if(near)missing.push({id,kind:'actual-native-current-completed-storehouse',reason:String(e)});}continue;
   }
   if(stableSource&&kind==='site'&&a.kind==='stable'){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,12].some(h=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,h,c[1]*s.terrain.cell_m])));
    if(!a.done||![0,1].includes(a.team)){discard(id);if(near)missing.push({id,kind:'actual-stable-source-held',reason:'actual construction source pending GPU qualification or unknown team'});continue;}
    if(!a.footprint?.every(c=>visible(s,c))){discard(id);if(near)missing.push({id,kind:'actual-stable-current-footprint-held'});continue;}
    let r=live.get(id);const sig=JSON.stringify([a.world,a.yaw,a.footprint]);if(r&&(!r.stableSource||r.fitSig!==sig)){discard(id);r=null;}if(!r){try{const q=mountCurrentStable(stableSource,s,a);entityGroup.add(q.node);r={node:q.node,key:'site:stable:'+a.team+':complete',stableSource:true,fitSig:sig};live.set(id,r);}catch(e){if(near)missing.push({id,kind:'actual-stable-physical-fit-held',reason:String(e)});continue;}}
    current.add(id);staticRows.push({id,kind:'actual-paid-stable-source',yaw:a.yaw,actual_source_sha256:a.team===0?stableSource.sha:stableSource.ashActualSourceSha,actual_semantic_dedup_from_qualified_warden_geometry:true,actual_full_paid_site_triangle_support:true});continue;
   }if(kind==="stock"&&[0,2].includes(a.kind)&&nonwoodReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-r210-current-nonwood"});continue;}if(candidateNonwood&&kind==="stock"&&[0,2].includes(a.kind)){discard(id);const sourceRow=s.nonwood_stock_art_current?.rows?.find(r=>r.id===a.id),near=cameraVisible(s.view,a.world);const reason=sourceRow?(near?"actual_current_nonwood_asset_held":"off_camera_culled"):"native_full_mask_not_current";withheldNonwood.push({id,kind:a.kind,reason,near_camera:near});if(sourceRow&&near)missing.push({id,kind:"current-nonwood",reason:"HOLD exact current stock art failed without legacy fallback"});continue;}if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-tevy-current-woods"});continue;}if(combined&&kind==="stock"&&a.kind===1){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"current-woodland",reason:"HOLD no exact currently rooted mature-wood asset; no old wood fallback"});continue;}if(candidateTradeHall&&kind==='site'&&a.kind==='market'&&a.team===0&&a.done===true){discard(id);const decision=classifyCurrentWardenMarket(s,a),rendered=art?.rendered?.find(x=>x.id===id&&x.kind==='market');
     if(decision.state==='admit'&&rendered?.actual_full_triangle_sat===true&&rendered.triangles===6210&&rendered.actual_current_occupied_cells===21&&rendered.actual_paid_market_hall?.schema==='vc-r285-original-mature-current-market-source/1'&&rendered.actual_paid_market_hall.actualMarketClerestory?.actualRoofPlanes===4&&rendered.actual_paid_market_hall.actualMarketClerestory.actualClerestorySideOpenings===4&&rendered.actual_paid_market_hall.actualMarketClerestory.actualRoofPhysicalTilePieces===144&&rendered.actual_paid_market_hall.actual_retained_rendered_source_triangles===1680&&rendered.actual_paid_market_hall.actual_original_stall_sha256==='3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82'&&rendered.actual_paid_market_hall.actual_original_source_pbr_uv_color_reuse===true&&rendered.actual_paid_market_hall.actual_original_pbr_materials_unchanged===true&&rendered.actual_paid_market_hall.actual_distinct_draw_materials===7&&rendered.actual_paid_market_hall.actual_no_gameplay_capacity_added===true){staticRows.push({id,kind:'actual-current-warden-trade-market',actual_full_paid_current_triangle_support:true});}
     else if(decision.state!=='withheld')missing.push({id,kind:'actual-current-warden-trade-market',reason:'HOLD full current complete native market or qualified source absent; no fallback'});
     continue;}if(replaced.has(id)){discard(id);staticRows.push({id,kind:barracksIds.has(id)?"actual-r196:barracks":"actual-tevy:"+kind});continue;}if(stageArt&&kind==='site'&&a.kind==='barracks'&&!a.done&&a.owner===s.seat){
    let row=live.get(id);
    try{
     if(row&&(!row.constructionStage||!stageArt.canReuse(s,a,row.constructionStage))){discard(id);row=null;}
     if(!row){const stage=stageArt.create(s,a);entityGroup.add(stage.node);row={node:stage.node,key:'actual-native-construction-stage',constructionStage:stage};live.set(id,row);}
     current.add(id);staticRows.push({id,kind:'actual-native-current-barracks-stage',...row.constructionStage.evidence});
    }catch(e){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:'actual-native-current-barracks-stage',reason:String(e)});}
    continue;
   }
   const actualFlag=kind==="flag"?actualCurrentFlagPresentation(a,4,actualFlagFamily):null;
   if(kind==="flag"&&!actualFlag){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"flag",reason:"actual source shape/team/owner or audited factory prototype unavailable",actualOwner:a.owner,actualOwnerTeam:a.owner_team});continue;}
   const key=kind==="keep"?"keep:"+a.team:kind==="site"?"site:"+a.kind+":"+a.team+":"+(a.done?"complete":"construction"):kind==="stock"?"stock:"+a.kind:actualFlag.key;
   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}if((kind==="keep"||kind==="site"||kind==="flag")&&typeof a.yaw!=="number"){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual static root yaw telemetry missing"});discard(id);continue;}
   update(row,a,dt);
   if(!wholeStaticCurrent(s,a,row)){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual full geometry footprint not currently visible"});discard(id);continue;}
   current.add(id);staticRows.push({id,kind:key,yaw:a.yaw??null,...(actualFlag??{})});
  }
  for(const id of [...live.keys()])if(!current.has(id))discard(id);
  const contact=candidateArchitectureContact?newTerrain.updateArchitectureContact(s,pilotGroup,[...(art?.rendered??[]),...(barracksArt?.rendered??[])]):null;
  const lighting=director?.update(cam,s)??null;
  const currentFogVeil=veil?.update(s,cam)??null,currentTufts=tufts?.update(s,terrainArt)??null;
  const woodlandFloor=newTerrain.updateWoodlandFloor(s,woodsArt);
  const exactMountedCloseCoverage=privateActualLiveRidgeSource||privateActualMountedSources&&s.view.orthographic_size===12?exactCurrentWoodlandProjection(s,woodsArt,privateActualSmallMaskedGrove):null;
  const combinedReady=!combined||currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG"&&currentTufts?.status==="PRIVATE_ACTUAL_CURRENT_TUFTS"&&woodsArt?.status==="PRIVATE_CURRENT_WOODS"&&woodsArt.held.length===0&&(!canopy||(exactMountedCloseCoverage?exactMountedCloseCoverage.valid:woodsArt.canopyBudgetFallback.length===0&&woodsArt.rendered.length>0&&woodsArt.rendered.every(x=>x.trees.length===5||privateActualSmallMaskedGrove&&x.cells===9&&x.trees.length===3&&x.actualSmallCurrentGrove===true)));
  const nativeRidgeArt=ridge?.sync(s)??null;
  renderer.info.reset();renderer.render(scene,cam);
  lastEvidence={status:woodlandFloor?.status!=="PRIVATE_CURRENT_WOODLAND_FLOOR"?"HOLD_CURRENT_WOODLAND_FLOOR":ridge&&(!s.native_ridge_art_current?.eligible||nativeRidgeArt?.status==='HOLD_CURRENT_LIVE_RIDGE')?'HOLD_CURRENT_LIVE_RIDGE':outpost&&outpostArt?.status!=='PRIVATE_ACTUAL_CURRENT_OUTPOST_SOURCE'?'HOLD_ACTUAL_OUTPOST_SOURCE':ash&&ashArt?.status!=='PRIVATE_ACTUAL_LIVE_ASH_CURRENT_SOURCE'?'HOLD_ACTUAL_CURRENT_ASH_SOURCE':candidateArchitectureContact&&contact?.status!=="PRIVATE_ACTUAL_ARCHITECTURE_CONTACT"?"HOLD_R224_CURRENT_ARCHITECTURE_CONTACT":candidateNonwood&&nonwoodArt?.status!=="PRIVATE_CURRENT_NONWOOD_ART"?"HOLD_R218_WEBGPU_NONWOOD_CURRENT_ART":missing.length?"HOLD_UNSUPPORTED_VISIBLE_ASSETS":barracksPilot&&barracksArt.status!=="PRIVATE_R196_CURRENT_BARRACKS_PRESENTED"?"HOLD_R196_BARRACKS":pilot&&(art.status!=="PRIVATE_TEVY_PREFABS_PRESENTED"||terrainArt.status!=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"||!art.rendered.length)?"HOLD_R186_CURRENT_ART":!combinedReady?"HOLD_R196_COMBINED_CURRENT_ART":"PRIVATE_PLAYABLE_RENDERER_RESEARCH",artProfile,tevy:art,...(outpost?{actualCurrentOutpostSource:outpostArt,actualOutpostGenericFallbackIds:[]}:{}),...(ash?{actualCurrentAshSource:ashArt,actualAshSourceRoutes:ashRouting,actualAshGenericFallbackIds:[]}:{}),...(combinedBarracks?{actualCurrentBarracks:barracksArt}:{}),currentWoodsArt:woodsArt,actualCurrentWoodlandFloor:woodlandFloor,...(ridge?{actualCurrentNativeRidge:nativeRidgeArt}:{}),...(exactMountedCloseCoverage?{actualCurrentWoodlandProjectionCoverage:exactMountedCloseCoverage}:{}),...(mountedSources?{actualPublicSafeMountedSourceOptIn:true}:{}),currentTerrainArt:terrainArt,...(candidateNonwood?{currentNonwoodArt:nonwoodArt,actualNonwoodBaselineFallbackIds:[],actualNonwoodWithheld:withheldNonwood}:{}),...(candidatePaidMass?{actualExplicitWebGPUPaidMassCandidate:true}:{}),...(candidateMatureHouse?{actualExplicitMaturePaidHouseCandidate:true}:{}),...(candidateTradeHall?{actualExplicitOriginalTradeHallCandidate:true,actualMarketGenericFallbackIds:[]}:{}),...(candidateMatureGarrison?{actualExplicitMatureGarrisonCandidate:true}:{}),...(candidateKeepCourt?{actualExplicitWebGPUKeepCourtCandidate:true}:{}),...(candidateFortifiedCourt?{actualExplicitWebGPUFortifiedCourtCandidate:true}:{}),...(candidateMatureFortress?{actualExplicitWebGPUMatureFortressCandidate:true}:{}),...(candidateMainKeepDetail?{actualExplicitMainKeepDetailCandidate:true}:{}),...(candidateArchitectureContact?{currentArchitectureContact:contact}:{}),...(combined?{currentFogVeil,currentTufts,combinedCurrentArt:true,oldWoodFallback:false}:{}),lighting,actual_backend:actualBackend,tick:s.tick,session:s.session,sequence:s.sequence,terrain:terrainInfo,actors,staticRows,missing,actual_source_roles_only:true,actual_world_geometry_loaded:false,full_terrain_art_equivalence:false,exact_animation_telemetry:actors.every(a=>a.pose.exact),visual_admission:false,public:false,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null};return lastEvidence;
 },frame(now=performance.now()){if(!activeScope||!lastEvidence)return null;const dt=lastFrameTime?Math.max(0,Math.min(.05,(now-lastFrameTime)/1000)):0;lastFrameTime=now;for(const row of live.values()){row.mixer?.update(dt);if(row.mounted)row.mounted.update(row.snapshot,row.actor,dt);}renderer.info.reset();renderer.render(scene,cam);const nativeRidgeArt=ridge?.evidence()??null;if(nativeRidgeArt&&nativeRidgeArt.sourceSequence===lastEvidence.sequence){lastEvidence.actualCurrentNativeRidge=nativeRidgeArt;if(nativeRidgeArt.status==="HOLD_CURRENT_LIVE_RIDGE")lastEvidence.status="HOLD_CURRENT_LIVE_RIDGE";}return {source_sequence:lastEvidence.sequence,...(ridge?{actualCurrentNativeRidge:nativeRidgeArt}:{}),draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,actual_render_frame:true,simulation_advanced_by_renderer:false};},dispose(){ridge?.dispose();ash?.dispose();outpost?.dispose();veil?.dispose();tufts?.dispose();woods?.dispose();nonwood?.dispose();if(candidateMatureGarrison){barracksPilot?.dispose();pilot?.dispose()}else{pilot?.dispose();barracksPilot?.dispose()}newTerrain?.dispose();for(const id of [...live.keys()])discard(id);terrain.geometry.dispose();for(const m of mats)if(m!==newTerrain?.material)m.dispose();if(newTerrain)originalTerrainMaterial.dispose();meadow.dispose();earth.dispose();ringGeo.dispose();ringMat.dispose();for(const t of templates.values())t.family?.material.dispose();stableSource?.dispose();stageArt?.dispose();stageArtV2?.dispose();storehouseSource?.dispose();renderer.dispose();}};
}
