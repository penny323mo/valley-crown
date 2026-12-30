from pathlib import Path
import hashlib,json,re
D=Path(__file__).parent;O=D/'overlay/runtime';S=Path('/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-private-stage/runtime')
orig={};new={}
def read(name):
 p=S/name;orig[name]=hashlib.sha256(p.read_bytes()).hexdigest();return p.read_text()
def change(s,a,b):
 assert s.count(a)==1,repr(a[:140]);return s.replace(a,b,1)
def save(name,s):
 (O/name).write_text(s);new[name]=hashlib.sha256(s.encode()).hexdigest()
# Serial producer queues, existing old callers default unchanged.
n='compatibility-r19-role-image-pipeline.mjs';s=read(n)
s=change(s,'clock=()=>performance.now()){','clock=()=>performance.now(),width=3){\n if(![1,3].includes(width))throw Error("R93 invalid role decode width");')
s=change(s,'Math.min(rows.length,3)','Math.min(rows.length,width)');save(n,s)
n='compatibility-r18-source-pipeline.mjs';s=read(n);s=change(s,'||width!==2||','||![1,2].includes(width)||');save(n,s)
# Exact HD bytes and quality unchanged. Serial upload preparation.
n='hd-material-sources-r54.mjs';s=read(n);s='import {sequentialOwned} from "./r93-startup-lifetime.mjs";\n'+s
a=""" const pins=hdPins(kind,preset),q=await Promise.allSettled(pins.map(row=>loadOne(T,assetBase,pinned,row,kind==='wall')));
 const textures=q.filter(x=>x.status==='fulfilled').map(x=>x.value);
 if(textures.length!==pins.length){disposeHDTextures(textures);throw new Error('R54 '+kind+' HOLD: '+q.filter(x=>x.status==='rejected').map(x=>String(x.reason)).join('; '));}"""
b=""" const pins=hdPins(kind,preset);
 const textures=await sequentialOwned(pins.map(row=>()=>loadOne(T,assetBase,pinned,row,kind==='wall')),t=>disposeHDTextures([t]));"""
s=change(s,a,b);save(n,s)
# Terrain serial all exact source maps, own partial returned texture results.
n='r58-four-hd-terrain.mjs';s=read(n);s='import {sequentialOwned,makeStartupRollback} from "./r93-startup-lifetime.mjs";\n'+s
a=""" const loaded=await Promise.allSettled([loadFourGround(T,hdAssetBase,r58HDMode),...["court_diff","court_normal","court_arm","track_photo"].map(k=>realTexture(assetBase,pins[k]))]);
 const bad=loaded.find(q=>q.status==="rejected");
 if(bad){for(let i=0;i<loaded.length;i++)if(loaded[i].status==="fulfilled"){if(i===0)disposeHDTextures(loaded[i].value.textures);else loaded[i].value.dispose();}throw Error("R58 four terrain HOLD: "+bad.reason);}
 const [groundHD,stone,norm,orm,shoreTrack]=loaded.map(q=>q.value);"""
b=""" const rollback=makeStartupRollback();try{
 const loaded=await sequentialOwned([()=>loadFourGround(T,hdAssetBase,r58HDMode),...["court_diff","court_normal","court_arm","track_photo"].map(k=>()=>realTexture(assetBase,pins[k]))],v=>v.textures?disposeHDTextures(v.textures):v.dispose());
 const [groundHD,stone,norm,orm,shoreTrack]=loaded;rollback.own("ground source photos",()=>disposeHDTextures(groundHD.textures));for(const t of [stone,norm,orm,shoreTrack])rollback.own("contact texture",()=>t.dispose());"""
