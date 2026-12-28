"""R9 actual startup stage telemetry and bounded independent source decode.

Only loading order changes. Exact hashed source, native lifecycle, renderer
backend, current visibility, complete artwork, and first-frame gates unchanged.
"""
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R9 startup anchor mismatch '+a[:100]+' ('+str(s.count(a))+')')
 return s.replace(a,b,1)

def transform_launch(s):
 s=once(s,'const errors=[],replies=[],requests=[],events=[],passive=[];',
        'const errors=[],replies=[],requests=[],events=[],passive=[],actualStartupStages=[];')
 s=once(s,'async function begin(s){const sid=s.session,generation=++startGeneration;loading=true;',
        'async function begin(s){const sid=s.session,generation=++startGeneration;loading=true;actualStartupStages.length=0;')
 # Root may already have advanced route r8 to r9; derive exact module name.
 route='compatibility-expansion-r9-integrate.mjs' if 'compatibility-expansion-r9-integrate.mjs' in s else 'compatibility-expansion-r8-integrate.mjs'
 s=once(s,' const [c,b,a]=await Promise.all([exactJSON("assembled-catalog.json"),exactJSON("barracks/barracks-source.json"),exactJSON("barracks/independent-barracks-source-audit.json")]);\n const module=await import(new URL("'+route+'",runtimeBase).href);const nativeCanvas=document.getElementById("canvas");',
        ' const manifestStart=performance.now();\n const [c,b,a,module]=await Promise.all([exactJSON("assembled-catalog.json"),exactJSON("barracks/barracks-source.json"),exactJSON("barracks/independent-barracks-source-audit.json"),import(new URL("'+route+'",runtimeBase).href)]);const nativeCanvas=document.getElementById("canvas");\n const startupStage=e=>{if(generation!==startGeneration||fatal)return;const row={session:sid,...e};actualStartupStages.push(row);log("actual-r9-startup-stage",row);};\n startupStage({stage:"pinned_catalog_and_module_parallel",duration_ms:Math.round(performance.now()-manifestStart),ok:true});')
 s=once(s,'drawLease,safeViewportRecovery:true,placementPreview:true,premiumCurrent:true,onEvidence:',
        'drawLease,safeViewportRecovery:true,placementPreview:true,premiumCurrent:true,onStartupStage:startupStage,onEvidence:')
 s=once(s,' const matched=await wait(()=>',' const frameWaitStart=performance.now();\n const matched=await wait(()=>')
 s=once(s,' const gpu=await game.firstFrameEvidence();if(generation',
        ' startupStage({stage:"wait_actual_matched_snapshot",duration_ms:Math.round(performance.now()-frameWaitStart),ok:true});\n const fenceStart=performance.now();const gpu=await game.firstFrameEvidence();startupStage({stage:"actual_first_frame_completion",duration_ms:Math.round(performance.now()-fenceStart),ok:gpu.actual_backend==="webgl2"&&gpu.webgl2_context_confirmed===true&&!gpu.device_lost&&gpu.uncaptured_errors?.length===0});if(generation')
 s=once(s,'ownedPause,requests,replies,events,passive,errors,latestRequest',
        'ownedPause,requests,replies,events,actualStartupStages,passive,errors,latestRequest')
 return s

def transform_integrate(s):
 s=once(s,'export async function openCompatibilityGame({client,catalog,assetBase,onEvidence,onError,',
        'export async function openCompatibilityGame({client,catalog,assetBase,onEvidence,onError,onStartupStage=()=>{},')
 s=once(s,' let verifiedPortraits,view;\n try{verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});view=mountBattleConsole(',
        ' let verifiedPortraits,view;\n const portraitStart=performance.now();\n try{verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});onStartupStage({stage:"verified_command_portraits",duration_ms:Math.round(performance.now()-portraitStart),ok:true});const consoleStart=performance.now();view=mountBattleConsole(')
 s=once(s,'expectedBackend,placementPreview,premiumCurrent});}\n catch(e)',
        'expectedBackend,placementPreview,premiumCurrent});onStartupStage({stage:"mount_battle_console",duration_ms:Math.round(performance.now()-consoleStart),ok:true});}\n catch(e)')
 s=once(s,' try {scene=await createDynamicBattle({canvas:view.canvas,catalog,',
        ' const sceneStart=performance.now();\n try {scene=await createDynamicBattle({onStartupStage,canvas:view.canvas,catalog,')
 s=once(s,'privateActualSmallMaskedGrove:privateActualLiveRidgeSource!==null});}\n catch(e)',
        'privateActualSmallMaskedGrove:privateActualLiveRidgeSource!==null});onStartupStage({stage:"scene_initialization_total",duration_ms:Math.round(performance.now()-sceneStart),ok:true});}\n catch(e)')
 return s

