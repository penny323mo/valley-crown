/** Explicitly select one group member using the native world-box input path.
 * A rectangular selection changes no actor orders even when actors move. No JS
 * selection mutation, direct ID RPC, auto order, retry, or estimated receipt.
 * Refuse unsafe/coincident positions rather than attempting a contextual tap.
 */
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
import {groupSelection} from "./compatibility-group-touch-r17.mjs";
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const integer=n=>Number.isSafeInteger(n)&&n>=0;
const sameWorld=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((n,i)=>Math.abs(n-b[i])<1e-4);
const inside=(p,r,m=0)=>pt(p)&&pt(r,4)&&p[0]>=r[0]+m&&p[1]>=r[1]+m&&p[0]<r[0]+r[2]-m&&p[1]<r[1]+r[3]-m;
const overlap=(a,b)=>a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3];
const ready=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&integer(s.session)&&integer(s.sequence)&&integer(s.tick)&&integer(s.seat)&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.actors)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.world_input_exclusions);
const projection=(s,a)=>project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
const camera=s=>[s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect];
const unique=rows=>new Set(rows.map(r=>r.id)).size===rows.length;
function actors(s){
 const rows=s.actors.filter(a=>a.seat===s.seat);
 if(!unique(s.actors)||rows.some(a=>!integer(a.id)||!Number.isFinite(a.hp)||a.hp<=0||!pt(a.world,3)||!pt(a.cell)||!mapCellCurrent(s.terrain,a.cell)))return null;
 return rows;
}
function hitRect(box,padding=0){return [box[0]-padding,box[1]-padding,box[2]+2*padding,box[3]+2*padding];}
const css=(s,r,p)=>[r.left+(p[0]-s.view.logical_rect[0])*r.width/s.view.logical_rect[2],r.top+(p[1]-s.view.logical_rect[1])*r.height/s.view.logical_rect[3]];
const points=box=>[0,.25,.5,.75,1].flatMap(u=>[0,.5,1].map(v=>[box[0]+u*box[2],box[1]+v*box[3]]));
/** Return exactly one prospective selected actor, only if it can fit an
 * isolated native selection rectangle through the existing box gesture.
 * The box uses a conservative 36 CSS px minimum diagonal (native threshold 12).
 * Require 40 logical px too, using conservative min CSS axis scale.
 * Long narrow boxes allow a member of a formation to be isolated without a
 * contextual tap. Both shown/live projections must include the same actor
 * with a small safety margin and exclude all other visible own actors.
 */
