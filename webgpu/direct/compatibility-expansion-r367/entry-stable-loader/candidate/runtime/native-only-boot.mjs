import {mountNativeCanvasBudget} from './r161-canvas-budget.mjs';
import {installSpacingThreeHost,HOST,WIRE,BASE,MODEL,GEOMETRY,isSpacingRendererHostAdmitted} from './r83-startup-admission.mjs';
const MANIFEST_SHA='fcfb72af4358c8beec76943e7ec974c0fca630a0befba17c66f763ad612a3ada',MANIFEST_BYTES=46824;
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const root=new URL('../',import.meta.url);
const local=n=>{const u=new URL(n,root);if(u.origin!==location.origin||!u.pathname.startsWith(root.pathname)||u.search||u.hash)throw Error('nonlocal asset');return u;};
const ck=(ok,m)=>{if(!ok)throw Error('R361 native only HOLD: '+m);};
// Source-only R354 anchor transport candidate. No game rules, engine flags,
// service worker, offline cache store, or remote release deployment.
const CHUNK_SCHEMAS=new Set(['vc-native-pck-anchor-chunks/1','vc-native-pck-entry-stable-chunks/1']);
const CHUNK_CONCURRENCY=2;
const CHUNK_BYTES=32*1024*1024;
const PACK_BYTES_MAX=512*1024*1024;
const CHUNK_TIMEOUT_MS=120000;
const PACK_TIMEOUT_MS=900000;
const hex64=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x);
const int=x=>Number.isSafeInteger(x)&&x>=0;
function validateChunkPlan(c,p){
 ck(c&&CHUNK_SCHEMAS.has(c.schema)&&c.max_chunk_bytes===CHUNK_BYTES&&c.whole_sha256===p.sha256&&c.whole_bytes===p.bytes&&hex64(p.sha256)&&int(p.bytes)&&p.bytes>0&&p.bytes<=PACK_BYTES_MAX,'chunk plan/whole pack');
 ck(c.chunk_path_prefix==='packs/sha256/'&&Array.isArray(c.chunks)&&c.chunks.length>=2&&c.chunks.length<=1024,'bounded chunk count/root');
 let at=0;
 for(let i=0;i<c.chunks.length;i++){
  const r=c.chunks[i],remain=p.bytes-at;
  ck(r&&r.index===i&&r.offset===at&&int(r.bytes)&&r.bytes<=CHUNK_BYTES&&r.bytes<=remain&&r.bytes>0&&hex64(r.sha256)&&r.path===c.chunk_path_prefix+r.sha256+'.bin','exact ordered content-addressed chunk '+i);
  at+=r.bytes;
 }
 ck(at===p.bytes,'complete exact chunk extent');
}
function chunkLocal(path){
 // boot module is release/<manifest hash>/runtime/native-only-boot.mjs;
 // root is release root. Common hash-addressed chunks live two levels up.
 ck(/\/releases\/[0-9a-f]{64}\/$/.test(root.pathname),'exact immutable release root');
 const siteRoot=new URL('../../',root);
 ck(siteRoot.origin===location.origin&&!siteRoot.search&&!siteRoot.hash,'same-origin site root');
 const u=new URL(path,siteRoot);
 ck(u.origin===siteRoot.origin&&u.href===siteRoot.href+path&&!u.search&&!u.hash&&/^packs\/sha256\/[0-9a-f]{64}\.bin$/.test(path),'exact local hash-addressed chunk');
 return u;
}
async function fetchChunkInto(row,target,deadline,packSignal,onDelta){
 const u=chunkLocal(row.path),ac=new AbortController();
 ck(!packSignal.aborted,'pack already aborted');
 const remaining=Math.floor(deadline-performance.now());
 ck(remaining>0,'overall chunk time budget');
 const timer=setTimeout(()=>ac.abort(),Math.min(remaining,CHUNK_TIMEOUT_MS));
 let reader=null,received=0;
 const abortPack=()=>ac.abort();
 packSignal.addEventListener('abort',abortPack,{once:true});
 if(packSignal.aborted)ac.abort();
 try{
  // Hash-addressed chunks can be reused by the ordinary browser HTTP
  // cache. Never trust cached bytes without individual digest verification.
  // No retry, Range request, fallback version or service worker.
  // At most two disjoint streams share the one engine-bound buffer.
  const r=await fetch(u,{cache:'force-cache',credentials:'same-origin',redirect:'error',signal:ac.signal});
  ck(r.status===200&&r.url===u.href&&r.body&&typeof r.body.getReader==='function','actual chunk HTTP/stream '+row.index);
  reader=r.body.getReader();
  for(;;){
   const item=await reader.read();
   if(item.done)break;
   const value=item.value;
   ck(value instanceof Uint8Array&&value.byteLength>0&&received+value.byteLength<=row.bytes,'actual bounded chunk stream '+row.index);
   target.set(value,row.offset+received);
   received+=value.byteLength;
   onDelta(value.byteLength);
  }
  ck(received===row.bytes,'actual exact chunk length '+row.index);
  // subarray is a view, not ArrayBuffer.slice(); WebCrypto may internally
  // allocate implementation memory, an explicit caveat of this prototype.
  ck(await sha(target.subarray(row.offset,row.offset+row.bytes))===row.sha256,'actual exact chunk digest '+row.index);
  ck(!ac.signal.aborted&&!packSignal.aborted&&performance.now()<deadline,'actual chunk deadline after verification');
 }catch(e){
  ac.abort();
  if(reader)try{await reader.cancel();}catch(_){}
  throw e;
 }finally{
  clearTimeout(timer);
  packSignal.removeEventListener('abort',abortPack);
  if(reader)try{reader.releaseLock();}catch(_){}
 }
}
async function assembleChunkedPack(c,p,onProgress){
 validateChunkPlan(c,p);
 // Exactly one explicit whole allocation. Never concatenate or clone chunks.
 const pack=new ArrayBuffer(p.bytes),target=new Uint8Array(pack),deadline=performance.now()+PACK_TIMEOUT_MS;
 const controller=new AbortController();
 let next=0,received=0,firstError=null;
 const onDelta=n=>{received+=n;ck(received<=p.bytes,'bounded aggregate stream bytes');onProgress?.(received,p.bytes);};
 async function worker(){
  try{
   while(!controller.signal.aborted){
    const i=next++;if(i>=c.chunks.length)return;
    await fetchChunkInto(c.chunks[i],target,deadline,controller.signal,onDelta);
   }
  }catch(e){
   if(firstError===null)firstError=e;
   controller.abort();
   throw e;
  }
 }
 const outcomes=await Promise.allSettled(Array.from({length:Math.min(CHUNK_CONCURRENCY,c.chunks.length)},()=>worker()));
 if(firstError!==null)throw firstError;
 ck(!controller.signal.aborted&&outcomes.every(x=>x.status==='fulfilled')&&received===p.bytes,'complete bounded concurrent streams');
 // Verify the bytes actually in the complete engine-bound buffer, not
 // merely a concatenation of per-chunk digests. No second JS full copy.
 ck(performance.now()<deadline&&await sha(pack)===p.sha256,'actual whole assembled PCK digest');
 ck(performance.now()<deadline,'overall chunk time budget after digest');
 return pack;
}

