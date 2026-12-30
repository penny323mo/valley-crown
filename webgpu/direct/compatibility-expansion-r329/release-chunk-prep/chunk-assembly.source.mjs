// Source-only R329 transport candidate. No game rules, engine flags,
// service worker, offline cache store, or remote release deployment.
const CHUNK_SCHEMA='vc-native-pck-chunks/1';
const CHUNK_BYTES=64*1024*1024;
const PACK_BYTES_MAX=512*1024*1024;
const CHUNK_TIMEOUT_MS=120000;
const PACK_TIMEOUT_MS=900000;
const hex64=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x);
const int=x=>Number.isSafeInteger(x)&&x>=0;
function validateChunkPlan(c,p){
 ck(c&&c.schema===CHUNK_SCHEMA&&c.chunk_bytes===CHUNK_BYTES&&c.whole_sha256===p.sha256&&c.whole_bytes===p.bytes&&hex64(p.sha256)&&int(p.bytes)&&p.bytes>0&&p.bytes<=PACK_BYTES_MAX,'chunk plan/whole pack');
 ck(c.chunk_path_prefix==='packs/sha256/'&&Array.isArray(c.chunks)&&c.chunks.length===Math.ceil(p.bytes/CHUNK_BYTES)&&c.chunks.length<=Math.ceil(PACK_BYTES_MAX/CHUNK_BYTES),'bounded chunk count/root');
 let at=0;
 for(let i=0;i<c.chunks.length;i++){
  const r=c.chunks[i],remain=p.bytes-at;
  ck(r&&r.index===i&&r.offset===at&&int(r.bytes)&&r.bytes===Math.min(CHUNK_BYTES,remain)&&r.bytes>0&&hex64(r.sha256)&&r.path===c.chunk_path_prefix+r.sha256+'.bin','exact ordered content-addressed chunk '+i);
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
async function fetchChunkInto(row,target,deadline,onProgress){
 const u=chunkLocal(row.path),ac=new AbortController();
 const remaining=Math.floor(deadline-performance.now());
 ck(remaining>0,'overall chunk time budget');
 const timer=setTimeout(()=>ac.abort(),Math.min(remaining,CHUNK_TIMEOUT_MS));
 let reader=null,received=0;
 try{
  // Hash-addressed chunks can be reused by the ordinary browser HTTP
  // cache. Never trust cached bytes without individual digest verification.
  // No retry, Range request, parallel fetch, or service worker.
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
   onProgress?.(row.offset+received,target.byteLength);
  }
  ck(received===row.bytes,'actual exact chunk length '+row.index);
  // subarray is a view, not ArrayBuffer.slice(); WebCrypto may internally
  // allocate implementation memory, an explicit caveat of this prototype.
  ck(await sha(target.subarray(row.offset,row.offset+row.bytes))===row.sha256,'actual exact chunk digest '+row.index);
  ck(!ac.signal.aborted&&performance.now()<deadline,'actual chunk deadline after verification');
 }catch(e){
  ac.abort();
  if(reader)try{await reader.cancel();}catch(_){}
  throw e;
 }finally{
  clearTimeout(timer);
  if(reader)try{reader.releaseLock();}catch(_){}
 }
}
async function assembleChunkedPack(c,p,onProgress){
 validateChunkPlan(c,p);
 // Exactly one explicit whole allocation. Never concatenate or clone chunks.
 const pack=new ArrayBuffer(p.bytes),target=new Uint8Array(pack),deadline=performance.now()+PACK_TIMEOUT_MS;
 for(const row of c.chunks)await fetchChunkInto(row,target,deadline,onProgress);
 // Verify the bytes actually in the complete engine-bound buffer, not
 // merely a concatenation of per-chunk digests. No second JS full copy.
 ck(performance.now()<deadline&&await sha(pack)===p.sha256,'actual whole assembled PCK digest');
 ck(performance.now()<deadline,'overall chunk time budget after digest');
 return pack;
}
