"""R11 sustained current-state throughput: byte-exact input reuse for static woodland,
and rolling wall telemetry. No changes to native clock, render cadence, source
geometry, texture quality, current visibility, native authority or fallback policy.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R11 throughput anchor mismatch: '+a[:135]+' ('+str(s.count(a))+')')
    return s.replace(a,b,1)

def transform_terrain(s):
    # The floor itself must be kept until the next *complete exact* input
    # check; a new territory/crop, invalid authority, or session always
    # clears both the texture and its cache before any future render.
    s=once(s,'currentValidated=null;contact?.clear();}', 'currentValidated=null;woodland?.clear();contact?.clear();}')
    s=once(s,'lastSequence=s?.sequence??0;woodland?.clear();','lastSequence=s?.sequence??0;')
    s=once(s,'const q=reuse?lastValidated:validated(s,candidateTopologyPort);currentValidated=q;',
             'const q=reuse?lastValidated:validated(s,candidateTopologyPort);currentValidated=q;if(!reuse)woodland?.clear();')
    s=once(s,"currentValidated=null;contact?.clear();return {status:'HOLD_CURRENT_TERRAIN'",
             "currentValidated=null;woodland?.clear();contact?.clear();return {status:'HOLD_CURRENT_TERRAIN'")
    return s

def transform_forest_floor(s):
    # Cache only a successful fully validated raster and packed authority
    # check. Matching validated q identity originates from immutable native
    # digest + exact three fog strings in terrain.update(). All other
    # dependencies of computeCurrentWoodlandFloor are compared as exact
    # current wire contents. No model/pose/authority inference or hash
    # collision; no old texture retained on failure.
    s=once(s,'const coverage=tex(cap*F,false);\n function clear(){coverage.image.data.fill(0);coverage.needsUpdate=true;}\n return{photo,coverage,clear,update(s,q,w){clear();try{const a=computeCurrentWoodlandFloor(s,q,w);',
    '''const coverage=tex(cap*F,false);
 let prior=null,hits=0,computes=0,occupied=false;
 function clear(){prior=null;if(occupied){coverage.image.data.fill(0);coverage.needsUpdate=true;occupied=false;}}
 return{photo,coverage,clear,update(s,q,w){try{
  const t=s?.terrain;
  // q is closure-private validated bytes, never exposed as writable state.
  // Only exact successful source keys may avoid repeated 336-square
  // raster/alpha validation and GPU upload on an unchanged static floor.
  const eligible=s?.active===true&&q&&typeof s.terrain_art_digest==='string'&&Object.isFrozen(s.terrain_art_current)&&
   s.lineage===3&&s.seat===0&&t?.hex===false&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-m)<1e-6&&
   typeof t.current_b64==='string'&&typeof t.explored_b64==='string'&&typeof t.known_terrain_b64==='string'&&
   w?.status==='PRIVATE_CURRENT_WOODS'&&Array.isArray(w.rendered)&&Array.isArray(w.held)&&!w.held.length&&!w.canopyBudgetFallback?.length&&
   s.stock_art_current?.schema==='vc-r188-current-stock-art/1'&&Array.isArray(s.stock_art_current.rows)&&Array.isArray(s.stocks);
  const fog=eligible?[t.current_b64,t.explored_b64,t.known_terrain_b64]:null;
  const exact=eligible?JSON.stringify([s.stock_art_current.rows,s.stocks.filter(x=>x.kind===1),w.rendered]):null;
  if(exact!==null&&prior?.session===s.session&&prior.q===q&&prior.exact===exact&&fog.every((v,i)=>v===prior.fog[i])){
   hits++;return {...prior.proof,actualR11StaticWoodlandFloorCache:{exactAuthorityInputsReused:true,actualRasterComputes:computes,actualExactCacheHits:hits,actualRgbaUpload:false}};
  }
  clear();const a=computeCurrentWoodlandFloor(s,q,w);computes++;''')
    s=once(s,"coverage.image.data.set(a.coverage);coverage.needsUpdate=true;return {...a.proof,actualPackedNearestSupport:true,actualSingleCoverageBinding:true};}catch(e){return{status:'HOLD_CURRENT_WOODLAND_FLOOR'",
    '''coverage.image.data.set(a.coverage);coverage.needsUpdate=true;occupied=true;
  const proof={...a.proof,actualPackedNearestSupport:true,actualSingleCoverageBinding:true};
  if(exact!==null)prior={session:s.session,q,exact,fog,proof};
  return {...proof,actualR11StaticWoodlandFloorCache:{exactAuthorityInputsReused:false,actualRasterComputes:computes,actualExactCacheHits:hits,actualRgbaUpload:true}};}catch(e){clear();return{status:'HOLD_CURRENT_WOODLAND_FLOOR' ''')
    # Whitespace harmless; preserve exact status shape.
    return s

def woods(s):
    s=once(s,'let session=null,seq=0,last={rendered:[],held:[]};const clear=()=>{for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};',
    '''let session=null,seq=0,last={rendered:[],held:[]},prior=null,rebatches=0,hits=0;
 const clear=()=>{prior=null;for(const t of proto.values())for(const o of t.pieces)o.instance.count=0;};''')
    s=once(s,"if(s.sequence<=seq)return last;seq=s.sequence;clear();const rendered=[]",
    '''if(s.sequence<=seq)return last;seq=s.sequence;
 // Only static trees. Exact camera, finite stock identity/quantity/mask,
 // and bridge-validated fog must all match; cannot reuse a hidden/depleted
 // grove or a culling decision from another camera/session.
 const t=s.terrain,eligible=typeof t.current_b64==='string'&&typeof t.explored_b64==='string'&&typeof t.known_terrain_b64==='string'&&Array.isArray(s.stocks);
 const exact=eligible?JSON.stringify([a.rows,s.stocks.filter(x=>x.kind===1),s.view,t.cell_m]):null,
  fog=eligible?[t.current_b64,t.explored_b64,t.known_terrain_b64]:null;
 if(exact!==null&&prior?.exact===exact&&fog.every((v,i)=>v===prior.fog[i])){
  hits++;last={...last,actualR11StaticWoodsCache:{exactAuthorityInputsReused:true,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:false}};return last;
 }
 clear();rebatches++;const rendered=[]''')
    s=once(s,"global_lighting_unchanged:true,visual_admission:false},public:false};return last;},dispose()",
    '''global_lighting_unchanged:true,visual_admission:false},public:false,
 actualR11StaticWoodsCache:{exactAuthorityInputsReused:false,actualRebatches:rebatches,actualExactCacheHits:hits,actualMatrixUpload:true}};
 if(exact!==null&&last.status==='PRIVATE_CURRENT_WOODS'&&!last.held.length&&!last.canopyBudgetFallback?.length)prior={exact,fog};
 return last;},dispose()''')
    return s

def transform_scene(s):
    s=once(s,'./compatibility-r5-mature-woods-host-r6.mjs','./compatibility-r11-woods-throughput.mjs')
    s=once(s,'let terrainInfo=null,firstSyncMeasured=false;',
    '''let terrainInfo=null,firstSyncMeasured=false;
 // Lightweight cumulative telemetry, one clock sample per major stage.
 // Counts actual accepted snapshots/renderer submissions only (not FPS
 // estimates or inferred native speed). Session reset never changes game.
 let r11Perf=null;
 function r11Record(s,t0,tArt,tEntities,tFinish,tRender){
  if(!r11Perf||r11Perf.session!==s.session)r11Perf={session:s.session,firstWall:t0,firstTick:s.tick,firstSequence:s.sequence,syncs:0,frames:0,cpuArt:0,cpuEntities:0,cpuTail:0,renderWall:0,frameWall:0};
  const p=r11Perf;p.syncs++;p.cpuArt+=tArt-t0;p.cpuEntities+=tEntities-tArt;p.cpuTail+=tFinish-tEntities;p.renderWall+=tRender-tFinish;
  const elapsed=tRender-p.firstWall,avg=x=>Math.round(x/p.syncs*100)/100;
  return {actualAcceptedNativeSnapshots:p.syncs,actualAdditionalRenderFrames:p.frames,actualFirstNativeTick:p.firstTick,actualLastNativeTick:s.tick,actualFirstNativeSequence:p.firstSequence,actualLastNativeSequence:s.sequence,
   actualElapsedWallMs:Math.round(elapsed),actualTickDelta:s.tick-p.firstTick,actualNativeTicksPerWallSecond:elapsed>0?Math.round((s.tick-p.firstTick)*100000/elapsed)/100:0,
   actualMeanSyncPrepareArtMs:avg(p.cpuArt),actualMeanSyncEntitiesMs:avg(p.cpuEntities),actualMeanSyncTailMs:avg(p.cpuTail),actualMeanSyncRenderCallMs:avg(p.renderWall),actualMeanAdditionalFrameMs:p.frames?Math.round(p.frameWall/p.frames*100)/100:0};
 }''')
    s=once(s,'const firstSyncStart=firstSyncMeasured?null:performance.now();','const r11Start=performance.now(),firstSyncStart=firstSyncMeasured?null:r11Start;')
    s=once(s,'const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);','const r11ArtDone=performance.now();\n  const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);')
    s=once(s,'for(const id of [...live.keys()])if(!current.has(id))discard(id);\n  const contact=', 'for(const id of [...live.keys()])if(!current.has(id))discard(id);\n  const r11EntitiesDone=performance.now();\n  const contact=')
    s=once(s,'const firstSubmitStart=firstSyncStart===null?null:performance.now();\n  renderer.info.reset();renderer.render(scene,cam);',
    '''const r11Submit=performance.now(),firstSubmitStart=firstSyncStart===null?null:r11Submit;
  renderer.info.reset();renderer.render(scene,cam);
  const r11Throughput=r11Record(s,r11Start,r11ArtDone,r11EntitiesDone,r11Submit,performance.now());''')
    s=once(s,'lastEvidence={actualR3StorehouseSource:', 'lastEvidence={actualR11Throughput:{...r11Throughput,actualStaticWoodsCache:woodsArt?.actualR11StaticWoodsCache??null,actualStaticFloorCache:woodlandFloor?.actualR11StaticWoodlandFloorCache??null},actualR3StorehouseSource:')
    s=once(s,'if(!activeScope||!lastEvidence)return null;const dt=lastFrameTime?', 'if(!activeScope||!lastEvidence)return null;const r11FrameStart=performance.now();const dt=lastFrameTime?')
    s=once(s,'renderer.info.reset();renderer.render(scene,cam);const nativeRidgeArt=ridge?.evidence()', 'renderer.info.reset();renderer.render(scene,cam);if(r11Perf){r11Perf.frames++;r11Perf.frameWall+=performance.now()-r11FrameStart;}const nativeRidgeArt=ridge?.evidence()')
    return s

def transform_integrate(s): return s

def transform_launch(s):
    return s.replace('actual-r10-startup-stage','actual-r11-startup-stage')

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-r11-woods-throughput.mjs':woods((p/'compatibility-r5-mature-woods-host-r6.mjs').read_text()).encode()}
