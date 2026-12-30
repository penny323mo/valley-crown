#!/usr/bin/env python3
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
SOURCE=Path('/tmp/vc-r41-qualified/package/runtime/compatibility-resource-orders-r41.mjs')
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='65dce5b95df09a3334b371bc461008db1f0994c5656b1c75ca4d3f2e67fcf44a'
s=SOURCE.read_text()
def once(a,b):
 global s
 assert s.count(a)==1, (a,s.count(a))
 s=s.replace(a,b,1)
once('export function resourceOrderReceipt(p,q,live){', '''// Event witness records only the actual clicked button and exact local
// source admission. It never grants authority or certifies native assignment.
const copyIntent=q=>q?{
 kind:q.kind,stock_id:q.stock_id,cell:[...q.cell],world:[...q.world],remaining:q.remaining,
 session:q.session,sequence:q.sequence,tick:q.tick,displayed_sequence:q.displayed_sequence,
 selected_ids:[...q.selected_ids],eligible_empty_ids:[...q.eligible_empty_ids],
 worker_before:q.worker_before.map(x=>({...x})),at:[...q.at],xy:[...q.xy]
}:null;
const copyStock=(s,id)=>{const rows=s?.stocks?.filter(x=>x.id===id)??[];if(rows.length!==1)return null;const q=rows[0];return {id:q.id,kind:q.kind,owner:q.owner,cell:[...q.cell],left:q.left,current:current(s,q.cell)};};
// Optional private native probe is already wire-validated in the launcher.
// Record only matching selected workers and their bounded actual events, never
// infer an assignment or change dispatch eligibility if this probe is absent.
const logisticsWitness=(s,selected)=>{const p=s?.own_logistics_current;if(p?.schema!=='vc-r272-current-own-iron-logistics/1'||p.session!==s.session||p.tick!==s.tick||!Array.isArray(p.workers)||!Array.isArray(p.events)||p.events.length>16)return null;const ids=new Set(selected),rows=p.workers.filter(x=>ids.has(x.worker));if(new Set(rows.map(x=>x.worker)).size!==rows.length)return null;return {schema:p.schema,session:p.session,tick:p.tick,sequence:s.sequence,workers:structuredClone(rows),events:structuredClone(p.events.filter(x=>ids.has(x.worker)))};};
export function resourceClickWitness({id,trusted,dataset,displayed,fresh,shown,live,evidence}){
 try{
  const d=copyIntent(displayed),f=copyIntent(fresh),target=dataset?.stock??null,kind=dataset?.kind??null;
  const base={schema:'vc-r42-resource-click/1',event_id:id,trusted:trusted===true,button_kind:kind,button_stock:target,displayed_candidate:d,fresh_candidate:f,local_intent_matched:false,native_assignment_verified:false};
  if(!base.trusted||!int(id)||id<=0)return {...base,reason:'untrusted-or-invalid-event'};
  if(!d||!f||!sameIntent(d,f))return {...base,reason:'candidate-changed'};
  if(kind!==String(d.kind)||target!==String(d.stock_id))return {...base,reason:'button-dataset-mismatch'};
  if(d.sequence>f.sequence||d.tick>f.tick||f.session!==shown?.session||f.session!==live?.session||f.sequence!==live?.sequence||f.tick!==live?.tick||f.displayed_sequence!==shown?.sequence||evidence?.session!==shown.session||evidence?.sequence!==shown.sequence||evidence?.tick!==shown.tick||evidence?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||evidence?.actual_backend!=='webgl2'||evidence?.missing?.length!==0||!eq(camera(shown),camera(live)))return {...base,reason:'click-frame-mismatch'};
  const a=copyStock(shown,f.stock_id),b=copyStock(live,f.stock_id),art=evidence.staticRows?.filter(x=>x.id==='stock:'+f.stock_id)??[];
  const expectedArt=f.kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood';
  if(!a||!b||!a.current||!b.current||a.owner!==shown.seat||b.owner!==live.seat||a.kind!==f.kind||b.kind!==f.kind||a.left<=0||b.left<=0||!eq(a.cell,f.cell)||!eq(b.cell,f.cell)||art.length!==1||art[0].kind!==expectedArt)return {...base,reason:'click-stock-evidence-mismatch'};
  const sw=workers(shown),lw=workers(live);
  const context={shown:{session:shown.session,sequence:shown.sequence,tick:shown.tick,seat:shown.seat,stock:a},live:{session:live.session,sequence:live.sequence,tick:live.tick,seat:live.seat,stock:b},camera:structuredClone(camera(live)),renderer:{session:evidence.session,sequence:evidence.sequence,tick:evidence.tick,backend:evidence.actual_backend,status:evidence.status,stock_art:{id:art[0].id,kind:art[0].kind}},shown_workers:sw?.map(x=>({id:x.id,mode:x.mode,amount:x.cargo_amount,material:x.cargo_material,has_cargo:x.has_cargo})),live_workers:lw?.map(x=>({id:x.id,mode:x.mode,amount:x.cargo_amount,material:x.cargo_material,has_cargo:x.has_cargo}))};
  if(!sw||!lw||!eq(sw.map(x=>x.id),f.selected_ids)||!eq(lw.map(x=>x.id),f.selected_ids)||!eq(lw.filter((x,i)=>!x.has_cargo&&!sw[i].has_cargo).map(x=>x.id),f.eligible_empty_ids)||!f.eligible_empty_ids.length)return {...base,reason:'click-worker-evidence-mismatch'};
  return {...base,local_intent_matched:true,reason:'exact-current-local-intent',...context,shown_logistics:logisticsWitness(shown,f.selected_ids),live_logistics:logisticsWitness(live,f.selected_ids)};
 }catch{return {schema:'vc-r42-resource-click/1',event_id:id,trusted:trusted===true,local_intent_matched:false,native_assignment_verified:false,reason:'witness-exception'};}
}
export function resourceOrderReceipt(p,q,live){''')
once('deposit_verified:false};\n }catch{return null;}\n}\nexport function observedCargo', '''deposit_verified:false,...(q.click_event_r42?{click_event_r42:{schema:q.click_event_r42.schema,event_id:q.click_event_r42.event_id,request_id:q.request_id,session:q.session,sequence:q.sequence,tick:q.tick,stock_id:q.stock_id,local_intent_matched:q.click_event_r42.local_intent_matched,material_ack_only:true}}:{})};
 }catch{return null;}
}
export function observedCargo''')
once("lastSelection='',perf=null;\n const target=i=>!disposed&&!host.hidden&&ready()?resourceOrderTarget(getShown(),getLive(),getEvidence(),canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,i):null;", """lastSelection='',perf=null,eventId=0;""")
once("buttons.forEach((b,i)=>b.addEventListener('click',e=>{if(!e.isTrusted||disposed||rail.hidden||b.disabled||pending)return;const q=target(i);if(!sameIntent(q,shownTargets[i])){status.textContent='來源已更新 · 未下令';return;}const rid=onOrder(q);if(!int(rid)||rid<=0){status.textContent='未送出原生指令';return;}record=null;seen.clear();pending={...q,request_id:rid};stamp=performance.now();status.textContent='等待原生確認';buttons.forEach(x=>x.disabled=true);}));", """buttons.forEach((b,i)=>b.addEventListener('click',e=>{
  if(!e.isTrusted||disposed||rail.hidden||b.disabled||pending)return;
  // Copy the DOM and displayed candidate before obtaining newer native state.
  const id=++eventId,dataset={kind:b.dataset.r40GatherKind??null,stock:b.dataset.r40TargetStock??null},displayed=copyIntent(shownTargets[i]);
  const shown=getShown(),live=getLive(),evidence=getEvidence();
  const q=!host.hidden&&ready()?resourceOrderTarget(shown,live,evidence,canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,i):null;
  const witness=resourceClickWitness({id,trusted:e.isTrusted&&e.currentTarget===b,dataset,displayed,fresh:q,shown,live,evidence});
  // Preserve original local admission and fail closed on witness inconsistency.
  if(!witness.local_intent_matched){status.textContent='來源已更新 · 未下令';onReceipt({type:'r42-resource-click-rejected',click_event_r42:witness,native_order_sent:false});return;}
  const rid=onOrder(q,witness);
  if(!int(rid)||rid<=0){status.textContent='未送出原生指令';onReceipt({type:'r42-resource-click-rejected',click_event_r42:witness,native_order_sent:false,reason:'dispatch-gate'});return;}
  record=null;seen.clear();pending={...q,request_id:rid,click_event_r42:witness};stamp=performance.now();status.textContent='等待原生確認';buttons.forEach(x=>x.disabled=true);
 }));""")
(HERE/'compatibility-resource-orders-r42.mjs').write_text(s)
