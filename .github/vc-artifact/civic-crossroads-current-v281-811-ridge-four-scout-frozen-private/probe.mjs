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
 const x=await json('fixture/ridge-revealed-native-packet.json','0aba126bbbf30c15090d667f5fd6332c033323dec02c0bfef54f66f21abd6ba9'),s=decodeWire(x.json);
 F(x.bytes===1270728&&s.tick===64&&s.sequence===8&&s.view.orthographic_size===29&&s.native_ridge_art_current.row_sha256==='60b408fa4849393fb8ad0eeb5ffa6eaf2dae27c16c4f390b59f174b907acec15','exact actual native scouted packet');
 validateCurrentOutpostStockPresentation(s,true);snapshots.set(String(label),s);
 const warehouse=await json('assets/completed-storehouse/storehouse-source-manifest.json');
 const canvas=document.querySelector('canvas');scene=await createDynamicBattle({canvas,catalog:c.json,assetBase,pixelRatio:1,expectedBackend:'webgpu',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu',barracksBase:local('barracks/'),barracksManifestPin:{file:'barracks-source.json',bytes:b.bytes,sha256:b.sha256},barracksIndependentAudit:a.json,tevyBase:local('tevy/'),decoderBase:local('tevy-decoders/'),terrainAssetBase:local('terrain-pbr/'),woodlandAssetBase:local('woodland/'),candidateKeepCourt:true,candidateFortifiedCourt:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateMatureHouse:true,candidateMatureGarrison:true,candidateNativeConstructionStage:false,candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:true,candidateCompletedStorehouse:true,completedStorehouseBase:local("completed-storehouse/"),completedStorehouseManifestPin:{file:"storehouse-source-manifest.json",sha256:warehouse.sha256,bytes:warehouse.bytes},candidateOriginalWardenHall:true,nativeConstructionStagePrototypePin:{file:'actual-stage-prototypes-v2.json',bytes:st.bytes,sha256:st.sha256},nativeConstructionStageBase:local('construction-stage/'),nativeConstructionStageManifestPin:{file:'manifest.json',bytes:stage.bytes,sha256:stage.sha256},candidateArchitectureContact:true,privateActualMountedSources,privateActualAshSource,privateActualOutpostStockSource,privateActualSmallMaskedGrove:true,privateActualFrozenRidge:label==="B"?{snapshot:s,base:local("native-ridge/")}:null,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:local('nonwood/')});
 F(scene.backend==='webgpu','actual local WebGPU not fallback');
 return true;
}
async function arm(label){
 const s=snapshots.get(String(label)),tick=s?.tick;F(s&&scene,'exact native source arm');const e=scene.sync(s),gpu=await scene.firstFrameEvidence(),a=e.actualCurrentOutpostSource;
 F(gpu.actual_backend==='webgpu'&&gpu.actual_gpu_queue_completed&&!gpu.device_lost&&!gpu.uncaptured_errors?.length,'actual GPU queue');
 F(a?.status==='PRIVATE_ACTUAL_CURRENT_OUTPOST_SOURCE'&&!a.missing.length&&e.actualOutpostGenericFallbackIds?.length===0,'actual outpost source-only status '+JSON.stringify(a));
 const mounted=a.actualMountedIds,by=new Map(a.withheld.map(x=>[x.id,x])),draw=new Map(a.rendered.map(x=>[x.id,x]));
 const all=s.outpost_stock_presentation.rows;
 for(const r of all){const id='stock:'+r.id;
  if(r.state==='native_neutral_hidden'||r.state==='native_owned_current_partial')F(!mounted.includes(id)&&!draw.has(id)&&by.get(id)?.state===r.state,'no hidden/partial geometry '+id);
  else if(r.state==='native_owned_current_full'){F(draw.has(id)||by.get(id)?.state==='actual_full_current_offcamera','full source either actual mounted or real offcamera');if(draw.has(id))F(draw.get(id).actualFullSupportCurrent&&draw.get(id).actualSourcePhysicalSAT,'actual full source SAT');}
 }
 F(e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&!e.missing.length,'whole real visible 811 scope '+JSON.stringify({status:e.status,missing:e.missing,wood:e.currentWoodsArt,nonwood:e.currentNonwoodArt,contact:e.currentArchitectureContact}));
 F(!mounted.includes('stock:47')&&by.get('stock:47')?.state==='native_neutral_hidden','actual neutral legacy attachment hidden');
 const wood=e.currentWoodsArt.rendered,small=wood.find(x=>x.stock===62);
 F(small?.actualSmallCurrentGrove===true&&small.cells===9&&small.trees.length===3&&small.all_source_geometry_inside_actual_mask===true,'actual finite 9-cell ordinary source fit');
 F(wood.every(x=>x.cells===25&&x.trees.length===5||x.stock===62&&x.cells===9&&x.trees.length===3),'existing exact 25-cell five canopy (no fallback)');
 const ridge=e.actualCurrentNativeRidge??null;
 if(label==='B'){F(ridge?.status==='PRIVATE_ACTUAL_CURRENT_NATIVE_RIDGE'&&ridge.sourceRowSHA===s.native_ridge_art_current.row_sha256&&ridge.triangles===272&&ridge.vertices===340&&ridge.castShadow===false&&ridge.allGeometryWithinOwnCurrentPhysicalNativeCell===true,'exact native ridge geometry');const z=ridge.physicalFogEdge;F(z.actualSourceGeometryUnchanged&&z.noHiddenGeometry&&z.fadeInwardOnly&&z.opaqueInteriorTriangles+z.physicalFogEdgeTriangles===272,'exact physical inward edge');}
 else F(ridge===null,'baseline ridge unchanged absent');
 const row={label,tick,sequence:s.sequence,camera:s.view,packetSha256:'0aba126bbbf30c15090d667f5fd6332c033323dec02c0bfef54f66f21abd6ba9',actualNativeScope:a,actualRidge:ridge,actualWood:wood,actualNonwood:e.currentNonwoodArt,actualWithheldNonwood:e.actualNonwoodWithheld,actualActors:e.actors,actualStaticRows:e.staticRows,draws:e.draws,wholeSceneStatus:e.status,wholeSceneMissing:e.missing,device:gpu,actualNoNativeGame:true,actualSignedHostedDetachedOnly:true,public:false};results.push(row);return row;
}
window.VC_R281_DETACHED={begin,arm,finish:()=>({results,errors,actualNativePackets:true,actualLive:false,actualSignedHostedDetached:true,public:false})};