async function bytes(n,p){const u=local(n);const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});ck(r.ok&&r.url===u.href,'actual HTTP '+n);const b=await r.arrayBuffer();ck(b.byteLength===p.bytes&&await sha(b)===p.sha256,'actual bytes '+n);return b;}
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
 return {schema:'vc-r361-native-only-private-visual-readback/1',booted,state,reason,native,nativeFresh,private:true,public:false,renderer:'native_webgl2_only',actualPackAdoption:packAdoption?structuredClone(packAdoption):null,freshness:{schema:'vc-r110-current-host-readback-age/1',thresholdMs:1500,hostSnapshotAvailable:!!frame,actualHostReceivedAtMs:Number.isFinite(received)?received:null,actualReadStartedMs:began,actualReadCompletedMs:ended,actualAgeBeforeCloneMs:ageAtStart,actualAgeAfterCloneMs:ageAtEnd,actualCloneDurationMs:ended-began,sameHostSnapshot,actualHostFrameSession:frame?.session??null,actualHostFrameSequence:frame?.sequence??null,actualHostFrameTick:frame?.tick??null,callbackCopySameSnapshot:latest===frame,lastHostHoldReason:reason}};
}
Object.defineProperty(window,'ValleyCrownR361NativeOnlyReadback',{value:liveNativeReadback,writable:false,configurable:false});
// Small read-only exact native session identity at the event, no full clone.
Object.defineProperty(window,'ValleyCrownR361NativeScope',{value:()=>{const frame=client?.snapshot??null;const received=client?.receivedAt;const age=frame&&Number.isFinite(received)?performance.now()-received:null;return {fresh:!!frame&&(client?.isFresh?.()??false)&&age!==null&&age>=0&&age<=1500,active:!!frame?.active,session:frame?.session,model:frame?.presentation_lease?.offer?.model_instance,lease:frame?.presentation_lease?.state,transition:frame?.startup_transition?.state,actualAgeMs:age,actualHostReceivedAtMs:Number.isFinite(received)?received:null};},writable:false,configurable:false});
async function boot(){
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'private secure fresh context');
  if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
  const raw=await bytes('native-only-manifest.json',{bytes:MANIFEST_BYTES,sha256:MANIFEST_SHA});const m=JSON.parse(new TextDecoder().decode(raw));
  ck(m.schema==='vc-r361-private-native-only-stage/1'&&m.private&&!m.public&&m.native_only_private===true&&m.transport_variant==='r179-exclusive-verified-mainpack-adoption'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'&&JSON.stringify(m.private_user_args)===JSON.stringify(['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer', '--r263-original-fort-masonry-private','--r272-private-six-balanced-web'])&&m.wire===WIRE&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY,'exact private manifest');
  for(const key of ['runtime/r83-startup-admission.mjs','runtime/r65-frame-attest.mjs','runtime/wait-current-four-native-aim-r90.mjs','runtime/r161-canvas-budget.mjs'])await bytes(key,m.files[key]);
  const cfg=JSON.parse(document.getElementById('r361-native-config').textContent),p=m.pack;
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
  // Exactly one hash check of the exact same full ArrayBuffer. No streaming
  // integrity relaxation, cache trick, second pack fetch or start retry.
  let pack=await assembleChunkedPack(m.pack_chunks,p,(cur,total)=>{if(bar){bar.max=total;bar.value=cur;}if(note){note.textContent='R361 · '+Math.floor(cur/total*100)+'%';note.style.display='block';}});
  const adopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256});
  ck(adopted?.schema==='vc-r179-exclusive-verified-mainpack/1'&&adopted.actualSameBackingBuffer===true&&adopted.actualBytes===p.bytes&&adopted.actualPath===p.path,'actual exclusive MEMFS pack adoption');
  pack=null; // no external owner; only actual engine MEMFS owns backing data
  packAdoption=Object.freeze({...adopted,actualExternalRefDropped:true,actualPackPreloadQueueUsed:false,actualWasmVerifiedBeforePack:true,actualHeapOrRSSMeasured:false});
  await e.start({args:['--main-pack',p.path,'--',...m.private_user_args],mainPack:p.path,persistentPaths:[],onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}});
  if(status)status.remove();booted=true;state='native-ready';
 }catch(error){budget?.dispose();state='native-boot-hold';reason=String(error);console.error(error);if(note){note.textContent=reason;note.style.display='block';}if(bar)bar.style.display='none';}
}
boot();
