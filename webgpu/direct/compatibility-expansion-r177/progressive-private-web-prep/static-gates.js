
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
 if(st?.schema!=='vc-r174-native-staged-quality/1'||st.actual_gpu_completion_verified!==false||st.physical_phone_verified!==false||String(st.actual_current_model_id)!==String(q.aim?.model_instance)||!Number.isFinite(st.actual_stage_cap)||!d||n.actual_scale_property>st.actual_stage_cap+.0001||!g?.actualDrawTargetObserved)return false;
 const draw=g.actualLatestByDimensions?.[d.join('x')];if(!draw||JSON.stringify(draw.dimensions)!==JSON.stringify(d)||!Number.isFinite(draw.drawBrowserMs)||performance.now()-draw.drawBrowserMs<0||performance.now()-draw.drawBrowserMs>1500)return false;
 if(draw.kind==='actual_default_framebuffer'){if(d[0]!==960||d[1]!==540)return false;}
 else if(!g.actualAllocations?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d))||!g.actualFramebufferAttachments?.some(x=>JSON.stringify(x.dimensions)===JSON.stringify(d)))return false;
 q.actualProgressiveTarget={dimensions:d,actualDraw:draw,actualNativeStage:st,actualGpuCompletionMeasured:false};return true;
}
function currentR177Visual(q){
 const r=q.title?.native_lead_roof,o=q.title?.native_original_ore_detail,g=q.actualGLTargetWitness,c=q.actualCanvasBudget,n=q.title?.r126_native_render_quality,b=n?.actual_canvas_budget_readback;
 if(r?.schema!=='vc-r154-native-pitched-slate-roof-private/1'||!r.actual_bound||r.actual_surface_finish!=='cc0_roof_slates_02'||r.triangles!==94||JSON.stringify(r.actual_diffuse_normal_arm_dims)!=='[2048,1024,1024]'||r.source_photo_sha256!=='5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4'||!r.actual_exact_surface_positions_normals_colors_retained||!r.actual_original_query_retained||!r.actual_original_mesh_retained_for_restore||r.error)return false;
 const ore=o?.actual_current_ore_rows?.filter(x=>x.id===2&&x.kind===2&&x.owner===0&&x.left>0&&x.same_actual_mesh&&x.actual_triangles===2040&&x.original_query_pose_retained&&x.original_fallback_retained&&x.actual_native_current_mask?.length>0&&x.actual_diffuse_pixels===2048&&x.actual_normal_pixels===1024&&x.actual_arm_pixels===1024&&x.source_glb_sha256==='26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'&&x.source_pins?.diff?.sha==='90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3'&&x.source_pins?.normal?.sha==='0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa'&&x.source_pins?.arm?.sha==='c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87'&&x.actual_r151_material_properties?.profile==='vc-r151-native-weathered-mineral-rock-private/1'&&x.actual_r151_material_properties.actually_bound&&x.actual_crop_witness?.actual_projected_visual_in_viewport&&x.actual_crop_witness?.actual_projected_visual_hud_clear&&native(q).stocks?.some(z=>z.id===2&&z.owner===0&&z.left>0&&z.kind===2))??[];
 if(ore.length!==1||o.error||o.public_quality_admitted!==false)return false;
 if(c?.schema!=='vc-r161-native-canvas-budget/1'||c.engineCanvasResizePolicy!==0||JSON.stringify(c.actualCanvas)!=='[960,540]'||JSON.stringify(c.actualCssRect)!=='[960,540]'||c.devicePixelRatio!==1||c.cap?.pixels!==1000000||c.cap?.width!==1440||c.cap?.height!==1440||c.cap?.maxDeviceRatio!==2||c.requested?.width!==960||c.requested?.height!==540||c.pendingResize!==false||b?.schema!==c.schema||b.engineCanvasResizePolicy!==0||JSON.stringify(b.actualCanvas)!=='[960,540]'||!actualProgressiveTarget(q)||!q.nativeCanvas?.actualWebGLContext?.observed||H(q).selected.length!==0||H(q).pending!=='')return false;
 if(q.title.native_armored_spear_private?.native_woven_semantic_source?.enabled!==true||q.title.native_archer_wool_private?.private_enabled!==true||q.title.native_armored_spear_private?.native_helmet_semantic_source?.enabled!==true)return false;
 q.actualCurrentOre=ore[0];return true;
}

