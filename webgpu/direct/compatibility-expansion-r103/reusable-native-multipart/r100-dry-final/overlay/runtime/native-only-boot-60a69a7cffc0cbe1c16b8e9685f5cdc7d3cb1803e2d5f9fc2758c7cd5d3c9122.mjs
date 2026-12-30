import {installSpacingThreeHost,HOST,WIRE,BASE,MODEL,GEOMETRY,isSpacingRendererHostAdmitted} from './r83-startup-admission.mjs';
const MANIFEST_SHA='3618e5f4f309d8939d19497a28fc70f2d93ee365f1efcad945dab802569f9d27',MANIFEST_BYTES=3209;
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const root=new URL('../',import.meta.url);
const local=n=>{const u=new URL(n,root);if(u.origin!==location.origin||!u.pathname.startsWith(root.pathname)||u.search||u.hash)throw Error('nonlocal asset');return u;};
const ck=(ok,m)=>{if(!ok)throw Error('R100 native only HOLD: '+m);};
async function bytes(n,p){const u=local(n);const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});ck(r.ok&&r.url===u.href,'actual HTTP '+n);const b=await r.arrayBuffer();ck(b.byteLength===p.bytes&&await sha(b)===p.sha256,'actual bytes '+n);return b;}
let latest=null,client=null,booted=false,state='native-loading',reason='',multipartReceipt=null;
const canvas=document.querySelector('#canvas'),status=document.querySelector('#status'),bar=document.querySelector('#status-progress'),note=document.querySelector('#status-notice');
const summarize=s=>s?.active?{active:s.active,schema:s.schema,session:s.session,sequence:s.sequence,tick:s.tick,paused:s.paused,input_allowed:s.input_allowed,lineage:s.lineage,spacing_authority:s.spacing_authority,r53_render_authority:s.r53_render_authority,presentation_lease:s.presentation_lease,startup_transition:s.startup_transition,view:s.view,actors:s.actors,sites:s.sites,keeps:s.keeps,stocks:s.stocks,stock_art_current:s.stock_art_current,flags:s.flags,hud:s.hud}:null;
Object.defineProperty(window,'ValleyCrownR100NativeOnlyReadback',{value:()=>structuredClone({schema:'vc-r100-native-only-private-visual-readback/1',booted,state,reason,native:summarize(latest),nativeFresh:client?.isFresh?.()??false,private:true,public:false,renderer:'native_webgl2_only',multipartReceipt}),writable:false,configurable:false});
// Small read-only exact native session identity at the event, no full clone.
Object.defineProperty(window,'ValleyCrownR100NativeScope',{value:()=>({fresh:client?.isFresh?.()??false,active:!!latest?.active,session:latest?.session,model:latest?.presentation_lease?.offer?.model_instance,lease:latest?.presentation_lease?.state,transition:latest?.startup_transition?.state}),writable:false,configurable:false});
async function boot(){
 try{
  ck(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'private secure fresh context');
  if(status)status.style.visibility='visible';if(bar)bar.style.display='block';
  const raw=await bytes('native-only-manifest-3618e5f4f309d8939d19497a28fc70f2d93ee365f1efcad945dab802569f9d27.json',{bytes:MANIFEST_BYTES,sha256:MANIFEST_SHA});const m=JSON.parse(new TextDecoder().decode(raw));
  ck(m.schema==='vc-r103-private-native-multipart-stage/1'&&m.transport.require_actual_owned_memfs_same_buffer===true&&m.private&&!m.public&&m.native_only_private===true&&m.wire===WIRE&&m.profile===BASE&&m.model===MODEL&&m.geometry===GEOMETRY,'exact private manifest');
  for(const key of ['runtime/r83-startup-admission.mjs','runtime/r65-frame-attest.mjs','runtime/wait-current-four-native-aim-r90.mjs'])await bytes(key,m.files[key]);
  const cfg=JSON.parse(document.getElementById('r100-native-config').textContent),p=m.pack;
  ck(cfg.executable===m.stem&&cfg.mainPack===p.path&&cfg.fileSizes[p.path]===p.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.ensureCrossOriginIsolationHeaders===false&&cfg.persistentPaths.length===0&&cfg.gdextensionLibs.length===0,'fresh generated native config');
  ck(typeof Engine==='function'&&typeof Engine.load==='function'&&Engine.getMissingFeatures({threads:false}).length===0,'actual native engine requirements');
  const bounded=(promise,label,ms)=>new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('R99 bounded '+label+' expired; no retry')),ms);Promise.resolve(promise).then(v=>{clearTimeout(timer);resolve(v)},e=>{clearTimeout(timer);reject(e)});});
   // Actual engine init only; generated Engine.start is the callMain boundary.
   // Do not keep the cloned WASM verification array alive during PCK assembly.
   await bytes('runtime/r103-multipart-artifact.mjs',m.files['runtime/r103-multipart-artifact.mjs']);
   const {reconstructOriginalArtifact}=await import('./r103-multipart-artifact.mjs');
   const wasmRaw=await bytes(m.multipart_wasm.path,m.multipart_wasm),wasmParts=JSON.parse(new TextDecoder().decode(wasmRaw));
   ck(typeof Engine.vcR103LoadVerifiedWasm==='function','exact generated verified WASM API');
   let wasm=await reconstructOriginalArtifact({kind:'wasm',manifest:wasmParts,expected:m.wasm,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}}});
   let wasmReceipt;try{wasmReceipt=await Engine.vcR103LoadVerifiedWasm(m.stem,wasm);ck(wasmReceipt.sha256===m.wasm.sha256&&wasmReceipt.bytes===m.wasm.bytes&&wasmReceipt.actualVerifiedWasmResponseInstalled===true,'actual original verified WASM transport');}finally{wasm=null;}
   const e=new Engine(cfg);await bounded(e.init(m.stem),'engine init (before main)',120000);ck(typeof e.vcR99InstallVerifiedMainPack==='function','exact generated owned-pack API');
   const rawParts=await bytes(m.multipart.path,m.multipart),parts=JSON.parse(new TextDecoder().decode(rawParts));
   let pack=await reconstructOriginalArtifact({kind:'pck',manifest:parts,expected:p,root,onVerified:q=>{if(bar){bar.max=q.totalBytes;bar.value=q.verifiedBytes;}multipartReceipt={...q,wasmReceipt,actualWholePackVerified:false};}});
   try{
    const adopted=await e.vcR99InstallVerifiedMainPack(p.path,pack);
    ck(adopted.path===p.path&&adopted.bytes===p.bytes&&adopted.sha256===p.sha256&&adopted.actualOwnedMemfsSameArrayBuffer===true,'actual verified original PCK ownership');
    multipartReceipt={...multipartReceipt,...adopted,actualWholePackVerified:true};
   }finally{pack=null;}
   const admitted=installSpacingThreeHost(window,{actualSha256:multipartReceipt.sha256,routeProofSha256:m.native_art_proof_sha256,renderSourceSha256:m.passive_host_source_sha256},{onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}});
   ck(admitted.ok&&isSpacingRendererHostAdmitted(window)&&window[HOST]?.protocol===WIRE,'exact native packet transport only');client=admitted.client;
   // Never call any command, userOptIn, startupPrepare, lease, overlay,
   // startGame or preloadFile; main pack already exists in exact MEMFS.
  await e.start({args:['--main-pack',p.path],mainPack:p.path,persistentPaths:[],onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}});
  if(status)status.remove();booted=true;state='native-ready';if(new URL(location.href).searchParams.get('from-latest')==='1'){try{history.replaceState(null,'',new URL('index.html',root).href);multipartReceipt.latestUrlRestored=true;}catch{multipartReceipt.latestUrlRestored=false;}}
 }catch(error){state='native-boot-hold';reason=String(error);console.error(error);if(note){note.textContent=reason;note.style.display='block';}if(bar)bar.style.display='none';}
}
boot();
