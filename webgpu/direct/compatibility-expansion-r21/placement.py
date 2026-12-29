"""R21: market plot survey and exact single-worker native gather readback.
Read-only visual hints. No new input surface, route, automatic purchase or model.
"""
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R21 exact anchor: '+a[:100]+' count='+str(s.count(a)))
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'from "./compatibility-site-survey-r18.mjs";','from "./compatibility-market-survey-r21.mjs";')
 s=once(s,'from "./compatibility-world-feedback-r17.mjs";','from "./compatibility-world-feedback-r21.mjs";')
 s=once(s,'onGroupReceipt:v=>onGesture(v)}),boxPreview=','onGroupReceipt:v=>onGesture(v),onGatherReceipt:v=>onGesture(v)}),boxPreview=')
 return s

def advice(s):
 s=once(s,"// Source-exact classic masks: measured symmetric rotated convex intersection","// Source-exact classic masks (market HALF=1.35,1.00 shares barracks masks; exact symmetric convex SAT against source tile polygons).\n// Market advice is read-only and does not expose a market preview protocol.\n// Source-exact classic masks: measured symmetric rotated convex intersection")
 s=once(s,"!['barracks','housing'].includes(kind)","!['barracks','housing','market'].includes(kind)")
 s=once(s,"const inside=t.hex?(kind==='barracks'?","const large=kind==='barracks'||kind==='market';\n  const inside=t.hex?(large?")
 s=once(s,"):(kind==='barracks'?Math.abs(x)+Math.abs(z)<=3","):(large?Math.abs(x)+Math.abs(z)<=3")
 s=once(s,"!['housing','barracks'].includes(kind)","!['housing','barracks','market'].includes(kind)")
 return s

def survey(s):
 s=once(s,"from './current-placement-advice-r18.mjs';","from './current-market-placement-advice-r21.mjs';")
 s=once(s,"const names={housing:'民居',barracks:'兵營'}","const names={housing:'民居',barracks:'兵營',market:'市集'}")
 s=once(s,"r?.method==='command'&&['barracks','housing'].includes(row.action)","r?.method==='command'&&['barracks','housing'].includes(row.action)") if False else s
 s=once(s,"row?.method==='command'&&['barracks','housing'].includes(row.action)?row.action:null","row?.method==='command'&&row.action==='grand_market_build'?'market':row?.method==='command'&&['barracks','housing'].includes(row.action)?row.action:null")
 s=once(s,"if(!w||!Object.hasOwn(names,kind))return null;","if(!w||!Object.hasOwn(names,kind)||kind==='market'&&s.hud.age<2)return null;")
 # More meaningful site hints from existing measured route evidence. Never present shortest advisory
 # as travel time or an authoritative path.
 s=once(s,"contacts:e.visibleBothWorkContacts,nativeLegalUnverified:true,view:a.view","contacts:e.visibleBothWorkContacts,approachSteps:e.visibleApproachSteps,nativeLegalUnverified:true,view:a.view")
 s=once(s,"const action=p.a.kind==='barracks'&&p.a.mapCount===4?'點格先核實':'點空地交原生判定';","const action=p.a.kind==='barracks'&&p.a.mapCount===4?'點格先核實':p.a.kind==='market'?'點空地直接交原生建造判定；沒有市集預覽協議':'點空地交原生判定';")
 s=once(s,"(candidates.length?'琥珀 '+candidates.length+' 個候選，未核准；':'未標示不等於不能建造；')","(candidates.length?'琥珀 '+candidates.length+' 個候選，未核准；'+candidates.map((v,i)=>String(i+1)+'號 接近點'+v.contacts).join('／')+'；':'未標示不等於不能建造；')")
 return s

