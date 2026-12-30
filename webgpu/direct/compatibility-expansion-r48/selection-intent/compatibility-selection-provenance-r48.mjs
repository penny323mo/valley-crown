/** Event-time render-sync provenance for first direct worker selection.
 * A short bounded presentation ledger, not native selection authority.
 * Native raw taps only. Never choose an ID, replay, or redirect ambiguous touch. */
import {project,current} from './console-contract.mjs';
export const R48_SELECTION_PROFILE='vc-r48-event-time-worker-selection/1';
const MAX_ROWS=48,MAX_AGE_MS=1500,MAX_EVENT_LAG_MS=1200,MAX_BEFORE_EVENT_MS=250,MAX_ACTORS=512;
const finite=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
const same=(a,b,eps=.002)=>finite(a,3)&&finite(b,3)&&a.every((x,i)=>Math.abs(x-b[i])<=eps);
const initial=s=>s?.active===true&&s.input_allowed===true&&s.paused===false&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&Array.isArray(s.hud.selected)&&s.hud.selected.length===0;
const viewKey=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect]);
const rectValid=r=>r&&Number.isFinite(r.width)&&r.width>0&&Number.isFinite(r.height)&&r.height>0;
const validView=v=>finite(v?.logical_rect,4)&&v.logical_rect[2]>0&&v.logical_rect[3]>0&&finite(v.position,3)&&Array.isArray(v.basis)&&v.basis.length===3&&v.basis.every(x=>finite(x,3))&&Number.isFinite(v.orthographic_size)&&v.orthographic_size>0;
const success=e=>e?.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&['webgl2','webgpu'].includes(e.actual_backend)&&Array.isArray(e.missing)&&e.missing.length===0&&Array.isArray(e.actors);
const cap=(s,e,stamp,ready,rendered)=>{
 try{
  if(!initial(s)||!validView(s.view)||!Number.isFinite(stamp)||!Number.isInteger(s.session)||s.session<=0||!Number.isInteger(s.sequence)||!Number.isInteger(s.tick)||!Array.isArray(s.actors)||s.actors.length>MAX_ACTORS||!s.terrain)return null;
  if(rendered&&(!ready||!success(e)||e.session!==s.session||e.sequence!==s.sequence))return null;
  const renderById=new Map((rendered?e.actors:[]).map(a=>[a.id,a]));
  const v=s.view,[x,y,w,h]=v.logical_rect,rows=[];
  for(const a of s.actors){
   // Current native fog only; absent enemy HP does not excuse a competitor.
   if(!Number.isInteger(a.id)||!finite(a.world,3)||!finite(a.cell,2)||a.hp===0||!current(s.terrain,a.cell))continue;
   const pos=project(v,[a.world[0],a.world[1]+.52,a.world[2]]);
   if(!finite(pos,2)||pos[0]<x||pos[0]>=x+w||pos[1]<y||pos[1]>=y+h)continue;
   const ownWorker=a.seat===s.seat&&a.kind==='worker'&&Number.isFinite(a.hp)&&a.hp>0;
   const rr=renderById.get(a.id),matched=!rendered||rr?.kind===a.kind&&same(rr.position,a.world);
   rows.push({id:a.id,seat:a.seat,kind:a.kind,ownWorker,world:[...a.world],p:pos,matched});
  }
  return {session:s.session,sequence:s.sequence,tick:s.tick,view:viewKey(v),logical:[...v.logical_rect],orthographic:v.orthographic_size,stamp,rows,rendered};
 }catch{return null;}
};
function classify(sample,at,rect){
 if(!sample||!finite(at,2)||!rectValid(rect))return {kind:'unavailable',contact:false};
 const [x,y,w,h]=sample.logical;
 if(at[0]<x||at[0]>=x+w||at[1]<y||at[1]>=y+h)return {kind:'unavailable',contact:false};
 const radius=Math.max(3,Math.min(8,h/sample.orthographic*.8));
 const rows=sample.rows.map(a=>({...a,d:Math.hypot(a.p[0]-at[0],a.p[1]-at[1]),css:Math.hypot((a.p[0]-at[0])*rect.width/w,(a.p[1]-at[1])*rect.height/h)})).sort((a,b)=>a.css-b.css||a.id-b.id);
 const near=rows.filter(a=>a.ownWorker&&a.d<=radius&&a.css<=8);
 const brief=rows.slice(0,4).map(a=>({id:a.id,kind:a.kind,seat:a.seat,world:a.world,distance_logical:a.d,distance_css:a.css,render_matched:a.matched}));
 if(!near.length)return {kind:'none',contact:false,near:brief};
 const best=rows[0],worker=near[0],ambiguous=near.length!==1||best.id!==worker.id||rows[1]&&rows[1].css-best.css<3;
 if(ambiguous)return {kind:'ambiguous',contact:true,near:brief};
 if(!worker.matched)return {kind:'unmatched_render',contact:true,near:brief};
 return {kind:'unique',contact:true,id:worker.id,world:worker.world,point:worker.p,near:brief};
}
const summary=(s,c)=>s?{session:s.session,sequence:s.sequence,tick:s.tick,stamp:s.stamp,kind:c.kind,id:c.id??null,near:c.near??[]}:null;
const base=(v)=>({profile:R48_SELECTION_PROFILE,physical_display_claim:false,native_id_command:false,...v});
const hold=(r,reason)=>base({...r,hold:true,reason});
function evaluate(rows,shown,live,e,at,rect,eventStamp,stamp,ready){
 const ds=cap(shown,e,stamp,ready,true),ls=cap(live,null,stamp,true,false);
 const dc=classify(ds,at,rect),lc=classify(ls,at,rect);
 const validEvent=Number.isFinite(eventStamp)&&eventStamp>=0&&Number.isFinite(stamp)&&eventStamp<=stamp+1;
 const lag=validEvent?Math.max(0,stamp-eventStamp):null;
 const h=validEvent?rows.filter(q=>q.stamp<=eventStamp&&eventStamp-q.stamp<=MAX_BEFORE_EVENT_MS&&ds&&q.session===ds.session&&q.view===ds.view&&q.sequence<=ds.sequence&&q.tick<=ds.tick).at(-1):null;
 const hc=classify(h,at,rect);
 const r=base({hold:false,reason:'no_direct_worker_contact',contact:hc.contact||dc.contact||lc.contact,event_stamp:validEvent?eventStamp:null,handled_at:stamp,dispatch_lag_ms:lag,event_frame:summary(h,hc),shown:summary(ds,dc),live:summary(ls,lc),session:ds?.session??null,view:ds?.view??null});
 // The guard is deliberately limited to direct own-worker contact, not
 // generic ground, building, resource, military or hostile controls.
 if(!ds||!ls)return hold(r,'current_render_or_native_scope_changed');
 if(!r.contact)return r;
 if(!validEvent||lag>MAX_EVENT_LAG_MS)return hold(r,'event_timestamp_outside_bound');
 if(!ds||!ls||ds.session!==ls.session||ls.sequence<ds.sequence||ls.tick<ds.tick||ds.view!==ls.view)return hold(r,'current_render_or_native_scope_changed');
 if(dc.kind==='ambiguous'||lc.kind==='ambiguous'||hc.kind==='ambiguous')return hold(r,'ambiguous_worker_contact');
 if(!h)return hold(r,'no_event_time_render_witness');
 if(hc.kind!=='unique'||dc.kind!=='unique'||lc.kind!=='unique')return hold(r,'worker_contact_changed');
 if(hc.id!==dc.id||hc.id!==lc.id||!same(hc.world,dc.world)||!same(hc.world,lc.world))return hold(r,'worker_identity_or_pose_changed');
 return {...r,reason:'exact_worker_contact_stable',actorId:hc.id,actorWorld:hc.world,routePoint:lc.point};
}
export function createSelectionProvenance(){
 let rows=[];
 return {
  observe(s,e,stamp,ready){
   // Keep immutable compact projected rows only, not renderer scene/terrain.
   const q=cap(s,e,stamp,ready,true);if(!q){rows=[];return;}
   rows=rows.filter(p=>p.session===q.session&&p.view===q.view&&q.sequence>=p.sequence&&q.tick>=p.tick&&q.stamp>=p.stamp&&q.stamp-p.stamp<=MAX_AGE_MS).slice(-MAX_ROWS);
   if(!rows.some(p=>p.sequence===q.sequence)){rows.push(q);rows=rows.slice(-MAX_ROWS);}
  },
  begin(shown,live,e,at,rect,eventStamp,stamp,ready){
   if(!initial(shown)||!initial(live))return null;
   return evaluate(rows,shown,live,e,at,rect,eventStamp,stamp,ready);
  },
  finish(down,shown,live,e,at,rect,eventStamp,stamp,ready){
   if(!down)return null;
   if(down.hold)return down;
   if(!initial(shown)||!initial(live))return down.contact?hold(down,'selection_context_changed'):null;
   const up=evaluate(rows,shown,live,e,at,rect,eventStamp,stamp,ready);
   if(up.hold)return up;
   if(!down.contact&&!up.contact)return null;
   if(!down.contact||!up.contact||down.actorId!==up.actorId||down.session!==up.session||down.view!==up.view||!same(down.actorWorld,up.actorWorld))return hold(up,'worker_contact_changed_between_pointer_edges');
   return {...up,down_event_frame:down.event_frame,down_dispatch_lag_ms:down.dispatch_lag_ms};
  },
  admit(witness,target){
   if(!witness)return target;
   if(witness.hold)return {at:null,corrected:false,reason:'r48_'+witness.reason,r48:witness};
   if(witness.contact&&(!target?.at||target.actorId!==witness.actorId||!finite(target.at,2)||!finite(witness.routePoint,2)||Math.hypot(target.at[0]-witness.routePoint[0],target.at[1]-witness.routePoint[1])>.01)){
    return {at:null,corrected:false,reason:'r48_existing_actor_resolver_not_exact',r48:hold(witness,'existing_actor_resolver_not_exact')};
   }
   return {...target,r48:witness};
  },
  reset(){rows=[];}
 };
}
