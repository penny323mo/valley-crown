"""R11 native generic construction acknowledgements, non-preview commands unchanged.
No new native request, no optimistic placement, no broader renderer admission."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R11 placement anchor mismatch "+a[:100])
    return s.replace(a,b,1)

def transform_console(s):
    s=once(s,'./compatibility-world-feedback-r5.mjs','./compatibility-world-feedback-r11.mjs')
    s=once(s,'worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy});',
           'worldFeedback.sent(rid,state,{type:"tap",actor:q.actorIntent?target.actorId:null,xy,at:target.at,shown:snapshot});')
    return once(s,'if(worldFeedback.reply(p))return;', 'if(worldFeedback.reply(p,client.snapshot))return;')

def overlay(p):
    s=(Path(p)/'runtime/compatibility-world-feedback-r5.mjs').read_text()
    s=once(s,'const finite=n=>', 'import {captureConstructionIntent,classifyConstructionReceipt} from "./current-native-construction-ack-r11.mjs";\nconst finite=n=>')
    s=once(s,'export function classifyWorldReply(p,q){','export function classifyWorldReply(p,q,live){')
    s=once(s," if(!p.accepted)return {tone:'error'",''' if(q.build)return classifyConstructionReceipt(p,q,live);
 if(!p.accepted)return {tone:'error' ''').replace("{tone:'error' ,text:","{tone:'error',text:",1)
    s=once(s,'sent(id,s,{type,actor=null,xy})','sent(id,s,{type,actor=null,xy,at=null,shown=null})')
    s=once(s,"last={id,session,actor,type,xy:[...xy],previousStatus:s.hud?.status??''};show('waiting','等待原生戰場回覆',xy);",
           "const build=type==='tap'?captureConstructionIntent(s,shown,at):null;last={id,session,actor,type,xy:[...xy],previousStatus:s.hud?.status??'',build};show('waiting',build?'等待原生建造回覆 · 尚未確認':'等待原生戰場回覆',xy);")
    s=once(s,"reject(own.xy,'暫時未有回覆 · 請再點擊');","if(own.build){last=null;show('neutral','未確認建造結果 · 先查看工地，避免重複下單',own.xy,4300);}else reject(own.xy,'暫時未有回覆 · 請再點擊');")
    s=once(s,"},2800);","},build?10000:2800);")
    s=once(s,"reply(p){const q=last,out=classifyWorldReply(p,q);","reply(p,live){const q=last,out=classifyWorldReply(p,q,live);")
    return {'runtime/compatibility-world-feedback-r11.mjs':s.encode(),'runtime/current-native-construction-ack-r11.mjs':JS.encode()}

JS=r'''
/** Read-only native receipt presentation for existing direct world-tap builds.
 * Never predicts legality, charges, placement, settlement completion or retries.
 * Existing 4P barracks preview bypasses this path. 2/6 geometry is source-only;
 * this module does not grant map/host/renderer admission.
 */
import {ground} from "./console-contract.mjs";
import {cellIndex,uniqueCell} from "./actual-topology.mjs";
import {planningMapCount} from "./current-placement-advice-r10.mjs";
const K=Object.freeze({housing:"民居",barracks:"兵營",stable:"馬廄",market:"市場",farm:"農田",woodlot:"林場",siege_workshop:"工坊",watchtower:"瞭望塔",storehouse:"倉庫"});
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),integer=Number.isSafeInteger;
const validCell=c=>Array.isArray(c)&&c.length===2&&c.every(integer);
const point=q=>Array.isArray(q)&&q.length===2&&q.every(Number.isFinite);
const sameMap=(a,b)=>!!a&&!!b&&a.width===b.width&&a.radius===b.radius&&a.hex===b.hex&&a.cell_m===b.cell_m;
function current(t,c){if(!validCell(c))return false;const i=cellIndex(t,...c);return i>=0&&!!t.current?.[i]&&!!t.explored?.[i]&&[1,2,3].includes(t.known?.[i]);}
function sameFootprint(a,b){return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.map(c=>c.join(",")).sort().join("|")===b.map(c=>c.join(",")).sort().join("|");}
function exactFootprint(site,t,prior,shown){
 const f=site?.footprint;
 if(!Array.isArray(f)||f.length<1||f.length>1024||!f.every(c=>validCell(c)&&current(t,c)&&current(prior,c)&&current(shown,c)))return false;
 if(new Set(f.map(c=>c.join(","))).size!==f.length||!f.some(c=>same(c,site.cell)))return false;
 return true;
}
function ownCurrentWorkers(s){
 const selected=s?.hud?.selected;
 return Array.isArray(selected)&&Array.isArray(s.actors)&&selected.some(id=>s.actors.some(a=>a.id===id&&a.kind==="worker"&&a.seat===s.seat&&a.selected===true&&current(s.terrain,a.cell)));
}
export function captureConstructionIntent(s,shown,at){
 const kind=s?.hud?.pending;
 if(!Object.hasOwn(K,kind))return null;
 // Preserve a construction-specific neutral timeout even if coordinates,
 // authority or camera are stale. No optimistic result in uncertain cases.
 const base={kind,label:K[kind],session:s.session,seat:s.seat,sequence:s.sequence,eligible:false};
 const n=planningMapCount(s);
 if(!n||!s.input_allowed||s.hud.lifecycle_state!=="battle"||!point(at)||!shown?.active||shown.session!==s.session||shown.hud?.pending!==kind||planningMapCount(shown)!==n||!sameMap(s.terrain,shown.terrain)||!same(s.view,shown.view)||!same(s.hud.selected,shown.hud.selected)||!ownCurrentWorkers(s)||!ownCurrentWorkers(shown))return base;
 const rect=s.view.logical_rect;
 if(!Array.isArray(rect)||rect.length!==4||!rect.every(Number.isFinite)||rect[2]<=0||rect[3]<=0||at[0]<rect[0]||at[0]>=rect[0]+rect[2]||at[1]<rect[1]||at[1]>=rect[1]+rect[3])return base;
 const p=ground(s.view,at);
 if(!Array.isArray(p)||p.length!==3||!p.every(Number.isFinite))return base;
 const t=s.terrain,target=uniqueCell(t,p[0],p[2]);
 if(!target||!current(t,target)||!current(shown.terrain,target))return base;
 return {...base,eligible:true,count:n,target,prior:t,shown:shown.terrain,priorIds:new Set((s.sites??[]).map(q=>q.id)),priorShownIds:new Set((shown.sites??[]).map(q=>q.id))};
}
function result(tone,text,accepted,siteId=null){
 return {tone,text,actualAccepted:accepted,actorConfirmed:false,actualConstructionReceipt:siteId!==null,siteId};
}
export function classifyConstructionReceipt(p,q,live){
 const b=q.build,kind=b?.kind,label=b?.label;
 if(!b||!Object.hasOwn(K,kind)||p.request_id!==q.id||p.session!==q.session||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 if(!p.accepted)return result("error","原生未接受"+label+"指令 · 請重新選址",false);
 const a=p.snapshot;
 // routed_input is delivery only. New site must appear in exact response,
 // still exist in the current native decoded snapshot, and have full current
 // native footprint in both pre-request views and present snapshot.
 const neutral=()=>result("neutral","原生已收到 · 未確認新"+label+"工地，先查看戰場",true);
 if(!b.eligible||!integer(a.sequence)||a.sequence<=b.sequence||!integer(live?.sequence)||live.sequence<a.sequence||a.active!==true||live.active!==true||a.hud?.lifecycle_state!=="battle"||live.hud?.lifecycle_state!=="battle"||live.session!==b.session||a.seat!==b.seat||live.seat!==b.seat||a.lineage!==3||live.lineage!==3||!sameMap(a.terrain,b.prior)||!sameMap(live.terrain,b.prior)||planningMapCount(live)!==b.count||!same(a.view,live.view)||!Array.isArray(a.sites)||!Array.isArray(live.sites))return neutral();
 const rows=a.sites.filter(x=>integer(x.id)&&x.id>=0&&!b.priorIds.has(x.id)&&!b.priorShownIds.has(x.id)&&x.owner===b.seat&&x.kind===kind&&same(x.cell,b.target)&&typeof x.done==="boolean");
 if(rows.length!==1)return neutral();
 const x=rows[0],now=live.sites.filter(y=>y.id===x.id&&y.owner===b.seat&&y.kind===kind&&same(y.cell,b.target)&&typeof y.done==="boolean");
 if(now.length!==1||!exactFootprint(x,live.terrain,b.prior,b.shown)||!exactFootprint(now[0],live.terrain,b.prior,b.shown)||!sameFootprint(x.footprint,now[0].footprint))return neutral();
 return result("success",now[0].done===true?"原生確認"+label+"已完成":"原生確認"+label+"工地 #"+x.id+" · 等待建造",true,x.id);
}
'''
