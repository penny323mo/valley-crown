
/* Exact role image source reuse, selected only after full row SHA validation.
 * Do not share material, sampler, Texture or Texture.Source across roles.
 * The vendored GLTFLoader ImageBitmapLoader's original decoder is retained.
 * Older Safari/other decoder paths use untouched original loader behavior.
 */
const AUDITED_ROWS={"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7":{"bytes":2170412,"images":{"1":{"bufferView":270,"bytes":2249,"mimeType":"image/png","sha256":"be1de55db39f17b2634a62377b364a35e37e8b0c8392e3c65c87902e82496126"},"2":{"bufferView":271,"bytes":270139,"mimeType":"image/png","sha256":"a977733b318c8499345f65704779723f61719eff0f862d1b9667ece82be4b668"},"3":{"bufferView":272,"bytes":453219,"mimeType":"image/png","sha256":"c9a1dd0a1e5a0e796ea6ca765ecfdd76a4567c283152b182ff9fe191854a2203"},"4":{"bufferView":273,"bytes":99504,"mimeType":"image/png","sha256":"2274a485f66a0b07768806c81cb4dfc90ae5257c94fdfa79e1b992f38a5d1a9f"},"5":{"bufferView":274,"bytes":140012,"mimeType":"image/png","sha256":"2c505fc865ec4b7640eeef994ef3a74660bdd922024815117756f1bb1c8dcd92"}},"key":"actor:worker:0"},"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293":{"bytes":1433152,"images":{"0":{"bufferView":237,"bytes":453219,"mimeType":"image/png","sha256":"c9a1dd0a1e5a0e796ea6ca765ecfdd76a4567c283152b182ff9fe191854a2203"},"2":{"bufferView":239,"bytes":71906,"mimeType":"image/png","sha256":"e2f7621da2e28e5fa15de7d9c5d6a95f032f1750d663e8db7fea03ebe49b5b1a"},"3":{"bufferView":240,"bytes":121981,"mimeType":"image/png","sha256":"0288b1682fcd1cb587eddc67e16475755515d53f6fbc8432f5a4b9bb3050f67b"}},"key":"actor:spear:0"},"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075":{"bytes":1202692,"images":{"0":{"bufferView":201,"bytes":492144,"mimeType":"image/png","sha256":"18f7c20ba2bdb850d13208198cd3f2e1de4a5259e0258c347a5142a622ef21e9"}},"key":"actor:bow:0"},"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1":{"bytes":1395932,"images":{"0":{"bufferView":229,"bytes":453219,"mimeType":"image/png","sha256":"c9a1dd0a1e5a0e796ea6ca765ecfdd76a4567c283152b182ff9fe191854a2203"},"2":{"bufferView":231,"bytes":71906,"mimeType":"image/png","sha256":"e2f7621da2e28e5fa15de7d9c5d6a95f032f1750d663e8db7fea03ebe49b5b1a"},"3":{"bufferView":232,"bytes":121981,"mimeType":"image/png","sha256":"0288b1682fcd1cb587eddc67e16475755515d53f6fbc8432f5a4b9bb3050f67b"}},"key":"actor:spear:1"},"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f":{"bytes":1202692,"images":{"0":{"bufferView":201,"bytes":492144,"mimeType":"image/png","sha256":"18f7c20ba2bdb850d13208198cd3f2e1de4a5259e0258c347a5142a622ef21e9"}},"key":"actor:bow:1"},"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66":{"bytes":2167464,"images":{"1":{"bufferView":270,"bytes":2249,"mimeType":"image/png","sha256":"be1de55db39f17b2634a62377b364a35e37e8b0c8392e3c65c87902e82496126"},"2":{"bufferView":271,"bytes":270139,"mimeType":"image/png","sha256":"a977733b318c8499345f65704779723f61719eff0f862d1b9667ece82be4b668"},"3":{"bufferView":272,"bytes":453219,"mimeType":"image/png","sha256":"c9a1dd0a1e5a0e796ea6ca765ecfdd76a4567c283152b182ff9fe191854a2203"},"4":{"bufferView":273,"bytes":99504,"mimeType":"image/png","sha256":"2274a485f66a0b07768806c81cb4dfc90ae5257c94fdfa79e1b992f38a5d1a9f"},"5":{"bufferView":274,"bytes":140012,"mimeType":"image/png","sha256":"2c505fc865ec4b7640eeef994ef3a74660bdd922024815117756f1bb1c8dcd92"}},"key":"actor:worker:1"}};
export function createR19RoleImageCache(makeTexture){
 const cache=new Map(),counts={started:0,reused:0,eligibleBytesAvoided:0,sourceRows:0,sourceImages:new Set(),decoderBypassRows:0};
 function install(loader,row){
  const audited=AUDITED_ROWS[row.sha256];
  if(!audited||row.category!=='actor'||row.key!==audited.key||row.bytes!==audited.bytes)return false;
  loader.register(parser=>{
   return {name:'VC_R19_PINNED_IMAGE_BITMAP_REUSE',beforeRoot(){
    const previous=parser.loadImageSource?.bind(parser);
    const stock=parser.textureLoader;
    if(!previous||!stock?.isImageBitmapLoader||!parser.sourceCache){counts.decoderBypassRows++;return;}
    counts.sourceRows++;
    parser.loadImageSource=(index,decoder)=>{
     if(parser.sourceCache[index]!==undefined)return previous(index,decoder);
     const pin=audited.images[index],actual=parser.json?.images?.[index];
     if(!pin||decoder!==stock||!actual||actual.uri!==undefined||actual.extras!==undefined||actual.extensions!==undefined||actual.bufferView!==pin.bufferView||actual.mimeType!==pin.mimeType)return previous(index,decoder);
     const key=pin.sha256+':'+pin.mimeType+':'+JSON.stringify(decoder.options??{});
     const hit=cache.get(key);
     if(!hit){
      counts.started++;counts.sourceImages.add(pin.sha256);
      const own=previous(index,decoder);
      // Cache only the decoded image, not its texture or GLTF parser.
      // Rejection is handled immediately; all consumers preserve original
      // failure behavior, with no network retries or hidden replacement.
      const decoded=own.then(t=>{if(!t?.image)throw Error('HOLD exact role image decode unavailable');return t.image;});
      decoded.catch(()=>{});
      cache.set(key,decoded);
      return own;
     }
     counts.reused++;counts.eligibleBytesAvoided+=pin.bytes;
     const fresh=hit.then(image=>{
      const t=makeTexture(image);t.needsUpdate=true;t.userData.mimeType=pin.mimeType;return t;
     });
     // A different Texture and Source for each parser: original textureCache
     // still owns the per-GLTF sampler transform/association/colorSpace.
     parser.sourceCache[index]=fresh;
     return fresh;
    };
   }};
  });
  return true;
 }
 return {install,clear(){cache.clear();},proof(){return {
  actualR19RoleImageDecodeStarts:counts.started,actualR19RoleImageDecodeReuses:counts.reused,
  actualR19RoleDuplicateCompressedImageBytes:counts.eligibleBytesAvoided,
  actualR19RoleImageSourceRows:counts.sourceRows,actualR19RoleDecodedImageShaCount:counts.sourceImages.size,
  actualR19OriginalDecoderBypassRows:counts.decoderBypassRows,
  decodedBitmapOnly:true,independentTextureAndSource:true,preservedWholeRolePin:true
 };}};
}
/* Bounded completion-order parse+adapt, no original-row head-of-line stalls.
 * Synchronous adaptation uses distinct qualified role rows; the caller commits
 * final template Map in original catalog order only after all lanes settle.
 * Any first failure stops admission immediately; no new background tasks.
 */
export async function runR19RoleQueue(rows,load,adapt,clock=()=>performance.now(),width=3){
 if(![1,3].includes(width))throw Error("R93 invalid role decode width");
 const started=clock(),values=new Array(rows.length),timings=[];let next=0,active=0,peak=0,failed=null;
 async function lane(){
  while(!failed&&next<rows.length){
   const i=next++,r=rows[i],t=clock();active++;peak=Math.max(peak,active);
   let decodedAt=null;
   try{
    const g=await load(r,i);decodedAt=clock();
    if(failed)continue;
    values[i]=adapt(r,g,i);
    timings.push({key:r.key,start_ms:Math.round(t-started),decode_ms:Math.round(decodedAt-t),adapt_ms:Math.round(clock()-decodedAt),ok:true});
   }catch(error){if(!failed)failed={error};timings.push({key:r.key,ok:false});}
   finally{active--;}
  }
 }
 await Promise.all(Array.from({length:Math.min(rows.length,width)},()=>lane()));
 return {values,failed,receipt:{duration_ms:Math.round(clock()-started),actualPeakRoleTasks:peak,actualStartedRoleTasks:next,actualAllStartedSettled:true,actualR19CompletionDriven:true,actualRoleTaskTimings:timings}};
}
