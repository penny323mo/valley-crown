/** Exact same-origin immutable original-PCK transport.
 * One full JS backing, sequential bounded stream into it; no Blob assembly,
 * no concatenating chunks, no service worker, no full-pack HTTP request.
 * Generated engine adoption independently verifies whole SHA before main. */
const hex=/^[a-f0-9]{64}$/;
const digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const need=(x,m)=>{if(!x)throw Error('R99 multipart HOLD: '+m)};
export function validateMultipart(m,expected,kind){
 need(m?.schema==='vc-r103-immutable-native-multipart/1'&&['pck','wasm'].includes(kind)&&m.kind===kind&&m.artifact?.path===expected.path&&m.artifact?.sha256===expected.sha256&&m.artifact?.bytes===expected.bytes&&hex.test(expected.sha256)&&Number.isSafeInteger(expected.bytes)&&expected.bytes>0&&expected.bytes<=256*1024*1024,'exact original pack identity');
 need(m.chunk_bytes===8*1024*1024&&Number.isSafeInteger(m.chunk_count)&&m.chunk_count===Math.ceil(expected.bytes/m.chunk_bytes)&&Array.isArray(m.chunks)&&m.chunks.length===m.chunk_count,'bounded ordered chunks');
 let offset=0;const seen=new Set();
 for(let i=0;i<m.chunks.length;i++){
  const r=m.chunks[i],n=Math.min(m.chunk_bytes,expected.bytes-offset),path='parts/'+kind+'/'+expected.sha256+'/part-'+String(i).padStart(4,'0')+'-'+r.sha256+'.bin';
  need(r.index===i&&r.offset===offset&&r.bytes===n&&hex.test(r.sha256)&&r.path===path&&!seen.has(path),'exact chunk order/extent/path '+i);seen.add(path);offset+=n;
 }
 need(offset===expected.bytes,'whole extent coverage');
 return m.chunks;
}
export async function reconstructOriginalArtifact({manifest,expected,kind,root,onVerified=()=>{}}){
 need(globalThis.isSecureContext&&globalThis.crypto?.subtle&&!navigator.serviceWorker?.controller,'secure no stale service worker');
 const rows=validateMultipart(manifest,expected,kind),base=new URL(root);need(base.origin===location.origin&&base.pathname.endsWith('/')&&!base.search&&!base.hash,'same-origin immutable root');
 let full=null,verified=0;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort('total bounded download deadline'),240000);
 const onHide=()=>{if(document.hidden)controller.abort('document hidden during multipart boot')};document.addEventListener('visibilitychange',onHide);
 try{
  need(!document.hidden,'visible boot');
  full=new ArrayBuffer(expected.bytes);
  for(const row of rows){
   need(!controller.signal.aborted,'multipart cancelled');
   const u=new URL(row.path,base);need(u.origin===base.origin&&u.pathname.startsWith(base.pathname)&&!u.search&&!u.hash,'exact same-origin chunk');
   const perChunk=setTimeout(()=>controller.abort('chunk deadline '+row.index),60000);
   let reader=null;
   try{
    const r=await fetch(u,{cache:'force-cache',credentials:'same-origin',redirect:'error',signal:controller.signal});
    need(r.status===200&&r.url===u.href&&r.body?.getReader,'exact HTTP chunk '+row.index);
    const contentLength=r.headers.get('content-length'),contentEncoding=r.headers.get('content-encoding');
    if(contentLength&&!contentEncoding)need(Number(contentLength)===row.bytes,'HTTP declared chunk length');
    reader=r.body.getReader();let received=0;
    const target=new Uint8Array(full,row.offset,row.bytes);
    while(true){
     const {done,value}=await reader.read();if(done)break;
     need(!controller.signal.aborted&&value instanceof Uint8Array&&value.byteLength<=row.bytes-received,'actual bounded stream chunk');
     target.set(value,received);received+=value.byteLength;
    }
    need(received===row.bytes&&!controller.signal.aborted&&await digest(target)===row.sha256,'actual chunk byte/SHA '+row.index);
    verified+=received;onVerified({verifiedBytes:verified,totalBytes:expected.bytes,verifiedChunks:row.index+1,totalChunks:rows.length});
   }catch(e){try{await reader?.cancel()}catch{}throw e;}finally{clearTimeout(perChunk);reader?.releaseLock();}
  }
  need(verified===expected.bytes&&!controller.signal.aborted,'actual full chunk coverage');
  const result=full;full=null;return result;
 }finally{full=null;clearTimeout(timer);document.removeEventListener('visibilitychange',onHide);}
}
