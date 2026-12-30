/** Exact private 4P native boot + trusted optional Three.js overlay.
 * R56 post-export qualification is distinct from the original held export.
 * Native canvas retained; no legacy host, old PCK, persistent save or draw lease.
 */
import {installSpacingThreeHost,isAdmittedSpacingFrame,isSpacingRendererHostAdmitted,HOST,WIRE,BASE,MODEL,GEOMETRY,QUALIFIED_PACK_SHA256,QUALIFIED_ROUTE_PROOF_SHA256,QUALIFIED_RENDER_SOURCE_SHA256} from './r83-startup-admission.mjs';
import {installSharedPckAssets,releaseSharedPckAssets,sharedPckAssetDiagnostics} from './shared-pck-runtime-registry-r84.mjs';
const MANIFEST_SHA='',MANIFEST_BYTES=0;
const ADMISSION_SHA='',PACK_SHA='',NATIVE_PROOF='',RENDER_SOURCE='';
const STEM='frontier-r83-startup-lease';
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const HEX=/^[a-f0-9]{64}$/;
const root=new URL('../',import.meta.url);
function ck(ok,message){if(!ok)throw Error('R65 private HOLD: '+message);}
function local(name){
 ck(typeof name==='string'&&name!==''&&name.split('/').every(p=>p!==''&&p!=='.'&&p!=='..'&&!p.includes(':')&&!p.includes(String.fromCharCode(92))),'unsafe local path');
 const u=new URL(name,root);ck(u.origin===location.origin&&u.pathname.startsWith(root.pathname)&&!u.search&&!u.hash,'same origin exact asset');return u;
}
async function exactFetch(name,row){
 ck(!!row&&HEX.test(row.sha256)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0,'exact bytes pin');
 const u=local(name),r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 ck(r.ok&&r.url===u.href,'exact asset HTTP '+name);
 const b=await r.arrayBuffer();ck(b.byteLength===row.bytes&&await sha(b)===row.sha256,'exact asset content '+name);return b;
}
const entry=document.getElementById('r56-three-toggle'),balancedEntry=document.getElementById('r59-balanced-toggle'),entryNote=document.getElementById('r56-three-note'),nativeCanvas=document.getElementById('canvas');
let state='native-loading',reason='',client=null,overlay=null,attempted=false,latest=null,booted=false;
const events=[],replies=[];
function bounded(q,v){q.push(v);if(q.length>64)q.shift();}
const snapshotSummary=s=>s?.active?{active:true,schema:s.schema,session:s.session,sequence:s.sequence,tick:s.tick,paused:s.paused,input_allowed:s.input_allowed,lineage:s.lineage,spacing_authority:s.spacing_authority,r53_render_authority:s.r53_render_authority,presentation_lease:s.presentation_lease,startup_transition:s.startup_transition,view:s.view,hud:s.hud,actors:s.actors,sites:s.sites,keeps:s.keeps,stocks:s.stocks,flags:s.flags}:{active:false,session:s?.session??0,sequence:s?.sequence??0};
function reflect(){
 const ready=booted&&client?.isFresh?.()&&isAdmittedSpacingFrame(client?.snapshot)&&client.snapshot.input_allowed===true&&!client.snapshot.paused;
 entry.hidden=attempted||!ready||state==='native-boot-hold'||document.hidden;
 entry.disabled=entry.hidden;balancedEntry.hidden=entry.hidden;balancedEntry.disabled=entry.disabled;
 entryNote.hidden=!booted||!attempted||state==='overlay-visible';
 entryNote.textContent=state==='opening-three'?'載入實際 3D 視圖…':state==='native-paid-art-loading'?'正在載入當前建築高清素材 · 原生戰場仍在運行':state==='native-three-hold'?'3D 未達標 · 正在恢復原生戰場':state==='native-return'?'已返回原生戰場':'';
}
function closeOverlay(why,returned=false){
 if(attempted){state=returned?'native-return':'native-three-hold';reason=String(why||'');const x=overlay;overlay=null;x?.dispose();}
 reflect();
}
async function openThree(e,m,mode){
 if(!e.isTrusted||attempted||!booted||document.hidden||!client.isFresh()||!isAdmittedSpacingFrame(client.snapshot))return;
 ck(Object.hasOwn(m.hdModes,mode),'explicit HD mode; no auto fallback');const startupOptIn=client.userOptIn(e);attempted=true;state='opening-three';reason='';reflect();
 try{
  // Verify exact selected integration entry bytes before requesting module.
  // Native renderer does not install an old global host or claim a draw lease.
  await exactFetch('runtime/r58-four-hd-integrate.mjs',m.finalRendererFiles['runtime/r58-four-hd-integrate.mjs']);
  const module=await import('./r58-four-hd-integrate.mjs');
  ck(client.isFresh()&&isAdmittedSpacingFrame(client.snapshot)&&state==='opening-three','native source changed during verified module load');
  const next=await module.openSpacingThreeGame({client,nativeCanvas,r58HDMode:mode,startupOptIn,assetBase:local('assets/assembled-catalog.json').href.replace(/assembled-catalog\.json$/,''),
   onEvidence:v=>{bounded(events,v);if(v.kind==='r59-current-paid-source-gate'&&!v.ready&&state==='overlay-visible'){state='native-paid-art-loading';reflect();}if(v.kind==='actual-r53-three-native-frame'&&state==='native-paid-art-loading'){state='overlay-visible';reflect();}if(v.kind==='actual-r83-native-lease-first-frame'&&v.r58HDMode===mode&&state==='opening-three'){state='overlay-visible';reflect();}},
   onHold:why=>closeOverlay(why,String(why).startsWith('R53 user returned'))});
  if(state!=='overlay-visible'||!client.isFresh()||!isAdmittedSpacingFrame(client.snapshot)){next.dispose();closeOverlay('source lost during actual renderer admission');return;}
  overlay=next;
 }catch(error){closeOverlay(String(error));console.error(error);}finally{const actual=sharedPckAssetDiagnostics();if(actual)bounded(events,{kind:"r84-exact-shared-image-use",...actual,actualHttpAvoidanceNotYetMeasured:true});releaseSharedPckAssets();}
}
async function boot(){
 const status=document.getElementById('status'),bar=document.getElementById('status-progress'),note=document.getElementById('status-notice');
 if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'fresh secure context without service worker');
  ck(!window.ValleyCrownRenderBridge&&!window.ValleyCrownSpacingRenderBridge&&!window[HOST],'single new host only');
  ck(PACK_SHA===QUALIFIED_PACK_SHA256&&NATIVE_PROOF===QUALIFIED_ROUTE_PROOF_SHA256&&RENDER_SOURCE===QUALIFIED_RENDER_SOURCE_SHA256,'new filled exact source pins');
  const raw=await exactFetch('r83-startup-manifest.json',{sha256:MANIFEST_SHA,bytes:MANIFEST_BYTES});
  const m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
  ck(m.schema==='vc-r83-private-startup-lease-stage/1'&&m.private===true&&m.public===false&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY&&m.wire===WIRE&&m.nativeCanvasRequired===true&&m.nativePresentationLease==='vc-r61-native-3d-lease/1'&&m.nativeStartupTransition==='vc-r83-pulse-ack-frozen-visible-scene/1'&&m.nativeDrawLeaseCapable===true&&m.saveMode==='fresh_only_codec_unqualified'&&m.mainScene==='res://frontier_r51_spacing_view.tscn'&&m.stem===STEM&&m.admissionReceiptSha256===ADMISSION_SHA&&m.actualPostExportNativeProofSha256===NATIVE_PROOF&&m.renderSourceSha256===RENDER_SOURCE&&m.pack.sha256===PACK_SHA&&m.pack.path===STEM+'-'+PACK_SHA+'.pck','exact private post-export stage manifest');
  ck(m.newExport===true&&m.postExportRouteProof===true&&m.engineJS.path===STEM+'.js'&&m.wasm.path===STEM+'.wasm','honest held export provenance and exact engine files');
  const engineScript=document.getElementById('r56-native-engine');
  ck(engineScript?.src===local(m.engineJS.path).href&&engineScript.integrity===m.engineJS.sri,'exact engine script SRI');
  const hostScript=document.getElementById('r56-host-module');
  ck(hostScript?.href===local('runtime/r83-startup-admission.mjs').href&&hostScript.integrity===m.hostModuleSRI,'exact admitted host modulepreload SRI');
  await exactFetch('runtime/r83-startup-admission.mjs',m.finalRendererFiles['runtime/r83-startup-admission.mjs']);
  const cfg=JSON.parse(document.getElementById('r56-native-config').textContent);
  ck(cfg.executable===STEM&&cfg.mainPack===m.pack.path&&cfg.fileSizes[m.pack.path]===m.pack.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.ensureCrossOriginIsolationHeaders===false&&Array.isArray(cfg.persistentPaths)&&cfg.persistentPaths.length===0&&cfg.gdextensionLibs?.length===0,'actual fresh no-thread loader config');
  ck(typeof Engine==='function'&&typeof Engine.load==='function','actual exported Engine available');
  const missing=Engine.getMissingFeatures({threads:false});ck(!missing.length,'Godot native requirements: '+missing.join(', '));
  let pack=await exactFetch(m.pack.path,m.pack);
  // Manifest is already exact SHA-pinned, and pack is already fully SHA-
  // verified. Index generated from actual new PCK physical directory.
  // Retain only the three common diffuse assets (11.3MB in R83); the
  // optional balanced normal/ARM bytes remain exact HTTP if desired.
  ck(m.sharedNativeImageIndex?.pack_sha256===m.pack.sha256,'exact shared image index pack');
  const shared=installSharedPckAssets({pack,index:m.sharedNativeImageIndex,verifiedPackSha256:m.pack.sha256,assetRoot:local('assets/assembled-catalog.json').href.replace(/assembled-catalog\.json$/,''),retainModes:['full']});
  bounded(events,{kind:'r84-exact-shared-image-cache',...shared,actualHttpAvoidanceNotYetMeasured:true});
  window.addEventListener('pagehide',releaseSharedPckAssets,{once:true});

  // Verify a clone of actual retained WASM response used by Engine.init.
  const wasmResponse=await Engine.load(m.stem,m.wasm.bytes);
  let wasm=await wasmResponse.clone().arrayBuffer();
  ck(wasm.byteLength===m.wasm.bytes&&await sha(wasm)===m.wasm.sha256,'retained actual WASM bytes mismatch');wasm=null;
  const admitted=installSpacingThreeHost(window,{actualSha256:m.pack.sha256,routeProofSha256:m.actualPostExportNativeProofSha256,renderSourceSha256:m.renderSourceSha256},{
   onSnapshot:s=>{latest=s;reflect();},
   onReply:p=>{bounded(replies,{schema:p.schema,session:p.session,request_id:p.request_id,accepted:p.accepted,reason:p.reason,startup_eligibility:p.startup_eligibility??null,startup_watchdog_ack:p.startup_watchdog_ack??null,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence,selected:p.snapshot?.hud?.selected,bank:p.snapshot?.hud?.bank});overlay?.reply(p);},
   onHold:why=>{if(attempted)closeOverlay(why);else{reason=String(why);reflect();}}
  });
  ck(admitted.ok&&window[HOST]?.protocol===WIRE&&window[HOST]?.nativeCanvasRequired===true&&window[HOST]?.presentationLease==='vc-r61-native-3d-lease/1'&&window[HOST]?.startupTransition==='vc-r83-pulse-ack-frozen-visible-scene/1'&&isSpacingRendererHostAdmitted(window),'new exact native host');
  client=admitted.client;
  // Readback is a copy of observed current packets and actual renderer receipt.
  // No synthetic frames, direct command methods, or hidden state exported.
  Object.defineProperty(window,'ValleyCrownR83PrivateReadback',{value:()=>structuredClone({schema:'vc-r83-private-browser-readback/1',state,reason,attempted,booted,host:{wire:window[HOST]?.protocol,actualAdmitted:isSpacingRendererHostAdmitted(window),nativeCanvasRequired:window[HOST]?.nativeCanvasRequired,presentationLease:window[HOST]?.presentationLease},native:snapshotSummary(latest),nativeFresh:client?.isFresh?.()??false,actualFrameAdmitted:isAdmittedSpacingFrame(client?.snapshot),displayed:snapshotSummary(overlay?.displayedSnapshot),renderEvidence:overlay?.evidence??null,actualNativeCanvas:{connected:nativeCanvas.isConnected,visibility:getComputedStyle(nativeCanvas).visibility,display:getComputedStyle(nativeCanvas).display,pointerEvents:nativeCanvas.style.pointerEvents},events,replies,private:true,public:false,phonePerformanceVerified:false}),writable:false,configurable:false});
  entry.addEventListener('click',e=>openThree(e,m,'full-2k'));balancedEntry.addEventListener('click',e=>openThree(e,m,'mobile-balanced-2k-diffuse'));document.addEventListener('visibilitychange',reflect);
  const engine=new Engine(cfg);await engine.init(m.stem);await engine.preloadFile(pack,m.pack.path);pack=null;
  await engine.start({args:['--main-pack',m.pack.path],mainPack:m.pack.path,persistentPaths:[],onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}});
  if(status)status.remove();booted=true;state='native-ready';reflect();
 }catch(error){
  state='native-boot-hold';reason=String(error);entry.hidden=true;
  if(bar)bar.style.display='none';if(note){note.style.display='block';note.textContent=String(error?.message||error);}if(status)status.style.visibility='visible';
  console.error(error); // no auto retry or old fallback
 }
}
boot();
