/** Native rally targeting UX only. No new command, optimistic order, route
 * inference, persisted marker, queue count or simulation state. */
import {ground} from './console-contract.mjs';
import {uniqueCell} from './actual-topology.mjs';
import {mapCapability,mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
const ownKinds=new Set(['barracks','stable']);
const integer=Number.isSafeInteger;
const point=(p,n=2)=>Array.isArray(p)&&p.length===n&&p.every(Number.isFinite);
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const camera=s=>JSON.stringify([s.view.logical_rect,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect]);
const inside=(p,r)=>point(p)&&point(r,4)&&r[2]>0&&r[3]>0&&p[0]>=r[0]&&p[0]<r[0]+r[2]&&p[1]>=r[1]&&p[1]<r[1]+r[3];
const nativeStatus='已設集合點，新兵會自動行過去。';
const nativeDenied='集合點要揀可見、行得到嘅空地。';
export function rallyArmed(shown,live){return shown?.hud?.rally===true||live?.hud?.rally===true;}
function selectedSite(s){
 const h=s?.hud;
 if(!s?.active||s.input_allowed!==true||s.paused!==false||!integer(s.session)||s.session<=0||!integer(s.sequence)||s.sequence<0||!integer(s.tick)||s.tick<0||h?.lifecycle_state!=='battle'||h.rally!==true||h.pending||!integer(h.facility)||h.facility<0||!Array.isArray(h.selected)||h.selected.length||!mapCapability(s).ready||mapCapability(s).count!==4||s.terrain.hex||!point(s.view?.logical_rect,4)||!point(s.view?.position,3)||!Array.isArray(s.view.basis)||s.view.basis.length!==3||!s.view.basis.every(r=>point(r,3))||!Number.isFinite(s.view.orthographic_size)||!Array.isArray(s.sites)||!Array.isArray(h.commands)||!Array.isArray(h.world_input_exclusions))return null;
 const sites=s.sites.filter(x=>x.id===h.facility);
 const a=sites[0];return sites.length===1&&a.owner===s.seat&&a.done===true&&a.selected===true&&ownKinds.has(a.kind)&&point(a.cell)&&mapCellCurrent(s.terrain,a.cell)?a:null;
}
function noControl(s,at){return inside(at,s.view.logical_rect)&&![...s.hud.commands.map(c=>c.rect),...s.hud.world_input_exclusions].some(r=>inside(at,r));}
export function rallyContext(shown,live,result){
 try{
 const a=selectedSite(shown),b=selectedSite(live);
 if(!a||!b||a.id!==b.id||a.kind!==b.kind||!equal(a.cell,b.cell)||shown.session!==live.session||shown.seat!==live.seat||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>8||camera(shown)!==camera(live)||result?.session!==shown.session||result.sequence!==shown.sequence||result.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||result.actual_backend!=='webgl2'||result.missing?.length!==0)return null;
 return {facility:a.id,kind:a.kind,cell:[...a.cell],session:live.session,seat:live.seat,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,camera:camera(live)};
 }catch{return null;}
}
export function rallyTap(shown,live,result,at,lock=null){
 const c=rallyContext(shown,live,result);
 if(!c||!noControl(shown,at)||!noControl(live,at)||lock&&(!equal([lock.facility,lock.kind,lock.cell,lock.session,lock.seat,lock.camera],[c.facility,c.kind,c.cell,c.session,c.seat,c.camera])||lock.sequence>c.sequence||lock.tick>c.tick))return null;
 const w=ground(live.view,at),cell=point(w,3)?uniqueCell(live.terrain,w[0],w[2]):null;
 // Current terrain proof affects only the neutral reticle. Native alone
 // decides free/path/route visibility; raw normal tap is never corrected.
 const visible=!!cell&&mapCellCurrent(live.terrain,cell)&&mapCellCurrent(shown.terrain,cell);
 return {...c,at:[...at],preview_current_terrain:visible,preview_cell:visible?[...cell]:null,coordinate_corrected:false,native_world_tap_only:true};
}
export function classifyRallyReceipt(p,q){
 try{
 if(!q||!integer(q.request_id)||q.request_id<=0||p?.request_id!==q.request_id||p.session!==q.session||typeof p.accepted!=='boolean'||p.snapshot?.session!==q.session||!integer(p.snapshot.sequence)||p.snapshot.sequence<=q.sequence||!integer(p.snapshot.tick)||p.snapshot.tick<q.tick)return null;
 const s=p.snapshot,h=s.hud;
 const a=Array.isArray(s.sites)?s.sites.filter(x=>x.id===q.facility):[];
 const same=s.active===true&&s.seat===q.seat&&h?.lifecycle_state==='battle'&&h.facility===q.facility&&Array.isArray(h.selected)&&h.selected.length===0&&!h.pending&&a.length===1&&a[0].owner===q.seat&&a[0].kind===q.kind&&a[0].done===true&&a[0].selected===true&&equal(a[0].cell,q.cell);
 const confirmed=p.accepted&&p.reason==='routed_native_input'&&same&&h.rally===false&&h.status===nativeStatus;
 const rejected=p.accepted&&p.reason==='routed_native_input'&&same&&h.rally===true&&h.status===nativeDenied;
 return {type:'r44-native-rally-target-receipt',request_id:q.request_id,session:q.session,facility:q.facility,at:[...q.at],native_sequence:s.sequence,native_tick:s.tick,accepted:p.accepted,rally_confirmed:!!confirmed,native_target_rejected:!!rejected,native_status:typeof h?.status==='string'?h.status:null,target_coordinate_not_exported:true,native_world_tap_only:true};
 }catch{return null;}
}
const CSS=`
.vc-r44-rally-flag{position:absolute;z-index:5;pointer-events:none;width:40px;height:40px;transform:translate(-50%,-50%);border:1.5px dashed #f4cd78;border-radius:50%;box-shadow:0 0 0 3px #34291777;color:#ffe6a9;display:grid;place-items:center;text-shadow:0 2px 3px #19180e;background:#302a1d40}.vc-r44-rally-flag svg{width:24px;height:24px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.vc-r44-rally-flag[data-tone=confirmed]{border-style:solid;border-color:#d3e2a2;color:#e3eeb3}.vc-r44-rally-flag[data-tone=rejected]{border-color:#e7a582;color:#e7a582}.vc-r44-rally-banner{position:static;pointer-events:none;max-width:100%;padding:3px 8px;background:linear-gradient(150deg,#394136f5,#192622f5);color:#f2dfa7;border:1px solid #bba371;border-left-width:3px;box-shadow:0 1px 4px #0e1513a0;font:700 11px/1.25 system-ui,sans-serif;text-align:center;text-wrap:balance}.vc-r44-rally-banner[data-tone=confirmed]{border-color:#9ebd7f;color:#e5efba}.vc-r44-rally-banner[data-tone=rejected]{background:#432e24eb;border-color:#c98e75;color:#ffdeb8}.vc-r44-rally-flag[hidden],.vc-r44-rally-banner[hidden]{display:none!important}
`;
export function mountRallyTarget({host,canvas,statusRail,svg,onReceipt=()=>{}}){
 const mark=document.createElement('div'),banner=document.createElement('div'),style=document.createElement('style');
 mark.className='vc-r44-rally-flag';mark.setAttribute('aria-hidden','true');mark.append(svg('rally'));banner.className='vc-r44-rally-banner';banner.setAttribute('role','status');banner.setAttribute('aria-live','polite');banner.dataset.r44Rally='true';style.textContent=CSS;host.append(style,mark);statusRail.append(banner);mark.hidden=banner.hidden=true;
 let pending=null,transient=null,ctx=null,press=null;
 const put=(tone,text)=>{banner.hidden=false;banner.dataset.tone=tone;banner.dataset.r44State=tone;if(banner.textContent!==text)banner.textContent=text;};
 const move=(xy,tone)=>{if(!point(xy)){mark.hidden=true;return;}const r=host.getBoundingClientRect(),v=canvas.getBoundingClientRect();if(xy[0]<v.left||xy[0]>=v.right||xy[1]<v.top||xy[1]>=v.bottom){mark.hidden=true;return;}mark.style.left=(xy[0]-r.left)+'px';mark.style.top=(xy[1]-r.top)+'px';mark.dataset.tone=tone;mark.hidden=false;};
 function ordinary(){if(!ctx){banner.hidden=true;delete banner.dataset.r44State;delete banner.dataset.r44Facility;return;}banner.dataset.r44Facility=String(ctx.facility);put('armed',(ctx.kind==='barracks'?'兵營':'馬廄')+' · 點可見空地設集合點');}
 function expire(){if(transient&&performance.now()>transient.until){transient=null;mark.hidden=true;ordinary();}}
 return {
  sync(s,n,r,ready){
   if(!ready||!s?.active||s.hud?.lifecycle_state!=='battle'||host.hidden){this.hide();return;}
   ctx=rallyContext(s,n,r);
   if(pending&&s.session!==pending.session){pending=null;transient=null;mark.hidden=true;}
   if(transient&&s.session!==transient.session){transient=null;mark.hidden=true;}
   if(transient?.camera&&camera(s)!==transient.camera)mark.hidden=true;
   if(pending&&(camera(s)!==pending.camera||!pending.preview_cell||!mapCellCurrent(s.terrain,pending.preview_cell)))mark.hidden=true;
   if(pending&&performance.now()-pending.stamp>3000){pending=null;mark.hidden=true;transient={session:s.session,until:performance.now()+2000};put('unknown','未收到集合點確認 · 查看目前戰局');}
   expire();
   if(press){const q=rallyTap(s,n,r,press.at,press);if(!q){press=null;mark.hidden=true;}else if(!q.preview_current_terrain)mark.hidden=true;}
   if(!pending&&!transient&&!press)ordinary();
  },
  touch(q,xy){if(pending||!q)return;transient=null;press=q;banner.dataset.r44Facility=String(q.facility);put('aim',q.preview_current_terrain?'集合點 · 釋手送原生確認':'集合點 · 此處未確認可見');move(q.preview_current_terrain?xy:null,'aim');},
  cancelTouch(){if(press){press=null;mark.hidden=true;if(!pending&&!transient)ordinary();}},
  waiting(){return !!pending;},
  sent(id,q,xy){if(!integer(id)||id<=0||pending||!q)return false;press=null;transient=null;pending={...q,request_id:id,stamp:performance.now(),xy:[...xy]};banner.dataset.r44Facility=String(q.facility);put('waiting','等候原生確認集合點');move(q.preview_current_terrain?xy:null,'waiting');return true;},
  reply(p){const q=pending,out=classifyRallyReceipt(p,q);if(!out)return false;pending=null;press=null;transient={session:q.session,camera:q.camera,until:performance.now()+2400};onReceipt(out);if(out.rally_confirmed){put('confirmed','原生已確認集合點 · 新兵將自動行去');mark.hidden=true;}else if(out.native_target_rejected||!out.accepted){put('rejected',out.native_target_rejected?'原生未批准該空地':'集合點指令未送達');mark.hidden=true;}else{put('unknown','已送達原生 · 未確認集合點');mark.hidden=true;}return true;},
  hide(){pending=null;transient=null;ctx=null;press=null;banner.hidden=mark.hidden=true;delete banner.dataset.r44State;delete banner.dataset.r44Facility;},dispose(){this.hide();style.remove();mark.remove();banner.remove();}
 };
}
