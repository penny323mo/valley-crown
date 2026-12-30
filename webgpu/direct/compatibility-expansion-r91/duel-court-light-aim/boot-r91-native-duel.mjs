/** Fresh isolated exact Godot native 2P boot. No Three, 4P/6P host, save or commands. */
const MANIFEST_SHA='__MANIFEST_SHA__',MANIFEST_BYTES=__MANIFEST_BYTES__;
const STEM='frontier-duel-r91-native',HEX=/^[a-f0-9]{64}$/;
function hold(ok,msg){if(!ok)throw Error('R91 native duel HOLD: '+msg)}
function local(name){
 const here=new URL('../',import.meta.url),u=new URL(name,here);
 hold(u.origin===location.origin&&!u.search&&!u.hash&&u.pathname===here.pathname+name,'exact same-origin resource');
 return u;
}
async function digest(b){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('')}
async function verified(name,row){
 hold(HEX.test(row.sha256)&&Number.isSafeInteger(row.bytes)&&row.bytes>0,'exact byte pin');
 const u=local(name),r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 hold(r.ok&&r.url===u.href,'HTTP identity '+name);
 const b=await r.arrayBuffer();
 hold(b.byteLength===row.bytes&&await digest(b)===row.sha256,'exact digest '+name);
 return b;
}
export async function bootVerifiedDuel(engine,progress={}){
 hold(globalThis.isSecureContext&&crypto?.subtle&&!navigator.serviceWorker?.controller,'fresh secure native context');
 const raw=await verified('duel-r91-manifest.json',{sha256:MANIFEST_SHA,bytes:MANIFEST_BYTES});
 const m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
 hold(m.schema==='vc-r91-native-duel-web-manifest/1'&&m.private===true&&!m.public&&m.nativeOnly===true&&m.profile==='vc-r62-crossroads-duel-native-art/1'&&m.geometry==='v15_civic_crossroads_2p_geometry_v1'&&m.model==='v17_civic_crossroads_timber_model_2p_v1'&&m.mapWidth===197&&m.mapRadius===98&&m.mapHex===false&&m.saveMode==='fresh_only_codec_unqualified'&&m.quality==='native-2k-diffuse-1k-material-data-keep-tactical'&&m.mainScene==='res://frontier_r62_duel_art_view.tscn'&&m.nativeReadbackSchema==='vc-r87-duel-native-web-readback/1'&&m.actualNativeProofSha256==='2eab5d0f18052579368e6b3355619ea222a184ba5564a6ddccd0b5679baad902'&&m.webSourceReceiptSha256==='ff7cebc46857cce5a328f39e2f765067d8761e244ea028f5e5838bf73aa6ad04'&&m.nativeCourtyardReceiptSha256==='3fd213535cd6958f90d82f7907db9e8107495cba69bd19aaee203f2aca0c8572'&&m.observerSchema==='vc-r89-duel-light-current-aim/1'&&m.observerSourceReceiptSha256==='69ccc2f5daf10211738ce753492f91eb93318313575e797bb0690ef83a468814'&&m.observerHelper?.path==='runtime/wait-current-duel-aim-r89.mjs'&&m.observerHelper?.sha256==='3cd7834697d02d2370505a9a94b0ae3e1b71334f65a0cf3daf100e70dc7b5c11','exact private native route');
 hold(m.pack.path===STEM+'-'+m.pack.sha256+'.pck'&&m.wasm.path===STEM+'.wasm'&&m.engineJS.path===STEM+'.js','exact pack/native engine paths');
 hold(!window.ValleyCrownRenderBridge&&!window.ValleyCrownSpacingRenderBridge,'no alternate host');
 let buf=await verified(m.pack.path,m.pack);
 const wasmResponse=await Engine.load(STEM,m.wasm.bytes);
 let wasm=await wasmResponse.clone().arrayBuffer();
 hold(wasm.byteLength===m.wasm.bytes&&await digest(wasm)===m.wasm.sha256,'retained actual WASM digest');wasm=null;
 await engine.init(STEM);
 await engine.preloadFile(buf,m.pack.path);buf=null;
 await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path,persistentPaths:[]});
 Object.defineProperty(window,'ValleyCrownR87BootProof',{value:Object.freeze({packSha256:m.pack.sha256,manifestSha256:MANIFEST_SHA,nativeOnly:true,public:false,rendererCreated:false,saveTransport:false,nativeReadbackSchema:m.nativeReadbackSchema}),writable:false,configurable:false});
}
