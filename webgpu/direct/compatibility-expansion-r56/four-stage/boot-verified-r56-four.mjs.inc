/** Exact private 4P native boot + trusted optional Three.js overlay.
 * R56 post-export qualification is distinct from the original held export.
 * Native canvas retained; no legacy host, old PCK, persistent save or draw lease.
 */
import {installSpacingThreeHost,isAdmittedSpacingFrame,isSpacingRendererHostAdmitted,HOST,WIRE,BASE,MODEL,GEOMETRY,QUALIFIED_PACK_SHA256,QUALIFIED_ROUTE_PROOF_SHA256,QUALIFIED_RENDER_SOURCE_SHA256} from './r53-spacing-render-admission.mjs';
const MANIFEST_SHA='__MANIFEST_SHA__',MANIFEST_BYTES=__MANIFEST_BYTES__;
const ADMISSION_SHA='__ADMISSION_SHA__',PACK_SHA='__PACK_SHA__',NATIVE_PROOF='__PROOF_SHA__',RENDER_SOURCE='__RENDER_SOURCE_SHA__';
const STEM='frontier-spacing-three-r55';
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const HEX=/^[a-f0-9]{64}$/;
const root=new URL('../',import.meta.url);
function ck(ok,message){if(!ok)throw Error('R56 private HOLD: '+message);}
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
const entry=document.getElementById('r56-three-toggle'),entryNote=document.getElementById('r56-three-note'),nativeCanvas=document.getElementById('canvas');
let state='native-loading',reason='',client=null,overlay=null,attempted=false,latest=null,booted=false;
const events=[],replies=[];
function bounded(q,v){q.push(v);if(q.length>64)q.shift();}
const snapshotSummary=s=>s?.active?{active:true,schema:s.schema,session:s.session,sequence:s.sequence,tick:s.tick,paused:s.paused,input_allowed:s.input_allowed,lineage:s.lineage,spacing_authority:s.spacing_authority,r53_render_authority:s.r53_render_authority,view:s.view,hud:s.hud,actors:s.actors,sites:s.sites,keeps:s.keeps,stocks:s.stocks,flags:s.flags}:{active:false,session:s?.session??0,sequence:s?.sequence??0};
function reflect(){
 const ready=booted&&client?.isFresh?.()&&isAdmittedSpacingFrame(client?.snapshot)&&client.snapshot.input_allowed===true&&!client.snapshot.paused;
 entry.hidden=attempted||!ready||state==='native-boot-hold'||document.hidden;
 entry.disabled=entry.hidden;
 entryNote.hidden=!booted||!attempted||state==='overlay-visible';
 entryNote.textContent=state==='opening-three'?'載入實際 3D 視圖…':state==='native-three-hold'?'3D 未達標 · 保留原生戰場':state==='native-return'?'已返回原生戰場':'';
}
function closeOverlay(why,returned=false){
 if(attempted){state=returned?'native-return':'native-three-hold';reason=String(why||'');const x=overlay;overlay=null;x?.dispose();}
 reflect();
}
async function openThree(e,m){
 if(!e.isTrusted||attempted||!booted||document.hidden||!client.isFresh()||!isAdmittedSpacingFrame(client.snapshot))return;
 attempted=true;state='opening-three';reason='';reflect();
 try{
  // Verify exact selected integration entry bytes before requesting module.
  // Native renderer does not install an old global host or claim a draw lease.
  await exactFetch('runtime/r53-spacing-integrate.mjs',m.finalRendererFiles['runtime/r53-spacing-integrate.mjs']);
  const module=await import('./r53-spacing-integrate.mjs');
  ck(client.isFresh()&&isAdmittedSpacingFrame(client.snapshot)&&state==='opening-three','native source changed during verified module load');
  const next=await module.openSpacingThreeGame({client,nativeCanvas,assetBase:local('assets/assembled-catalog.json').href.replace(/assembled-catalog\.json$/,''),
   onEvidence:v=>{bounded(events,v);if(v.kind==='actual-r53-three-first-frame'&&state==='opening-three'){state='overlay-visible';reflect();}},
   onHold:why=>closeOverlay(why,String(why).startsWith('R53 user returned'))});
  if(state!=='overlay-visible'||!client.isFresh()||!isAdmittedSpacingFrame(client.snapshot)){next.dispose();closeOverlay('source lost during actual renderer admission');return;}
  overlay=next;
 }catch(error){closeOverlay(String(error));console.error(error);}
}
async function boot(){
 const status=document.getElementById('status'),bar=document.getElementById('status-progress'),note=document.getElementById('status-notice');
 if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'fresh secure context without service worker');
  ck(!window.ValleyCrownRenderBridge&&!window.ValleyCrownSpacingRenderBridge&&!window[HOST],'single new host only');
  ck(PACK_SHA===QUALIFIED_PACK_SHA256&&NATIVE_PROOF===QUALIFIED_ROUTE_PROOF_SHA256&&RENDER_SOURCE===QUALIFIED_RENDER_SOURCE_SHA256,'new filled exact source pins');
  const raw=await exactFetch('r56-four-manifest.json',{sha256:MANIFEST_SHA,bytes:MANIFEST_BYTES});
  const m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
  ck(m.schema==='vc-r56-private-spacing-three-stage-manifest/1'&&m.private===true&&m.public===false&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY&&m.wire===WIRE&&m.nativeCanvasRequired===true&&m.nativeDrawLease===false&&m.saveMode==='fresh_only_codec_unqualified'&&m.mainScene==='res://frontier_r51_spacing_view.tscn'&&m.stem===STEM&&m.admissionReceiptSha256===ADMISSION_SHA&&m.actualPostExportNativeProofSha256===NATIVE_PROOF&&m.renderSourceSha256===RENDER_SOURCE&&m.pack.sha256===PACK_SHA&&m.pack.path===STEM+'-'+PACK_SHA+'.pck','exact private post-export stage manifest');
  ck(m.originalExportGateHeld===true&&m.noNewExport===true&&m.engineJS.path===STEM+'.js'&&m.wasm.path===STEM+'.wasm','honest held export provenance and exact engine files');
  const engineScript=document.getElementById('r56-native-engine');
  ck(engineScript?.src===local(m.engineJS.path).href&&engineScript.integrity===m.engineJS.sri,'exact engine script SRI');
  const hostScript=document.getElementById('r56-host-module');
  ck(hostScript?.href===local('runtime/r53-spacing-render-admission.mjs').href&&hostScript.integrity===m.hostModuleSRI,'exact admitted host modulepreload SRI');
  await exactFetch('runtime/r53-spacing-render-admission.mjs',m.finalRendererFiles['runtime/r53-spacing-render-admission.mjs']);
  const cfg=JSON.parse(document.getElementById('r56-native-config').textContent);
  ck(cfg.executable===STEM&&cfg.mainPack===m.pack.path&&cfg.fileSizes[m.pack.path]===m.pack.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.ensureCrossOriginIsolationHeaders===false&&Array.isArray(cfg.persistentPaths)&&cfg.persistentPaths.length===0&&cfg.gdextensionLibs?.length===0,'actual fresh no-thread loader config');
  ck(typeof Engine==='function'&&typeof Engine.load==='function','actual exported Engine available');
  const missing=Engine.getMissingFeatures({threads:false});ck(!missing.length,'Godot native requirements: '+missing.join(', '));
  let pack=await exactFetch(m.pack.path,m.pack);
  // Verify a clone of actual retained WASM response used by Engine.init.
  const wasmResponse=await Engine.load(m.stem,m.wasm.bytes);
  let wasm=await wasmResponse.clone().arrayBuffer();
  ck(wasm.byteLength===m.wasm.bytes&&await sha(wasm)===m.wasm.sha256,'retained actual WASM bytes mismatch');wasm=null;
  const admitted=installSpacingThreeHost(window,{actualSha256:m.pack.sha256,routeProofSha256:m.actualPostExportNativeProofSha256,renderSourceSha256:m.renderSourceSha256},{
   onSnapshot:s=>{latest=s;reflect();},
   onReply:p=>{bounded(replies,{schema:p.schema,session:p.session,request_id:p.request_id,accepted:p.accepted,reason:p.reason,tick:p.snapshot?.tick,sequence:p.snapshot?.sequence,selected:p.snapshot?.hud?.selected,bank:p.snapshot?.hud?.bank});overlay?.reply(p);},
   onHold:why=>{if(attempted)closeOverlay(why);else{reason=String(why);reflect();}}
  });
  ck(admitted.ok&&window[HOST]?.protocol===WIRE&&window[HOST]?.nativeCanvasRequired===true&&isSpacingRendererHostAdmitted(window),'new exact native host');
  client=admitted.client;
  // Readback is a copy of observed current packets and actual renderer receipt.
  // No synthetic frames, direct command methods, or hidden state exported.
  Object.defineProperty(window,'ValleyCrownR56PrivateReadback',{value:()=>structuredClone({schema:'vc-r56-private-browser-readback/1',state,reason,attempted,booted,host:{wire:window[HOST]?.protocol,actualAdmitted:isSpacingRendererHostAdmitted(window),nativeCanvasRequired:window[HOST]?.nativeCanvasRequired},native:snapshotSummary(latest),nativeFresh:client?.isFresh?.()??false,actualFrameAdmitted:isAdmittedSpacingFrame(client?.snapshot),displayed:snapshotSummary(overlay?.displayedSnapshot),renderEvidence:overlay?.evidence??null,actualNativeCanvas:{connected:nativeCanvas.isConnected,visibility:getComputedStyle(nativeCanvas).visibility,display:getComputedStyle(nativeCanvas).display,pointerEvents:nativeCanvas.style.pointerEvents},events,replies,private:true,public:false,phonePerformanceVerified:false}),writable:false,configurable:false});
  entry.addEventListener('click',e=>openThree(e,m));document.addEventListener('visibilitychange',reflect);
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