s=change(s,a,b)
s=change(s,' const woodland=privateActualWoodlandFloorSource?', ' if(contact)rollback.own("contact",()=>contact.dispose());\n const woodland=privateActualWoodlandFloorSource?')
s=change(s,' const design=dataTex(N,false),auth=dataTex(N,true),road=dataTex(N*3,false),court=dataTex(N*3,false);',' if(woodland)rollback.own("woodland floor",()=>woodland.dispose());\n const design=dataTex(N,false),auth=dataTex(N,true),road=dataTex(N*3,false),court=dataTex(N*3,false);for(const t of [design,auth,road,court])rollback.own("native current data material",()=>t.dispose());')
# find actual material declaration and terminal return
m=re.search(r'^ const material=.*$',s,re.M);assert m
s=s[:m.end()]+'\n rollback.own("terrain material",()=>material.dispose());'+s[m.end():]
# Actual function return shape starts unique update method.
for a in [' return {material,',' return {\n  material,',' return {material,']: 
 if a in s:break
else:raise Exception('terrain return anchor')
s=change(s,a,' rollback.commit();'+a)
a='disposeHDTextures(groundHD.textures)}};\n}'
s=change(s,a,'disposeHDTextures(groundHD.textures)}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
# Hall own geometry/HD on partial constructor failure.
n='r58-four-hd-hall.mjs';s=read(n);s='import {makeStartupRollback} from "./r93-startup-lifetime.mjs";\n'+s
s=change(s,' const geoms=new Map(),materials=new Map(),materialRecords=new Map();',' const rollback=makeStartupRollback();const geoms=new Map(),materials=new Map(),materialRecords=new Map();rollback.own("hall geometry/material owners",()=>{for(const g of geoms.values())g.dispose();for(const m of materials.values())m.dispose();});try{')
s=change(s,' const wallHD=await loadFourWall(T,hdAssetBase,r58HDMode);',' const wallHD=await loadFourWall(T,hdAssetBase,r58HDMode);rollback.own("wall HD maps",()=>disposeHDTextures(wallHD.textures));')
s=change(s,' return {instantiate(root,keep,main){',' rollback.commit();return {instantiate(root,keep,main){')
s=change(s,'disposeHDTextures(wallHD.textures);}};\n}','disposeHDTextures(wallHD.textures);}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
n='r58-four-hd-scene.mjs';s=read(n)
s='import {currentRoleRows,preflightOpening,PRIVATE_RESEARCH_CAPS} from "./r90-optional-resource-budget.mjs";\nimport {makeStartupRollback,sequentialOwned,disposeBitmapTexture,disposeOptionalContext} from "./r93-startup-lifetime.mjs";\n'+s
s=change(s,'createDynamicBattle({r58HDMode,diagnosticTrace=null,canvas,catalog,assetBase,','createDynamicBattle({r58HDMode,diagnosticTrace=null,canvas,nativeCanvas,initialNativeSnapshot,sourceBudgetIndex,assertStartupCurrent,catalog,assetBase,')
a=""" const results=await Promise.allSettled([bitmapTexture(base,textures.meadow),bitmapTexture(base,textures.earth)]);
 const bad=results.find(x=>x.status==="rejected");if(bad){for(const x of results)if(x.status==="fulfilled")x.value.dispose();throw bad.reason;}
 return results.map(x=>x.value);"""
s=change(s,a,' return sequentialOwned([()=>bitmapTexture(base,textures.meadow),()=>bitmapTexture(base,textures.earth)],disposeBitmapTexture);')
# Actual current, original admitted snapshot requirement and current visible demand
a=' const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});await timed("renderer_initialize",()=>renderer.init());'
b=""" if(canvas===nativeCanvas||!nativeCanvas||typeof assertStartupCurrent!=="function"||!currentScope(initialNativeSnapshot)||!assertStartupCurrent())throw Error("R93 exact current native source/canvas scope");
 const initialFlagFamily=actualFlagFamilyCatalog(catalog.statics);
 const makeCurrentRolePlan=snapshot=>currentRoleRows({snapshot,catalog,isCurrentVisible:visible,cameraNear:cameraVisible,currentFlagKey:a=>actualCurrentFlagPresentation(a,4,initialFlagFamily)?.key??null});
 const rolePlan=makeCurrentRolePlan(initialNativeSnapshot);
 const visiblePaidKinds=s=>[...new Set(s.sites.filter(a=>a.done&&["housing","market"].includes(a.kind)&&visible(s,a.cell)).map(a=>a.kind))].sort();
 const initialPaidKinds=visiblePaidKinds(initialNativeSnapshot);
 // Explicit full quality remains full; ceilings only decide whether to
 // keep native visible instead. Estimates are not measured device capacity.
 const caps={...PRIVATE_RESEARCH_CAPS,estimatedMipBytes:240*1024*1024,startupWallMs:45000};
 const sourcePlan=preflightOpening({index:sourceBudgetIndex,mode:r58HDMode,rolePlan,caps});
 onStartupStage({stage:"r93_current_visible_preflight",...sourcePlan,scope:"opening known audited sources; estimated, not actual resident bytes"});
 if(!sourcePlan.eligible)throw Error("R93 estimated optional resource admission HOLD "+JSON.stringify(sourcePlan.estimates));
 const startedAt=performance.now(),initialSession=initialNativeSnapshot.session,initialModel=initialNativeSnapshot.presentation_lease.offer.model_instance;
 const startupCheck=()=>{if(!assertStartupCurrent()||performance.now()-startedAt>caps.startupWallMs)throw Error("R93 current native startup source changed or bounded startup expired");};
 function demandCheck(s){if(!currentScope(s)||s.session!==initialSession||s.presentation_lease.offer.model_instance!==initialModel)throw Error("R93 current native model/session changed");const next=makeCurrentRolePlan(s);const unresolved=next.keys.filter(k=>!rolePlan.keys.includes(k));if(unresolved.length)throw Error("R93 newly visible source family requires native fallback "+JSON.stringify(unresolved));if(visiblePaidKinds(s).some(k=>!initialPaidKinds.includes(k)))throw Error("R93 newly current settlement source requires native fallback");return next;}
 const rollback=makeStartupRollback(value=>onStartupStage({stage:"r93_optional_startup_rollback",...value}));try{
 startupCheck();const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});rollback.own("optional renderer and its context",()=>disposeOptionalContext(renderer,canvas,nativeCanvas));await timed("renderer_initialize",()=>renderer.init());startupCheck();"""
s=change(s,a,b)
# ensure ownership root/gate registered
a=' const r23OriginalRoleOwnership=createR23OriginalRoleOwnership();'
s=change(s,a,a+'rollback.own("original role resources",()=>r23OriginalRoleOwnership.release());')
a=' const scene=new T.Scene(),cam=new T.OrthographicCamera();'
s=change(s,a,' rollback.own("actual GPU fence gate",()=>r29Gate.dispose());\n'+a)
# validate full catalog first, keep role subset only
a=' const roleRows=[...catalog.roles,...catalog.statics,...(privateActualCurrentArmourSource?currentArmourRoleRows(privateActualCurrentArmourSource,catalog):[])];'
s=change(s,a,' const allRoleRows=[...catalog.roles,...catalog.statics,...(privateActualCurrentArmourSource?currentArmourRoleRows(privateActualCurrentArmourSource,catalog):[])];\n const roleRows=rolePlan.rows;')
s=change(s,' for(const r of roleRows){if(!r.actual_reusable_audit',' for(const r of allRoleRows){if(!r.actual_reusable_audit')
s=change(s,'roleParallelWidth=3;','roleParallelWidth=1;')
s=change(s,' r19Queue=await runR19RoleQueue(roleRows,decodeRole,adaptRole);',' r19Queue=await runR19RoleQueue(roleRows,async r=>{startupCheck();return decodeRole(r);},adaptRole,()=>performance.now(),1);')
s=change(s,'  for(let i=0;i<roleRows.length;i++)templates.set(roleRows[i].key,r19Queue.values[i]);','  for(let i=0;i<roleRows.length;i++)templates.set(roleRows[i].key,r19Queue.values[i]);\n  rollback.own("adapted role materials",()=>{for(const t of templates.values())t.family?.material?.dispose();});startupCheck();')
a=""" const r16RoleBaseStart=performance.now();
 const r16RoleBase=await Promise.allSettled([initializeR16Templates(),timed("pinned_ground_base_textures_parallel",()=>settledTextures(assetBase,catalog.textures))]);
 const r16RoleBaseFailure=r16RoleBase.find(x=>x.status==="rejected");
 onStartupStage({stage:"r16_roles_and_base_textures_overlap",duration_ms:Math.round(performance.now()-r16RoleBaseStart),source_factories_settled:true,parallel_width:2,ok:!r16RoleBaseFailure});
 if(r16RoleBaseFailure){r23OriginalRoleOwnership.release();if(r16RoleBase[1].status==="fulfilled")r16RoleBase[1].value.forEach(t=>t.dispose());throw r16RoleBaseFailure.reason;}
 const [meadow,earth]=r16RoleBase[1].value;"""
b=""" const r16RoleBaseStart=performance.now();
 await initializeR16Templates();startupCheck();
 const [meadow,earth]=await timed("pinned_ground_base_textures_serial",()=>settledTextures(assetBase,catalog.textures));
 rollback.own("base texture bitmaps",()=>{disposeBitmapTexture(meadow);disposeBitmapTexture(earth);});startupCheck();
 onStartupStage({stage:"r93_roles_then_base_textures",duration_ms:Math.round(performance.now()-r16RoleBaseStart),source_factories_settled:true,parallel_width:1,ok:true});"""
s=change(s,a,b)
# Explicit own material group before pilot construction, old terrain original
a=' const exploredMemoryScope=privateActualLiveRidgeSource?.actualPrivateExploredTerrainMemory===true;'
s=change(s,a,' const initialMats=mats.slice();rollback.own("base ground materials",()=>{for(const m of initialMats)m.dispose();});\n'+a)
# scope exact R87 optional current profile requires no private mounted/ash/ridge; fail if changed
s=change(s,' const r47Stable=createR47StableLane({enabled:r47StableEnabled,readPinned:row=>pinned(assetBase,row),load:loadActualCurrentStable,mount:mountCurrentStable});',' const r47Stable=createR47StableLane({enabled:r47StableEnabled,readPinned:row=>pinned(assetBase,row),load:loadActualCurrentStable,mount:mountCurrentStable});rollback.own("paid stable lane",()=>r47Stable.dispose());')
# serial factory wave, with ownership of all actual returned factories
s=change(s,' ]);\n onStartupStage(r18Wave.receipt);',' ],{width:1,clock:()=>performance.now()});\n onStartupStage(r18Wave.receipt);')
s=change(s,' const [pilot,nonwood,woods,newTerrain]=r18Wave.values;',' const [pilot,nonwood,woods,newTerrain]=r18Wave.values;for(const [i,v] of r18Wave.values.entries())if(v)rollback.own("returned art factory "+i,()=>v.dispose());startupCheck();')
# Freeze cannot introduce unbudgeted new paid asset: explicit fallback before load.
a='  for(const id of required){const lane=paidLanes[id];'
s=change(s,a,'  demandCheck(s);\n  // Original known opening audit excludes newly paid resource allocations.\n  // Fail closed before any new factory instead of decoding during lease.\n  if(required.some(id=>paidLanes[id].state!=="ready"))throw Error("R93 newly current paid asset requires native route "+JSON.stringify(required));\n'+a)
# no eager newly paid stable. R47Stable warm may start when actual stable visible:
s=change(s,'  r47Stable.warm(s);','  if(s.sites.some(a=>a.kind==="stable"&&visible(s,a.cell)&&cameraVisible(s.view,a.world)))throw Error("R93 current stable source requires native fallback");')
# note current paid stay native, no source bypass. check before sync:
s=change(s,'  if(progressivePaidAssets&&currentScope(s)&&!prepareCurrentPaidAssets(s).ready)','  demandCheck(s);\n  if(progressivePaidAssets&&currentScope(s)&&!prepareCurrentPaidAssets(s).ready)')
s=change(s,'  for(const a of s.actors){if(!visible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;','  for(const a of s.actors){if(!visible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;if(!cameraVisible(s.view,a.world)){discard(id);continue;}')
# direct fallback static only, after dedicated current source routes
s=change(s,'   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);','   if(!cameraVisible(s.view,a.world)&&!a.footprint?.some(c=>visible(s,c)&&cameraVisible(s.view,[c[0]*s.terrain.cell_m,0,c[1]*s.terrain.cell_m]))){discard(id);continue;}\n   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);')
# register later resources on returned creator boundary
a=' const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);'
s=change(s,a,a+'rollback.own("initial terrain geometry",()=>terrain.geometry.dispose());')
a=' const r15Selection=createActualSelectionBatches(entityGroup),r25ActorContact=createR25ActorContact(entityGroup,r28bQuality.software);'
s=change(s,a,a+'rollback.own("actor selection/contact",()=>{r15Selection.dispose();r25ActorContact.dispose();});')
a=' const r35CargoSupport=createR35CargoSupport();'
s=change(s,a,a+'rollback.own("cargo support",()=>r35CargoSupport.dispose());')
a=' const r36Foliage=createR36CurrentVegetationCull(T,scene.children.filter(o=>!r36BeforeTufts.has(o)),r28bQuality.software===true);'
s=change(s,a,' if(veil)rollback.own("fog veil",()=>veil.dispose());if(tufts)rollback.own("current tufts",()=>tufts.dispose());\n'+a)
# successful owner complete; existing normal final disposal augmented exact optional context
s=change(s,' return {backend:actualBackend,prepareCurrentPaidAssets,',' startupCheck();rollback.commit();\n return {backend:actualBackend,prepareCurrentPaidAssets,')
s=change(s,'meadow.dispose();earth.dispose();r15Selection.dispose();','disposeBitmapTexture(meadow);disposeBitmapTexture(earth);r15Selection.dispose();')
s=change(s,'r29Gate.dispose();renderer.dispose();}\n}', 'r29Gate.dispose();disposeOptionalContext(renderer,canvas,nativeCanvas);}\n }catch(e){rollback.rollback(e);throw e;}\n}')
s=change(s,'const timed=async(stage,f)=>{const t=performance.now();','const timed=async(stage,f)=>{startupCheck();const t=performance.now();')
s=change(s,'createTevySettlementPilot({renderer,r58HDMode,hdAssetBase:assetBase,','createTevySettlementPilot({renderer,r93VisiblePaidKinds:initialPaidKinds,r58HDMode,hdAssetBase:assetBase,')
s=change(s,' let progressiveDisposed=false;',' let progressiveDisposed=false,sceneDisposed=false;')
old_dispose=next(x for x in s.splitlines() if x.startswith(' function disposeScene(){'))
new_dispose=""" function disposeScene(){
  if(sceneDisposed)return;sceneDisposed=true;const errors=[];
  const task=(label,f)=>{try{f()}catch(e){errors.push({label,reason:String(e)})}};
  // Detach actual clones first. Failures do not skip later owner release.
  for(const id of [...live.keys()])task("actor/static clone "+id,()=>discard(id));
  for(const [label,o] of [["ridge",ridge],["ash",ash],["outpost",outpost],["veil",veil],["tufts",tufts],["woods",woods],["nonwood",nonwood],["barracks",barracksPilot],["settlement",pilot],["terrain source",newTerrain]])if(o)task(label,()=>o.dispose());
  task("terrain geometry",()=>terrain.geometry.dispose());for(const m of mats)if(m!==newTerrain?.material)task("ground material",()=>m.dispose());if(newTerrain)task("original ground material",()=>originalTerrainMaterial.dispose());
  task("meadow bitmap",()=>disposeBitmapTexture(meadow));task("earth bitmap",()=>disposeBitmapTexture(earth));task("selection",()=>r15Selection.dispose());task("contact",()=>r25ActorContact.dispose());
  for(const t of templates.values())task("role material",()=>t.family?.material.dispose());for(const o of [stableSource,r47Stable,stageArt,stageArtV2,storehouseSource])if(o)task("paid source",()=>o.dispose());
  for(const m of heraldicShieldMaterials.values())for(const t of [m.color,m.normal,m.packed])task("shield resource",()=>t.dispose());heraldicShieldMaterials.clear();
  for(const resource of fieldAttireResources)task("field attire",()=>resource.dispose());fieldAttireResources.clear();
  for(const f of [disposeMatureRoleSurfaces,disposeActualEquipmentArt,disposeFieldAtelier,disposeArcherCoif,disposeR17FieldGear,disposeR18Helm,disposeR19Quiver,disposeR26NaturalWardrobe,disposeR20NativeWorkwear,disposeR21FieldKit,disposeR22WorkerKit,disposeR24Weapon])task("scene art cache",f);
  task("cargo support",()=>r35CargoSupport.dispose());task("original role resources",()=>r23OriginalRoleOwnership.release());task("actual GPU fence",()=>r29Gate.dispose());task("optional context",()=>disposeOptionalContext(renderer,canvas,nativeCanvas));
  onStartupStage({stage:"r93_optional_disposed",errors,actualGpuFreedUnmeasured:true});
 }"""
s=change(s,old_dispose,new_dispose)
save(n,s)
# Settlement exact donor castle/house retained; skip unneeded market / house paid factory.
n='r58-four-hd-settlement.mjs';s=read(n);s='import {makeStartupRollback} from "./r93-startup-lifetime.mjs";\n'+s
s=change(s,'createTevySettlementPilot({renderer,r58HDMode,','createTevySettlementPilot({renderer,r93VisiblePaidKinds=null,r58HDMode,')
s=change(s,' const catalog=await createTevyCatalog({renderer,assetBase,decoderBase}),templates=new Map(),live=new Map();',' if(r93VisiblePaidKinds!==null&&(!Array.isArray(r93VisiblePaidKinds)||r93VisiblePaidKinds.some(k=>!["housing","market"].includes(k))))throw Error("R93 invalid current paid settlement scope");\n const wantMarket=r93VisiblePaidKinds===null||r93VisiblePaidKinds.includes("market"),wantHouseMass=r93VisiblePaidKinds===null||r93VisiblePaidKinds.includes("housing")||wantMarket;\n const rollback=makeStartupRollback();try{\n const catalog=await createTevyCatalog({renderer,assetBase,decoderBase}),templates=new Map(),live=new Map();rollback.own("Tevy source catalog",()=>catalog.dispose());')
s=change(s,' const sourceRows=Object.entries(expected),sourceStart=performance.now();',' const sourceRows=Object.entries(expected).filter(([kind])=>kind!=="market"||wantMarket),sourceStart=performance.now();')
s=change(s,'i+=2){\n  const rows=sourceRows.slice(i,i+2)','i+=1){\n  const rows=sourceRows.slice(i,i+1)')
s=change(s,'if(failure){catalog.dispose();throw failure.reason;}','if(failure)throw failure.reason;')
s=change(s,'source_count:sourceRows.length,parallel_width:2','source_count:sourceRows.length,parallel_width:1')
s=change(s,' if(typeof candidateMatureHouse!==',' if(court)rollback.own("actual castle court",()=>court.dispose());\n if(typeof candidateMatureHouse!==')
s=change(s,' const houseMass=candidatePaidMass?',' const houseMass=candidatePaidMass&&wantHouseMass?')
s=change(s,' if(typeof candidateTradeHall!==',' if(houseMass)rollback.own("actual paid house mass",()=>houseMass.dispose());\n if(typeof candidateTradeHall!==')
s=change(s,' const localPaidMarket=candidateMatureHouse&&',' const localPaidMarket=wantMarket&&candidateMatureHouse&&')
s=change(s,' if(candidateTradeHall||localPaidMarket){',' if(wantMarket&&(candidateTradeHall||localPaidMarket)){')
s=change(s,' const precinct=createTownPrecinct()', ' if(marketMass)rollback.own("actual paid market mass",()=>marketMass.dispose());\n const precinct=createTownPrecinct()')
s=change(s,' let session=null,lastSeq=0;',' for(const x of [precinct,r7Detail,r8Courtyard,r9Gatehouse,r10Armoury,r11Roof,r13Gate,r15Tower,r16Corners,r19Curtain,r20Roof,r22Regalia,r23Colours,r25Facing,r26Entrance,r31Civic,r34Lantern,r36Masonry,r39Gallery])rollback.own("authored architecture helper",()=>x.dispose());\n let session=null,lastSeq=0;')
s=change(s,' return {actualMatureHouseMaterialContext:',' rollback.commit();return {actualMatureHouseMaterialContext:')
s=change(s,'catalog.dispose()}};\n}', 'catalog.dispose()}};\n }catch(e){rollback.rollback(e);throw e;}\n}')
save(n,s)
# Integration obtains actual pinned budget before optional renderer. Native remains untouched.
n='r58-four-hd-integrate.mjs';s=read(n)
p=D/'overlay/assets/r93-budget-rows.json';h=hashlib.sha256(p.read_bytes()).hexdigest()
s=change(s," catalog:{file:'assembled-catalog.json'",f" budget:{{file:'r93-budget-rows.json',bytes:{p.stat().st_size},sha256:'{h}'}},\n catalog:{{file:'assembled-catalog.json'")
a="""  const [catalog,barracks,barracksAudit,icons]=await Promise.all([
   actualJSON(local(),pins.catalog),
   actualJSON(local('barracks/'),pins.barracks),
   actualJSON(local('barracks/'),pins.barracksAudit),
   loadVerifiedCommandPortraits({assetBase:local('portraits/'),manifestPin:pins.portraits})
  ]);
  portraits=icons;startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});"""
b="""  // Small exact source contracts first; serial, no unbounded startup decode.
  const catalog=await actualJSON(local(),pins.catalog),sourceBudgetIndex=await actualJSON(local(),pins.budget);
  assertSameCurrent();
  const barracks=await actualJSON(local('barracks/'),pins.barracks),barracksAudit=await actualJSON(local('barracks/'),pins.barracksAudit);
  portraits=await loadVerifiedCommandPortraits({assetBase:local('portraits/'),manifestPin:pins.portraits});startupStage({stage:"catalog_and_portraits",phase:"settled",ok:true});
  const initialNativeSnapshot=client.snapshot,initialModel=initialNativeSnapshot?.presentation_lease?.offer?.model_instance;
  if(!client.isFresh(1500)||!initialModel||!initialNativeSnapshot.input_allowed)throw Error("R93 exact fresh native opening before allocation");
  const assertStartupCurrent=()=>!closed&&!document.hidden&&client.snapshot?.session===session&&client.snapshot?.presentation_lease?.offer?.model_instance===initialModel&&isAdmittedSpacingFrame(client.snapshot);"""
s=change(s,a,b)
s=change(s,'scene=await createDynamicBattle({canvas:view.canvas,catalog,','scene=await createDynamicBattle({canvas:view.canvas,nativeCanvas,initialNativeSnapshot,sourceBudgetIndex,assertStartupCurrent,catalog,')
# early visibility triggers would race dispose before async scene factory returned.
# preserve explicit native fallback, creator guard observes hidden after each awaited phase.
save(n,s)
# Exact immutable original and changed overlay byte receipts.
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={'schema':'vc-r93-source-only-current-residency-overlay/1','base_stage_receipt_sha256':'c04f1171eb93bfe631c0ac468274375a6aef42056b8c087c114a18932a67a7cf','original_runtime_sha256':orig,'overlay_files':{str(p.relative_to(D/'overlay')):sha(p) for p in sorted((D/'overlay').rglob('*')) if p.is_file()},'actual_engine':False,'actual_browser':False,'public':False,'crash_fixed':False,'scope':'source-only exact optional current role and serialization/rollback, preflight estimates; no native-only route mutation'}
(D/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
