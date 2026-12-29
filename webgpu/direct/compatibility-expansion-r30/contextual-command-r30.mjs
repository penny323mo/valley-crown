/** R30: once per new confirmed native selection, expose the native presentation
 * deck instead of requiring an extra arbitrary '指令 +' tap. No new gameplay
 * command, no hidden row, no payment, no queue prediction or retry. */
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const ids=xs=>Array.isArray(xs)&&xs.every(x=>Number.isSafeInteger(x)&&x>=0)&&new Set(xs).size===xs.length;
const visible=(s,a)=>{try{return Array.isArray(a?.cell)&&a.cell.length===2&&a.cell.every(Number.isSafeInteger)&&mapCellCurrent(s.terrain,a.cell);}catch{return false;}};
const SITE=Object.freeze({barracks:'兵營',stable:'馬廄',range:'射箭場',siege_workshop:'攻城工場',house:'民居',housing:'民居',market:'市場',warehouse:'貨倉',storehouse:'貨倉',watchtower:'哨塔',farm:'農田',woodlot:'木材場',depot:'前哨倉'});
const ACTOR=Object.freeze({worker:'村民',spear:'長矛兵',bow:'弓箭手',horse:'騎兵',armour:'重甲兵',armor:'重甲兵',ram:'攻城槌',siege_crew:'攻城兵',guardian:'護盾兵'});
const valid=s=>s?.active===true&&s.paused!==true&&s.input_allowed===true&&Number.isSafeInteger(s.session)&&s.session>0&&Number.isSafeInteger(s.sequence)&&Number.isSafeInteger(s.tick)&&Number.isSafeInteger(s.seat)&&s.hud?.lifecycle_state==='battle'&&ids(s.hud.selected)&&Array.isArray(s.hud.commands)&&Array.isArray(s.actors)&&Array.isArray(s.sites)&&Array.isArray(s.keeps)&&s.terrain;
export function selectedCommandContext(s){
 if(!valid(s))return null;
 const h=s.hud,selected=h.selected.slice().sort((a,b)=>a-b);
 if(selected.length){
  if(h.facility!==-1)return null;
  const rows=s.actors.filter(a=>selected.includes(a.id)&&a.seat===s.seat&&a.selected===true&&Number.isFinite(a.hp)&&a.hp>0&&visible(s,a));
  if(rows.length!==selected.length||!ids(rows.map(a=>a.id)))return null;
  const allWorkers=rows.every(a=>a.kind==='worker'),title=rows.length===1?(ACTOR[rows[0].kind]??'單位'):rows.length+' 個單位';
  return {session:s.session,key:JSON.stringify([s.session,'actors',selected]),kind:allWorkers?'worker':'actor',title};
 }
 if(Number.isSafeInteger(h.facility)&&h.facility>=0){
  const rows=s.sites.filter(a=>a.id===h.facility&&a.owner===s.seat&&a.selected===true&&visible(s,a));
  if(rows.length!==1)return null;
  const a=rows[0];return {session:s.session,key:JSON.stringify([s.session,'facility',a.id]),kind:'facility',title:SITE[a.kind]??'建築',complete:a.done===true,id:a.id};
 }
 if(h.facility!==-1||h.status!=='已選主城。')return null;
 const keep=s.keeps.filter(a=>a.id===s.seat&&a.alive===true&&visible(s,a));
 // Native status is the explicit keep-selection proof (there is no selected
 // bit in keep rows). Require the actual unique own live and current keep too.
 return keep.length===1?{session:s.session,key:JSON.stringify([s.session,'keep',s.seat]),kind:'keep',title:'主城'}:null;
}
function exactOpenRow(s){
 if(!valid(s)||s.hud.pending||s.hud.rally===true)return null;
 const rows=s.hud.commands.filter(c=>c.method==='presentation_control'&&['deck_open','deck_close'].includes(c.action));
 if(rows.length!==1)return null;
 const r=rows[0];
 if(r.action!=='deck_open'||r.display_cost!=null||typeof r.token!=='string'||!r.token||typeof r.label!=='string'||!r.label.trim()||!Array.isArray(r.rect)||r.rect.length!==4||!r.rect.every(Number.isFinite)||r.rect[2]<=0||r.rect[3]<=0||s.hud.commands.filter(c=>c.token===r.token).length!==1)return null;
 return r;
}
const fingerprint=r=>JSON.stringify([r?.token,r?.method,r?.action,r?.label,r?.rect,r?.display_cost??null]);
export function actualContextOpenIntent(shown,live,context){
 const a=selectedCommandContext(shown),b=selectedCommandContext(live);
 if(!context||!a||!b||a.key!==context.key||a.key!==b.key||shown.sequence>live.sequence||shown.tick>live.tick)return null;
 const open=exactOpenRow(shown),now=exactOpenRow(live);
 return open&&now&&fingerprint(open)===fingerprint(now)?now:null;
}
export function createContextDeckOpening(){
 let seen=null,seenSession=null;
 return {observe(s,ready){
  if(!ready||!valid(s))return null; // Hold/pause/hidden never reset a consumed selection.
  if(seenSession!==s.session){seenSession=s.session;seen=null;}
  const context=selectedCommandContext(s),key=context?.key??null;
  if(key===seen)return null;
  seen=key; // Consume even if already open or currently targeting. No retry.
  return context&&exactOpenRow(s)?context:null;
 },reset(){seen=null;seenSession=null;}};
}
