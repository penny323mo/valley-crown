// Source-only future harness helper. Embed these functions in one wait_for_function
// page task with trusted existing READ+art predicate. No native input or state change.
function actualNativeStrictGates(q,{requireArtStamp=true,targetBacking=null}={}){
  const r=q?.readback,n=r?.native,l=n?.presentation_lease,t=n?.startup_transition,a=q?.title,c=q?.nativeCanvas,f=r?.freshness;
  const now=performance.now();
  const hostAge=Number.isFinite(f?.actualHostReceivedAtMs)?now-f.actualHostReceivedAtMs:null;
  const artAge=Number.isFinite(a?.actual_art_browser_published_ms)?now-a.actual_art_browser_published_ms:null;
  const gates={booted:r?.booted===true,fresh:r?.nativeFresh===true,active:n?.active===true,wire:n?.schema==='vc-r83-four-watchdog-pulse-transition/1',leaseNative:l?.state==='native',nativeViewportEnabled:l?.actual_viewport_disable_3d===false,transitionNative:t?.state==='native',nativeProcessNotChanged:t?.native_changed_process===false,titleActive:a?.active===true,nativeSeats:a?.seats===4,nativeModelBound:a?.model_bound===true,canvasConnected:c?.connected===true,canvasVisible:c?.visibility==='visible',canvasDisplayed:typeof c?.display==='string'&&c.display!=='none',noOverlay:q?.overlay===false,noServiceWorker:q?.serviceWorker===false,currentHostSchema:f?.schema==='vc-r110-current-host-readback-age/1',hostSnapshotAvailable:f?.hostSnapshotAvailable===true,hostSameSnapshot:f?.sameHostSnapshot===true,hostStrictAge:hostAge!==null&&hostAge>=0&&hostAge<=1500,hostCloneFresh:Number.isFinite(f?.actualAgeBeforeCloneMs)&&f.actualAgeBeforeCloneMs>=0&&f.actualAgeBeforeCloneMs<=1500&&Number.isFinite(f?.actualAgeAfterCloneMs)&&f.actualAgeAfterCloneMs>=0&&f.actualAgeAfterCloneMs<=1500,hostIdentityExact:f?.actualHostFrameSession===n?.session&&f?.actualHostFrameSequence===n?.sequence&&f?.actualHostFrameTick===n?.tick};
  if(requireArtStamp){
    gates.artActualFresh=artAge!==null&&artAge>=0&&artAge<=1500;
    gates.artSameSession=Number.isSafeInteger(a?.actual_art_session)&&a.actual_art_session>0&&a.actual_art_session===n?.session;
    gates.artSameModel=typeof a?.actual_art_model_instance==='string'&&a.actual_art_model_instance===l?.offer?.model_instance;
    gates.artTickMeasured=Number.isSafeInteger(a?.actual_art_tick)&&a.actual_art_tick===a?.tick;
  }
  if(targetBacking){gates.backingExact=c?.width===targetBacking[0]&&c?.height===targetBacking[1];gates.cssExact=Array.isArray(c?.rect)&&c.rect[0]===0&&c.rect[1]===0&&c.rect[2]===targetBacking[0]&&c.rect[3]===targetBacking[1];gates.dprOne=c?.reportedDevicePixelRatio===1&&c?.effectiveBackingDpr?.[0]===1&&c?.effectiveBackingDpr?.[1]===1;}
  return {gates,all:Object.values(gates).every(x=>x===true),hostAgeMs:hostAge,artAgeMs:artAge,actualNativeTick:n?.tick??null,actualArtTick:a?.actual_art_tick??null,actualNativeSession:n?.session??null,actualNativeSequence:n?.sequence??null,actualNativeModel:l?.offer?.model_instance??null,actualArtSession:a?.actual_art_session??null,actualArtModel:a?.actual_art_model_instance??null,actualHostReason:f?.lastHostHoldReason??r?.reason??null,actualCloneMs:f?.actualCloneDurationMs??null,sampledBrowserMs:now};
}
function captureOneAtomicCurrentNativeSample(read,artGate,opts={}){
  const started=performance.now();
  let q=read(),d=actualNativeStrictGates(q,opts),artReady=false,artError='';
  // Keep product-specific readiness separate from transport safety. Do not
  // clone all fields on ordinary failed-poll cycles; preserve diagnostic only.
  if(d.all){try{artReady=artGate(q)===true;}catch(e){artError=String(e).slice(0,300);}}
  // Product phase predicate is not necessarily art. Keep the strict
  // actual native/readback gates unchanged; when they all pass, preserve
  // exact command semantics even if the current requested predicate fails.
  const h=q?.readback?.native?.hud, route=q?.title?.native_command_route_trace;
  const phaseObservation=d.all?{predicateMatched:artReady,model:q?.readback?.native?.presentation_lease?.offer?.model_instance??null,nativeTick:q?.readback?.native?.tick??null,pending:h?.pending??null,status:h?.status??null,selected:h?.selected??null,siteCount:q?.readback?.native?.sites?.length??null,commandRows:h?.commands?.filter(x=>['barracks','stable','deck_open','deck_close','build'].includes(x.action))??[],routeSchema:route?.schema??null,routeProfile:route?.actual_trace_profile??null,actualRootInputRegistered:route?.actual_root_input_registered??null,actualRootEvents:route?.actual_root_events??null,actualScopeSkippedRaw:route?.actual_scope_skipped_raw??null,actualRegisteredActions:route?.actual_registered_command_actions??null,actualGridCommit:q?.title?.r137_command_grid_commit??null,actualPrivateBodyEnabled:q?.title?.native_armored_spear_private?.private_enabled??null,actualPrivateLeatherEnabled:q?.title?.native_armored_spear_private?.native_leather_semantic_source?.enabled??null,routeSerial:route?.serial??null,routeLastRows:route?.rows?.slice(-12)??[]}:null;
  let last={...d,artReady,artError,actualPhaseObservation:phaseObservation,actualSampleElapsedMs:performance.now()-started};
  const old=window.__vcCurrentNativeWitnessDiagnostic;
  const prev=old?.phaseLabel===opts.phaseLabel?old:null;
  const failed=Object.keys(d.gates).filter(k=>!d.gates[k]);
  if(!artReady)failed.push('artGate');
  const counts={...(prev?.failedGateCounts??{})};for(const k of failed)counts[k]=(counts[k]??0)+1;
  window.__vcCurrentNativeWitnessDiagnostic={phaseLabel:opts.phaseLabel??null,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last,lastStrictPhaseObservation:phaseObservation??prev?.lastStrictPhaseObservation??null};
  if(!d.all||!artReady)return false;
  // Same JS task: structured clone of current evidence, no second page.evaluate
  // race between readiness and readback. Strict age still must survive clone.
  const immutableData=structuredClone(q);
  const end=actualNativeStrictGates(immutableData,opts);
  if(!end.all){
    const f=Object.keys(end.gates).filter(k=>!end.gates[k]);
    for(const k of f)counts[k]=(counts[k]??0)+1;
    window.__vcCurrentNativeWitnessDiagnostic={phaseLabel:opts.phaseLabel??null,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts,last:{...end,artReady,artError,actualSampleElapsedMs:performance.now()-started,phase:'after_full_clone'},lastStrictPhaseObservation:phaseObservation??prev?.lastStrictPhaseObservation??null};
    return false;
  }
  // Preserve actual capture data from the qualified observation. The subsequent
  // screenshot must independently have fresh same identity pre/post, not solely
  // this result. No claim exact simulation tick of compositor frame.
  return {q:immutableData,actualWitness:{...end,artReady,actualSampleElapsedMs:performance.now()-started,actualSameTaskReadAndGate:true,actualPollCount:(prev?.actualPollCount??0)+1,failedGateCounts:counts}};
}


