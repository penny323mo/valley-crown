"""R3 actual-current tap target continuity; additive copy-only transform."""
MODULE='runtime/compatibility-touch-intent.mjs'
JS=r'''/** Preserve a trusted, uniquely targeted own actor across a short touch.
 * Presentation-coordinate correction only. Never send an actor ID or execute
 * native commands, inspect hidden rows, alter placement, or retry an input. */
import {project,current} from './console-contract.mjs';
const same=(a,b,eps=1e-4)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((n,i)=>Number.isFinite(n)&&Number.isFinite(b[i])&&Math.abs(n-b[i])<=eps);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const cameraSame=(a,b)=>!!a&&!!b&&a.keep_aspect===b.keep_aspect&&Math.abs(a.orthographic_size-b.orthographic_size)<=1e-5&&same(a.logical_rect,b.logical_rect)&&same(a.position,b.position)&&Array.isArray(a.basis)&&a.basis.length===3&&a.basis.every((r,i)=>same(r,b.basis[i]));
const allowed=s=>s?.active===true&&s.input_allowed===true&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending;
const own=(s,a)=>a?.seat===s.seat&&Number.isFinite(a.hp)&&a.hp>0&&current(s.terrain,a.cell);
// Match frontier_team_view.gd's actual hit anchor: model position +0.52m.
const screen=(s,a)=>project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
const inView=(v,p)=>{const [x,y,w,h]=v.logical_rect;return p.every(Number.isFinite)&&p[0]>=x&&p[0]<x+w&&p[1]>=y&&p[1]<y+h;};
const selection=s=>JSON.stringify([s.hud.selected,s.hud.facility??null]);
const cssDist=(a,b,v,r)=>Math.hypot((a[0]-b[0])*r.width/v.logical_rect[2],(a[1]-b[1])*r.height/v.logical_rect[3]);
const finitePoint=a=>Array.isArray(a)&&a.length===2&&a.every(Number.isFinite);
const validRect=r=>r&&Number.isFinite(r.width)&&Number.isFinite(r.height)&&r.width>0&&r.height>0;
function visibleActors(s){return s.actors.filter(a=>current(s.terrain,a.cell)).map(a=>({a,p:screen(s,a)})).filter(r=>inView(s.view,r.p));}
export function captureActorIntent(s,evidence,at,rect,stamp){
 if(!allowed(s)||evidence?.session!==s.session||evidence.sequence!==s.sequence||!finitePoint(at)||!validRect(rect)||!inView(s.view,at))return null;
 const rows=visibleActors(s).map(r=>({...r,d:cssDist(r.p,at,s.view,rect)})).sort((a,b)=>a.d-b.d||a.a.id-b.a.id);
 const nearest=rows[0];if(!nearest||!own(s,nearest.a))return null;
 // Preserve clicks intended for enemy, terrain, stock, or structure: only
 // track a direct hit close to the actual model anchor, not a broad halo.
 const logicalRadius=Math.max(3,Math.min(8,s.view.logical_rect[3]/s.view.orthographic_size*.8));
 const nativeNear=dist(nearest.p,at)<=logicalRadius;
 if(!nativeNear||nearest.d>8||(rows[1]&&rows[1].d-nearest.d<3))return null;
 if(!evidence.actors?.some(r=>r.id===nearest.a.id&&r.kind===nearest.a.kind&&same(r.position,nearest.a.world)))return null;
 return {id:nearest.a.id,kind:nearest.a.kind,team:nearest.a.team,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,at:nearest.p,selection:selection(s),stamp};
}
export function resolveActorIntent(intent,now,at,rect,stamp,blocked){
 if(!intent)return {at,corrected:false};
 const halt=reason=>({at:null,corrected:false,reason});
 if(!allowed(now)||now.session!==intent.session||now.sequence<intent.sequence||!cameraSame(intent.view,now.view)||selection(now)!==intent.selection||!validRect(rect)||!finitePoint(at))return halt('changed_context');
 if(!Number.isFinite(stamp)||stamp-intent.stamp>650||stamp<intent.stamp||now.tick-intent.tick>16)return halt('expired_touch');
 const a=now.actors.find(r=>r.id===intent.id&&r.kind===intent.kind&&r.team===intent.team&&own(now,r));
 if(!a)return halt('actor_not_current');
 const p=screen(now,a);if(!inView(now.view,p)||blocked(p))return halt('actor_under_control');
 if(cssDist(intent.at,p,now.view,rect)>40)return halt('actor_moved_outside_touch');
 // A unique current projected hit is mandatory; never redirect through
 // another actor at the same location or into a reserved HUD control.
 const competitors=visibleActors(now).filter(r=>r.a.id!==a.id);
 if(competitors.some(r=>dist(r.p,p)<=2.5))return halt('actor_overlap');
 return {at:p,corrected:dist(p,at)>.25,actorId:a.id,fromSequence:intent.sequence,toSequence:now.sequence};
}
'''
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('touch exact anchor '+a[:100])
 return s.replace(a,b,1)
def overlay(p):
 return {MODULE:JS.encode()}
def transform(s):
 s=once(s,'import {logical,ground,current,minimapRows,boundedMinimapPan,pickCommands,ownsCommand} from "./console-contract.mjs";', 'import {logical,ground,current,minimapRows,boundedMinimapPan,pickCommands,ownsCommand} from "./console-contract.mjs";\nimport {captureActorIntent,resolveActorIntent} from "./compatibility-touch-intent.mjs";')
 s=once(s,'listen(canvas,"pointerdown",e=>run(()=>{if(!available())return;if(active.size===0)gestureSession=client.snapshot.session;if(!sameGesture()){resetGesture();return;}canvas.setPointerCapture(e.pointerId);active.set(e.pointerId,{a:point(e),p:point(e),css:[e.clientX,e.clientY]});if(active.size>=2){placement?.clear();multi=true;pinch=null;box.hidden=true;}}));', '''listen(canvas,"pointerdown",e=>run(()=>{if(!e.isTrusted||!available())return;if(active.size===0)gestureSession=client.snapshot.session;if(!sameGesture()){resetGesture();return;}canvas.setPointerCapture(e.pointerId);const p=point(e),actorIntent=active.size===0&&e.pointerType==="touch"&&sameVisibleCamera()&&!blockedWorld(p)&&!client.snapshot.hud.pending&&!snapshot.hud.pending?captureActorIntent(snapshot,result,p,canvas.getBoundingClientRect(),performance.now()):null;active.set(e.pointerId,{a:p,p,css:[e.clientX,e.clientY],actorIntent});if(active.size>=2){placement?.clear();multi=true;box.hidden=true;const [a,b]=[...active.values()].map(q=>q.p);pinch=active.size===2?{c:[(a[0]+b[0])/2,(a[1]+b[1])/2],d:Math.hypot(a[0]-b[0],a[1]-b[1])}:null;}}));''')
 s=once(s,'listen(canvas,"pointermove",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;', 'listen(canvas,"pointermove",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted||!q)return;')
 s=once(s,'listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!q)return;', 'listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted||!q)return;')
 s=once(s,'else{const rid=client.worldTap(p);onGesture({type:"tap",request_id:rid,at:p});}}', '''else{const target=resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld);if(target.at){const rid=client.worldTap(target.at);onGesture({type:"tap",request_id:rid,at:target.at,...(q.actorIntent?{original_at:p,touch_actor_intent:{actor_id:target.actorId,coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence}}:{})});}else{msg.textContent="單位已移動或被遮擋，請再次點選。";}}}''')
 return s
