"""R10 current-visible work-contact planning and exact source-only 2/6 topology.

The immutable native bridge admits read-only barracks placement preview only
for 4P square Timber. This overlay does NOT broaden that bridge protocol,
issue input, debit resources, expose hidden paths, or infer construction ETA.
"""
from pathlib import Path

MODULE='runtime/current-placement-advice-r10.mjs'
RECEIPT='runtime/authoritative-placement-receipt-r10.mjs'

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R10 placement exact anchor '+a[:150])
 return s.replace(a,b,1)

TOPOLOGY=r'''// Authoritative 4P protocol stays narrow. 2/6 are source-only planning geometry.
import {MAPS,cellIndex,physicalCenter} from './actual-topology.mjs';
const SQ=[[1,0],[0,1],[-1,0],[0,-1]],HEX=[[1,0],[0,1],[-1,1],[-1,0],[0,-1],[1,-1]];
const dirs=t=>t.hex?HEX:SQ;
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
const dist=(t,c)=>Math.max(Math.abs(c[0]),Math.abs(c[1]),t.hex?Math.abs(c[0]+c[1]):0);
const meters=(t,a,b)=>Math.hypot(...sub(physicalCenter(t,...a),physicalCenter(t,...b)));
export function planningMapCount(s){
 const t=s?.terrain,p=s?.terrain_art_current;
 if(s?.active!==true||s.seat!==0||s.lineage!==3||!t||Math.abs(t.cell_m-.85)>1e-6||![t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width))return 0;
 const count=Number(Object.entries(MAPS).find(([,m])=>m.hex===t.hex&&m.radius===t.radius&&m.width===t.width)?.[0]);
 if(count===4)return count;
 const expected=t.hex?[[.85,0],[.425,.85*Math.sqrt(3)/2]]:[[.85,0],[0,.85]],b=p?.cell_basis_world_xz;
 return [2,6].includes(count)&&p?.schema==='vc-current-terrain-art/1'&&p.eligible===true&&p.source_shader_sha===SHA&&p.actual_map_count===count&&p.actual_map_radius===t.radius&&p.actual_map_width===t.width&&p.hex===t.hex&&p.coordinate_space===(t.hex?'axial_qr':'square_xz')&&p.hex_subcell_strict_interior===t.hex&&b?.length===2&&b.every((v,i)=>v.length===2&&v.every((x,j)=>Number.isFinite(x)&&Math.abs(x-expected[i][j])<1e-6))?count:0;
}
const scoped=s=>planningMapCount(s)>0;
export const nativePreviewProtocolAvailable=s=>planningMapCount(s)===4;
function index(t,c){return cell(c)?cellIndex(t,...c):-1;}'''
GEOMETRY=r'''// Source-exact classic masks: measured symmetric rotated convex intersection
// of HALF barracks(1.54,.92), housing(1.10,.90) in native role occupancy.
// Square classic: 21/9; true axial classic: 19/13. Not production-hall masks.
// Native paid preview remains sole legality authority; 2P/6P never admitted here.
export function candidateFootprint(t,c,kind){
 const out=[];if(!cell(c)||!['barracks','housing'].includes(kind))return out;
 for(let z=-2;z<=2;z++)for(let x=-2;x<=2;x++){
  const inside=t.hex?(kind==='barracks'?dist(t,[x,z])<=2:dist(t,[x,z])<=1||[[1,-2],[2,-1],[-2,1],[-1,2],[-1,-1],[1,1]].some(d=>eq(d,[x,z]))):(kind==='barracks'?Math.abs(x)+Math.abs(z)<=3:Math.max(Math.abs(x),Math.abs(z))<=1);
  if(inside)out.push([c[0]+x,c[1]+z]);
 }
 return out;
}
export function barracksFootprint(c){return candidateFootprint({hex:false},c,'barracks');}
export function candidateContacts(t,footprint){
 const own=new Set(footprint.map(key)),rim=new Map();
 for(const c of footprint)for(const d of dirs(t)){const q=add(c,d),k=key(q);if(!own.has(k)&&index(t,q)>=0)rim.set(k,q);}
 return [...rim.values()];
}
// Visible grass travel only. Roads are preferred for movement (NOT for paid
// placement); static visible buildings/stock masks are avoided. Native solid
// cells, hidden obstructions, deposit routing and exact goal are NOT available.
// At most one flood per observed worker cell, not one expensive search per
// candidate. The nearest reachable perimeter cell is necessarily encountered
// before the path enters the proposed footprint, since the start is outside.
export function visibleContactDistances(t,start,passable,{maxVisited=6000,maxSteps=64}={}){
 if(index(t,start)<0||!passable(start))return new Map();
 const steps=new Map([[key(start),0]]),queue=[start];
 for(let i=0;i<queue.length&&steps.size<maxVisited;i++){
  const a=queue[i],n=steps.get(key(a));if(n>=maxSteps)continue;
  for(const d of dirs(t)){
   const b=add(a,d),k=key(b);if(index(t,b)<0||steps.has(k)||!passable(b))continue;
   steps.set(k,n+1);queue.push(b);if(steps.size>=maxVisited)break;
  }
 }
 return steps;
}'''
RANK=r'''export function rankHomeCandidates(s,n,{kind,excluded=[],pointOf,hit,near}){
 const count=planningMapCount(s);
 if(!count||count!==planningMapCount(n)||s.session!==n.session||JSON.stringify(s.view)!==JSON.stringify(n.view)||!['housing','barracks'].includes(kind))return [];
 const t=s.terrain,home=s.keeps?.find(q=>q.id===s.seat&&q.alive===true),liveHome=n.keeps?.find(q=>q.id===n.seat&&q.alive===true);
 if(!eq(home?.cell,liveHome?.cell)||!current(s,home.cell)||!current(n,home.cell))return [];
 // Exactly one selected own worker in both observed snapshots; do not invent
 // an actor or inspect an enemy's path/goal. Any cargo delivery is explicitly
 // outside this local route hint.
 const chosen=x=>x.hud?.selected?.length===1?x.actors?.find(a=>a.id===x.hud.selected[0]&&a.seat===x.seat&&a.kind==='worker'&&a.selected===true&&a.hp>0&&a.mode!=='build'&&current(x,a.cell)):null;
 const builder=chosen(s),liveBuilder=chosen(n);
 if(!builder||!liveBuilder||builder.id!==liveBuilder.id)return [];
 const lead0=priorHomeLead(s),lead1=priorHomeLead(n),lead=eq(lead0,lead1)?lead0:null,lookup=facts(s),live=facts(n);
 const h=home.cell,w=Math.max(1,Math.min(27,t.radius-1)),memo=new Map(),out=[];
 const measure=c=>{
  const k=key(c);if(memo.has(k))return memo.get(k);
  const a=lookup(c),b=live(c);
  const travel=a.current&&b.current&&a.grass&&b.grass&&a.authority&&b.authority&&!a.building&&!b.building&&!a.resource&&!b.resource;
  const v={travel,clear:travel&&!a.reserved&&!b.reserved&&!a.actor&&!b.actor,court:!!(a.court||b.court),gate:!!(a.gate||b.gate)};
  memo.set(k,v);return v;
 };
 // Workers can stand on a stock/keep marker while unloading; a witnessed own
 // start cell is admitted as a start only, never as an otherwise clear route.
 const start=(a)=>q=>eq(q,a.cell)||measure(q).travel;
 const seen=visibleContactDistances(t,builder.cell,start(builder)),seenLive=eq(builder.cell,liveBuilder.cell)?seen:visibleContactDistances(t,liveBuilder.cell,start(liveBuilder));
 for(let dz=-w;dz<=w;dz++)for(let dx=-w;dx<=w;dx++){
  const c=[h[0]+dx,h[1]+dz];if(dist(t,[dx,dz])<7||dist(t,[dx,dz])>w||excluded.some(x=>eq(x,c)))continue;
  if(dist(t,c)>=t.radius-2)continue;
  const foot=candidateFootprint(t,c,kind),rows=foot.map(measure);if(!foot.length||rows.some(v=>!v.clear))continue;
  // The second argument is the actual physical centre, allowing an axial
  // caller to project x,z without mapping q,r as rectangular coordinates.
  const point=pointOf(c,physicalCenter(t,...c));if(!Array.isArray(point)||!hit(point)||near(point)<18)continue;
  const contacts=candidateContacts(t,foot),route=contacts.filter(q=>measure(q).travel&&seen.has(key(q))&&seenLive.has(key(q)));
  const shortest=route.length?Math.min(...route.map(q=>Math.max(seen.get(key(q)),seenLive.get(key(q))))):null;
  const rim=contacts.filter(q=>measure(q).clear).length;
  const hasLead=!!lead&&eq(c,lead),distance=meters(t,c,h)/t.cell_m;
  const d=lead?meters(t,c,lead)/t.cell_m:Math.abs(distance-14),hints=rows.filter(v=>v.court||v.gate).length;
  // A prior native positive preview is a strong stable lead *only* when a
  // currently visible work contact exists. Prefer real current route evidence
  // over a geometrically close but disconnected clearing. Fallback candidates
  // remain explicitly marked as not current-route-observed, not rejected.
  const score=(hasLead&&shortest!==null?-10000:0)+(shortest===null?5000:shortest*11)+d*5+hints*12-rim*.25-route.length*.4+distance*.05;
  out.push({cell:c,point,score,basis:hasLead&&shortest!==null?'matched-r7-home-side-reachable-lead':shortest!==null?'visible-native-topology-work-contact':'visible-footprint-unverified-approach',rankEvidence:{mapCount:count,topology:t.hex?'axial_qr':'square_xz',currentBoth:true,actualReservedRoadIntersection:0,visibleExactOccupiedIntersection:0,pavedOrGatePaintHints:hints,clearPerimeterCells:rim,visibleBothWorkContacts:route.length,visibleApproachSteps:shortest,visibleWorkerRouteAdvisoryOnly:true,cargoDeliveryNotModelled:builder.has_cargo||liveBuilder.has_cargo,nativePreviewProtocolAvailable:count===4,nativeLegalUnverified:true}});
 }
 return out.sort((a,b)=>a.score-b.score||a.cell[1]-b.cell[1]||a.cell[0]-b.cell[0]).slice(0,8);
}
'''

def transform_console(s):
 return once(s,'./authoritative-placement-receipt-r9.mjs','./authoritative-placement-receipt-r10.mjs')

def overlay(p):
 p=Path(p)
 s=(p/'runtime/current-placement-advice-r9.mjs').read_text()
 a=s.index('const scoped=');b=s.index('function current(',a);s=s[:a]+TOPOLOGY+'\n'+s[b:]
 a=s.index('export function barracksFootprint(');b=s.index('const CATEGORIES=',a);s=s[:a]+GEOMETRY+'\n'+s[b:]
 # The captured positive site lead is specifically square 4P only.
 s=once(s,'if(!scoped(s))return null;\n const home=','if(!nativePreviewProtocolAvailable(s))return null;\n const home=')
 a=s.index('export function rankHomeCandidates(');s=s[:a]+RANK
 r=(p/'runtime/authoritative-placement-receipt-r9.mjs').read_text()
 r=once(r,'./current-placement-advice-r9.mjs','./current-placement-advice-r10.mjs')
 # R10 intentionally keeps the 4P previewScope, expected 21-cell footprint,
 # validation, trusted two taps, fresh receipt and native debit byte-for-byte.
 return {MODULE:s.encode(),RECEIPT:r.encode()}
