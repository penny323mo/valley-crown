#!/usr/bin/env python3
"""Private R150: one actual matched opening, optional genuine close-up and scouting ridge raster; no authority changes, no repeat paid regression."""
import argparse,json,hashlib,pathlib,os,tempfile,threading,time,math,base64,re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
SOURCE=D.parent/'vc-r143-four-chainmail-ridge-private-source'
PRIOR=D.parent/'vc-r139-native-opening-paid-barracks-browser-proof'
CAPTURE_BACKING=(960,540)
RUN_CAP_SECONDS=480
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def identity(q):
 n=q['readback']['native'];return [n['session'],n['presentation_lease']['offer']['model_instance']]
def hud(q):return q['readback']['native']['hud']
def tick(q):return q['readback']['native']['tick']
def current_witness(q):return q['title']['native_paid_market_witness']
def value_js(obj):return json.dumps(obj,separators=(',',':'))
READ="()=>{const r=window.ValleyCrownR150NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;const c=document.getElementById('canvas');const b=c?.getBoundingClientRect(),s=c&&getComputedStyle(c);return {readback:r,title:n,aim:window.ValleyCrownR90FourNativeAim??null,nativeCanvas:c?{rect:[b.x,b.y,b.width,b.height],width:c.width,height:c.height,opacity:s.opacity,visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,connected:c.isConnected,reportedDevicePixelRatio:devicePixelRatio,effectiveBackingDpr:[c.width/b.width,c.height/b.height],logicalViewport:n?.viewport??null,physicalPhoneVerified:false,actualWebGLContext:(()=>{try{const gl=window.__r116ActualWebGL;if(!gl||gl.canvas!==c)return {observed:false};return {observed:true,drawingBuffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],defaultContextAntialias:gl.getContextAttributes()?.antialias??null,internalMSAARenderbufferObserved:false,configuredNoAAIsSourceSettingNotGPUMeasurement:true};}catch(_){return {observed:false};}})()}:null,overlay:!!document.querySelector('main[data-actual-r53-spacing-three]'),serviceWorker:!!navigator.serviceWorker?.controller,actualGLTargetWitness:window.__r127GLWitness??null,touches:window.__nativeOnlyTouches??[]};}"
PASSIVE=r"""{
const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...rest){const gl=Reflect.apply(orig,this,[kind,...rest]);if(kind==='webgl2'&&gl&&this.id==='canvas'){window.__r116ActualWebGL=gl;r127ObserveCurrentWebGL(gl);}return gl;};
window.__nativeOnlyTouches=[];window.__r116PassiveInput=[];
for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel'])addEventListener(type,e=>{
 const t=performance.now(),c=document.getElementById('canvas'),isPointer=type.startsWith('pointer'),p=window.ValleyCrownR90FourNativeAim??null;
 const points=isPointer?[{x:e.clientX,y:e.clientY,id:e.pointerId}]:Array.from(e.changedTouches??[],z=>({x:z.clientX,y:z.clientY,id:z.identifier}));
 // Record the DOM event first. Native snapshot callbacks are not needed to
 // observe transport delivery and cannot prevent that observation.
 const row={type,trusted:e.isTrusted,pointerType:isPointer?e.pointerType:'touch',x:points[0]?.x??null,y:points[0]?.y??null,target:e.target?.id||'',browserMs:t,points,actualDomHit:points.length>0&&points.every(z=>document.elementFromPoint(z.x,z.y)===c),actualCurrentCompact:p?{sequence:p.sequence,tick:p.tick,model_instance:p.model_instance,ageMs:t-p.published_browser_ms,ready:p.ready}:null,actualCurrentNativeScope:null};
 window.__r116PassiveInput.push(row);
 if(isPointer&&(type==='pointerdown'||type==='pointerup'))window.__nativeOnlyTouches.push(row);
 try{row.actualCurrentNativeScope=window.ValleyCrownR150NativeScope?.()??null;}catch(_){row.scopeError=true;}
},{capture:true,passive:true});
}"""
OPENING_QUALITY_JS="q=>{const n=q.title,e=n?.native_environment,p=n?.native_original_cobblestone;const quality=n?.r126_native_render_quality;return n?.active&&n.tick>=40&&quality?.schema==='vc-r126-bounded-native-ssaa/1'&&quality.explicit_private_mode===true&&quality.actual_manual_override===false&&quality.actual_scale_property===1.25&&quality.auto_selected_scale===1.25&&quality.native_input_projection_changed===false&&quality.actual_canvas_backing?.[0]===960&&quality.actual_canvas_backing?.[1]===540&&quality.requested_internal_pixel_dimensions?.[0]===1200&&quality.requested_internal_pixel_dimensions?.[1]===675&&n.native_organic_courtyard?.actual_current_retired_paving?.some(x=>x.seat===0&&x.actual_existing_gate_stone_pixels===2048&&x.actual_original_query_body_retained&&x.actual_occupied_cells===81)&&n.native_tactical_camera?.applied&&n.native_hud?.actual_mounted&&!n.native_hud?.actual_geometry_hold&&n.native_hud?.actual_native_command_identity_retained===true&&n.native_hud?.actual_controls?.minimap?.name==='TacticalMap'&&n.native_hud?.actual_controls?.minimap?.rect?.[2]===184&&n.native_hud?.actual_controls?.minimap?.rect?.[3]===199&&n.native_hud?.actual_controls?.select_worker?.name==='R119SelectVisibleWorker'&&n.native_hud?.actual_controls?.select_worker?.rect?.[2]===54&&n.native_hud?.actual_controls?.select_worker?.rect?.[3]===54&&e?.forest_staged_work?.actual_source_loaded_only&&e?.forest_staged_work?.phase==='ready'&&!e?.forest_staged_work?.partial_mesh_mount_allowed&&e?.forest_staged_work?.actual_trace?.filter(x=>x.operation==='grove_atomic_full_mount'&&x.completed)?.length>=2&&e?.native_authored_forest_pilot_enabled&&!e?.native_authored_forest_admitted&&e?.ground_composition_profile==='vc-r98-coherent-native-landscape/1'&&e?.ground_boundary_profile==='vc-r101-continuous-broad-legal-decor/1'&&e?.ground_photo_response_profile==='vc-r130-authentic-biome-material-footprint/1'&&e?.actual_normal_maps_bound&&n.native_hd?.native_ground_actual_bound&&n.native_hd?.ground_source_pixels?.[0]===2048&&n.native_hd?.ground_source_pixels?.[1]===2048&&n.native_hd?.ground_source_sha256?.[0]==='8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'&&n.native_hd?.ground_source_sha256?.[1]==='e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'&&e?.normal_source_sha256?.[0]==='df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'&&e?.normal_source_sha256?.[1]==='e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e'&&e?.actual_leaf_mip_textures_bound&&e?.forest_tiny_mip_coverage_derivative?.actual_current_complete_derivative_groves_bound&&e?.actual_hd_bark_mip_textures_bound&&e?.actual_leaf_source_dimensions?.beech===2048&&e?.actual_leaf_source_dimensions?.spruce===2048&&[1,4].every(id=>e?.actual_current_groves?.some(g=>g.id===id&&g.actual_top_source_alpha_preserved===true&&g.actual_tiny_mip_coverage_derivative_bound===true&&g.source_color_grade_alpha_preserved===false&&g.triangles===37114&&g.surface_count===6&&g.trees===5&&g.actual_2k_surface_texture_groups?.actual_all_bound&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_materials_bound===true&&g.actual_2k_surface_texture_groups?.actual_r126_leaf_wrap_rows?.length===3))&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&p?.actual_bound&&p?.actual_authorized_aux_shader_enabled&&p?.actual_aux_bound&&p?.actual_rows?.diff?.actual_pixels?.[0]===2048&&e?.normal_source_pixels?.[0]===2048&&e?.normal_source_pixels?.[1]===2048;}"
ART_JS="q=>{const n=q.title,h=n?.native_hud,k=n?.r126_native_field_skin,route=n?.native_command_route_trace;return n?.active&&n.tick>=40&&h?.actual_mounted&&!h?.actual_geometry_hold&&h.actual_native_command_identity_retained&&k?.actual_mounted&&k.actual_map_original&&k.actual_commands_original&&k.actual_map_square&&k.actual_map_area?.[2]>=166&&k.actual_native_icons?.worker?.actual_icon&&k.actual_native_icons.worker.actual_atlas_source==='res://ui/folios/command-folio-atlas.png'&&JSON.stringify(k.actual_native_icons.worker.actual_atlas_region)==='[404,259,88,122]'&&route?.schema==='vc-r123-native-command-routing-trace/1'&&route.observation_only===true&&route.native_command_dispatch_unchanged===true&&route.synthetic_input===false&&currentStableTrace(q)&&privatePilotFlags(q);}"
PASSIVE=(D/'webgl-actual-target-witness.js').read_text()+PASSIVE
WITNESS_JS=(D/'fresh-witness-functions.js').read_text()
# Browser-only passive state and current exact points; no command injection.
GLUE_JS=r'''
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
'''
class Session:
 def __init__(self,page,cdp,result,persist,deadline):
  self.page=page;self.cdp=cdp;self.r=result;self.persist=persist;self.deadline=deadline;self.ident=None;self.current=None;self.used=set();self.include_terrain=False
 def remain(self,cap=90000):
  ms=min(cap,int((self.deadline-time.monotonic())*1000));need(ms>100,'absolute bounded 8min session cap');return ms
 def checkpoint(self,label,**info):
  self.r['checkpoints'].append({'phase':label,'elapsed_ms':(time.monotonic()-self.r['_started'])*1000,**info});self.persist()
 def wait(self,label,predicate,cap=90000,args=None):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  # One strict native/art sample per completed phase, not a separate
  # race-prone page.evaluate after wait readiness. Predicate reads only q.
  ident=value_js(self.ident);arg=value_js(args)
  expr="()=>{"+WITNESS_JS+"\n"+GLUE_JS+";const gate=q=>same(q,"+ident+")&&("+predicate+")(q,"+arg+")===true;return captureOneAtomicCurrentNativeSample("+(READ.replace("NativeOnlyReadback?.()","NativeOnlyReadback?.(true)") if self.include_terrain else READ)+",gate,{requireArtStamp:true,targetBacking:"+value_js(list(CAPTURE_BACKING))+",phaseLabel:"+value_js(label)+"});}"
  try:
   h=self.page.wait_for_function(expr,timeout=self.remain(cap),polling=700);o=h.json_value()
   self.r['last_atomic_witness']=o;self.persist()
   need(o['actualWitness']['all'] and o['actualWitness']['artReady'] and o['actualWitness']['actualSameTaskReadAndGate'],'actual strict same-task native witness')
   q=o['q']
   need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error during '+label)
   if self.ident is not None:need(identity(q)==self.ident,'same exact real native model/session')
   self.current=q
   self.checkpoint(label,tick=tick(q),native_session=identity(q),witness=o['actualWitness'],hud=hud(q),market_witness=q['title'].get('native_paid_market_witness'))
   return q
  except Exception:
   try:self.r['last_failed_witness_diagnostic']=self.page.evaluate("()=>window.__vcCurrentNativeWitnessDiagnostic??null")
   except Exception:pass
   try:self.r['last_failed_passive_input']=self.page.evaluate("()=>({pointer:window.__nativeOnlyTouches??[],all:window.__r116PassiveInput??[],nativeTrace:window.ValleyCrownSpacingReadback?.actual_native_direct_touch_trace??null,actualNativeCommandRoute:window.ValleyCrownSpacingReadback?.native_command_route_trace??null})")
   except Exception:pass
   self.r['blocked_phase']=label;self.persist();raise
 def direct_touch(self,label,p,before,q=None):
  # One explicit CDP trusted touch pair, no Playwright synthetic DOM events.
  # Command acknowledgement alone is not proof of actual DOM delivery.
  transport={'point':p,'before_pointer_events':before,'attempted':True,'cdp_acks':[],'delivery_observed':False}
  self.r.setdefault('actual_transport_receipts',{})[label]=transport;self.persist()
  start=time.monotonic_ns();self.remain()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':float(p[0]),'y':float(p[1]),'id':0,'radiusX':1,'radiusY':1,'force':1}]})
  transport['cdp_acks'].append({'type':'touchStart','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  transport['cdp_acks'].append({'type':'touchEnd','elapsed_ms':(time.monotonic_ns()-start)/1e6});self.persist()
  # Observe DOM delivery independently of the heavyweight native semantic gate.
  # This read-only wait never sends another physical input or changes selection.
  try:
   h=self.page.wait_for_function("(before)=>{const p=window.__nativeOnlyTouches??[],all=window.__r116PassiveInput??[];return p.length>=before+2?{pointer:p.slice(before),all}:false;}",arg=before,timeout=self.remain(15000),polling=250)
   observed=h.json_value()
  except Exception as e:
   transport['delivery_wait_error']=repr(e)
   try:observed=self.page.evaluate("(before)=>({pointer:(window.__nativeOnlyTouches??[]).slice(before),all:window.__r116PassiveInput??[]})",before)
   except Exception as ee:transport['delivery_evidence_error']=repr(ee);observed=None
  transport['actual_observed_events']=observed;self.persist()
  events=(observed or {}).get('pointer',[])
  valid=(len(events)==2 and [z['type'] for z in events]==['pointerdown','pointerup'] and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and z['actualDomHit'] and math.hypot(z['x']-p[0],z['y']-p[1])<=2 for z in events))
  transport['delivery_observed']=bool(valid);self.persist()
  need(valid,'actual trusted canvas transport unconfirmed: '+label)
  return before
 def tap(self,label,q,target):
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  need(label not in self.used,'never repeat attempted real action '+label);self.used.add(label)
  p=target['point'];need(len(p)==2 and all(math.isfinite(float(x)) for x in p),'observed current real point')
  before=len(q['touches']);self.checkpoint('attempt_'+label,point=p,native_tick=tick(q),actual_target=target,pointer_events_before=before)
  return self.direct_touch(label,p,before,q)
 def check_events(self,label,q,before,expected=2):
  events=q['touches'][before:];need(len(events)==expected and all(z['trusted'] and z['pointerType']=='touch' and z['target']=='canvas' and z['actualDomHit'] for z in events),'actual trusted canvas event receipt '+label)
  need(sum(z['type']=='pointerdown' for z in events)==expected//2 and sum(z['type']=='pointerup' for z in events)==expected//2,'actual trusted down/up pairs '+label)
  self.r['actual_input_receipts'][label]=events;self.persist()
  return events
 def command(self,label,action,after,category=None,cap=60000):
  # Only current visible enabled native controls via genuine existing
  # callbacks. Each navigation action is distinct and at most once/phase.
  options=[action,'deck_open']
  if category:options.append(category)
  visited=set()
  for step in range(3):
   q=self.wait(label+'_available_'+str(step)," (q,args)=>cmd(q,args)",cap=cap,args=[a for a in options if a not in visited])
   target=q['actualActionTarget'];chosen=target['action'];visited.add(chosen)
   if chosen==action:
    need(chosen=='barracks' and target['routeSerial']>=0 and target['instance'],'current exact native barracks trace and target before physical tap')
    chosen_worker=hud(q)['selected'];need(len(chosen_worker)==1,'one actual selected native worker')
    b=self.tap(label,q,target)
    q2=self.wait(label+'_confirmed',"(q,args)=>q.touches.length>=args.minEvents&&exactBarracksArm(q,args)",cap=cap,args={'minEvents':b+2,'priorSerial':target['routeSerial'],'instance':target['instance'],'worker':chosen_worker[0],'logical':[target['rect'][0]+target['rect'][2]/2,target['rect'][1]+target['rect'][3]/2]})
    self.check_events(label,q2,b);self.r['actual_barracks_arm_trace']=q2['actualNativeArmTrace'];self.persist();return q2
   b=self.tap(label+'_navigate_'+chosen,q,target)
   q2=self.wait(label+'_navigated_'+chosen,"(q,args)=>q.touches.length>=args&&true",cap=15000,args=b+2)
   self.check_events(label+'_navigate_'+chosen,q2,b)
  raise ValueError('current genuine command not exposed after bounded real navigation '+action)
 def worker(self,label):
  q=self.wait(label+'_fixed_hud_ready',"""(q)=>{const f=q.title.native_fixed_worker_selection,h=q.title.native_hud;
   if(H(q).selected.length!==0||H(q).facility!==-1||H(q).pending!==''||f?.schema!=='vc-r119-native-current-fixed-worker-selection/1'||f.actual_name!=='R119SelectVisibleWorker'||!f.actual_visible||!f.actual_enabled||f.actual_pressed_connections!==1||!f.actual_current_eligible_ids?.length||f.bridge_action_added||!f.actual_scope_diagnostic?.eligible_scope||f.actual_scope_diagnostic?.web_runtime!==true||f.actual_scope_diagnostic?.actual_native_surface_web!==true||!f.actual_scope_diagnostic?.native_local_bridge_not_external||h.actual_geometry_hold)return false;
   const rect=f.actual_rect,safe=h.actual_safe_rect;if(!rect||!safe||rect[0]<safe[0]||rect[1]<safe[1]||rect[0]+rect[2]>safe[0]+safe[2]||rect[1]+rect[3]>safe[1]+safe[3])return false;
   const cv=q.nativeCanvas.rect,v=q.title.viewport;if(rect[2]*cv[2]/v[0]<44||rect[3]*cv[3]/v[1]<44)return false;
   const pt=css(q,[rect[0]+rect[2]/2,rect[1]+rect[3]/2]);if(!hit(pt))return false;
   q.actualActionTarget={point:pt,rect,action:'fixed_native_visible_worker_button',actual_current_eligible_ids:f.actual_current_eligible_ids,prior_selection:f.actual_last_native_selection};return true;}""",cap=60000)
  target=q['actualActionTarget'];b=self.tap(label,q,target)
  prior=target.get('prior_selection') or {}
  q2=self.wait(label+'_actual_fixed_callback',"""(q,args)=>{const f=q.title.native_fixed_worker_selection,r=f?.actual_last_native_selection;
   return q.touches.length>=args.events&&r?.actual_pressed&&r.authority==='native_local_selection_only'&&r.model_instance===native(q).presentation_lease.offer.model_instance&&r.actual_own_visible_at_press&&r.actual_cargo===0&&r.actual_mode!=='build'&&r.actual_bank_unchanged&&r.actual_actor_unchanged&&r.native_tick_before===r.native_tick_after&&r.native_tick_after>=args.beforeTick&&JSON.stringify(r)!==JSON.stringify(args.prior)&&r.actual_selected_before.length===0&&r.actual_selected_after.length===1&&r.actual_selected_after[0]===r.actor&&H(q).selected.length===1&&H(q).selected[0]===r.actor&&H(q).facility===-1&&H(q).pending==='';}""",cap=30000,args={'events':b+2,'beforeTick':tick(q),'prior':prior})
  self.check_events(label,q2,b)
  r=q2['title']['native_fixed_worker_selection']['actual_last_native_selection']
  self.r[label+'_actual_fixed_gui_receipt']=r;self.persist()
  return r['actor'],q2
 def pan(self,label,q,target):
  # At most one real two-finger translation per distinct placement or
  # framing need. No direct camera callback, no bridge command. Browser
  # trusted native pointer traces and actual camera change required.
  need(not self.r['source_errors'] and not self.r['page_errors'],'actual source error before '+label)
  need(label not in self.used,'never repeat camera gesture '+label);self.used.add(label)
  vp=q['title']['viewport'];p=target
  dx=max(-145,min(145,vp[0]*.5-p[0]));dy=max(-145,min(145,vp[1]*.47-p[1]))
  boxes=hud(q)['world_input_exclusions'];rect=q['nativeCanvas']['rect']
  def free(pt):return 22<pt[0]<vp[0]-22 and 22<pt[1]<vp[1]-22 and not any(b[0]-5<=pt[0]<=b[0]+b[2]+5 and b[1]-5<=pt[1]<=b[1]+b[3]+5 for b in boxes)
  pair=None
  for y in (175,220,265,310):
   for x in (280,400,540,660):
    pts=[[x-40,y],[x+40,y]]
    if all(free([p[0]+dx*t,p[1]+dy*t]) for p in pts for t in (0,.25,.5,.75,1)):
     pair=pts;break
   if pair:break
  need(pair is not None and math.hypot(dx,dy)>10,'no safe current ordinary two-finger pan corridor')
  def css(p):return [rect[0]+p[0]*rect[2]/vp[0],rect[1]+p[1]*rect[3]/vp[1]]
  before=len(q['touches']);cam=q['readback']['native']['view'];self.checkpoint('attempt_'+label,world_camera_before=cam,translation=[dx,dy],points=pair)
  def pts(t):return [{'x':css([p[0]+dx*t,p[1]+dy*t])[0],'y':css([p[0]+dx*t,p[1]+dy*t])[1],'id':i,'radiusX':4,'radiusY':4,'force':1} for i,p in enumerate(pair)]
  self.remain();self.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pts(0)})
  for f in (.2,.4,.6,.8,1):self.cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':pts(f)})
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  q2=self.wait(label+'_observed',"(q,args)=>q.touches.length>=args.events&&JSON.stringify(native(q).view.focus)!==JSON.stringify(args.focus)",cap=25000,args={'events':before+4,'focus':cam['focus']})
  self.check_events(label,q2,before,expected=4);return q2
 def placement(self,label,kind,worker,cell,cost):
  q=self.wait(label+'_local_preflight',"(q,args)=>{const x=W(q)?.actual_visible_plot;return x?.kind===args.kind&&x.worker===args.worker&&x.cell[0]===args.cell[0]&&x.cell[1]===args.cell[1]&&x.actual_visible_local_preflight===true&&x.actual_tick===q.title.tick;}",cap=60000,args={'kind':kind,'worker':worker,'cell':cell})
  local=q['title']['native_paid_market_witness']['actual_visible_plot']
  if not local['tap_ready']:q=self.pan(label+'_local_pan',q,local['projected_point'])
  q=self.wait(label+'_actual_ground_target',"(q,args)=>{const x=W(q)?.actual_visible_plot;return x?.kind===args.kind&&x.worker===args.worker&&x.cell[0]===args.cell[0]&&x.cell[1]===args.cell[1]&&x.tap_ready===true&&x.actual_visible_local_preflight===true&&x.actual_tick===q.title.tick&&groundTarget(q,x);}",cap=30000,args={'kind':kind,'worker':worker,'cell':cell})
  self.r['actual_paid_plot_projection']={'camera':q['readback']['native']['view'],'logical':q['actualActionTarget']['logical'],'cell':cell,'actual_preflight':q['actualActionTarget']};self.persist()
  b=self.tap(label,q,q['actualActionTarget'])
  q2=self.wait(label+'_paid_atomically',"(q,args)=>q.touches.length>=args.events&&paid(q,args.kind,args.cost,args.cell)&&H(q).pending===''&&native(q).sites.some(s=>s.id===q.actualPaidCallback.paid_site.id&&s.owner===0&&s.kind===args.kind)",cap=30000,args={'events':b+2,'kind':kind,'cost':cost,'cell':cell})
  self.check_events(label,q2,b)
  pay=q2['actualPaidCallback'];need(pay['paid_site']['builder']==worker,'same real paid builder')
  self.r[label+'_actual_payment']=pay;self.persist()
  return pay['paid_site']['id'],q2