const art=q=>{const n=q.title,h=n?.native_hud,k=n?.r126_native_field_skin,route=n?.native_command_route_trace;return n?.active&&n.tick>=40&&h?.actual_mounted&&!h?.actual_geometry_hold&&h.actual_native_command_identity_retained&&k?.actual_mounted&&k.actual_map_original&&k.actual_commands_original&&k.actual_map_square&&k.actual_map_area?.[2]>=166&&k.actual_native_icons?.worker?.actual_icon&&k.actual_native_icons.worker.actual_atlas_source==='res://ui/folios/command-folio-atlas.png'&&JSON.stringify(k.actual_native_icons.worker.actual_atlas_region)==='[404,259,88,122]'&&route?.schema==='vc-r123-native-command-routing-trace/1'&&route.observation_only===true&&route.native_command_dispatch_unchanged===true&&route.synthetic_input===false&&currentStableTrace(q)&&privatePilotFlags(q)&&n.r148_continue?.actual_enabled===true;};
const quality=q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;const quality=n?.r126_native_render_quality;return n?.active&&n.tick>=40&&quality?.schema==='vc-r161-native-adaptive-clarity/1'&&quality.actual_canvas_budget_admitted===true&&quality.actual_high_quality_requested===true&&quality.explicit_private_mode===true&&quality.actual_manual_override===false&&[1,1.05,1.15,1.25,1.3,1.4].some(x=>Math.abs(quality.actual_scale_property-x)<.0001)&&Math.abs(quality.actual_scale_property-quality.auto_selected_scale)<.0001&&quality.native_input_projection_changed===false&&quality.actual_canvas_backing?.[0]===960&&quality.actual_canvas_backing?.[1]===540&&quality.requested_internal_pixel_dimensions?.[0]===Math.round(960*quality.auto_selected_scale)&&quality.requested_internal_pixel_dimensions?.[1]===Math.round(540*quality.auto_selected_scale)&&quality.requested_internal_pixels===quality.requested_internal_pixel_dimensions[0]*quality.requested_internal_pixel_dimensions[1]&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&n.native_hud?.actual_native_command_identity_retained===true&&n.native_hud?.actual_controls?.minimap?.name==='TacticalMap'&&n.native_hud?.actual_controls?.minimap?.rect?.[2]===184&&n.native_hud?.actual_controls?.minimap?.rect?.[3]===199&&n.native_hud?.actual_controls?.select_worker?.name==='R119SelectVisibleWorker'&&n.native_hud?.actual_controls?.select_worker?.rect?.[2]===54&&n.native_hud?.actual_controls?.select_worker?.rect?.[3]===54&&e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.ground_photo_response_profile==='vc-r130-authentic-biome-material-footprint/1'&&e?.actual_normal_maps_bound&&n.native_hd?.native_ground_actual_bound&&n.native_hd?.ground_source_pixels?.[0]===2048&&n.native_hd?.ground_source_pixels?.[1]===2048&&n.native_hd?.ground_source_sha256?.[0]==='8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'&&n.native_hd?.ground_source_sha256?.[1]==='e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'&&e?.normal_source_sha256?.[0]==='df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'&&e?.normal_source_sha256?.[1]==='e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'&&e?.actual_leaf_mip_textures_bound&&e?.forest_tiny_mip_coverage_derivative?.actual_current_complete_derivative_groves_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.actual_r149_mature_composition_bound===true&&g.actual_top_source_alpha_preserved===true&&g.actual_tiny_mip_coverage_derivative_bound===true&&g.source_color_grade_alpha_preserved===false&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_materials_bound===true&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_rows?.length===3))&&e?.r149_woodland_composition?.schema==='vc-r149-native-authored-mature-crown-composition-private/1'&&e.r149_woodland_composition.actual_current_complete_groves>=2&&e.r149_woodland_composition.actual_added_triangles_per_grove===0&&e.r149_woodland_composition.new_texture_bytes===0&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;};