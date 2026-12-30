// Read-only selected-worker duty readback. No target, arrival, assignment or
// deposit is inferred from a native resource-command ACK or animation name.
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const int=Number.isSafeInteger, labels=['糧食','木材','鐵礦'];
const pt=(p,n)=>Array.isArray(p)&&p.length===n&&p.every(Number.isFinite);
const near=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((v,i)=>Math.abs(v-b[i])<=1e-4);
const cell=(a,b)=>pt(a,2)&&pt(b,2)&&a.every(int)&&b.every(int)&&a.every((v,i)=>v===b[i]);
const modeNames={idle:'待命',gather:'採集任務',move:'移動',attack:'攻擊',build:'建造',depot_build:'建造前哨',repair:'修復',return:'回程'};
function context(s){
 return !!(s?.active===true&&s.input_allowed===true&&s.paused===false&&int(s.session)&&s.session>0&&int(s.sequence)&&s.sequence>=0&&int(s.tick)&&s.tick>=0&&int(s.seat)&&s.hud?.lifecycle_state==='battle'&&s.hud.facility===-1&&Array.isArray(s.hud.selected)&&s.hud.selected.length===1&&Array.isArray(s.actors)&&s.terrain?.current);
}
function worker(s){
 if(!context(s))return null;
 const id=s.hud.selected[0];
 if(!int(id)||id<=0)return null;
 const rows=s.actors.filter(a=>a?.id===id);
 if(rows.length!==1)return null;
 const a=rows[0];
 if(a.kind!=='worker'||a.seat!==s.seat||a.selected!==true||!int(a.team)||!Number.isFinite(a.hp)||a.hp<=0||typeof a.mode!=='string'||!pt(a.world,3)||!pt(a.cell,2)||!a.cell.every(int)||!mapCellCurrent(s.terrain,a.cell)||typeof a.has_cargo!=='boolean'||!int(a.cargo_amount)||a.cargo_amount<0||a.has_cargo!==(a.cargo_amount>0)||!int(a.cargo_material)||(!a.has_cargo&&a.cargo_material!==-1)||(a.has_cargo&&(a.cargo_material<0||a.cargo_material>=labels.length)))return null;
 return a;
}
// This private 4P Timber bridge already validates this opt-in contract. Never
// expose hidden coordinates or claim the ACK caused a job/deposit. The row's
// iron_deposited is PLAYER total, not per-worker! Only exact events prove deposit.
function logistics(s,a){
 const p=s.own_logistics_current;
 if(s.lineage!==3||s.terrain?.radius!==128||s.terrain?.width!==257||s.terrain?.hex!==false||p?.schema!=='vc-r272-current-own-iron-logistics/1'||p.session!==s.session||p.tick!==s.tick||!Array.isArray(p.workers)||!Array.isArray(p.events)||p.events.length>16)return null;
 const rows=p.workers.filter(q=>q?.worker===a.id),q=rows[0];
 if(rows.length!==1||q.cargo!==a.cargo_amount||q.material!==a.cargo_material||!int(q.stock)||!int(q.iron_deposited)||q.iron_deposited<0||!cell(q.entry,q.entry)||!mapCellCurrent(s.terrain,q.entry))return null;
 if(q.stock>=0){
  const r=s.stocks?.filter(x=>x.id===q.stock);
  if(!cell(q.stock_cell,q.stock_cell)||!mapCellCurrent(s.terrain,q.stock_cell)||!Array.isArray(r)||r.length>1||r.length===1&&(r[0].kind!==2||r[0].owner!==s.seat||!cell(r[0].cell,q.stock_cell)))return null;
 }else if(q.stock!==-1||!Array.isArray(q.stock_cell)||q.stock_cell.length)return null;
 const events=p.events.filter(v=>v?.worker===a.id&&v.session===s.session&&v.kind===2&&v.crop_origin===-1&&int(v.id)&&v.id>0&&int(v.stock)&&v.stock>=0&&int(v.amount)&&v.amount>0&&int(v.tick)&&v.tick>=0&&v.tick<=s.tick&&int(v.iron_deposited_after)&&v.iron_deposited_after>=v.amount&&v.iron_deposited_after<=q.iron_deposited&&cell(v.entry,q.entry)&&cell(v.stock_cell,v.stock_cell)&&mapCellCurrent(s.terrain,v.stock_cell)&&Array.isArray(v.bank_after)&&v.bank_after.length===3&&v.bank_after.every(n=>int(n)&&n>=0));
 return {row:q,events};
}
export function deriveWorkerDuty(shown,live,e,ready){
 try{
  if(!ready||!context(shown)||!context(live)||shown.session!==live.session||shown.seat!==live.seat||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>4||e?.session!==shown.session||e.sequence!==shown.sequence||e.actual_backend!=='webgl2'||e.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||!Array.isArray(e.missing)||e.missing.length||!Array.isArray(e.actors)||e.tick!==undefined&&e.tick!==shown.tick)return null;
  const a=worker(shown),b=worker(live);
  if(!a||!b||a.id!==b.id||a.team!==b.team||a.mode!==b.mode||a.cargo_amount!==b.cargo_amount||a.cargo_material!==b.cargo_material||a.has_cargo!==b.has_cargo)return null;
  const rows=e.actors.filter(q=>q?.id===a.id),r=rows[0];
  if(rows.length!==1||r.kind!=='worker'||r.team!==a.team||!near(r.position,a.world))return null;
  const v=a.visual,z=b.visual,p=r.pose;
  const clip=v&&z&&v.clip===z.clip&&v.playing===true&&z.playing===true&&p?.exact===true&&p.actual_source_phase_applied===true&&p.actual_native_snapshot_sample===true&&p.name===v.clip&&p.actual_source_playing===true?v.clip:null;
  let stage=modeNames[a.mode]??'其他工作';
  // The native worker may use a generic mining animation for another job.
  // Clip labels are animation state only, never a material assignment.
  if(a.mode==='gather'){
   if(['Walk','Run','carry_walk'].includes(clip))stage=a.has_cargo?'運貨行進':'採集任務・行進';
   else if(['gather_food','gather_wood'].includes(clip))stage='採集動作';
  }else if(a.mode==='return'&&['Walk','Run','carry_walk'].includes(clip)&&a.has_cargo)stage='回程・運貨';
  const la=logistics(shown,a),lb=logistics(live,b);
  let iron=null,deposit=null;
  if(la&&lb){
   const x=la.row,y=lb.row;
   if(a.mode==='gather'&&x.stock>=0&&x.stock===y.stock&&cell(x.stock_cell,y.stock_cell)&&x.phase===y.phase&&['seek','deliver'].includes(x.phase)){
    iron={stock_id:x.stock,phase:x.phase};
    if(x.phase==='deliver'&&a.has_cargo&&a.cargo_material===2)stage='鐵礦 #'+x.stock+'・運回';
    else if(x.phase==='seek')stage='鐵礦 #'+x.stock+(clip==='gather_food'||clip==='gather_wood'?'・採集動作':clip==='Walk'||clip==='Run'?'・行進':'・採集任務');
   }
   // Exact same native event, same selected actor, session and still-current
   // cells in BOTH packets. A player's aggregate counters alone prove nothing.
   const latest=la.events.filter(v=>shown.tick-v.tick<=16&&live.tick-v.tick<=16&&la.events.filter(z=>z.id===v.id).length===1&&lb.events.filter(z=>z.id===v.id&&JSON.stringify(z)===JSON.stringify(v)).length===1).sort((i,j)=>j.id-i.id)[0];
   if(latest)deposit={id:latest.id,tick:latest.tick,stock_id:latest.stock,amount:latest.amount,material:2};
  }
  const cargo=a.has_cargo?{material:a.cargo_material,amount:a.cargo_amount}:null;
  return {session:shown.session,seat:shown.seat,id:a.id,team:a.team,sequence:shown.sequence,live_sequence:live.sequence,tick:shown.tick,live_tick:live.tick,hp:a.hp,mode:a.mode,clip,stage,cargo,cargo_amount:a.cargo_amount,cargo_material:a.cargo_material,iron_job:iron,observed_iron_deposit:deposit,native_current_iron_job_verified:!!iron,arrival_verified:false,deposit_verified:!!deposit,request_causality_verified:false};
 }catch{return null;}
}
export function workerDutyDetail(q){
 if(!q)return null;
 const load=q.cargo?'載貨 '+labels[q.cargo.material]+' '+q.cargo.amount:q.observed_iron_deposit?'已入庫鐵礦 '+q.observed_iron_deposit.amount:'空手';
 return '生命 '+q.hp+' · '+q.stage+' · '+load;
}
export function paintWorkerDuty(el,q){
 if(!q){if(el.dataset.r42WorkerDuty!==undefined)delete el.dataset.r42WorkerDuty;if(el.hasAttribute('data-r42-worker-duty-note'))el.removeAttribute('data-r42-worker-duty-note');return;}
 const wire=JSON.stringify(q);
 if(el.dataset.r42WorkerDuty!==wire)el.dataset.r42WorkerDuty=wire;
 const c=q.observed_iron_deposit;
 const note=(c?'原生村民入庫事件 #'+c.id+'：鐵礦 '+c.amount+'；':'')+'載貨只表示目前背負資源；未核實到達或指令因果。';
 if(el.getAttribute('data-r42-worker-duty-note')!==note)el.setAttribute('data-r42-worker-duty-note',note);
}
