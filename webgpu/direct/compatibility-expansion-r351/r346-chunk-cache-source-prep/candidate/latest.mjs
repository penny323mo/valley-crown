// Generic same-origin latest selection. This candidate is not published.
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const ck=(ok,m)=>{if(!ok)throw Error('最新版本未能載入：'+m);};
const root=new URL('./',import.meta.url);
const hex64=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x);
const bounded=(x,max)=>Number.isSafeInteger(x)&&x>0&&x<=max;
async function exactSmall(url,max,expected=null){
 const ac=new AbortController(),timer=setTimeout(()=>ac.abort(),20000);
 let reader=null;
 try{
  const r=await fetch(url,{cache:'no-store',credentials:'same-origin',redirect:'error',signal:ac.signal});
  ck(r.status===200&&r.url===url.href&&r.body,'最新版本資料');
  reader=r.body.getReader();
  const buffer=new Uint8Array(max);let at=0;
  for(;;){const x=await reader.read();if(x.done)break;ck(x.value instanceof Uint8Array&&at+x.value.byteLength<=max,'版本資料大小');buffer.set(x.value,at);at+=x.value.byteLength;}
  if(expected)ck(at===expected.bytes&&await sha(buffer.subarray(0,at))===expected.sha256,'版本資料完整性');
  return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(buffer.subarray(0,at)));
 }catch(e){ac.abort();if(reader)try{await reader.cancel();}catch(_){}throw e;}
 finally{clearTimeout(timer);if(reader)try{reader.releaseLock();}catch(_){}}
}
try{
 ck(globalThis.isSecureContext&&crypto?.subtle&&!navigator.serviceWorker?.controller&&root.origin===location.origin,'安全及非舊離線版本');
 const url=new URL('latest.json',root);
 // A fresh cache key plus no-store reduces stale client/CDN reuse.
 // It cannot prove a CDN/origin is returning its newest release.
 url.searchParams.set('v',crypto.randomUUID());
 const latest=await exactSmall(url,8192);
 ck(latest.schema==='vc-private-native-latest/1'&&latest.private===true&&latest.public===false&&hex64(latest.manifest_sha256)&&bounded(latest.manifest_bytes,131072)&&hex64(latest.pack_sha256),'最新版本格式');
 const rel='releases/'+latest.manifest_sha256+'/';
 ck(latest.release_path===rel&&/^frontier-four-r[0-9]+-native-playable-private\.html$/.test(latest.entry),'版本路徑');
 const manifestURL=new URL(rel+'native-only-manifest.json',root);
 ck(manifestURL.origin===root.origin&&manifestURL.href===root.href+rel+'native-only-manifest.json','本機版本資料');
 const manifest=await exactSmall(manifestURL,131072,{bytes:latest.manifest_bytes,sha256:latest.manifest_sha256});
 ck(manifest.private===true&&manifest.public===false&&manifest.pack?.sha256===latest.pack_sha256&&manifest.pack_chunks?.whole_sha256===latest.pack_sha256,'版本配套完整性');
 const n=document.getElementById('latest-status');if(n)n.textContent=(latest.version||'遊戲版本')+' · SHA-256 '+latest.pack_sha256;
 const entry=new URL(rel+latest.entry,root);
 ck(entry.origin===root.origin&&entry.href===root.href+rel+latest.entry,'本機遊戲入口');
 // Destination is unique immutable release identity. Its own boot has
 // manifest hash and SRI for exact engine/boot, and independently verifies
 // all chunk bytes. No fallback to an older cached playable build.
 location.replace(entry.href);
}catch(e){const n=document.getElementById('latest-status');if(n)n.textContent=String(e);console.error(e);}