def one_visual(run,cdp,out,result,persist,phase,before_pred,after_pred,args=None,expected_view=None):
 attempts=result.setdefault('actual_capture_attempts',[]);need(phase not in attempts,'one distinct real compositor capture only')
 pre=run.wait(phase+'_before_capture',before_pred,cap=75000 if phase=='opening' else (55000 if phase=='ridge' else 25000),args=args)
 result[phase+'_capture_pre']=pre;persist()
 if expected_view is not None:need(pre['readback']['native']['view']==expected_view,'exact prior R139 opening camera')
 attempts.append(phase);result['cdp_capture_attempted']=True;persist()
 img=out/('actual-r150-'+phase+'-native-battlefield-960x540.png')
 start=time.monotonic_ns();run.remain()
 raw=base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True,'captureBeyondViewport':False})['data'],validate=True)
 need(raw.startswith(b'\x89PNG\r\n\x1a\n'),'actual CDP PNG');img.write_bytes(raw)
 with Image.open(img) as im:need(im.format=='PNG' and im.size==CAPTURE_BACKING,'actual compositor960x540');im.verify()
 shots=result.setdefault('actual_screenshots',{});shot={'path':img.name,'sha256':sha(img),'raster':list(CAPTURE_BACKING),'actual_browser_pixels':True,'phase':phase,'qualified':False,'capture_method':'CDP actual compositor fromSurface true','duration_ms':(time.monotonic_ns()-start)/1e6};shots[phase]=shot;result['actual_raster']=True;persist()
 post=run.wait(phase+'_after_capture',after_pred,cap=35000,args=args);result[phase+'_capture_post']=post;persist()
 need(identity(pre)==identity(post)==run.ident and pre['readback']['native']['view']==post['readback']['native']['view'] and pre['nativeCanvas']==post['nativeCanvas'] and not result['source_errors'] and not result['page_errors'],'exact same native model/camera/backing bracket')
 if expected_view is not None:need(post['readback']['native']['view']==expected_view,'same exact prior opening camera post capture')
 if phase in ('opening','close_armored'):
  p=pre['actualOptionalSpear'];z=post['actualOptionalSpear']
  need(p['native_actor']['id']==z['native_actor']['id']==8,'actual same visible current native source role before/after')
  shot['actual_actor_source_bracket']={'before':p,'after':z,'actual_actor_pixel_bounds_unobserved':True,'whole_body_hd_claim':False}
  if phase in ('opening','close_armored'):
   shot['actual_native_center_projection_bracket']=[pre['actualProjectedActorCenter'],post['actualProjectedActorCenter']]
  shot['scope']='actual current original native spear id8 body/leather349/chainmail672 sources bound; no exact actor pixel bounds or whole-body HD; 960x540 software raster'
 else:
  p=pre['actualRidgeWitness'];z=post['actualRidgeWitness'];need(p['actualOnscreenCells']==z['actualOnscreenCells'] and p['actualCurrentRidgeCells']==z['actualCurrentRidgeCells'],'same genuinely current visible ridge cells before/after')
  shot['actual_ridge_bracket']={'before':p,'after':z,'actual_matched_prior_r139_ridge_raster':False}
  shot['scope']='actual native scout-revealed existing blocked ridge visible in current authorized cells; not prior matched art comparison'
 shot.update({'qualified':True,'actual_native_tick_bracket':[tick(pre),tick(post)],'exact_image_tick_not_observed':True,'phone_verified':False})
 if phase=='opening':result['screenshot']=shot
 persist()
 return True

