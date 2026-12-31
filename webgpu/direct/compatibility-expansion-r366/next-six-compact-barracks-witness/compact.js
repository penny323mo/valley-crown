// Browser-only observation. Poll current compact native aim with no calls into simulation.
function compactCandidate(cfg){
 const at=performance.now(),a=window.ValleyCrownR289CurrentAim,r=window.ValleyCrownR222NativeRoute,c=document.getElementById('canvas');
 if(!a||!r||!c||a.schema!=='vc-r289-native-current-touch-aim/1'||r.state!=='six_balanced_private'||r.pending||r.paused||!r.input_allowed||a.model!==cfg.model||r.model_instance!==cfg.model||a.route_epoch!==cfg.epoch||r.epoch!==cfg.epoch||a.pending!==(cfg.pending??'')||!Number.isFinite(a.published_browser_ms)||at-a.published_browser_ms<0||at-a.published_browser_ms>100||at-r.published_browser_ms<0||at-r.published_browser_ms>1500)return false;
 const dispatch=window.ValleyCrownR291NativeTouchDispatch;
 if(dispatch&&!(dispatch.schema==='vc-r291-native-unhandled-touch-dispatch/1'&&dispatch.model===cfg.model&&dispatch.route_epoch===cfg.epoch&&Number.isSafeInteger(dispatch.last_serial)&&dispatch.actual_native_handler_observed===true&&dispatch.actual_native_input_injected===false))return false;
 const baseline=dispatch?{actual_global_present:true,last_serial:dispatch.last_serial,model:dispatch.model,route_epoch:dispatch.route_epoch}:{actual_global_present:false,last_serial:0,model:cfg.model,route_epoch:cfg.epoch};
 const v=a.viewport,rect=c.getBoundingClientRect();
 if(!Array.isArray(v)||v.length!==4||!v.every(Number.isFinite)||v[2]<=0||v[3]<=0||rect.width!==1280||rect.height!==720||c.width!==1280||c.height!==720)return false;
 const js=JSON.stringify;
 if(cfg.selected!==null){
  if(js(a.picked)!==js([cfg.selected])||r.own_selected?.length!==1||r.own_selected[0].id!==cfg.selected||!r.own_selected[0].own||Math.abs(a.tick-r.tick)>5)return false;
  const actor=a.rows?.find(x=>x.id===cfg.selected&&x.cargo===0&&x.mode!=='build');
  if(!actor)return false;
  const n=window.ValleyCrownR122SixNativeReadback;
  if(!n||!n.input_allowed||n.paused||at-n.published_browser_ms<0||at-n.published_browser_ms>1500||n.actual_model_instance!==cfg.model||n.route_epoch!==cfg.epoch||js(n.ground)!==js(cfg.ground)||js(n.picked)!==js([cfg.selected]))return false;
  if(cfg.move===true){
   const p=cfg.goal.css;
   if(document.elementFromPoint(...p)?.id!=='canvas')return false;
   const cell=cfg.goal.cell,rad=n.radius,fog=atob(n.current_b64);
   if(actor.kind!=='spear'||n.pending!==''||Math.abs(n.tick-a.tick)>5||!cfg.goal.currentFog||fog.charCodeAt((cell[1]+rad)*n.width+cell[0]+rad)===0||n.world_input_exclusions?.some(([x,y,w,h])=>cfg.goal.logical[0]>=x&&cfg.goal.logical[0]<=x+w&&cfg.goal.logical[1]>=y&&cfg.goal.logical[1]<=y+h))return false;
   return {aim:{...a},route:{epoch:r.epoch,model:r.model_instance,sequence:r.sequence,own_selected:r.own_selected},actor,point:p,observed_browser_ms:at,actual_compact_age_ms:at-a.published_browser_ms,actual_dom_hit:true,actual_ground_projection:n.ground,dispatch_baseline:baseline};
  }
  // Candidate coordinates depend on the moving native worker. Select a real
  // eligible footprint in this exact current publication, not an old frozen one.
  // All prior freshness, selected actor cargo0, dispatch and geometry gates remain.
 const exactCompactBarracksMask=x=>{const c=x?.cell,rows=x?.actual_native_footprint;if(x?.footprint_count!==19||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||!Array.isArray(rows)||rows.length!==19||!rows.every(row=>Array.isArray(row.cell)&&row.cell.length===2&&row.cell.every(Number.isInteger)))return false;const got=rows.map(row=>`${row.cell[0]-c[0]},${row.cell[1]-c[1]}`).sort();return JSON.stringify(got)===JSON.stringify(["-2,0","-2,1","-2,2","-1,-1","-1,0","-1,1","-1,2","0,-2","0,-1","0,0","0,1","0,2","1,-2","1,-1","1,0","1,1","2,-2","2,-1","2,0"].sort());};
  const local=n.r316_native_local_placement;
  if(n.pending!=='barracks'||!Array.isArray(n.viewport)||n.viewport.length!==2||n.viewport[0]!==v[2]||n.viewport[1]!==v[3]||js(r.viewport)!==js(v)||local?.schema!=='vc-r316-visible-footprint-local-preview/1'||local.tick!==n.tick||local.kind!=='barracks'||local.native_legal_permission_claimed!==false||local.actual_candidate_scan_limit!==18||!Array.isArray(local.candidates)||local.candidates.length>3||Math.abs(n.tick-a.tick)>5||!Array.isArray(n.world_input_exclusions))return false;
  const candidates=local.candidates.filter(x=>x.kind==='barracks'&&x.cell?.length===2&&x.cell.every(Number.isInteger)&&js(x.cell)!=='[47,-119]'&&x.point?.length===2&&x.point.every(Number.isFinite)&&x.full_current_visible===true&&x.native_local_clear_only===true&&x.native_legal_permission_claimed===false&&x.known_reason_short===''&&x.known_reason_detail===''&&x.known_blocked_cells===0&&x.actual_static_road_cells?.length===0&&exactCompactBarracksMask(x)&&x.actual_native_footprint.every(y=>y.cell?.length===2&&y.cell.every(Number.isInteger)&&y.blockers?.length===0));
  for(const hit of candidates){
   const q=hit.point,p=[rect.x+(q[0]-v[0])*rect.width/v[2],rect.y+(q[1]-v[1])*rect.height/v[3]];
   if(q[0]<v[0]||q[1]<v[1]||q[0]>=v[0]+v[2]||q[1]>=v[1]+v[3]||p.some((v,i)=>v<32||v>(i===0?1280:720)-32)||document.elementFromPoint(...p)?.id!=='canvas'||n.world_input_exclusions.some(b=>!Array.isArray(b)||b.length!==4||!b.every(Number.isFinite)||q[0]>=b[0]&&q[0]<=b[0]+b[2]&&q[1]>=b[1]&&q[1]<=b[1]+b[3]))continue;
   // Native event classifier and event-time debit still independently verify
   // this exact goal, no admission or legal-permission conclusions from preview.
   const chosen={cell:[...hit.cell],logical:[...q],css:[...p],actualModelTick:n.tick,actualSelectedId:actor.id,actual_native_local_clear_footprint:hit,native_legal_permission_claimed:false};
   return {aim:{...a},route:{epoch:r.epoch,model:r.model_instance,sequence:r.sequence,own_selected:r.own_selected},actor,point:p,observed_browser_ms:at,actual_compact_age_ms:at-a.published_browser_ms,actual_dom_hit:true,actual_ground_projection:n.ground,actual_current_native_local_placement:hit,actual_local_preview_tick:n.tick,actual_chosen_ground_goal:chosen,dispatch_baseline:baseline};
  }
  return false;
 }
 if(a.picked?.length!==0)return false;
 const prev=window.__vcR289WitnessPrev;
 if(!prev||prev.model!==a.model||a.sequence>prev.sequence)window.__vcR289WitnessPrev={model:a.model,sequence:a.sequence,tick:a.tick,rows:a.rows};
 if(!prev||prev.model!==a.model||a.sequence<=prev.sequence||a.tick<=prev.tick)return false;
 const rows=a.rows?.filter(x=>x.native_classifier_direct_id===x.id&&x.stationary_across_ticks===true&&x.cargo===0&&x.mode!=='build'&&x.kind===(cfg.selectKind??'worker')&&(cfg.selectId==null||x.id===cfg.selectId)&&x.mode!=='build'&&x.point?.length===2&&x.point.every(Number.isFinite)).sort((i,j)=>Number(j.kind==='worker')-Number(i.kind==='worker')||i.id-j.id)??[];
 for(const actor of rows){
  const before=prev.rows?.find(x=>x.id===actor.id&&x.native_classifier_direct_id===x.id&&js(x.cell)===js(actor.cell));
  if(!before||Math.hypot(before.point[0]-actor.point[0],before.point[1]-actor.point[1])>=.5)continue;
  const p=[rect.x+(actor.point[0]-v[0])*rect.width/v[2],rect.y+(actor.point[1]-v[1])*rect.height/v[3]];
  if(document.elementFromPoint(...p)?.id!=='canvas')continue;
  return {aim:{...a},prior:{model:prev.model,sequence:prev.sequence,tick:prev.tick,actor:before},route:{epoch:r.epoch,model:r.model_instance,sequence:r.sequence},actor,point:p,observed_browser_ms:at,actual_compact_age_ms:at-a.published_browser_ms,actual_dom_hit:true,dispatch_baseline:baseline};
 }
 return false;
}
