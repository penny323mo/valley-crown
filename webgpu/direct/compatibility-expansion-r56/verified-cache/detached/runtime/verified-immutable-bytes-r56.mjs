/** Source-only R56 exact-byte CacheStorage admission. No SW, no fetch patch,
 * no HTML/JS/JSON cache, no user save/IDB/localStorage access. */
const SHA=/^[0-9a-f]{64}$/;
const BINARY=/\.(?:pck|wasm|jpg|jpeg|png|webp|avif|ktx2|glb)$/i;
const MB=1024*1024;
export const LIMITS=Object.freeze({persistentBytes:176*MB,persistentEntries:96,memoryBytes:16*MB,maxAssetBytes:72*MB,networkMs:90000,lockMs:110000,manifestBytes:128*1024});
const need=(q,msg)=>{if(!q)throw Error('HOLD_R56_VERIFIED_BYTES '+msg)};
const hex=x=>Array.from(new Uint8Array(x),v=>v.toString(16).padStart(2,'0')).join('');
const defaultEnv=()=>({location:globalThis.location,crypto:globalThis.crypto,fetch:globalThis.fetch?.bind(globalThis),caches:globalThis.caches,navigator:globalThis.navigator,isSecureContext:globalThis.isSecureContext,Response:globalThis.Response});
function guard(env){
 need(env.isSecureContext!==false&&env.crypto?.subtle&&env.fetch,'secure SHA-256 unavailable');
 need(!env.navigator?.serviceWorker?.controller,'controlled by service worker; do not use stale version');
}
function scopeURL(value,env){
 const u=new URL(value,env.location?.href);
 need(u.origin===env.location?.origin&&['https:','http:'].includes(u.protocol)&&!u.username&&!u.password&&!u.search&&!u.hash&&u.pathname.endsWith('/'),'exact same-origin scope directory');
 return u;
}
function exactURL(value,scope,env){
 guard(env);const u=new URL(value,scope);
 need(u.origin===scope.origin&&u.pathname.startsWith(scope.pathname)&&!u.username&&!u.password&&!u.search&&!u.hash&&!/%(?:2f|5c|2e)/i.test(u.pathname)&&!u.pathname.includes('/.vc-verified-immutable-r56/'),'exact same-origin asset URL');
 return u;
}
function limit(value,def,max,name){const x=value??def;need(Number.isSafeInteger(x)&&x>0&&x<=max,'bad '+name);return x}
const bytesKey=(digest,size)=>digest+'-'+size;
async function boundedBody(res,{size,max,env,digest,exactURL:expectedURL,signal}){
 need(res&&res.ok&&res.status===200&&!res.redirected&&res.body,'HTTP exact status/body');
 if(expectedURL)need(res.url===expectedURL,'redirected/changed response URL');
 need(!res.headers.get('Content-Range'),'partial bytes not allowed');
 const n=res.headers.get('Content-Length'),encoding=res.headers.get('Content-Encoding');
 if(n!==null){need(/^\d+$/.test(n)&&Number.isSafeInteger(Number(n)),'malformed response length');if(!encoding||encoding==='identity')need(Number(n)<=(size??max)&&(size==null||Number(n)===size),'exact response length');}
 const reader=res.body.getReader();
 // Fixed-size allocation; no unbounded response.arrayBuffer() or unbounded chunks.
 const dst=new Uint8Array(size??max);let at=0;
 try{
  while(true){if(signal?.aborted)throw Error('HOLD_R56_VERIFIED_BYTES timed out');const q=await reader.read();if(q.done)break;need(q.value instanceof Uint8Array&&at+q.value.byteLength<=dst.byteLength,'decoded byte bound');dst.set(q.value,at);at+=q.value.byteLength;}
  need(size==null||at===size,'decoded byte length');need(at>0,'empty payload');
 }catch(e){void reader.cancel().catch(()=>{});throw e;}finally{reader.releaseLock()}
 const out=size==null?dst.buffer.slice(0,at):dst.buffer;
 need(hex(await env.crypto.subtle.digest('SHA-256',out))===digest,'SHA-256 mismatch');
 need(!signal?.aborted,'origin read timed out');guard(env);return out;
}
async function origin(env,url,digest,size,max,ms){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),ms);
 try{
  const r=await env.fetch(url.href,{method:'GET',cache:'no-store',credentials:'same-origin',redirect:'error',signal:controller.signal});
  return await boundedBody(r,{size,max,env,digest,exactURL:url.href,signal:controller.signal});
 }finally{clearTimeout(timer)}
}
/** Metadata never enters byte cache. Intended for already SHA-pinned manifests.
 * Latest pointer/root/entry stay in the separate existing no-store nonce launcher. */
