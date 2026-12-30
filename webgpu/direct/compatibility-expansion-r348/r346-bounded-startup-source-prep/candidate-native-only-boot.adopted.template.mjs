import {mountNativeCanvasBudget} from './r161-canvas-budget.mjs';
import {installSpacingThreeHost,HOST,WIRE,BASE,MODEL,GEOMETRY,isSpacingRendererHostAdmitted} from './r83-startup-admission.mjs';
const MANIFEST_SHA='',MANIFEST_BYTES=0;
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const root=new URL('../',import.meta.url);
const local=n=>{const u=new URL(n,root);if(u.origin!==location.origin||!u.pathname.startsWith(root.pathname)||u.search||u.hash)throw Error('nonlocal asset');return u;};
const ck=(ok,m)=>{if(!ok)throw Error('R346 native only HOLD: '+m);};
async function bytes(n,p){const u=local(n);const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});ck(r.ok&&r.url===u.href,'actual HTTP '+n);const b=await r.arrayBuffer();ck(b.byteLength===p.bytes&&await sha(b)===p.sha256,'actual bytes '+n);return b;}
let budget=null,latest=null,client=null,booted=false,state='native-loading',reason='',packAdoption=null;
const canvas=document.querySelector('#canvas'),status=document.querySelector('#status'),bar=document.querySelector('#status-progress'),note=document.querySelector('#status-notice');
// Actual startup observations only. No cache change, retry, native commands or release authority.
const bootEpoch=performance.now(),startupRows=[];let startupLabel=null,lastPaint=-Infinity;
const packMax=512*1024*1024,packDeadlineMs=660000;
function timing(name,extra={}){const t=performance.now();startupRows.push(Object.freeze({name,atMs:t,elapsedMs:t-bootEpoch,...extra}));ck(startupRows.length<=64,'bounded startup trace');}
function phase(name,label){
 timing(name);
 if(status&&!startupLabel){startupLabel=document.createElement('div');startupLabel.id='r348-native-startup-stage';startupLabel.setAttribute('role','status');startupLabel.setAttribute('aria-live','polite');Object.assign(startupLabel.style,{position:'absolute',bottom:'18%',left:'8%',right:'8%',textAlign:'center',zIndex:'2',color:'#eed9ab',fontFamily:'system-ui,sans-serif',fontWeight:'600',fontSize:'clamp(12px,2.5vw,18px)',textShadow:'0 2px 6px #111',lineHeight:'1.4'});status.appendChild(startupLabel);}
 if(startupLabel)startupLabel.textContent=label;
 if(bar)bar.removeAttribute('value'); // indeterminate unless actual verified byte counter exists
}
function byteProgress(cur,total,force=false){
 const now=performance.now();if(!force&&now-lastPaint<125)return;lastPaint=now;
 if(bar){bar.max=total;bar.value=cur;}
 if(startupLabel)startupLabel.textContent='下載遊戲資料 · '+(cur/1048576).toFixed(1)+' / '+(total/1048576).toFixed(1)+' MiB';
}
function startupReadback(){return {schema:'vc-r348-native-startup-telemetry/1',actual_module_started_ms:bootEpoch,actual_browser_readback_ms:performance.now(),events:startupRows.map(x=>({...x})),actual_heap_or_rss_measured:false,actual_no_engine_progress_estimate:true,actual_pack_expected_bytes_reported_only_after_manifest:true};}
Object.defineProperty(window,'ValleyCrownR348NativeStartup',{value:startupReadback,writable:false,configurable:false});
async function exactPackWithProgress(n,p){
 ck(Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=packMax&&/^[a-f0-9]{64}$/.test(p.sha256),'bounded whole PCK before allocation');
 const u=local(n),ac=new AbortController(),started=performance.now(),deadline=started+packDeadlineMs,timer=setTimeout(()=>ac.abort(),packDeadlineMs);
 let reader=null,received=0;
 phase('pack_fetch_begin','正在連接遊戲資料');
 try{
  const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error',signal:ac.signal});
  ck(r.ok&&r.url===u.href&&r.body&&typeof r.body.getReader==='function','exact actual PCK HTTP stream');timing('pack_http_headers',{status:r.status,expectedBytes:p.bytes});
  // Explicit one full allocation, stream views only. No Response.arrayBuffer
  // accumulation or second full JS buffer. WebCrypto/engine allocations unmeasured.
  const pack=new ArrayBuffer(p.bytes),view=new Uint8Array(pack);reader=r.body.getReader();
  byteProgress(0,p.bytes,true);
  for(;;){const item=await reader.read();if(item.done)break;const value=item.value;ck(value instanceof Uint8Array&&value.byteLength>0&&received+value.byteLength<=p.bytes,'bounded actual PCK byte stream');view.set(value,received);received+=value.byteLength;byteProgress(received,p.bytes);}
  ck(received===p.bytes&&!ac.signal.aborted&&performance.now()<deadline,'exact whole stream extent and deadline');byteProgress(received,p.bytes,true);timing('pack_stream_complete',{receivedBytes:received,expectedBytes:p.bytes});
  phase('pack_hash_begin','下載完成 · 核對檔案完整性');const digest=await sha(pack);
  ck(digest===p.sha256&&!ac.signal.aborted&&performance.now()<deadline,'exact whole same-buffer digest and deadline');timing('pack_hash_verified',{receivedBytes:received,actualSha256:digest});return pack;
 }catch(error){ac.abort();if(reader)try{await reader.cancel();}catch(_){}throw error;}
 finally{clearTimeout(timer);if(reader)try{reader.releaseLock();}catch(_){} }
}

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
 return {schema:'vc-r346-native-only-private-visual-readback/1',booted,state,reason,native,nativeFresh,private:true,public:false,renderer:'native_webgl2_only',actualPackAdoption:packAdoption?structuredClone(packAdoption):null,freshness:{schema:'vc-r110-current-host-readback-age/1',thresholdMs:1500,hostSnapshotAvailable:!!frame,actualHostReceivedAtMs:Number.isFinite(received)?received:null,actualReadStartedMs:began,actualReadCompletedMs:ended,actualAgeBeforeCloneMs:ageAtStart,actualAgeAfterCloneMs:ageAtEnd,actualCloneDurationMs:ended-began,sameHostSnapshot,actualHostFrameSession:frame?.session??null,actualHostFrameSequence:frame?.sequence??null,actualHostFrameTick:frame?.tick??null,callbackCopySameSnapshot:latest===frame,lastHostHoldReason:reason}};
}
Object.defineProperty(window,'ValleyCrownR346NativeOnlyReadback',{value:liveNativeReadback,writable:false,configurable:false});
// Small read-only exact native session identity at the event, no full clone.
Object.defineProperty(window,'ValleyCrownR346NativeScope',{value:()=>{const frame=client?.snapshot??null;const received=client?.receivedAt;const age=frame&&Number.isFinite(received)?performance.now()-received:null;return {fresh:!!frame&&(client?.isFresh?.()??false)&&age!==null&&age>=0&&age<=1500,active:!!frame?.active,session:frame?.session,model:frame?.presentation_lease?.offer?.model_instance,lease:frame?.presentation_lease?.state,transition:frame?.startup_transition?.state,actualAgeMs:age,actualHostReceivedAtMs:Number.isFinite(received)?received:null};},writable:false,configurable:false});
async function boot(){
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'private secure fresh context');
  if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
  phase('manifest_begin','正在核對遊戲版本');
  const raw=await bytes('native-only-manifest.json',{bytes:MANIFEST_BYTES,sha256:MANIFEST_SHA});const m=JSON.parse(new TextDecoder().decode(raw));
  ck(m.schema==='vc-r346-private-native-only-stage/1'&&m.private&&!m.public&&m.native_only_private===true&&m.transport_variant==='r179-exclusive-verified-mainpack-adoption'&&m.engine_glue?.path===m.stem+'.js'&&m.engine_glue?.sha256==='d80a790382fc2318058decd3c04413a2b310f430c28fdff3a5d5ffdd70159de3'&&JSON.stringify(m.private_user_args)===JSON.stringify(['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer', '--r263-original-fort-masonry-private','--r272-private-six-balanced-web'])&&m.wire===WIRE&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY,'exact private manifest');
  phase('runtime_metadata_begin','正在核對遊戲控制模組');
  for(const key of ['runtime/r83-startup-admission.mjs','runtime/r65-frame-attest.mjs','runtime/wait-current-four-native-aim-r90.mjs','runtime/r161-canvas-budget.mjs'])await bytes(key,m.files[key]);
  const cfg=JSON.parse(document.getElementById('r346-native-config').textContent),p=m.pack;
  ck(cfg.executable===m.stem&&cfg.mainPack===p.path&&cfg.fileSizes[p.path]===p.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.ensureCrossOriginIsolationHeaders===false&&cfg.persistentPaths.length===0&&cfg.gdextensionLibs.length===0,'fresh generated native config');
  ck(typeof Engine==='function'&&typeof Engine.load==='function'&&Engine.getMissingFeatures({threads:false}).length===0,'actual native engine requirements');
  // Verify WASM before retaining the 251MB pack. This scoped helper ends
  // before init/pack transfer; the official loader controls its own lifetime.
  async function verifyWasm(){const response=await Engine.load(m.stem,m.wasm.bytes);const w=await response.clone().arrayBuffer();ck(w.byteLength===m.wasm.bytes&&await sha(w)===m.wasm.sha256,'actual retained WASM bytes');}
  phase('wasm_fetch_verify_begin','正在讀取及核對遊戲引擎');
  await verifyWasm();timing('wasm_hash_verified',{expectedBytes:m.wasm.bytes});
  const admitted=installSpacingThreeHost(window,{actualSha256:p.sha256,routeProofSha256:m.native_art_proof_sha256,renderSourceSha256:m.passive_host_source_sha256},{nativeReadbackOnly:true,onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}});
  ck(admitted.ok&&isSpacingRendererHostAdmitted(window)&&window[HOST]?.protocol===WIRE,'exact native packet transport only');client=admitted.client;
  // Never call any command, userOptIn, startupPrepare, lease, or overlay API.
  phase('engine_init_begin','正在初始化 3D 引擎');
  budget=mountNativeCanvasBudget(canvas);const e=new Engine({...cfg,canvasResizePolicy:0});await e.init(m.stem);timing('engine_init_complete');
  ck(p.path===m.stem+'-'+p.sha256+'.pck'&&/^[a-f0-9]{64}$/.test(p.sha256)&&typeof e.copyToFS==='function','exact verified pack admission');
  // Exactly one hash check of the exact same full ArrayBuffer. No streaming
  // integrity relaxation, cache trick, second pack fetch or start retry.
  let pack=await exactPackWithProgress(p.path,p);
  phase('pack_adopt_begin','正在安裝已核對遊戲資料');
  const adopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256});
  ck(adopted?.schema==='vc-r179-exclusive-verified-mainpack/1'&&adopted.actualSameBackingBuffer===true&&adopted.actualBytes===p.bytes&&adopted.actualPath===p.path,'actual exclusive MEMFS pack adoption');
  pack=null; // no external owner; only actual engine MEMFS owns backing data
  timing('pack_adopt_complete',{actualBytes:adopted.actualBytes,actualSameBackingBuffer:adopted.actualSameBackingBuffer});
  packAdoption=Object.freeze({...adopted,actualExternalRefDropped:true,actualPackPreloadQueueUsed:false,actualWasmVerifiedBeforePack:true,actualHeapOrRSSMeasured:false});
  phase('native_start_begin','正在啟動遊戲主畫面');
  await e.start({args:['--main-pack',p.path,'--',...m.private_user_args],mainPack:p.path,persistentPaths:[],onProgress:(cur,total)=>{ /* Native engine progress is not a trustworthy full boot percentage; remain indeterminate. */ }});
  timing('native_start_complete');if(status)status.remove();booted=true;state='native-ready';
 }catch(error){timing('startup_hold');if(startupLabel)startupLabel.remove();budget?.dispose();state='native-boot-hold';reason=String(error);console.error(error);if(note){note.textContent=reason;note.style.display='block';}if(bar)bar.style.display='none';}
}
boot();
