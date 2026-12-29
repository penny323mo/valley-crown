/** R29 exact owned completed military production selection/readback.
 * Trusted single contextual native world tap, not a direct facility selection RPC.
 * If a worker is selected native repair may take precedence; do not mislabel
 * the click as a confirmed selection until native says so. No retries. */
import {project,ground} from './console-contract.mjs';
import {mapCapability,mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
import {productionRows,selectedProductionHandoff} from './compatibility-production-navigator-r18.mjs';
const military=new Set(['barracks','stable']);
const pt=(a,n=2)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const inside=(p,r,m=0)=>pt(r,4)&&p[0]>=r[0]+m&&p[1]>=r[1]+m&&p[0]<r[0]+r[2]-m&&p[1]<r[1]+r[3]-m;
const valid=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&!s.hud.pending&&s.hud.rally!==true&&mapCapability(s).ready&&mapCapability(s).count===4&&!s.terrain.hex&&['sites','actors','keeps','stocks','flags'].every(k=>Array.isArray(s[k]))&&Array.isArray(s.hud.selected)&&Array.isArray(s.hud.commands)&&Array.isArray(s.hud.world_input_exclusions);
const fingerprint=s=>JSON.stringify([s.session,s.seat,s.view,s.hud.selected,s.hud.facility,s.hud.rally,s.hud.pending]);
const visible=(s,a)=>pt(a?.cell)&&pt(a?.world,3)&&mapCellCurrent(s.terrain,a.cell);
function safePoint(s,a,c,p){
 if(!inside(p,s.view.logical_rect,5)||[...s.hud.world_input_exclusions,...s.hud.commands.map(x=>x.rect)].some(r=>inside(p,r)))return false;
 if(s.actors.some(x=>visible(s,x)&&d(project(s.view,[x.world[0],x.world[1]+.52,x.world[2]]),p)<=22))return false;
 if(s.keeps.some(x=>x.alive&&visible(s,x)&&d(x.cell,c)<=7))return false;
 // Native site footprints are authoritative; reject neighboring roofs and
 // any resource/flag contact which could take contextual precedence.
 if(s.sites.some(x=>x.id!==a.id&&visible(s,x)&&[x.cell,...(x.footprint??[])].some(q=>pt(q)&&d(q,c)<=2)))return false;
 if([...s.stocks,...s.flags].some(x=>visible(s,x)&&d(x.cell,c)<=3))return false;
 const hit=ground(s.view,p),cellM=s.terrain.cell_m;
 return pt(hit,3)&&Number.isFinite(cellM)&&cellM>0&&Math.abs(hit[0]-a.world[0]-(c[0]-a.cell[0])*cellM)<.01&&Math.abs(hit[2]-a.world[2]-(c[1]-a.cell[1])*cellM)<.01;
}
export function facilityTarget(shown,live,ev,rect,clear,lock=null){
 try{
 if(!valid(shown)||!valid(live)||fingerprint(shown)!==fingerprint(live)||shown.sequence>live.sequence||shown.tick>live.tick||live.tick-shown.tick>8||[rect.left,rect.top,rect.width,rect.height].some(x=>!Number.isFinite(x))||rect.width<=0||rect.height<=0)return null;
 // No selected actors: a shortcut cannot inadvertently order a worker to repair.
 // Existing ordinary contextual canvas taps continue to work with any selection.
 if(shown.hud.selected.length!==0||live.hud.selected.length!==0||shown.hud.facility!==-1||live.hud.facility!==-1)return null;
 if(lock&&(lock.context!==fingerprint(live)||lock.sequence>live.sequence||lock.tick>live.tick))return null;
 const rows=productionRows(shown,ev).filter(x=>x.done&&x.rendered&&military.has(x.kind)&&!x.selected&&(!lock||x.id===lock.id)).sort((a,b)=>b.id-a.id);
 for(const row of rows){
  const a=shown.sites.find(x=>x.id===row.id),matches=live.sites.filter(x=>x.id===row.id);
  if(matches.length!==1)continue;const b=matches[0];
  if(!b.done||b.owner!==live.seat||b.kind!==a.kind||!eq(b.cell,a.cell)||!eq(b.world,a.world)||!eq(b.footprint,a.footprint)||!b.footprint.every(c=>mapCellCurrent(live.terrain,c)))continue;
  const cells=[...b.footprint].sort((p,q)=>d(p,b.cell)-d(q,b.cell));
  for(const c of cells){
   const at=project(live.view,[b.world[0]+(c[0]-b.cell[0])*live.terrain.cell_m,0,b.world[2]+(c[1]-b.cell[1])*live.terrain.cell_m]);
   if(!safePoint(shown,a,c,at)||!safePoint(live,b,c,at))continue;
   const [x,y,w,h]=live.view.logical_rect,xy=[rect.left+(at[0]-x)*rect.width/w,rect.top+(at[1]-y)*rect.height/h];
   if(!clear(xy))continue;
   return {id:b.id,kind:b.kind,name:row.name,session:live.session,sequence:live.sequence,tick:live.tick,displayed_sequence:shown.sequence,at,xy,context:fingerprint(live)};
  }
 }
 return null;
 }catch{return null;}
}
export function mountQuickFacility({host,mapbox,canvas,deckToggle,deck,getShown,getCurrent,getEvidence,ready,sameView,onPick}){
 const b=document.createElement('button'),info=document.createElement('p'),css=document.createElement('style');
 b.type='button';b.className='vc-r29-facility';b.dataset.vcR29Facility='true';b.hidden=true;
 info.className='vc-r29-production-readback';info.hidden=true;mapbox.append(b,info);
 css.textContent='.vc-battle .vc-r29-facility{pointer-events:auto;width:100%;min-height:44px;background:linear-gradient(145deg,#665b3d,#2a4938);border:1px solid #cfb579;color:#fff0c4;font:750 12px system-ui;touch-action:manipulation}.vc-r29-facility:disabled{opacity:.65}.vc-r29-production-readback{margin:2px 0;font:700 10px/1.15 system-ui;color:#ffdf9b}.vc-r29-facility[hidden],.vc-r29-production-readback[hidden]{display:none!important}.vc-native-deck-toggle[data-r29-production=true]{outline:2px solid #ffe2a0;outline-offset:-2px;box-shadow:0 0 12px #e3a95888}.vc-battle [data-r29-production-deck=actions] .vc-resource-ready{outline:2px solid #d7c078;outline-offset:-2px}';host.append(css);
 let press=null,off=false,last=null,pending=null;
 const text=(e,t)=>{if(e.textContent!==t)e.textContent=t};
 function target(lock=null){return !off&&!host.hidden&&ready()&&sameView()?facilityTarget(getShown(),getCurrent(),getEvidence(),canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,lock):null;}
 const cancel=()=>{press=null;delete b.dataset.press;};
 const hit=e=>{const x=document.elementFromPoint(e.clientX,e.clientY);return b===x||!!x&&b.contains(x)};
 function send(q){b.dataset.r29Result='sent';const rid=onPick(q);if(rid==null){b.dataset.r29Result='not-sent';return}pending={id:q.id,session:q.session,rid};b.disabled=true;text(info,'已送出兵營點擊，等待原生確認');info.hidden=false;}
 function sync(s,r,valid){
  const handoff=valid?selectedProductionHandoff(s,r):null;
  const militaryRow=handoff&&productionRows(s,r).find(x=>x.id===handoff.id&&military.has(x.kind)&&x.selected);
  if(militaryRow){deckToggle.dataset.r29Production='true';deck.dataset.r29ProductionDeck=handoff.kind;info.hidden=false;text(info,handoff.text);b.dataset.r29Result='confirmed-native-selection';b.dataset.actualFacilityId=String(handoff.id);b.hidden=true;b.disabled=true;pending=null;return;}
  delete deckToggle.dataset.r29Production;delete deck.dataset.r29ProductionDeck;
  if(pending){b.disabled=true;return;}
  info.hidden=true;
  // Keep the physical surface stable through an ordinary frame handoff.
  // Release still requires fresh current proof.
  if(press&&performance.now()-press.stamp<=1000&&s?.session===press.q.session)return;
  if(!valid||!s?.active||s.hud?.selected?.length!==0||s.hud?.facility!==-1){hide();return;}
  last=target();b.hidden=!last;b.disabled=!last;
  if(last){b.dataset.actualFacilityId=String(last.id);b.dataset.r29Result='ready';text(b,'選取'+last.name+' #'+last.id);b.setAttribute('aria-label',b.textContent+'；不會直接訓練');}
 }
 function down(e){if(!e.isTrusted||!e.isPrimary||e.button!==0||b.hidden||b.disabled||!hit(e))return;const q=last&&target(last);if(!q)return;press={q,id:e.pointerId,xy:[e.clientX,e.clientY],stamp:performance.now()};b.dataset.press='true';}
 function move(e){if(press&&e.isTrusted&&press.id===e.pointerId&&d(press.xy,[e.clientX,e.clientY])>9)cancel();}
 function other(e){if(press&&e.isTrusted&&press.id!==e.pointerId)cancel();}
 function up(e){if(!press||!e.isTrusted||!e.isPrimary||e.pointerId!==press.id)return;const old=press,q=hit(e)&&d(old.xy,[e.clientX,e.clientY])<10&&performance.now()-old.stamp<=1000?target(old.q):null;cancel();if(q)send(q);}
 function cancelled(e){if(e.isTrusted&&press?.id===e.pointerId)cancel();}
 function keyboard(e){if(!e.isTrusted||e.detail!==0||e.pointerType||document.activeElement!==b||e.sourceCapabilities?.firesTouchEvents===true||b.hidden||b.disabled)return;const q=last&&target(last);if(q)send(q);}
 b.addEventListener('pointerdown',down);b.addEventListener('click',keyboard);document.addEventListener('pointerdown',other,true);document.addEventListener('pointermove',move,true);document.addEventListener('pointerup',up,true);document.addEventListener('pointercancel',cancelled,true);
 function hide(){cancel();last=null;pending=null;b.hidden=true;b.disabled=true;info.hidden=true;delete deckToggle.dataset.r29Production;delete deck.dataset.r29ProductionDeck;}
 return {sync,hide,reply(p){if(!pending||p?.request_id!==pending.rid)return;if(p.accepted===false){pending=null;b.dataset.r29Result='native-rejected';text(info,'原生未確認選取');info.hidden=false;}else{pending=null;b.dataset.r29Result='receipt-not-selection';}},dispose(){off=true;hide();document.removeEventListener('pointerdown',other,true);document.removeEventListener('pointermove',move,true);document.removeEventListener('pointerup',up,true);document.removeEventListener('pointercancel',cancelled,true);b.remove();info.remove();css.remove();}};
}