export function nativeBoxScale(s,rect,m){
 const v=s?.view?.logical_rect;
 if(!pt(v,4)||v[2]<=0||v[3]<=0||!m||![m.width,m.height,m.left,m.top,m.bw,m.bh,m.vw,m.vh].every(Number.isFinite)||!Number.isSafeInteger(m.bw)||!Number.isSafeInteger(m.bh)||m.bw<=8||m.bh<=8||m.width<=4||m.height<=4||Math.abs(m.left)>2||Math.abs(m.top)>2||Math.abs(m.width-m.vw)>2||Math.abs(m.height-m.vh)>2||m.width/m.bw<.125||m.height/m.bh<.125||m.width/m.bw>4||m.height/m.bh>4||!rect||!Number.isFinite(rect.width)||!Number.isFinite(rect.height)||rect.width<=0||rect.height<=0)return null;
 // Native full-canvas CSS validator permits 3px committed backing rounding;
 // use a lower bound on both its measured CSS scale and native fallback
 // backing scale, never assume the visible presentation canvas is native.
 return Math.min(rect.width/v[2],rect.height/v[3],(m.width-3)/v[2],(m.height-3)/v[3],(m.bw-3)/v[2],(m.bh-3)/v[3]);
}
export function nativeBoxMetrics(){
 const node=document.getElementById("canvas");if(!node||node.tagName!=="CANVAS")return null;
 const r=node.getBoundingClientRect();
 return {width:r.width,height:r.height,left:r.left,top:r.top,bw:node.width,bh:node.height,vw:window.innerWidth,vh:window.innerHeight};
}
export function detachTarget(shown,live,ev,rect,clear,id,nativeMetrics){
 try{
  if(!integer(id)||!ready(shown)||!ready(live)||shown.session!==live.session||shown.seat!==live.seat||!eq(camera(shown),camera(live))||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>3||!rect||![rect.left,rect.top,rect.width,rect.height].every(Number.isFinite)||rect.width<=0||rect.height<=0||typeof clear!=="function")return null;
  if(ev?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||ev.actual_backend!=="webgl2"||ev.session!==shown.session||ev.sequence!==shown.sequence||ev.missing?.length!==0||!Array.isArray(ev.actors)||!unique(ev.actors))return null;
  const a=groupSelection(shown),b=groupSelection(live);
  if(!a||!b||a.ids.length<2||!eq(a.ids,b.ids)||!a.ids.includes(id))return null;
  const ss=actors(shown),ls=actors(live);if(!ss||!ls)return null;
  const first=a.rows.find(x=>x.id===id),now=b.rows.find(x=>x.id===id),r=ev.actors.find(x=>x.id===id);
  if(!first||!now||first.kind!==now.kind||first.team!==now.team||!r||r.kind!==first.kind||r.team!==first.team||!sameWorld(r.position,first.world))return null;
  const p=projection(shown,first),q=projection(live,now);
  if(!pt(p)||!pt(q)||Math.hypot(p[0]-q[0],p[1]-q[1])>4)return null;
  const v=live.view.logical_rect;if(!pt(v,4)||v[2]<=0||v[3]<=0)return null;
  const scale=nativeBoxScale(live,rect,nativeMetrics);if(!(scale>0))return null;
  // Use only current live & presented rows. Never infer unseen positions.
  const others=[...ss.filter(x=>x.id!==id).map(x=>projection(shown,x)),...ls.filter(x=>x.id!==id).map(x=>projection(live,x))];
  if(others.some(x=>!pt(x)))return null;
  const excludes=[...shown.hud.commands.map(c=>c.rect),...shown.hud.world_input_exclusions,...live.hud.commands.map(c=>c.rect),...live.hud.world_input_exclusions];
  if(excludes.some(r=>!pt(r,4)||r[2]<0||r[3]<0))return null;
  const center=[(p[0]+q[0])/2,(p[1]+q[1])/2],long=Math.max(40,36/scale);
  // Center around current member; enumerate distinct orientation/aspect
  // choices. Refuse if no legal selection-only gesture can isolate it.
  for(const [w,h] of [[long,long],[long,16],[16,long],[long,22],[22,long],[long*.76,long*.76]]){
   if(Math.hypot(w,h)<40||Math.hypot(w,h)*scale<36)continue;
   const box=[center[0]-w/2,center[1]-h/2,w,h],low=box.slice(0,2),high=[box[0]+w,box[1]+h];
   if(!inside(low,v,5)||!inside(high,v,5)||!inside(p,box,5)||!inside(q,box,5))continue;
   if(others.some(x=>inside(x,hitRect(box,5)))||excludes.some(r=>overlap(hitRect(box,2),r)))continue;
   if(!points(box).every(x=>clear(css(live,rect,x))))continue;
   return {id,kind:now.kind,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,group_before:b.ids,a:low,b:high,xy:css(live,rect,center),css_diagonal_lower_bound:Math.hypot(w,h)*scale};
  }
  return null;
 }catch{return null;}
}
export function classifyDetach(reply,expect){
 if(!expect||reply?.request_id!==expect.request_id||reply.session!==expect.session||reply.snapshot?.session!==expect.session||typeof reply.accepted!=="boolean")return null;
 const s=reply.snapshot,g=groupSelection(s);
 const confirmed=reply.accepted&&g?.ids.length===1&&g.ids[0]===expect.id&&g.rows[0]?.kind===expect.kind&&s.hud.status==="已選 1 個單位。"&&s.hud.facility===-1&&s.sequence>=expect.sequence&&s.tick>=expect.tick;
 return {type:"r38-native-regiment-detach-receipt",request_id:reply.request_id,session:reply.session,actor:expect.id,group_before:expect.group_before,selected_ids:g?.ids??null,native_status:s?.hud?.status??null,accepted:reply.accepted,selection_confirmed:!!confirmed,native_box_only:true};
}
