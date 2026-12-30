/** Detached CacheStorage/locks/network fixtures; no browser, no engine start. */
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash,webcrypto} from 'node:crypto';
import vm from 'node:vm';
import {createVerifiedAssetCache,readFreshPinnedManifest,cacheEligibleURL,LIMITS} from './verified-immutable-bytes-r56.mjs';
const SCOPE='https://game.example/valley-crown/play/';
const bytes=x=>new TextEncoder().encode(x);
const pin=x=>({bytes:x.byteLength,sha256:createHash('sha256').update(x).digest('hex')});
const digest=x=>pin(x).sha256;
const A=bytes('correct 2K source bytes'),B=bytes('other exact native payload'),C=bytes('third payload');
const URLA=SCOPE+'assets/grass.jpg',URLB=SCOPE+'frontier.wasm',URLC=SCOPE+'pack.pck';
const result=[];const check=(name,fn)=>Promise.resolve().then(fn).then(()=>result.push(name));
class FakeCache{
 constructor(){this.rows=new Map();this.writes=0;this.deleted=[];this.failWrites=false}
 async match(k){const x=this.rows.get(typeof k==='string'?k:k.url);return x?.clone()}
 async put(k,r){if(this.failWrites)throw Error('quota');this.writes++;this.rows.set(typeof k==='string'?k:k.url,r.clone())}
 async keys(){return [...this.rows.keys()].map(x=>new Request(x))}
 async delete(k){this.deleted.push(k);return this.rows.delete(typeof k==='string'?k:k.url)}
}
function fake(){
 const caches=new Map();caches.set('godot-user-saves',new FakeCache());
 let calls=[];const routes=new Map([[URLA,A],[URLB,B],[URLC,C]]);let mode='ordinary';
 const env={
  location:new URL(SCOPE+'route.html'),crypto:webcrypto,Response,
  isSecureContext:true,navigator:{serviceWorker:{controller:null}},
  async fetch(url,options){
   calls.push({url,options});if(mode==='network-error')throw Error('refused');
   const body=routes.get(url);if(!body)throw Error('unknown route');
   if(mode==='abort')return new Promise((_,reject)=>options.signal.addEventListener('abort',()=>reject(Error('abort')), {once:true}));
   const headers=mode==='partial'?{'Content-Range':'bytes 0-5/20'}:{};
   const r=new Response(body,{status:mode==='non200'?206:200,headers});
   Object.defineProperty(r,'url',{value:mode==='wrong-url'?URLB:url});return r;
  },
  caches:{async open(k){if(!caches.has(k))caches.set(k,new FakeCache());return caches.get(k)}},
 };
 const queues=new Map();
 env.navigator.locks={request(name,options,fn){
  const q=(queues.get(name)??Promise.resolve()).then(()=>{if(options.signal.aborted)throw Error('lock wait abort');return fn()});queues.set(name,q.catch(()=>{}));return q;
 }};
 return {env,caches,calls,routes,get mode(){return mode},set mode(x){mode=x},get cache(){return [...caches.entries()].find(([k])=>k.startsWith('valley-crown:verified-immutable:'))?.[1]}};
}
const read=(x,buf)=>assert.deepEqual(new Uint8Array(x),buf);
const mk=(f,limits={})=>createVerifiedAssetCache({scope:SCOPE,env:f.env,limits});
await check('exact cold & warm verified bytes, one GET across new page',async()=>{
 const f=fake(),a=mk(f);
 read(await a.read(URLA,pin(A)),A);assert.equal(f.calls.length,1);
 const b=mk(f);read(await b.read(URLA,pin(A)),A);assert.equal(f.calls.length,1);
 assert.equal(b.receipt().persistentHits,1);assert.equal(a.receipt().verifiedOriginBytes,A.length);
 assert.equal(f.calls[0].options.cache,'no-store');assert.equal(f.calls[0].options.redirect,'error');
});
await check('parallel same-page immutable coalescing, isolated buffers',async()=>{
 const f=fake(),a=mk(f);const [x,y]=await Promise.all([a.read(URLA,pin(A)),a.read(URLA,pin(A))]);
 new Uint8Array(x)[0]=0;read(y,A);assert.equal(f.calls.length,1);assert.equal(a.receipt().coalesced,1);
});
await check('cross-page lock coalesces same digest while storage works',async()=>{
 const f=fake();const [x,y]=await Promise.all([mk(f).read(URLA,pin(A)),mk(f).read(URLA,pin(A))]);
 read(x,A);read(y,A);assert.equal(f.calls.length,1);
});
await check('different digest fetches overlap; budget writes still serialized',async()=>{
 const f=fake(),start=f.env.fetch,gate={n:0};let release;const ready=new Promise(r=>release=r);
 f.env.fetch=async(...args)=>{if(++gate.n===2)release();await ready;return start(...args)};
 const a=mk(f,{persistentEntries:1});const [x,y]=await Promise.all([a.read(URLA,pin(A)),a.read(URLB,pin(B))]);
 read(x,A);read(y,B);assert.equal(gate.n,2);assert.equal(f.cache.rows.size,1);
});
await check('digest key survives versioned path but new digest forces new bytes',async()=>{
 const f=fake(),a=mk(f),next=SCOPE+'assets/v57-grass.jpg';
 read(await a.read(URLA,pin(A)),A);f.routes.set(next,A);
 read(await mk(f).read(next,pin(A)),A);assert.equal(f.calls.length,1);
 f.routes.set(next,B);read(await mk(f).read(next,pin(B)),B);assert.equal(f.calls.length,2);
 assert.equal(f.cache.rows.size,2);
});
await check('wrong SHA fails closed and never retries or persists',async()=>{
 const f=fake(),a=mk(f),wrong=bytes('incorrect source bytes!');
 assert.equal(wrong.length,A.length);await assert.rejects(a.read(URLA,pin(wrong)),/SHA-256 mismatch/);
 await assert.rejects(a.read(URLA,pin(wrong)),/attempt already used/);assert.equal(f.calls.length,1);assert.equal(f.cache.rows.size,0);
});
await check('short bytes / no announced length rejected',async()=>{
 const f=fake();f.routes.set(URLA,A.subarray(0,4));const a=mk(f);
 await assert.rejects(a.read(URLA,pin(A)),/byte length/);assert.equal(f.calls.length,1);
});
await check('oversized decoded stream fails before use',async()=>{
 const f=fake();f.routes.set(URLA,new Uint8Array(A.length+1));const a=mk(f);
 await assert.rejects(a.read(URLA,pin(A)),/decoded byte bound/);assert.equal(f.cache.rows.size,0);
});
await check('redirect/partial/non200 rejected',async()=>{
 for(const mode of ['wrong-url','partial','non200']){
  const f=fake();f.mode=mode;await assert.rejects(mk(f).read(URLA,pin(A)));assert.equal(f.calls.length,1);
 }
});
await check('corrupt cache repaired once; corrupt bytes never served',async()=>{
 const f=fake(),a=mk(f);await a.read(URLA,pin(A));
 const key=[...f.cache.rows.keys()][0];f.cache.rows.set(key,new Response(new Uint8Array(A.length)));
 const b=mk(f);read(await b.read(URLA,pin(A)),A);assert.equal(f.calls.length,2);assert.equal(b.receipt().corruptEntries,1);
 read(await mk(f).read(URLA,pin(A)),A);assert.equal(f.calls.length,2);
});
await check('corrupt cache and bad origin HOLD, no second fetch',async()=>{
 const f=fake();await mk(f).read(URLA,pin(A));const k=[...f.cache.rows.keys()][0];f.cache.rows.set(k,new Response(new Uint8Array(A.length)));
 f.routes.set(URLA,new Uint8Array(A.length));const a=mk(f);await assert.rejects(a.read(URLA,pin(A)),/SHA-256 mismatch/);
 await assert.rejects(a.read(URLA,pin(A)),/attempt already used/);assert.equal(f.calls.length,2);
});
await check('bounded retention and save namespace untouched',async()=>{
 const f=fake(),save=f.caches.get('godot-user-saves');await save.put(SCOPE+'private-save',new Response('untouched'));
 const a=mk(f,{persistentBytes:A.length+B.length,persistentEntries:2});
 await a.read(URLA,pin(A));await a.read(URLB,pin(B));await a.read(URLC,pin(C));
 assert.ok(f.cache.rows.size<=2);assert.ok(a.receipt().evictions>0);assert.equal(save.rows.size,1);assert.equal(save.deleted.length,0);
 const n=[...f.cache.rows.keys()].reduce((s,k)=>s+Number(k.split('-').at(-1)),0);assert.ok(n<=A.length+B.length);
});
await check('unknown key preserved, persistent write disabled not broad deletion',async()=>{
 const f=fake();await mk(f).read(URLA,pin(A));await f.cache.put(SCOPE+'stranger',new Response('other writer'));
 const a=mk(f);read(await a.read(URLB,pin(B)),B);assert.ok(f.cache.rows.has(SCOPE+'stranger'));assert.equal(a.receipt().storageFailures,1);
});
await check('quota failure page-local bytes retain and one origin',async()=>{
 const f=fake();await f.env.caches.open('valley-crown:verified-immutable:r56-v1:/valley-crown/play/');f.cache.failWrites=true;
 const a=mk(f);read(await a.read(URLA,pin(A)),A);read(await a.read(URLA,pin(A)),A);assert.equal(f.calls.length,1);assert.equal(a.receipt().memoryHits,1);
});
await check('no storage/locks small memory fallback, large budget fail closed without retry',async()=>{
 const f=fake();delete f.env.navigator.locks;const a=mk(f,{memoryBytes:A.length});
 await a.read(URLA,pin(A));await a.read(URLA,pin(A));assert.equal(f.calls.length,1);
 await a.read(URLB,pin(B));await assert.rejects(a.read(URLB,pin(B)),/attempt already used/);assert.equal(f.calls.length,2);
});
await check('network failures and abort one attempt per digest',async()=>{
 for(const mode of ['network-error','abort']){
  const f=fake();f.mode=mode;const a=mk(f,{networkMs:10});await assert.rejects(a.read(URLA,pin(A)));
  await assert.rejects(a.read(URLA,pin(A)),/attempt already used/);assert.equal(f.calls.length,1);
 }
});
await check('controller/insecure fail closed before origin, no unregister',async()=>{
 const f=fake(),a=mk(f);f.env.navigator.serviceWorker.controller={};
 await assert.rejects(a.read(URLA,pin(A)),/service worker/);assert.equal(f.calls.length,0);
 f.env.navigator.serviceWorker.controller=null;f.env.isSecureContext=false;await assert.rejects(a.read(URLA,pin(A)),/secure SHA/);assert.equal(f.calls.length,0);
});
await check('metadata and unsafe paths cannot enter persistent cache',async()=>{
 const f=fake(),a=mk(f);for(const s of ['latest.json','index.html','engine.js','asset.jpg?old=1','asset.jpg#x','../x.jpg','https://other.example/x.jpg','assets/%2e%2e/%2f.jpg']){
  await assert.rejects(a.read(new URL(s,SCOPE),pin(A)));
 }
 assert.equal(f.calls.length,0);assert.equal(cacheEligibleURL(new URL(URLB)),true);assert.equal(cacheEligibleURL(new URL(SCOPE+'latest.json')),false);
});
await check('fresh JSON manifest always bypasses cache and checks exact digest',async()=>{
 const f=fake(),url=SCOPE+'manifest.json',raw=bytes('{"release":"r56"}');f.routes.set(url,raw);
 const a={scope:SCOPE,url,sha256:digest(raw),env:f.env};
 read(await readFreshPinnedManifest(a),raw);read(await readFreshPinnedManifest(a),raw);assert.equal(f.calls.length,2);
 assert.equal(f.cache,undefined);assert.ok(f.calls.every(c=>c.options.cache==='no-store'));
 f.routes.set(url,bytes('{"release":"r55"}'));await assert.rejects(readFreshPinnedManifest(a),/SHA-256 mismatch/);
});
await check('scope and conflicting size pins reject before network',async()=>{
 const f=fake(),a=mk(f);await a.read(URLA,pin(A));await assert.rejects(a.read(URLB,{...pin(A),bytes:A.length+1}),/conflicting digest/);assert.equal(f.calls.length,1);
});
await check('detached engine exact verified-only hook; original implicit load and SW escape absent',async()=>{
 const s=await readFile(new URL('./detached/frontier-parallel-r46-verified-cache-r56.js',import.meta.url),'utf8');
 assert.ok(s.includes("SafeEngine['loadVerifiedWasm']"));assert.ok(s.includes('explicit preverified native bytes required'));assert.ok(!s.includes('navigator.serviceWorker.register(this.config.serviceWorker)'));
 const m=s.match(/\tEngine\.load = function \(basePath\) \{[\s\S]*?\n\t\};\n\tEngine\.loadVerifiedWasm = function \(basePath, buffer\) \{[\s\S]*?\n\t\};/);assert.ok(m);
 // Synthetic isolated hook exercise only. Real original wasm bytes had exact
 // SHA verified by apply.py; no actual Godot/Emscripten runtime called here.
 const test=m[0].replace('37700666',String(B.length)).replace('26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6',digest(B));
 const ctx={Engine:{},loadPromise:null,loadPath:null,initPromise:null,ArrayBuffer,Blob,Response,Uint8Array,crypto:webcrypto,navigator:{serviceWorker:{controller:null}}};vm.createContext(ctx);vm.runInContext(test,ctx);
 assert.throws(()=>ctx.Engine.load('frontier-parallel-r46'),/explicit exact WASM/);
 const response=await ctx.Engine.loadVerifiedWasm('frontier-parallel-r46',B.buffer);read(await response.arrayBuffer(),B);
 assert.throws(()=>ctx.Engine.loadVerifiedWasm('frontier-parallel-r46',B.buffer),/exact verified WASM context/);
});
await check('detached route and boot distinct immutable filenames/SRI/metadata gate, no SW',async()=>{
 const html=await readFile(new URL('./detached/frontier-six-r56-parallel-cached-pilot.html',import.meta.url),'utf8');
 const boot=await readFile(new URL('./detached/runtime/boot_verified_parallel_r56_cached.mjs',import.meta.url),'utf8');
 const fresh=await readFile(new URL('./detached/launcher-source-overlay/fresh_entry.py',import.meta.url),'utf8');
 assert.ok(html.includes('integrity="sha256-'));assert.ok(html.includes('navigator.serviceWorker?.controller'));assert.ok(!html.includes('engine.installServiceWorker'));
 assert.ok(boot.includes('readFreshPinnedManifest'));assert.ok(boot.includes('await engine.loadVerifiedWasm'));assert.ok(!boot.includes('engine.startGame('));
 assert.equal(fresh.match(/HOLD controlled route/g)?.length,2);assert.ok(fresh.includes('cache:"no-store"'));
});
console.log(JSON.stringify({pass:true,passed:result.length,total:result.length,checks:result,scope:'Node detached synthetic network/CacheStorage/Web Locks + exact staged source reads only; no browser, native, deployment or measured transfer savings'},null,2));
