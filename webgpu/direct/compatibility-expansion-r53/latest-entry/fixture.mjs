// Tiny detached launcher logic fixture. No actual browser/network or game.
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { webcrypto, createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const input=JSON.parse(readFileSync(process.argv[2], 'utf8'));
const base='https://penny323mo.github.io/valley-crown/';
const sha=b=>createHash('sha256').update(b).digest('hex');
const entryFor=r=>`<html><body>exact ${r}</body></html>`;
const pointerFor=r=>({schema:'valley-crown-latest/1',release:r,entry:`play/compatibility-expansion-${r}.html`,source_manifest_sha256:'a'.repeat(64),entry_sha256:sha(entryFor(r))});
const evidence=[];
async function run(name,{href=base,depth='./',ptr=pointerFor('r53'),data=entryFor('r53'),fetchError='',hasCrypto=true,hidden=false,expected=true,declaredLength=null,entryRedirected=false,extraTrigger=false}={}){
 const script=input[depth].match(/<script>([\s\S]+)<\/script>/)[1];
 const el=()=>({hidden:true,disabled:true,textContent:'',listeners:{},addEventListener(k,f){this.listeners[k]=f}});
 const els={launch:el(),status:el(),version:el()};
 const document={body:{dataset:{}},visibilityState:hidden?'hidden':'visible',getElementById:k=>els[k],listeners:{},addEventListener(k,f){this.listeners[k]=f}};
 const req=[], nav=[], listeners={};
 const response=(b,code=200,opt={})=>{const headers=opt.length===null||opt.length===undefined?{}:{'Content-Length':opt.length};const r=new Response(b,{status:code,headers});if(opt.redirected)Object.defineProperty(r,'redirected',{value:true});return r};
 const fetch=async (url,opts)=>{
  req.push({href:url.href,noStore:opts.cache,redirect:opts.redirect,credentials:opts.credentials,signal:!!opts.signal});
  if(fetchError==='network')throw Error('offline');
  if(url.pathname.endsWith('/latest.json'))return fetchError==='pointer' ? response('offline',503) : response(typeof ptr==='string'?ptr:JSON.stringify(ptr));
  return fetchError==='entry' ? response('offline',503) : response(data,200,{length:declaredLength,redirected:entryRedirected});
 };
 const context={URL,Uint8Array,Uint32Array,TextDecoder,AbortController,crypto:hasCrypto?webcrypto:{getRandomValues:webcrypto.getRandomValues.bind(webcrypto)},document,location:{href,replace:x=>nav.push(x)},fetch,addEventListener:(k,f)=>listeners[k]=f,setTimeout,clearTimeout,console};
 vm.runInNewContext(script,context,{filename:'actual-launcher.js'});
 if(extraTrigger)listeners.pageshow();
 await new Promise(r=>setTimeout(r,20));
 if(hidden){assert.equal(req.length,0);document.visibilityState='visible';document.listeners.visibilitychange();await new Promise(r=>setTimeout(r,20))}
 assert.equal(nav.length,expected?1:0,name+': navigation count');
 if(expected){assert.equal(req.length,2);assert.equal(new URL(req[0].href).pathname,base.slice('https://penny323mo.github.io'.length)+'latest.json');const query=new URL(nav[0]).searchParams;assert.equal(query.get('release'),ptr.source_manifest_sha256);assert.equal(query.get('entry_sha256'),ptr.entry_sha256);assert(!query.has('_'));assert(/_=[^&]+/.test(req[0].href));assert(/_=[^&]+/.test(req[1].href));assert(req.every(q=>q.noStore==='no-store'&&q.redirect==='error'&&q.credentials==='same-origin'&&q.signal));assert.equal(els.version.textContent,`目前最新發布版 ${ptr.release.toUpperCase()}`)}
 else {assert.equal(document.body.dataset.failure,'true');assert.equal(els.launch.hidden,false);assert.equal(els.version.textContent,'未能核對版本')}
 evidence.push({name,pass:true,fetches:req.length,navigations:nav.length});
 return {document,els,nav,req};
}
await run('root pointer and entry exact with no-store',{extraTrigger:true});
await run('old direct entry alias root path',{href:base+'play/compatibility-expansion-r15.html',depth:'../'});
await run('old builds entry alias root path',{href:base+'builds/vc-e34dd7caadc3/index.html',depth:'../../'});
await run('stale entry returned against fresh pointer',{data:entryFor('r45'),expected:false});
await run('foreign pointer',{ptr:{...pointerFor('r53'),entry:'https://example.invalid/'},expected:false});
await run('unexpected pointer field',{ptr:{...pointerFor('r53'),another:'x'},expected:false});
await run('pointer unavailable',{fetchError:'pointer',expected:false});
await run('entry unavailable',{fetchError:'entry',expected:false});
await run('oversize pointer detected during stream',{ptr:'x'.repeat(4097),expected:false});
await run('oversize announced entry refused',{declaredLength:'131073',expected:false});
await run('oversize decoded entry refused',{data:'x'.repeat(131073),expected:false});
await run('entry redirects refused',{entryRedirected:true,expected:false});
await run('secure digest unavailable refused',{hasCrypto:false,expected:false});
await run('hidden launcher waits until visible',{hidden:true});
await run('fresh later pointer changes version address',{ptr:pointerFor('r54'),data:entryFor('r54')});
console.log(JSON.stringify({scope:'detached actual generated JS execution; no native browser, network, stage or deploy',pass:evidence.every(x=>x.pass),checks:evidence},null,2));
