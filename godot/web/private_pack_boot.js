/* Loopback-only diagnostic. Exact R179 pack adoption branch. Native rules
 * unchanged; the private startup memory probe is deliberately opt-in. */
(async()=> {
'use strict';
const PINS=__EXACT_PRIVATE_PINS__;
const CONFIG=__EXACT_OFFICIAL_CONFIG__;
const PRIVATE_USER_ARGS=__EXACT_PRIVATE_USER_ARGS__;
const ck=(v,m)=>{if(!v)throw Error('Private R179 HOLD: '+m);};
const canvas=document.getElementById('canvas');
const custom=!!document.getElementById('loading');
const status=document.getElementById(custom?'loading':'status'),bar=document.getElementById(custom?'progress':'status-progress'),notice=document.getElementById(custom?'failure':'status-notice');
const title=document.getElementById('phase'),count=document.getElementById('count'),detail=document.getElementById('detail'),retry=document.getElementById('retry');
const fmt=n=>(n/1048576).toFixed(1)+' MiB';
let proof={schema:'vc-r179-private-official-shell-adoption-diagnostic/1',state:'boot',private:true,public:false,actualPackAdoption:null};
Object.defineProperty(window,'ValleyCrownPrivatePackTransport',{value:()=>structuredClone(proof),writable:false,configurable:false});
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const base=new URL('.',location.href);
function local(name){ck(/^[A-Za-z0-9._-]+$/.test(name),'unsafe file name');const u=new URL(name,base);ck(u.origin===location.origin&&u.pathname.startsWith(base.pathname)&&!u.search&&!u.hash,'nonlocal asset');return u;}
const zh={wasm_verify:'下載與核對遊戲引擎',wasm_verified_init:'啟動遊戲引擎',pack_fetch:'下載遊戲資源',pack_verified:'核對遊戲資源',pack_adopted:'準備戰場',native_ready:'遊戲已載入',hold:'未能啟動遊戲'};
function phase(state){proof.state=state;proof.browserMs=performance.now();if(title)title.textContent=zh[state]||state;console.info('VC_PRIVATE_PACK_TRANSPORT',state,proof.browserMs);}
function progress(cur,total){if(!bar)return;if(Number.isFinite(cur)&&Number.isFinite(total)&&total>0&&cur>=0){bar.max=total;bar.value=Math.min(cur,total);if(count)count.textContent=fmt(Math.min(cur,total))+' / '+fmt(total);}else{bar.removeAttribute('value');if(count)count.textContent='';}}
function displayHold(err){proof.reason=String(err);phase('hold');console.error(err);if(status)status.style.visibility='visible';if(bar){bar.hidden=true;bar.style.display='none';}if(count)count.textContent='';if(notice){notice.textContent=proof.reason;notice.hidden=false;notice.style.display='block';}if(retry)retry.hidden=false;if(detail)detail.textContent='請檢查網絡及瀏覽器 WebGL 2 支援，再手動重試。';}
try {
 ck(location.protocol==='http:'&&['127.0.0.1','localhost','[::1]'].includes(location.hostname)&&isSecureContext&&globalThis.crypto?.subtle,'loopback secure origin only');
 ck(canvas&&status&&bar&&notice&&(!custom||title&&count&&detail&&retry),'matched native loading UI');
 if(retry)retry.addEventListener('click',()=>location.reload(),{once:true});
 ck(CONFIG.args.length===0&&CONFIG.gdextensionLibs.length===0&&!CONFIG.serviceWorker&&CONFIG.experimentalVK===false,'exact default config');
 ck(Array.isArray(PRIVATE_USER_ARGS)&&(JSON.stringify(PRIVATE_USER_ARGS)===JSON.stringify(['--vc-four-startup-memory-probe'])||JSON.stringify(PRIVATE_USER_ARGS)===JSON.stringify(['--vc-four-startup-memory-probe','--r272-private-six-balanced-web'])||JSON.stringify(PRIVATE_USER_ARGS)===JSON.stringify(['--vc-four-startup-memory-probe','--r402-private-six-r102-web'])),'exact private diagnostic args');
 ck(CONFIG.executable===PINS.stem&&CONFIG.fileSizes[PINS.pack.path]===PINS.pack.bytes&&CONFIG.fileSizes[PINS.wasm.path]===PINS.wasm.bytes,'exact official byte count');
 ck(typeof Engine==='function'&&Engine.getMissingFeatures({threads:false}).length===0,'actual native web requirements');
 status.style.visibility='visible';bar.hidden=false;bar.style.display='block';bar.removeAttribute('value');notice.hidden=true;notice.style.display='none';if(retry)retry.hidden=true;
 if(detail)detail.textContent='首次載入資源約 '+fmt(PINS.wasm.bytes+PINS.pack.bytes)+'，建議使用 Wi-Fi。';
 phase('wasm_verify');
 // Official Preloader wraps network response, so retained .url is empty by
 // design. Same-origin local path, connect-src self and exact bytes are the
 // guard, rather than an impossible retained response URL assertion.
 async function verifyWasm(){local(PINS.wasm.path);const r=await Engine.load(PINS.stem,PINS.wasm.bytes);ck(r.ok,'retained tracked WASM');const w=await r.clone().arrayBuffer();ck(w.byteLength===PINS.wasm.bytes&&await sha(w)===PINS.wasm.sha256,'exact retained WASM bytes');}
 await verifyWasm();
 phase('wasm_verified_init');progress(PINS.wasm.bytes,PINS.wasm.bytes+PINS.pack.bytes);
 const e=new Engine({...CONFIG,canvas});await e.init(PINS.stem);
 phase('pack_fetch');
 const u=local(PINS.pack.path);
 // Fetch own export exactly once. ArrayBuffer is the actual hashed backing
 // buffer given to MEMFS. No progress-stream duplicate accumulation.
 const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 ck(r.ok&&r.url===u.href,'single local PCK response');
 let pack=await r.arrayBuffer();
 progress(PINS.wasm.bytes+pack.byteLength,PINS.wasm.bytes+PINS.pack.bytes);
 ck(pack.byteLength===PINS.pack.bytes&&await sha(pack)===PINS.pack.sha256,'exact retained PCK bytes');
 phase('pack_verified');
 const alias='frontier-r179-native-playable-private-'+PINS.pack.sha256+'.pck';
 const adopted=e.copyToFS(alias,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:PINS.pack.bytes,sha256:PINS.pack.sha256});
 ck(adopted?.schema==='vc-r179-exclusive-verified-mainpack/1'&&adopted.actualSameBackingBuffer===true&&adopted.actualBytes===PINS.pack.bytes&&adopted.actualPath===alias,'exclusive MEMFS pack adoption');
 pack=null;
 proof.actualPackAdoption={...adopted,actualExternalRefDropped:true,actualPackPreloadQueueUsed:false,actualWasmVerifiedBeforePack:true,actualHeapOrRSSMeasured:false,originalHttpPath:PINS.pack.path};
 phase('pack_adopted');
 // Manual start, not startGame; exact private diagnostic user args after
 // separator, no public/default args or native gameplay authority changed.
 await e.start({args:['--main-pack',alias,'--',...PRIVATE_USER_ARGS],mainPack:alias});
 phase('native_ready');status.remove();canvas.focus({preventScroll:true});
} catch(err){displayHold(err);}
})();
