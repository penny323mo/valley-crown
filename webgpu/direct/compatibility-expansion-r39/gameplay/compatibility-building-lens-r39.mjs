// An explicit, camera-only player control. No model mutation or auto-focus.
import {project} from "./console-contract.mjs";
import {mapCapability,mapCellCurrent} from "./compatibility-native-map-topology-r6.mjs";
const arr=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const near=(a,b)=>arr(a,3)&&arr(b,3)&&a.every((x,i)=>Math.abs(x-b[i])<1e-4);
const names={housing:"民居",house:"民居",barracks:"兵營",stable:"馬廄",market:"市場",warehouse:"貨倉",storehouse:"貨倉",farm:"農田",woodlot:"林場",siege_workshop:"攻城工場",range:"射箭場",watchtower:"瞭望塔",depot:"前哨"};
function allowed(s){
 return s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==="battle"&&!s.hud.pending&&s.hud.rally!==true&&Number.isSafeInteger(s.session)&&Number.isSafeInteger(s.sequence)&&Number.isSafeInteger(s.tick)&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.sites)&&Array.isArray(s.keeps)&&Array.isArray(s.hud.selected)&&arr(s.view?.logical_rect,4)&&s.view.logical_rect[2]>0&&s.view.logical_rect[3]>0&&Number.isFinite(s.view.orthographic_size)&&s.view.orthographic_size>=12-1e-6&&s.view.orthographic_size<=145+1e-6;
}
const context=s=>JSON.stringify([s.session,s.seat,s.hud.selected,s.hud.facility,s.view]);
function entity(s){
 const id=s.hud.facility;
 if(Number.isSafeInteger(id)&&id>=0){
  const rows=s.sites.filter(a=>a.id===id&&a.owner===s.seat&&a.selected===true&&a.done===true&&arr(a.cell,2)&&arr(a.world,3)&&mapCellCurrent(s.terrain,a.cell)&&Array.isArray(a.footprint)&&a.footprint.length&&a.footprint.every(c=>mapCellCurrent(s.terrain,c)));
  if(rows.length!==1)return null;
  const a=rows[0];return {type:"site",id:a.id,kind:a.kind,name:names[a.kind]??"建築",cell:a.cell,world:a.world,footprint:a.footprint};
 }
 if(id!==-1)return null;
 const rows=s.keeps.filter(k=>k.id===s.seat&&k.alive===true&&arr(k.cell,2)&&arr(k.world,3)&&mapCellCurrent(s.terrain,k.cell));
 if(rows.length!==1)return null;
 const k=rows[0];return {type:"keep",id:k.id,kind:"town_center",name:"主城",cell:k.cell,world:k.world};
}
export function buildingLensTarget(shown,live,e){
 try{
  if(!allowed(shown)||!allowed(live)||context(shown)!==context(live)||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>8||e?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH"||e.actual_backend!=="webgl2"||e.session!==shown.session||e.sequence!==shown.sequence||e.missing?.length!==0)return null;
  const a=entity(shown),b=entity(live);if(!a||!b||!eq(a,b))return null;
  const id=a.type+":"+a.id;
  if(e.staticRows?.filter(q=>q.id===id).length!==1)return null;
  if(a.type==="keep"){
   const rows=e.tevy?.rendered?.filter(q=>q.id===id&&q.kind==="town_center"&&q.actual_full_triangle_sat===true&&q.actual_current_occupied_cells===81&&near(q.world,a.world));
   if(rows?.length!==1)return null;
  }
  const v=live.view,[x,y,w,h]=v.logical_rect,center=[x+w/2,y+h/2],p=project(v,a.world);
  const closeSize=a.type==="keep"?17:13;
  const close=v.orthographic_size<=closeSize+0.2;
  const targetSize=close?29:closeSize;
  const zoom=Math.max(.5,Math.min(2,targetSize/v.orthographic_size));
  // Native applies clamped zoom first, then pan_pixels. Correct the old
  // current projection's displacement by the new magnification.
  const pan=p.map((q,i)=>(q-center[i])/zoom);
  if(!pan.every(Number.isFinite)||Math.abs(pan[0])>w||Math.abs(pan[1])>h||Math.abs(zoom-1)<1e-5&&Math.hypot(...pan)<1)return null;
  return {...b,session:live.session,sequence:live.sequence,tick:live.tick,context:context(live),selection:[...live.hud.selected],facility:live.hud.facility,sourceSize:v.orthographic_size,targetSize:v.orthographic_size*zoom,wide:close,pan,zoom};
 }catch{return null;}
}
export function lensReceipt(p,q){
 if(!q||p?.request_id!==q.request_id||p.session!==q.session||p.snapshot?.session!==q.session||typeof p.accepted!=="boolean")return null;
 const s=p.snapshot,actual=s.view?.orthographic_size,unchanged=eq(s.hud?.selected,q.selection)&&s.hud?.facility===q.facility;
 const vp=s.view?.logical_rect;let centered=false;
 if(arr(vp,4)&&Number.isFinite(actual)){
  try{const xy=project(s.view,q.world);centered=Math.hypot(xy[0]-vp[0]-vp[2]/2,xy[1]-vp[1]-vp[3]/2)<3;}catch{}
 }
 return {type:"r39-building-lens-receipt",request_id:q.request_id,session:q.session,entity_type:q.type,entity_id:q.id,accepted:p.accepted,camera_size_before:q.sourceSize,camera_size_after:actual,selection_unchanged:unchanged,centered,zoom_confirmed:p.accepted&&Number.isFinite(actual)&&Math.abs(actual-q.targetSize)<1e-3&&unchanged};
}
export function mountBuildingLens({host,mapbox,getShown,getLive,getEvidence,ready,onCamera,onReceipt}){
 const b=document.createElement("button"),label=document.createElement("span"),status=document.createElement("span"),style=document.createElement("style");
 b.type="button";b.className="vc-r39-building-lens";b.dataset.r39BuildingLens="true";b.hidden=true;b.append(label,status);status.className="vc-r39-lens-status";status.setAttribute("aria-live","polite");status.hidden=true;
 style.textContent=".vc-battle .vc-r39-building-lens{pointer-events:auto;min-height:44px;width:100%;display:grid;align-content:center;justify-items:center;gap:2px;padding:2px;background:linear-gradient(160deg,#43594a,#152d29);border:1px solid #c5ac77;border-radius:3px;color:#f6e6bd;font:750 11px/1.1 system-ui;touch-action:manipulation}.vc-battle .vc-r39-building-lens:disabled{opacity:.65}.vc-r39-lens-status{font-size:9px;color:#d4e2bf}.vc-r39-building-lens[hidden],.vc-r39-lens-status[hidden]{display:none!important}";
 host.append(style);mapbox.append(b);
 let target=null,pending=null,disposed=false,stamp=0;
 const clear=()=>{pending=null;target=null;b.hidden=true;status.hidden=true;};
 function fresh(){return !disposed&&!host.hidden&&ready()?buildingLensTarget(getShown(),getLive(),getEvidence()):null;}
 function sync(){
  if(pending&&performance.now()-stamp>2800){pending=null;status.textContent="未有原生回覆";status.hidden=false;}
  const n=getLive();if(pending&&n?.session!==pending.session)clear();
  target=fresh();b.hidden=!target&&!pending;b.disabled=!!pending||!target;
  if(target){label.textContent=target.wide?"戰術視角":"近看"+target.name;b.setAttribute("aria-label",label.textContent+"；只移動鏡頭，不下令");}
 }
 b.addEventListener("click",e=>{
  if(!e.isTrusted||b.hidden||b.disabled||pending)return;
  const q=fresh();if(!q||!target||q.id!==target.id||q.type!==target.type||q.context!==target.context)return;
  const rid=onCamera(q);if(!Number.isSafeInteger(rid)||rid<=0)return;
  pending={...q,request_id:rid};stamp=performance.now();b.disabled=true;status.textContent="等待鏡頭回覆";status.hidden=false;
 });
 return {sync,hide:clear,reply(p){const r=lensReceipt(p,pending);if(!r)return;pending=null;status.textContent=r.zoom_confirmed&&r.centered?"鏡頭已確認":r.zoom_confirmed?"已縮放 · 邊界限制":"鏡頭未確認";status.hidden=false;onReceipt(r);sync();},dispose(){disposed=true;clear();style.remove();b.remove();}};
}
