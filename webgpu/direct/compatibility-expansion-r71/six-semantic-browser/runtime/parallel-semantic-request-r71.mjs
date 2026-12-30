/** R71 semantic routing of the SAME trusted raw gesture. The classifier,
 * down/up comparison, native stamps and exact current projection are retained.
 * Only selection and ground move are converted; no raw fallback or replay. */
import {cellIndex,uniqueCell} from './actual-topology.mjs';
import {current} from './compatibility-parallel-authority-r46.mjs';
export const SEMANTIC='vc-r71-six-semantic-input/1';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
const stamp=(a,b)=>a&&b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
const ids=a=>Array.isArray(a)&&a.every(Number.isSafeInteger)&&new Set(a).size===a.length?a.slice().sort((x,y)=>x-y):null;
export function exactSemanticProfile(raw){const s=raw?.six_semantic_input;return !!s&&s.schema===SEMANTIC&&s.select_actor===true&&s.ground_move===true;}
export function isSemanticIntent(expected){return ['select','context-ground'].includes(expected?.kind);}
export function wireSemantic(c,rest,expected,id,ground){
 const a=c?.a,r=c?.r,s=c?.surface;
 if(!isSemanticIntent(expected)||rest?.type!=='world_tap_px'||!Number.isSafeInteger(id)||id<=0||!a?.active||s?.semanticInputProfile!==SEMANTIC||!r?.actualFrame||r.interactiveScope!==true||!stamp(a,r)||!stamp(a,s)||!Array.isArray(rest.at)||rest.at.length!==2||!rest.at.every(Number.isFinite)||!same(expected.actors,a.native.selected))return null;
 const selected=ids(a.native.selected),v=a.view,rv=r.actualCamera;
 if(!selected||!v||!rv)return null;
 const camera=x=>[x.logical_rect,x.position,x.basis,x.orthographic_size,x.keep_aspect,x.near,x.far];
 if(JSON.stringify(camera(v))!==JSON.stringify(camera(rv)))return null;
 const common={schema:SEMANTIC,session:a.session,request_id:id,sequence:a.sequence,tick:a.tick,at:rest.at.slice(),camera:structuredClone(camera(v)),selected};
 const drawn=id=>r.rendered?.some(x=>x.id==='actor:'+id)===true;
 if(expected.kind==='select'){
  const actor=a.rows.actors.find(x=>x.id===expected.actor&&x.seat===0);
  if(!actor||!Number.isSafeInteger(actor.id)||!drawn(actor.id)||!Array.isArray(actor.cell)||actor.cell.length!==2||!current(a.terrain,actor.cell)||!Array.isArray(actor.world)||actor.world.length!==3||!actor.world.every(Number.isFinite))return null;
  return {...common,type:'select_actor',actor_id:actor.id,actor_cell:actor.cell.slice(),actor_world:actor.world.slice()};
 }
 if(expected.kind==='context-ground'){
  const g=ground(a.view,rest.at),c=g&&uniqueCell(a.terrain,g[0],g[2]);
  if(!selected.length||!c||!same(c,expected.cell)||!current(a.terrain,c)||a.terrain.known[cellIndex(a.terrain,...c)]!==1||!selected.every(id=>drawn(id)&&a.rows.actors.some(u=>u.id===id&&u.seat===0&&u.selected===true)))return null;
  return {...common,type:'ground_move',cell:c.slice()};
 }
 return null;
}
/** True only for native's actual mutation witness, never its routed flag. */
export function exactSemanticAck(packet,validated,pending){
 const w=pending.semanticRequest,m=packet.semantic_input;
 if(!w||w.schema!==SEMANTIC||packet.accepted!==true||!m||m.schema!==SEMANTIC||m.type!==w.type||m.source_sequence!==w.sequence||m.source_tick!==w.tick)return false;
 const selected=ids(m.actual_selected),ordered=ids(m.actual_ordered),actual=ids(validated?.native?.selected);
 if(!selected||!ordered||!actual||!same(selected,actual))return false;
 if(w.type==='select_actor')return same(selected,[w.actor_id])&&ordered.length===0&&m.cell===null;
 if(w.type==='ground_move')return same(selected,w.selected)&&same(ordered,w.selected)&&same(m.cell,w.cell);
 return false;
}