def transform_scene(s):
 s=once(s,'export async function createDynamicBattle({canvas,catalog,assetBase,',
        'export async function createDynamicBattle({canvas,catalog,assetBase,onStartupStage=()=>{},')
 s=once(s,' const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});await renderer.init();',
        ' const timed=async(stage,f)=>{const t=performance.now();try{const result=await f();onStartupStage({stage,duration_ms:Math.round(performance.now()-t),ok:true});return result;}catch(e){onStartupStage({stage,duration_ms:Math.round(performance.now()-t),ok:false});throw e;}};\n const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});await timed("renderer_initialize",()=>renderer.init());')
 s=once(s,' const loader=new GLTFLoader(),templates=new Map(),live=new Map(),',
        ' const templates=new Map(),live=new Map(),')
 s=once(s,' for(const r of [...catalog.roles,...catalog.statics,...(privateActualCurrentArmourSource?currentArmourRoleRows(privateActualCurrentArmourSource,catalog):[])]){\n  if(!r.actual_reusable_audit||!r.source_license_pins?.length||r.world_geometry)throw Error("HOLD source asset unqualified "+r.key);\n  const g=await loader.parseAsync(await pinned(assetBase,r),"./");',
        ''' const roleRows=[...catalog.roles,...catalog.statics,...(privateActualCurrentArmourSource?currentArmourRoleRows(privateActualCurrentArmourSource,catalog):[])];
 const roleKeys=new Set();
 for(const r of roleRows){if(!r.actual_reusable_audit||!r.source_license_pins?.length||r.world_geometry)throw Error("HOLD source asset unqualified "+r.key);if(roleKeys.has(r.key))throw Error("HOLD duplicate asset "+r.key);roleKeys.add(r.key);}
 // Exact pinned rows, bounded pairwise parse/decode. Isolated parser loader,
 // stable catalog order for material adaptation; at most two pending GLBs.
 const roleStart=performance.now(),roleParallelWidth=2;
 let roleDecodeWaitMs=0,roleAdaptMs=0;
 for(let i=0;i<roleRows.length;i+=roleParallelWidth){
  const rows=roleRows.slice(i,i+roleParallelWidth),fetchStart=performance.now();
  const parsed=await Promise.all(rows.map(async r=>new GLTFLoader(new T.LoadingManager()).parseAsync(await pinned(assetBase,r),"./")));
  roleDecodeWaitMs+=performance.now()-fetchStart;
  const adaptStart=performance.now();
  for(let n=0;n<rows.length;n++){const r=rows[n],g=parsed[n];''')
 # Preserve exact family/adaptation code, including later R9 roles overlay.
 a='templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family,unitDetail});\n }\n const ash='
 b='templates.set(r.key,{row:r,scene:g.scene,animations:g.animations,family,unitDetail});\n  }\n  roleAdaptMs+=performance.now()-adaptStart;\n }\n onStartupStage({stage:"pinned_role_static_templates",duration_ms:Math.round(performance.now()-roleStart),decode_wait_ms:Math.round(roleDecodeWaitMs),material_adaptation_ms:Math.round(roleAdaptMs),source_count:roleRows.length,parallel_width:roleParallelWidth,ok:true});\n const ash='
 s=once(s,a,b)
 s=once(s,' const meadow=await bitmapTexture(assetBase,catalog.textures.meadow),earth=await bitmapTexture(assetBase,catalog.textures.earth);',
        ' const [meadow,earth]=await timed("pinned_ground_base_textures_parallel",()=>Promise.all([bitmapTexture(assetBase,catalog.textures.meadow),bitmapTexture(assetBase,catalog.textures.earth)]));')
 # The pilot graph shares mutable renderer and material contexts; preserve its order.
 for prefix,fn,stage in [
  ('const nonwood=candidateNonwood?await ','createCurrentNonwoodStockPilot','nonwood_stock_pilot'),
  ('const woods=woodsRequested?await ','createCurrentWoodsPilot','woodland_pilot'),
  ('const pilot=artProfile!=="baseline"?await ','createTevySettlementPilot','settlement_pilot'),
  ('const barracksPilot=combinedBarracks?await ','createCurrentBarracksPilot','barracks_pilot'),
  ('const stageArtV2=candidateNativeConstructionSourceArt?await ','createNativeConstructionSourceArt','construction_stage_pilot')]:
  # Whole-line pattern, not a broad mutation of any other function call.
  rows=[x for x in s.splitlines() if x.lstrip().startswith(prefix+fn+'(')]
  if len(rows)!=1 or not rows[0].endswith('}):null;'):raise ValueError('R9 startup pilot anchor '+prefix+fn)
  a=rows[0];b=a.replace('await '+fn+'(','await timed("'+stage+'",()=>'+fn+'(').replace('}):null;','})):null;')
  s=once(s,a,b)
 s=once(s,'storehouseSource=await loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin});',
        'storehouseSource=await timed("completed_storehouse_pilot",()=>loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin}));')
 s=once(s,'const newTerrain=artProfile!=="baseline"?await (combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}}):null;',
        'const newTerrain=artProfile!=="baseline"?await timed("native_terrain_pbr_pilot",()=>(combined?createR193Terrain:createCurrentTerrainPbr)({renderer,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}})):null;')
 s=once(s,' let terrainInfo=null;',' let terrainInfo=null,firstSyncMeasured=false;')
 s=once(s,'  const mountedFrame=validateMountedPoseRows(s,currentMountedPoseProfile);','  const firstSyncStart=firstSyncMeasured?null:performance.now();\n  const mountedFrame=validateMountedPoseRows(s,currentMountedPoseProfile);')
 s=once(s,'  renderer.info.reset();renderer.render(scene,cam);\n',
        '  const firstSubmitStart=firstSyncStart===null?null:performance.now();\n  renderer.info.reset();renderer.render(scene,cam);\n  if(!firstSyncMeasured){firstSyncMeasured=true;onStartupStage({stage:"first_sync_cpu_and_submit",duration_ms:Math.round(performance.now()-firstSyncStart),cpu_prepare_ms:Math.round(firstSubmitStart-firstSyncStart),render_call_ms:Math.round(performance.now()-firstSubmitStart),native_sequence:s.sequence,ok:true});}\n')
 return s

def overlay(p):return {}
