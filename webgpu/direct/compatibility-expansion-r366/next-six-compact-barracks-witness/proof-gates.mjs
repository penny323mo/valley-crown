// Source-only external browser witness predicates. Observation only;
// use actual CDP native touch events externally, never call game methods.
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const integer=n=>Number.isInteger(n);
const fresh=(r,now)=>r&&Number.isFinite(r.published_browser_ms)&&now-r.published_browser_ms>=0&&now-r.published_browser_ms<=1500;
const safeRect=(r,viewport)=>Array.isArray(r)&&r.length===4&&r.every(Number.isFinite)&&r[2]>=44&&r[3]>=44&&r[0]>=viewport[0]&&r[1]>=viewport[1]&&r[0]+r[2]<=viewport[0]+viewport[2]&&r[1]+r[3]<=viewport[1]+viewport[3];
export function titleSix(r,now){
 if(!fresh(r,now)||r.state!=='hub'||r.pending||!same(r.web_admission,[2,4,6])||!same(r.title_observation?.actual_current_hub,true)||!r.title_observation.actual_real_button_callbacks||!r.title_observation.actual_selected_button_consistent||!r.title_observation.actual_live_safe_geometry)return null;
 const b=r.buttons?.find(x=>x.action==='mode_6'&&x.name==='R158NativeMode6'&&x.actual_exact_connected_callback===true);
 return b&&safeRect(b.clip,r.viewport)?b:null;
}
export function startSelectedSix(r,now){
 if(!titleSix(r,now)||r.title_modes?.actual_selected_count!==6)return null;
 const b=r.buttons?.find(x=>x.action==='start_selected'&&x.actual_selected_count===6&&x.actual_exact_connected_callback===true);
 return b&&safeRect(b.clip,r.viewport)?b:null;
}
export function sixActive(r,n,now){
 if(!fresh(r,now)||!fresh(n,now)||r.pending||r.state!=='six_balanced_private'||r.current_count!==6||r.native_identity!=='v218_parallel_fronts_equal_service_model_v1'||r.geometry!=='v218_parallel_fronts_equal_service_geometry_v1'||r.seats!==6||r.keep_nodes!==6||r.bot_count!==5||r.human_seat!==0||r.width!==337||r.hex!==true||r.fog_size!==337*337||!(r.current_fog_nonzero>0&&r.current_fog_nonzero<r.fog_size&&r.explored_fog_nonzero>=r.current_fog_nonzero)||r.actual_no_save_button!==true||r.save_mode!=='fresh_only_codec_unqualified'||!r.static_resources?.authored_equal||!same(r.actual_initial_assigned_lane_contact_steps,[43,44,87])||r.actual_initial_iron_service_equal!==true)return false;
 const a=r.actual_route_release;
 if(!a||a.actual_model_instance!==r.model_instance||a.actual_router_epoch!==r.epoch||a.actual_tick_zero_at_router_release!==true||a.actual_process_off_before_release!==true||a.actual_gui_held_before_release!==true||a.actual_unhandled_input_held_before_release!==true||a.actual_process_running!==true||a.actual_input_released!==true)return false;
 return integer(r.tick)&&r.tick>0&&integer(n.tick)&&Math.abs(n.tick-r.tick)<=5&&n.active===true&&n.model_bound===true&&n.profile==='vc-r272-private-six-balanced-web/1'&&n.model===r.native_identity&&n.geometry===r.geometry&&n.actual_model_instance===r.model_instance&&n.route_epoch===r.epoch&&n.seats===6&&n.keep_nodes===6&&n.fog_size===r.fog_size&&n.width===337&&n.hex===true&&n.native_canvas_only===true&&n.renderer_created===false;
}
export function actualWorkerPickCandidate(r,n,now){
 if(!sixActive(r,n,now)||!r.input_allowed||!n.input_allowed||r.paused||n.paused||n.picked?.length!==0)return null;
 return n.own_current_worker_points?.find(a=>a.native_classifier_direct_id===a.id&&a.actual_model_tick===n.tick&&a.cargo===0&&a.mode!=='build'&&a.cell?.length===2&&a.point?.length===2&&a.point.every(Number.isFinite))??null;
}
export function actualWorkerSelected(r,n,id,now){
 return sixActive(r,n,now)&&r.input_allowed&&n.input_allowed&&same(n.picked,[id])&&r.own_selected?.length===1&&r.own_selected[0].id===id&&r.own_selected[0].own===true;
}
export function actualWorkerMove(r,n,id,origin,goal,now){
 return actualWorkerSelected(r,n,id,now)&&r.own_selected[0].mode==='move'&&same(r.own_selected[0].visible_goal,goal)&&!same(r.own_selected[0].cell,origin);
}
export function actualWorkerArrived(r,n,id,goal,now){
 return actualWorkerSelected(r,n,id,now)&&same(r.own_selected[0].cell,goal);
}
export function pauseReturn(r,n,now,action){
 if(!sixActive(r,n,now))return null;
 if(action!=='pause'&&!r.paused)return null;
 const b=r.buttons?.find(x=>x.action===action);
 return b&&safeRect(b.clip,r.viewport)?b:null;
}