function native(q){return q.readback.native}
function H(q){return native(q).hud}
function W(q){return q.title.native_paid_market_witness}
function same(q,ident){const n=native(q);return !ident||(n.session===ident[0]&&n.presentation_lease.offer.model_instance===ident[1]&&W(q)?.model_instance===ident[1]);}
function css(q,p){const c=q.nativeCanvas.rect,v=q.title.viewport;return [c[0]+p[0]*c[2]/v[0],c[1]+p[1]*c[3]/v[1]]}
function hit(p){const c=document.getElementById('canvas');return Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&document.elementFromPoint(...p)===c;}
function boxContains(b,p){return p[0]>=b[0]&&p[0]<=b[0]+b[2]&&p[1]>=b[1]&&p[1]<=b[1]+b[3]}
function route(q){return q.title?.native_command_route_trace}
function cmd(q,actions){for(const a of actions){
 const rows=H(q).commands.filter(x=>x.action===a);if(rows.length!==1)continue;
 const r=rows[0],p=css(q,[r.rect[0]+r.rect[2]/2,r.rect[1]+r.rect[3]/2]),s=q.title.native_hud.actual_safe_rect,cv=q.nativeCanvas.rect,v=q.title.viewport;
 if(!hit(p)||r.rect[2]*cv[2]/v[0]<44||r.rect[3]*cv[3]/v[1]<44||r.rect[0]<s[0]||r.rect[1]<s[1]||r.rect[0]+r.rect[2]>s[0]+s[2]||r.rect[1]+r.rect[3]>s[1]+s[3])continue;
 let instance=null;
 if(a==='barracks'){
  instance=String(r.token).split(':')[1];const art=q.title.native_current_portrait_art?.actual_visible_command_art?.filter(x=>x.native_button_instance===instance)??[];
  if(r.method!=='command'||!instance||art.length!==1||art[0].native_button_disabled||JSON.stringify(art[0].native_button_rect)!==JSON.stringify(r.rect)||JSON.stringify(art[0].native_button_visible_clip)!==JSON.stringify(r.rect)||art[0].actual_source?.source_texture_path!=='res://ui/portraits/r104/barracks.png'||!route(q)?.serial&&route(q)?.serial!==0)continue;
 }
 q.actualActionTarget={action:a,rect:r.rect,token:r.token,point:p,nativeTick:native(q).tick,method:r.method,instance,routeSerial:route(q)?.serial??-1};return true;}return false}