def real_close_armored(run,cdp,out,result,persist):
 q=run.wait('close_gesture_current',"q=>currentArmoredSpear(q)!==null&&H(q).selected.length===0&&H(q).pending===''",cap=15000)
 cam=q['readback']['native']['view'];vp=q['title']['viewport'];boxes=hud(q)['world_input_exclusions'];target=q['nativeCanvas']['rect']
 def free(pt):return 25<pt[0]<vp[0]-25 and 25<pt[1]<vp[1]-25 and not any(b[0]-5<=pt[0]<=b[0]+b[2]+5 and b[1]-5<=pt[1]<=b[1]+b[3]+5 for b in boxes)
 center=None
 # Spread two actual touches symmetrically around a clear viewport point.
 for y in (220,260,300):
  for x in (400,480,560):
   if all(free([x+sign*d,y]) for sign in (-1,1) for d in (35,48,60,72,84)):center=[x,y];break
  if center:break
 need(center is not None,'ordinary clear two-finger zoom corridor')
 def points(d):return [{'x':target[0]+(center[0]+sign*d)*target[2]/vp[0],'y':target[1]+center[1]*target[3]/vp[1],'id':i,'radiusX':4,'radiusY':4,'force':1} for i,sign in enumerate((-1,1))]
 prior=len(q['touches']);run.checkpoint('attempt_close_pinch',actual_camera_before=cam,actual_gesture_center=center)
 run.remain();cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':points(35)})
 for d in (48,60,72,84):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':points(d)})
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 max_size=cam['orthographic_size']*.90
 q2=run.wait('actual_close_pinch_observed',"(q,args)=>q.touches.length>=args.events&&native(q).view.orthographic_size>=12&&native(q).view.orthographic_size<=args.maxSize&&H(q).selected.length===0&&H(q).pending===''",cap=20000,args={'events':prior+4,'maxSize':max_size})
 run.check_events('close_pinch',q2,prior,expected=4)
 result['actual_close_gesture_camera']={'before':cam,'after':q2['readback']['native']['view'],'actual_native_zoom_min':12};persist()
 return one_visual(run,cdp,out,result,persist,'close_armored',"(q,args)=>closeCaptureReady(q,args)","(q,args)=>closeCaptureReady(q,args)",{'maxSize':max_size})

