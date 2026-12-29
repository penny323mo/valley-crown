"""R18 genuine scene initialization: bounded independent source factory
pipeline (no wider factory concurrency or native state/scope/render changes), exact static flag GLTF reuse.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R18 startup anchor {s.count(a)}: {a[:120]}')
    return s.replace(a,b,1)

PIPELINE=r'''/** Run independent source factories with a fixed concurrency ceiling.
 * No native state/display changes. Stable result ordering; after any error,
 * start no new factories and wait for every already-started factory to settle.
 * Clock is only real performance.now() measurements, never inferred savings.
 */
export async function runR18SourcePipeline(rows,{width=2,clock=()=>performance.now()}={}){
 if(!Array.isArray(rows)||rows.length<1||width!==2||rows.some(x=>!Array.isArray(x)||typeof x[0]!=='string'||typeof x[1]!=='function')||new Set(rows.map(x=>x[0])).size!==rows.length)throw Error("HOLD exact independent source pipeline");
 const values=new Array(rows.length),timings=new Array(rows.length),started=clock();
 let next=0,active=0,peak=0,failure=null;
 async function lane(){
  while(failure===null&&next<rows.length){
   const n=next++,[name,f]=rows[n],start=clock();active++;peak=Math.max(peak,active);
   try{values[n]=await f();timings[n]={name,start_ms:Math.round(start-started),duration_ms:Math.round(clock()-start),ok:true};}
   catch(error){if(failure===null)failure={reason:error};timings[n]={name,start_ms:Math.round(start-started),duration_ms:Math.round(clock()-start),ok:false};}
   finally{active--;}
  }
 }
 await Promise.all(Array.from({length:Math.min(width,rows.length)},()=>lane()));
 const receipt={stage:"r18_resource_settlement_pipeline",duration_ms:Math.round(clock()-started),parallel_width:width,actual_peak_parallel_factories:peak,source_factories_settled:true,actual_started_sources:next,source_lanes:timings.filter(Boolean),ok:failure===null};
 return {values,failure,receipt};
}
/** Exact duplicate static flags may share decoded immutable mesh resources.
 * Native actor rigs, any skinned or animated scene, and unrelated source roles
 * stay on the original independent parser path. New root/node tree per alias;
 * geometry/material resource sharing is the same as prior static instantiation.
 */
export function shareExactStaticFlag(rows){
 return rows.length>1&&rows.every(r=>r.category==="static"&&/^flag:(central|outer):(owner|team):/.test(r.key)&&Number.isSafeInteger(r.triangles)&&r.triangles===rows[0].triangles);
}
export function cloneExactStaticFlag(g){
 if(!g||!Array.isArray(g.animations)||g.animations.length||!g.scene?.clone||typeof g.scene.traverse!=="function")return null;
 let skin=false;g.scene.traverse(n=>{if(n.isSkinnedMesh)skin=true;});
 return skin?null:{...g,scene:g.scene.clone(true),animations:[]};
}
'''

def transform_scene(s):
    s=once(s,'import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";','import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";\nimport {runR18SourcePipeline,shareExactStaticFlag,cloneExactStaticFlag} from "./compatibility-r18-source-pipeline.mjs";')
    s=once(s,'let roleDecodeWaitMs=0,roleAdaptMs=0,roleRawReuseCount=0;',
             'let roleDecodeWaitMs=0,roleAdaptMs=0,roleRawReuseCount=0,roleExactStaticDecodeReuses=0;')
    s=once(s,'const pinCounts=new Map();\n for(const r of roleRows){const k=sourceKey(r);pinCounts.set(k,(pinCounts.get(k)??0)+1);}\n const sharedBytes=new Map(),pendingParses=new Map();',
             '''const pinCounts=new Map(),pinRows=new Map();
 for(const r of roleRows){const k=sourceKey(r);pinCounts.set(k,(pinCounts.get(k)??0)+1);if(!pinRows.has(k))pinRows.set(k,[]);pinRows.get(k).push(r);}
 const sharedBytes=new Map(),sharedFlagParses=new Map(),pendingParses=new Map();''')
    s=once(s,'''   const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());
   return {g:await loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./")};''',
             '''   const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());
   const parse=()=>loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./");
   if(shareExactStaticFlag(pinRows.get(k))){
    if(sharedFlagParses.has(k)){
     const original=await sharedFlagParses.get(k),cloned=cloneExactStaticFlag(original);
     if(cloned){roleExactStaticDecodeReuses++;return {g:cloned};}
    }else{
     const original=parse();sharedFlagParses.set(k,original);return {g:await original};
    }
   }
   return {g:await parse()};''')
    s=once(s,'}finally{await Promise.all(pendingParses.values());sharedBytes.clear();}',
             '}finally{await Promise.all(pendingParses.values());sharedBytes.clear();sharedFlagParses.clear();}')
    s=once(s,'verified_identical_byte_reuses:roleRawReuseCount,decode_wait_is_critical_path:true',
             'verified_identical_byte_reuses:roleRawReuseCount,actualR18ExactStaticFlagDecodeReuses:roleExactStaticDecodeReuses,decode_wait_is_critical_path:true')
    # Extract only exact R17 resource and settlement call expressions. All host/
    # qualification guard checks between them remain before any factory begins.
    resource=' const [nonwood,woods]=await r13Pair("resource_source_pair",()=>candidateNonwood?timed("nonwood_stock_pilot",()=>createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4,expectedBackend,candidateIronstoneLedge})):null,()=>woodsRequested?timed("woodland_pilot",()=>createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,composition:canopy?"five-canopy":"three-tree",smallMaskedGrove:privateActualSmallMaskedGrove,matureGrove:!!privateActualMatureGroveSource||explicitCastleGL})):null);'
    settlement=' const [pilot,newTerrain]=await r13Pair("r16_settlement_and_terrain_overlap",()=>artProfile!=="baseline"?timed("settlement_pilot",()=>createTevySettlementPilot({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,candidateKeepScale:combined,candidatePaidMass,barracksBase,candidateKeepCourt,terrainAssetBase,candidateFortifiedCourt,candidateMatureFortress,candidateMainKeepDetail,candidateOriginalWardenHall,candidateMatureHouse,candidateTradeHall,candidateCoherentSettlementArt})):null,()=>artProfile!=="baseline"?timed("native_terrain_pbr_pilot",()=>(combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}})):null);'
    s=once(s,resource,'')
    # All four are independent: resource group uses pre-complete templates,
    # settlement and terrain use separate groups/material factories. Settlement
    # is the longer lane, so start it first. Other sources roll through the
    # first free lane without widening the two-factory limit from R17.
    replacement=''' const r18Wave=await runR18SourcePipeline([
  ["settlement",()=>artProfile!=="baseline"?timed("settlement_pilot",()=>createTevySettlementPilot({renderer,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,candidateKeepScale:combined,candidatePaidMass,barracksBase,candidateKeepCourt,terrainAssetBase,candidateFortifiedCourt,candidateMatureFortress,candidateMainKeepDetail,candidateOriginalWardenHall,candidateMatureHouse,candidateTradeHall,candidateCoherentSettlementArt})):null],
  ["nonwood",()=>candidateNonwood?timed("nonwood_stock_pilot",()=>createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4,expectedBackend,candidateIronstoneLedge})):null],
  ["woodland",()=>woodsRequested?timed("woodland_pilot",()=>createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,composition:canopy?"five-canopy":"three-tree",smallMaskedGrove:privateActualSmallMaskedGrove,matureGrove:!!privateActualMatureGroveSource||explicitCastleGL})):null],
  ["terrain",()=>artProfile!=="baseline"?timed("native_terrain_pbr_pilot",()=>(combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}})):null]
 ]);
 onStartupStage(r18Wave.receipt);
 if(r18Wave.failure){
  // Successful siblings are now fully settled; there is no pending preload.
  // Their objects won't leak if any independent source factory fails.
  for(const value of r18Wave.values){try{value?.dispose?.();}catch{}}
  throw r18Wave.failure.reason;
 }
 const [pilot,nonwood,woods,newTerrain]=r18Wave.values;'''
    return once(s,settlement,replacement)

def overlay(p):
    return {'runtime/compatibility-r18-source-pipeline.mjs':PIPELINE.encode()}