GATHER=r'''/** Direct worker gathering receipt. One matching validated native response;
 * no target ID/job/path exported or inferred. No resource/cargo/deposit guess.
 */
import {mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const integer=Number.isSafeInteger;
const materials=Object.freeze({"村民已出發採集糧食。":"糧食","村民已出發採集木材。":"木材","村民已出發採集鐵礦。":"鐵礦","村民已出發採集林場木材。":"林場木材","村民正在採集林場木材。":"林場木材"});
const allowed=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&integer(s.session)&&integer(s.sequence)&&integer(s.tick)&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&s.hud.selected?.length===1;
function selectedWorker(s){
 if(!allowed(s)||!Array.isArray(s.actors))return null;
 const rows=s.actors.filter(a=>a.id===s.hud.selected[0]&&integer(a.id)&&a.id>0&&a.kind==="worker"&&a.seat===s.seat&&a.selected===true&&Number.isFinite(a.hp)&&a.hp>0&&mapCellCurrent(s.terrain,a.cell));
 return rows.length===1?rows[0]:null;
}
export function captureDirectGather(s,type,actor){
 try{
  if(type!=="tap"||actor!==null)return null;
  const w=selectedWorker(s);if(!w||typeof w.mode!=="string"||w.mode==="gather"||w.mode==="build"||w.has_cargo===true||w.cargo_amount!==0)return null;
  return {session:s.session,sequence:s.sequence,tick:s.tick,seat:s.seat,worker:w.id,priorMode:w.mode};
 }catch{return null;}
}
export function exactDirectGatherReceipt(p,q,live){
 try{
  const e=q?.gather;
  if(!e||!p||p.accepted!==true||p.request_id!==q.id||p.session!==q.session||e.session!==q.session||p.snapshot?.session!==e.session||live?.session!==e.session||live.seat!==e.seat||
      p.snapshot.sequence!==live.sequence||p.snapshot.tick!==live.tick||live.sequence<=e.sequence||live.tick<e.tick||p.snapshot.hud?.status!==live.hud?.status)return null;
  const w=selectedWorker(live);
  if(!w||w.id!==e.worker||w.mode!=="gather"||e.priorMode==="gather")return null;
  const status=live.hud.status;
  const farm=status==="已安排1名村民耕作（最多2人）。";
  if(!farm&&!Object.hasOwn(materials,status))return null;
  const resource=farm?"農田":materials[status];
  return {type:"direct-worker-gather-receipt",tone:"success",text:"原生已確認採集指令 · "+resource,actualAccepted:true,actorConfirmed:false,worker:w.id,request_id:q.id,session:e.session,sequence:live.sequence,tick:live.tick,from_mode:e.priorMode,to_mode:w.mode,native_status:status,reported_resource:resource,target_verified:false,arrival_verified:false,deposit_verified:false};
 }catch{return null;}
}
'''

def feedback(s):
 s=once(s,'import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";','import {classifyMilitaryReceipt} from "./compatibility-direct-ground-r16.mjs";\nimport {captureDirectGather,exactDirectGatherReceipt} from "./compatibility-direct-gather-r21.mjs";')
 s=once(s,' if(q.type==="box")return classifyGroupBox(p,q);',' if(q.type==="box")return classifyGroupBox(p,q);\n const gather=exactDirectGatherReceipt(p,q,live);if(gather)return gather;')
 s=once(s,'onGroupReceipt=()=>{}})','onGroupReceipt=()=>{},onGatherReceipt=()=>{}})')
 s=once(s,'groupBefore:groupSelection(s)?.ids??null};','groupBefore:groupSelection(s)?.ids??null,gather:captureDirectGather(s,type,actor)};')
 s=once(s,'else if(q.militaryGround)onMilitaryReceipt(out);show','else if(out.type==="direct-worker-gather-receipt")onGatherReceipt(out);else if(q.militaryGround)onMilitaryReceipt(out);show')
 s=once(s,"else if(own.militaryGround){last=null;show(\"neutral\",\"未確認移動結果 · 先查看部隊\",own.xy,3000);}else reject","else if(own.militaryGround){last=null;show(\"neutral\",\"未確認移動結果 · 先查看部隊\",own.xy,3000);}else if(own.gather){last=null;show(\"neutral\",\"未確認採集結果 · 先查看村民狀態\",own.xy,3000);}else reject")
 return s

def overlay(p):
 return {
  'runtime/current-market-placement-advice-r21.mjs':advice((p/'runtime/current-placement-advice-r18.mjs').read_text()).encode(),
  'runtime/compatibility-market-survey-r21.mjs':survey((p/'runtime/compatibility-site-survey-r18.mjs').read_text()).encode(),
  'runtime/compatibility-world-feedback-r21.mjs':feedback((p/'runtime/compatibility-world-feedback-r17.mjs').read_text()).encode(),
  'runtime/compatibility-direct-gather-r21.mjs':GATHER.encode()
 }
