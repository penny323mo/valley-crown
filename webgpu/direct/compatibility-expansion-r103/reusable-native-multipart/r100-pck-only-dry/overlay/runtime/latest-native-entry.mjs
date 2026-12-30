const need=(q,m)=>{if(!q)throw Error(m)};
 const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
 const root=new URL("../",import.meta.url),status=document.querySelector("#latest-status");
 try{
  need(isSecureContext&&crypto.subtle&&!navigator.serviceWorker?.controller,"偵測到舊快取控制，請用全新瀏覽器分頁重開");
  const u=new URL("latest-native.json",root);u.searchParams.set("fresh",Date.now()+"-"+Array.from(crypto.getRandomValues(new Uint8Array(8)),x=>x.toString(16).padStart(2,"0")).join(""));
  const f=await fetch(u,{cache:"no-store",credentials:"same-origin",redirect:"error"});need(f.ok&&f.url===u.href,"最新版本索引未能載入");
  const p=await f.json();need(p.schema==="vc-native-current-entry/1"&&/^frontier-four-r[0-9]+-native-(?:multipart|playable)-[a-f0-9]{64}\.html$/.test(p.entry)&&/^[a-f0-9]{64}$/.test(p.entry_sha256)&&Number.isSafeInteger(p.entry_bytes)&&p.entry_bytes>0&&p.entry_bytes<128*1024,"最新版本索引格式錯誤");
  const e=new URL(p.entry,root);need(e.origin===location.origin&&e.pathname.startsWith(root.pathname),"版本路徑錯誤");
  const r=await fetch(e,{cache:"force-cache",credentials:"same-origin",redirect:"error"});need(r.ok&&r.url===e.href,"版本入口未能載入");const b=await r.arrayBuffer();need(b.byteLength===p.entry_bytes&&await sha(b)===p.entry_sha256,"版本入口內容不符");
  e.searchParams.set("from-latest","1");location.replace(e.href);
 }catch(e){status.textContent=String(e);}
 