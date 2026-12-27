import {createNativeConstructionSourceArt as createSquare2Stage} from './current-native-construction-square2-barracks.mjs';
import {createCurrentNonwoodStockPilot} from "./current-nonwood-stock-pilot-count-verified.mjs";
import {actualFlagFamilyCatalog,actualCurrentFlagPresentation} from './current-flag-family.mjs';
/** Reusable role/catalog-based live Three WebGPU presentation.
 * No captured world scene, no hidden source data, no fake units or gameplay.
 * Current source assets and real assembled role exports must pass actual
 * independent catalog admission first. Godot simulation remains authoritative.
 */
import * as T from "three/webgpu";
import {countAwareScope,countAwareVisible,countAwareGeometry,currentAabbSupport,pilotRowsCurrent} from "./count-aware-scene-authority.mjs";
import {createTevySettlementPilot} from "./tevy-pilot.mjs";
import {createCurrentTerrainPbr} from "./current-terrain-pbr.mjs";
import {createCurrentTerrainPbrR199} from "./current-terrain-pbr-r199.mjs";
import {buildPhysicalFogDistance} from "./physical-fog-distance.mjs";
import {createPhysicalFogVeil} from "./current-fog-physical.mjs";
import {createCurrentBarracksPilotCount} from "./current-barracks-pilot-count.mjs";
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
function wholeCountAwareStaticCurrent(s,kind,a,row){
 row.node.updateWorldMatrix(true,true);const box=new T.Box3().setFromObject(row.node);if(box.isEmpty())return false;
 return currentAabbSupport(s,kind,a,[box.min.x,box.min.z],[box.max.x,box.max.z]);
}
async function bitmapTexture(base,row){
 const b=await pinned(base,row),bitmap=await createImageBitmap(new Blob([b],{type:"image/png"}));const t=new T.Texture(bitmap);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return t;
}
/** catalog.roles are individually actual native exported, validated GLTF with
 * complete skins/clips; statics require actual reusable local-origin model
 * audit and exact source/license. Raw unassembled substitutes forbidden.
 * catalog.textures source real licensed texture SHA. No absolute map assets.
 */
