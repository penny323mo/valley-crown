/** Private same-origin exact-byte boot. Must be pinned by actual stage. */
import {installParallelHost} from './compatibility-parallel-host-r56-cached.mjs';
import {EXPECTED_PACK_SHA,EXPECTED_MANIFEST_SHA,EXPECTED_NATIVE_PROOF_SHA,EXPECTED_PROFILE,EXPECTED_GEOMETRY,EXPECTED_MODEL,OLD_PACK_SHA,SHA,assertParallelPackAdmission} from './parallel-pack-admission-r46.mjs';
import {verifiedAssetCacheFor,readFreshPinnedManifest} from './verified-immutable-bytes-r56.mjs';
const hex=bytes=>Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');
function sameOriginURL(value,base){
 const u=new URL(value,base);
 if(u.origin!==location.origin||!['http:','https:'].includes(u.protocol)||u.search||u.hash)throw Error('HOLD parallel non-local/changed asset URL');
 return u;
}
export async function bootVerifiedParallel(engine,progress={}){
 const here=new URL('../',import.meta.url);
 const cache=verifiedAssetCacheFor(here);
 const mb=await readFreshPinnedManifest({scope:here,url:sameOriginURL('parallel-pilot-manifest-r46.json',here),sha256:EXPECTED_MANIFEST_SHA});
 const m=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(mb));
 if(m.schema!=='r46-private-parallel-fronts-six-web-pilot/1'||m.private!==true||m.public!==false||m.profile!==EXPECTED_PROFILE||m.geometry!==EXPECTED_GEOMETRY||m.model!==EXPECTED_MODEL||m.saveMode!=='fresh_only_codec_unqualified'||m.priorNativeProofSha256!==EXPECTED_NATIVE_PROOF_SHA||!SHA.test(m.targetNativeProofSha256)||!SHA.test(m.buildReceiptSha256)||!SHA.test(m.packedResourceProofSha256)||m.mainScene!=='res://frontier_r46_parallel_fronts_view.tscn'||m.executable!=='frontier-parallel-r46'||m.pack?.sha256!==EXPECTED_PACK_SHA||m.pack.sha256===OLD_PACK_SHA||!Number.isSafeInteger(m.pack.bytes)||m.pack.bytes<=0||m.pack.path!=='frontier-six-r46-parallel-'+m.pack.sha256+'.pck')throw Error('HOLD parallel manifest scope');
 const bytes=await cache.read(sameOriginURL(m.pack.path,here),{sha256:m.pack.sha256,bytes:m.pack.bytes});
 const admission=Object.freeze({private:true,public:false,profile:m.profile,geometry:m.geometry,model:m.model,loadedPckSha256:m.pack.sha256,manifestPckSha256:m.pack.sha256,manifestSha256:EXPECTED_MANIFEST_SHA,priorNativeProofSha256:m.priorNativeProofSha256,targetNativeProofSha256:m.targetNativeProofSha256,buildReceiptSha256:m.buildReceiptSha256,packedResourceProofSha256:m.packedResourceProofSha256});
 assertParallelPackAdmission(admission);
 installParallelHost(window,{packAdmission:admission});
 if(window.ValleyCrownRenderBridge?.six_authority_profile!==EXPECTED_PROFILE||window.ValleyCrownRenderBridge?.six_authority_geometry!==EXPECTED_GEOMETRY)throw Error('HOLD parallel host admission');
 // Preload the same verified buffer. Never startGame (implicit old fetch).
 if(m.executable!=="frontier-parallel-r46"||typeof engine.loadVerifiedWasm!=='function')throw Error('HOLD R56 verified-only engine missing');
 const wasm=await cache.read(sameOriginURL(m.executable+'.wasm',here),{sha256:"26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6",bytes:37700666});
 await engine.loadVerifiedWasm(m.executable,wasm);
 await engine.init(m.executable);
 await engine.preloadFile(bytes,m.pack.path);
 await engine.start({...progress,args:['--main-pack',m.pack.path],mainPack:m.pack.path});
 Object.defineProperty(window,'ValleyCrownVerifiedCacheReadbackR56',{value:()=>cache.receipt(),writable:false,configurable:false});
}
