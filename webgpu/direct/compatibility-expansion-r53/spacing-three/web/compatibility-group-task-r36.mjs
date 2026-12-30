import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Exact native group labour readback. Presentation only; never emits a
 * second command, invents a resource target, job, arrival, or bank deposit.
 * Existing native group worldTap remains the single authority.
 */
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const int=Number.isSafeInteger;
const military=new Set(['spear','bow','horse','armor','armour','guardian','ram','siege_crew']);
const labels=['糧','木','鐵'];
const reports=Object.freeze({'村民已出發採集糧食。':'糧食','村民已出發採集木材。':'木材','村民已出發採集鐵礦。':'鐵礦','村民已出發採集林場木材。':'林場木材','村民正在採集林場木材。':'林場木材'});
const eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
const context=s=>s?.active===true&&isAdmittedSpacingFrame(s)&&s.seat===0&&s.input_allowed===true&&s.paused===false&&int(s.session)&&s.session>0&&int(s.tick)&&s.tick>=0&&int(s.sequence)&&s.sequence>=0&&s.hud?.lifecycle_state==='battle'&&s.hud.facility===-1&&!s.hud.pending&&s.hud.rally!==true;
function selected(s){
 try{
  if(!context(s)||!Array.isArray(s.hud.selected)||!Array.isArray(s.actors)||!s.terrain?.current||!s.terrain.explored||!s.terrain.known)return null;
  const ids=s.hud.selected.slice().sort((a,b)=>a-b);
  if(ids.length<2||ids.length>96||ids.some(i=>!int(i)||i<=0)||new Set(ids).size!==ids.length)return null;
  const wanted=new Set(ids),index=new Map();
  // O(actors + selected); no repeated terrain traversal or DOM layout.
  for(const a of s.actors){
   if(!wanted.has(a?.id))continue;
   if(index.has(a.id)||a.seat!==s.seat||!int(a.team)||a.selected!==true||!Number.isFinite(a.hp)||a.hp<=0||typeof a.mode!=='string'||!Array.isArray(a.cell)||a.cell.length!==2||!a.cell.every(int)||!mapCellCurrent(s.terrain,a.cell)||!(a.kind==='worker'||military.has(a.kind)))return null;
   if(a.kind==='worker'&&(!int(a.cargo_amount)||a.cargo_amount<0||typeof a.has_cargo!=='boolean'||a.has_cargo!==(a.cargo_amount>0)||(a.has_cargo&&(!int(a.cargo_material)||a.cargo_material<0||a.cargo_material>2))))return null;
   index.set(a.id,a);
  }
  const rows=ids.map(i=>index.get(i));if(rows.some(a=>!a))return null;
  const workers=rows.filter(a=>a.kind==='worker');return workers.length?{ids,rows,workers}:null;
 }catch{return null;}
}
const signature=g=>g.rows.map(a=>[a.id,a.kind,a.seat,a.team].join(':')).join('|');
const same=(a,b)=>!!a&&!!b&&eq(a.ids,b.ids)&&signature(a)===signature(b);
function materialStatus(text){
 if(Object.hasOwn(reports,text))return {resource:reports[text],nativeAssigned:null,already:text==='村民正在採集林場木材。'};
 const m=typeof text==='string'&&/^已安排([12])名村民耕作（最多2人）。$/.exec(text);
 return m?{resource:'農田',nativeAssigned:Number(m[1]),already:false}:null;
}
export function captureGroupTask(id,s,shown,intent={}){
 if(!s||!shown||!int(id)||id<=0||intent.type!=='tap'||intent.directActor||intent.hostile||intent.militaryGround||shown?.session!==s?.session||shown.sequence>s.sequence||shown.tick>s.tick)return null;
 const g=selected(s),d=selected(shown);if(!same(g,d))return null;
 return {id,session:s.session,sequence:s.sequence,tick:s.tick,seat:s.seat,ids:g.ids,signature:signature(g),workers:g.workers.map(a=>({id:a.id,mode:a.mode,empty:a.cargo_amount===0}))};
}
export function exactGroupTaskReply(q,p,live){
 if(!q||p?.accepted!==true||p.request_id!==q.id||p.session!==q.session||p.snapshot?.session!==q.session||live?.session!==q.session||live.seat!==q.seat||p.snapshot.sequence!==live.sequence||p.snapshot.tick!==live.tick||live.sequence<=q.sequence||live.tick<q.tick||p.snapshot.hud?.status!==live.hud?.status)return null;
 const g=selected(live),status=live.hud.status,m=materialStatus(status);
 if(!g||!m||signature(g)!==q.signature||!eq(g.ids,q.ids)||m.nativeAssigned!==null&&m.nativeAssigned>g.workers.length)return null;
 const nowGather=g.workers.filter(a=>a.mode==='gather');if(!nowGather.length)return null;
 const newGather=nowGather.filter(a=>q.workers.some(b=>b.id===a.id&&b.mode!=='gather'&&b.mode!=='build'&&b.empty));
 // An already-gathering woodlot reply, or contradictory farm count, cannot
 // confirm any fresh assignments. Even a transition proves mode, never job ID.
 if(m.already&&newGather.length||m.nativeAssigned!==null&&newGather.length>m.nativeAssigned)return null;
 return {type:'r36-group-gather-receipt',request_id:q.id,session:q.session,sequence:live.sequence,tick:live.tick,selected_ids:g.ids.slice(),worker_ids:g.workers.map(a=>a.id),native_status:status,reported_resource:m.resource,native_reported_farm_assignment_count:m.nativeAssigned,actualAccepted:true,new_gather_mode_ids:newGather.map(a=>a.id),observed_gather_mode_ids:nowGather.map(a=>a.id),target_verified:false,individual_assignment_verified:false,arrival_verified:false,deposit_verified:false,signature:q.signature};
}
export function deriveGroupTask(shown,live,record=null){
 const g=selected(shown),n=selected(live);
 if(shown?.session!==live?.session||!same(g,n)||shown.sequence>live.sequence||shown.tick>live.tick)return null;
 const modes={idle:0,gather:0,move:0,build:0,repair:0,other:0},cargo=[0,0,0];
 let carrying=0,emptyNonBuild=0;
 for(const a of g.workers){
  const k=a.mode==='depot_build'?'build':a.mode;
  modes[Object.hasOwn(modes,k)?k:'other']++;
  if(a.has_cargo){carrying++;cargo[a.cargo_material]+=a.cargo_amount;}else if(k!=='build')emptyNonBuild++;
 }
 const soldiers=g.rows.length-g.workers.length,attacking=g.rows.filter(a=>a.kind!=='worker'&&a.mode==='attack').length;
 const receipt=record&&record.session===shown.session&&record.signature===signature(g)&&shown.sequence>=record.sequence&&shown.tick>=record.tick&&shown.tick-record.tick<=160&&live.hud.status===record.native_status?{request_id:record.request_id,resource:record.reported_resource,new_gather_mode_count:record.new_gather_mode_ids.length,native_farm_assigned_count:record.native_reported_farm_assignment_count}:null;
 const goods=cargo.map((v,i)=>v?labels[i]+v:null).filter(Boolean);
 const detail=['村民 '+g.workers.length,'採集 '+modes.gather,'待命 '+modes.idle];
 if(modes.move)detail.push('移動 '+modes.move);
 if(modes.build)detail.push('工程 '+modes.build);
 if(modes.repair)detail.push('修復 '+modes.repair);
 if(modes.other)detail.push('其他 '+modes.other);
 if(soldiers)detail.push('兵 '+soldiers+(attacking?'（攻 '+attacking+'）':''));
 const labour=detail.join(' · '),haul=goods.length?'載貨 '+goods.join(' / ')+'（'+carrying+'人）':'空手 '+(g.workers.length-carrying)+'人';
 const verdict=receipt?'原生回覆 '+receipt.resource+(receipt.native_farm_assigned_count!==null?' · 安排 '+receipt.native_farm_assigned_count+' 人':'')+' · 新轉採集 '+receipt.new_gather_mode_count+' 人':'點資源採集 · 點地移動'+(soldiers?' · 點敵迎戰':'');
 return {total:g.rows.length,workers:g.workers.length,soldiers,attacking,modes,cargo,carrying,empty_non_build:emptyNonBuild,receipt,text:labour+' ｜ '+haul+' ｜ '+verdict,authority_text:'原生可見己方所選單位；載貨是目前背負的貨，不是已入庫資源；採集回覆不證明個別目標或送達。'};
}
export function createGroupTaskReadback(){
 let pending=null,record=null;
 function clear(){pending=record=null;}
 return {clear,sent(id,s,shown,intent){clear();pending=captureGroupTask(id,s,shown,intent);},
  reply(p,live){if(pending?.id!==p?.request_id)return null;const q=pending;pending=null;record=exactGroupTaskReply(q,p,live);return record;},
  observe(shown,live,ready){
   if(!ready||!context(live)){clear();return null;}
   const g=selected(live);
   if(!g||record&&(record.session!==live.session||record.signature!==signature(g)||live.tick-record.tick>160||live.hud.status!==record.native_status)){record=null;}
   if(pending&&(pending.session!==live.session||!g||pending.signature!==signature(g)||live.tick-pending.tick>160))pending=null;
   return deriveGroupTask(shown,live,record);
  }};
}
// Existing non-interactive group footer only; no additional controls or
// geometry changes. Keep the native march panel if there is an active march.
export function paintGroupTask(el,state){
 if(!state||el.hidden){if(el.dataset.r36GroupTask!==undefined)delete el.dataset.r36GroupTask;return;}
 const wire=JSON.stringify(state);
 if(el.dataset.r36GroupTask!==wire)el.dataset.r36GroupTask=wire;
 if(el.dataset.r19March!==undefined)return;
 if(el.textContent!==state.text)el.textContent=state.text;
 if(el.getAttribute('aria-label')!==state.text+'。'+state.authority_text)el.setAttribute('aria-label',state.text+'。'+state.authority_text);
 if(el.title!==state.authority_text)el.title=state.authority_text;
}
