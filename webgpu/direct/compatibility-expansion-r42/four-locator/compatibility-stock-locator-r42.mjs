// R41: an explicit native CAMERA action for offscreen, visible owned stocks.
// No stock click, automatic gather, assignment or movement command here.
// Art/visibility/worker selection must match the exact displayed and live pair.
import {project} from './console-contract.mjs';
import {mapCapability,mapCellCurrent,nativeCellPan} from './compatibility-native-map-topology-r6.mjs';
const RES=['糧食','木材','鐵礦'], int=Number.isSafeInteger;
const pt=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const near=(a,b)=>pt(a,3)&&pt(b,3)&&a.every((v,i)=>Math.abs(v-b[i])<=1e-4);
const validCell=(c)=>Array.isArray(c)&&c.length===2&&c.every(int);
const active=s=>!!(s?.active===true&&s.input_allowed===true&&s.paused===false&&int(s.session)&&int(s.tick)&&int(s.sequence)&&s.hud?.lifecycle_state==='battle'&&s.hud.facility===-1&&!s.hud.pending&&s.hud.rally!==true&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&Array.isArray(s.actors)&&Array.isArray(s.stocks)&&Array.isArray(s.hud.selected)&&pt(s.view?.logical_rect,4)&&s.view.logical_rect[2]>0&&s.view.logical_rect[3]>0&&pt(s.view.focus,3)&&Number.isFinite(s.view.orthographic_size));
const viewKey=s=>JSON.stringify([s.view.logical_rect,s.view.focus,s.view.position,s.view.basis,s.view.orthographic_size,s.view.keep_aspect]);
function unique(rows){
 const m=new Map();
 for(const row of rows){if(m.has(row.id))m.set(row.id,null);else m.set(row.id,row);}
 return m;
}
function workers(s){
 if(!active(s))return null;
 const ids=s.hud.selected.slice().sort((a,b)=>a-b);
 if(!ids.length||ids.length>96||ids.some(i=>!int(i)||i<=0)||new Set(ids).size!==ids.length)return null;
 const index=unique(s.actors),rows=ids.map(id=>index.get(id));
 if(rows.some(a=>!a||a.kind!=='worker'||a.seat!==s.seat||a.selected!==true||!Number.isFinite(a.hp)||a.hp<=0||!pt(a.world,3)||!validCell(a.cell)||!mapCellCurrent(s.terrain,a.cell)))return null;
 return {ids,rows};
}
const evidence=(s,e)=>e?.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&e.actual_backend==='webgl2'&&e.session===s.session&&e.sequence===s.sequence&&Array.isArray(e.missing)&&e.missing.length===0&&Array.isArray(e.actors)&&Array.isArray(e.staticRows);
function framePair(shown,live,e){
 const a=workers(shown),b=workers(live);
 if(!a||!b||shown.session!==live.session||shown.seat!==live.seat||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>4||!eq(a.ids,b.ids)||viewKey(shown)!==viewKey(live)||!evidence(shown,e))return null;
 const drawn=unique(e.actors);
 for(let i=0;i<a.rows.length;i++){
  const w=a.rows[i],n=b.rows[i],r=drawn.get(w.id);
  if(!r||r.kind!=='worker'||r.team!==w.team||w.team!==n.team||!near(r.position,w.world))return null;
 }
 return {ids:b.ids,rows:b.rows};
}
function visibleStock(s,d){
 return d&&int(d.id)&&d.id>=0&&d.owner===s.seat&&[0,1,2].includes(d.kind)&&int(d.left)&&d.left>0&&validCell(d.cell)&&pt(d.world,3)&&mapCellCurrent(s.terrain,d.cell);
}
function stockPair(shown,live,d,n,art){
 if(!visibleStock(shown,d)||!visibleStock(live,n)||d.id!==n.id||d.kind!==n.kind||!eq(d.cell,n.cell)||!near(d.world,n.world))return false;
 return art?.id==='stock:'+n.id&&art.kind===(n.kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood');
}
function inside(s,p,margin=0){
 const [x,y,w,h]=s.view.logical_rect;
 return pt(p,2)&&p[0]>=x+margin&&p[0]<x+w-margin&&p[1]>=y+margin&&p[1]<y+h-margin;
}
const sameIntent=(a,b)=>!!a&&!!b&&a.session===b.session&&a.stock_id===b.stock_id&&a.kind===b.kind&&eq(a.selected_ids,b.selected_ids)&&eq(a.cell,b.cell)&&near(a.world,b.world);
// One linear pass plus bounded per-worker distance computation. Offscreen
// discovery is based on native current cells, never interpolation/exploration.
export function stockLocatorTargets(shown,live,e){
 try{
  const g=framePair(shown,live,e);if(!g)return [];
  if(shown.stocks.length>512||live.stocks.length>512)return [];
  const old=unique(shown.stocks),now=unique(live.stocks),drawn=unique(e.staticRows),best=[null,null,null],onscreen=[false,false,false];
  for(const n of now.values()){
   if(!n)continue;
   const d=old.get(n.id);
   if(!stockPair(shown,live,d,n,drawn.get('stock:'+n.id)))continue;
   const p=project(live.view,n.world);
   if(!pt(p,2))continue;
   if(inside(live,p,6)){onscreen[n.kind]=true;continue;}
   const pan=nativeCellPan(live,n.cell);
   if(!pt(pan,2)||Math.hypot(...pan)<1)continue;
   let distance=Infinity;
   for(const a of g.rows)distance=Math.min(distance,Math.hypot(a.world[0]-n.world[0],a.world[2]-n.world[2]));
   const q={kind:n.kind,stock_id:n.id,cell:n.cell.slice(),world:n.world.slice(),remaining:n.left,selected_ids:g.ids.slice(),session:live.session,sequence:live.sequence,tick:live.tick,source_focus:live.view.focus.slice(),source_size:live.view.orthographic_size,pan,distance};
   if(!best[n.kind]||distance<best[n.kind].distance||distance===best[n.kind].distance&&n.id<best[n.kind].stock_id)best[n.kind]=q;
  }
  return best.filter(q=>q&&!onscreen[q.kind]);
 }catch{return [];}
}
export function stockLocatorReceipt(p,q,live){
 try{
  if(!q||p?.request_id!==q.request_id||p.session!==q.session||p.snapshot?.session!==q.session||live?.session!==q.session||live.sequence!==p.snapshot.sequence||live.tick!==p.snapshot.tick||live.sequence<=q.sequence||live.tick<q.tick||typeof p.accepted!=='boolean')return null;
  const g=workers(live);
  const selected=!!g&&eq(g.ids,q.selected_ids)&&eq(p.snapshot.hud?.selected?.slice().sort((a,b)=>a-b),q.selected_ids)&&p.snapshot.hud.facility===-1;
  const focus=live.view?.focus,size=live.view?.orthographic_size,changed=pt(focus,3)&&!near(focus,q.source_focus)&&near(focus,p.snapshot.view?.focus)&&Number.isFinite(size)&&Math.abs(size-q.source_size)<=1e-4&&Math.abs(size-p.snapshot.view?.orthographic_size)<=1e-4;
  const n=unique(live.stocks??[]).get(q.stock_id);
  const visible=visibleStock(live,n)&&n.kind===q.kind&&eq(n.cell,q.cell)&&near(n.world,q.world);
  const onScreen=!!visible&&inside(live,project(live.view,n.world),6);
  return {type:'r41-native-stock-locate-receipt',request_id:q.request_id,session:q.session,sequence:live.sequence,tick:live.tick,stock_id:q.stock_id,resource_kind:q.kind,selection_unchanged:selected,camera_changed:changed,nativeAccepted:p.accepted===true,target_current:!!visible,target_projected_in_view:!!onScreen,confirmed:p.accepted===true&&selected&&changed,assignment_issued:false};
 }catch{return null;}
}
export function stockGuide(shown,live,e,q,receipt){
 try{
  if(!q||!receipt?.confirmed||shown?.session!==q.session||live?.session!==q.session||shown.sequence<receipt.sequence||shown.tick<receipt.tick||live.tick-receipt.tick>100)return null;
  const g=framePair(shown,live,e);if(!g||!eq(g.ids,q.selected_ids))return null;
  const a=unique(shown.stocks).get(q.stock_id),n=unique(live.stocks).get(q.stock_id),art=unique(e.staticRows).get('stock:'+q.stock_id);
  if(!stockPair(shown,live,a,n,art)||n.kind!==q.kind||!eq(n.cell,q.cell)||!near(n.world,q.world))return null;
  const at=project(shown.view,n.world);if(!inside(shown,at,12))return null;
  return {stock_id:n.id,kind:n.kind,remaining:n.left,at,session:shown.session,sequence:shown.sequence,tick:shown.tick};
 }catch{return null;}
}
const CSS=`
.vc-battle .vc-r41-stock-locate{display:grid;width:100%;gap:2px;margin-top:2px;pointer-events:auto;min-width:0}
.vc-r41-stock-locate[hidden],.vc-r41-stock-options[hidden],.vc-r41-stock-guide[hidden],.vc-r41-stock-status:empty{display:none!important}
.vc-r41-stock-locate button{min-height:44px;min-width:44px;touch-action:manipulation;font:750 11px/1.05 system-ui,-apple-system,sans-serif;background:linear-gradient(160deg,#455645,#192d28);color:#f8e9c2;border:1px solid #a99668;border-radius:3px;padding:2px}
.vc-r41-stock-options{display:flex;flex-wrap:wrap;gap:2px}
.vc-r41-stock-options button{flex:1 0 44px}
.vc-r41-stock-status{font:600 10px/1.15 system-ui;color:#d4e2bf;text-align:center}
.vc-r41-stock-guide{position:absolute;inset:0;pointer-events:none;z-index:5;overflow:hidden}
.vc-r41-stock-guide i{display:block;position:absolute;transform:translate(-50%,-100%);font:700 12px/1.15 system-ui,-apple-system,sans-serif;color:#fff2d0;text-align:center;font-style:normal;text-shadow:0 2px 2px #12180f}
.vc-r41-stock-guide i span{display:block;background:#263e2ced;padding:4px 8px;border:1px solid #d8bd78;border-radius:3px;white-space:nowrap}
.vc-r41-stock-guide i b{display:block;color:#e9cc87;font-size:17px;line-height:.84}
`;
function E(tag,c,t){const n=document.createElement(tag);if(c)n.className=c;if(t!==undefined)n.textContent=t;return n;}
const put=(e,v)=>{if(e.textContent!==v)e.textContent=v;};
const attr=(e,k,v)=>{if(e.getAttribute(k)!==v)e.setAttribute(k,v);};
export function mountStockLocator({host,mapbox,canvas,getShown,getLive,getEvidence,ready,onCamera,onReceipt}){
 const style=E('style'),panel=E('section','vc-r41-stock-locate'),launch=E('button','','定位附近資源'),options=E('div','vc-r41-stock-options'),status=E('div','vc-r41-stock-status'),layer=E('div','vc-r41-stock-guide'),anchor=E('i'),label=E('span'),arrow=E('b','','▼');
 style.textContent=CSS;launch.type='button';launch.dataset.r41StockLocator='true';attr(launch,'aria-label','定位畫面外目前可見資源；只移動鏡頭');attr(launch,'aria-expanded','false');attr(status,'aria-live','polite');attr(layer,'aria-hidden','true');
 panel.hidden=true;options.hidden=true;layer.hidden=true;anchor.append(label,arrow);layer.append(anchor);panel.append(launch,options,status);host.append(style,layer);mapbox.append(panel);
 const btn=RES.map((name,kind)=>{const b=E('button','','找'+name);b.type='button';b.dataset.r41StockLocateKind=String(kind);b.hidden=true;options.append(b);return b;});
 let disposed=false,open=false,displayed=[],pending=null,record=null,stamp=0,currentSelection='';
 function hideGuide(){layer.hidden=true;delete layer.dataset.r41StockGuideId;}
 function clear(){open=false;displayed=[];pending=record=null;panel.hidden=options.hidden=true;put(status,'');hideGuide();attr(launch,'aria-expanded','false');}
 function fresh(){return !disposed&&!host.hidden&&ready()?stockLocatorTargets(getShown(),getLive(),getEvidence()):[];}
 function sync(){
  if(disposed)return;
  const n=getLive(),g=workers(n),key=g?JSON.stringify([n.session,g.ids]):'';
  if(key!==currentSelection){clear();currentSelection=key;}
  if(!g){clear();return;}
  if(pending&&performance.now()-stamp>4000){pending=null;put(status,'鏡頭未有原生回覆');}
  if(!ready()){panel.hidden=true;hideGuide();return;}
  displayed=fresh();panel.hidden=!displayed.length&&!pending&&!record;
  launch.hidden=!displayed.length;launch.disabled=!!pending;
  options.hidden=!open||!displayed.length;
  for(let i=0;i<btn.length;i++){
   const q=displayed.find(v=>v.kind===i),b=btn[i];b.hidden=!q;
   if(q){b.disabled=!!pending;attr(b,'aria-label','定位'+RES[i]+' #'+q.stock_id+' · 剩餘 '+q.remaining+'；只移動鏡頭');b.dataset.r41TargetStock=String(q.stock_id);}
   else delete b.dataset.r41TargetStock;
  }
  if(record){
   const q=stockGuide(getShown(),n,getEvidence(),record.order,record.receipt);
   if(q){
    const s=getShown(),[x,y,w,h]=s.view.logical_rect,r=canvas.getBoundingClientRect(),hr=host.getBoundingClientRect();
    const px=r.left+(q.at[0]-x)*r.width/w,py=r.top+(q.at[1]-y)*r.height/h;
    if(document.elementFromPoint(px,py)===canvas){
     anchor.style.left=(px-hr.left)+'px';anchor.style.top=(py-hr.top)+'px';put(label,RES[q.kind]+' '+q.remaining+' · 資源位置');layer.hidden=false;layer.dataset.r41StockGuideId=String(q.stock_id);put(status,'已定位 · 點戰場確認');
     if(!record.guideSeen){record.guideSeen=true;onReceipt({type:'r41-stock-guide-observed',request_id:record.order.request_id,session:q.session,sequence:q.sequence,tick:q.tick,stock_id:q.stock_id,resource_kind:q.kind,actual_current_render:true,assignment_issued:false});}
    }else hideGuide();
   }else{
    hideGuide();
    if(n.tick-record.receipt.tick>100){record=null;put(status,'');}
   }
  }else hideGuide();
 }
 launch.addEventListener('click',e=>{if(!e.isTrusted||disposed||panel.hidden||launch.disabled)return;open=!open;attr(launch,'aria-expanded',String(open));options.hidden=!open||!displayed.length;});
 btn.forEach((b,i)=>b.addEventListener('click',e=>{
  if(!e.isTrusted||disposed||panel.hidden||options.hidden||b.hidden||b.disabled||pending)return;
  const old=displayed.find(q=>q.kind===i),q=fresh().find(q=>q.kind===i);
  if(!sameIntent(old,q)){put(status,'來源已更新 · 未移鏡頭');return;}
  const rid=onCamera(q);if(!int(rid)||rid<=0){put(status,'未送出鏡頭指令');return;}
  pending={...q,request_id:rid};record=null;hideGuide();open=false;options.hidden=true;attr(launch,'aria-expanded','false');stamp=performance.now();launch.disabled=true;put(status,'等待原生鏡頭');
 }));
 return {sync,hide:clear,reply(p){
  if(!pending||pending.request_id!==p?.request_id)return;
  const q=pending,r=stockLocatorReceipt(p,q,getLive());if(!r)return;
  pending=null;onReceipt(r);
  if(r.confirmed){record={order:q,receipt:r,guideSeen:false};put(status,r.target_projected_in_view?'已移鏡頭 · 等候畫面':'已移鏡頭 · 仍可定位');}
  else{record=null;put(status,'原生未確認定位');}
 },dispose(){disposed=true;clear();panel.remove();layer.remove();style.remove();}};
}
