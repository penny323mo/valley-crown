/** R73 exact semantic wire/ACK for actual trusted physical current gesture.
 * No action is dispatched by this module. Native owns every actual mutation. */
import {cellIndex,uniqueCell} from './actual-topology.mjs';
import {current,exactPhysicalStockMask} from './compatibility-parallel-authority-r46.mjs';
export const SEMANTIC='vc-r73-six-semantic-context/1';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
const stamp=(a,b)=>a&&b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
const ids=a=>Array.isArray(a)&&a.every(x=>Number.isSafeInteger(x)&&x>0)&&new Set(a).size===a.length?a.slice().sort((x,y)=>x-y):null;
const xy=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
const xyz=p=>Array.isArray(p)&&p.length===3&&p.every(Number.isFinite);
export function exactSemanticProfile(raw){const s=raw?.six_semantic_input;return !!s&&s.schema===SEMANTIC&&['select_actor','ground_move','box_select','attack_actor','gather_stock'].every(k=>s[k]===true);}
export function isSemanticIntent(e){return ['select','context-ground','box','context-attack-unit','context-gather'].includes(e?.kind);}
export function wireSemantic(c,rest,expected,id,ground){
 const a=c?.a,r=c?.r,s=c?.surface,box=expected?.kind==='box',at=box?rest?.b:rest?.at;
 if(!isSemanticIntent(expected)||rest?.type!==(box?'world_box_px':'world_tap_px')||!Number.isSafeInteger(id)||id<=0||!a?.active||s?.semanticInputProfile!==SEMANTIC||!r?.actualFrame||r.interactiveScope!==true||!stamp(a,r)||!stamp(a,s)||!xy(at)||!box&&!same(expected.actors,a.native.selected))return null;
 const selected=ids(a.native.selected),v=a.view,rv=r.actualCamera;
 if(!selected||!v||!rv)return null;
 const camera=x=>[x.logical_rect,x.position,x.basis,x.orthographic_size,x.keep_aspect,x.near,x.far];
 if(JSON.stringify(camera(v))!==JSON.stringify(camera(rv)))return null;
 const common={schema:SEMANTIC,session:a.session,request_id:id,sequence:a.sequence,tick:a.tick,at:at.slice(),camera:structuredClone(camera(v)),selected};
 const drawn=(kind,id)=>r.rendered?.some(x=>x.id===kind+':'+id)===true;
 const actor=id=>a.rows.actors.find(x=>x.id===id&&x.seat===0&&drawn('actor',id)&&xy(x.cell)&&xyz(x.world)&&current(a.terrain,x.cell));
 const own=selected.map(actor);
 const currentSelected=selected.length>0&&own.every(x=>x?.selected===true);
 if(expected.kind==='select'){
  const x=actor(expected.actor);if(!x)return null;
  return {...common,type:'select_actor',actor_id:x.id,actor_cell:x.cell.slice(),actor_world:x.world.slice()};
 }
 if(box){
  const targets=ids(expected.actors);if(!xy(rest.a)||!targets?.length||targets.length>32)return null;
  const rows=targets.map(actor);if(rows.some(x=>!x))return null;
  return {...common,type:'box_select',box_start:rest.a.slice(),actor_ids:targets,actor_rows:rows.map(x=>({id:x.id,cell:x.cell.slice(),world:x.world.slice()}))};
 }
 if(expected.kind==='context-ground'){
  const g=ground(a.view,at),cell=g&&uniqueCell(a.terrain,g[0],g[2]);
  if(!currentSelected||!cell||!same(cell,expected.cell)||!current(a.terrain,cell)||a.terrain.known[cellIndex(a.terrain,...cell)]!==1)return null;
  return {...common,type:'ground_move',cell:cell.slice()};
 }
 if(expected.kind==='context-attack-unit'){
  const target=a.rows.actors.find(x=>x.id===expected.target&&drawn('actor',x.id)&&xyz(x.world)&&xy(x.cell)&&current(a.terrain,x.cell));
  if(!currentSelected||own.some(x=>x.kind==='worker')||!target||target.seat===0||target.team===own[0].team)return null;
  return {...common,type:'attack_actor',target_id:target.id,target_cell:target.cell.slice(),target_world:target.world.slice()};
 }
 if(expected.kind==='context-gather'){
  const target=a.rows.stocks.find(x=>x.id===expected.target&&drawn('stock',x.id)&&xyz(x.world)&&xy(x.cell)&&current(a.terrain,x.cell));
  const g=ground(a.view,at),cell=g&&uniqueCell(a.terrain,g[0],g[2]),mask=target&&a.masks.get('stock:'+target.id);
  if(!currentSelected||own.some(x=>x.kind!=='worker'||x.cargo_amount!==0)||!target||target.owner!==0||target.left<=0||target.kind!==expected.material||!exactPhysicalStockMask(a.terrain,mask,target.cell,target.owner)||!cell||!same(cell,expected.cell)||!current(a.terrain,cell))return null;
  return {...common,type:'gather_stock',target_id:target.id,target_cell:target.cell.slice(),target_world:target.world.slice(),material:target.kind,cell:cell.slice()};
 }
 return null;
}
export function exactSemanticAck(packet,validated,pending){
 const w=pending.semanticRequest,m=packet.semantic_input;
 if(!w||w.schema!==SEMANTIC||packet.accepted!==true||!m||m.schema!==SEMANTIC||m.type!==w.type||m.source_sequence!==w.sequence||m.source_tick!==w.tick)return false;
 const selected=ids(m.actual_selected),ordered=ids(m.actual_ordered),actual=ids(validated?.native?.selected),orders=m.actual_orders;
 if(!selected||!ordered||!actual||!same(selected,actual)||!Array.isArray(orders))return false;
 const noTarget=m.target_id===null&&m.material===null&&orders.length===0;
 if(w.type==='select_actor')return noTarget&&same(selected,[w.actor_id])&&ordered.length===0&&m.cell===null;
 if(w.type==='box_select')return noTarget&&same(selected,w.actor_ids)&&ordered.length===0&&m.cell===null;
 if(w.type==='ground_move')return noTarget&&same(selected,w.selected)&&same(ordered,w.selected)&&same(m.cell,w.cell);
 if(!same(selected,w.selected)||!same(ordered,w.selected)||orders.length!==w.selected.length||m.target_id!==w.target_id)return false;
 const actorModes=validated.rows?.actors??[],mode=w.type==='attack_actor'?'attack':w.type==='gather_stock'?'gather':null;
 if(!mode||!w.selected.every(id=>actorModes.some(x=>x.id===id&&x.seat===0&&x.mode===mode)))return false;
 if(w.type==='attack_actor')return m.material===null&&same(m.cell,w.target_cell)&&w.selected.every(id=>orders.some(x=>x.actor_id===id&&x.mode==='attack'&&x.target_kind==='unit'&&x.target_id===w.target_id));
 return m.material===w.material&&same(m.cell,w.cell)&&w.selected.every(id=>orders.some(x=>x.actor_id===id&&x.mode==='gather'&&x.target_kind==='stock'&&x.target_id===w.target_id&&x.material===w.material));
}
