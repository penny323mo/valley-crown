"""R23: conservative recent-display recovery of first own-worker touch.
No extra native bridge command, retries, simulated selection or ground redirect
while a command context is already active. Only measured displayed positions.
"""
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R23 touch exact anchor: '+a[:120]+' count='+str(s.count(a)))
 return s.replace(a,b,1)

MODULE=r'''/** The actual displayed-sample ledger protects an isolated first touch on a
 * moving worker, when the user saw its recent position before pointerdown.
 * Native selection remains authoritative; no extrapolation or replay. */
import {captureActorIntent,resolveActorIntent} from './compatibility-touch-intent.mjs';
import {project,ground} from './console-contract.mjs';
import {physicalCenter,uniqueCell} from './actual-topology.mjs';
import {mapCapability,mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const MAX_MS=650,MAX_TICKS=8,MAX_CSS=40,MAX_ROWS=20;
const point=(p,n=2)=>Array.isArray(p)&&p.length===n&&p.every(Number.isFinite);
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const css=(v,r,a,b)=>Math.hypot((a[0]-b[0])*r.width/v.logical_rect[2],(a[1]-b[1])*r.height/v.logical_rect[3]);
const inRect=(p,r)=>point(r,4)&&p[0]>=r[0]&&p[0]<r[0]+r[2]&&p[1]>=r[1]&&p[1]<r[1]+r[3];
const viewSig=v=>JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect]);
const actorScreen=(s,a)=>project(s.view,[a.world[0],a.world[1]+.52,a.world[2]]);
const allowed=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&s.hud.facility===-1&&Array.isArray(s.hud.selected)&&s.hud.selected.length===0&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex;
const rectValid=r=>r&&Number.isFinite(r.width)&&r.width>0&&Number.isFinite(r.height)&&r.height>0;
const recent=(a,s,stamp)=>a.s.session===s.session&&s.sequence>=a.s.sequence&&s.tick>=a.s.tick&&s.tick-a.s.tick<=MAX_TICKS&&stamp>=a.stamp&&stamp-a.stamp<=MAX_MS&&viewSig(a.s.view)===viewSig(s.view);
const ownWorker=(s,a)=>a?.seat===s.seat&&a.kind==='worker'&&a.hp>0&&mapCellCurrent(s.terrain,a.cell)&&point(a.world,3);
function visibleActors(s,p){return s.actors.filter(a=>mapCellCurrent(s.terrain,a.cell)&&point(a.world,3)).map(a=>({a,p:actorScreen(s,a)})).filter(q=>inRect(q.p,s.view.logical_rect)).map(q=>({...q,d:distance(q.p,p)})).sort((a,b)=>a.d-b.d||a.a.id-b.a.id);}
function prism(v,p,lo,hi,height,margin=3){const a=[];for(const x of [lo[0],hi[0]])for(const z of [lo[1],hi[1]])for(const y of [0,height])a.push(project(v,[x,y,z]));return p[0]>=Math.min(...a.map(q=>q[0]))-margin&&p[0]<=Math.max(...a.map(q=>q[0]))+margin&&p[1]>=Math.min(...a.map(q=>q[1]))-margin&&p[1]<=Math.max(...a.map(q=>q[1]))+margin;}
function hasControl(s,p){return [...(s.hud.commands??[]).map(c=>c.rect),...(s.hud.world_input_exclusions??[])].some(r=>inRect(p,r));}
// Do not turn an actual present building/stock/flag tap into a worker tap.
// Over-excluding a legitimate old actor contact is preferable to stealing
// a currently meaningful target. No claim of exact mesh/raycast parity.
function clearGround(s,p){
 if(!inRect(p,s.view.logical_rect)||hasControl(s,p))return false;
 const w=ground(s.view,p);if(!point(w,3))return false;
 const c=uniqueCell(s.terrain,w[0],w[2]);if(!c||!mapCellCurrent(s.terrain,c))return false;
 const t=s.terrain,v=s.view,near=(a,n)=>Math.max(Math.abs(a.cell[0]-c[0]),Math.abs(a.cell[1]-c[1]))<=n;
 for(const a of s.keeps??[]){if(!a.alive||!mapCellCurrent(t,a.cell)||!point(a.world,3))continue;const r=4.5*t.cell_m+.45; if(near(a,4)||prism(v,p,[a.world[0]-r,a.world[2]-r],[a.world[0]+r,a.world[2]+r],8))return false;}
 for(const a of s.sites??[]){if(!mapCellCurrent(t,a.cell)||!point(a.cell))continue;const foot=(a.footprint?.length?a.footprint:[a.cell]).filter(q=>point(q)).map(q=>physicalCenter(t,...q));if(!foot.length)continue;const half=t.cell_m*.5+.35,lo=[Math.min(...foot.map(q=>q[0]))-half,Math.min(...foot.map(q=>q[1]))-half],hi=[Math.max(...foot.map(q=>q[0]))+half,Math.max(...foot.map(q=>q[1]))+half];if(foot.some(q=>Math.abs(w[0]-q[0])<=half&&Math.abs(w[2]-q[1])<=half)||prism(v,p,lo,hi,a.kind==='watchtower'?10:6))return false;}
 for(const a of s.stocks??[]){if(!(a.left>0)||!mapCellCurrent(t,a.cell)||!point(a.world,3))continue;const r=t.cell_m*(a.kind===1?2.8:1.5);if(near(a,2)||prism(v,p,[a.world[0]-r,a.world[2]-r],[a.world[0]+r,a.world[2]+r],a.kind===1?7:2.8))return false;}
 for(const a of s.flags??[]){if(!mapCellCurrent(t,a.cell)||!point(a.world,3))continue;if(near(a,2)||distance(p,project(v,a.world))<=17||prism(v,p,[a.world[0]-.6,a.world[2]-.6],[a.world[0]+.6,a.world[2]+.6],4))return false;}
 return true;
}
function safeNow(s,p,id,r,blocked){
 const rows=visibleActors(s,p),q=rows[0];
 if(!q||q.a.id!==id||!ownWorker(s,q.a)||q.d<=22||css(s.view,r,p,q.p)>MAX_CSS||rows[1]&&rows[1].d-q.d<8||!clearGround(s,p)||blocked(p)||blocked(q.p)||hasControl(s,q.p))return false;
 // All current competitors, including visible enemy actors with absent HP,
 // must be outside an 11-native-pixel margin at the eventual exact anchor.
 return !rows.slice(1).some(a=>distance(q.p,a.p)<=11);
}
export function createRecentWorkerIntent(){
 let rows=[];
 function prune(s,stamp){rows=rows.filter(a=>recent(a,s,stamp)).slice(-MAX_ROWS);}
 return {
  observe(s,e,stamp,ready){
   try{if(!ready||!allowed(s)||!Number.isFinite(stamp)||e?.session!==s.session||e.sequence!==s.sequence||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||e.missing?.length!==0){rows=[];return;}
    prune(s,stamp);if(rows.some(r=>r.s.sequence===s.sequence))return;
    // Compact copy: current-only positions and camera/authority fields; share
    // immutable native snapshot terrain arrays; never retain a renderer scene.
    const sample={s:{active:s.active,input_allowed:s.input_allowed,paused:s.paused,lineage:s.lineage,seat:s.seat,session:s.session,sequence:s.sequence,tick:s.tick,view:s.view,terrain:s.terrain,settlement_authority:s.settlement_authority,hud:{lifecycle_state:s.hud.lifecycle_state,pending:s.hud.pending,rally:s.hud.rally,facility:s.hud.facility,selected:[...s.hud.selected]},actors:s.actors.map(a=>({id:a.id,kind:a.kind,seat:a.seat,team:a.team,hp:a.hp,world:[...a.world],cell:[...a.cell]}))},e:{session:e.session,sequence:e.sequence,actors:e.actors.map(a=>({id:a.id,kind:a.kind,position:[...a.position]}))},stamp};
    rows.push(sample);rows=rows.slice(-MAX_ROWS);
   }catch{rows=[];}
  },
  capture(s,e,now,at,rect,stamp,blocked){
   try{
    const exact=captureActorIntent(s,e,at,rect,stamp);if(exact)return exact;
    if(!allowed(s)||!allowed(now)||s.session!==now.session||viewSig(s.view)!==viewSig(now.view)||!rectValid(rect)||!Number.isFinite(stamp)||typeof blocked!=='function'||!point(at))return null;
    prune(now,stamp);
    // Every recorded direct hit at this point must be the same worker; never
    // infer motion from an interpolated position or a path destination.
    const hits=rows.map(a=>captureActorIntent(a.s,a.e,at,rect,a.stamp)).filter(Boolean);
    const ids=new Set(hits.map(a=>a.id));if(ids.size!==1||hits.some(h=>h.kind!=='worker'))return null;
    const intent=hits[hits.length-1];if(intent.sequence===s.sequence||!safeNow(now,at,intent.id,rect,blocked))return null;
    return {...intent,historical:true,downAt:[...at],downSequence:now.sequence,downTick:now.tick};
   }catch{return null;}
  },
  resolve(intent,now,at,rect,stamp,blocked){
   if(!intent?.historical)return resolveActorIntent(intent,now,at,rect,stamp,blocked);
   const halt=reason=>({at:null,corrected:false,reason});
   try{
    if(!allowed(now)||!rectValid(rect)||!point(at)||now.tick<intent.downTick||now.tick-intent.tick>MAX_TICKS||css(now.view,rect,at,intent.downAt)>8||!safeNow(now,at,intent.id,rect,blocked))return halt('historical_contact_changed');
    const r=resolveActorIntent(intent,now,at,rect,stamp,blocked);if(!r.at)return r;
    return {...r,historical:true,downSequence:intent.downSequence,downTick:intent.downTick};
   }catch{return halt('historical_contact_changed');}
  },
  reset(){rows=[];}
 };
}
'''

def transform_console(s):
 s=once(s,'import {captureActorIntent,resolveActorIntent} from "./compatibility-touch-intent.mjs";','import {createRecentWorkerIntent} from "./compatibility-recent-worker-r23.mjs";')
 s=once(s,'const active=new Map();','const active=new Map();const recentWorker=createRecentWorkerIntent();')
 s=once(s,'captureActorIntent(snapshot,result,p,canvas.getBoundingClientRect(),performance.now())','recentWorker.capture(snapshot,result,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld)')
 s=once(s,'resolveActorIntent(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld)','recentWorker.resolve(q.actorIntent,client.snapshot,p,canvas.getBoundingClientRect(),performance.now(),blockedWorld)')
 s=once(s,'coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence','coordinate_corrected:target.corrected,from_sequence:target.fromSequence,to_sequence:target.toSequence,historical_display_recovery:target.historical===true,down_sequence:target.downSequence??null,down_tick:target.downTick??null')
 s=once(s,'snapshot=s;result=r;keepAid.sync();','snapshot=s;result=r;recentWorker.observe(s,r,performance.now(),renderReady());keepAid.sync();')
 return s

def overlay(p):return {'runtime/compatibility-recent-worker-r23.mjs':MODULE.encode()}
