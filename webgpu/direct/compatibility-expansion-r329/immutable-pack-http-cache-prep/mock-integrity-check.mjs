import fs from 'node:fs';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
const source=fs.readFileSync(new URL('./native-only-boot.template.mjs',import.meta.url),'utf8');
const start=source.indexOf('async function immutablePackBytes(p){');const end=source.indexOf('let budget=',start);
const body=source.slice(start,end);const sha=async b=>createHash('sha256').update(new Uint8Array(b)).digest('hex');
const good=new TextEncoder().encode('exact pack fixture').buffer;const bad=new TextEncoder().encode('incorrect stale data').buffer;const h=await sha(good);
const p={path:'frontier-r329-native-playable-private-'+h+'.pck',bytes:good.byteLength,sha256:h};
function prepare(seq){const calls=[];const ck=(ok,m)=>{if(!ok)throw Error(m);};const local=n=>new URL(n,'https://fixture.invalid/private/');const fetch=async(u,opts)=>{calls.push(opts.cache);const v=seq.shift();if(v==='network')throw Error('network');return {ok:v!=='http',url:u.href,arrayBuffer:async()=>v};};const fn=new Function('ck','local','fetch','sha',body+'\nreturn immutablePackBytes;')(ck,local,fetch,sha);return {fn,calls};}
let x=prepare([good]);assert.equal(await x.fn(p),good);assert.deepEqual(x.calls,['force-cache']);
x=prepare([bad,good]);assert.equal(await x.fn(p),good);assert.deepEqual(x.calls,['force-cache','reload']);
x=prepare([bad,bad]);await assert.rejects(x.fn(p),/actual bytes/);assert.deepEqual(x.calls,['force-cache','reload']);
x=prepare(['http']);await assert.rejects(x.fn(p),/actual HTTP/);assert.deepEqual(x.calls,['force-cache']);
x=prepare(['network']);await assert.rejects(x.fn(p),/network/);assert.deepEqual(x.calls,['force-cache']);
x=prepare([]);await assert.rejects(x.fn({...p,path:'unversioned.pck'}),/content-addressed/);assert.deepEqual(x.calls,[]);
console.log('PASS 6 mocked integrity/cache-control branches; not actual browser/network');