def real_scout_ridge(run,cdp,out,result,persist,mask):
 # One round of ordinary native scout input; no artificial fog, spawn or camera.
 q=run.wait('scout_current_actor_target',"q=>scoutActorTarget(q)",cap=20000)
 b=run.tap('select_scout',q,q['actualActionTarget']);q2=run.wait('scout_selected_actual',"(q,n)=>q.touches.length>=n&&H(q).selected.length===1&&H(q).selected[0]===8&&H(q).pending===''",cap=20000,args=b+2);run.check_events('select_scout',q2,b)
 target=[60,51] # independently proven prior legal native ordinary scout destination
 q=run.wait('scout_minimap_target',"(q,args)=>minimapScoutTarget(q,args)",cap=15000,args=target)
 b=run.tap('scout_minimap_camera',q,q['actualActionTarget']);q2=run.wait('scout_camera_actual',"(q,args)=>q.touches.length>=args.events&&H(q).selected.length===1&&H(q).selected[0]===8&&Math.hypot(native(q).view.focus[0]-args.target[0]*.85,native(q).view.focus[2]-args.target[1]*.85)<2",cap=20000,args={'events':b+2,'target':target});run.check_events('scout_minimap_camera',q2,b)
 q=run.wait('scout_current_ground_target',"(q,args)=>scoutGroundTarget(q,args)",cap=15000,args=target)
 b=run.tap('scout_ordinary_move',q,q['actualActionTarget'])
 q2=run.wait('scout_native_order_observed',"(q,args)=>q.touches.length>=args.events&&native(q).actors.some(a=>a.id===8&&a.kind==='spear'&&a.seat===0&&a.mode==='move')",cap=20000,args={'events':b+2});run.check_events('scout_ordinary_move',q2,b)
 result['actual_scout_move_native']=next(x for x in q2['readback']['native']['actors'] if x['id']==8);persist()
 run.include_terrain=True
 # Fresh authoritative current fog and ridge geometry only; never reveal hidden mask to native or move again.
 return one_visual(run,cdp,out,result,persist,'ridge',"(q,mask)=>ridgeReady(q,mask)","(q,mask)=>ridgeReady(q,mask)",mask)

