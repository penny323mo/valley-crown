"""R10 startup: bounded rolling source decoders, portrait and settlement parallel load.

Every source byte, provenance pin, full source admission and actual first frame
gate remains intact. Only independent work is overlapped. Browser evidence
still reports exact measured wall-time and overlap separately, not a sum.
"""
from pathlib import Path

BASE=Path('/tmp/vc-r9-candidate/package/runtime')
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R10 startup anchor mismatch: '+a[:130]+' ('+str(s.count(a))+')')
    return s.replace(a,b,1)

def transform_launch(s):
    # Preserve R9 actual lifecycle pause and first-matching-frame gates, only
    # advance the telemetry tag to identify the new build.
    return s.replace('actual-r9-startup-stage','actual-r10-startup-stage')

def transform_integrate(s):
    return once(s,'from "./verified-command-portraits-stable.mjs";',
                   'from "./verified-command-portraits-stable-r10.mjs";')

def transform_scene(s):
    # Source admission loop before scheduling anything remains byte-for-byte.
    start=''' // Exact pinned rows, bounded pairwise parse/decode. Isolated parser loader,
 // stable catalog order for material adaptation; at most two pending GLBs.
 const roleStart=performance.now(),roleParallelWidth=2;
 let roleDecodeWaitMs=0,roleAdaptMs=0;
 for(let i=0;i<roleRows.length;i+=roleParallelWidth){
  const rows=roleRows.slice(i,i+roleParallelWidth),fetchStart=performance.now();
  const parsed=await Promise.all(rows.map(async r=>new GLTFLoader(new T.LoadingManager()).parseAsync(await pinned(assetBase,r),"./")));
  roleDecodeWaitMs+=performance.now()-fetchStart;
  const adaptStart=performance.now();
  for(let n=0;n<rows.length;n++){const r=rows[n],g=parsed[n];'''
    change=''' // Actual immutable role/static source pins: keep at most three outstanding
 // independent parser tasks, continuously replenish rather than wait for an
 // entire pair. Consume/adapt in original catalog order. On duplicate exact
 // flag pins only, reuse verified immutable binary bytes (NOT scene/model);
 // each source row still receives its own GLTF parse and adaptation.
 const roleStart=performance.now(),roleParallelWidth=3;
 let roleDecodeWaitMs=0,roleAdaptMs=0,roleRawReuseCount=0;
 const sourceKey=r=>JSON.stringify([new URL(r.file,assetBase).href,r.bytes,r.sha256]);
 const pinCounts=new Map();
 for(const r of roleRows){const k=sourceKey(r);pinCounts.set(k,(pinCounts.get(k)??0)+1);}
 const sharedBytes=new Map(),pendingParses=new Map();
 const scheduleRole=(r,index)=>{
  const k=sourceKey(r),load=()=>{
   if(pinCounts.get(k)===1)return pinned(assetBase,r);
   if(sharedBytes.has(k)){roleRawReuseCount++;return sharedBytes.get(k);}
   const p=pinned(assetBase,r);sharedBytes.set(k,p);return p;
  };
  // Convert async rejection to a handled result immediately; no unhandled
  // promise if an earlier catalog row has to be held.
  const pending=(async()=>{try{
   const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());
   return {g:await loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./")};
  }catch(error){return {error}}})();
  pendingParses.set(index,pending);
 };
 for(let i=0;i<Math.min(roleParallelWidth,roleRows.length);i++)scheduleRole(roleRows[i],i);
 for(let i=0;i<roleRows.length;i++){
  const r=roleRows[i],fetchStart=performance.now(),result=await pendingParses.get(i);
  pendingParses.delete(i);roleDecodeWaitMs+=performance.now()-fetchStart;
  if(result.error){await Promise.all(pendingParses.values());throw result.error;}
  if(i+roleParallelWidth<roleRows.length)scheduleRole(roleRows[i+roleParallelWidth],i+roleParallelWidth);
  const adaptStart=performance.now(),g=result.g;'''
    s=once(s,start,change)
    # Finish loop anchor tolerates later role lane extra adaptation sequence.
    s=once(s,'''  }
  roleAdaptMs+=performance.now()-adaptStart;
 }
 onStartupStage({stage:"pinned_role_static_templates",duration_ms:Math.round(performance.now()-roleStart),decode_wait_ms:Math.round(roleDecodeWaitMs),material_adaptation_ms:Math.round(roleAdaptMs),source_count:roleRows.length,parallel_width:roleParallelWidth,ok:true});''',
    '''  roleAdaptMs+=performance.now()-adaptStart;
 }
 sharedBytes.clear();
 onStartupStage({stage:"pinned_role_static_templates",duration_ms:Math.round(performance.now()-roleStart),decode_wait_ms:Math.round(roleDecodeWaitMs),material_adaptation_ms:Math.round(roleAdaptMs),source_count:roleRows.length,parallel_width:roleParallelWidth,rolling_decode:true,verified_identical_byte_reuses:roleRawReuseCount,decode_wait_is_critical_path:true,ok:true});''')
    return s