export async function createDynamicBattle({canvas,catalog,assetBase,pixelRatio=1,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,mapCount=4,countAwarePilots=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,nonwoodAssetBase=null,candidateCountSafeNonwood=false,candidateOriginalOrchardReadability=false,candidateSquare2PaidBarracks=false,square2StageBase=null,square2StageManifestPin=null,square2StagePrototypePin=null}){
 if(catalog.schema!=="vc-r181-live-assembled-catalog-v1"||catalog.public_admission!==false||!catalog.actual_role_export_audited||!catalog.no_world_geometry)throw Error("HOLD actual assembled reusable catalog missing");
 if(!Array.isArray(catalog.roles)||catalog.roles.length<6)throw Error("HOLD missing actual reusable current roles");
 const countAware=mapCount===2||mapCount===6;const countBarracks=countAware&&artProfile==="r190-current-map-"+expectedBackend+"-complete-barracks";
 if(countAware){if((!countBarracks&&artProfile!=="r190-current-map-"+expectedBackend)||!countAwarePilots||typeof countAwarePilots.createSettlement!=="function"||typeof countAwarePilots.createWoods!=="function")throw Error("HOLD exact count-aware private profile and physical pilots required");}
 else if(mapCount!==4||!["baseline","tevy-current","tevy-current-webgl2","tevy-current-woods","tevy-current-woods-webgl2"].includes(artProfile)||["tevy-current","tevy-current-woods"].includes(artProfile)&&expectedBackend!=="webgpu"||["tevy-current-webgl2","tevy-current-woods-webgl2"].includes(artProfile)&&expectedBackend!=="webgl2")throw Error("exact private art profile/backend pair required");
 if(!countAware||expectedBackend!=="webgpu"||!countBarracks||!candidateCountSafeNonwood||!nonwoodAssetBase)throw Error("HOLD exact separate 2/6 safe count WebGPU profile");
 if(candidateSquare2PaidBarracks!==true||mapCount!==2||!square2StageBase||!square2StageManifestPin||!square2StagePrototypePin)throw Error("HOLD exact private square2 paid barracks V3 admission");
 const countFlagFamily=countAware?actualFlagFamilyCatalog(catalog.statics):null;
 const scoped=s=>countAware?countAwareScope(s,mapCount):currentScope(s),isVisible=(s,c)=>countAware?countAwareVisible(s,c):visible(s,c);
 if(!["webgpu","webgl2"].includes(expectedBackend))throw Error("Explicit backend arm required");
 const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});await renderer.init();
 const actualBackend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":"unknown";
 if(actualBackend!==expectedBackend)throw Error("HOLD requested "+expectedBackend+" but initialized "+actualBackend);
 const gl=renderer.backend.gl??renderer.backend.context;
 if(actualBackend==="webgl2"&&!(gl instanceof WebGL2RenderingContext))throw Error("HOLD WebGL2 context not actually initialized");
 const device=renderer.backend.device;let lost=null,uncaptured=[];
 if(actualBackend==="webgpu"){if(!device?.queue?.onSubmittedWorkDone)throw Error("HOLD actual WebGPU queue unavailable");device.lost.then(x=>{lost={reason:x.reason,message:x.message}});device.addEventListener("uncapturederror",x=>uncaptured.push(x.error.message));}
 renderer.setPixelRatio(pixelRatio);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;
 const square2Stage=await createSquare2Stage({renderer,base:square2StageBase,manifestPin:square2StageManifestPin,prototypePin:square2StagePrototypePin,progressArt:true});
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
 const pilotGroup=new T.Group();entityGroup.add(pilotGroup);
 const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 const nonwoodGroup=new T.Group();entityGroup.add(nonwoodGroup);
 const nonwood=await createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount,expectedBackend,candidateOriginalOrchardReadability});
 const barracksGroup=new T.Group();if(countBarracks)entityGroup.add(barracksGroup);
 const barracksPilot=countBarracks?await createCurrentBarracksPilotCount({renderer,entityGroup:barracksGroup,base:barracksBase,manifestPin:barracksManifestPin,independentAudit:barracksIndependentAudit,enabled:true,mapCount}):null;
 const woodsRequested=countAware||["tevy-current-woods","tevy-current-woods-webgl2"].includes(artProfile);
 const woods=woodsRequested?(countAware?await countAwarePilots.createWoods({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,mapCount}):await createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup})):null;
 const pilot=artProfile!=="baseline"?(countAware?await countAwarePilots.createSettlement({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,mapCount}):await createTevySettlementPilot({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1})):null;
 const newTerrain=artProfile!=="baseline"?(countAware?await (countAwarePilots.createTerrain??createCurrentTerrainPbrR199)({renderer,assetBase:terrainAssetBase,mapCount}):await createCurrentTerrainPbr({renderer,assetBase:terrainAssetBase,mapCount})):null;
 const physicalFog=countAware?createPhysicalFogVeil({renderer,scene,mapCount}):null;let fogProof=null;
 if(newTerrain)mats[0]=newTerrain.material;
 const director=artProfile!=="baseline"?createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality:"tevy-current"}):null;
 const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);
 let lastFog="",lastViewport=null,lastSession=null,lastSequence=0,lastTime=0,lastFrameTime=0,lastEvidence=null,activeScope=false;
 function rebuildTerrain(s){
  if(countAware){
   const data=countAwareGeometry(s,mapCount),geom=new T.BufferGeometry();
   geom.setAttribute("position",new T.BufferAttribute(data.position,3));geom.setAttribute("normal",new T.BufferAttribute(data.normal,3));geom.setAttribute("uv",new T.BufferAttribute(data.uv,2));geom.setAttribute("vcCell",new T.BufferAttribute(data.vcCell,2));fogProof=buildPhysicalFogDistance(s,mapCount,data);geom.setAttribute("vcFogDistance",new T.BufferAttribute(fogProof.distance,2));geom.setIndex(new T.BufferAttribute(data.index,1));for(const g of data.groups)geom.addGroup(g.start,g.count,g.materialIndex);
   terrain.geometry.dispose();terrain.geometry=geom;
   return {knownCells:data.knownCells,currentCells:data.currentCells,triangles:data.triangles,unknownRendered:false,flatLogicalGround:true,actualHex:data.hex,explicitMapCount:mapCount};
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
 function discard(id){const g=live.get(id);if(!g)return;g.mixer?.stopAllAction();g.constructionStage?.dispose();g.node.removeFromParent();live.delete(id);}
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
 function holdCountAware(reason){nonwoodGroup.visible=false;
  for(const id of [...live.keys()])discard(id);for(const n of rings.values())n.visible=false;
  terrainGroup.visible=false;entityGroup.visible=false;pilotGroup.visible=false;woodsGroup.visible=false;physicalFog?.hide();barracksGroup.visible=false;activeScope=false;lastEvidence=null;lastFog="";
  renderer.info.reset();renderer.render(scene,cam);return {status:"HOLD",reason,rendered:false,explicitMapCount:mapCount};
 }
 return {backend:actualBackend,deviceHealth:()=>({lost:lost?{...lost}:null,uncaptured:uncaptured.slice()}),async firstFrameEvidence(){if(actualBackend==="webgpu")await device.queue.onSubmittedWorkDone();else gl.finish();return {actual_backend:actualBackend,actual_gpu_queue_completed:actualBackend==="webgpu",webgl2_context_confirmed:actualBackend==="webgl2",timestamps_requested:false,device_lost:lost,uncaptured_errors:uncaptured.slice()};},sync(s,now=performance.now()){
  if(countAware&&s?.session===lastSession&&s.sequence<=lastSequence)return {status:"IGNORED_STALE_SNAPSHOT",rendered:false};
  if(!scoped(s)){if(countAware)return holdCountAware("HOLD exact current count-aware Timber authority");pilot?.sync(s);woods?.sync(s);pilotGroup.visible=false;woodsGroup.visible=false;for(const id of [...live.keys()])discard(id);terrainGroup.visible=false;activeScope=false;return {status:"HOLD",reason:countAware?"HOLD exact current count-aware Timber authority":"only actual 4P Timber current scope",rendered:false};}
  if(lastSession===s.session&&s.sequence<=lastSequence)return {status:"IGNORED_STALE_SNAPSHOT",rendered:false};
  if(lastSession!==s.session){for(const id of [...live.keys()])discard(id);lastFog="";lastSession=s.session;lastTime=now;}
  lastSequence=s.sequence;terrainGroup.visible=true;if(countAware)entityGroup.visible=true;activeScope=true;const dt=Math.max(0,Math.min(.1,(now-lastTime)/1000));lastTime=now;
  const fog=s.terrain.current_b64+"|"+s.terrain.explored_b64+"|"+s.terrain.known_terrain_b64;if(fog!==lastFog){if(countAware){try{terrainInfo=rebuildTerrain(s);}catch(e){return holdCountAware(String(e));}}else terrainInfo=rebuildTerrain(s);lastFog=fog;}
  const [x,y,w,h]=s.view.logical_rect;if(!lastViewport||lastViewport[0]!==w||lastViewport[1]!==h){renderer.setSize(w,h,false);lastViewport=[w,h];}
  camera(cam,s.view);sun.target.position.fromArray(s.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-28,45,19));sun.shadow.camera.left=-26;sun.shadow.camera.right=26;sun.shadow.camera.top=26;sun.shadow.camera.bottom=-26;
  let art,terrainArt,woodsArt,barracksArt=null;
  if(countAware){try{terrainArt=newTerrain.update(s);if(terrainArt.status!=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN")return holdCountAware(terrainArt.error??terrainArt.status);art=pilot.sync(s);woodsArt=woods.sync(s);if(!pilotRowsCurrent(s,art,'settlement')||!pilotRowsCurrent(s,woodsArt,'woods'))return holdCountAware("HOLD count-aware replacement authority");if(countBarracks){barracksArt=barracksPilot.sync(s);if(!pilotRowsCurrent(s,barracksArt,'settlement'))return holdCountAware("HOLD count-aware barracks replacement authority");barracksGroup.visible=true;}}catch(e){return holdCountAware(String(e));}}
  else{art=pilot?.sync(s)??null;terrainArt=newTerrain?.update(s)??null;woodsArt=woods?.sync(s)??null;}
  pilotGroup.visible=true;woodsGroup.visible=!!woods;nonwoodGroup.visible=true;
  const barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);
  // Only accepted actual current timber IDs. Old food/iron and all missing/held/out-of-view wood remain original.
  const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]);
  const nonwoodArt=nonwood.sync(s),nonwoodReplaced=new Set(nonwoodArt?.rendered?.map(x=>x.id)??[]),withheldNonwood=[];
  const current=new Set(),missing=[],actors=[],staticRows=[];for(const n of rings.values())n.visible=false;
  for(const a of s.actors){if(!isVisible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}current.add(id);const pose=update(row,a,dt);selection(id,a);actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose});}
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){
   if(!isVisible(s,a.cell)||kind==="keep"&&!a.alive||kind==="stock"&&a.left<=0)continue;
   const id=kind+":"+a.id;
   if(kind==="site"&&!a.done){
    const near=cameraVisible(s.view,a.world);
    if(a.owner===s.seat&&a.kind==="barracks"&&square2Stage){
     try{
      let row=live.get(id);
      if(row&&(row.key!=="actual-square2-paid-barracks-v3"||!row.constructionStage||!square2Stage.canReuse(s,a,row.constructionStage))){discard(id);row=null;}
      if(!row){const stage=square2Stage.create(s,a);entityGroup.add(stage.node);row={node:stage.node,key:"actual-square2-paid-barracks-v3",constructionStage:stage};live.set(id,row);}
      current.add(id);staticRows.push({id,kind:row.key,...row.constructionStage.evidence});
     }catch(e){discard(id);if(near)missing.push({id,kind:"actual-square2-paid-barracks-v3",reason:String(e)});}
    }else{discard(id);if(near)missing.push({id,kind:"actual-square2-other-stage-held",reason:"Partial square2 own barracks stage only; no unsupported substitution"});}
    continue;
   }
   if(kind==="stock"&&[0,2].includes(a.kind)&&nonwoodReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-r210-current-nonwood"});continue;}
   if(kind==="stock"&&[0,2].includes(a.kind)){discard(id);const sourceRow=s.nonwood_stock_art_current?.rows?.find(r=>r.id===a.id),near=cameraVisible(s.view,a.world);withheldNonwood.push({id,kind:a.kind,reason:sourceRow?(near?"actual_current_nonwood_asset_held":"off_camera_culled"):"native_full_mask_not_current",near_camera:near});if(sourceRow&&near)missing.push({id,kind:"current-nonwood",reason:"HOLD actual full current nonwood failed without old fallback"});continue;}
   if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-tevy-current-woods"});continue;}if(kind==="stock"&&a.kind===1){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"current-woodland",reason:"HOLD no exact current full wood geometry, no old fallback"});continue;}if(replaced.has(id)){discard(id);staticRows.push({id,kind:barracksIds.has(id)?"actual-r200:barracks":"actual-tevy:"+kind});continue;}const actualFlag=kind==="flag"&&countAware?actualCurrentFlagPresentation(a,mapCount,countFlagFamily):null;
   if(kind==="flag"&&countAware&&!actualFlag){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"flag",reason:"actual source shape/team/owner or audited factory prototype unavailable",actualOwner:a.owner,actualOwnerTeam:a.owner_team});continue;}
   const key=kind==="keep"?"keep:"+a.team:kind==="site"?"site:"+a.kind+":"+a.team+":"+(a.done?"complete":"construction"):kind==="stock"?"stock:"+a.kind:actualFlag?.key??("flag:"+(a.marker_shape??(a.id===0?"central":"outer"))+":owner:"+a.owner);
   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}if((kind==="keep"||kind==="site"||kind==="flag")&&typeof a.yaw!=="number"){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual static root yaw telemetry missing"});discard(id);continue;}
   update(row,a,dt);
   if(!(countAware?wholeCountAwareStaticCurrent(s,kind,a,row):wholeStaticCurrent(s,a,row))){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual full geometry footprint not currently visible"});discard(id);continue;}
   current.add(id);staticRows.push({id,kind:key,yaw:a.yaw??null,...(actualFlag??{})});
  }
  for(const id of [...live.keys()])if(!current.has(id))discard(id);
  const lighting=director?.update(cam,s)??null;
  const physicalFogArt=physicalFog?.update(s,cam,terrain.geometry,fogProof)??null;if(countAware&&physicalFogArt?.status!=="PRIVATE_ACTUAL_COUNT_PHYSICAL_NEUTRAL_FOG")return holdCountAware(physicalFogArt?.error??"HOLD physical fog");
  renderer.info.reset();renderer.render(scene,cam);
  lastEvidence={status:nonwoodArt?.status!=="PRIVATE_CURRENT_NONWOOD_ART"?"HOLD_CURRENT_NONWOOD_ART":missing.length?"HOLD_UNSUPPORTED_VISIBLE_ASSETS":countBarracks&&barracksArt?.status!=="PRIVATE_R196_CURRENT_BARRACKS_PRESENTED"?"HOLD_R200_CURRENT_BARRACKS":countAware&&woodsArt?.status!=="PRIVATE_CURRENT_WOODS"?"HOLD_COUNT_AWARE_WOODS":pilot&&(art.status!=="PRIVATE_TEVY_PREFABS_PRESENTED"||terrainArt.status!=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"||!art.rendered.length)?"HOLD_R186_CURRENT_ART":"PRIVATE_PLAYABLE_RENDERER_RESEARCH",artProfile,actualCurrent727PrivateOpeningResearch:true,actualNewFiveRoleConstructionCountArt:false,actualPrivateSquare2PaidBarracksV3:true,actualNewOrganicRoadCountArt:terrainArt?.actualConnectedRoadContinuity===true,actualCurrentCountCanopyThreeTree:woodsArt?.composition!=="mature-five-canopy",actualCandidateMatureCountCanopy:woodsArt?.composition==="mature-five-canopy"&&woodsArt?.matureFiveCanopy===true,actualCandidateMatureCountCanopyFallback:woodsArt?.actualFallbackGeometryOnly??false,...(countAware?{explicitMapCount:mapCount,actualHex:s.terrain.hex,currentPhysicalFog:physicalFogArt,...(countBarracks?{actualCurrentBarracks:barracksArt}:{})}:{}),tevy:art,currentWoodsArt:woodsArt,currentNonwoodArt:nonwoodArt,actualWithheldNonwood:withheldNonwood,currentTerrainArt:terrainArt,lighting,actual_backend:actualBackend,tick:s.tick,session:s.session,sequence:s.sequence,terrain:terrainInfo,actors,staticRows,missing,actual_source_roles_only:true,actual_world_geometry_loaded:false,full_terrain_art_equivalence:false,exact_animation_telemetry:actors.every(a=>a.pose.exact),visual_admission:false,public:false,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null};return lastEvidence;
 },frame(now=performance.now()){if(!activeScope||!lastEvidence)return null;const dt=lastFrameTime?Math.max(0,Math.min(.05,(now-lastFrameTime)/1000)):0;lastFrameTime=now;for(const row of live.values())row.mixer?.update(dt);renderer.info.reset();renderer.render(scene,cam);return {source_sequence:lastEvidence.sequence,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,actual_render_frame:true,simulation_advanced_by_renderer:false};},dispose(){nonwood?.dispose();barracksPilot?.dispose();physicalFog?.dispose();woods?.dispose();pilot?.dispose();newTerrain?.dispose();for(const id of [...live.keys()])discard(id);square2Stage.dispose();terrain.geometry.dispose();for(const m of mats)if(m!==newTerrain?.material)m.dispose();if(newTerrain)originalTerrainMaterial.dispose();meadow.dispose();earth.dispose();ringGeo.dispose();ringMat.dispose();for(const t of templates.values())t.family?.material.dispose();renderer.dispose();}};
}