def main():
 from playwright.sync_api import sync_playwright
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=pathlib.Path);ap.add_argument('out',type=pathlib.Path);ap.add_argument('--stage-sha',required=True);ap.add_argument('--source-receipt',type=pathlib.Path,required=True);ap.add_argument('--source-sha',required=True);ap.add_argument('--import-receipt',type=pathlib.Path,required=True);ap.add_argument('--import-sha',required=True);ap.add_argument('--actual-source-files',type=pathlib.Path,required=True);ap.add_argument('--actual-import-files',type=pathlib.Path,required=True);ap.add_argument('--export-receipt',type=pathlib.Path,required=True);ap.add_argument('--close-armored',action='store_true');ap.add_argument('--scout-ridge',action='store_true');ap.add_argument('--chromium',default='/tmp/chromium');a=ap.parse_args()
 st=a.stage.resolve();rp=st/'stage-receipt.json';need(a.stage_sha=='f325e1822d2fe009e986c9c616514b097711093dd0216b9cf3b9f6ce4b2550b9' and sha(rp)==a.stage_sha,'exact actual sealed R150 stage receipt');s=json.loads(rp.read_text())
 need(s['schema']=='vc-r150-native-only-stage-receipt/1' and s['private'] and not s['public'] and s['native_only_private'] and s['entry']=='frontier-four-r150-native-playable-private.html','exact private R150 native route')
 need(a.source_sha=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441' and a.import_sha=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4' and sha(a.source_receipt)==a.source_sha and sha(a.import_receipt)==a.import_sha and sha(a.export_receipt)==s['actual_export_sha256']=='01131653f2cd5d2228439d2fd246eb3221dee855e953f34c72dac1a2a6086b56','exact R143 source/import and actual R150 export')
 pin=json.loads((D/'frozen-pins.json').read_text());expected_source=SOURCE/'actual-source-files.json';expected_import=SOURCE/'actual-import-files.json'
 need(sha(expected_source)=='6b259e78bba5b6b764707afd36a35b7b9dc33d87b2b14027acf56691ba32845f' and sha(expected_import)=='3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b','exact imported R143 manifests')
 source_rows=json.loads(a.actual_source_files.read_text());import_rows=json.loads(a.actual_import_files.read_text())
 need(source_rows==json.loads(expected_source.read_text()) and import_rows==json.loads(expected_import.read_text()),'actual imported 2433 source/788 import maps exactly current R143')
 imported=json.loads(a.import_receipt.read_text());need(imported.get('actual_import_exit')==0 and imported.get('godot_version')=='4.6.3.stable.official.7d41c59c4' and imported.get('source_receipt_sha256')==a.source_sha and imported.get('public') is False and imported.get('schema')=='vc-r143-four-chainmail-ridge-actual-import/1' and imported.get('source_count')==2433 and imported.get('import_count')==788 and imported.get('source_files_sha256')==sha(a.actual_source_files) and imported.get('import_files_sha256')==sha(a.actual_import_files),'actual successful exact R143 source import')
 prior=json.loads((PRIOR/'receipt.json').read_text());need(sha(PRIOR/'receipt.json')=='dc999b38d25b74419ca4bb48a1296a36b8eef15f20b64866880e9fb4a4dbae4e' and prior['screenshot']['qualified'] and sha(PRIOR/prior['screenshot']['path'])=='3ee7d1032dfa77c08685dc30de06ff237c4e3ebb109d5c96d5bf96eedc2391a9' and prior['opening_capture_pre']['readback']['native']['view']==prior['opening_capture_post']['readback']['native']['view'],'exact previously captured R139 camera and raster')
 prior_view=prior['opening_capture_pre']['readback']['native']['view']
 ridge_raw=D.parent/'vc-r134-four-authoritative-ridge-private-source'/'actual-native-receipt.json';need(sha(ridge_raw)=='6d78ff20380131d6e7aa8440235d794bcaf2428ad382ec78a09fa62a0ce6f5ec','exact prior native immutable ridge mask receipt')
 mask=json.loads(ridge_raw.read_text())['actual']['actual_selected_ridge_cells'];need(len(mask)==1800,'exact prior observed ridge mask row count')
 ex=json.loads(a.export_receipt.read_text());need(ex['schema']=='vc-r150-private-native-only-actual-export/1' and ex['actual_export'] and ex['native_only_private'] and not ex['public'] and ex['pack_sha256']==s['pack_sha256'] and ex['source_receipt_sha256']==a.source_sha and ex['actual_import_receipt_sha256']==a.import_sha,'exact stage pack linked to imported current source')
 files=s['files'];need(set(files)=={x.relative_to(st).as_posix() for x in st.rglob('*') if x.is_file() and x!=rp},'actual closed stage file tree')
 for n,row in files.items():
  f=st/n;need(not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256'],'exact actual stage file '+n)
 m=json.loads((st/'native-only-manifest.json').read_text());need(sha(st/'native-only-manifest.json')==s['manifest_sha256'] and m['pack']['sha256']==s['pack_sha256']=='119d5a211b6101c9855103a0a5b3f1308b968f08d87370d673ccf8b9f5d93db0' and m['native_art_proof_sha256']==s['actual_native_art_proof_sha256']=='e797ba43dee2641319346fd9b3a7115391dcec5503eca3cf7b0547f69321cbbc' and m['native_only_private'] and m['schema']=='vc-r150-private-native-only-stage/1' and m['wire']=='vc-r83-four-watchdog-pulse-transition/1' and m['profile']=='vc-r51-spacing-four/1' and m['geometry']=='v15_civic_crossroads_4p_geometry_v1' and m['model']=='vc-r50-timber-reserved-contacts/1','exact native stage manifest')
 # Validate actual staged boot args, not only claimed manifest or old native fixture.
 pilot_args=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot'];boot=st/'runtime/native-only-boot.mjs'
 boot_text=boot.read_text();matches=re.findall(r'args\s*:\s*\[(.*?)\]',boot_text,re.S)
 # Two equivalent exact forms only: literal quadruple or audited manifest spread.
 # The actual stage takes the spread path, with its own literal validation.
 canonical=lambda x:re.sub(r'\s+','',x).replace('"',"'")
 literal="'--main-pack',p.path,'--',"+",".join("'"+x+"'" for x in pilot_args)
 spread="'--main-pack',p.path,'--',...m.private_user_args"
 literal_guard="JSON.stringify(m.private_user_args)===JSON.stringify(["+",".join("'"+x+"'" for x in pilot_args)+"])"
 need(len(matches)==1,'one actual native startup args list')
 actual_args=canonical(matches[0]);actual_boot=canonical(boot_text)
 need(actual_args in (literal,spread),'exact explicit quadruple private native startup argument form')
 if actual_args==spread:
  need(m.get('private_user_args')==pilot_args and literal_guard in actual_boot and actual_boot.index(literal_guard)<actual_boot.index('args:['+spread+']'),'actual hash-bound manifest exact triple flags validated before spread startup')
 elif 'private_user_args' in m:need(m['private_user_args']==pilot_args,'exact private manifest user args')
 a.out.mkdir(exist_ok=False)
 started=time.monotonic();deadline=started+RUN_CAP_SECONDS
 result={'schema':'vc-r150-actual-current-chainmail-ridge-native-web-proof/1','actual_browser_run':True,'private':True,'public':False,'deployment':False,'phone_verified':False,'actual_prior_r139_paid_regression_not_repeated':True,'actual_barracks_arm_trace':None,'actual_barracks_paid':False,'actual_ordinary_barracks_70w':False,'explicit_requested_backing':list(CAPTURE_BACKING),'actual_raster':False,'actual_visual_capture_pass':False,'native_opening_pass':False,'full_product_pass':False,'cdp_capture_attempted':False,'checkpoints':[],'actual_input_receipts':{},'console_errors':[],'source_errors':[],'page_errors':[],'requests':[],'responses':[],'stage_sha256':a.stage_sha,'source_sha256':a.source_sha,'actual_source_files_sha256':sha(a.actual_source_files),'actual_import_files_sha256':sha(a.actual_import_files),'actual_private_boot_user_args':pilot_args,'actual_import_sha256':a.import_sha,'actual_export_sha256':s['actual_export_sha256'],'pack_sha256':s['pack_sha256'],'failure':None,'blocked_phase':None,'run_cap_seconds':RUN_CAP_SECONDS,'_started':started}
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
  with sync_playwright() as pw,tempfile.TemporaryDirectory(prefix='r116-paid-market-',dir=str(a.out)) as profile:
   env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
   ctx=pw.chromium.launch_persistent_context(profile,executable_path=a.chromium,headless=True,env=env,args=['--no-sandbox','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-gl=angle','--disable-dev-shm-usage','--no-proxy-server'],viewport={'width':CAPTURE_BACKING[0],'height':CAPTURE_BACKING[1]},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block',timeout=60000)
   page=ctx.pages[0] if ctx.pages else ctx.new_page()
   page.on('pageerror',lambda e:result['page_errors'].append(str(e)[:1000]))
   page.on('request',lambda r:result['requests'].append({'url':r.url,'method':r.method}))
   page.on('response',lambda r:result['responses'].append({'url':r.url,'status':r.status,'bytes':r.header_value('content-length')}))
   def console(msg):
    t=msg.text
    if msg.type=='error':result['console_errors'].append(t[:1500])
    if any(k in t.lower() for k in ['shader error','script error','shader compilation failed','shader compile error','unknown identifier in expression','error compiling shader','failed to compile shader','shader program linking failed','invalid shader','invalid call. nonexistent']):result['source_errors'].append(t[:1500]);persist()
   page.on('console',console)
   cdp=ctx.new_cdp_session(page);run=Session(page,cdp,result,persist,deadline)
   page.route('http**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
   page.add_init_script(PASSIVE);page.goto(origin+'/'+s['entry'],wait_until='domcontentloaded',timeout=run.remain(60000))
   page.wait_for_function("()=>{const r=window.ValleyCrownR150NativeOnlyReadback?.(),n=window.ValleyCrownSpacingReadback;return r?.booted&&n?.title&&!n.transition&&n.buttons?.length===1}",timeout=run.remain(100000),polling=500)
   q=page.evaluate(READ);t=q['title'];b=t['buttons'][0];c=q['nativeCanvas'];vw,vh=t['viewport'];x,y,w,h=b['rect']
   need(c['rect']==[0,0,*CAPTURE_BACKING] and [c['width'],c['height']]==list(CAPTURE_BACKING) and c['reportedDevicePixelRatio']==1 and c['effectiveBackingDpr']==[1,1],'actual title real native CSS/backing960x540, DPR1 before any tap')
   need(b['name']=='NewSpacingFour' and b['enabled'] and b['rect']==b['clip'] and not q['overlay'] and not q['serviceWorker'],'actual genuine NewSpacingFour')
   xy=[c['rect'][0]+(x+w/2)*c['rect'][2]/vw,c['rect'][1]+(y+h/2)*c['rect'][3]/vh]
   need(page.evaluate("p=>document.elementFromPoint(...p)?.id==='canvas'",xy),'actual title DOM canvas target')
   need(not result['source_errors'] and not result['page_errors'],'actual no source error before title')
   run.checkpoint('attempt_title',point=xy,actual_backing=c);run.direct_touch('title',xy,0)
   op=run.wait('actual_native_opening',"q=>("+ART_JS+")(q)&&("+OPENING_QUALITY_JS+")(q)&&actualLightingGate(q)",cap=130000)
   run.ident=identity(op);run.check_events('title',op,0);need(current_witness(op)['model_instance']==run.ident[1] and current_witness(op)['observation_only'],'actual passive native market observer mounted')
   result['native_opening_pass']=True;result['actual_opening_quality']={k:op['title'].get(k) for k in ['native_environment','r126_native_render_quality','r126_native_field_skin','r130_native_lighting','native_armored_spear_private','r137_command_grid_commit','native_command_route_trace']};result['actual_opening_gl_target_observation']=op.get('actualGLTargetWitness');result['optional_worker_opening_observation_unqualified']=op['title'].get('native_worker_detail');result['opening_native_identity']=run.ident;result['opening_tick']=tick(op);result['actual_pack_transfer']=any(x['url']==origin+'/'+m['pack']['path'] and x['status']==200 and x['bytes']==str(m['pack']['bytes']) for x in result['responses'])
   need(result['actual_pack_transfer'],'exact actual native pack transferred');persist()
   opening_pred="q=>("+ART_JS+")(q)&&("+OPENING_QUALITY_JS+")(q)&&actualLightingGate(q)&&actualOpeningCaptureReady(q)"
   one_visual(run,cdp,a.out,result,persist,'opening',opening_pred,opening_pred,expected_view=prior_view)
   result['actual_matched_prior_r139_camera']=True
   result['actual_visual_capture_pass']=True;persist()
   if a.close_armored:
    try:
     close_result=real_close_armored(run,cdp,a.out,result,persist)
     result['actual_close_armored_visual_pass']=close_result;persist()
    except Exception as optional:
     result['optional_close_hold']=repr(optional);result['optional_close_phase']=result.get('blocked_phase');result['blocked_phase']=None;persist()
   if a.scout_ridge:
    try:
     result['actual_ridge_visual_pass']=real_scout_ridge(run,cdp,a.out,result,persist,mask);persist()
    except Exception as optional:
     result['optional_ridge_hold']=repr(optional);result['optional_ridge_phase']=result.get('blocked_phase');result['blocked_phase']=None;persist()
   ctx.close()
 except Exception as exc:
  result['failure']=repr(exc);persist()
 finally:server.shutdown();server.server_close()
 result['actual_elapsed_seconds']=time.monotonic()-started
 result['pass']=bool(result.get('actual_visual_capture_pass') and result.get('actual_matched_prior_r139_camera') and not result['failure'] and not result['source_errors'] and not result['page_errors'] and result.get('actual_pack_transfer'))
 result['full_product_pass']=False;result.pop('_started',None);persist()
 print(json.dumps({k:result.get(k) for k in ['pass','actual_visual_capture_pass','actual_close_armored_visual_pass','actual_ridge_visual_pass','optional_close_hold','optional_ridge_hold','actual_elapsed_seconds','blocked_phase','failure']},indent=2))
 return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
