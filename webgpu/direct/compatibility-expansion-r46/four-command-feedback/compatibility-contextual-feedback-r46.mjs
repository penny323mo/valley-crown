/** Presentation only: actual native world inputs, selection, payment, paths,
 * resource rules, cooldowns and receipt callbacks remain R45 authority.
 * Acknowledged order is not arrival, cargo, deposit, hit or exact target. */
import {mapCellCurrent} from './compatibility-native-map-topology-r6.mjs';
import {resourceOrderReceipt} from './compatibility-resource-orders-r43.mjs';
import {makeResourceRelief} from './field-command-hud-r31.mjs';
const int=Number.isSafeInteger,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const resources=Object.freeze(['糧食','木材','鐵礦']);
const icons=Object.freeze(['food','wood','iron']);
const roles=Object.freeze({worker:'村民',spear:'長矛兵',bow:'弓兵',horse:'騎兵',armour:'重甲兵',armor:'重甲兵',guardian:'護盾兵',ram:'攻城槌',siege_crew:'攻城兵'});
const reports=Object.freeze({'村民已出發採集糧食。':0,'村民已出發採集木材。':1,'村民已出發採集鐵礦。':2,'村民已出發採集林場木材。':1,'村民正在採集林場木材。':1});
const building=Object.freeze({housing:'民居',barracks:'兵營',stable:'馬廄',range:'射箭場',farm:'農田',woodlot:'林場',market:'市集',watchtower:'瞭望塔',storehouse:'倉庫',siege_workshop:'攻城工場'});
const eligible=s=>s?.active===true&&s.input_allowed===true&&!s.paused&&s.hud?.lifecycle_state==='battle'&&int(s.session)&&s.session>0&&int(s.sequence)&&int(s.tick)&&Array.isArray(s.actors)&&Array.isArray(s.hud.selected);
const selected=s=>{if(!eligible(s))return null;const ids=[...s.hud.selected].sort((a,b)=>a-b);if(ids.length>96||ids.some(x=>!int(x)||x<=0)||new Set(ids).size!==ids.length)return null;
 const rows=ids.map(id=>s.actors.filter(a=>a.id===id&&a.seat===s.seat&&a.selected===true&&Number.isFinite(a.hp)&&a.hp>0&&mapCellCurrent(s.terrain,a.cell)));
 return rows.some(r=>r.length!==1)?null:rows.map(r=>({id:r[0].id,kind:r[0].kind,mode:r[0].mode}));};
