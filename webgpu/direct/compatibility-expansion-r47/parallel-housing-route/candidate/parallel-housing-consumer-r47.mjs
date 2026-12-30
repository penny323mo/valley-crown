/** Detached strict native V45 preview decoder. Never creates commands or
 * substitutes old V35/2P/4P samples. Frame must be actually committed by
 * the native-authoritative renderer; caller supplies current visibility. */
export const PROFILE='r46-parallel-ground-preview-v1';
export const BRIDGE='vc-r47-parallel-housing-six/1';
export const MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';
export const GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';
export const SCHEMA='vc-parallel-current-housing-preview/1';
const integer=Number.isSafeInteger;
const cell=x=>Array.isArray(x)&&x.length===2&&x.every(integer);
const eq=(a,b)=>cell(a)&&cell(b)&&a[0]===b[0]&&a[1]===b[1];
const stamp=(a,b)=>a&&b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
const cameraKey=v=>v?JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]):null;
const labels={clear_current_sample:'可嘗試建造｜尚未付款',worker_busy:'村民正建造其他工程',worker_delivery:'村民需先交付貨物',resources:'資源不足',housing_cap:'住屋已達上限',public_route:'保留主要道路，請選其他空地',occupied:'地形或單位佔用地基',placement_restricted:'此位置暫不符合建造條件',not_current:'視野未足，未能確認',stale_sample:'視野已更新，未能確認',rate_limited:'等待下一次選址'};
const neutral=(reason='unconfirmed')=>({state:'neutral',tone:'neutral',reason,label:labels[reason]??'點按由原生規則確認',footprint:[]});
const blocked=new Set(['worker_busy','worker_delivery','resources','housing_cap','public_route','occupied','placement_restricted']);
function nativeIdentity(s){const p=s?.six_authority;return s?.active===true&&s.lineage===47&&s.seat===0&&p?.profile===BRIDGE&&p.housing_preview_profile===PROFILE&&p.save_mode==='fresh_only_codec_unqualified'&&p.count===6&&p.model===MODEL&&p.geometry===GEOMETRY&&p.coordinate_space==='axial_qr'&&p.native_direct_scene===true&&p.host_native_draw_lease===false&&p.native_current_only_art===true&&s.terrain?.hex===true&&s.terrain.width===337&&s.terrain.radius===168;}
function exactFrame(frame){const f=frame?.snapshot,r=frame?.rendered;return nativeIdentity(f)&&r?.actualFrame===true&&!r.error&&stamp(f,r)&&cameraKey(f.view)===cameraKey(r.actualCamera)&&frame.actualMapCount===6&&frame.actualGeometry===GEOMETRY&&frame.actualModel===MODEL&&typeof frame.now==='function';}
function validFootprint(list,center,now){return Array.isArray(list)&&list.length===13&&list.every(c=>cell(c)&&now(c))&&new Set(list.map(c=>c.join(','))).size===13&&list.some(c=>eq(c,center));}
export function decodeParallelGroundPreview(reply,request,frame){
 try{
  if(!exactFrame(frame)||!request||request.model!==MODEL||request.geometry!==GEOMETRY||request.kind!=='housing'||frame.latestKey!==request.key)return neutral();
  const row=reply?.placement_preview_current_v1,s=reply?.snapshot,f=frame.snapshot;
  if(!row||!nativeIdentity(s)||reply.accepted!==true||reply.reason!=='read_only_parallel_current_housing_preview'||reply.request_id!==request.request_id||reply.session!==request.session)return neutral();
  if(row.schema!==SCHEMA||row.profile!==PROFILE||row.model!==MODEL||row.geometry!==GEOMETRY||row.kind!=='housing'||row.session!==request.session||row.sample_sequence!==request.view_sequence||row.advisory!==true||row.payment!==false||row.model_mutated!==false)return neutral();
  if(!s.input_allowed||!f.input_allowed||s.session!==row.session||s.sequence!==row.sample_sequence+1||s.tick!==row.tick||!stamp(s,f)||s.hud?.pending!=='housing'||f.hud?.pending!=='housing'||s.hud.rally!==false||f.hud.rally!==false)return neutral();
  if(row.state==='unknown'||row.state==='unsupported'){if('footprint'in row||'worker'in row||'cell'in row)return neutral();return neutral(row.reason);}
  if(row.state!=='allowed'&&row.state!=='blocked'||(row.state==='allowed'?row.reason!=='clear_current_sample':!blocked.has(row.reason)))return neutral();
  if(!integer(row.worker)||row.worker!==request.worker||!eq(row.cell,request.expectedCell)||!frame.now(row.cell)||!validFootprint(row.footprint,row.cell,frame.now))return neutral();
  for(const sample of [s,f])if(sample.hud.selected?.length!==1||sample.hud.selected[0]!==row.worker||!sample.actors?.some(a=>a.id===row.worker&&a.kind==='worker'&&a.seat===0&&frame.now(a.cell)))return neutral();
  return {state:row.state,tone:row.state==='allowed'?'green':'red',reason:row.reason,label:labels[row.reason],footprint:row.footprint.map(c=>[...c]),advisory:true,profile:PROFILE,model:MODEL,geometry:GEOMETRY};
 }catch{return neutral();}
}
/** Independent actual payment verification only. No local affordability or
 * inferred order; no model updates or commands. Accepts no old map evidence. */
export function verifyParallelPaidHousing(reply,request,frame){
 try{
  if(!request||request.model!==MODEL||request.geometry!==GEOMETRY||!exactFrame(frame))return null;
  const s=reply?.snapshot,f=frame.snapshot;
  if(!nativeIdentity(s)||!stamp(s,f)||reply.session!==request.session||reply.request_id!==request.id||reply.accepted!==true||reply.reason!=='routed_native_input'||s.session!==request.session||s.sequence<=request.sequence||s.hud?.pending!=='')return null;
  const sites=s.sites?.filter(x=>x.owner===0&&x.kind==='housing'&&x.done===false&&eq(x.cell,request.cell)&&!request.priorIds.includes(x.id));
  if(sites?.length!==1||!integer(sites[0].id)||!validFootprint(sites[0].footprint,request.cell,frame.now))return null;
  const actual=f.sites?.find(x=>x.id===sites[0].id&&x.owner===0&&x.kind==='housing'&&x.done===false&&eq(x.cell,request.cell));
  if(!actual||!validFootprint(actual.footprint,request.cell,frame.now)||new Set(actual.footprint.map(x=>x.join(','))).size!==13||!sites[0].footprint.every(c=>actual.footprint.some(v=>eq(c,v))))return null;
  const bank=s.hud.bank,after=f.hud.bank,prior=request.bank;
  if(![bank,after,prior].every(x=>Array.isArray(x)&&x.length===3&&x.every(integer))||!bank.every((x,i)=>x===after[i])||prior[0]-bank[0]!==0||prior[1]-bank[1]!==45||prior[2]-bank[2]!==0)return null;
  return {request_id:request.id,session:s.session,sequence:s.sequence,tick:s.tick,site:sites[0].id,cell:sites[0].cell.slice(),footprint:sites[0].footprint.map(c=>c.slice()),before:prior.slice(),after:bank.slice(),paid:true,completed:false,model:MODEL,geometry:GEOMETRY};
 }catch{return null;}
}