function currentStableTrace(q){
 const route=q.title?.native_command_route_trace,g=q.title?.r137_command_grid_commit;
 return route?.actual_trace_profile==='vc-r137-root-passive-all-pointer/1'&&route.actual_root_input_registered===true&&route.actual_observer_can_process===true&&route.actual_ordinary_build_button_count===2&&Array.isArray(route.actual_registered_command_actions)&&route.actual_registered_command_actions.length===2&&['barracks','stable'].every(x=>route.actual_registered_command_actions.includes(x))&&g?.schema==='vc-r137-native-single-grid-commit/1'&&g.trial_grid_writes===0&&[0,1].includes(g.actual_writes_this_reflow);
}
function privatePilotFlags(q){
 const b=q.title?.native_armored_spear_private,l=b?.native_leather_semantic_source,m=b?.native_chainmail_semantic_source;
 return b?.schema==='vc-r130-private-authored-body-retarget/1'&&b.private_enabled===true&&l?.schema==='vc-r133-private-armored-leather/1'&&l.enabled===true&&m?.schema==='vc-r140-private-authored-chainmail/1'&&m.enabled===true;
}
function currentArmoredSpear(q){
 const b=q.title?.native_armored_spear_private,l=b?.native_leather_semantic_source,m=b?.native_chainmail_semantic_source;
 if(!privatePilotFlags(q)||b.error||l.error||!l.actual_current_bound||!l.prepared_exact_mesh||l.actual_leather_triangles!==349||JSON.stringify(l.actual_original_photo_detail_pixels)!=='[2048,2048,2048]'||JSON.stringify(l.actual_original_source_sha256)!==JSON.stringify(['b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8','3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98','8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83'])||l.full_hd_atlas_claim!==false||!l.source_dye_stitch_preserved)return null;
 if(m?.error||!m.actual_current_bound||!m.prepared_exact_mesh||!m.actual_original_skin_and_uv0_retained||!m.actual_opaque_existing_backing||m.actual_source_chainmail_triangles!==672||m.full_body_hd_claim!==false||JSON.stringify(m.actual_bound_original_color_normal_and_packed_rmo_pixels)!=='[2048,2048,2048]'||JSON.stringify(m.actual_source_texture_sha256)!==JSON.stringify(['f655ebd708a5d06959dac95a3ff060b2b234fb881123aad111fbc939ae095b7d','193cfb9877797d92b31fe4bac045268a74f869218a399f3fec26dd8263e713ce','78124decb42d09f50fb84649f5b7a6423e1e0a6ccd67018775811d02a3c8e5bb'])||!l.exact_downstream_chainmail_mesh)return null;
 const rows=b.current_rows?.filter(r=>r.id===8&&r.actual_author_body_triangles===5333&&r.actual_source_uv_normal_triangles===2949&&r.actual_constant_uv_no_normal_triangles===2384&&r.actual_native_hand_and_prop_triangles===736&&r.actual_same_native_skin_animation_selection_shield&&r.actual_old_mesh_preserved_hidden&&r.original_512_pbr_atlas&&r.full_hd_body_texture_claim===false&&native(q).actors?.some(a=>a.id===r.id&&a.kind==='spear'&&a.seat===0&&a.hp>0))??[];
 return rows.length===1?{native_actor:rows[0],actual_current_native_actor:native(q).actors.find(a=>a.id===8),leather:l,chainmail:m,actual_texture_claim_scope:'349 semantic leather and 672 semantic chainmail triangles only; body atlas remains512'}:null;
}
function exactBarracksArm(q,args){
 const t=route(q),id=args.instance,model=native(q).presentation_lease.offer.model_instance;if(!currentStableTrace(q))return false;
 if(t?.schema!=='vc-r123-native-command-routing-trace/1'||t.model_instance!==model||H(q).pending!=='barracks'||H(q).selected.length!==1||H(q).selected[0]!==args.worker)return false;
 const rows=t.rows.filter(x=>x.serial>args.priorSerial&&x.model_instance===model);
 const enter=rows.filter(x=>x.phase==='actual_command_enter'&&x.action==='barracks');
 const exit=rows.filter(x=>x.phase==='actual_command_return'&&x.action==='barracks');
 const down=rows.filter(x=>x.phase==='button_down'&&x.action==='barracks'&&x.button?.instance===id);
 const up=rows.filter(x=>x.phase==='button_up'&&x.action==='barracks'&&x.button?.instance===id);
 if(enter.length!==1||exit.length!==1||down.length!==1||up.length!==1)return false;
 const a=enter[0],b=exit[0];
 const raw=rows.filter(x=>x.phase==='raw_native_input'&&x.actual_root_input_observed===true&&x.event?.position?.length===2&&Math.hypot(x.event.position[0]-args.logical[0],x.event.position[1]-args.logical[1])<=3&&x.actual_command_hit_rects?.some(h=>h.action==='barracks'&&h.button?.instance===id));
 const rootPair=raw.find(d=>d.event.pressed&&d.serial<a.serial&&d.actual_layout_hold_before_gui===true&&raw.some(u=>!u.event.pressed&&u.serial>d.serial&&u.event.event===d.event.event&&u.event.index===d.event.index&&u.event.device===d.event.device));
 if(!rootPair)return false;
 if(a.button?.instance!==id||a.button.pressed_connections!==1||a.serial>=b.serial||down[0].serial>=a.serial||up[0].serial<=down[0].serial||!b.same_native_tick||!b.armed||!b.actual_bank_unchanged||!b.actual_site_count_unchanged||b.before.pending!==''||b.after.pending!=='barracks'||b.before.selected?.length!==1||b.before.selected[0]!==args.worker||b.after.selected[0]!==args.worker)return false;
 q.actualNativeArmTrace={enter:a,returned:b,buttonDown:down[0],buttonUp:up[0],actualRootPair:rootPair,allActualRootEvents:raw,allActualRows:rows};
 return true;
}
function groundTarget(q,row){if(!row?.point||row.point.length!==2)return false;const p=css(q,row.point);if(!hit(p)||H(q).world_input_exclusions.some(b=>boxContains(b,row.point)))return false;q.actualActionTarget={...row,point:p,logical:row.point};return true;}
function paid(q,k,cost,cell=null){const a=W(q)?.actual_callback_trace?.filter(x=>x.label===k&&x.accepted&&x.same_native_tick&&x.actual_bank_delta?.every((n,i)=>n===cost[i]))??[];if(a.length!==1)return false;const x=a[0];if(k==='grand_age'){if(!(x.before.age===1&&x.after.age===1&&x.before.age_left===0&&x.after.age_left>0))return false;}else{if(!x.paid_site||x.after.site_count!==x.before.site_count+1||x.paid_site.kind!==k||x.paid_site.cell[0]!==cell[0]||x.paid_site.cell[1]!==cell[1])return false;}q.actualPaidCallback=x;return true;}
function activeSite(q,id,k,done){return native(q).sites.some(x=>x.id===id&&x.kind===k&&x.owner===0&&x.done===done);}
function actualLightingGate(q){
 const l=q.title?.r130_native_lighting,x=l?.actual_live_light,p=l?.actual_prior_light;
 const near=(a,b)=>Number.isFinite(a)&&Math.abs(a-b)<0.001;
 return l?.schema==='vc-r130-native-directional-depth/1'&&l.actual_current_light_properties_bound===true&&l.actual_model_instance===native(q).presentation_lease.offer.model_instance&&l.actual_projection_only_not_raster===true&&l.added_light_count===0&&l.changed_native_visibility_or_caster_set===false&&Array.isArray(l.actual_ground_shadow_projection_per_world_height_logical_px)&&l.actual_ground_shadow_projection_per_world_height_logical_px.length===2&&l.actual_ground_shadow_projection_per_world_height_logical_px.every(Number.isFinite)&&x?.actual_shadow_enabled===true&&x.shadow_mode===1&&near(x.shadow_max_distance,100)&&near(x.sun_energy,1.15)&&near(x.ambient_energy,.49)&&near(x.shadow_split_1,.36)&&x.sun_rotation_degrees?.length===3&&x.sun_rotation_degrees.every((a,i)=>near(a,[-47,40,0][i]))&&p?.light_cull_mask===x.light_cull_mask;
}
function actualOpeningCaptureReady(q){
 const b=currentArmoredSpear(q),gl=q.actualGLTargetWitness,c=q.nativeCanvas;
 if(!b||!gl?.actualDrawTargetObserved||JSON.stringify(gl.actualDrawTarget?.dimensions)!=='[1200,675]'||!Number.isFinite(gl.actualLastTargetDrawBrowserMs)||performance.now()-gl.actualLastTargetDrawBrowserMs<0||performance.now()-gl.actualLastTargetDrawBrowserMs>1500||!c?.actualWebGLContext?.observed||H(q).selected.length!==0||H(q).pending!=='')return false;
 q.actualOptionalSpear=b;q.actualProjectedActorCenter=projected(q,b.actual_current_native_actor.world,.6);return true;
}
function projected(q,world,dy=0){
 const v=native(q).view,r=v.logical_rect,k=(v.keep_aspect===1?r[3]:r[2])/v.orthographic_size;
 const d=world.map((n,i)=>n-v.focus[i]+(i===1?dy:0));
 const dot=(a,b)=>a.reduce((n,z,i)=>n+z*b[i],0);
 return [r[0]+r[2]/2+k*dot(d,v.basis[0]),r[1]+r[3]/2-k*dot(d,v.basis[1])];
}
function pointClear(q,p){
 const r=native(q).view.logical_rect;
 return p.every(Number.isFinite)&&p[0]>r[0]+14&&p[1]>r[1]+14&&p[0]<r[0]+r[2]-14&&p[1]<r[1]+r[3]-14&&!H(q).world_input_exclusions.some(b=>boxContains(b,p))&&hit(css(q,p));
}
function closeCaptureReady(q,args){
 const b=currentArmoredSpear(q),v=native(q).view,g=q.actualGLTargetWitness;
 if(!b||v.orthographic_size<12||v.orthographic_size>args.maxSize||!g?.actualDrawTargetObserved||JSON.stringify(g.actualDrawTarget?.dimensions)!=='[1200,675]'||!Number.isFinite(g.actualLastTargetDrawBrowserMs)||performance.now()-g.actualLastTargetDrawBrowserMs<0||performance.now()-g.actualLastTargetDrawBrowserMs>1500||!q.nativeCanvas?.actualWebGLContext?.observed||!actualLightingGate(q))return false;
 const at=projected(q,b.actual_current_native_actor.world,.6);
 if(!pointClear(q,at))return false;
 q.actualOptionalSpear=b;q.actualProjectedActorCenter=at;return true;
}
function scoutActorTarget(q){
 const b=currentArmoredSpear(q),n=native(q);
 if(!b||H(q).selected.length!==0||H(q).pending!==''||H(q).facility!==-1||b.actual_current_native_actor.mode!=='idle')return false;
 const at=projected(q,b.actual_current_native_actor.world,.52);if(!pointClear(q,at))return false;
 if(n.actors.some(a=>a.id!==8&&a.hp>0&&Math.hypot(...projected(q,a.world,.52).map((x,i)=>x-at[i]))<14))return false;
 q.actualActionTarget={point:css(q,at),logical:at,actor:8,actualNativeActor:b.actual_current_native_actor};return true;
}
function minimapScoutTarget(q,args){
 const n=native(q),r=q.title.native_hud?.actual_controls?.minimap?.rect,m=q.title.r126_native_field_skin?.actual_map_area;
 if(H(q).selected.length!==1||H(q).selected[0]!==8||H(q).pending!==''||!r||!m||m[2]!==m[3])return false;
 const p=[r[0]+m[0]+m[2]*(args[0]*.85+108.8)/217.6,r[1]+m[1]+m[3]*(args[1]*.85+108.8)/217.6];
 if(!hit(css(q,p)))return false;
 q.actualActionTarget={point:css(q,p),logical:p,cell:args,actual_native_map_rect:r,actual_native_map_area:m};return true;
}
function scoutGroundTarget(q,args){
 const n=native(q),w=[args[0]*.85,0,args[1]*.85],p=projected(q,w);
 if(H(q).selected.length!==1||H(q).selected[0]!==8||H(q).pending!==''||!pointClear(q,p))return false;
 // No current visible competing context target close to actual native ground.
 for(const x of [...n.actors,...n.sites,...n.keeps,...n.stocks,...n.flags]){
  if(!x.world||x.hp===0)continue;
  if(Math.hypot(x.world[0]-w[0],x.world[2]-w[2])<4.0)return false;
 }
 q.actualActionTarget={point:css(q,p),logical:p,cell:args,world:w};return true;
}
function ridgeReady(q,mask){
 const n=native(q),r=q.title.native_existing_authoritative_ridges,d=r?.actual_geometry,t=n.terrain?.current_b64,gl=q.actualGLTargetWitness;
 if(n.tick!==q.title.tick||!r?.actual_current_ridge_bound||r.actual_current_cells<1||!r.actual_source_2k_shared||!r.current_only_fog_no_shadow||!r.source_model_map_unchanged||r.public_quality_admitted!==false||d?.cells!==1800||d?.triangles!==7200||!r.actual_query_projection?.actual_valid||r.actual_query_projection.actual_native_projected_triangles!==7200||!r.actual_query_projection.native_input_query_unchanged||r.actual_query_projection.native_affine_max_error_m>.002||JSON.stringify(r.actual_source_dimensions)!=='[2048,2048]'||JSON.stringify(r.actual_source_sha256)!==JSON.stringify(['8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79','df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'])||typeof t!=='string'||!gl?.actualDrawTargetObserved||!Number.isFinite(gl.actualLastTargetDrawBrowserMs)||performance.now()-gl.actualLastTargetDrawBrowserMs>1500||!actualLightingGate(q))return false;
 const bits=atob(t);if(bits.length!==66049)return false;
 const current=mask.filter(([x,y])=>bits.charCodeAt((y+128)*257+x+128)>0);
 if(current.length!==r.actual_current_cells)return false;
 const onScreen=current.filter(([x,y])=>[[-.5,-.5],[-.5,.5],[.5,-.5],[.5,.5]].every(([dx,dy])=>pointClear(q,projected(q,[(x+dx)*.85,0,(y+dy)*.85]))));
 if(!onScreen.length)return false;
 const actual=n.actors.find(a=>a.id===8&&a.kind==='spear'&&a.seat===0&&a.hp>0);if(!actual)return false;
 q.actualRidgeWitness={actualCurrentRidgeCells:current,actualOnscreenCells:onScreen,actualScout:actual,actualRidgeReceipt:r,exactCurrentVisibilityIntersection:true};return true;
}
function actualPlacementVisible(q,args){
 const id=args.id;
 const n=native(q),e=q.title.native_environment,quality=q.title.r126_native_render_quality,gl=q.actualGLTargetWitness;
 const site=n.sites?.find(s=>s.id===id&&s.owner===0&&s.kind==='barracks');
 if(!site||e?.ground_photo_response_profile!=='vc-r130-authentic-biome-material-footprint/1'||!e.actual_normal_maps_bound||quality?.actual_scale_property!==1.25||!gl?.actualDrawTargetObserved||!Number.isFinite(gl.actualLastTargetDrawBrowserMs)||performance.now()-gl.actualLastTargetDrawBrowserMs<0||performance.now()-gl.actualLastTargetDrawBrowserMs>1500||!q.nativeCanvas?.actualWebGLContext?.observed)return false;
 // Exact footprint remains current-visible from native bridge, not an
 // assertion about actual rendered geometry. The accepted native point
 // came from the actual local plot preflight in exactly this camera.
 if(JSON.stringify(site.cell)!==JSON.stringify(args.cell)||JSON.stringify(n.view)!==JSON.stringify(args.camera)||!Array.isArray(site.footprint)||!site.footprint.length||JSON.stringify(site.footprint)!==JSON.stringify(args.footprint)||!args.logical?.every(Number.isFinite)||args.logical[0]<0||args.logical[1]<0||args.logical[0]>=q.title.viewport[0]||args.logical[1]>=q.title.viewport[1]||H(q).world_input_exclusions.some(b=>boxContains(b,args.logical))||!hit(css(q,args.logical)))return false;
 q.actualPlacementSite=site;q.actualOptionalSpear=currentArmoredSpear(q);return true;
}
function balance(q,cost){return cost.every((n,i)=>H(q).bank[i]>=n)}

