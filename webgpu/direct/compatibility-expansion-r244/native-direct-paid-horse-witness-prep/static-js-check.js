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
 if(a==='stable'){
  instance=String(r.token).split(':')[1];const art=q.title.native_current_portrait_art?.actual_visible_command_art?.filter(x=>x.native_button_instance===instance)??[];
  if(r.method!=='command'||!instance||art.length!==1||art[0].native_button_disabled||JSON.stringify(art[0].native_button_rect)!==JSON.stringify(r.rect)||JSON.stringify(art[0].native_button_visible_clip)!==JSON.stringify(r.rect)||art[0].actual_source?.source_texture_path!=='res://ui/portraits/r104/stable.png'||!route(q)?.serial&&route(q)?.serial!==0)continue;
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
function exactStableArm(q,args){
 const t=route(q),id=args.instance,model=native(q).presentation_lease.offer.model_instance;if(!currentStableTrace(q))return false;
 if(t?.schema!=='vc-r123-native-command-routing-trace/1'||t.model_instance!==model||H(q).pending!=='stable'||H(q).selected.length!==1||H(q).selected[0]!==args.worker)return false;
 const rows=t.rows.filter(x=>x.serial>args.priorSerial&&x.model_instance===model);
 const enter=rows.filter(x=>x.phase==='actual_command_enter'&&x.action==='stable');
 const exit=rows.filter(x=>x.phase==='actual_command_return'&&x.action==='stable');
 const down=rows.filter(x=>x.phase==='button_down'&&x.action==='stable'&&x.button?.instance===id);
 const up=rows.filter(x=>x.phase==='button_up'&&x.action==='stable'&&x.button?.instance===id);
 if(enter.length!==1||exit.length!==1||down.length!==1||up.length!==1)return false;
 const a=enter[0],b=exit[0];
 const raw=rows.filter(x=>x.phase==='raw_native_input'&&x.actual_root_input_observed===true&&x.event?.position?.length===2&&Math.hypot(x.event.position[0]-args.logical[0],x.event.position[1]-args.logical[1])<=3&&x.actual_command_hit_rects?.some(h=>h.action==='stable'&&h.button?.instance===id));
 const rootPair=raw.find(d=>d.event.pressed&&d.serial<a.serial&&d.actual_layout_hold_before_gui===true&&raw.some(u=>!u.event.pressed&&u.serial>d.serial&&u.event.event===d.event.event&&u.event.index===d.event.index&&u.event.device===d.event.device));
 if(!rootPair)return false;
 if(a.button?.instance!==id||a.button.pressed_connections!==1||a.serial>=b.serial||down[0].serial>=a.serial||up[0].serial<=down[0].serial||!b.same_native_tick||!b.armed||!b.actual_bank_unchanged||!b.actual_site_count_unchanged||b.before.pending!==''||b.after.pending!=='stable'||b.before.selected?.length!==1||b.before.selected[0]!==args.worker||b.after.selected[0]!==args.worker)return false;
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

function HW(q){return W(q)?.r235_paid_horse_observer}
function observer(q){const w=HW(q);return w?.schema==='vc-r235-private-native-paid-horse-passive/1'&&w.actual_observation_only&&w.actual_current_source_witness?.enabled===true&&q.title.native_authored_horse_private?.enabled===true;}
function stableTarget(q,id){const r=HW(q)?.actual_current_stables?.find(s=>s.id===id);if(!r||!r.actual_native_select_point?.length)return false;return groundTarget(q,{...r,point:r.actual_native_select_point});}
function paidHorse(q,args){const a=W(q)?.actual_callback_trace?.filter(x=>x.label==='horse'&&x.accepted&&x.same_native_tick&&JSON.stringify(x.actual_bank_delta)==='[43,12,15]'&&x.actual_training?.facility===args.id&&x.actual_training?.current_queue?.length===x.actual_training?.prior_queue?.length+1&&x.actual_training?.current_queue?.at(-1)?.kind==='horse')??[];if(a.length!==1)return false;q.actualHorseCallback=a[0];return true}
function currentHorse(q,args,close){const w=HW(q),r=q.title?.native_authored_horse_private,n=native(q);if(!observer(q)||r.error||r.expected_source_sha256!=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70')return false;
 const newids=w.actual_owned_horse_ids.filter(x=>!args.old.includes(x));if(newids.length!==1)return false;const id=newids[0],a=n.actors.find(x=>x.id===id&&x.kind==='horse'&&x.seat===0&&x.hp>0),s=r.actual_current_rows.find(x=>x.id===id),p=w.actual_current_horse_mesh_rects.find(x=>x.id===id);
 if(!a||!s||!p||s.actual_source_triangles!==10444||s.actual_current_imported_horse_bind_count!==56||JSON.stringify(s.actual_coat_maps_pixels)!=='[2048,2048,2048]'||!s.actual_same_existing_native_rider_body_lance_grip_selection_objects||s.human_rider_art_upgraded!==false||s.actual_native_gameplay_mutation!==false||s.actual_source_socket_native_rider_distance>.055||p.actual_native_actor_query!==id||!p.actual_canvas_contains||p.actual_hud_overlap)return false;
 const b=p.actual_projected_mesh_local_aabb_rect,v=q.title.viewport,rect=q.nativeCanvas.rect;
 if(close&&(p.actual_orthographic_size>15.5||b[2]*rect[2]/v[0]<65||b[3]*rect[3]/v[1]<60))return false;
 const gl=q.actualGLTargetWitness,now=performance.now(),age=now-gl?.actualAnyLastDrawBrowserMs;
 if(close&&(!q.nativeCanvas.actualWebGLContext?.observed||!Number.isFinite(age)||age<0||age>1500||!gl.actualAnyDrawCount))return false;
 q.actualHorse={id,actor:a,source:s,projection:p};return true;
}

function exactDirectWorker(q,a){
 if(q.touches.length!==a.events||H(q).selected?.length!==1||H(q).selected[0]!==a.id||H(q).facility!==-1||H(q).pending!=='')return false;
 if(!native(q).actors?.some(x=>x.id===a.id&&x.kind==='worker'&&x.seat===0&&x.hp>0))return false;
 const rows=q.title?.actual_native_direct_touch_trace??[];
 const d=rows.filter(x=>x.down&&!x.canceled&&x.model===Number(a.ident[1])&&x.first_pick_eligible&&x.clear_ground&&x.own_direct_candidate?.actor===a.id&&x.owned_intent_after===a.id&&x.picked_before?.length===0&&x.aim_sequence>=a.seq&&Math.hypot(x.screen[0]-a.logical[0],x.screen[1]-a.logical[1])<=3);
 const pairs=d.flatMap(x=>rows.filter(u=>!u.down&&!u.canceled&&u.model===x.model&&u.index===x.index&&u.native_ms>=x.native_ms&&u.owned_intent_before===a.id&&u.picked_before?.length===0&&u.picked_after?.length===1&&u.picked_after[0]===a.id&&u.pending_after===''&&Math.hypot(u.screen[0]-a.logical[0],u.screen[1]-a.logical[1])<=3).map(u=>({down:x,up:u,elapsedNativeMs:u.native_ms-x.native_ms,elapsedNativeTicks:u.native_tick_after-x.native_tick_before})));
 const admitted=pairs.filter(x=>x.elapsedNativeMs<=450&&x.elapsedNativeTicks<=4||x.up.first_pick_eligible&&x.up.clear_ground&&x.up.own_direct_candidate?.actor===a.id);
 if(admitted.length!==1)return false;
 q.actualNativeDirectWorker={...admitted[0],strictBoundedNativeIntent:admitted[0].elapsedNativeMs<=450&&admitted[0].elapsedNativeTicks<=4,actualNativeCurrentDirectSameActorOnRelease:admitted[0].up.own_direct_candidate?.actor===a.id,exactNativeSourceAllowsSameCurrentDirectPickAfterExpiredMovingIntent:false};
 // Current source returns to the original direct picker only when the
 // expired capture still resolves to the same actor; never retarget.
 q.actualNativeDirectWorker.exactNativeSourceAllowsSameCurrentDirectPickAfterExpiredMovingIntent=!q.actualNativeDirectWorker.strictBoundedNativeIntent&&q.actualNativeDirectWorker.actualNativeCurrentDirectSameActorOnRelease;
 return true;
}

const workerEvent=async ({ident,timeoutMs})=>{
 const start=performance.now(),counts={};let last=null;
 return await new Promise(resolve=>{
   let done=false,timer=null;const finish=(candidate,reason)=>{if(done)return;done=true;clearTimeout(timer);removeEventListener('valley-crown-r90-four-native-aim',observe);resolve({candidate,reason,counts,last,elapsedMs:performance.now()-start,readOnly:true});};
   const observe=ev=>{
     const p=ev?.detail??window.ValleyCrownR90FourNativeAim,t=performance.now(),scope=window.ValleyCrownR238NativeScope?.(),c=document.getElementById('canvas'),rect=c?.getBoundingClientRect(),age=p?t-p.published_browser_ms:null;
     let reason='current-native-aim-held';last={publication:p?{sequence:p.sequence,tick:p.tick,model:p.model_instance,ready:p.ready,workers:p.workers?.map(w=>({id:w.id,stable_ms:w.stable_ms,cargo:w.cargo,mode:w.mode}))}:null,age,scope};
     // Godot's signed 64-bit compact aim ID is rounded by JSON numeric
     // transport. Never use it alone: exact string host scope + session
     // and art stamp are independently matched to admitted native identity.
     if(p?.schema==='vc-r90-four-native-light-current-aim/1'&&p===window.ValleyCrownR90FourNativeAim&&p.private&&!p.public&&p.observation_only&&p.active&&p.ready&&p.picked?.length===0&&scope?.fresh&&scope.active&&scope.lease==='native'&&scope.transition==='native'&&scope.session===ident[0]&&scope.model===ident[1]&&p.model_instance===Number(ident[1])&&Number.isFinite(age)&&age>=0&&age<=120&&rect){
       const w=(p.workers??[]).filter(w=>w.id===w.actual_native_direct_id&&w.actual_tick===p.tick&&w.cargo===0&&w.mode!=='build'&&w.stable_ms>=250).sort((a,b)=>b.stable_ms-a.stable_ms||a.id-b.id);
       reason='no-visible-stable-current-direct-worker';
       for(const x of w){
         const xy=[rect.left+x.point[0]*rect.width/p.viewport[0],rect.top+x.point[1]*rect.height/p.viewport[1]];
         if(document.elementFromPoint(...xy)!==c)continue;
         return finish({id:x.id,point:xy,logical:x.point,ageMs:age,stableMs:x.stable_ms,sequence:p.sequence,tick:p.tick,roundedAimModel:p.model_instance,scope,observedBrowserMs:t},'actual native current direct stable worker point');
       }
     }
     counts[reason]=(counts[reason]??0)+1;
   };
   addEventListener('valley-crown-r90-four-native-aim',observe);timer=setTimeout(()=>finish(null,'bounded read-only fresh aim timeout'),timeoutMs);observe(null);
 });
};const recheck=({ident,candidate})=>{
 const p=window.ValleyCrownR90FourNativeAim,t=performance.now(),scope=window.ValleyCrownR238NativeScope?.(),c=document.getElementById('canvas'),rect=c?.getBoundingClientRect(),age=p?t-p.published_browser_ms:null,w=p?.workers?.find(w=>w.id===candidate.id&&w.actual_native_direct_id===candidate.id&&w.actual_tick===p.tick&&w.cargo===0&&w.mode!=='build'&&w.stable_ms>=250);
 if(!p?.active||!p.ready||p.picked?.length!==0||!scope?.fresh||!scope.active||scope.session!==ident[0]||scope.model!==ident[1]||scope.lease!=='native'||scope.transition!=='native'||p.model_instance!==Number(ident[1])||!w||!rect||!Number.isFinite(age)||age<0||age>120||Math.hypot(w.point[0]-candidate.logical[0],w.point[1]-candidate.logical[1])>.5)return {ok:false,reason:'current worker freshness/identity/position held',age,scope};
 const xy=[rect.left+w.point[0]*rect.width/p.viewport[0],rect.top+w.point[1]*rect.height/p.viewport[1]];
 if(document.elementFromPoint(...xy)!==c)return {ok:false,reason:'current canvas hit held'};
 return {ok:true,id:w.id,point:xy,logical:w.point,ageMs:age,stableMs:w.stable_ms,sequence:p.sequence,tick:p.tick,roundedAimModel:p.model_instance,scope,observedBrowserMs:t};
};