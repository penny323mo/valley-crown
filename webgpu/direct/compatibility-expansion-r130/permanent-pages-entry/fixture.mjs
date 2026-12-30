/* Independent synthetic static fixture. No real game/browser/network. */
import {readFileSync,writeFileSync} from 'node:fs';
import {webcrypto} from 'node:crypto';
import vm from 'node:vm';
const source=readFileSync(new URL('./gate.mjs',import.meta.url),'utf8');
const ctx=vm.createContext({URL,TextDecoder,TextEncoder,crypto:webcrypto,Error,Number,Array,Object,Boolean,JSON,Uint8Array});
vm.runInContext(source+'\n globalThis.api={validatePointer,validateManifest,resolveLatest,digest};',ctx);
const {resolveLatest,digest}=ctx.api;const base=new URL('https://example.test/valley-crown/');
const e=new TextEncoder();const bytes=s=>e.encode(s);const json=x=>bytes(JSON.stringify(x));
const h=async x=>await digest(x,webcrypto);
const tests=[];const assert=(x,label)=>{if(!x)throw Error(label);tests.push(label)};
const nonce='fixture-static-nonce-123';
const entry=bytes('<!doctype html><title>synthetic fixture only</title>');
const pack=bytes('synthetic pack not a game');
const eh=await h(entry),ph=await h(pack);
const files={'frontier-four-fixture.html':{bytes:entry.length,sha256:eh},'frontier-fixture.pck':{bytes:pack.length,sha256:ph}};
const closure=await h(bytes(Object.entries(files).sort(([a],[b])=>a<b?-1:1).map(([p,z])=>p+'\0'+z.bytes+'\0'+z.sha256+'\n').join('')));
const release='r99',prefix='play/releases/'+release+'-'+closure+'/';
const proof={scope:'independently-qualified-exact-release',mode:'crossroads',exact_stage_sha256:await h(bytes('synthetic stage')),native_pack_sha256:ph,actual_browser_receipt_sha256:await h(bytes('synthetic proof')),native_gameplay_receipt_sha256:await h(bytes('synthetic gameplay')),release_admission_receipt_sha256:await h(bytes('synthetic admission')),actual_browser:true,actual_native_title_start:true,actual_paid_gameplay:true,exact_scope:true,public_access_approved:true,fresh_only:true,no_auto_start:true};
const manifest={schema:'vc-qualified-release/2',release,closure_sha256:closure,entry:{path:'frontier-four-fixture.html',bytes:entry.length,sha256:eh},proof,files};
const mb=json(manifest),pointer={schema:'vc-latest-pointer/2',state:'qualified',release,closure_sha256:closure,manifest:{path:prefix+'release-manifest.json',bytes:mb.length,sha256:await h(mb)}};
function makeFetch(map,trace,opts={}){
 return async(u,init)=>{
  const url=new URL(u);trace.push({path:url.pathname,nonce:url.searchParams.get('vc_fresh'),cache:init.cache,redirect:init.redirect,credentials:init.credentials,mode:init.mode});
  const key=url.pathname.slice(base.pathname.length);
  const val=map[key];if(!val)throw Error('not found '+key);
  const b=val.bytes||val;
  const age=opts.age&&key==='latest.json'?opts.age:null;
  return {ok:true,redirected:opts.redirect===key,url:opts.wrongUrl===key?base.href:u,headers:{get(k){if(k==='content-length')return String(b.length);if(k==='age')return age;return null}},body:{getReader(){let sent=false;return {async read(){if(sent)return {done:true};sent=true;return {done:false,value:b}},async cancel(){},releaseLock(){}}}}};
 };
}
const good={'latest.json':json(pointer),[pointer.manifest.path]:mb,[prefix+manifest.entry.path]:entry};
const run=async(map=good,options={},trace=[])=>resolveLatest({base,nonce,fetcher:makeFetch(map,trace,options),cryptoApi:webcrypto,...options});
async function reject(label,map,options={}){
 let refused=false;try{await run(map,options)}catch{refused=true}assert(refused,label);
}
let trace=[];const actual=await run(good,{},trace);
assert(actual.state==='qualified'&&actual.entry_url===base.href+prefix+manifest.entry.path+'?vc_fresh='+nonce&&actual.native_title_only,'direct exact qualified route native title');
assert(trace.length===3&&trace.every(t=>t.cache==='no-store'&&t.nonce===nonce&&t.redirect==='error'&&t.credentials==='same-origin'),'pointer/manifest/entry only, all network no-store nonce, no assets fetched');
const held=JSON.parse(readFileSync(new URL('./dist/latest.json',import.meta.url),'utf8'));trace=[];
const no=await run({'latest.json':json(held)}, {},trace);
assert(no.state==='hold'&&no.known==='r15'&&trace.length===1&&!no.entry_url,'current held source does not navigate old/public/unqualified mode');
await reject('first use anchor rejects older CDN even without browser floor',{...good},{migration:{release:'r100',closure_sha256:closure}});
await reject('first use anchor rejects conflicting same version',{...good},{migration:{release,closure_sha256:'0'.repeat(64)}});
await reject('malformed anchor rejects',{...good},{migration:{release,closure_sha256:'bad'}});
assert((await run(good,{migration:{release:'r98',closure_sha256:'0'.repeat(64)}})).state==='qualified','first use anchor permits newer qualified release');
await reject('older release floor rejects',{...good},{floor:{release:'r100',closure_sha256:closure}});
await reject('same version different closure rejects',{...good},{floor:{release,closure_sha256:'0'.repeat(64)}});
await reject('old edge age hold',{...good},{age:'601'});
await reject('controlling service worker hold',{...good},{controller:()=>true});
let calls=0;await reject('controller appearing mid verify hold',{...good},{controller:()=>++calls>=2});
await reject('manifest redirect rejected',{...good},{redirect:pointer.manifest.path});
await reject('entry different response URL rejected',{...good},{wrongUrl:prefix+manifest.entry.path});
await reject('manifest digest mismatch',{...good,[pointer.manifest.path]:new Uint8Array(mb.length)});
await reject('entry digest mismatch',{...good,[prefix+manifest.entry.path]:new Uint8Array(entry.length)});
await reject('entry byte mismatch',{...good,[prefix+manifest.entry.path]:bytes('short')});
await reject('oversize pointer',{...good,'latest.json':new Uint8Array(5000)});
await reject('unsafe traversal pointer',{...good,'latest.json':json({...pointer,manifest:{...pointer.manifest,path:'../release-manifest.json'}})});
await reject('unqualified malformed old pointer',{...good,'latest.json':json({schema:'valley-crown-latest/1',entry:'play/compatibility-expansion-r15.html'})});
async function variant(label,mutator){
 const v=structuredClone(manifest);mutator(v);const raw=json(v);
 const p={...pointer,manifest:{...pointer.manifest,bytes:raw.length,sha256:await h(raw)}};
 await reject(label,{...good,'latest.json':json(p),[p.manifest.path]:raw});
}
await variant('actual independent browser proof required',m=>m.proof.actual_browser=false);
await variant('actual gameplay proof required',m=>m.proof.actual_paid_gameplay=false);
await variant('no hidden auto-start',m=>m.proof.no_auto_start=false);
await variant('public access approval required',m=>m.proof.public_access_approved=false);
await variant('pack exact qualified digest required',m=>m.proof.native_pack_sha256='0'.repeat(64));
await variant('no external route',m=>m.entry.path='https://other.test/x.html');
await variant('closure actual metadata binding',m=>m.files['frontier-fixture.pck'].sha256='0'.repeat(64));
await variant('entry closure membership',m=>m.entry.sha256='0'.repeat(64));
const result={schema:'vc-r130-latest-gate-static-fixture/1',synthetic_only:true,actual_browser:false,actual_game:false,actual_publication:false,network:false,pass:true,checks:tests.length,tests};
writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(result,null,2)+'\n');console.log(result.checks+' synthetic static contract checks passed; no browser or public route');
