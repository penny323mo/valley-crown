import {mountNativeCanvasBudget} from './r161-canvas-budget.mjs';
import {installSpacingThreeHost,HOST,WIRE,BASE,MODEL,GEOMETRY,isSpacingRendererHostAdmitted} from './r83-startup-admission.mjs';
const MANIFEST_SHA='3b001b1ba338727d6bec2c88497ba22cc91edd6d09837d8686549ee87460aab1',MANIFEST_BYTES=7332;
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const root=new URL('../',import.meta.url);
const local=n=>{const u=new URL(n,root);if(u.origin!==location.origin||!u.pathname.startsWith(root.pathname)||u.search||u.hash)throw Error('nonlocal asset');return u;};
const ck=(ok,m)=>{if(!ok)throw Error('R330 native only HOLD: '+m);};
async function bytes(n,p){const u=local(n);const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});ck(r.ok&&r.url===u.href,'actual HTTP '+n);const b=await r.arrayBuffer();ck(b.byteLength===p.bytes&&await sha(b)===p.sha256,'actual bytes '+n);return b;}
// Only a content-addressed pack may use the ordinary HTTP cache. Manifest and
// command/readback/runtime modules stay no-store so latest release is never
// selected by stale metadata. Every delivered pack is still SHA-256 verified.
async function immutablePackBytes(p){
 ck(p&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256)&&typeof p.path==='string'&&p.path.endsWith('-'+p.sha256+'.pck'),'content-addressed pack');
 const u=local(p.path);
 const attempt=async cache=>{
  const r=await fetch(u,{cache,credentials:'same-origin',redirect:'error'});
  ck(r.ok&&r.url===u.href,'actual HTTP '+p.path);
  const b=await r.arrayBuffer();
  return b.byteLength===p.bytes&&await sha(b)===p.sha256?b:null;
 };
 let b=await attempt('force-cache');
 // One retry only for byte-integrity failure; HTTP/network failure still HOLD.
 if(b===null)b=await attempt('reload');
 ck(b!==null,'actual bytes '+p.path);
 return b;
}
let budget=null,latest=null,client=null,booted=false,state='native-loading',reason='',packAdoption=null;
const canvas=document.querySelector('#canvas'),status=document.querySelector('#status'),bar=document.querySelector('#status-progress'),note=document.querySelector('#status-notice');
const summarize=s=>s?.active?{active:s.active,schema:s.schema,session:s.session,sequence:s.sequence,tick:s.tick,paused:s.paused,input_allowed:s.input_allowed,lineage:s.lineage,spacing_authority:s.spacing_authority,r53_render_authority:s.r53_render_authority,presentation_lease:s.presentation_lease,startup_transition:s.startup_transition,view:s.view,actors:s.actors,sites:s.sites,keeps:s.keeps,stocks:s.stocks,stock_art_current:s.stock_art_current,flags:s.flags,hud:s.hud}:null;
// Current exact host state, not the asynchronous callback copy. No fallback to
// stale `latest` on a host HOLD. Capture age before and after the real clone.
function liveNativeReadback(includeCurrentTerrain=false){
 const began=performance.now(),frame=client?.snapshot??null,received=client?.receivedAt;
 const ageAtStart=frame&&Number.isFinite(received)?began-received:null;
 const freshAtStart=!!frame&&(client?.isFresh?.()??false)&&ageAtStart!==null&&ageAtStart>=0&&ageAtStart<=1500;
 const summary=summarize(frame);
 // Optional actual already-validated current visibility only, not hidden terrain.
 if(summary&&includeCurrentTerrain===true)summary.terrain={current_b64:frame.terrain.current_b64};
 const native=structuredClone(summary);
 const ended=performance.now(),ageAtEnd=frame&&Number.isFinite(received)?ended-received:null;
 const sameHostSnapshot=!!frame&&client?.snapshot===frame&&client?.receivedAt===received;
 const nativeFresh=freshAtStart&&sameHostSnapshot&&(client?.isFresh?.()??false)&&ageAtEnd!==null&&ageAtEnd>=0&&ageAtEnd<=1500;
 return {schema:'vc-r330-native-only-private-visual-readback/1',booted,state,reason,native,nativeFresh,private:true,public:false,renderer:'native_webgl2_only',actualPackAdoption:packAdoption?structuredClone(packAdoption):null,freshness:{schema:'vc-r110-current-host-readback-age/1',thresholdMs:1500,hostSnapshotAvailable:!!frame,actualHostReceivedAtMs:Number.isFinite(received)?received:null,actualReadStartedMs:began,actualReadCompletedMs:ended,actualAgeBeforeCloneMs:ageAtStart,actualAgeAfterCloneMs:ageAtEnd,actualCloneDurationMs:ended-began,sameHostSnapshot,actualHostFrameSession:frame?.session??null,actualHostFrameSequence:frame?.sequence??null,actualHostFrameTick:frame?.tick??null,callbackCopySameSnapshot:latest===frame,lastHostHoldReason:reason}};
}
Object.defineProperty(window,'ValleyCrownR330NativeOnlyReadback',{value:liveNativeReadback,writable:false,configurable:false});
// Small read-only exact native session identity at the event, no full clone.
Object.defineProperty(window,'ValleyCrownR330NativeScope',{value:()=>{const frame=client?.snapshot??null;const received=client?.receivedAt;const age=frame&&Number.isFinite(received)?performance.now()-received:null;return {fresh:!!frame&&(client?.isFresh?.()??false)&&age!==null&&age>=0&&age<=1500,active:!!frame?.active,session:frame?.session,model:frame?.presentation_lease?.offer?.model_instance,lease:frame?.presentation_lease?.state,transition:frame?.startup_transition?.state,actualAgeMs:age,actualHostReceivedAtMs:Number.isFinite(received)?received:null};},writable:false,configurable:false});
async function boot(){
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'private secure fresh context');
  if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
  const raw=await bytes('native-only-manifest.json',{bytes:MANIFEST_BYTES,sha256:MANIFEST_SHA});const m=JSON.parse(new TextDecoder().decode(raw));
  ck(m.schema==='vc-r330-private-native-only-stage/1'&&m.private&&!m.public&&m.native_only_private===true&&m.transport_variant==='r179-exclusive-verified-mainpack-adoption'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'&&JSON.stringify(m.private_user_args)===JSON.stringify(['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer', '--r263-original-fort-masonry-private','--r272-private-six-balanced-web'])&&m.wire===WIRE&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY,'exact private manifest');
  for(const key of ['runtime/r83-startup-admission.mjs','runtime/r65-frame-attest.mjs','runtime/wait-current-four-native-aim-r90.mjs','runtime/r161-canvas-budget.mjs'])await bytes(key,m.files[key]);
  const cfg=JSON.parse(document.getElementById('r330-native-config').textContent),p=m.pack;
  ck(cfg.executable===m.stem&&cfg.mainPack===p.path&&cfg.fileSizes[p.path]===p.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.ensureCrossOriginIsolationHeaders===false&&cfg.persistentPaths.length===0&&cfg.gdextensionLibs.length===0,'fresh generated native config');
  ck(typeof Engine==='function'&&typeof Engine.load==='function'&&Engine.getMissingFeatures({threads:false}).length===0,'actual native engine requirements');
  // Verify WASM before retaining the 251MB pack. This scoped helper ends
  // before init/pack transfer; the official loader controls its own lifetime.
  async function verifyWasm(){const response=await Engine.load(m.stem,m.wasm.bytes);const w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');}
  await verifyWasm();
  const admitted=installSpacingThreeHost(window,{actualSha256:p.sha256,routeProofSha256:m.native_art_proof_sha256,renderSourceSha256:m.passive_host_source_sha256},{nativeReadbackOnly:true,onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}});
  ck(admitted.ok&&isSpacingRendererHostAdmitted(window)&&window[HOST]?.protocol===WIRE,'exact native packet transport only');client=admitted.client;
  // Never call any command, userOptIn, startupPrepare, lease, or overlay API.
  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);
  ck(p.path===m.stem+'-'+p.sha256+'.pck'&&/^[a-f0-9]{64}$/.test(p.sha256)&&typeof e.copyToFS==='function','exact verified pack admission');
  // Preserve exact full ArrayBuffer SHA verification and exclusive MEMFS adoption.
  // The fixed hash URL may reuse HTTP cache; one integrity-failure reload only.
  let pack=await immutablePackBytes(p);
  const adopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256});
  ck(adopted?.schema==='vc-r179-exclusive-verified-mainpack/1'&&adopted.actualSameBackingBuffer===true&&adopted.actualBytes===p.bytes&&adopted.actualPath===p.path,'actual exclusive MEMFS pack adoption');
  pack=null; // no external owner; only actual engine MEMFS owns backing data
  packAdoption=Object.freeze({...adopted,actualExternalRefDropped:true,actualPackPreloadQueueUsed:false,actualWasmVerifiedBeforePack:true,actualHeapOrRSSMeasured:false});
  await e.start({args:['--main-pack',p.path,'--',...m.private_user_args],mainPack:p.path,persistentPaths:[],onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}});
  if(status)status.remove();booted=true;state='native-ready';
 }catch(error){budget?.dispose();state='native-boot-hold';reason=String(error);console.error(error);if(note){note.textContent=reason;note.style.display='block';}if(bar)bar.style.display='none';}
}
boot();
