/** Separate private 6P dwelling placement UI; never owns native rules.
 * Source-only until a separately verified/exported native PCK is pinned.
 * Existing 6P preview/menu/gesture route stays unchanged by default. */
import {current} from './compatibility-six-authority-r39.mjs';
import {uniqueCell,cellPolygon} from './actual-topology.mjs';
import {project,ground} from './compatibility-six-interaction-r45-housing-pilot.mjs';
import {decodeGroundPreview,GROUND_PREVIEW_PROFILE} from './compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs';
const P='vc-crossroads-render/1',MAX_AGE=700,ACK_MS=2000,MIN_STABLE=250,MIN_QUERY_INTERVAL=1250,MAX_GESTURE=2500;
const SOURCE_MODULE='15424ff4fff75cda14dbb8dfc5dd0658a17205b2609a18f84e4751c79ada6bed';
const SOURCE_BRIDGE='e3809ffee7fd16e862079ab29cf2b66c1c74ce1fb8f3cc39524895178dbb6213';
const SOURCE_QUALIFICATION='03f17f358322a200647671eddcf9be1551c961db0d1032d70c7647794fc27342';
// No native pack has been exported from this exact source. Keep null until
// a separate actual pack build + verification qualifies and pins its SHA.
const QUALIFIED_NATIVE_PACK_SHA256=null;
const OLD_NATIVE_PACK='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1';
const finite=Number.isFinite,integer=Number.isSafeInteger;
const vec=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(finite);
const eql=(a,b)=>vec(a,2)&&vec(b,2)&&a[0]===b[0]&&a[1]===b[1];
const rect=r=>vec(r,4)&&r[2]>0&&r[3]>0;
const within=(p,r,pad=0)=>p[0]>=r[0]-pad&&p[1]>=r[1]-pad&&p[0]<r[0]+r[2]+pad&&p[1]<r[1]+r[3]+pad;
const cameraKey=v=>v?JSON.stringify([v.logical_rect,v.position,v.basis,v.orthographic_size,v.keep_aspect,v.near,v.far]):null;
const stamp=(a,b)=>a&&b&&a.session===b.session&&a.sequence===b.sequence&&a.tick===b.tick;
const exactHex=x=>Array.isArray(x)&&x.length===2&&x.every(integer);
const copy=x=>x==null?null:structuredClone(x);
export function admitSixHousing(admission){
 return typeof QUALIFIED_NATIVE_PACK_SHA256==='string'&&/^[a-f0-9]{64}$/.test(QUALIFIED_NATIVE_PACK_SHA256)&&QUALIFIED_NATIVE_PACK_SHA256!==OLD_NATIVE_PACK&&
 admission?.private===true&&admission?.public===false&&admission.profile===GROUND_PREVIEW_PROFILE&&admission.sourceModuleSha256===SOURCE_MODULE&&
 admission.sourceBridgeSha256===SOURCE_BRIDGE&&admission.sourceQualificationSha256===SOURCE_QUALIFICATION&&admission.loadedPckSha256===QUALIFIED_NATIVE_PACK_SHA256&&admission.manifestPckSha256===QUALIFIED_NATIVE_PACK_SHA256;
}
export function housingContext(c,t,{armed=false}={}){
 if(!c?.a?.active||!c.raw?.active||!c.r?.actualFrame||c.r.error||!c.canvas?.isConnected||c.canvas.style.visibility!=='visible'||!integer(c.epoch))return null;
 const {a,raw,r,surface}=c;
 if(a.proof?.actualMapCount!==6||!a.terrain?.hex||a.terrain.width!==337||a.terrain.radius!==168||raw.seat!==0||a.session!==c.startingSession)return null;
 if(!stamp(a,r)||!stamp(a,raw)||!stamp(a,surface)||!a.native?.input_allowed||a.native.paused||a.native.winner>=0||surface?.rally||raw.hud?.rally!==false||raw.hud.lifecycle_state!=='battle')return null;
 if(!finite(c.at)||t-c.at<0||t-c.at>MAX_AGE||!r.actualCamera||cameraKey(a.view)!==cameraKey(r.actualCamera))return null;
 if(armed?surface.pending!=='housing':surface.pending!=='')return null;
 if(raw.hud.pending!==surface.pending||!rect(a.view.logical_rect)||!Array.isArray(surface.exclusions))return null;
 const b=c.canvas.getBoundingClientRect(),[,,w,h]=a.view.logical_rect;
 if(!(b.width>0&&b.height>0&&Math.abs(b.width/b.height-w/h)<.02))return null;
 if(a.native.selected?.length!==1||raw.hud.selected?.length!==1||a.native.selected[0]!==raw.hud.selected[0])return null;
 const worker=a.rows.actors.find(x=>x.id===a.native.selected[0]&&x.seat===0&&x.kind==='worker'&&current(a.terrain,x.cell));
 if(!worker)return null;
 return {c,worker:worker.id,camera:cameraKey(a.view),session:a.session,epoch:c.epoch};
}
function logical(c,client){
 const b=c.canvas.getBoundingClientRect(),[x,y,w,h]=c.a.view.logical_rect;
 return [x+(client[0]-b.left)*w/b.width,y+(client[1]-b.top)*h/b.height];
}
function eligiblePoint(c,p){
 if(!vec(p,2)||!within(p,c.a.view.logical_rect)||c.surface.exclusions.some(r=>within(p,r,2)))return null;
 const g=ground(c.a.view,p);if(!g)return null;
 const cell=uniqueCell(c.a.terrain,g[0],g[2]);
 return cell&&current(c.a.terrain,cell)?cell:null;
}
function option(h,action,method,tokenPattern){
 const rows=h.c.raw.hud.commands;
 if(!Array.isArray(rows)||rows.length>256)return null;
 const found=rows.filter(row=>row.action===action&&row.method===method&&typeof row.token==='string'&&tokenPattern.test(row.token)&&rect(row.rect)&&typeof row.label==='string');
 if(found.length!==1)return null;
 const row=found[0],r=h.c.a.view.logical_rect;
 if(!within([row.rect[0],row.rect[1]],r)||row.rect[0]+row.rect[2]>r[0]+r[2]||row.rect[1]+row.rect[3]>r[1]+r[3])return null;
 return row;
}
export function nativeHousingOption(h,armed){
 if(!h)return null;
 const house=option(h,'grand_house','grand_slot',/^button:\d+:grand:[a-f0-9]{64}$/);
 if(house&&(armed?house.label.includes('取消民居'):house.label.includes('民居')&&!house.label.includes('取消')))return {token:house.token,kind:armed?'cancel':'arm',label:armed?'取消民居':'建造民居'};
 if(armed)return null;
 const deck=option(h,'deck_open','presentation_control',/^button:\d+:presentation:[a-f0-9]{64}$/);
 if(deck)return {token:deck.token,kind:'deck',label:'展開建造指令'};
 const category=option(h,'build','set_deck_category',/^button:\d+$/);
 return category?{token:category.token,kind:'category',label:'建築指令'}:null;
}
function validCandidate(h,candidate){
 return !!h&&!!candidate&&h.epoch===candidate.epoch&&h.session===candidate.session&&h.worker===candidate.worker&&h.camera===candidate.camera&&eql(eligiblePoint(h.c,candidate.point),candidate.cell);
}
export function verifyPaidHousing(packet,validated,request){
 const s=packet?.snapshot,p=request;
 if(!p||packet.request_id!==p.id||packet.accepted!==true||packet.reason!=='routed_native_input'||packet.session!==p.session||!stamp(s,validated)||s.session!==p.session||s.sequence<=p.sequence||s.hud?.pending!=='')return null;
 const nodes=validated.rows.sites.filter(x=>x.owner===0&&x.kind==='housing'&&x.done===false&&eql(x.cell,p.cell)&&!p.priorIds.includes(x.id));
 if(nodes.length!==1||!Array.isArray(nodes[0].footprint)||nodes[0].footprint.length!==13||nodes[0].footprint.some(c=>!exactHex(c)||!current(validated.terrain,c))||new Set(nodes[0].footprint.map(c=>c.join(','))).size!==13||!nodes[0].footprint.some(c=>eql(c,p.cell)))return null;
 const bank=validated.native.bank;
 if(!Array.isArray(bank)||bank.length!==3||!Array.isArray(p.bank)||p.bank[0]-bank[0]!==0||p.bank[1]-bank[1]!==45||p.bank[2]-bank[2]!==0)return null;
 return {request_id:p.id,session:p.session,sequence:s.sequence,tick:s.tick,site:nodes[0].id,cell:[...p.cell],footprint:nodes[0].footprint.map(c=>[...c]),before:[...p.bank],after:[...bank],paid:true,completed:false};
}
function svgElement(doc,tag){return doc.createElementNS('http://www.w3.org/2000/svg',tag);}
export function createSixHousing({doc,getContext,getCallback,legacyHandoff,reserveId,now=()=>performance.now()}){
 let canvas=null,handlers=null,gesture=null,candidate=null,pending=null,lastResult=null,lastPaid=null,lastQueryDone=-Infinity,unknownPay=false,sessionKey=null;
 let lastCandidateKey=null,visualKey=null,toolbar=null,modeButton=null,commitButton=null,note=null,svg=null;
 const counts={preview:0,paid:0,nativeActions:0,unknown:0};
 function detachPointer(){const g=gesture;gesture=null;if(g&&canvas)try{if(canvas.hasPointerCapture?.(g.id))canvas.releasePointerCapture(g.id)}catch(_){}}
 function clearVisual(){if(svg&&visualKey!==null){svg.replaceChildren();svg.hidden=true;svg.style.display='none';visualKey=null;}}
 function resetLocal(){detachPointer();candidate=null;lastCandidateKey=null;clearVisual();unknownPay=false;lastResult=null;}
 function close(){resetLocal();pending=null;sessionKey=null;lastQueryDone=-Infinity;}
 function unbind(){if(canvas&&handlers)for(const [k,f] of Object.entries(handlers))canvas.removeEventListener(k,f,true);canvas=null;handlers=null;close();}
 function state(){const c=getContext(),t=now(),h=housingContext(c,t,{armed:true}),base=housingContext(c,t);return {c,t,h,base};}
 function request(h,type,details,extra,beforeSend=()=>{}){
  const cb=getCallback();
  if(pending||!h||typeof cb!=='function'||!legacyHandoff())return false;
  const id=reserveId();if(!integer(id)||id<=0)return false;
  const p={id,session:h.session,epoch:h.epoch,sequence:h.c.a.sequence,tick:h.c.a.tick,sentAt:now(),type,...extra};
  pending=p;beforeSend();
  const req={schema:P,session:h.session,request_id:id,type,...details};
  if(type==='placement_preview_current_v1')counts.preview++;else if(type==='world_tap_px')counts.paid++;else counts.nativeActions++;
  try{cb(JSON.stringify(req));return true}catch(_){pending=null;counts.unknown++;if(type==='world_tap_px')unknownPay=true;if(type==='placement_preview_current_v1')lastQueryDone=now();lastResult='原生回覆未確認；不會重試';return false;}
 }
 function nativeOptionClick(e){
  if(!e?.isTrusted||pending||gesture)return;
  const {h,base}=state(),ctx=h??base,op=nativeHousingOption(ctx,!!h);if(!op)return;
  resetLocal();request(ctx,'command',{token:op.token},{kind:op.kind,worker:ctx.worker});
 }
 function commit(e){
  if(!e?.isTrusted||pending||gesture||unknownPay||!candidate)return;
  const {h}=state();if(!validCandidate(h,candidate)||candidate.paidAttempted)return;
  // One distinct user confirmation; no automatic paid retry, no client
  // deciding cost/legality. The exact original native point owns the order.
  const c=candidate;
  const sent=request(h,'world_tap_px',{at:c.point.slice()},{kind:'paid',worker:h.worker,cell:c.cell.slice(),bank:h.c.a.native.bank.slice(),priorIds:h.c.a.rows.sites.map(s=>s.id)},()=>{c.paidAttempted=true;lastResult=null;clearVisual();});
  if(!sent&&!c.paidAttempted)lastResult='原生操作未就緒｜可再次確認';
 }
 function down(e){
  if(e.currentTarget!==canvas||!e.isTrusted||e.button!==0||!['touch','mouse','pen'].includes(e.pointerType))return;
  const {h}=state();if(!h)return;
  if(pending||unknownPay||gesture){if(gesture)detachPointer();return;}
  const p=logical(h.c,[e.clientX,e.clientY]),cell=eligiblePoint(h.c,p);if(!cell)return;
  if(!legacyHandoff())return;
  e.preventDefault();e.stopImmediatePropagation();gesture={id:e.pointerId,at:now(),point:p,epoch:h.epoch,session:h.session,worker:h.worker,camera:h.camera};
  try{canvas.setPointerCapture(e.pointerId)}catch(_){detachPointer();}
 }
 function move(e){
  if(!gesture||!e.isTrusted||e.pointerId!==gesture.id||e.currentTarget!==canvas)return;
  const {h}=state();if(!h||h.epoch!==gesture.epoch||h.session!==gesture.session||h.worker!==gesture.worker||h.camera!==gesture.camera){detachPointer();return;}
  const p=logical(h.c,[e.clientX,e.clientY]);
  if(Math.hypot(p[0]-gesture.point[0],p[1]-gesture.point[1])>8||now()-gesture.at>MAX_GESTURE||!eligiblePoint(h.c,p)){detachPointer();return;}
  e.preventDefault();e.stopImmediatePropagation();
 }
 function up(e){
  if(!gesture||!e.isTrusted||e.pointerId!==gesture.id||e.currentTarget!==canvas)return;
  const {h}=state(),g=gesture;detachPointer();
  if(!h||h.epoch!==g.epoch||h.session!==g.session||h.worker!==g.worker||h.camera!==g.camera||now()-g.at>MAX_GESTURE)return;
  const p=logical(h.c,[e.clientX,e.clientY]),cell=eligiblePoint(h.c,p);
  if(!cell||Math.hypot(p[0]-g.point[0],p[1]-g.point[1])>8)return;
  e.preventDefault();e.stopImmediatePropagation();
  const key=JSON.stringify([h.epoch,h.session,h.worker,h.camera,cell]);
  if(key===lastCandidateKey)return; // no automatic/same-candidate repeated flood
  lastCandidateKey=key;lastResult=null;unknownPay=false;
  candidate={key,epoch:h.epoch,session:h.session,worker:h.worker,camera:h.camera,point:p,cell,releasedAt:now(),asked:false,paidAttempted:false,reply:null};
  clearVisual();
 }
 function cancel(e){if(gesture?.id===e.pointerId)detachPointer();}
 function bind(c){if(canvas===c)return;unbind();canvas=c;handlers={pointerdown:down,pointermove:move,pointerup:up,pointercancel:cancel,lostpointercapture:cancel};for(const [k,f]of Object.entries(handlers))c.addEventListener(k,f,true);}
 function acknowledge(packet,validated){
  if(!pending||packet?.request_id!==pending.id)return; // zero/mismatched id never settles
  const p=pending;pending=null;
  if(packet.session!==p.session||!validated.active||validated.session!==p.session||validated.sequence<=p.sequence||typeof packet.accepted!=='boolean'){
   counts.unknown++;if(p.kind==='paid')unknownPay=true;if(p.kind==='preview')lastQueryDone=now();lastResult='原生回覆不一致；不會重試';return;
  }
  if(p.kind==='preview'){
   lastQueryDone=now();
   if(candidate?.key===p.key)candidate.reply={packet,request:{session:p.session,request_id:p.id,view_sequence:p.sequence,kind:'housing',worker:p.worker,expectedCell:p.cell,key:p.key}};
   return;
  }
  if(p.kind==='paid'){
   lastPaid=verifyPaidHousing(packet,validated,p);
   if(lastPaid){lastResult='民居已付款：45木・正在建造';candidate=null;unknownPay=false;}
   else{lastResult='建造結果未確認；回原生戰局核對';unknownPay=true;candidate=null;}
   clearVisual();return;
  }
  const nativePending=packet.snapshot?.hud?.pending;
  if(p.kind==='arm'&&packet.accepted&&nativePending==='housing')lastResult='點可見空地選址，未付款';
  else if(p.kind==='cancel'&&packet.accepted&&nativePending==='')lastResult=null;
  else if(p.kind==='deck'||p.kind==='category')lastResult=null;
  else lastResult='原生建築指令未確認';
 }
 function show(h,result,c){
  if(!svg||!validCandidate(h,c)){clearVisual();return;}
  const t=h.c.a.terrain,v=h.c.a.view,cs=result?.footprint?.length?result.footprint:[c.cell];
  if(!cs.every(q=>current(t,q))){clearVisual();return;}
  const tone=result?.tone??'neutral';
  // Update only when actual geometry/tone changes, not an unrelated RAF.
  const geometryKey=JSON.stringify([h.camera,cs,tone]);
  if(visualKey===geometryKey)return;visualKey=geometryKey;
  const colors=tone==='green'?['#8de3a5','#296d3970']:tone==='red'?['#f4a097','#7f303060']:['#ead3a0','#b68e3633'];
  svg.setAttribute('viewBox',v.logical_rect.join(' '));svg.replaceChildren();
  for(const cell of cs){const poly=svgElement(doc,'polygon'),pts=cellPolygon(t,...cell).map(([x,z])=>project(v,[x,0,z]).join(',')).join(' ');poly.setAttribute('points',pts);poly.setAttribute('stroke',colors[0]);poly.setAttribute('fill',colors[1]);poly.setAttribute('stroke-width','1.4');poly.setAttribute('vector-effect','non-scaling-stroke');if(tone==='neutral')poly.setAttribute('stroke-dasharray','4 3');svg.append(poly);}
  svg.hidden=false;svg.style.display='block';
 }
 function update({allowQuery=false}={}){
  const {c,t,h,base}=state();
  const activeKey=c?.a?.active?JSON.stringify([c.epoch,c.a.session]):null;
  if(activeKey!==sessionKey){resetLocal();if(pending){counts.unknown++;pending=null;}sessionKey=activeKey;lastQueryDone=-Infinity;}
  if(pending&&t-pending.sentAt>ACK_MS){
   counts.unknown++;if(pending.kind==='preview')lastQueryDone=t;if(pending.kind==='paid')unknownPay=true;pending=null;lastResult='原生回覆逾時；不會自動重試';
  }
  if(!h&&c?.surface?.pending!=='housing'&&!pending){detachPointer();candidate=null;clearVisual();}
  if(candidate&&h&&!validCandidate(h,candidate)){candidate=null;clearVisual();}
  if(candidate&&!h)clearVisual();
  if(h&&validCandidate(h,candidate)){
   const x=candidate;
   // Query only once per distinct, explicit, stable released pointer.
   if(allowQuery&&!pending&&!x.asked&&!x.paidAttempted&&t-x.releasedAt>=MIN_STABLE&&t-lastQueryDone>=MIN_QUERY_INTERVAL){
    x.asked=true;const sent=request(h,'placement_preview_current_v1',{kind:'housing',at:x.point.slice(),view_sequence:h.c.a.sequence},{kind:'preview',key:x.key,cell:x.cell.slice(),worker:h.worker});
    if(!sent&&!lastResult)lastResult='未能確認地基｜請選其他位置，或由原生確認建造';
    // Native callback may synchronously advance the current projection.
    // Never paint the earlier sample after dispatch; only next actual update.
    return;
   }
   const result=x.reply?decodeGroundPreview(x.reply.packet,x.reply.request,{snapshot:h.c.raw,mapCount:6,nativeHex:true,now:q=>current(h.c.a.terrain,q),latestKey:x.key}):null;
   if(x.paidAttempted||pending?.kind==='paid'||unknownPay){
    clearVisual();
    if(note)note.textContent=lastResult??(pending?.kind==='paid'?'原生建造確認中…':'建造結果未確認｜回原生戰局核對');
   }else{
    show(h,result,x);
    if(note)note.textContent=lastResult??(pending?.kind==='preview'?'正在確認原生地基…':result?.label??'已選地點｜尚未付款');
   }
  }else if(note)note.textContent=lastResult??(h?'點空地選址，再確認建造':'選一位村民，使用原生建築指令');
  const op=nativeHousingOption(h??base,!!h);
  if(toolbar)toolbar.hidden=!(h||base&&op||pending||lastPaid&&lastResult);
  if(modeButton){modeButton.hidden=!op;modeButton.disabled=!!pending||!!gesture;modeButton.textContent=op?.label??'';}
  if(commitButton){commitButton.hidden=!h||!candidate;commitButton.disabled=!!pending||!!gesture||unknownPay||!validCandidate(h,candidate)||!!candidate?.paidAttempted;}
 }
 function mount(parent){
  svg=svgElement(doc,'svg');svg.hidden=true;svg.setAttribute('aria-hidden','true');Object.assign(svg.style,{position:'absolute',inset:'0',width:'100%',height:'100%',pointerEvents:'none',display:'none'});parent.append(svg);
  toolbar=doc.createElement('div');toolbar.hidden=true;Object.assign(toolbar.style,{position:'absolute',left:'50%',bottom:'64px',transform:'translateX(-50%)',maxWidth:'calc(100% - 20px)',padding:'8px',background:'#152420e8',border:'1px solid #b59a62',borderRadius:'7px',color:'#f7e4aa',zIndex:'4',font:'13px system-ui',textAlign:'center'});parent.append(toolbar);
  note=doc.createElement('div');note.setAttribute('role','status');toolbar.append(note);
  for(const [kind,label,fn]of [['mode','建造民居',nativeOptionClick],['commit','確認建造',commit]]){
   const b=doc.createElement('button');b.type='button';b.textContent=label;b.dataset.r45Housing=kind;Object.assign(b.style,{margin:'4px',minHeight:'44px',padding:'7px 13px',background:'#324a3b',border:'1px solid #c6b478',borderRadius:'4px',color:'#fff0c8',font:'bold 14px system-ui'});b.addEventListener('click',fn);toolbar.append(b);if(kind==='mode')modeButton=b;else{commitButton=b;b.hidden=true;}
  }
 }
 function busy(){return !!pending||!!gesture||getContext()?.surface?.pending==='housing';}
 return {bind,unbind,mount,update,acknowledge,busy,read:()=>({nativeAuthority:true,counts:{...counts},pending:pending?{id:pending.id,kind:pending.kind,session:pending.session}:null,candidate:candidate?{cell:candidate.cell.slice(),asked:candidate.asked,paidAttempted:candidate.paidAttempted}:null,lastPaid:copy(lastPaid),unknownPay,lastResult})};
}
