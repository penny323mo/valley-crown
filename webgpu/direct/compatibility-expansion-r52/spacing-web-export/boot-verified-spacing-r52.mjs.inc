// Appended to exact R51 host module after private stage fills real pins.
// This is one SRI-pinned module, no old renderer or dynamic module substitution.
const EXPECTED_MANIFEST_SHA='__MANIFEST_SHA__';
const EXPECTED_MANIFEST_BYTES=__MANIFEST_BYTES__;
const EXPECTED_PACK_SHA='__PACK_SHA__';
const EXPECTED_WASM_SHA='__WASM_SHA__';
const EXPECTED_JS_SHA='__JS_SHA__';
const EXPECTED_PROOF_SHA='__ROUTE_PROOF_SHA__';
const EXPECTED_HOST_SOURCE_SHA='__HOST_SOURCE_SHA__';
const STEM='frontier-spacing-r52';
const OLD_PACKS=new Set(['76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b']);
const digestHex=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
function local(name) {
 if(typeof name!=='string'||name.includes('/')||name.includes(String.fromCharCode(92)))throw Error('HOLD unsafe asset name');
 const u=new URL(name,location.href);
 if(u.origin!==location.origin||u.search||u.hash||!['https:','http:'].includes(u.protocol))throw Error('HOLD wrong asset URL');
 return u;
}
async function exactFetch(name,hash,size) {
 const u=local(name),res=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 if(!res.ok||res.url!==u.href)throw Error('HOLD asset HTTP');
 const bytes=await res.arrayBuffer();
 if(bytes.byteLength!==size||await digestHex(bytes)!==hash)throw Error('HOLD asset bytes mismatch');
 return bytes;
}
async function boot() {
 const status=document.getElementById('status'),bar=document.getElementById('status-progress'),note=document.getElementById('status-notice');
 if(status)status.style.visibility='visible';
 if(bar)bar.style.display='block';
 try {
  if(!globalThis.isSecureContext||!globalThis.crypto?.subtle||navigator.serviceWorker?.controller)throw Error('HOLD fresh secure native context required (no service worker)');
  if(!SHA.test(EXPECTED_MANIFEST_SHA)||!SHA.test(EXPECTED_PACK_SHA)||OLD_PACKS.has(EXPECTED_PACK_SHA)||EXPECTED_PACK_SHA!==QUALIFIED_PACK_SHA256||EXPECTED_PROOF_SHA!==QUALIFIED_ROUTE_PROOF_SHA256)throw Error('HOLD exact new native pins unavailable');
  if(window.ValleyCrownRenderBridge||window[HOST])throw Error('HOLD old or duplicate renderer host present');
  const raw=await exactFetch('spacing-r52-manifest.json',EXPECTED_MANIFEST_SHA,EXPECTED_MANIFEST_BYTES);
  const m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
  if(m.schema!=='vc-r52-private-spacing-canvas-stage-manifest/1'||m.private!==true||m.public!==false||m.profile!==PROFILE||m.geometry!==GEOMETRY||m.model!==MODEL||m.nativeModel!==NATIVE_MODEL||m.mainScene!=='res://frontier_r51_spacing_view.tscn'||m.executable!==STEM||m.saveMode!=='fresh_only_codec_unqualified'||m.nativeCanvasRequired!==true||m.priorNativeProofSha256!==EXPECTED_PROOF_SHA||m.hostSourceSha256!==EXPECTED_HOST_SOURCE_SHA||m.pack?.sha256!==EXPECTED_PACK_SHA||m.pack.path!==STEM+'-'+EXPECTED_PACK_SHA+'.pck'||m.wasm?.sha256!==EXPECTED_WASM_SHA||m.wasm.path!==STEM+'.wasm'||m.engineJS?.sha256!==EXPECTED_JS_SHA||m.engineJS.path!==STEM+'.js'||!SHA.test(m.exportReceiptSha256)||!SHA.test(m.packedResourceProofSha256))throw Error('HOLD exact private manifest mismatch');
  if(typeof Engine!=='function'||typeof Engine.load!=='function')throw Error('HOLD actual engine JS unavailable');
  const cfg=JSON.parse(document.getElementById('spacing-native-config').textContent);
  if(cfg.executable!==STEM||cfg.mainPack!==m.pack.path||cfg.fileSizes?.[m.pack.path]!==m.pack.bytes||cfg.fileSizes?.[m.wasm.path]!==m.wasm.bytes||cfg.experimentalVK!==false||cfg.serviceWorker||cfg.ensureCrossOriginIsolationHeaders!==false||!Array.isArray(cfg.persistentPaths)||cfg.persistentPaths.length!==0||cfg.gdextensionLibs?.length!==0)throw Error('HOLD loader config mismatch');
  const engineScript=document.getElementById('spacing-native-engine');
  if(!engineScript||engineScript.src!==local(m.engineJS.path).href||engineScript.integrity!==m.engineJS.sri)throw Error('HOLD wrong engine script identity');
  const missing=Engine.getMissingFeatures({threads:false});
  if(missing.length)throw Error('HOLD Godot native WebGL2 requirements: '+missing.join(', '));
  let packBytes=await exactFetch(m.pack.path,m.pack.sha256,m.pack.bytes);
  // The exact generated Godot 4.6.3 no-threads Engine.load API returns the
  // retained Response that init() later clones. Verify a clone of those
  // very bytes, not a separate preflight fetch. No second WASM request.
  const wasmResponse=await Engine.load(m.executable,m.wasm.bytes);
  let wasmBytes=await wasmResponse.clone().arrayBuffer();
  if(wasmBytes.byteLength!==m.wasm.bytes||await digestHex(wasmBytes)!==m.wasm.sha256)throw Error('HOLD retained actual engine WASM response mismatch');
  wasmBytes=null;
  // Install the exact distinct native-canvas host only after both bytes
  // qualify. Native-only fresh scene; never install legacy renderer.
  const admitted=installSpacingHost(window,{actualSha256:m.pack.sha256,routeProofSha256:m.priorNativeProofSha256});
  if(!admitted.ok||window[HOST]?.protocol!==PROTOCOL||window[HOST]?.nativeCanvasRequired!==true)throw Error('HOLD distinct native spacing host');
  const engine=new Engine(cfg);
  await engine.init(m.executable);
  await engine.preloadFile(packBytes,m.pack.path);
  packBytes=null;
  await engine.start({args:['--main-pack',m.pack.path],mainPack:m.pack.path,persistentPaths:[],onProgress:(cur,total)=>{if(bar&&total>0){bar.max=total;bar.value=cur;}}});
  if(status)status.remove();
  // Native canvas is always the actual scene. No hide/cull/viewport leases.
 } catch(err) {
  if(bar)bar.style.display='none';
  if(note){note.style.display='block';note.textContent=String(err?.message||err);}
  if(status)status.style.visibility='visible';
  console.error(err);
  // Fail closed: no once-more boot, legacy pack, old renderer or SW fallback.
 }
}
boot();
