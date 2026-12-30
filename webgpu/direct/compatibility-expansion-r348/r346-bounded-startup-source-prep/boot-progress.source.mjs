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
