import vm from 'node:vm';
import assert from 'node:assert/strict';
import {webcrypto} from 'node:crypto';
import {fixture,selector,assembly,nativeBoot,adoption,originalEngine,optionalEngine,sha} from './fixture.mjs';
const ROOT='https://fixture.invalid/vc/';
const state={current:'A',requests:[],cache:new Map(),fault:null};
const enc=x=>Buffer.from(JSON.stringify(x,null,2)+'\n');
function response(url,raw){
 let off=0;
 return {status:200,url,body:{getReader(){return {async read(){if(off>=raw.length)return {done:true};const size=Math.min(11,raw.length-off);const value=new Uint8Array(raw.subarray(off,off+size));off+=size;return {done:false,value};},async cancel(){},releaseLock(){}};}}};
}
function fetchMock(u,opts){
 const url=String(u),o=new URL(url),rel=o.pathname.slice('/vc/'.length),kind=rel==='latest.json'?'pointer':rel.startsWith('packs/sha256/')?'chunk':'manifest';
 assert.equal(o.origin,'https://fixture.invalid');assert.equal(opts.credentials,'same-origin');assert.equal(opts.redirect,'error');
 assert.equal(opts.cache,kind==='chunk'?'force-cache':'no-store');
 if(kind==='pointer')assert.match(o.search,/^\?v=[a-f0-9-]+$/);else assert.equal(o.search,'');
 let raw;
 if(kind==='pointer')raw=fixture[state.current].pointerRaw;
 else if(kind==='manifest')raw=Object.values(fixture).find(f=>f.releasePath+'native-only-manifest.json'===rel)?.manifestRaw;
 else raw=Object.values(fixture).find(f=>f.chunkPath===rel)?.bytes;
 assert.ok(raw,'exact known fixture URL '+url);
 let reused=false;
 if(kind==='chunk'&&state.cache.has(url)){reused=true;raw=state.cache.get(url);}
 else if(kind==='chunk'){state.cache.set(url,raw);}
 raw=Buffer.from(raw);
 if(state.fault===kind+'_digest')raw[raw.length-1]^=1;
 if(state.fault===kind+'_short')raw=raw.subarray(0,-1);
 if(state.fault===kind+'_long')raw=Buffer.concat([raw,Buffer.from('x')]);
 if(state.fault==='pointer_path'&&kind==='pointer')raw=enc({...JSON.parse(raw),release_path:'../not-local/'});
 if(state.fault==='pointer_label'&&kind==='pointer')raw=enc({...JSON.parse(raw),version:'SYNTHETIC B (unbound label)'});
 const event={url,kind,cache:opts.cache,reused,bodyBytesServed:reused?0:raw.length};state.requests.push(event);
 const r=response(url,raw);if(state.fault==='chunk_http'&&kind==='chunk')r.status=503;
 if(state.fault==='chunk_redirect'&&kind==='chunk')r.url='https://wrong.invalid/other';
 return Promise.resolve(r);
}
function env(url,sw=false){const status={textContent:''},nav=[],errors=[];const loc=new URL(url);
 return {status,nav,errors,context:vm.createContext({URL,TextDecoder,Uint8Array,ArrayBuffer,AbortController,crypto:webcrypto,performance,setTimeout,clearTimeout,fetch:fetchMock,isSecureContext:true,navigator:{serviceWorker:{controller:sw?{}:null}},location:{origin:loc.origin,replace:x=>nav.push(x)},document:{getElementById:()=>status},console:{error:x=>errors.push(String(x))}})};
}
async function moduleIn(source,url,env){
 const m=new vm.SourceTextModule(source,{context:env.context,initializeImportMeta(meta){meta.url=url;}});
 await m.link(()=>{throw Error('unexpected import in tiny exact module');});await m.evaluate();return m.namespace;
}
async function select(sw=false){const e=env(ROOT+'index.html',sw);await moduleIn(selector.toString('utf8'),ROOT+'latest.mjs',e);return e;}
async function assemble(f,mutate=null){
 const url=ROOT+f.releasePath+'runtime/synthetic-boot.mjs',e=env(url);
 let manifest=structuredClone(f.manifest);if(mutate)mutate(manifest);
 const pre=`const root=new URL('../',import.meta.url);const ck=(ok,m)=>{if(!ok)throw Error(m);};const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');\n`;
 const n=await moduleIn(pre+assembly.toString('utf8')+'\nexport {assembleChunkedPack};',url,e);
 const updates=[];const pack=await n.assembleChunkedPack(manifest.pack_chunks,manifest.pack,(cur,total)=>updates.push([cur,total]));
 assert.ok(pack instanceof ArrayBuffer);assert.equal(pack.byteLength,f.bytes.length);assert.equal(sha(new Uint8Array(pack)),f.manifest.pack.sha256);assert.deepEqual(Buffer.from(pack),f.bytes);assert.deepEqual(updates.at(-1),[f.bytes.length,f.bytes.length]);
 return pack;
}
const results=[];
async function check(name,fn){try{const detail=await fn();results.push({name,pass:true,detail});}catch(e){results.push({name,pass:false,error:String(e)});}}
function countChunks(from){return state.requests.slice(from).filter(e=>e.kind==='chunk');}
await check('A→B same stable selector with normal modeled cache; B→B reuse separately',async()=>{
 const launches=[];
 for(const current of ['A','B','B']){
  state.current=current;state.fault=null;const f=fixture[current];const from=state.requests.length,e=await select();
  assert.deepEqual(e.nav,[ROOT+f.releasePath+f.entry]);assert.equal(e.status.textContent,f.pointer.version+' · SHA-256 '+f.pointer.pack_sha256);
  const actual=await assemble(f);const events=state.requests.slice(from);assert.equal(events.length,3);
  launches.push({start:ROOT+'index.html',navigation:e.nav[0],fixtureImmutableVersion:f.manifest.version,modeledPointerStatus:e.status.textContent,actualPackSha:sha(new Uint8Array(actual)),servedBodyBytes:countChunks(from)[0].bodyBytesServed,cacheHit:countChunks(from)[0].reused,pointerRequest:events[0].url});
 }
 assert.deepEqual(launches.map(x=>x.servedBodyBytes),[fixture.A.bytes.length,fixture.B.bytes.length,0]);assert.equal(new Set(launches.map(x=>x.pointerRequest)).size,3);
 return launches;
});
for(const [fault,match] of [['chunk_digest',/digest/],['chunk_short',/length/],['chunk_long',/bounded/],['chunk_http',/HTTP/],['chunk_redirect',/HTTP/]]){
 await check(fault+' fails closed with one attempted chunk fetch (no retry)',async()=>{
  state.fault=fault;const from=state.requests.length;
  await assert.rejects(assemble(fixture.B),match);assert.equal(countChunks(from).length,1);state.fault=null;
 });
}
await check('whole-pack mismatch fails even when exact chunk is valid',async()=>{
 const from=state.requests.length;await assert.rejects(assemble(fixture.B,m=>{m.pack.sha256='0'.repeat(64);m.pack_chunks.whole_sha256=m.pack.sha256;}),/whole assembled/);assert.equal(countChunks(from).length,1);
});
for(const [name,mutator] of [['offset',m=>m.pack_chunks.chunks[0].offset=1],['content path',m=>m.pack_chunks.chunks[0].path='../other'],['oversized pack',m=>{m.pack.bytes=513*1024*1024;m.pack_chunks.whole_bytes=m.pack.bytes;}],['wrong schema',m=>m.pack_chunks.schema='wrong']]){
 await check('invalid '+name+' rejected before fetching or allocation',async()=>{
  const from=state.requests.length;await assert.rejects(assemble(fixture.B,mutator),/chunk plan|exact ordered/);assert.equal(state.requests.length,from);
 });
}
for(const fault of ['manifest_digest','manifest_short','pointer_path']){
 await check(fault+' selector rejects without fallback/navigation',async()=>{
  state.fault=fault;const from=state.requests.length,e=await select();assert.equal(e.nav.length,0);assert.equal(e.errors.length,1);assert.equal(countChunks(from).length,0);state.fault=null;
 });
}
await check('controlled stale origin demonstrates limitation: valid A pointer still selects A',async()=>{
 state.current='A';state.fault=null;const e=await select();assert.deepEqual(e.nav,[ROOT+fixture.A.releasePath+fixture.A.entry]);state.current='B';return 'No trusted external monotonic release record; no-store cannot authenticate latest origin freshness.';
});
await check('mutable cosmetic version label is not immutable release identity',async()=>{
 state.current='A';state.fault='pointer_label';const e=await select();assert.match(e.status.textContent,/unbound label/);assert.deepEqual(e.nav,[ROOT+fixture.A.releasePath+fixture.A.entry]);state.fault=null;state.current='B';return 'Selector label alone insufficient; actual immutable entry ID and verified pack SHA are mandatory.';
});
await check('active service worker rejected before fetch',async()=>{
 const from=state.requests.length,e=await select(true);assert.equal(e.nav.length,0);assert.equal(e.errors.length,1);assert.equal(state.requests.length,from);
});
await check('actual pinned native boot includes exact assembly and same explicit handoff',async()=>{
 const boot=nativeBoot.toString('utf8');assert.equal(boot.split(assembly.toString('utf8')).length,2);assert.match(boot,/let pack=await assembleChunkedPack\(m\.pack_chunks,p,/);assert.match(boot,/await e\.preloadFile\(pack,p\.path\);pack=null;/);assert.match(boot,/await e\.start\(/);return 'Static source only; runtime preloader/MEMFS browser allocation not executed.';
});
await check('optional pinned adoption patch exact reversible, tiny wrong extent rejects before write and unrelated path unchanged',async()=>{
 const old=originalEngine.toString('utf8'),candidate=optionalEngine.toString('utf8'),before=adoption.before_exact_substring,after=adoption.after_exact_substring;
 assert.equal(old.split(before).length,2);assert.equal(candidate.split(after).length,2);assert.equal(old.replace(before,after),candidate);assert.equal(candidate.replace(after,before),old);
 const run=new Function('path','buffer','HEAP8','FS',after);const writes=[];const FS={writeFile:(...args)=>writes.push(args)};
 const small=new ArrayBuffer(2),heap=new Uint8Array(2);
 assert.throws(()=>run(adoption.candidate_only_exact_synthetic_pack_path,small,heap,FS),/extent held/);assert.equal(writes.length,0);
 run('different-fixture-path',small,heap,FS);assert.equal(writes.length,1);assert.equal(writes[0][0],'different-fixture-path');assert.equal(writes[0][1].buffer,small);assert.equal(writes[0].length,2);
 return 'Only non-matching extent/other-path mocked; actual exact 274MB MEMFS same-buffer assertion not executed.';
});
const receipt={schema:'vc-r341-synthetic-node-mock/1',actual_browser:false,actual_browser_http_cache:false,actual_game:false,actual_engine_start:false,actual_phone:false,actual_deploy:false,modeled_cache_only:true,source_code_exact:true,results,passed:results.filter(x=>x.pass).length,total:results.length};
console.log(JSON.stringify(receipt,null,2));if(results.some(x=>!x.pass))process.exitCode=1;
