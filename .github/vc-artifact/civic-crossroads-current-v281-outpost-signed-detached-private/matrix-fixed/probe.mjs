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
async function begin(){
 scene?.dispose();scene=null;snapshots.clear();
 const [c,b,a,st]=await Promise.all(['assembled-catalog.json','barracks/barracks-source.json','barracks/independent-barracks-source-audit.json','construction-stage/actual-stage-prototypes-v2.json'].map(n=>json('assets/'+n)));
 const stage=await json('assets/construction-stage/manifest.json');
 const names=['horse.glb','rider0.glb','rider1.glb','original-core.glb','stable-current-site8.glb','ACTUAL-STABLE-INDEPENDENT-AUDIT.json','ACTUAL-STABLE-SEMANTIC-DEDUP.json','ACTUAL-STABLE-SOURCE-MATRIX.json'];
 const [horseBytes,rider0,rider1,originalLanceBytes,bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes]=await Promise.all(names.map(n=>actual('assets/mounted-current/'+n)));
 const privateActualMountedSources={actualPrivateLiveScope:true,horseBytes,riderBytes:[rider0,rider1],originalLanceBytes,stable:{bytes,auditBytes,dedupAuditBytes,sourceMatrixAuditBytes}};
 const privateActualAshSource={actualPrivateLiveAshScope:true,sourceCatalogSha256:'4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa',actualDetachedProofSha256:'de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89',public:false,base:local('ash/')};
 const privateActualOutpostStockSource={actualPrivateLiveOutpostScope:true,sourceCatalogSha256:'3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6',public:false,base:local('outpost-stock/')};
 const plan=await json('fixture/packet-pins.json');pins=plan.json.packet_rows;F(plan.json.schema==='vc-r281-compiled-native-detached-packet-pins/1'&&plan.json.actual_compiled_native_packet_pass===true&&!plan.json.public,'actual official packet pin');for(const [label,row] of Object.entries(pins)){const x=await json('fixture/'+row.file,row.sha256),s=decodeWire(x.json);F(s.tick===row.tick&&x.bytes===row.bytes,'actual exact native tick');validateCurrentOutpostStockPresentation(s,true);snapshots.set(label,s);}
 const canvas=document.querySelector('canvas');scene=await createDynamicBattle({canvas,catalog:c.json,assetBase,pixelRatio:1,expectedBackend:'webgpu',artProfile:'tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu',barracksBase:local('barracks/'),barracksManifestPin:{file:'barracks-source.json',bytes:b.bytes,sha256:b.sha256},barracksIndependentAudit:a.json,tevyBase:local('tevy/'),decoderBase:local('tevy-decoders/'),terrainAssetBase:local('terrain-pbr/'),woodlandAssetBase:local('woodland/'),candidateKeepCourt:true,candidateFortifiedCourt:true,candidateMatureFortress:true,candidateMainKeepDetail:true,candidateMatureHouse:true,candidateMatureGarrison:true,candidateNativeConstructionStage:false,candidateNativeConstructionSourceArt:true,candidateNativeConstructionProgressArt:false,nativeConstructionStagePrototypePin:{file:'actual-stage-prototypes-v2.json',bytes:st.bytes,sha256:st.sha256},nativeConstructionStageBase:local('construction-stage/'),nativeConstructionStageManifestPin:{file:'manifest.json',bytes:stage.bytes,sha256:stage.sha256},candidateArchitectureContact:true,privateActualMountedSources,privateActualAshSource,privateActualOutpostStockSource,privateActualOutpostDiagnostic:true,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:local('nonwood/')});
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
  else if(r.state==='native_owned_current_full'){F(draw.has(id)||by.get(id)?.state==='actual_full_current_offcamera','full source either actual mounted or real offcamera');if(draw.has(id))F(draw.get(id).actualFullSupportCurrent&&draw.get(id).actualSourcePhysicalSAT&&draw.get(id).actualMeshWorldTransformFinite&&draw.get(id).actualMeshWorldMatchesNativeSAT&&draw.get(id).actualMeshWorldMatrix?.length===16&&draw.get(id).actualMeshWorldMatrix.every(Number.isFinite),'actual full source SAT and exact real finite mesh world matrix');}
 }
 if(tick===175)F(!all.some(x=>x.id===43)&&[46,47,48].every(z=>by.get('stock:'+z)?.state==='native_owned_current_partial'),'actual pre-sight/no ally partial draw');
 if(tick===181)F(by.get('stock:43')?.state==='native_neutral_hidden'&&!mounted.includes('stock:43'),'actual neutral hidden');
 if(tick===183||tick===186){const close=String(label).endsWith('-camera');F((close?[40,43,44]:[40,43]).every(z=>draw.has('stock:'+z)&&mounted.includes('stock:'+z)),close?'all three actual current enemy attachments mounted in actual centered 12m camera':'actual current near-camera enemy food and wood mounted');if(!close)F(by.get('stock:44')?.state==='actual_full_current_offcamera'&&!mounted.includes('stock:44')&&!draw.has('stock:44'),'actual iron attachment lies strictly outside original near-camera margin');}
 const row={tick,sequence:s.sequence,label,packetSha256:pins[String(label)].sha256,camera:s.view,actualNativeScope:a,wholeSceneStatus:e.status,wholeSceneMissing:e.missing,device:gpu,actualNoNativeGame:true,actualSignedHostedDetachedOnly:true,public:false};results.push(row);
 return row;
}
window.VC_R281_DETACHED={begin,arm,diagnostic:async id=>{const s=snapshots.get('183-camera');F(s?.tick===183&&s.view.orthographic_size===12&&pins['183-camera'].sha256==='9b3af593fb735ac133e6fc2003573b5ee3a427f1bef163341081aadf566ad169','actual admitted exact same camera packet');F(results.length===2&&results[0].label==='181-camera'&&results[1].label==='183-camera'&&JSON.stringify(results[0].camera)===JSON.stringify(results[1].camera),'actual same camera neutral then owned native model packets');return await scene.privateOutpostDiagnosticFrame(id);},finish:()=>({results,errors,actualNativePackets:true,actualLive:false,actualSignedHostedDetached:true,public:false})};
