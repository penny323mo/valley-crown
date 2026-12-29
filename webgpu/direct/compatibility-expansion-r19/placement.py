"""R19 actual mixed formation readback.
Does not modify native input, inject commands, infer path or claim actual goal.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R19 march exact anchor: '+a[:100])
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {mountSiteSurvey} from "./compatibility-site-survey-r18.mjs";','import {mountSiteSurvey} from "./compatibility-site-survey-r18.mjs";\nimport {createNativeMarchReadback,paintMarchReadback} from "./compatibility-native-march-r19.mjs";')
 s=once(s,'const siteSurvey=mountSiteSurvey({host,canvas,message:msg,getLive:()=>client.snapshot,blockedWorld});','const siteSurvey=mountSiteSurvey({host,canvas,message:msg,getLive:()=>client.snapshot,blockedWorld});\n const marchReadback=createNativeMarchReadback();')
 s=once(s,'const state=client.snapshot,prospective=previewGroup(snapshot,result,q.a,p),rid=client.worldBox(q.a,p);','const state=client.snapshot,prospective=previewGroup(snapshot,result,q.a,p);marchReadback.clear();const rid=client.worldBox(q.a,p);')
 s=once(s,'const state=client.snapshot,rid=client.worldTap(target.at);worldFeedback.sent(rid,state,','const state=client.snapshot;const rid=client.worldTap(target.at);marchReadback.sent(rid,state,target.at,!!q.actorIntent);worldFeedback.sent(rid,state,')
 s=s.replace('commandDesk.sent(rid,intended,','marchReadback.clear();commandDesk.sent(rid,intended,')
 s=once(s,'const rid=client.lifecycle(c.token);onGesture','marchReadback.clear();const rid=client.lifecycle(c.token);onGesture')
 s=once(s,'summary.text+" · "+(military?"點空地行軍":"按目標發指令")','summary.text+" · "+(military?"點空地行軍":"點空地行軍／點目標下令")')
 s=once(s,'else {groupModes.removeAttribute("data-native-moving-count");groupModes.removeAttribute("aria-label");}','else {groupModes.removeAttribute("data-native-moving-count");groupModes.removeAttribute("aria-label");}\n  paintMarchReadback(groupModes,marchReadback.observe(s,renderReady()));')
 s=once(s,'reply(p){if(commandDesk.reply(p))','reply(p){marchReadback.reply(p,client.snapshot);if(commandDesk.reply(p))')
 s=once(s,'siteSurvey.hide();host.hidden=true;','siteSurvey.hide();marchReadback.clear();host.hidden=true;')
 s=once(s,'siteSurvey.dispose();closed=true;','siteSurvey.dispose();marchReadback.clear();closed=true;')
 s=once(s,'if(!s?.active){productionHandoff.hide();','if(!s?.active){marchReadback.clear();productionHandoff.hide();')
 return s

MARCH=r'''
/** Native formation readback. The authority does not export destinations or
 * paths. Show real moved cells and actual idle positions near the tap only;
 * neither a routed input receipt nor a moving actor alone proves arrival.
 * This module is presentation only and cannot issue any bridge command.
 */
import {ground} from './console-contract.mjs';
import {physicalCenter,uniqueCell,cellIndex} from './actual-topology.mjs';
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
import {groupSelection} from './compatibility-group-touch-r17.mjs';
const integer=Number.isSafeInteger,point=p=>Array.isArray(p)&&p.length===2&&p.every(integer);
const equal=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
const names=Object.freeze({worker:'村民',spear:'長矛',bow:'弓兵',horse:'騎兵',armor:'重甲',armour:'重甲',guardian:'護盾',ram:'攻城槌'});
const allowed=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&integer(s.tick)&&integer(s.sequence)&&integer(s.session);
function nativeGroup(s){
 try{const t=s?.terrain;if(!t||!t.current||!t.explored||!t.known)return null;
 const g=groupSelection(s);
 if(!allowed(s)||!g||g.ids.length<2||g.ids.length>96||g.rows.some(a=>!point(a.cell)||!mapCellCurrent(t,a.cell)||typeof a.mode!=='string'))return null;
 return g;}catch{return null;}
}
const dist=(t,a,b)=>{const x=physicalCenter(t,...a),z=physicalCenter(t,...b);return Math.hypot(x[0]-z[0],x[1]-z[1]);};
export function beginMarch(id,s,at,actorIntent=false){
 try{
  const g=nativeGroup(s);if(!g||actorIntent||!integer(id)||id<=0)return null;
  const w=ground(s.view,at),c=uniqueCell(s.terrain,w[0],w[2]);
  // Only use observed grass in the current fog. Native still judges context,
  // passability, eligible actors, and individual formation places.
  if(!c||!mapCellCurrent(s.terrain,c)||s.terrain.known?.[cellIndex(s.terrain,...c)]!==1)return null;
  return {id,session:s.session,tick:s.tick,sequence:s.sequence,previousStatus:s.hud.status,ids:g.ids,clicked:c,rows:g.rows.map(a=>({id:a.id,kind:a.kind,start:a.cell.slice(),startMode:a.mode,eligible:!(a.mode==='build'||a.has_cargo===true||a.cargo_amount>0)}))};
 }catch{return null;}
}
export function acceptMarch(order,p,s){
 // onReply passes raw encoded terrain; only use the exact validated/decoded
 // client snapshot whose session, tick and sequence match that reply.
 if(!order||!s||p?.accepted!==true||p.request_id!==order.id||p.session!==order.session||p.snapshot?.session!==order.session||s.session!==order.session||s.tick!==p.snapshot.tick||s.sequence!==p.snapshot.sequence)return null;
 const g=nativeGroup(s);
 if(!g||s.tick<order.tick||s.sequence<order.sequence||!equal(g.ids,order.ids)||s.hud.status!=='已落移動指令。')return null;
 const rows=order.rows.map((r,i)=>({...r,moveAccepted:r.eligible&&r.startMode!=='move'&&g.rows[i].mode==='move',leftOrigin:false,last:g.rows[i].cell.slice(),mode:g.rows[i].mode}));
 // If every mover was moving before this request, an unchanged native status
 // cannot establish a new command. Still don't mislabel an idle actor.
 if(!rows.some(r=>r.moveAccepted))return null;
 return {...order,rows,receiptTick:s.tick,receiptSequence:s.sequence,lastTick:s.tick,lastSequence:s.sequence};
}
export function observeMarch(record,s){
 if(!record)return null;
 const g=nativeGroup(s);
 if(!g||record.session!==s.session||!equal(record.ids,g.ids)||s.tick-record.receiptTick>300||s.tick<record.receiptTick)return null;
 // An older displayed frame can follow a native reply; don't regress state.
 if(s.sequence<record.lastSequence||s.tick<record.lastTick)return record;
 const rows=record.rows.map((r,i)=>{
  const a=g.rows[i];const changed=!equal(a.cell,r.start);
  const leftOrigin=r.leftOrigin||r.moveAccepted&&changed;
  const distance=dist(s.terrain,a.cell,record.clicked);
  // Actual near-click idle, not verified per-unit planned destination.
  const nearIdle=leftOrigin&&a.mode==='idle'&&distance<=3.4+.0001;
  return {...r,leftOrigin,nearIdle,last:a.cell.slice(),mode:a.mode,distance:Math.round(distance*10)/10};
 });
 return {...record,rows,lastTick:s.tick,lastSequence:s.sequence};
}
export function marchSummary(record){
 if(!record)return null;
 const rows=record.rows.map(r=>({id:r.id,kind:r.kind,before:r.start,cell:r.last,mode:r.mode,newNativeMove:r.moveAccepted,changedCell:r.leftOrigin,nearClickIdle:!!r.nearIdle,distanceM:r.distance??null,excluded:!r.eligible}));
 return {request:record.id,session:record.session,clicked:record.clicked,tick:record.lastTick,receiptTick:record.receiptTick,total:rows.length,ordered:rows.filter(r=>r.newNativeMove).length,moved:rows.filter(r=>r.changedCell).length,nearIdle:rows.filter(r=>r.nearClickIdle).length,rows,formationDestinationVerified:false};
}
export function createNativeMarchReadback(){
 let pending=null,record=null;
 return {clear(){pending=record=null;},sent(id,s,at,actorIntent){record=null;pending=beginMarch(id,s,at,actorIntent);},
 reply(p,live){if(pending?.id!==p?.request_id)return;record=acceptMarch(pending,p,live);pending=null;},
 observe(s,ready){if(!ready){pending=record=null;return null;}if(!record)return null;
  if(s?.session!==record.session||s?.hud?.lifecycle_state!=='battle'){record=null;return null;}
  if(s.sequence<record.receiptSequence)return null;
  record=observeMarch(record,s);return marchSummary(record);}
 };
}
export function paintMarchReadback(el,summary){
 if(!summary||el.hidden){delete el.dataset.r19March;el.removeAttribute('title');return;}
 // Keep within the existing battle inspector (no additional overlay/button).
 const key='行軍 '+summary.moved+'/'+summary.total+' 改格 · '+summary.nearIdle+' 近停';
 if(el.textContent!==key)el.textContent=key;
 el.setAttribute('aria-label','行軍：已見 '+summary.moved+'/'+summary.total+' 個改格；'+summary.nearIdle+' 個已移動並在點擊附近停步。未確認原生個別終點。');
 const roleRows=summary.rows.map(r=>'#'+r.id+' '+(names[r.kind]??'其他')+' '+r.before.join(',')+'→'+r.cell.join(',')+' '+(r.excluded?'未合資格':!r.newNativeMove?'未證新指令':r.nearClickIdle?'近點停步':r.mode==='move'?'移動':'現況 '+r.mode));
 el.title=roleRows.join('；')+'。距點3.4m內已停步，非原生行軍終點確認。';
 el.dataset.r19March=JSON.stringify(summary);
}
'''

def overlay(p):
 return {'runtime/compatibility-native-march-r19.mjs':MARCH.encode()}
