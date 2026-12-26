import {actualTerrain} from "./actual-topology.mjs";
import {buildRiverwoodKnownGeometry} from "./riverwood-current-water-topology.mjs";
import {createCurrentRiverwoodWaterRelief} from "./current-water-relief-art-r224.mjs";
import {realRiverwoodFrozen,realRiverwoodLive,realRiverwoodNativeReplay} from "./riverwood-authority.mjs";
/** Reusable role/catalog-based live Three WebGPU presentation.
 * No captured world scene, no hidden source data, no fake units or gameplay.
 * Current source assets and real assembled role exports must pass actual
 * independent catalog admission first. Godot simulation remains authoritative.
 */
import * as T from "three/webgpu";
import {createCurrentBarracksPilot} from "./current-barracks-pilot.mjs";
import {createCurrentNonwoodStockPilot} from './current-nonwood-stock-pilot.mjs';
import {createTevySettlementPilot} from "./tevy-pilot.mjs";
import {createCurrentTerrainPbr} from "./current-terrain-pbr.mjs";
import {createCurrentTerrainPbr as createR193Terrain} from "./current-terrain-pbr-r193.mjs";
import {createCurrentFogVeil} from "./current-fog-veil.mjs";
import {createCurrentTufts} from "./current-terrain-tufts.mjs";
import {createCurrentWoodsPilot} from "./current-woods-pilot.mjs";
import {createLiveDirectedDaylight} from "./live-directed-daylight.mjs";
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
function riverFlagKey(a){
 if(!["central","outer"].includes(a.marker_shape)||a.marker_shape!==(a.id===0?"central":"outer")||![-1,0,1].includes(a.owner_team)||!Number.isSafeInteger(a.owner)||((a.owner<0)!==(a.owner_team<0)))throw Error("HOLD exact actual native flag owner/shape");
 return "flag:"+a.marker_shape+":team:"+(a.owner_team<0?"neutral":a.owner_team);
}
function currentScope(s,riverwoodFrozen=false,riverwoodLive=false,riverwoodNativeReplay=false){return s?.active&&(s.lineage===3&&!riverwoodFrozen&&!riverwoodLive&&!riverwoodNativeReplay||riverwoodFrozen&&realRiverwoodFrozen(s)||riverwoodLive&&realRiverwoodLive(s)||riverwoodNativeReplay&&realRiverwoodNativeReplay(s))&&s.seat===0&&!s.terrain.hex&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-6;}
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
export async function createDynamicBattle({canvas,catalog,assetBase,pixelRatio=1,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,candidateNonwood=false,nonwoodAssetBase=null,candidatePaidMass=false,riverwoodFrozen=false,riverwoodLive=false,riverwoodNativeReplay=false,candidateRiverwoodWaterRelief=false,smoothRiverwoodShore=false,candidateFortifiedCourt=false,candidateArchitectureContact=false,candidateCourtBatch=false,candidateHouseBatch=false,candidateAdaptiveShadow=false,candidateNaturalRiverBank=false,candidateLandscapeDefinition=false,candidateClearWaterCore=false,candidateMatureHouse=false,candidateMatureGarrison=false}){
 if(catalog.schema!=="vc-r181-live-assembled-catalog-v1"||catalog.public_admission!==false||!catalog.actual_role_export_audited||!catalog.no_world_geometry)throw Error("HOLD actual assembled reusable catalog missing");
 if(!Array.isArray(catalog.roles)||catalog.roles.length<6)throw Error("HOLD missing actual reusable current roles");
 if(typeof riverwoodLive!=="boolean"||typeof riverwoodNativeReplay!=="boolean"||[riverwoodFrozen,riverwoodLive,riverwoodNativeReplay].filter(Boolean).length>1)throw Error("HOLD exclusive Riverwood renderer profile");
 const riverwoodScope=riverwoodFrozen||riverwoodLive||riverwoodNativeReplay;
 const explicitCombinedWebGPU=artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu";
 if(typeof candidateAdaptiveShadow!=="boolean"||candidateAdaptiveShadow&&(!candidateHouseBatch||!riverwoodScope||expectedBackend!=="webgpu"))throw Error("HOLD exact private adaptive shadow");
 if(typeof candidateHouseBatch!=="boolean"||candidateHouseBatch&&(!candidateCourtBatch||!candidatePaidMass||!riverwoodScope))throw Error("HOLD exact private paid house batch");
 if(typeof candidateCourtBatch!=="boolean"||candidateCourtBatch&&(!candidateFortifiedCourt||!candidateArchitectureContact||!riverwoodScope))throw Error("HOLD exact private static court batch");
 if(typeof candidateFortifiedCourt!=="boolean"||typeof candidateArchitectureContact!=="boolean"||candidateArchitectureContact&&!candidateFortifiedCourt||candidateFortifiedCourt&&(!riverwoodScope||!smoothRiverwoodShore||expectedBackend!=="webgpu"))throw Error("HOLD exact private Riverwood architecture");
 if(typeof riverwoodFrozen!=="boolean"||typeof candidateRiverwoodWaterRelief!=="boolean"||candidateRiverwoodWaterRelief&&!riverwoodScope||riverwoodScope&&(!explicitCombinedWebGPU||candidateNonwood||expectedBackend!=="webgpu"))throw Error("HOLD private exact Riverwood frozen WebGPU profile");
 const canopy=explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-webgl2";
 const combinedBarracks=explicitCombinedWebGPU||["tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"].includes(artProfile);
 const combined=canopy||artProfile==="tevy-current-woods-layered-keep-webgl2"||combinedBarracks;
 if(typeof candidateNonwood!=="boolean"||typeof candidatePaidMass!=="boolean"||(candidateNonwood||candidatePaidMass)&&(!explicitCombinedWebGPU||expectedBackend!=="webgpu")||candidateNonwood&&!nonwoodAssetBase)throw Error("HOLD explicit private R218 actual WebGPU art profile");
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
 const loader=new GLTFLoader(),templates=new Map(),live=new Map(),terrainGroup=new T.Group(),entityGroup=new T.Group();scene.add(terrainGroup,entityGroup);
 for(const r of [...catalog.roles,...catalog.statics]){
  if(!r.actual_reusable_audit||!r.source_license_pins?.length||r.world_geometry)throw Error("HOLD source asset unqualified "+r.key);
  const g=await loader.parseAsync(await pinned(assetBase,r),"./");
  if(r.category==="actor"&&(!g.animations.length||!g.scene.getObjectByProperty("isSkinnedMesh",true)))throw Error("HOLD real reusable skeleton/animation missing "+r.key);
  if(templates.has(r.key))throw Error("HOLD duplicate asset "+r.key);
  const family=r.category==="actor"?portRoleFamilies(g.scene):null;templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family});
 }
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
 const originalTerrainMaterial=mats[0];
 const originalWaterMaterial=mats[1],originalReliefMaterial=mats[2];let riverArt=null;
 let riverEvidence=null;
 const pilotGroup=new T.Group();entityGroup.add(pilotGroup);
 const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 const nonwoodGroup=new T.Group();if(candidateNonwood)entityGroup.add(nonwoodGroup);
 const nonwood=candidateNonwood?await createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4,expectedBackend}):null;
 const woodsRequested=combined||["tevy-current-woods","tevy-current-woods-webgl2"].includes(artProfile);
 const woods=woodsRequested?await createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,composition:canopy?"five-canopy":"three-tree"}):null;
 if(typeof candidateMatureHouse!=="boolean"||candidateMatureHouse&&(!riverwoodScope||!candidateHouseBatch||!candidatePaidMass||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit actual current Riverwood mature paid house candidate");
 const pilot=artProfile!=="baseline"?await createTevySettlementPilot({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,candidateKeepScale:combined,candidatePaidMass,barracksBase,candidateKeepCourt:candidateFortifiedCourt,terrainAssetBase,candidateFortifiedCourt,candidateCourtBatch,candidateHouseBatch,candidateMatureHouse}):null;
 if(typeof candidateMatureGarrison!=="boolean"||candidateMatureGarrison&&(!riverwoodNativeReplay||!candidateMatureHouse||!candidatePaidMass||!combinedBarracks||expectedBackend!=="webgpu"))throw Error("HOLD exact private native current garrison replay");
 const barracksPilot=combinedBarracks?await createCurrentBarracksPilot({renderer,entityGroup:pilotGroup,base:barracksBase,manifestPin:barracksManifestPin,independentAudit:barracksIndependentAudit,enabled:true,candidateEnvelopeScale:explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"?1.15:1,candidatePaidMass,candidateMatureGarrison,matureHouseMaterialContext:candidateMatureGarrison?pilot.actualMatureHouseMaterialContext():null}):null;
 const newTerrain=artProfile!=="baseline"?await (combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateLandscapeDefinition}):null;
 if(newTerrain)mats[0]=newTerrain.material;
 if((candidateNaturalRiverBank||candidateLandscapeDefinition)&&(!riverwoodScope||!smoothRiverwoodShore||expectedBackend!=="webgpu"))throw Error("HOLD exact private natural Riverwood visual");
 if(candidateRiverwoodWaterRelief){riverArt=createCurrentRiverwoodWaterRelief({renderer,scene,earthTexture:earth,meadowTexture:meadow,actualLandMaterial:newTerrain?.material,smoothShore:smoothRiverwoodShore,naturalBank:candidateNaturalRiverBank,clearWaterCore:candidateClearWaterCore});mats[1]=riverArt.water;if(smoothRiverwoodShore)mats[2]=newTerrain.material;}
 const veil=combined?createCurrentFogVeil({renderer,scene}):null,tufts=combined?createCurrentTufts({renderer,scene}):null;
 const director=artProfile!=="baseline"?createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality:canopy?"tevy-current-canopy":"tevy-current",candidateAdaptiveShadow}):null;
 const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);
 let lastFog="",lastViewport=null,lastSession=null,lastSequence=0,lastTime=0,lastFrameTime=0,lastEvidence=null,activeScope=false;
 function rebuildTerrain(s){
  if(riverwoodScope){
   const validated=actualTerrain(s,4),data=buildRiverwoodKnownGeometry(validated),geom=new T.BufferGeometry();
   geom.setAttribute("position",new T.BufferAttribute(data.position,3));geom.setAttribute("normal",new T.BufferAttribute(data.normal,3));geom.setAttribute("uv",new T.BufferAttribute(data.uv,2));geom.setAttribute("vcCell",new T.BufferAttribute(data.vcCell,2));geom.setIndex(new T.BufferAttribute(data.index,1));for(const g of data.groups)geom.addGroup(g.start,g.count,g.materialIndex);
   terrain.geometry.dispose();terrain.geometry=geom;riverEvidence=riverArt?.update(s,4,data,geom)??null;
   const counts=[0,0,0,0];for(let i=0;i<validated.current.length;i++)if(validated.current[i])counts[validated.known[i]]++;
   return {knownCells:data.knownCells,currentCells:data.currentCells,triangles:data.triangles,unknownRendered:false,flatLogicalGround:true,currentCodes:counts,actualRiverwoodSource:true,currentWaterCells:data.currentWaterCells,actualWaterSubdivisions:data.actualWaterSubdivisions,noNewWaterCells:data.noNewWaterCells};
  }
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
  return {knownCells:positions.length/12,triangles:indices.length/3,unknownRendered:false,flatLogicalGround:true};
 }
 let terrainInfo=null;
 function instantiate(key,id,a){
  const t=templates.get(key);if(!t)return null;
  const node=t.row.category==="actor"?cloneSkeleton(t.scene):t.scene.clone(true);node.name="live:"+id;entityGroup.add(node);
  node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});
  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;
  const row={node,key,mixer,clips,playing:null,previous:null,template:t.row};live.set(id,row);return row;
 }
 function discard(id){const g=live.get(id);if(!g)return;g.mixer?.stopAllAction();g.node.removeFromParent();live.delete(id);}
 const ringGeo=new T.RingGeometry(.43,.51,40),ringMat=new T.MeshBasicMaterial({color:0xf1d791,side:T.DoubleSide}),rings=new Map();
 function selection(id,a){let mark=rings.get(id);if(!mark){mark=new T.Mesh(ringGeo,ringMat);mark.rotation.x=-Math.PI/2;entityGroup.add(mark);rings.set(id,mark);}mark.visible=!!a.selected;mark.position.fromArray(a.world);mark.position.y+=.025;}
 function update(row,a,dt){
  row.node.position.fromArray(a.world);if(typeof a.yaw==="number")row.node.rotation.y=a.yaw;
  if(!row.mixer)return {clip:null,exact:false};
  const choice=chooseClip(a,row.previous,row.clips,dt);
  if(choice.name&&row.playing!==choice.name){if(row.playing)row.mixer.clipAction(row.clips.get(row.playing)).fadeOut(.1);row.mixer.clipAction(row.clips.get(choice.name)).reset().fadeIn(.1).play();row.playing=choice.name;}
  if(choice.exact&&Number.isFinite(choice.phase)&&row.playing){
   const action=row.mixer.clipAction(row.clips.get(row.playing));action.time=choice.phase;
   if(riverwoodNativeReplay&&a.kind==="spear"&&a.team===0){
    action.stopFading();action.setEffectiveWeight(1);action.enabled=true;row.mixer.update(0);row.node.updateMatrixWorld(true);
    if(Math.abs(action.time-choice.phase)>1e-6)throw Error("HOLD native frozen clip phase application");
    if(a.kind==="spear"&&a.team===0){
     const head=row.node.getObjectByName("Head"),spine=row.node.getObjectByName("spine_03"),helmet=row.node.getObjectByName("_MeshInstance3D_7"),shield=row.node.getObjectByName("_MeshInstance3D_9");
     if(!head?.isBone||!spine?.isBone||!helmet?.isMesh||helmet.parent!==head||!shield||!Number.isFinite(helmet.geometry.index?.count))throw Error("HOLD exact original Warden spear rig/gear identity");
     const bounds=n=>{const box=new T.Box3().setFromObject(n,true);if(box.isEmpty())throw Error("HOLD actual projected gear bounds");return [box.min.toArray(),box.max.toArray()]};
     const full=row.template.sha256==="5cef888219e05610f67e5ef029d81d6fbc5f4f5e39b17b844173ac5f9e969477";
     if(!full&&row.template.sha256!=="10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293")throw Error("HOLD exact full role source only");
     const oldChest=row.node.getObjectByName("_MeshInstance3D_8"),garment=[],feet=["foot_l","foot_r"].map(n=>row.node.getObjectByName(n));
     row.node.traverse(n=>{if(n.isSkinnedMesh&&n.geometry.index?.count===2100)garment.push(n)});
     if(feet.some(n=>!n?.isBone))throw Error("HOLD exact original role foot rig");
     if(full){
      if(!oldChest||oldChest.isMesh||garment.length!==1||garment[0].skeleton.bones.length!==25||garment[0].geometry.getAttribute("color")?.itemSize!==4||garment[0].geometry.getAttribute("skinIndex")?.itemSize!==4||garment[0].geometry.getAttribute("skinWeight")?.itemSize!==4||garment[0].material.name!=="VC_REUSABLE_ACTUAL_GEAR_FAMILY")throw Error("HOLD actual full skinned gear-family garment and original retired rigid binding");
     }else if(!oldChest?.isMesh||oldChest.geometry.index?.count!==864||garment.length)throw Error("HOLD exact original rigid torso baseline");
     choice.private_actual_warden_pose={source_sha256:row.template.sha256,phase:action.time,head_world_matrix:head.matrixWorld.toArray(),spine_world_matrix:spine.matrixWorld.toArray(),feet_world_matrices:feet.map(n=>n.matrixWorld.toArray()),helmet_triangles:helmet.geometry.index.count/3,helmet_world_bounds:bounds(helmet),shield_world_bounds:bounds(shield),actual_full_skin_garment:full,actual_garment_triangles:full?700:288,actual_garment_joint_count:full?garment[0].skeleton.bones.length:0,actual_garment_world_bounds:bounds(full?garment[0]:oldChest),actual_whole_role_world_bounds:bounds(row.node),native_exact_phase_applied:true};
    }
   }
  }
  row.previous=a.world.slice();
  return choice;
 }
 return {backend:actualBackend,deviceHealth:()=>({lost:lost?{...lost}:null,uncaptured:uncaptured.slice()}),async firstFrameEvidence(){if(actualBackend==="webgpu")await device.queue.onSubmittedWorkDone();else gl.finish();return {actual_backend:actualBackend,actual_gpu_queue_completed:actualBackend==="webgpu",webgl2_context_confirmed:actualBackend==="webgl2",timestamps_requested:false,device_lost:lost,uncaptured_errors:uncaptured.slice(),actualShadowTarget:director?.actualShadowTarget()??null};},sync(s,now=performance.now()){
  if(!currentScope(s,riverwoodFrozen,riverwoodLive,riverwoodNativeReplay)){riverArt?.hide();veil?.hide();tufts?.hide();pilot?.sync(s);barracksPilot?.sync(s);woods?.sync(s);nonwood?.sync(s);nonwoodGroup.visible=false;pilotGroup.visible=false;woodsGroup.visible=false;for(const id of [...live.keys()])discard(id);terrainGroup.visible=false;activeScope=false;return {status:"HOLD",reason:"only exact admitted Timber or explicit authenticated Riverwood current scope",rendered:false};}
  if(lastSession===s.session&&s.sequence<=lastSequence)return {status:"IGNORED_STALE_SNAPSHOT",rendered:false};
  if(lastSession!==s.session){for(const id of [...live.keys()])discard(id);lastFog="";lastSession=s.session;lastTime=now;}
  lastSequence=s.sequence;terrainGroup.visible=true;activeScope=true;const dt=Math.max(0,Math.min(.1,(now-lastTime)/1000));lastTime=now;
  const fog=s.terrain.current_b64+"|"+s.terrain.explored_b64+"|"+s.terrain.known_terrain_b64;if(fog!==lastFog){terrainInfo=rebuildTerrain(s);lastFog=fog;}
  const [x,y,w,h]=s.view.logical_rect;if(!lastViewport||lastViewport[0]!==w||lastViewport[1]!==h){renderer.setSize(w,h,false);lastViewport=[w,h];}
  camera(cam,s.view);sun.target.position.fromArray(s.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-28,45,19));sun.shadow.camera.left=-26;sun.shadow.camera.right=26;sun.shadow.camera.top=26;sun.shadow.camera.bottom=-26;
  const art=pilot?.sync(s)??null,terrainArt=newTerrain?.update(s)??null,woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;nonwoodGroup.visible=!!nonwood;pilotGroup.visible=true;woodsGroup.visible=!!woods;
  const barracksArt=barracksPilot?.sync(s)??null,barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);
  const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);
  // Only accepted actual current timber IDs. Old food/iron and all missing/held/out-of-view wood remain original.
  const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]),nonwoodReplaced=new Set(nonwoodArt?.rendered?.map(x=>x.id)??[]);
  const current=new Set(),missing=[],actors=[],staticRows=[];for(const n of rings.values())n.visible=false;
  for(const a of s.actors){if(!visible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}current.add(id);const pose=update(row,a,dt);selection(id,a);actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose});}
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){
   if(!visible(s,a.cell)||kind==="keep"&&!a.alive||kind==="stock"&&a.left<=0)continue;
   const id=kind+":"+a.id;if(kind==="stock"&&[0,2].includes(a.kind)&&nonwoodReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-r210-current-nonwood"});continue;}if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-tevy-current-woods"});continue;}if(combined&&kind==="stock"&&a.kind===1){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"current-woodland",reason:"HOLD no exact currently rooted mature-wood asset; no old wood fallback"});continue;}if(replaced.has(id)){discard(id);staticRows.push({id,kind:barracksIds.has(id)?"actual-r196:barracks":"actual-tevy:"+kind});continue;}const key=kind==="keep"?"keep:"+a.team:kind==="site"?"site:"+a.kind+":"+a.team+":"+(a.done?"complete":"construction"):kind==="stock"?"stock:"+a.kind:(riverwoodScope?riverFlagKey(a):"flag:"+(a.marker_shape??(a.id===0?"central":"outer"))+":owner:"+a.owner);
   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}if((kind==="keep"||kind==="site"||kind==="flag")&&typeof a.yaw!=="number"){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual static root yaw telemetry missing"});discard(id);continue;}
   update(row,a,dt);
   if(!wholeStaticCurrent(s,a,row)){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual full geometry footprint not currently visible"});discard(id);continue;}
   current.add(id);staticRows.push({id,kind:key,yaw:a.yaw??null});
  }
  for(const id of [...live.keys()])if(!current.has(id))discard(id);
  const lighting=director?.update(cam,s)??null;
  const currentFogVeil=veil?.update(s,cam)??null,currentTufts=tufts?.update(s,terrainArt)??null;
  const combinedReady=!combined||currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG"&&currentTufts?.status==="PRIVATE_ACTUAL_CURRENT_TUFTS"&&woodsArt?.status==="PRIVATE_CURRENT_WOODS"&&woodsArt.held.length===0&&(!canopy||woodsArt.canopyBudgetFallback.length===0&&(woodsArt.rendered.length>0||riverwoodScope&&woodsArt.outOfView===s.stock_art_current.rows.length)&&woodsArt.rendered.every(x=>x.trees.length===5));
  riverArt?.frame(1);renderer.info.reset();renderer.render(scene,cam);
  const contact=candidateArchitectureContact?newTerrain.updateArchitectureContact(s,pilotGroup,[...(art?.rendered??[]),...(barracksArt?.rendered??[])]):null;
  lastEvidence={status:candidateArchitectureContact&&contact?.status!=="PRIVATE_ACTUAL_ARCHITECTURE_CONTACT"?"HOLD_R224_CURRENT_ARCHITECTURE_CONTACT":candidateNonwood&&nonwoodArt?.status!=="PRIVATE_CURRENT_NONWOOD_ART"?"HOLD_R218_WEBGPU_NONWOOD_CURRENT_ART":missing.length?"HOLD_UNSUPPORTED_VISIBLE_ASSETS":barracksPilot&&barracksArt.status!=="PRIVATE_R196_CURRENT_BARRACKS_PRESENTED"?"HOLD_R196_BARRACKS":pilot&&(art.status!=="PRIVATE_TEVY_PREFABS_PRESENTED"||terrainArt.status!=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"||(!art.rendered.length&&(!riverwoodScope||s.settlement_authority.rows.length>0)))?"HOLD_R186_CURRENT_ART":!combinedReady?"HOLD_R196_COMBINED_CURRENT_ART":"PRIVATE_PLAYABLE_RENDERER_RESEARCH",artProfile,...(candidateArchitectureContact?{currentArchitectureContact:contact}:{}),...(candidateFortifiedCourt?{actualRiverwoodFortifiedCourt:true}:{}),...(riverwoodScope?{actualRiverwoodFrozen:riverwoodFrozen,actualRiverwoodLive:riverwoodLive,actualRiverwoodNativeReplay:riverwoodNativeReplay,candidateRiverwoodWaterRelief,currentRiverwoodWaterRelief:riverEvidence,actualNativeLayout:(riverwoodFrozen?s.riverwood_current:s.riverwood_live).layout}:{}),tevy:art,...(combinedBarracks?{actualCurrentBarracks:barracksArt}:{}),currentWoodsArt:woodsArt,currentTerrainArt:terrainArt,...(candidateNonwood?{currentNonwoodArt:nonwoodArt,actualNonwoodBaselineFallbackIds:staticRows.filter(x=>x.kind==="stock:0"||x.kind==="stock:2").map(x=>x.id)}:{}),...(candidatePaidMass?{actualExplicitWebGPUPaidMassCandidate:true}:{}),...(candidateMatureHouse?{actualExplicitRiverwoodMaturePaidHouseCandidate:true}:{}),...(candidateMatureGarrison?{actualExplicitRiverwoodMatureGarrisonCandidate:true}:{}),...(combined?{currentFogVeil,currentTufts,combinedCurrentArt:true,oldWoodFallback:false}:{}),lighting,actual_backend:actualBackend,tick:s.tick,session:s.session,sequence:s.sequence,terrain:terrainInfo,actors,staticRows,missing,actual_source_roles_only:true,actual_world_geometry_loaded:false,full_terrain_art_equivalence:false,exact_animation_telemetry:actors.every(a=>a.pose.exact),visual_admission:false,public:false,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null};return lastEvidence;
 },frame(now=performance.now()){if(!activeScope||!lastEvidence)return null;const dt=lastFrameTime?Math.max(0,Math.min(.05,(now-lastFrameTime)/1000)):0;lastFrameTime=now;for(const row of live.values())row.mixer?.update(dt);riverArt?.frame(1);renderer.info.reset();renderer.render(scene,cam);return {source_sequence:lastEvidence.sequence,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,actual_render_frame:true,simulation_advanced_by_renderer:false};},dispose(){riverArt?.dispose();veil?.dispose();tufts?.dispose();woods?.dispose();nonwood?.dispose();if(candidateMatureGarrison){barracksPilot?.dispose();pilot?.dispose()}else{pilot?.dispose();barracksPilot?.dispose()}newTerrain?.dispose();for(const id of [...live.keys()])discard(id);terrain.geometry.dispose();for(const m of mats)if(m!==newTerrain?.material&&m!==riverArt?.water)m.dispose();if(riverArt)originalWaterMaterial.dispose();if(smoothRiverwoodShore)originalReliefMaterial.dispose();if(newTerrain)originalTerrainMaterial.dispose();meadow.dispose();earth.dispose();ringGeo.dispose();ringMat.dispose();for(const t of templates.values())t.family?.material.dispose();renderer.dispose();}};
}
