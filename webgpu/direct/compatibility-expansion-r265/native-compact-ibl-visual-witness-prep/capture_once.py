#!/usr/bin/env python3
"""One actual R262 private 960x540 native IBL compositor capture; compact exact current packet and real GL witness; no fallback or second touch."""
import argparse,base64,hashlib,importlib.util,json,math,os,pathlib,re,tempfile,threading,time
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent;W=D.parent
PINS=__import__('json').loads((D/'frozen-pins.json').read_text()) if (D/'frozen-pins.json').is_file() else {};S=W/PINS.get('source_directory','missing-exact-current-source');OLD=W/'vc-r150-native-chainmail-ridge-browser-proof'
P=W/'vc-r150-chainmail-ridge-web-prep/capture_once.py';CAP=(960,540)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def get(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
need(sha(P)=='7fee58fc7a4f92d5108b93e07d956b156dbdb7c9cb54c48832fe6d892b5a7550','exact prior actual Web witness source')
spec=importlib.util.spec_from_file_location('r150_witness',P);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
h.RUN_CAP_SECONDS=420
VER=PINS.get('readback_version','R265');need(re.fullmatch(r'R[0-9]+',VER) is not None,'exact pinned current Web global version')
h.READ=h.READ.replace('R150',VER).replace('r150',VER.lower()).replace('observed:true,drawingBuffer:', 'observed:true,actualContextLost:gl.isContextLost(),drawingBuffer:').replace('actualGLTargetWitness:window.__r127GLWitness??null,touches:', 'actualGLTargetWitness:window.__r127GLWitness??null,actualCanvasBudget:window.ValleyCrownR161CanvasBudget?.()??null,touches:')
h.PASSIVE=h.PASSIVE.replace('R150',VER).replace('r150',VER.lower()).replace((P.parent/'webgl-actual-target-witness.js').read_text(),(D/'webgl-actual-target-witness.js').read_text())
h.PASSIVE=(D/'webgl-actual-cubemap-use-witness.js').read_text()+h.PASSIVE.replace('r127ObserveCurrentWebGL(gl);','r127ObserveCurrentWebGL(gl);r230ObserveNativeSky(gl);')
h.READ=h.READ.replace('touches:window.__nativeOnlyTouches', 'actualSkyGL:window.__r230SkyGL??null,actualCompactIBL:window.ValleyCrownR261NativeSkyReadback??null,route:window.ValleyCrownR222NativeRoute??null,touches:window.__nativeOnlyTouches')
h.GLUE_JS+=(D/'strict-compact-gate.js').read_text()+'\n'+(D/'ibl-gate.js').read_text()+'\n'
# Base strict host gate is unchanged. Re-run exact compact/native/GL gate
# on SAME-task clone too; never substitute stale full-art stamp.
_anchor='if(!end.all){'
need(h.WITNESS_JS.count(_anchor)==1,'exact prior atomic same-task clone anchor')
h.WITNESS_JS=h.WITNESS_JS.replace(_anchor,'''const compactEnd=opts.requireCompactIBL?actualNativeIBL(immutableData,opts.iblArgs):true;
  if(!end.all||!compactEnd){''')
h.WITNESS_JS=h.WITNESS_JS.replace("phase:'after_full_clone'","phase:'after_full_clone',actualCompactAfterClone:compactEnd")
h.WITNESS_JS=h.WITNESS_JS.replace("actualSameTaskReadAndGate:true,actualPollCount:","actualSameTaskReadAndGate:true,actualCompactAfterClone:compactEnd,actualPollCount:")
h.GLUE_JS+=r'''
function actualProgressiveTarget(q){
 const n=q.title?.r126_native_render_quality,st=n?.r174_progressive_startup,g=q.actualGLTargetWitness,d=n?.requested_internal_pixel_dimensions;
 if(JSON.stringify(n?.actual_canvas_backing)!=='[960,540]'||!n?.actual_canvas_budget_admitted||![1,1.05,1.15,1.25,1.30,1.40].some(x=>Number.isFinite(n?.actual_scale_property)&&Math.abs(n.actual_scale_property-x)<.0001)||Math.abs(n.actual_scale_property-n.auto_selected_scale)>.0001||!Array.isArray(d)||JSON.stringify(d)!==JSON.stringify([Math.round(960*n.auto_selected_scale),Math.round(540*n.auto_selected_scale)])||n.requested_internal_pixels!==d[0]*d[1]||d[0]*d[1]>1050000||d[0]>1440||d[1]>1440||st?.schema!=='vc-r174-native-staged-quality/1'||st.actual_gpu_completion_verified!==false||st.physical_phone_verified!==false||String(st.actual_current_model_id)!==String(native(q)?.presentation_lease?.offer?.model_instance)||!Number.isFinite(st.actual_stage_cap)||!d||n.actual_scale_property>st.actual_stage_cap+.0001||!g?.actualDrawTargetObserved)return false;
 const draw=g.actualLatestByDimensions?.[d.join('x')];if(!draw||JSON.stringify(draw.dimensions)!==JSON.stringify(d)||!Number.isFinite(draw.drawBrowserMs)||performance.now()-draw.drawBrowserMs<0||performance.now()-draw.drawBrowserMs>1500)return false;
 if(draw.kind==='actual_default_framebuffer'){if(d[0]!==960||d[1]!==540)return false;}
 else if(!g.actualAllocations?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d))||!g.actualFramebufferAttachments?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d)))return false;
 q.actualProgressiveTarget={dimensions:d,actualDraw:draw,actualNativeStage:st,actualGpuCompletionMeasured:false};return true;
}
function exactWorldCameraAtActualAspect(view,prior){
 if(!view||!prior||Object.keys(view).length!==Object.keys(prior).length)return false;
 const r=view.logical_rect,p=prior.logical_rect;
 if(!Array.isArray(r)||r.length!==4||r[0]!==0||r[1]!==0||!Number.isFinite(r[2])||!Number.isFinite(r[3])||r[2]<=0||r[3]<=0||Math.abs(r[2]/r[3]-16/9)>.00001)return false;
 if(!Array.isArray(p)||p.length!==4||Math.abs(p[2]/p[3]-16/9)>.00001)return false;
 return Object.keys(prior).filter(k=>k!=='logical_rect').every(k=>JSON.stringify(view[k])===JSON.stringify(prior[k]));
}
function currentValidNativeCamera(view){
 if(!view||!Array.isArray(view.logical_rect)||view.logical_rect.length!==4||!view.logical_rect.every(Number.isFinite)||view.logical_rect[2]<=0||view.logical_rect[3]<=0)return false;
 return Number.isFinite(view.orthographic_size)&&view.orthographic_size>0&&Array.isArray(view.focus)&&view.focus.length===3&&view.focus.every(Number.isFinite)&&Array.isArray(view.position)&&view.position.length===3&&view.position.every(Number.isFinite)&&Array.isArray(view.basis)&&view.basis.length===3&&view.basis.every(r=>Array.isArray(r)&&r.length===3&&r.every(Number.isFinite));
}
function actualBaseOpening(q,args){
 const n=q.readback?.native,c=q.nativeCanvas,g=q.actualGLTargetWitness,a=q.readback?.actualPackAdoption,b=q.actualCanvasBudget,now=performance.now();
 const drawAge=Number.isFinite(g?.actualAnyLastDrawBrowserMs)?now-g.actualAnyLastDrawBrowserMs:null;
 // Exact fresh host/session/backing still checked by the separate strict
 // witness. Responsive world-camera match and optional target allocation
 // are observations, never a false blocker of a genuine current base image.
 const gates={
  nativeActive:n?.active===true,nativePositiveTick:Number.isSafeInteger(n?.tick)&&n.tick>=1,nativeModelIdentity:typeof n?.presentation_lease?.offer?.model_instance==='string'&&n.presentation_lease.offer.model_instance.length>0,
  actualPositiveLivingOwnActor:n?.actors?.some(x=>x.seat===0&&x.hp>0)===true,actualLivingOwnKeep:n?.keeps?.some(x=>x.id===0&&x.team===0&&x.alive===true)===true,nativeCameraFinite:currentValidNativeCamera(n?.view),
  canvasOpaque:c?.opacity==='1',actualWebGLContext:c?.actualWebGLContext?.observed===true,actualWebGLContextNotLost:c?.actualWebGLContext?.actualContextLost===false,
  drawingBufferExact:JSON.stringify(c?.actualWebGLContext?.drawingBuffer)==='[960,540]',physicalCssAndBackExact:c?.width===960&&c?.height===540&&JSON.stringify(c?.rect)==='[0,0,960,540]',
  actualPositiveDrawObserved:Number.isSafeInteger(g?.actualAnyDrawCount)&&g.actualAnyDrawCount>0,actualPositiveDrawAge:drawAge!==null&&drawAge>=0&&drawAge<=1500,
  packAdoptedSchema:a?.schema==='vc-r179-exclusive-verified-mainpack/1',packExactAlias:a?.actualSameBackingBuffer===true,packExternalRefDropped:a?.actualExternalRefDropped===true,packNoPreloadQueue:a?.actualPackPreloadQueueUsed===false,packWasmVerifiedFirst:a?.actualWasmVerifiedBeforePack===true,packNoRSSClaim:a?.actualHeapOrRSSMeasured===false,packExactBytes:a?.actualBytes===args.packBytes,packExactPath:a?.actualPath===args.packPath
 };
 const optional={
  exactPriorWorldCamera:exactWorldCameraAtActualAspect(n?.view,args.view),
  actualLogicalAspect:Array.isArray(n?.view?.logical_rect)?n.view.logical_rect[2]/n.view.logical_rect[3]:null,
  budgetSchema:b?.schema==='vc-r161-native-canvas-budget/1',budgetResizePolicy:b?.engineCanvasResizePolicy===0,budgetActualBacking:JSON.stringify(b?.actualCanvas)==='[960,540]',budgetActualCss:JSON.stringify(b?.actualCssRect)==='[960,540]',budgetDpr:b?.devicePixelRatio===1,budgetPixelCap:b?.cap?.pixels===1000000,budgetAxisWidth:b?.cap?.width===1440,budgetAxisHeight:b?.cap?.height===1440,budgetMaxDeviceRatio:b?.cap?.maxDeviceRatio===2,budgetRequestExact:b?.requested?.width===960&&b?.requested?.height===540,budgetNoPendingResize:b?.pendingResize===false,
  knownRenderTargetDraw:g?.actualDrawTargetObserved===true,knownRenderTargetAge:Number.isFinite(g?.actualLastTargetDrawBrowserMs)?now-g.actualLastTargetDrawBrowserMs:null,emptyNativeSelection:n?.hud?.selected?.length===0,noNativePending:n?.hud?.pending===''
 };
 const ok=Object.values(gates).every(x=>x===true),key=args.settle?.key??'initial_or_post';
 const old=window.__vcR197BasePredicateDiagnostic,prev=old?.phaseKey===key?old:null;
 const counts={...(prev?.failedGateCounts??{})};for(const k of Object.keys(gates))if(gates[k]!==true)counts[k]=(counts[k]??0)+1;
 const row={requiredGates:gates,optionalObservations:optional,allRequired:ok,actualNativeTick:n?.tick??null,actualNativeSession:n?.session??null,actualNativeModel:n?.presentation_lease?.offer?.model_instance??null,actualCurrentCamera:n?.view??null,actualCanvas:c??null,actualCanvasBudget:b??null,actualPositiveDrawCount:g?.actualAnyDrawCount??null,actualPositiveDrawAgeMs:drawAge,actualPositiveDrawMethod:g?.actualAnyLastDrawMethod??null,actualPositiveDrawFramebufferDefault:g?.actualAnyLastDrawFramebufferDefault??null,actualPositiveDrawKnownDimensions:g?.actualAnyLastDrawKnownDimensions??null,browserMs:now};
 window.__vcR197BasePredicateDiagnostic={phaseKey:key,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last:row};
 if(!ok)return false;
 q.actualBaseNativeFrame={actualPositiveDrawCount:g.actualAnyDrawCount,actualDraw:{method:g.actualAnyLastDrawMethod,framebufferDefault:g.actualAnyLastDrawFramebufferDefault,knownDimensions:g.actualAnyLastDrawKnownDimensions},actualLastDrawMs:g.actualAnyLastDrawBrowserMs,actualGpuCompletionMeasured:false,actualModel:n.presentation_lease.offer.model_instance,actualNativeTick:n.tick,actualBasePredicate:row};
 return true;
}
function optionalMaterialObservations(q,args){
 const n=q.title,r=n?.native_lead_roof,o=n?.native_original_ore_detail,e=n?.native_environment,p=n?.native_original_cobblestone;
 const stamp=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[960,540]});
 const mark=(flag,observed)=>({qualified:stamp.all&&flag===true,reason:!stamp.all?'optional_current_art_stamp_not_qualified':flag===true?'actual_current_source_gate_pass':'specific_current_source_gate_not_qualified',observed:observed??null});
 const report={actualOptionalArtStamp:stamp};
 report.slateRoof=mark(!(r?.schema!=='vc-r194-native-pitched-slate-original-mesh-private/1'||!r.actual_bound||r.actual_surface_finish!=='cc0_roof_slates_02'||r.triangles!==94||JSON.stringify(r.actual_diffuse_normal_arm_dims)!=='[2048,1024,1024]'||r.source_photo_sha256!=='5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4'||!r.actual_exact_surface_positions_normals_colors_retained||!r.actual_original_query_retained||!r.actual_original_mesh_retained_for_restore||!r.actual_same_original_imported_mesh||!r.actual_same_original_shadow_mesh||!r.actual_projected_uv_shader_bound||r.actual_render_mesh_rebuilt!==false||r.error),r);
  const ore=o?.actual_current_ore_rows?.filter(x=>x.id===2&&x.kind===2&&x.owner===0&&x.left>0&&x.same_actual_mesh&&x.actual_triangles===2040&&x.original_query_pose_retained&&x.original_fallback_retained&&x.actual_native_current_mask?.length>0&&x.actual_diffuse_pixels===2048&&x.actual_normal_pixels===1024&&x.actual_arm_pixels===1024&&x.source_glb_sha256==='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'&&x.source_pins?.diff?.sha==='90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3'&&x.source_pins?.normal?.sha==='0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa'&&x.source_pins?.arm?.sha==='c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87'&&x.actual_r151_material_properties?.profile==='vc-r151-native-weathered-mineral-rock-private/1'&&x.actual_r151_material_properties.actually_bound&&x.actual_crop_witness?.actual_projected_visual_in_viewport&&x.actual_crop_witness?.actual_projected_visual_hud_clear&&native(q).stocks?.some(z=>z.id===2&&z.owner===0&&z.left>0&&z.kind===2))??[];
 report.ore=mark(ore.length===1&&!o?.error&&o?.public_quality_admitted===false,ore.length===1?ore[0]:o);
 if(report.ore.qualified)q.actualCurrentOre=ore[0];
 const forest=[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.actual_r149_mature_composition_bound===true&&g.actual_top_source_alpha_preserved===true&&g.actual_tiny_mip_coverage_derivative_bound===true&&g.source_color_grade_alpha_preserved===false&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_materials_bound===true&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_rows?.length===3))&&e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.r149_woodland_composition?.schema==='vc-r149-native-authored-mature-crown-composition-private/1'&&e.r149_woodland_composition.actual_current_complete_groves>=2&&e.r149_woodland_composition.actual_added_triangles_per_grove===0&&e.r149_woodland_composition.new_texture_bytes===0;
 report.forest=mark(forest,{actual_current_groves:e?.actual_current_groves,actual_staged_work:e?.forest_staged_work,composition:e?.r149_woodland_composition});
 const ground=e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.ground_photo_response_profile==='vc-r130-authentic-biome-material-footprint/1'&&e?.actual_normal_maps_bound&&n.native_hd?.native_ground_actual_bound&&JSON.stringify(n.native_hd?.ground_source_pixels)==='[2048,2048]'&&JSON.stringify(n.native_hd?.ground_source_sha256)===JSON.stringify(['8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'])&&JSON.stringify(e?.normal_source_sha256)===JSON.stringify(['df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'])&&JSON.stringify(e?.normal_source_pixels)==='[2048,2048]';
 report.ground=mark(ground,{source:n?.native_hd,composition:e?.ground_composition_profile,boundary:e?.ground_boundary_profile,photo:e?.ground_photo_response_profile,normal_source_sha256:e?.normal_source_sha256,normal_source_pixels:e?.normal_source_pixels});
 report.lighting=mark(actualLightingGate(q),n?.r130_native_lighting);
 const h=n?.native_armored_spear_private?.native_helmet_semantic_source;
 report.helmetLoadCadence={qualified:false,reason:'current_source_stage_cadence_observation_only',observed:n?.native_armored_spear_private?.r195_native_stage_cadence??null};
 report.helmet=mark(h?.schema==='vc-r170-private-authored-helmet/1'&&h.actual_current_bound&&h.actual_role_triangles===1840&&JSON.stringify(h.actual_2k_original_color_normal_rough_metal_pixels)==='[2048,2048,2048,2048]'&&h.actual_original_uv0_unchanged&&h.actual_current_prior_four_other_role_materials_direct_identity&&h.full_body_hd_claim===false&&!h.error,h);
 report.berry=mark(false,n?.native_current_satellite_berry);report.berry.reason='optional_source_readback_only_no_exact_raster_gate';
 const meadow=n?.native_current_meadow_understory;
 report.meadow=mark(meadow?.schema==='vc-r178-native-authored-meadow-understory-private/1'&&Number.isSafeInteger(meadow.actual_current_cluster_count)&&meadow.actual_current_cluster_count>0&&meadow.actual_current_cluster_count<=24&&meadow.actual_current_cluster_centers?.length===meadow.actual_current_cluster_count&&meadow.actual_current_only_legal_authority===true&&meadow.authored_triangles_per_cluster===384&&meadow.max_clusters===24&&meadow.max_triangles===9216&&JSON.stringify(meadow.source_maps_dimensions)==='[512,512]'&&meadow.actual_source_maps_bound===true&&meadow.actual_original_source_no_upscale===true&&meadow.new_stock_or_navigation_geometry===false&&meadow.actual_gpu_raster_verified===false&&!meadow.error,meadow);
 report.barracksPortal={qualified:false,reason:'optional_current_portal_source_readback_only_no_paid_barracks_built_in_this_opening',observed:n?.native_barracks_entry_portal??null};
 report.directRally={qualified:false,reason:'source_readback_only_no_paid_command_repeated',observed:n?.native_contextual_direct_rally??null};
 const field=n?.r126_native_field_skin,rail=field?.r191_native_instrument_strip;
 report.hud=mark(n?.native_hud?.actual_mounted&&!n?.native_hud?.actual_geometry_hold&&n?.native_hud?.actual_native_command_identity_retained===true&&currentStableTrace(q)&&field?.actual_mounted&&field.actual_map_original&&field.actual_commands_original&&rail?.schema==='vc-r191-native-tactical-instrument-rail/1'&&rail.actual_rail_noninteractive&&rail.actual_group_rects?.length>0&&rail.actual_roster_visible&&rail.actual_worker_portrait_source==='res://ui/portraits/r93/villager.png'&&JSON.stringify(rail.actual_worker_portrait_dimensions)==='[512,512]',{native:n?.native_hud,field,rail});
 const worker=n?.native_worker_detail,workerRows=worker?.current_onscreen_worker_rows?.filter(x=>native(q).actors?.some(a=>a.id===x.id&&a.seat===0&&a.kind==='worker'&&a.hp>0)&&x.same_native_skin_animation_and_body_transform&&x.r193_actual_current_wool?.length===2&&x.r193_actual_current_wool.every(y=>['Wool_Green','Wool_Cream'].includes(y.role)&&y.triangles===(y.role==='Wool_Green'?1304:4828)&&JSON.stringify(y.actual_original_2k_color_normal_rough_pixels)==='[2048,2048,2048]'&&y.actual_original_role_source_uv_tangent&&y.actual_same_native_body_skin_work_anim_tools))??[];
 report.workerWool=mark(worker?.schema==='vc-r83-native-worker-detail/1'&&worker.r193_enabled===true&&worker.r193_min_projected_height===18&&!worker.r193_source_error&&workerRows.length>0,{actual_matching_worker_rows:workerRows,raw_worker_readback:worker});
 const tier=actualProgressiveTarget(q);report.adaptive=mark(tier,{quality:n?.r126_native_render_quality,target:q.actualProgressiveTarget??null});
 // Optional source gate failures must never suppress an otherwise genuine opening.
 q.actualOptionalMaterials=report;return true;
}

function settledCurrentVisual(q,args){
 if(!args.settle)return true;
 const now=performance.now(),n=native(q),o=q.actualOptionalMaterials??{},fresh=o.actualOptionalArtStamp?.all===true;
 const staged=o.forest?.observed?.actual_staged_work,phase=staged?.phase??null;
 const ready=fresh&&phase==='ready'&&n.tick>=40;
 const names=['slateRoof','ore','forest','ground','lighting','helmet','workerWool','meadow','hud','adaptive'];
 const flags=Object.fromEntries(names.map(k=>[k,o[k]?.qualified===true]));
 const tier=flags.adaptive?q.actualProgressiveTarget?.dimensions??null:null;
 let t=window.__vcR182MatureObservation;
 if(!t||t.key!==args.settle.key)t={key:args.settle.key,firstReadyMs:null,rows:[],polls:0};
 t.polls++;
 if(ready&&t.firstReadyMs===null)t.firstReadyMs=now;
 if(!ready)t.firstReadyMs=null; // must be a continuously current mature phase
 const row={browserMs:now,nativeTick:n.tick,actualCurrentArtFresh:fresh,forestPhase:phase,forestTraceOperations:staged?.actual_trace?.slice(-3).map(x=>({operation:x.operation,completed:x.completed}))??[],flags,actualTier:tier};
 const prior=t.rows[t.rows.length-1];
 if(!prior||JSON.stringify([prior.actualCurrentArtFresh,prior.forestPhase,prior.flags,prior.actualTier])!==JSON.stringify([fresh,phase,flags,tier])||now-prior.browserMs>=8000){
  if(t.rows.length<120)t.rows.push(row);else t.rows[t.rows.length-1]=row;
 }
 window.__vcR182MatureObservation=t;
 const salient=flags.slateRoof&&flags.ore&&flags.forest;
 // Forest settled + current role source evidence may allow early capture.
 // Other roles/high tier are optional; give bounded natural grace only.
 const reason=now>=args.settle.deadlineBrowserMs?'bounded_deadline_current_base':ready&&salient?'settled_forest_and_salient_roles':ready&&t.firstReadyMs!==null&&now-t.firstReadyMs>=10000?'settled_forest_grace_elapsed':null;
 if(!reason)return false;
 q.actualMatureSelection={reason,actualBrowserMs:now,actualNativeTick:n.tick,initialNativeTick:args.settle.initialTick,actualNaturalObservationOnly:true,actualNoSimulationOrInputMutations:true,actualForestPhase:phase,actualCurrentArtFresh:fresh,actualRoleFlags:flags,actualSettledSinceMs:t.firstReadyMs,actualObservedTier:tier,actualPolls:t.polls,actualTransitions:t.rows};return true;
}

'''
def wait_base(run,label,args,cap):
 ident=h.value_js(run.ident);arg=h.value_js(args)
 expr="()=>{"+h.WITNESS_JS+"\n"+h.GLUE_JS+";const cfg="+arg+",expected="+ident+";const gate=q=>{const n=q.readback?.native;if(!n||(expected!==null&&(n.session!==expected[0]||n.presentation_lease?.offer?.model_instance!==expected[1])))return false;if(!actualBaseOpening(q,cfg))return false;if(cfg.requireIBL&&!actualNativeIBL(q,cfg))return false;try{const art=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[960,540]});if(art.all)optionalMaterialObservations(q,cfg);else q.actualOptionalMaterials={actualOptionalArtStamp:art,actualNoFullArtClaim:true};}catch(e){q.actualOptionalMaterials={observation_error:String(e).slice(0,300)};}return true;};return captureOneAtomicCurrentNativeSample("+h.READ+",gate,{requireArtStamp:false,requireCompactIBL:!!cfg.requireIBL,iblArgs:cfg,targetBacking:[960,540],phaseLabel:"+h.value_js(label)+"});}"
 try:
  obj=run.page.wait_for_function(expr,timeout=run.remain(cap),polling=700).json_value()
  need(obj['actualWitness']['all'] and obj['actualWitness']['actualSameTaskReadAndGate'],'strict current native-only base frame sample');need(not args.get('requireIBL') or obj['actualWitness'].get('actualCompactAfterClone') is True,'strict compact/native/GL gate survives same-task clone');obj['actualWitness']['predicate_scope']='native_current_compact_ibl_not_optional_materials' if args.get('requireIBL') else 'native_base_opening_not_optional_materials'
  q=obj['q'];run.r['last_atomic_witness']=obj;run.persist()
  if run.ident is not None:need(h.identity(q)==run.ident,'same native current identity')
  run.checkpoint(label,tick=h.tick(q),native_session=h.identity(q),witness=obj['actualWitness'])
  return q
 except Exception:
  try:run.r['last_failed_witness_diagnostic']=run.page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
  except Exception:pass
  try:run.r['actual_base_predicate_diagnostic']=run.page.evaluate("()=>window.__vcR197BasePredicateDiagnostic??null")
  except Exception:pass
  try:run.r['actual_ibl_last_diagnostic']=run.page.evaluate("()=>window.__vcR230IBLDiagnostic??{actualSkyGL:window.__r230SkyGL??null}")
  except Exception:pass
  run.r['blocked_phase']=label;run.persist();raise
def world_camera_equal(a,b):
 try:return set(a)==set(b) and all(a[k]==b[k] for k in b if k!='logical_rect') and all(v['logical_rect'][:2]==[0,0] and abs(v['logical_rect'][2]/v['logical_rect'][3]-16/9)<.00001 for v in (a,b))
 except (KeyError,ZeroDivisionError,TypeError):return False
def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args();st=a.stage.resolve()
 rp=st/'stage-receipt.json';r=get(rp);need(sha(rp)==PINS['actual_stage_sha256'] and r['schema']==PINS['stage_schema'] and r['native_only_private'] and not r['public'] and r.get('native_export_reused',False)==PINS['native_export_reused'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and r['actual_prior_stage_sha256']==PINS['prior_stage_sha256'] and r['actual_current_source_receipt_sha256']==PINS['source_receipt_sha256'] and r['actual_current_import_receipt_sha256']==PINS['import_receipt_sha256'] and r['transport_patch_sha256']==PINS['transport_patch_sha256']=='9156af9782c3eb0ecbfae46fa71c526bcf7ff650aaa07d45ba272ac20b51450f' and r['actual_prior_r180_adoption_proof_sha256']=='7a535564ef0fc95a796e88591debc6a297fd4786003558fe813afa15ac14ce2a' and r['actual_current_source_receipt_sha256']==PINS['source_receipt_sha256'] and r['actual_current_import_receipt_sha256']==PINS['import_receipt_sha256'] and r['actual_private_engine_glue_sha256']==PINS['adopted_engine_js_sha256'] and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven'],'exact distinct private adopted stage')
 need(sha(W/'vc-r260-native-ibl-extended-browser-proof/receipt.json')=='08e437f1bdc14b5fceebef1a2db6ded4900ee078539eef8e6d87d74e68a40b98','distinct R260 actual prior HOLD; no same-source rerun')
 ex=W/PINS['actual_export_directory']/'export-receipt.json';e=get(ex)
 need(sha(ex)==r['actual_export_sha256']==PINS['actual_export_sha256'] and e['actual_export'] and e['source_receipt_sha256']==sha(S/PINS['source_receipt_name'])==PINS['source_receipt_sha256'] and e['actual_import_receipt_sha256']==sha(S/'actual-import-receipt.json')==PINS['import_receipt_sha256'],'exact actual corrected source/import/export')
 files=r['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'exact closed stage')
 for k,v in files.items():
  f=st/k;need(not f.is_symlink() and f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'actual exact staged '+k)
 mf=st/'native-only-manifest.json';m=get(mf);flags=PINS['private_user_args'];need(flags.count('--r220-native-static-sky-ibl-private')==1 and flags.count('--r252-native-sky-loading-private')==1 and flags.count('--r255-native-sky-extended-loading-private')==1 and '--r210-native-msaa2-private' not in flags and '--r126-native-quality-private' in flags and '--r161-native-clarity-private' in flags,'exact separate native IBL opt-in, no MSAA mode')
 need(sha(mf)==r['manifest_sha256'] and m['schema']==PINS['manifest_schema'] and m['private_user_args']==flags and m['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and m['engine_glue']['sha256']==PINS['adopted_engine_js_sha256'] and m['pack']['sha256']==r['pack_sha256']==e['pack_sha256']==PINS['actual_pack_sha256'] and m['native_art_proof_sha256']==PINS['actual_native_proof_sha256'],'exact pack/manifest/private flags/native route proof')
 boot=re.sub(r'\s+','',(st/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])'
 need(sha(st/'runtime/r161-canvas-budget.mjs')=='99d2f6d1af1efbf50d8b9b44ef03fbc3064f16e54a4e545aab963c001c3ba454' and guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]") and 'budget=mountNativeCanvasBudget(canvas);conste=newEngine({...cfg,canvasResizePolicy:0})' in boot and "constadopted=e.copyToFS(p.path,pack,{schema:'vc-r179-exclusive-verified-mainpack/1',bytes:p.bytes,sha256:p.sha256})" in boot and 'e.preloadFile(pack,p.path)' not in boot and 'pack=null;' in boot and 'actualExternalRefDropped:true' in boot and 'actualPackPreloadQueueUsed:false' in boot and sha(st/(m['stem']+'.js'))==PINS['adopted_engine_js_sha256'],'exact actual official capped boot before Engine')
 prior=get(OLD/'receipt.json');oldimg=OLD/prior['screenshot']['path'];need(sha(OLD/'receipt.json')=='c49ff6fc66a40c6e773951d065df8a2f16207a294c1aa00041fc522cef0061b3' and prior['screenshot']['qualified'] and sha(oldimg)=='cf2ebc0008437d5b36b52ca5d431b178208f4c118510df31b58fd995192b2bac','prior actual R150 opening')
 prior_view=prior['opening_capture_pre']['readback']['native']['view'];need(prior_view==prior['opening_capture_post']['readback']['native']['view'],'prior exact matched camera')
 recent_receipt=W/'vc-r180-native-base-opening-browser-proof/receipt.json';recent=get(recent_receipt);recent_img=recent_receipt.parent/recent['screenshot']['path']
 need(sha(recent_receipt)=='7a535564ef0fc95a796e88591debc6a297fd4786003558fe813afa15ac14ce2a' and recent['screenshot']['qualified'] and sha(recent_img)=='c25f05671bda2d06faf48b4fe4b1fa58cd58da1d554c7a4eac651b912e568b19' and recent['opening_capture_pre']['readback']['native']['view']==recent['opening_capture_post']['readback']['native']['view']==prior_view,'recent genuine R180 early-stage before same camera')
 mature_receipt=W/'vc-r188-native-mature-opening-browser-proof/receipt.json';mature=get(mature_receipt);mature_img=mature_receipt.parent/mature['screenshot']['path']
 need(sha(mature_receipt)==PINS['actual_prior_r188_mature_receipt_sha256'] and mature['screenshot']['qualified'] and mature['pass'] and mature['stage_sha256']=='ca1a19caef6a01bb6c054e480db73f41c476ba289e641eea978210863c739108' and mature['actual_pack_adoption']['actualSameBackingBuffer'] is True and mature['actual_pack_adoption']['actualExternalRefDropped'] is True and sha(mature_img)==PINS['actual_prior_r188_mature_image_sha256'] and world_camera_equal(mature['opening_capture_pre']['readback']['native']['view'],prior_view),'earlier actual R188 mature raster reference')
 a.out.mkdir(exist_ok=False);start=time.monotonic();result={'schema':'vc-r265-actual-r262-native-current-compact-extended-ibl-raster/1','actual_prior_R260_hold_receipt_sha256':'08e437f1bdc14b5fceebef1a2db6ded4900ee078539eef8e6d87d74e68a40b98','actual_prior_R260_retained_light_initial':True,'actual_prior_R260_raster':False,'actual_prior_R260_art_age_ms':3382,'actual_prior_R260_loading_ms':6923,'actual_compact_age_threshold_ms':1500,'actual_full_art_claim_requires_independent_current_gate':True,'actual_browser_run':True,'private':True,'public':False,'phone_verified':False,'actual_raster':False,'actual_visual_capture_pass':False,'native_opening_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':sha(rp),'pack_sha256':m['pack']['sha256'],'_started':start,'failure':None,'blocked_phase':None,'actual_prior_paid_and_scout_regression_not_repeated':True,'prior_R250_hold_receipt_sha256':'43dd904f25acee45ce931585ea78e99d580807fc3a9e16e2e33f98b523753b08','actual_R250_image_exists':False,'actual_prior_R254_hold_receipt_sha256':'d5cc2a1c91b0e22174fe542bd32c6d6a6a184f171457ce57eabdfd3b755d8ae0','actual_prior_R254_loading_ms':6136,'actual_prior_R254_retained_battle_sky':False,'actual_prior_R254_raster':False}
 def persist():save(a.out/'receipt.json',result)
 persist()
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*x,**k):super().__init__(*x,directory=str(st),**k)
  def ok(self):
   u=urlsplit(self.path);return not u.query and not u.fragment and not u.netloc and u.path.startswith('/') and u.path[1:] in files
  def do_GET(self):
   if not self.ok():self.send_error(404);return
   super().do_GET()
  def do_HEAD(self):
   if not self.ok():self.send_error(404);return
   super().do_HEAD()
  def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port)
 try:
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r197-visual-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':960,'height':540},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page();page.on('pageerror',lambda x:result['page_errors'].append(str(x)[:1000]));page.on('request',lambda x:result['requests'].append({'url':x.url,'method':x.method}));page.on('response',lambda x:result['responses'].append({'url':x.url,'status':x.status,'bytes':x.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console);cdp=ctx.new_cdp_session(page);run=h.Session(page,cdp,result,persist,start+420)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort());page.add_init_script(h.PASSIVE);page.goto(origin+'/'+r['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrown"+VER+"NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.some(b=>b.name==='NewSpacingFour')}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(h.READ);ad=q['readback'].get('actualPackAdoption') or {};need(ad.get('schema')=='vc-r179-exclusive-verified-mainpack/1' and ad.get('actualSameBackingBuffer') is True and ad.get('actualExternalRefDropped') is True and ad.get('actualPackPreloadQueueUsed') is False and ad.get('actualWasmVerifiedBeforePack') is True and ad.get('actualHeapOrRSSMeasured') is False and ad.get('actualBytes')==m['pack']['bytes'] and ad.get('actualPath')==m['pack']['path'],'actual exclusive pack adoption before native title touch');result['actual_pack_adoption_before_title']=ad;persist();t=q['title'];b=next(z for z in t['buttons'] if z['name']=='NewSpacingFour');c=q['nativeCanvas'];modes=t.get('r158_title_modes') or {};result['actual_title_modes']=modes;route=q.get('route') or {};rt=route.get('title_observation') or {};rows=route.get('buttons') or [];need(route.get('schema')=='vc-r222-private-native-duel-route/1' and route.get('state')=='hub' and route.get('current_count')==4 and route.get('web_admission')==[2,4] and route.get('native_canvas_only') is True and route.get('native_duel_command_host') is False and rt.get('schema')=='vc-r222-live-concrete-native-title/1' and rt.get('actual_expected_script')==rt.get('actual_observed_script')=='res://frontier_r122_cinematic_direct_title.gd' and all(rt.get(k) is True for k in ('actual_current_hub','actual_owner_bound','actual_real_button_callbacks','actual_selected_button_consistent','actual_live_safe_geometry','actual_no_input_or_authority_mutation')) and len(rows)==3 and {z.get('action') for z in rows}=={'mode_2','mode_4','start_selected'} and all(z.get('actual_exact_connected_callback') is True and z.get('pressed_connections')==1 for z in rows),'actual current original R222 native title callback and safe geometry');result['actual_current_route_title']=route
   need(c['rect']==[0,0,960,540] and [c['width'],c['height']]==[960,540] and modes.get('actual_router_attached') and modes.get('actual_router_admitted_modes')==[2,4] and modes.get('actual_selected_count')==4 and modes.get('actual_default_four') and not modes.get('actual_layout_hold') and modes.get('actual_primary_name')=='NewSpacingFour' and not modes.get('public_admission_changed') and t.get('r148_continue',{}).get('actual_enabled') is True,'actual Web native default4 and admitted 2/4 title with gated Continue')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual native primary title target')
   x,y,w,z=b['rect'];vw,vh=t['viewport'];xy=[(x+w/2)*960/vw,(y+z/2)*540/vh];need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title canvas hit')
   run.checkpoint('attempt_title',point=xy,actual_backing=c);run.direct_touch('title',xy,0)
   args={'view':prior_view,'packBytes':m['pack']['bytes'],'packPath':m['pack']['path']}
   opening=wait_base(run,'actual_current_native_base_opening_initial',args,cap=200000);run.ident=h.identity(opening);run.check_events('title',opening,0)
   result['initial_opening_actual']=opening;result['native_opening_pass']=True;result['actual_initial_base_predicate_diagnostic']=page.evaluate('()=>window.__vcR197BasePredicateDiagnostic??null');persist()
   settle_args={**args,'requireIBL':True}
   pre=wait_base(run,'actual_current_native_ibl_and_radiance_draw_before_capture',settle_args,cap=105000);result['actual_ibl_pre']=pre['actualNativeIBL'];need(pre['readback']['native']['view']==opening['readback']['native']['view'],'same actual initial native opening camera, no pan/zoom or later view substitution');need(pre['touches']==opening['touches'] and len(pre['touches'])==2,'only actual one title touch; no battle or loading input')
   result['opening_capture_pre']=pre;result['native_opening_pass']=True;result['actual_pack_adoption']=pre['readback']['actualPackAdoption']
   result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses']);need(result['actual_pack_transfer'],'actual exact native pack transferred');persist()
   img=a.out/'actual-r262-native-compact-ibl-opening-960x540.png';result['cdp_capture_attempted']=True;persist();run.remain();data=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True);need(data.startswith(b'\x89PNG\r\n\x1a\n'),'actual compositor PNG');img.write_bytes(data)
   with Image.open(img) as im:need(im.format=='PNG' and im.size==CAP,'actual compositor dimensions');im.verify()
   # Observe actual captured pixels only; no resize, enhancement or fabricated
   # frame. Reject effectively uniform compositor output as gameplay proof.
   with Image.open(img) as im:
    rgb=im.convert('RGB');sample=[rgb.getpixel((x,y)) for y in range(4,CAP[1],16) for x in range(4,CAP[0],16)];lumas=[(77*r+150*g+29*b)/256 for r,g,b in sample];result['actual_compositor_nonuniformity']={'actual_sample_count':len(sample),'actual_sample_distinct_rgb':len(set(sample)),'actual_luma_range':[min(lumas),max(lumas)],'actual_raw_same_size':True}
   nonuniform=len(set(sample))>=32 and max(lumas)-min(lumas)>=16
   result['actual_raster']=True;result['screenshot']={'path':img.name,'sha256':sha(img),'raster':list(CAP),'actual_browser_pixels':True,'qualified':False};persist();need(nonuniform,'actual compositor raster effectively uniform; preserve actual unqualified image')
   post=wait_base(run,'actual_current_native_ibl_and_radiance_draw_after_capture',{**settle_args,'afterDrawMs':pre['actualNativeIBL']['actualSkyGL']['actualRadianceDraw']['actualDrawBrowserMs']},cap=35000);result['opening_capture_post']=post;result['actual_ibl_post']=post['actualNativeIBL'];persist()
   need(pre['actualNativeIBL']['actualSkyGL']['actualRadianceDraw']['actualTextureIdentity']==post['actualNativeIBL']['actualSkyGL']['actualRadianceDraw']['actualTextureIdentity'] and pre['readback']['native']['view']==post['readback']['native']['view'] and pre['actualNativeIBL']['actualCameraInstance']==post['actualNativeIBL']['actualCameraInstance'],'actual same current native loading radiance texture and camera bracket');need(post['touches']==pre['touches']==opening['touches'] and len(post['touches'])==2,'only actual title input throughout loading and capture')
   need(h.identity(post)==run.ident and all(pre['nativeCanvas'][k]==post['nativeCanvas'][k] for k in ('rect','width','height','reportedDevicePixelRatio','effectiveBackingDpr')) and pre['nativeCanvas']['actualWebGLContext']['drawingBuffer']==post['nativeCanvas']['actualWebGLContext']['drawingBuffer']==[960,540] and pre['readback']['actualPackAdoption']==post['readback']['actualPackAdoption'] and not result['source_errors'] and not result['page_errors'],'actual same current native model/backing/adoption; responsive camera match separately reported')
   result['actual_matched_prior_r150_world_camera_16_9']=all(world_camera_equal(q['readback']['native']['view'],prior_view) for q in (pre,post));result['actual_same_current_camera_bracket']=pre['readback']['native']['view']==post['readback']['native']['view'];result['actual_current_camera_bracket']=[pre['readback']['native']['view'],post['readback']['native']['view']];result['actual_post_base_predicate_diagnostic']=page.evaluate('()=>window.__vcR197BasePredicateDiagnostic??null');result['actual_visual_capture_pass']=True;result['screenshot'].update({'qualified':True,'actual_native_tick_bracket':[h.tick(pre),h.tick(post)],'exact_image_tick_not_observed':True,'scope':'actual current native 960×540 retained explicit extended-loading sky, exact accepted current compact pulse and distinct positive radiance draw bracket, actual initial same camera; no per-fragment GPU sample, completion, phone or public claim'})
   def both(name):
    return all((q.get('actualOptionalMaterials') or {}).get(name,{}).get('qualified') is True for q in (pre,post))
   result['actual_optional_materials']={'before':pre.get('actualOptionalMaterials'),'after':post.get('actualOptionalMaterials'),'both_current_gates':{x:both(x) for x in ('slateRoof','ore','forest','ground','lighting','helmet','helmetLoadCadence','workerWool','berry','meadow','barracksPortal','directRally','hud','adaptive')},'optional_role_raster_pixel_segmentation_claimed':False}
   a0=pre.get('actualProgressiveTarget');a1=post.get('actualProgressiveTarget')
   result['actual_render_quality']={'native_before':pre['title'].get('r126_native_render_quality'),'native_after':post['title'].get('r126_native_render_quality'),'actual_gl_before':pre['actualGLTargetWitness'],'actual_gl_after':post['actualGLTargetWitness'],'actual_base_draw_before':pre['actualBaseNativeFrame'],'actual_base_draw_after':post['actualBaseNativeFrame'],'actual_internal_target_before':a0,'actual_internal_target_after':a1,'exact_observed_draw_target_if_same':a0['dimensions'] if both('adaptive') and a0 and a1 and a0['dimensions']==a1['dimensions'] else None,'actual_internal_offscreen_target_if_same':a0['dimensions'] if both('adaptive') and a0 and a1 and a0['dimensions']==a1['dimensions'] and all(x['actualDraw']['kind']!='actual_default_framebuffer' for x in (a0,a1)) else None,'default_framebuffer_draw_not_internal_allocation':True,'actual_1_05_target_observed_in_capture_bracket':any(x and x['dimensions']==[1344,756] for x in (a0,a1)) and both('adaptive'),'actual_compositor_resolution':[960,540],'actual_gpu_completion_or_fps_not_measured':True}
   persist()
   result['actual_equal_960_output_reference']={'current_compositor_pixels':960*540,'prior_960_compositor_pixels':960*540,'actual_output_pixel_ratio':1.0,'actual_native_world_camera_same_as_prior':result['actual_matched_prior_r150_world_camera_16_9'],'actual_same_current_camera_bracket':result['actual_same_current_camera_bracket'],'same_output_aspect_and_backing_as_prior_960':True,'strict_pixel_comparison_claimed':False,'prior_images':[{'receipt_sha256':sha(OLD/'receipt.json'),'image_sha256':sha(oldimg),'raster':[960,540]},{'receipt_sha256':sha(recent_receipt),'image_sha256':sha(recent_img),'raster':[960,540]},{'receipt_sha256':sha(mature_receipt),'image_sha256':sha(mature_img),'raster':[960,540]}],'current_source_raster_not_upscaled':True,'note':'960x540 actual compositor and canvas draw buffer, not resized old image. Internal 3D tier only if separately observed. No per-pixel comparison or phone performance claim.'}
   result['actual_r230_ibl_scope']={'actual_native_environment_and_same_cubemap_draw_bracket':True,'actual_r252_loading_receipt_pre_and_post':[pre['actualNativeIBL']['actualLoading'],post['actualNativeIBL']['actualLoading']],'actual_loading_scope_before_tick0_and_no_active_retry':True,'actual_extended_loading_soft_limit_ms':8000,'actual_current_native_input_resumed_after_loading':True,'actual_gui_disable_input_during_loading_directly_observed':False,'actual_gui_input_released_current_compact_pre_post':True,'actual_compact_same_task_pre_and_post':True,'actual_native_camera_instance_same':True,'actual_full_art_independent_only':True,'actual_no_battle_input_sent_during_loading':True,'actual_prior_R254_loading_ms':6136,'actual_prior_R254_retained_battle_sky':False,'actual_prior_R254_raster':False,'actual_active_shader_sampler_bound':True,'actual_per_fragment_sample_verified':False,'actual_gpu_completion_measured':False,'actual_phone_verified':False,'actual_prior_1280_pixel_count':921600,'actual_current_960_pixel_count':518400,'current_to_1280_output_pixel_ratio':0.5625,'higher_output_claim':False,'nominal_cube_raw_filtered_payload_upper_bytes':262144,'causal_art_improvement_claim':False};persist();ctx.close()
 except Exception as exc:result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-start;result['pass']=bool(result['actual_visual_capture_pass'] and not result['failure'] and not result['source_errors'] and not result['page_errors']);result.pop('_started',None);persist();print(json.dumps({k:result.get(k) for k in ('pass','actual_visual_capture_pass','blocked_phase','failure')}));return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
