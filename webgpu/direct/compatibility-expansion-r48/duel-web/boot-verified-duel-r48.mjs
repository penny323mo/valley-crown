import {PACK_SHA,MANIFEST_SHA,MANIFEST,STEM,SHA,assertDuelManifest} from './duel-pack-admission-r48.mjs';
import {installDuelHost} from './duel-host-r48.mjs';
function localURL(name){
 const here=new URL('../',import.meta.url),u=new URL(name,here);
 if(u.origin!==location.origin||!['http:','https:'].includes(u.protocol)||u.search||u.hash||u.pathname!==here.pathname+name)throw Error('HOLD_R48_DUEL exact same-origin resource');
 return u;
}
async function verified(name,sha,size=null){
 if(!SHA.test(sha)||!globalThis.crypto?.subtle)throw Error('HOLD_R48_DUEL unfrozen or unsupported integrity');
 const u=localURL(name),r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 if(!r.ok||r.url!==u.href)throw Error('HOLD_R48_DUEL HTTP identity');
 const b=await r.arrayBuffer();
 if(size!==null&&b.byteLength!==size)throw Error('HOLD_R48_DUEL exact bytes');
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
 if(digest!==sha)throw Error('HOLD_R48_DUEL digest');
 return b;
}
export async function bootVerifiedDuel(engine,progress={}){
 const raw=await verified(MANIFEST,MANIFEST_SHA),m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
 assertDuelManifest(m);
 const buf=await verified(m.pack.path,PACK_SHA,m.pack.bytes),a=Object.freeze({manifest:m,manifestSha256:MANIFEST_SHA,loadedPackSha256:PACK_SHA});
 installDuelHost(window,a);
 // Use the very same verified ArrayBuffer, not implicit startGame pack fetch.
 await engine.init(STEM);
 await engine.preloadFile(buf,m.pack.path);
 await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path});
}