const context=(s,v)=>s?.session===v?.session&&s?.sequence===v?.sequence&&s?.tick===v?.tick;
const exactMaterial=(q,s,kind)=>q&&q.kind===kind&&q.session===s.session&&q.sequence===s.sequence&&q.tick===s.tick&&int(q.stock_id)&&q.stock_id>=0&&Array.isArray(q.selected_ids)&&Array.isArray(q.cell)&&q.cell.length===2&&s.stocks?.filter(v=>v.id===q.stock_id&&v.kind===kind&&v.owner===s.seat&&v.left>0&&same(v.cell,q.cell)&&mapCellCurrent(s.terrain,v.cell)).length===1;
export function captureFeedbackIntent(s,{type,actor=null,build=null,keep=null,militaryGround=null,hostileContact=null,directIron=null,resource=null}={}){
 if(!eligible(s)||!['box','tap'].includes(type))return null;
 const rows=selected(s),ids=rows?.map(x=>x.id)??null;
 let wanted={kind:'world',target:'戰場'};
 if(type==='box')wanted={kind:'select',target:'框選'};
 else if(build)wanted={kind:'build',target:building[build.kind]??'建造'};
 else if(keep)wanted={kind:'keep',target:'主城'};
 else if(hostileContact)wanted={kind:'attack',target:roles[hostileContact.target?.kind]??'敵軍',intended:true};
 else if(militaryGround)wanted={kind:'move',target:'空地',intended:true};
 else if(actor!==null){const a=s.actors.filter(x=>x.id===actor&&x.seat===s.seat&&x.hp>0&&mapCellCurrent(s.terrain,x.cell));wanted={kind:'select',target:a.length===1?roles[a[0].kind]??'單位':'單位',actor};}
 else if(directIron?.schema==='vc-r43-direct-native-iron/1'&&directIron.trusted_pointer_edges===true&&directIron.native_world_tap_only===true&&exactMaterial({...directIron,kind:2},s,2)&&same(directIron.selected_ids,ids))wanted={kind:'iron',target:'鐵礦',material:2,stock:directIron.stock_id,stockIntent:{kind:2,stock_id:directIron.stock_id,cell:[...directIron.cell],selected_ids:[...ids],session:s.session,sequence:s.sequence,tick:s.tick},intended:true};
 else if(resource&&[0,1,2].includes(resource.kind)&&exactMaterial(resource,s,resource.kind)&&same(resource.selected_ids,ids))wanted={kind:icons[resource.kind],target:resources[resource.kind],material:resource.kind,stock:resource.stock_id,stockIntent:{kind:resource.kind,stock_id:resource.stock_id,cell:[...resource.cell],selected_ids:[...ids],session:s.session,sequence:s.sequence,tick:s.tick},intended:true};
 return {session:s.session,sequence:s.sequence,tick:s.tick,seat:s.seat,priorStatus:s.hud.status??'',ids,rows,...wanted};
}
function exactReceipt(p,q,live){
 const a=q?.feedbackIntent,s=p?.snapshot;
 if(!a||!eligible(s)||p?.request_id!==q.id||p.session!==q.session||a.session!==q.session||s.session!==a.session||s.seat!==a.seat||s.sequence<=a.sequence||s.tick<a.tick||typeof p.accepted!=='boolean')return null;
 // Current readback equality for new material/ground proof. Inherited
 // receipts keep their existing domain-specific rules and callbacks.
 const match=eligible(live)&&context(s,live)&&s.hud.status===live.hud.status&&live.seat===a.seat;
 return {a,s,live:match?live:null,status:s.hud.status??''};
}
const copy=(kind,title,sub,tone,proof,extra={})=>({kind,title,sub,tone,proof,actualTargetVerified:false,arrivalVerified:false,damageVerified:false,cargoVerified:false,depositVerified:false,...extra});
export function pendingFeedback(a){
 if(!a)return copy('world','戰場指令','等待確認','waiting','pending');
 return copy(a.kind,a.kind==='select'&&a.target==='框選'?'框選單位':a.target,a.kind==='build'?'等待建造回覆':'等待確認','waiting','pending',{intendedTarget:a.intended?true:false,material:a.material??null,session:a.session});
}
export function compactReply(p,q,live,old){
 if(!old)return null;
 const exact=exactReceipt(p,q,live),a=q?.feedbackIntent,raw=old.text??'',kind=a?.kind??'world',target=a?.target??'戰場';
 const extra={raw,requestId:p?.request_id??null,session:p?.session??null,nativeEcho:exact?.status??null,sourceSequence:exact?.s.sequence??null,sourceTick:exact?.s.tick??null};
 if(p?.accepted===false)return copy(kind,target+'未確認','未送達原生','error','native-rejected',extra);
 // Direct iron material ACK and resource shortcut use the existing exact
 // resource receipt classifier; it never proves target, assignment or cargo.
 if(exact?.live&&a.stockIntent){
  const r=resourceOrderReceipt(p,{...a.stockIntent,request_id:q.id},exact.live);
  if(r?.gather_ack_confirmed===true)return copy(icons[a.material],'採集'+resources[a.material],'已下令 · '+r.observed_gather_mode_ids.length+' 人採集','success','exact-native-material-ack',{...extra,material:a.material,intendedStock:a.stock,actualGatherModeIds:r.observed_gather_mode_ids,sourceReceipt:r.type});
  // If a locally intended material conflicts with native reply, never
  // mislabel the action or show optimistic target success.
  return copy(kind,target,'未確認採集','neutral','material-unconfirmed',extra);
 }
 if(old.type==='direct-worker-gather-receipt'&&old.tone==='success'){
  const m=reports[old.native_status],i=int(m)?icons[m]:old.reported_resource==='農田'?'food':'world';
  return copy(i,'採集'+old.reported_resource,'已下令','success','inherited-exact-gather',{...extra,material:int(m)?m:null});
 }
 // Ordinary direct food/wood/iron tap: exact current native reporting and
 // retained worker IDs, fresh material report or a real new gather mode.
 // Does not infer destination from the touched pixel or previous cargo.
 if(exact?.live&&a.kind==='world'&&a.rows?.length&&a.rows.every(x=>x.kind==='worker')&&Object.hasOwn(reports,exact.status)){
  const post=selected(exact.live),m=reports[exact.status],g=post?.filter(x=>x.mode==='gather')??[];
  if(post&&same(post.map(x=>x.id),a.ids)&&g.length&&(a.priorStatus!==exact.status||g.some(x=>a.rows.find(y=>y.id===x.id)?.mode!=='gather'))){
   return copy(icons[m],'採集'+resources[m],'已下令 · '+g.length+' 人採集','success','exact-current-native-material',{...extra,material:m,actualGatherModeIds:g.map(x=>x.id)});
  }
 }
 if(old.actorConfirmed===true&&a?.actor!==undefined&&exact?.s.hud.selected.includes(a.actor))return copy('select','已選'+target,'單位可下令','success','inherited-actor-selection',extra);
 if(old.selectionConfirmed===true&&Array.isArray(old.selected_ids))return copy('select',old.selected_ids.length?'已選 '+old.selected_ids.length+' 個單位':'未選中單位','框選結果',old.selected_ids.length?'success':'neutral','inherited-group-selection',extra);
 if(old.keepConfirmed===true)return copy('keep','已選主城','城鎮指令','success','inherited-keep-selection',extra);
 if(old.movementConfirmed===true)return copy('move','移動指令','已下令'+(old.moving_ids?.length?' · '+old.moving_ids.length+' 人移動':''),'success','inherited-native-movement',extra);
 if(exact?.live&&a.kind==='world'&&a.ids?.length&&exact.status==='已落移動指令。'){
  const post=selected(exact.live),moving=post?.filter(x=>x.mode==='move')??[];
  if(post&&same(post.map(x=>x.id),a.ids)&&moving.length&&(a.priorStatus!==exact.status||moving.some(x=>a.rows.find(y=>y.id===x.id)?.mode!=='move')))return copy('move','移動指令','已下令 · '+moving.length+' 人移動','success','exact-current-native-movement',extra);
 }
 if(old.attackReported===true||old.newAttackObserved===true)return copy('attack','迎敵指令',old.newAttackObserved?'部隊正攻擊':'已回覆 · 未證實新攻擊',old.newAttackObserved?'success':'neutral','inherited-native-hostile-report',extra);
 if(a?.kind==='build'&&old.tone==='success')return copy('build',target,'原生確認工地','success','inherited-construction',extra);
 // Preserve full inherited uncertainty/error/unique native text, no ellipsis
 // on consequential feedback. Raw copy remains accessible even when condensed.
 return copy(kind,old.tone==='error'?'行動未確認':kind==='world'?'戰場回覆':target,raw,old.tone,'inherited-receipt',extra);
}
const SVG='http://www.w3.org/2000/svg';
const paths={select:'M3 9V3h6M15 3h6v6M21 15v6h-6M9 21H3v-6M12 7v10M7 12h10',move:'M3 12h16m-6-6 6 6-6 6M3 8v8',attack:'M4 4l6 6m4 4 6 6M20 4l-6 6m-4 4-6 6M3 6l3-3M18 21l3-3M21 6l-3-3M6 21l-3-3',keep:'M3 21V8h4v4h3V4h4v8h3V8h4v13H3m7 0v-5h4v5',build:'M2 20h20M5 18l7-14 7 14M7 13h10M12 4v14',world:'M12 2l9 10-9 10-9-10zM12 7v10M7 12h10'};
export function feedbackIcon(kind,doc=document){
 const relief=makeResourceRelief(kind,doc);if(relief)return relief;
 const root=doc.createElementNS(SVG,'svg');root.setAttribute('viewBox','0 0 24 24');root.setAttribute('aria-hidden','true');root.setAttribute('focusable','false');
 const p=doc.createElementNS(SVG,'path');for(const [k,v]of Object.entries({d:paths[kind]??paths.world,fill:'none',stroke:'currentColor','stroke-width':'1.6','stroke-linecap':'round','stroke-linejoin':'round'}))p.setAttribute(k,v);root.append(p);return root;
}
