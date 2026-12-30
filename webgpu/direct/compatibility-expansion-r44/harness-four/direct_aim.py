"""Read-only actual ore-body aiming. No command or synthetic DOM event."""
from aim_readiness import READY_FN
DIRECT_AIM="""async id=>{
 const ready=READY_FN;const {captureDirectIron}=await import('./runtime/compatibility-direct-iron-r43.mjs');const {project}=await import('./runtime/console-contract.mjs');
 const h0=ValleyCrownRenderStatus.readRuntime(),v0=h0?.actualR28RenderDiagnostics?.lastRender,l0=h0?.actualR28RenderDiagnostics?.lastLease;if(!v0||!l0||performance.now()-v0.wall>250||performance.now()-l0.wall>250)return false;
 const s=ValleyCrownRenderStatus.read(),n=s.native,d=s.displayed,e=s.evidence,c=document.querySelector('canvas.vc-world');
 if(!n?.active||!d?.active||n.paused||d.paused||!n.input_allowed||!d.input_allowed||n.session!==d.session||e?.session!==d.session||e.sequence!==d.sequence||e.tick!==d.tick||e.actual_backend!=='webgl2'||e.missing?.length||n.hud.selected.length!==1||d.hud.selected.length!==1||n.hud.selected[0]!==id||d.hud.selected[0]!==id||n.hud.pending||d.hud.pending||n.hud.rally||d.hud.rally||n.hud.facility!==-1||d.hud.facility!==-1||JSON.stringify(n.view)!==JSON.stringify(d.view)||!c||typeof ValleyCrownRenderStatus.probeDirectIron!=='function')return false;
 const preAdmission=ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now());if(!preAdmission)return false;
 const a=n.actors.find(x=>x.id===id&&x.seat===n.seat&&x.kind==='worker'&&x.hp>0),b=d.actors.find(x=>x.id===id&&x.seat===d.seat&&x.kind==='worker'&&x.hp>0);
 if(!a||!b||a.has_cargo||b.has_cargo||a.cargo_amount!==0||b.cargo_amount!==0)return false;
 const v=d.view,r=c.getBoundingClientRect(),[x,y,w,h]=v.logical_rect;
 if(!(r.width>0&&r.height>0&&w>0&&h>0))return false;
 const css=p=>[Math.round(r.left+(p[0]-x)*r.width/w),Math.round(r.top+(p[1]-y)*r.height/h)];const logical=p=>[x+(p[0]-r.left)*w/r.width,y+(p[1]-r.top)*h/r.height];
 const blocked=p=>[...n.hud.commands.map(q=>q.rect),...n.hud.world_input_exclusions].some(q=>q.length===4&&p[0]>=q[0]&&p[0]<q[0]+q[2]&&p[1]>=q[1]&&p[1]<q[1]+q[3]);
 const hit=p=>document.elementFromPoint(...p)===c;
 const prior=n.own_logistics_current?.workers?.find(q=>q.worker===id)?.stock??null;
 const rows=(e.currentNonwoodArt?.rendered??[]).filter(q=>q.kind===2&&q.actual_owner===n.seat&&q.actual_left>0&&q.actual_full_triangle_sat&&q.actual_world_bounds?.length===2&&q.actual_center?.length===3)
 .map(q=>({...q,nearest:Math.hypot(q.actual_center[0]-a.world[0],q.actual_center[2]-a.world[2])})).sort((u,v)=>Number(u.stock===prior)-Number(v.stock===prior)||u.nearest-v.nearest);
 // Rank two actual visible resource bodies, at most six points per body.
 // Try upper-center points first for native ground-shift witness.
 let tries=0,options=[];
 for(const row of rows.slice(0,2)){
  const [lo,hi]=row.actual_world_bounds;
  const corners=[lo[0],hi[0]].flatMap(X=>[lo[1],hi[1]].flatMap(Y=>[lo[2],hi[2]].map(Z=>project(v,[X,Y,Z]))));
  const xx=corners.map(q=>q[0]),yy=corners.map(q=>q[1]),xmin=Math.min(...xx),xmax=Math.max(...xx),ymin=Math.min(...yy),ymax=Math.max(...yy);
  if(![xmin,xmax,ymin,ymax].every(Number.isFinite))continue;
  for(const [u,k] of [[.5,.22],[.35,.36],[.65,.36],[.5,.43],[.4,.56],[.6,.56]]){
   const point=css([xmin+(xmax-xmin)*u,ymin+(ymax-ymin)*k]),at=logical(point);
   if(!hit(point)||blocked(at))continue;
   tries++;
   // Existing pure admission checks all exact native cell/source/obstacle
   // constraints and real ray intersection. It never executes the command.
   const admission=captureDirectIron(d,n,e,at,r,performance.now(),(_s,p)=>ValleyCrownRenderStatus.probeDirectIron(p),hit,blocked);
   if(!admission||admission.stock_id!==row.stock||admission.selected_ids.length!==1||admission.selected_ids[0]!==id)continue;
   const ray=admission.ray,delta=ray?.native_center_lattice_distance;
   options.push({stock_id:admission.stock_id,cell:admission.cell,point,at,ray,session:n.session,sequence:n.sequence,tick:n.tick,displayed_sequence:d.sequence,prior_stock:prior,nearest:row.nearest,expected_correction:Number.isFinite(delta)&&delta>=3,selected:[id],evidence:'actual read-only ray + pure current admission; actual event will independently revalidate'});
   if(Number.isFinite(delta)&&delta>=3&&admission.stock_id!==prior)break;
  }
 }
 options.sort((u,v)=>Number(v.expected_correction)-Number(u.expected_correction)||Number(u.stock_id===prior)-Number(v.stock_id===prior)||u.nearest-v.nearest);
 const readiness=ready(s,ValleyCrownRenderStatus.readRuntime(),performance.now());
 return options.length&&readiness?{...options[0],aimed:true,probe_count:tries,admissible_candidates:options.length,readiness,priorRequest:Math.max(0,...s.requests.map(q=>q.request_id??0),...s.replies.map(q=>q.request_id??0))}:{aimed:false,probe_count:tries,reason:readiness?'no_unambiguous_exact_body':'readiness_expired_during_single_ray_scan',initial_readiness:preAdmission,final_readiness:readiness};
}""".replace('READY_FN',READY_FN)
