const SHA='__MANIFEST_SHA__',SIZE=__MANIFEST_SIZE__;
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
const check=(v,m)=>{if(!v)throw Error(m);};
const status=document.querySelector('#status'),bar=document.querySelector('#status-progress'),note=document.querySelector('#status-notice');
const bytes=async (n,p)=>{const u=new URL(n,location.href);check(u.origin===location.origin&&!u.search&&!u.hash,'unexpected URL');const r=await fetch(u,{credentials:'same-origin',cache:'no-store',redirect:'error'});check(r.ok&&r.url===u.href,'HTTP '+n);const b=await r.arrayBuffer();check(b.byteLength===p.bytes&&await hash(b)===p.sha256,'bytes '+n);return b;};
let booted=false,reason='';
Object.defineProperty(window,'ValleyCrownR132BootReadback',{value:()=>({booted,reason,private:true,public:false,renderer:'native_webgl2_only',manifest:SHA,externalCommandHost:false}),writable:false,configurable:false});
async function boot(){
 try{
  check(globalThis.isSecureContext&&crypto.subtle&&!navigator.serviceWorker?.controller,'private fresh context');
  status.style.visibility='visible';bar.style.display='block';
  const raw=await bytes('r132-native-manifest.json',{bytes:SIZE,sha256:SHA}),m=JSON.parse(new TextDecoder().decode(raw));
  check(m.schema==='vc-r132-private-combined-native-stage/1'&&m.private&&!m.public&&JSON.stringify(m.web_admitted)==='[2,4,6]','private scope');
  const cfg=JSON.parse(document.getElementById('r132-config').textContent);
  check(cfg.executable===m.stem&&cfg.mainPack===m.pack.path&&cfg.fileSizes[m.pack.path]===m.pack.bytes&&cfg.fileSizes[m.wasm.path]===m.wasm.bytes&&cfg.experimentalVK===false&&!cfg.serviceWorker&&cfg.persistentPaths.length===0,'native config');
  check(typeof Engine==='function'&&Engine.getMissingFeatures({threads:false}).length===0,'native capabilities');
  let data=await bytes(m.pack.path,m.pack);
  const r=await Engine.load(m.stem,m.wasm.bytes);let w=await r.clone().arrayBuffer();check(w.byteLength===m.wasm.bytes&&await hash(w)===m.wasm.sha256,'actual WASM bytes');w=null;
  const e=new Engine(cfg);await e.init(m.stem);await e.preloadFile(data,m.pack.path);data=null;
  await e.start({args:['--main-pack',m.pack.path,'--','--r126-native-quality-private'],mainPack:m.pack.path,persistentPaths:[],onProgress:(cur,total)=>{if(total>0){bar.max=total;bar.value=cur;}}});
  status.remove();booted=true;
 }catch(e){reason=String(e);console.error(e);note.textContent=reason;note.style.display='block';bar.style.display='none';}
}
boot();
