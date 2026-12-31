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
