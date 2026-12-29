"""R19 native exact role template setup: independent actor PNG decode sharing
only for duplicate embedded payloads audited from the exact pinned catalog.
No changes to underlying GLB pins, materials, skeletons, scene scope or rules.
Bounded completion-driven role parse/adapt lanes (3, unchanged ceiling).
"""
import collections,hashlib,json,struct

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R19 startup anchor {s.count(a)}: {a[:120]}')
    return s.replace(a,b,1)

MOD=r'''
/* Exact role image source reuse, selected only after full row SHA validation.
 * Do not share material, sampler, Texture or Texture.Source across roles.
 * The vendored GLTFLoader ImageBitmapLoader's original decoder is retained.
 * Older Safari/other decoder paths use untouched original loader behavior.
 */
const AUDITED_ROWS=__AUDIT__;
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
export async function runR19RoleQueue(rows,load,adapt,clock=()=>performance.now()){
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
 await Promise.all(Array.from({length:Math.min(rows.length,3)},()=>lane()));
 return {values,failed,receipt:{duration_ms:Math.round(clock()-started),actualPeakRoleTasks:peak,actualStartedRoleTasks:next,actualAllStartedSettled:true,actualR19CompletionDriven:true,actualRoleTaskTimings:timings}};
}
'''

def transform_scene(s):
    s=once(s,'import {runR18SourcePipeline,shareExactStaticFlag,cloneExactStaticFlag} from "./compatibility-r18-source-pipeline.mjs";','import {runR18SourcePipeline,shareExactStaticFlag,cloneExactStaticFlag} from "./compatibility-r18-source-pipeline.mjs";\nimport {createR19RoleImageCache,runR19RoleQueue} from "./compatibility-r19-role-image-pipeline.mjs";')
    # Replace only initialization scheduling. Keep qualification and adaptation
    # source unchanged, including role-file closure and native animation gates.
    s=once(s,'const sharedBytes=new Map(),sharedFlagParses=new Map(),pendingParses=new Map();\n const scheduleRole=(r,index)=>{','const sharedBytes=new Map(),sharedFlagParses=new Map(),r19Images=createR19RoleImageCache(image=>new T.Texture(image));\n const decodeRole=async(r)=>{')
    s=once(s,'const pending=(async()=>{try{\n   const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());','const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());\n   r19Images.install(loader,r);')
    s=once(s,'if(cloned){roleExactStaticDecodeReuses++;return {g:cloned};}','if(cloned){roleExactStaticDecodeReuses++;return cloned;}')
    s=once(s,'const original=parse();sharedFlagParses.set(k,original);return {g:await original};','const original=parse();sharedFlagParses.set(k,original);return await original;')
    old='''   return {g:await parse()};
  }catch(error){return {error}}})();
  pendingParses.set(index,pending);
 };
 try{for(let i=0;i<Math.min(roleParallelWidth,roleRows.length);i++)scheduleRole(roleRows[i],i);
 for(let i=0;i<roleRows.length;i++){
  const r=roleRows[i],fetchStart=performance.now(),result=await pendingParses.get(i);
  pendingParses.delete(i);roleDecodeWaitMs+=performance.now()-fetchStart;
  if(result.error){await Promise.all(pendingParses.values());throw result.error;}
  if(i+roleParallelWidth<roleRows.length)scheduleRole(roleRows[i+roleParallelWidth],i+roleParallelWidth);
  const adaptStart=performance.now(),g=result.g;'''
    s=once(s,old,'''   return await parse();
 };
 const adaptRole=(r,g)=>{
  const adaptStart=performance.now();''')
    s=once(s,'templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family,unitDetail});\n  roleAdaptMs+=performance.now()-adaptStart;\n }\n }finally{await Promise.all(pendingParses.values());sharedBytes.clear();sharedFlagParses.clear();}',
    '''const value={row:r,scene:g.scene,animations:g.animations,family,unitDetail};
  roleAdaptMs+=performance.now()-adaptStart;return value;
 };
 let r19Queue;
 try{
  r19Queue=await runR19RoleQueue(roleRows,decodeRole,adaptRole);
  if(r19Queue.failed){for(const x of r19Queue.values)x?.family?.material?.dispose();throw r19Queue.failed.error;}
  for(let i=0;i<roleRows.length;i++)templates.set(roleRows[i].key,r19Queue.values[i]);
  roleDecodeWaitMs=r19Queue.receipt.actualRoleTaskTimings.reduce((n,x)=>n+x.decode_ms,0);
 }finally{sharedBytes.clear();sharedFlagParses.clear();r19Images.clear();}''')
    s=once(s,'actualR18ExactStaticFlagDecodeReuses:roleExactStaticDecodeReuses,decode_wait_is_critical_path:true,ok:true',
        'actualR18ExactStaticFlagDecodeReuses:roleExactStaticDecodeReuses,decode_wait_is_critical_path:false,decode_wait_is_sum_of_overlapping_role_tasks:true,...r19Queue.receipt,...r19Images.proof(),ok:true')
    return s

def overlay(p):
    base=p/'assets';m=json.loads((base/'assembled-catalog.json').read_text()); candidates=[];counts=collections.Counter()
    for r in m['roles']:
        raw=(base/r['file']).read_bytes()
        if len(raw)!=r['bytes'] or hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('actual role pin mismatch')
        if raw[:4]!=b'glTF' or struct.unpack_from('<I',raw,4)[0]!=2 or struct.unpack_from('<I',raw,8)[0]!=len(raw):raise ValueError('unexpected GLB')
        jl=struct.unpack_from('<I',raw,12)[0]; doc=json.loads(raw[20:20+jl]); offset=20+jl+8; binary=raw[offset:]
        rows={}
        for i,img in enumerate(doc.get('images',[])):
            if set(img)-{'bufferView','mimeType','name'} or img.get('mimeType')!='image/png' or 'bufferView' not in img:continue
            bv=doc['bufferViews'][img['bufferView']]
            if bv.get('buffer')!=0 or 'extensions' in bv:continue
            start=bv.get('byteOffset',0); length=bv['byteLength']; data=binary[start:start+length]
            if len(data)!=length or data[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('embedded PNG mismatch')
            sha=hashlib.sha256(data).hexdigest();counts[sha]+=1
            rows[i]={'bufferView':img['bufferView'],'mimeType':img['mimeType'],'sha256':sha,'bytes':length}
        candidates.append((r,rows))
    audit={r['sha256']:{'key':r['key'],'bytes':r['bytes'],'images':{i:v for i,v in rows.items() if counts[v['sha256']]>1}} for r,rows in candidates}
    return {'runtime/compatibility-r19-role-image-pipeline.mjs':MOD.replace('__AUDIT__',json.dumps(audit,separators=(',',':'),sort_keys=True)).encode()}
