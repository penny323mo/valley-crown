import * as T from 'three/webgpu';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const pins=Object.freeze({
 'basis_transcoder.js':[57529,'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],
 'basis_transcoder.wasm':[527333,'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],
 'meshopt_decoder.module.js':[28989,'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47']
});
const loaded=new Map();
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function loadDirectory(base){
 const d=new URL(base,location.href);if(d.origin!==location.origin||!d.pathname.endsWith('/')||d.search||d.hash)throw Error('exact same-origin decoder scope required');
 if(!loaded.has(d.href)){
  const pending=(async()=>{const result=new Map();for(const [name,p]of Object.entries(pins)){
   const u=new URL(name,d),r=await fetch(u,{cache:'no-store'});if(!r.ok||new URL(r.url).href!==u.href)throw Error('exact decoder HTTP or redirect');const b=await r.arrayBuffer();if(b.byteLength!==p[0]||await sha(b)!==p[1])throw Error('exact decoder source byte identity');result.set(name,b);
  }return result;})();loaded.set(d.href,pending);
 }
 return{d,bytes:await loaded.get(d.href)};
}
// One validated immutable source fetch per exact local directory/page. Each
// actual KTX2 loader has its own manager/workers, never global URL/fetch state.
export async function createVerifiedKTX2(renderer,decoderBase){
 const {d,bytes}=await loadDirectory(decoderBase);await MeshoptDecoder.ready;
 const urls=new Map(),used=new Set();let ktx;
 try{
  for(const name of ['basis_transcoder.js','basis_transcoder.wasm'])urls.set(new URL(name,d).href,URL.createObjectURL(new Blob([bytes.get(name)],{type:name.endsWith('.wasm')?'application/wasm':'text/javascript'})));
  const manager=new T.LoadingManager();manager.setURLModifier(url=>{if(!urls.has(url))throw Error('unexpected scoped KTX2 decoder URL');used.add(url);return urls.get(url);});
  ktx=new KTX2Loader(manager).setTranscoderPath(d.href).detectSupport(renderer);await ktx.init();
  if(used.size!==2||![...urls.keys()].every(k=>used.has(k)))throw Error('exact decoder byte reuse not observed');
  manager.setURLModifier(undefined);return ktx;
 }catch(e){ktx?.dispose();throw e;}finally{for(const u of urls.values())URL.revokeObjectURL(u);}
}