def transform_town_pilot(s):
    s=once(s,''' for(const [kind,slug] of Object.entries(expected)){
  const a=await catalog.get(slug,lod);if(a.kind!==kind)throw Error('actual asset role mismatch');templates.set(kind,a);
 }''',
    ''' // Same three exact licensed source and LOD contracts, bounded 2-wide
 // independent asynchronous GLB loading, stable template insertion order.
 // A failed batch is fully settled before disposing this catalog.
 const sourceRows=Object.entries(expected),sourceStart=performance.now();
 for(let i=0;i<sourceRows.length;i+=2){
  const rows=sourceRows.slice(i,i+2),result=await Promise.allSettled(rows.map(async ([kind,slug])=>{
   const a=await catalog.get(slug,lod);if(a.kind!==kind)throw Error('actual asset role mismatch');return [kind,a];
  }));
  const failure=result.find(x=>x.status==='rejected');
  if(failure){catalog.dispose();throw failure.reason;}
  for(const x of result)templates.set(...x.value);
 }
 const actualR10TemplateStartup={source_count:sourceRows.length,parallel_width:2,duration_ms:Math.round(performance.now()-sourceStart),unchanged_exact_source_validation:true};''')
    # Add measured evidence as optional nested read-only stage, without
    # affecting existing authority rows, renderer admission or shape proof.
    a="return {status:held.length?'HOLD_SOME_TEVY_PREFABS':'PRIVATE_TEVY_PREFABS_PRESENTED',rendered,held,"
    s=once(s,a,a+'actualR10TemplateStartup,')
    return s

def portrait_catalog(s):
    a='''  for(const key of KEYS){
   const r=q.entries[key];ck(r.actual_source_render===true&&r.backend==='webgl2'&&r.source_asset_sha256===SOURCE[key]&&r.source_triangles===TRI[key]&&Array.isArray(r.license_refs)&&r.license_refs.length>0,'source provenance '+key);
   const b=await exact(base,r),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);ck(bitmap.width===256&&bitmap.height===256,'actual portrait pixel dimensions');bitmap.close();urls.set(key,URL.createObjectURL(blob));
  }'''
    b='''  const parallelWidth=3;
  // Validate all provenance before scheduling exact PNG bytes. Bounded
  // independent decode; all jobs settled before failure cleanup, so no late
  // created object URLs can escape disposal.
  for(const key of KEYS){
   const r=q.entries[key];ck(r.actual_source_render===true&&r.backend==='webgl2'&&r.source_asset_sha256===SOURCE[key]&&r.source_triangles===TRI[key]&&Array.isArray(r.license_refs)&&r.license_refs.length>0,'source provenance '+key);
  }
  for(let i=0;i<KEYS.length;i+=parallelWidth){
   const rows=KEYS.slice(i,i+parallelWidth);
   const result=await Promise.allSettled(rows.map(async key=>{
    const b=await exact(base,q.entries[key]),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);
    try{ck(bitmap.width===256&&bitmap.height===256,'actual portrait pixel dimensions')}finally{bitmap.close();}
    return [key,URL.createObjectURL(blob)];
   }));
   for(const x of result)if(x.status==='fulfilled')urls.set(...x.value);
   const failure=result.find(x=>x.status==='rejected');if(failure)throw failure.reason;
  }'''
    return once(s,a,b)

def portrait_stable(s):
    s=once(s,"from './verified-command-portraits.mjs';","from './verified-command-portraits-r10.mjs';")
    s=once(s,''' const old=await loadVerifiedCommandPortraits(opts),base=new URL(opts.assetBase,location.href);let url=null;
 try{''',''' const base=new URL(opts.assetBase,location.href);let url=null,old=null;
 // Independent exact proof/PNG and seven verified base portraits. Catch and
 // await both branches before cleanup on either failure; no partial catalog.
 const stable=(async()=>{''')
    s=once(s,'''  const b=await exact(base,'icons/stable-current-webgpu.png',p.actual_png_sha256,p.actual_png_bytes),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);C(bitmap.width===256&&bitmap.height===256,'actual source image dimensions');bitmap.close();url=URL.createObjectURL(blob);
  return {...old,element(c,hud){''','''  const b=await exact(base,'icons/stable-current-webgpu.png',p.actual_png_sha256,p.actual_png_bytes),blob=new Blob([b],{type:'image/png'}),bitmap=await createImageBitmap(blob);
  try{C(bitmap.width===256&&bitmap.height===256,'actual source image dimensions')}finally{bitmap.close();}
  return URL.createObjectURL(blob);
 })();
 try{
  const result=await Promise.allSettled([loadVerifiedCommandPortraits(opts),stable]);
  if(result[0].status==='fulfilled')old=result[0].value;
  if(result[1].status==='fulfilled')url=result[1].value;
  const failure=result.find(x=>x.status==='rejected');if(failure)throw failure.reason;
  return {...old,element(c,hud){''')
    return once(s,"if(url)URL.revokeObjectURL(url);old.dispose();throw e","if(url)URL.revokeObjectURL(url);old?.dispose();throw e")

def overlay(p):
    p=Path(p)/'runtime'
    return {
      'runtime/verified-command-portraits-r10.mjs':portrait_catalog((p/'verified-command-portraits.mjs').read_text()).encode(),
      'runtime/verified-command-portraits-stable-r10.mjs':portrait_stable((p/'verified-command-portraits-stable.mjs').read_text()).encode(),
    }