export async function readFreshPinnedManifest({scope,url,sha256,env=defaultEnv(),size=null}){
 const root=scopeURL(scope,env),u=exactURL(url,root,env);
 need(/\.json$/i.test(u.pathname)&&SHA.test(sha256)&&(size===null||Number.isSafeInteger(size)&&size>0&&size<=LIMITS.manifestBytes),'exact pinned JSON metadata only');
 return origin(env,u,sha256,size,LIMITS.manifestBytes,15000);
}
export function cacheEligibleURL(url){return BINARY.test(new URL(url).pathname)}
/** Persistent bytes enabled only when cross-document Web Locks AND CacheStorage
 * are available. Otherwise bounded page-local memory and one origin attempt.
 * Cache keys are synthetic URLs, not fetched, independent of mutable filenames. */
export function createVerifiedAssetCache({scope,env=defaultEnv(),limits={}}){
 const root=scopeURL(scope,env),cfg={};
 for(const k of ['persistentBytes','persistentEntries','memoryBytes','maxAssetBytes','networkMs','lockMs'])cfg[k]=limit(limits[k],LIMITS[k],LIMITS[k],k);
 const prefix=new URL('.vc-verified-immutable-r56/',root),namespace='valley-crown:verified-immutable:r56-v1:'+root.pathname;
 const lockName='valley-crown:verified-immutable:r56-lock:'+root.pathname;
 const budgetLock=lockName+':budget';
 const pending=new Map(),attempts=new Set(),sizes=new Map(),memory=new Map();let memBytes=0;
 const stats={persistentHits:0,memoryHits:0,coalesced:0,originAttempts:0,verifiedOriginBytes:0,verifiedPersistentReadBytes:0,cacheWrites:0,evictions:0,corruptEntries:0,storageFailures:0,cacheEntryCap:cfg.persistentEntries,persistentPayloadBudget:cfg.persistentBytes,memoryPayloadBudget:cfg.memoryBytes,networkAttemptScope:'one per SHA per cache instance/document; cross-tab same digest serialized when Web Locks+CacheStorage available'};
 function claim(url,pin){
  const u=exactURL(url,root,env);need(cacheEligibleURL(u),'immutable binary extension only; metadata never cached');
  need(pin&&SHA.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&pin.bytes<=cfg.maxAssetBytes,'exact positive size/SHA pin required');
  const prior=sizes.get(pin.sha256);need(prior===undefined||prior===pin.bytes,'conflicting digest length');
  need(prior!==undefined||sizes.size<2048,'page digest limit');sizes.set(pin.sha256,pin.bytes);return {u,digest:pin.sha256,size:pin.bytes,key:bytesKey(pin.sha256,pin.bytes)};
 }
 function remember(key,blob){
  if(blob.size>cfg.memoryBytes)return;
  if(memory.has(key))return;
  while(memory.size&&memBytes+blob.size>cfg.memoryBytes){const first=memory.keys().next().value;memBytes-=memory.get(first).size;memory.delete(first)}
  memory.set(key,blob);memBytes+=blob.size;
 }
 async function fromOrigin(rec){
  need(!attempts.has(rec.digest),'origin attempt already used for this digest; explicit reload required');
  attempts.add(rec.digest);stats.originAttempts++;
  const b=await origin(env,rec.u,rec.digest,rec.size,rec.size,cfg.networkMs);
  stats.verifiedOriginBytes+=b.byteLength;return new Blob([b],{type:'application/octet-stream'});
 }
 function keyInfo(request){
  const u=new URL(typeof request==='string'?request:request.url);
  if(u.origin!==prefix.origin||!u.pathname.startsWith(prefix.pathname)||u.search||u.hash)return null;
  const m=/^([0-9a-f]{64})-([1-9][0-9]*)$/.exec(u.pathname.slice(prefix.pathname.length));
  if(!m)return null;const n=Number(m[2]);if(!Number.isSafeInteger(n)||n>LIMITS.maxAssetBytes)return null;
  return {key:u.href,size:n};
 }
 async function writeBounded(cache,key,blob){
  if(blob.size>cfg.persistentBytes)return false;
  let existing;
  try{
   existing=await cache.keys();const items=existing.map(keyInfo);
   // Unknown entries in dedicated cache may be another writer's data. Never delete.
   if(items.some(x=>!x)){stats.storageFailures++;return false}
   const keep=items.filter(x=>x.key!==key);let sum=keep.reduce((a,x)=>a+x.size,0);
   // FIFO insertion order; count/bytes bound enforced under this namespace lock.
   while(keep.length&&(sum+blob.size>cfg.persistentBytes||keep.length+1>cfg.persistentEntries)){
    const x=keep.shift();if(!await cache.delete(x.key))throw Error('cache eviction not confirmed');sum-=x.size;stats.evictions++;
   }
   if(sum+blob.size>cfg.persistentBytes||keep.length+1>cfg.persistentEntries)return false;
   await cache.put(key,new env.Response(blob,{status:200,headers:{'Content-Type':'application/octet-stream','Content-Length':String(blob.size)}}));
   stats.cacheWrites++;return true;
  }catch(_){stats.storageFailures++;return false}
 }
 async function withLock(name,fn){
  const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),cfg.lockMs);
  try{return await env.navigator.locks.request(name,{mode:'exclusive',signal:ctrl.signal},async()=>{clearTimeout(timer);return fn()})}
  finally{clearTimeout(timer)}
 }
 async function lockedAcquire(rec){
  guard(env);let cache;
  try{cache=await env.caches.open(namespace)}catch(_){stats.storageFailures++;const blob=await fromOrigin(rec);remember(rec.key,blob);return blob}
  const key=new URL(rec.key,prefix).href;
  let cached;
  try{cached=await cache.match(key)}catch(_){stats.storageFailures++}
  if(cached){
   try{
    const b=await boundedBody(cached,{size:rec.size,max:rec.size,env,digest:rec.digest});
    stats.persistentHits++;stats.verifiedPersistentReadBytes+=b.byteLength;return new Blob([b],{type:'application/octet-stream'});
   }catch(_){stats.corruptEntries++;try{await withLock(budgetLock,()=>cache.delete(key))}catch(_){stats.storageFailures++}}
  }
  // Corrupt cache never served. A fresh origin fetch may repair once; its SHA/size
  // and exact URL must pass. Do not silently retry a failed network/integrity check.
  const blob=await fromOrigin(rec);
  let written=false;try{written=await withLock(budgetLock,()=>writeBounded(cache,key,blob))}catch(_){stats.storageFailures++}
  if(!written)remember(rec.key,blob);
  return blob;
 }
 async function acquire(rec){
  guard(env);
  const hit=memory.get(rec.key);if(hit){stats.memoryHits++;return hit}
  if(!env.caches?.open||!env.navigator?.locks?.request){
   const blob=await fromOrigin(rec);remember(rec.key,blob);return blob;
  }
  // A SHA-specific lock coalesces same-content requests across tabs while
  // different images can fetch concurrently. Separate budget lock serializes
  // writes/eviction only; lock order is digest then budget, never reversed.
  // Lock timeout HOLD, not duplicate hidden origin fetch.
  return withLock(lockName+':sha:'+rec.digest,()=>lockedAcquire(rec));
 }
 async function read(url,pin){
  const rec=claim(url,pin);
  let q=pending.get(rec.key);
  if(q)stats.coalesced++;
  else{
   q=acquire(rec);pending.set(rec.key,q);
   void q.finally(()=>{if(pending.get(rec.key)===q)pending.delete(rec.key)}).catch(()=>{});
  }
  const blob=await q;guard(env);
  // Blob is immutable and each caller gets its own ArrayBuffer, never a mutable
  // shared buffer. Persistent reads independently hash the actual returned bytes.
  return blob.arrayBuffer();
 }
 return Object.freeze({read,receipt:()=>Object.freeze({...stats,memoryBytes:memBytes,storageNamespace:namespace,serviceWorkerInstalled:false,metadataCached:false,binaryMimeSynthesizedOnly:true,actualPerformanceUnmeasured:true})});
}
const shared=new Map();
export function verifiedAssetCacheFor(scope){
 const key=scopeURL(scope,defaultEnv()).href;
 if(!shared.has(key))shared.set(key,createVerifiedAssetCache({scope:key}));
 return shared.get(key);
}
