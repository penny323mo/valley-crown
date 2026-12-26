// Private detached developer-only actual native packet replay. No live model.
import {createDynamicBattle} from './runtime/dynamic-battle-scene.mjs';
import {validateCurrentOutpostStockPresentation} from './runtime/current-outpost-stock-authority.mjs';
const F=(v,m)=>{if(!v)throw Error('HOLD detached actual outpost '+m)};
const H=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
let pins=null;
let scene=null,results=[],snapshots=new Map(),errors=[],base=location.href,assetBase=new URL('./assets/',base).href;
const local=n=>new URL(n,assetBase).href;
async function actual(n,sha=null){const r=await fetch(new URL(n,base),{cache:'no-store',redirect:'error'});F(r.ok,'actual exact source '+n);const b=await r.arrayBuffer();if(sha)F(await H(b)===sha,'actual wire SHA '+n);return b;}
async function json(n,sha=null){const b=await actual(n,sha);return{json:JSON.parse(new TextDecoder().decode(b)),bytes:b.byteLength,sha256:await H(b)};}
window.addEventListener('error',e=>errors.push(String(e.message)));window.addEventListener('unhandledrejection',e=>errors.push(String(e.reason)));
function decode(b){return Uint8Array.from(atob(b),x=>x.charCodeAt(0));}
function decodeWire(raw){const t=raw.terrain;return {...raw,terrain:{...t,current:decode(t.current_b64),explored:decode(t.explored_b64),known:decode(t.known_terrain_b64)}};}
async function begin(label){
 scene?.dispose();scene=null;snapshots.clear();
 const [c,b,a,st]=await Promise.all(['assembled-catalog.json','barracks/barracks-source.json','barracks/independent-barracks-source-audit.json','construction-stage/actual-stage-prototypes-v2.json'].map(n=>json('assets/'+n)));
 const stage=await json('assets/construction-stage/manifest.json');
 const names=['horse.glb','rider0.glb','rider1.glb','original-core.glb','stable-current-site8.glb','ACTUAL-STABLE-INDEPENDENT-AUDIT.json','ACTUAL-STABLE-SEMANTIC-DEDUP.json','ACTUAL-STABLE-SOURCE-MATRIX.json'];
 const [horseBytes,rider0,rider1,originalLanceBytes,bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes]=await Promise.all(names.map(n=>actual('assets/mounted-current/'+n)));
 const privateActualMountedSources={actualPrivateLiveScope:true,horseBytes,riderBytes:[rider0,rider1],originalLanceBytes,stable:{bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes}};
 const privateActualAshSource={actualPrivateLiveAshScope:true,sourceCatalogSha256:'4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa',actualDetachedProofSha256:'de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89',public:false,base:local('ash/')};
 const privateActualOutpostStockSource={actualPrivateLiveOutpostScope:true,sourceCatalogSha256:'3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6',public:false,base:local('outpost-stock/')};
 const x=await json('fixture/ridge-home-native-packet.json','0690d4b2d192badeb03b087f8047dea7cc378ee69d343013d6fcdba89fe87c56'),s=decodeWire(x.json);
 F(x.bytes===1244785&&s.tick===1&&s.sequence===3&&s.view.orthographic_size===29&&s.native_ridge_art_current.current_cells===0&&s.outpost_stock_presentation.rows.length===0,'exact actual native scouted packet');
 validateCurrentOutpostStockPresentation(s,true);snapshots.set(String(label),s);
 const warehouse=await json('assets/completed-storehouse/storehouse-source-manifest.json');
 const canvas=document.querySelector('canvas');scene=await createDynamicBattle({canvas,catalog:c.json,assetBase,pixelRatio:1,expectedBackend:'webgpu',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu',barracksBase:local('barracks/'),barracksManifestPin:{file:'barracks-source.json',bytes:b.bytes,sha256:b.sha256},barracksIndependentAudit:a.json,tevyBase:local('tevy/'),decoderBase:local('tevy-decoders/'),terrainAssetBase:local('terrain-pbr/'),woodlandAssetBase:local('woodland/'),candidateKeepCourt:true,candidateFortifiedCourt:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateMatureHouse:true,candidateMatureGarrison:true,candidateNativeConstructionStage:false,candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:true,candidateCompletedStorehouse:true,completedStorehouseBase:local("completed-storehouse/"),completedStorehouseManifestPin:{file:"storehouse-source-manifest.json",sha256:warehouse.sha256,bytes:warehouse.bytes},candidateOriginalWardenHall:true,nativeConstructionStagePrototypePin:{file:'actual-stage-prototypes-v2.json',bytes:st.bytes,sha256:st.sha256},nativeConstructionStageBase:local('construction-stage/'),nativeConstructionStageManifestPin:{file:'manifest.json',bytes:stage.bytes,sha256:stage.sha256},candidateArchitectureContact:true,privateActualMountedSources,privateActualAshSource,privateActualWoodlandFloorSource:label==='B'?{privateScope:true,public:false,base:local('forest-floor/')}:null,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:local('nonwood/')});
 F(scene.backend==='webgpu','actual local WebGPU not fallback');
 return true;
}
async function arm(label){
 const s=snapshots.get(String(label)),tick=s?.tick;F(s&&scene,'exact native source arm');const e=scene.sync(s),gpu=await scene.firstFrameEvidence();
 F(gpu.actual_backend==='webgpu'&&gpu.actual_gpu_queue_completed&&!gpu.device_lost&&!gpu.uncaptured_errors?.length,'actual GPU queue');
 F(e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&!e.missing.length,'whole exact 811 current scene '+JSON.stringify({status:e.status,missing:e.missing,wood:e.currentWoodsArt,nonwood:e.currentNonwoodArt,contact:e.currentArchitectureContact}));
 const wood=e.currentWoodsArt.rendered;F(wood.length===6&&wood.every(x=>x.cells===25&&x.trees.length===5&&x.all_source_geometry_inside_actual_mask),'actual six native current near groves');
 const floor=e.actualCurrentWoodlandFloor??null;
 if(label==='B')F(floor?.status==='PRIVATE_CURRENT_WOODLAND_FLOOR'&&floor.actualRows.length===6&&floor.actualSupportCells>0&&floor.actualNonzeroSubpixels>0&&floor.noNewGeometry&&floor.noHiddenOrOutsideSupport&&floor.actualNativeStockAndPathsUnchanged,'actual current floor material support');
 else F(floor===null,'baseline unchanged');
 const row={label,tick,sequence:s.sequence,camera:s.view,packetSha256:'0690d4b2d192badeb03b087f8047dea7cc378ee69d343013d6fcdba89fe87c56',actualFloor:floor,actualWood:wood,actualNonwood:e.currentNonwoodArt,actualWithheldNonwood:e.actualNonwoodWithheld,actualActors:e.actors,actualStaticRows:e.staticRows,draws:e.draws,wholeSceneStatus:e.status,wholeSceneMissing:e.missing,device:gpu,actualNoNativeGame:true,actualSignedHostedDetachedOnly:true,public:false};results.push(row);return row;
}
window.VC_R281_DETACHED={begin,arm,finish:()=>({results,errors,actualNativePackets:true,actualLive:false,actualSignedHostedDetached:true,public:false})};