function actualProgressiveTarget(q){
 const n=q.title?.r126_native_render_quality,st=n?.r174_progressive_startup,g=q.actualGLTargetWitness,d=n?.requested_internal_pixel_dimensions;
 if(JSON.stringify(n?.actual_canvas_backing)!=='[1280,720]'||!n?.actual_canvas_budget_admitted||![1,1.05].some(x=>Number.isFinite(n?.actual_scale_property)&&Math.abs(n.actual_scale_property-x)<.0001)||Math.abs(n.actual_scale_property-n.auto_selected_scale)>.0001||!Array.isArray(d)||JSON.stringify(d)!==JSON.stringify([Math.round(1280*n.auto_selected_scale),Math.round(720*n.auto_selected_scale)])||n.requested_internal_pixels!==d[0]*d[1]||d[0]*d[1]>1050000||d[0]>1440||d[1]>1440||st?.schema!=='vc-r174-native-staged-quality/1'||st.actual_gpu_completion_verified!==false||st.physical_phone_verified!==false||String(st.actual_current_model_id)!==String(native(q)?.presentation_lease?.offer?.model_instance)||!Number.isFinite(st.actual_stage_cap)||!d||n.actual_scale_property>st.actual_stage_cap+.0001||!g?.actualDrawTargetObserved)return false;
 const draw=g.actualLatestByDimensions?.[d.join('x')];if(!draw||JSON.stringify(draw.dimensions)!==JSON.stringify(d)||!Number.isFinite(draw.drawBrowserMs)||performance.now()-draw.drawBrowserMs<0||performance.now()-draw.drawBrowserMs>1500)return false;
 if(draw.kind==='actual_default_framebuffer'){if(d[0]!==1280||d[1]!==720)return false;}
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
  drawingBufferExact:JSON.stringify(c?.actualWebGLContext?.drawingBuffer)==='[1280,720]',physicalCssAndBackExact:c?.width===1280&&c?.height===720&&JSON.stringify(c?.rect)==='[0,0,1280,720]',
  actualPositiveDrawObserved:Number.isSafeInteger(g?.actualAnyDrawCount)&&g.actualAnyDrawCount>0,actualPositiveDrawAge:drawAge!==null&&drawAge>=0&&drawAge<=1500,
  packAdoptedSchema:a?.schema==='vc-r179-exclusive-verified-mainpack/1',packExactAlias:a?.actualSameBackingBuffer===true,packExternalRefDropped:a?.actualExternalRefDropped===true,packNoPreloadQueue:a?.actualPackPreloadQueueUsed===false,packWasmVerifiedFirst:a?.actualWasmVerifiedBeforePack===true,packNoRSSClaim:a?.actualHeapOrRSSMeasured===false,packExactBytes:a?.actualBytes===args.packBytes,packExactPath:a?.actualPath===args.packPath
 };
 const optional={
  exactPriorWorldCamera:exactWorldCameraAtActualAspect(n?.view,args.view),
  actualLogicalAspect:Array.isArray(n?.view?.logical_rect)?n.view.logical_rect[2]/n.view.logical_rect[3]:null,
  budgetSchema:b?.schema==='vc-r161-native-canvas-budget/1',budgetResizePolicy:b?.engineCanvasResizePolicy===0,budgetActualBacking:JSON.stringify(b?.actualCanvas)==='[1280,720]',budgetActualCss:JSON.stringify(b?.actualCssRect)==='[1280,720]',budgetDpr:b?.devicePixelRatio===1,budgetPixelCap:b?.cap?.pixels===1000000,budgetAxisWidth:b?.cap?.width===1440,budgetAxisHeight:b?.cap?.height===1440,budgetMaxDeviceRatio:b?.cap?.maxDeviceRatio===2,budgetRequestExact:b?.requested?.width===1280&&b?.requested?.height===720,budgetNoPendingResize:b?.pendingResize===false,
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
 const stamp=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[1280,720]});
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

