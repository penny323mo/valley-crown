/** Private R41 6P host. Native authority stays authoritative. Separate opt-in
 * narrow native touch forwarding, attempt-owned canvas; no native draw lease
 * or full gameplay/public admission. */
import {createSixAuthority,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';
import {createSixInteraction,parseNativeInputSurface} from './compatibility-six-interaction-r45-housing-pilot.mjs';
import {admitSixHousing,createSixHousing} from './compatibility-six-placement-r45-housing-pilot.mjs';
import {GROUND_PREVIEW_PROFILE} from './compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs';
import {createGestureFeedback} from './compatibility-six-gesture-feedback-r44.mjs';
const PROTOCOL='vc-crossroads-render/1';
const MAX_EVENTS=24;
const DEFAULT_LOAD=()=>import('./compatibility-six-scene-r44.mjs');
const strError=e=>String(e);
function copy(v){try{return structuredClone(v)}catch{return null}}
function dto(a,t){
 if(!a)return null;
 return {epoch:a.epoch,phase:a.phase,elapsedMs:Math.max(0,(a.endedAt??t)-a.startedAt),timings:{...a.timings},
  events:copy(a.events),timingWitness:{longTaskSupport:a.longTaskSupport,longTasks:copy(a.longTasks),syncTiming:copy(a.syncTiming)},fault:a.fault,closedReason:a.closedReason,renderer:copy(a.renderer),
  startingNative:a.startingNative,latestNative:a.latestNative,attemptedSceneSyncs:a.syncCalls,
  canvasOwned:true,canvasConnected:!!a.canvas?.isConnected,opening:a.opening,shown:a.shown,scenePhase:copy(a.scenePhase),staleOutcome:a.staleOutcome??null,staleFault:a.staleFault??null,cleanupFault:a.cleanupFault??null};
}
export function installSixHost(target=window,{loadScene=DEFAULT_LOAD,authorityFactory=createSixAuthority,now=()=>performance.now(),groundPreviewAdmission=null}={}){
 if(target.ValleyCrownRenderBridge)throw Error('HOLD_R41_SIX host already installed');
 const doc=target.document,raf=cb=>target.requestAnimationFrame(cb),cancelRaf=id=>target.cancelAnimationFrame(id);
 const authority=authorityFactory();let last=null,arena=null,button=null,close=null,status=null,epoch=0,attempt=null,lastAttempt=null,packetFault=null,seen=0,rejected=0,stalePackets=0,attached=false;
 let lastPreviewFault=null,previewPhase='idle',lastPacketAt=null;const attemptHistory=[];
 let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,lastRaw=null;
 const gestureFeedback=createGestureFeedback(doc);
 const interaction=createSixInteraction({now,onCue:gestureFeedback.show,getCallback:()=>nativeCallback,getContext:()=>{
  const a=attempt;return a?.shown&&!a.fault?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,r:readProjection(a),hostCached:a.renderer?{session:a.renderer.session,sequence:a.renderer.sequence,tick:a.renderer.tick,actualFrame:a.renderer.actualFrame}:null,at:lastPacketAt,surface:inputSurface}:null;
 }});
 const housing=admitSixHousing(groundPreviewAdmission)?createSixHousing({doc,now,getCallback:()=>nativeCallback,getContext:()=>{
  const a=attempt;return a?.shown&&!a.fault?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,raw:lastRaw,r:readProjection(a),at:lastPacketAt,surface:inputSurface}:null;
 },legacyHandoff:()=>{if(!interaction.canHousingHandoff())return false;interaction.close('housing advisory handoff');return true;},reserveId:()=>interaction.reserveHousingRequestId()}):null;
 function inputUI(){
  interaction.observe();housing?.update();const i=interaction.uiState();
  if(inputToggle){inputToggle.disabled=!!housing?.busy()||!i.enabled&&!i.available;inputToggle.textContent=i.enabled?'停止觸控試玩':'啟用觸控試玩';inputToggle.setAttribute('aria-pressed',String(i.enabled));}
  if(inputNote)inputNote.textContent=i.enabled?(i.ready?'雙指移動／縮放（放手生效）・單指點選或框選':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';
 }
 const owned=a=>attempt===a;
 function phase(a,stage,detail=null){
  if(!owned(a))return;
  const at=Math.max(0,now()-a.startedAt);
  if(a.phase!==stage){
   a.timings[a.phase]=(a.timings[a.phase]??0)+Math.max(0,at-a.phaseStartedMs);
   a.phaseStartedMs=at;a.phase=stage;
   a.events.push({stage,atMs:at,detail:copy(detail)});
   if(a.events.length>MAX_EVENTS)a.events.shift();
  }
  previewPhase=stage;
 }
 function readRenderer(a){
  if(!a?.scene)return a?.renderer??null;
  try{a.renderer=copy(a.scene.read());return a.renderer}
  catch(e){a.fault='scene.read: '+strError(e);if(owned(a)){lastPreviewFault=a.fault;phase(a,'scene_error');}return a.renderer}
 }
 function readProjection(a){
  if(!a?.scene)return null;
  try{return a.scene.readInputProjection()}
  catch(e){a.fault='scene.readInputProjection: '+strError(e);if(owned(a)){lastPreviewFault=a.fault;phase(a,'scene_error');}return null;}
 }
 function watchLongTasks(a){
  a.longTaskSupport=false;
  try{
   const PO=target.PerformanceObserver;
   if(typeof PO!=='function'||!PO.supportedEntryTypes?.includes('longtask'))return;
   a.recordLongTasks=rows=>{
    for(const e of rows)if(Number.isFinite(e.startTime)&&Number.isFinite(e.duration)){
     a.longTasks.push({startTime:e.startTime,duration:e.duration,name:String(e.name).slice(0,40)});
     if(a.longTasks.length>48)a.longTasks.shift();
    }
   };
   a.longTaskObserver=new PO(list=>{if(owned(a))a.recordLongTasks(list.getEntries());});
   a.longTaskObserver.observe({type:'longtask'});a.longTaskSupport=true;
  }catch(_){a.longTaskObserver?.disconnect();a.longTaskObserver=null;}
 }
 function archive(a){
  const item=dto(a,now()),i=attemptHistory.findIndex(x=>x.epoch===a.epoch);
  if(i>=0)attemptHistory[i]=item;else attemptHistory.push(item);
  if(attemptHistory.length>4)attemptHistory.shift();
  if(!lastAttempt||a.epoch>=lastAttempt.epoch)lastAttempt=item;
 }
 function disposeOwn(a,next=a?.scene){
  if(!a)return;
  if(next){try{next.dispose()}catch(e){a.cleanupFault=strError(e)}}
  if(a.frame!=null){cancelRaf(a.frame);a.frame=null;}
  try{a.recordLongTasks?.(a.longTaskObserver?.takeRecords?.()??[])}catch(_){}a.longTaskObserver?.disconnect();a.longTaskObserver=null;a.canvas?.remove();a.scene=null;
 }
 function finish(a,reason,fault=null){
  if(!owned(a))return;
  if(fault)a.fault=fault;
  readRenderer(a);
  if(a.fault)lastPreviewFault=a.fault;
  phase(a,a.fault?'failed':'closed',{reason});
  a.endedAt=now();a.closedReason=reason;a.opening=false;a.shown=false;
  // Snapshot before disposal keeps the last real phase/renderer receipt.
  housing?.unbind();interaction.unbind();attempt=null;disposeOwn(a);archive(a);inputUI();
  if(arena)arena.hidden=true;
  if(button){button.hidden=!last?.active;button.textContent=a.fault?'3D 預覽未確認':'3D 戰場預覽';button.title=a.fault?'3D preview held: '+a.fault:'';}
  if(status)status.textContent='';
 }
 function hide(reason='closed'){if(attempt)finish(attempt,reason);else {if(arena)arena.hidden=true;if(button)button.hidden=!last?.active;}}
 function updateRenderer(a,{diagnostics=false}={}){
  if(!owned(a)||!a.scene)return;
  // The full rendered asset/fit receipt is read only on explicit debug read
  // and archival, not every RAF or native packet.
  const r=readProjection(a);
  if(diagnostics)readRenderer(a);
  if(r?.error){a.fault=String(r.error);lastPreviewFault=a.fault;phase(a,'scene_error',{error:a.fault});}
  else if(r?.actualFrame&&!a.fault)phase(a,'rendered',{session:r.session,sequence:r.sequence,tick:r.tick});
  inputUI();
  if(status){
   status.textContent=r?.actualFrame?'同步六人原生戰場・Tick '+r.tick+'・已渲染 '+(r.rendered?.length??0)+'・未有來源 '+(r.missingCount??0):'載入已核實美術…';
   if(a.fault)status.textContent='3D 預覽未確認：'+a.fault;
  }
 }
 function place(a){
  if(!owned(a)||!arena)return false;
  const native=doc.getElementById('canvas'),r=native?.getBoundingClientRect();
  if(!r||r.width<=0||r.height<=0){finish(a,'native-viewport-missing','native viewport unavailable');return false;}
  Object.assign(arena.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});return true;
 }
 function refresh(a){
  a.frame=null;
  if(!owned(a)||!a.shown||!place(a))return;
  updateRenderer(a);
  // Only owned RAF, never the synchronous native host.receive call.
  housing?.update({allowQuery:true});
  if(owned(a)&&a.shown)a.frame=raf(()=>refresh(a));
 }
 function sync(a,s){
  if(!owned(a)||!a.scene||!s?.active)return;
  a.latestNative={session:s.session,sequence:s.sequence,tick:s.tick};a.syncCalls++;
  try{
   const began=now();a.scene.sync(s);const queued=now();updateRenderer(a);const done=now();
   a.syncTiming.push({session:s.session,sequence:s.sequence,tick:s.tick,packetReceivedAt:lastPacketAt,began,queued,done,sceneSyncMs:queued-began,hostUpdateMs:done-queued});
   if(a.syncTiming.length>32)a.syncTiming.shift();
  }
  catch(e){a.fault='scene.sync: '+strError(e);lastPreviewFault=a.fault;phase(a,'scene_error');}
 }
 function setActive(s){
  last=s;
  if(!s?.active){hide('native-inactive');if(button)button.hidden=true;return;}
  if(attempt){
   attempt.latestNative={session:s.session,sequence:s.sequence,tick:s.tick};
   if(attempt.shown)sync(attempt,s);
   if(button)button.hidden=true;
  }else if(button)button.hidden=false;
 }
 async function open(e){
  if(!e?.isTrusted||!last?.active||attempt||!arena)return;
  const canvas=doc.createElement('canvas');canvas.id='vc-r39-six-render';
  Object.assign(canvas.style,{position:'absolute',inset:'0',display:'block',width:'100%',height:'100%',visibility:'hidden'});
  arena.insertBefore(canvas,gestureFeedback.element);
  const a={epoch:++epoch,canvas,scene:null,frame:null,startedAt:now(),phaseStartedMs:0,phase:'starting',events:[{stage:'starting',atMs:0}],timings:{},fault:null,renderer:null,
   startingNative:{session:last.session,sequence:last.sequence,tick:last.tick},latestNative:{session:last.session,sequence:last.sequence,tick:last.tick},syncCalls:0,opening:true,shown:false,longTasks:[],syncTiming:[],longTaskSupport:false,longTaskObserver:null};
  attempt=a;watchLongTasks(a);lastPreviewFault=null;previewPhase='starting';button.hidden=true;button.title='';arena.hidden=false;status.textContent='載入已核實美術…';
  if(!place(a))return;
  try{
   phase(a,'importing');
   const mod=await loadScene();
   if(!owned(a)||!last?.active)return;
   phase(a,'initializing');
   const onPhase=p=>{if(!owned(a)||!p||typeof p.stage!=='string')return;a.scenePhase=copy(p);if(!a.fault)phase(a,'scene:'+p.stage,p);if(p.stage==='presented'||p.stage==='draw-fault')updateRenderer(a);};
   const next=await mod.createSixScene({canvas:a.canvas,assetBase:new URL('../assets/',import.meta.url),pixelRatio:target.devicePixelRatio||1,onPhase});
   // A closing or resolving after B starts may dispose only the detached A.
   if(!owned(a)||!last?.active){a.staleOutcome='late-success-disposed';disposeOwn(a,next);archive(a);return;}
   a.scene=next;a.opening=false;a.shown=true;interaction.bind(a.canvas);housing?.bind(a.canvas);phase(a,'waiting_frame');
   if(!place(a))return;
   sync(a,last);
   if(owned(a)&&a.frame==null)a.frame=raf(()=>refresh(a));
  }catch(e){
   // Ineligible/stale rejection MUST NOT call finish/hide on a newer attempt.
   if(owned(a))finish(a,'initialization-failed',strError(e));
   else {a.staleOutcome='late-failure';a.staleFault=strError(e);disposeOwn(a);archive(a);}
  }
 }
 function ui(){
  if(button)return;
  button=doc.createElement('button');button.type='button';button.id='vc-r39-six-preview';button.textContent='3D 戰場預覽';button.hidden=!last?.active;
  Object.assign(button.style,{position:'fixed',zIndex:'10001',bottom:'max(10px, env(safe-area-inset-bottom))',left:'50%',transform:'translateX(-50%)',minHeight:'44px',padding:'8px 16px',background:'#23332c',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'5px',font:'bold 14px system-ui',touchAction:'manipulation'});
  button.addEventListener('click',open);doc.body.append(button);
  arena=doc.createElement('section');arena.id='vc-r39-six-readonly';arena.hidden=true;Object.assign(arena.style,{position:'fixed',zIndex:'10002',inset:'0',background:'#17201b',overflow:'hidden',touchAction:'none'});
  arena.append(gestureFeedback.element);
  status=doc.createElement('div');status.setAttribute('role','status');Object.assign(status.style,{position:'absolute',top:'8px',left:'8px',padding:'7px',color:'#efdeb2',background:'#17231fdd',font:'13px system-ui',border:'1px solid #b59a62'});arena.append(status);
  close=doc.createElement('button');close.type='button';close.id='vc-r39-six-preview-close';close.textContent='返回原生戰局';Object.assign(close.style,{position:'absolute',right:'10px',bottom:'10px',minHeight:'44px',padding:'8px 12px',background:'#25352c',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui'});close.addEventListener('click',e=>{if(e.isTrusted)hide('trusted-close');});arena.append(close);
  inputToggle=doc.createElement('button');inputToggle.type='button';inputToggle.id='vc-r41-six-input-mode';inputToggle.textContent='啟用觸控試玩';inputToggle.disabled=true;
  Object.assign(inputToggle.style,{position:'absolute',right:'10px',top:'8px',minHeight:'44px',padding:'8px 12px',background:'#25352c',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui',touchAction:'manipulation'});
  inputToggle.addEventListener('click',e=>{if(!housing?.busy())interaction.toggle(e);inputUI()});arena.append(inputToggle);
  inputNote=doc.createElement('div');Object.assign(inputNote.style,{position:'absolute',bottom:'12px',left:'10px',padding:'5px',background:'#18231fce',color:'#efdeb2',font:'11px system-ui',pointerEvents:'none'});arena.append(inputNote);housing?.mount(arena);inputUI();doc.body.append(arena);
 }
 const host={enabled:true,protocol:PROTOCOL,six_authority_profile:SIX_PROFILE,...(housing?{ground_preview_profile:GROUND_PREVIEW_PROFILE}:{}),attach(cb){if(typeof cb!=='function')throw Error('HOLD_R41_SIX native callback');nativeCallback=cb;attached=true;},detach(){attached=false;nativeCallback=null;inputSurface=null;lastRaw=null;authority.clear();last=null;hide('native-detach');housing?.unbind();interaction.close('native-detach');},
  receive(encoded){
   let s,p;
   try{
    p=JSON.parse(encoded);if(p?.schema!==PROTOCOL)throw Error('wrong native packet schema');const raw=p.snapshot;
    if(last?.active&&raw?.active&&(raw.session<last.session||raw.session===last.session&&raw.sequence<=last.sequence)){stalePackets++;return;}
    s=authority.validate(raw);seen++;packetFault=null;lastPacketAt=now();
    inputSurface=s.active?parseNativeInputSurface(raw):null;
    if(housing)lastRaw=s.active?raw:null;
    if(Number.isSafeInteger(p.request_id)){interaction.acknowledge(p,s);housing?.acknowledge(p,s);}
   }catch(e){rejected++;packetFault=strError(e);authority.clear();last=null;lastRaw=null;inputSurface=null;hide('packet-rejected');if(button)button.hidden=true;return;}
   // Packet success never clears a preview attempt failure.
   setActive(s);
  }
 };
 target.ValleyCrownRenderBridge=host;
 target.ValleyCrownSixPresentation=Object.freeze({read:()=>{
  let a=attempt;if(a?.scene)updateRenderer(a,{diagnostics:true});
  a=attempt;
  const active=dto(a,now());if(active){active.scenePhase=copy(a.scenePhase);active.currentPhaseMs=Math.max(0,now()-a.startedAt-a.phaseStartedMs);}
  return {profile:SIX_PROFILE,nativeAttached:attached,acceptedPackets:seen,rejectedPackets:rejected,stalePackets,hostFault:packetFault,packetFault,lastPacketAt,active:last?.active===true,session:last?.session??null,sequence:last?.sequence??null,tick:last?.tick??null,authority:last?.proof??null,
   nativeRows:last?.rows?Object.fromEntries(Object.entries(last.rows).map(([k,v])=>[k,v.length])):null,exactMasks:last?.masks?.size??0,previewOpen:!!a?.shown,previewOpening:!!a?.opening,previewPhase,previewFault:lastPreviewFault,previewAttempt:active,lastPreviewAttempt:copy(lastAttempt),previewAttemptHistory:copy(attemptHistory),renderer:active?.renderer??null,interaction:interaction.read(),...(housing?{housing:housing.read()}:{}),readOnly:!interaction.read().enabled,playable:false,nativeDrawLease:false,public:false};
 }});
 if(doc.body)ui();else doc.addEventListener('DOMContentLoaded',ui,{once:true});return host;
}
