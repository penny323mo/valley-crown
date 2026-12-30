/** Private R41 6P host. Native authority stays authoritative. Separate opt-in
 * narrow native touch forwarding, attempt-owned canvas; no native draw lease
 * or full gameplay/public admission. */
import {createSixAuthority,SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL} from './compatibility-parallel-authority-r84-production.mjs';
import {assertParallelPackAdmission} from './parallel-pack-admission-r92.mjs';
import {createSixInteraction,parseNativeInputSurface,ground,project} from './compatibility-parallel-interaction-r87-semantic-context.mjs';
import {nativePlacementHandoff} from './compatibility-parallel-context-r53.mjs';
import {mountParallelHud} from './compatibility-parallel-mobile-hud-r55.mjs';
import {createGestureFeedback} from './compatibility-six-gesture-feedback-r44.mjs';
import {createSixPresentationLease,LEASE_PROFILE} from './six-presentation-lease-r91.mjs';
const PROTOCOL='vc-crossroads-render/1';
const MAX_EVENTS=24;
const DEFAULT_LOAD=()=>import('./compatibility-parallel-scene-r92-woodland.mjs');
const strError=e=>String(e);
function copy(v){try{return structuredClone(v)}catch{return null}}
function dto(a,t){
 if(!a)return null;
 return {epoch:a.epoch,phase:a.phase,elapsedMs:Math.max(0,(a.endedAt??t)-a.startedAt),timings:{...a.timings},
  events:copy(a.events),timingWitness:{longTaskSupport:a.longTaskSupport,longTasks:copy(a.longTasks),syncTiming:copy(a.syncTiming)},fault:a.fault,closedReason:a.closedReason,renderer:copy(a.renderer),
  startingNative:a.startingNative,latestNative:a.latestNative,attemptedSceneSyncs:a.syncCalls,
  canvasOwned:true,canvasConnected:!!a.canvas?.isConnected,opening:a.opening,shown:a.shown,scenePhase:copy(a.scenePhase),staleOutcome:a.staleOutcome??null,staleFault:a.staleFault??null,cleanupFault:a.cleanupFault??null};
}
export function installParallelHost(target=window,{packAdmission}={}){
 assertParallelPackAdmission(packAdmission);
 const loadScene=DEFAULT_LOAD,authorityFactory=createSixAuthority,now=()=>performance.now();
 if(target.ValleyCrownRenderBridge)throw Error('HOLD_R46_PARALLEL host already installed');
 const doc=target.document,raf=cb=>target.requestAnimationFrame(cb),cancelRaf=id=>target.cancelAnimationFrame(id);
 const authority=authorityFactory();let last=null,arena=null,button=null,close=null,status=null,epoch=0,attempt=null,lastAttempt=null,packetFault=null,seen=0,rejected=0,stalePackets=0,attached=false;
 let lastPreviewFault=null,previewPhase='idle',lastPacketAt=null;const attemptHistory=[];
 let nativeCallback=null,inputSurface=null,inputNote=null,hud=null,hudFault=null,lastNativeHandoff=null;
 const gestureFeedback=createGestureFeedback(doc);
 const lease=createSixPresentationLease({target,getCallback:()=>nativeCallback,getContext:()=>{
  const a=attempt;return a?{epoch:a.epoch,scene:a.scene,canvas:a.canvas,projection:readProjection(a),native:last,closing:!!a.leaseClosing,fault:a.fault}:null;
 },onRestored:why=>{const a=attempt;if(a){a.scene?.setLeaseVisualHold(false);if(a.leaseClosing){const c=a.leaseClosing;a.leaseClosing=null;finish(a,c.reason,c.fault);}else inputUI();}}});
 doc.addEventListener('visibilitychange',()=>{if(doc.hidden){lease.requestRelease('document-hidden');lease.tick();}});

 const interaction=createSixInteraction({now,onCue:gestureFeedback.show,getCallback:()=>nativeCallback,getContext:()=>{
  const a=attempt;return a?.shown&&!a.fault&&!a.leaseClosing?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,r:readProjection(a),hostCached:a.renderer?{session:a.renderer.session,sequence:a.renderer.sequence,tick:a.renderer.tick,actualFrame:a.renderer.actualFrame}:null,at:lastPacketAt,surface:inputSurface}:null;
 }});
 function inputUI(){
  // Scene render and native current packet must agree before showing or
  // letting the Three canvas intercept touch. Hidden overlay is inert.
  const canvas=attempt?.canvas;
  const mayShow=!!(attempt?.shown&&!attempt.fault&&!attempt.leaseClosing&&interaction.canPresent());
  const retained=lease.retainsVisual();attempt?.scene?.setLeaseVisualHold(retained);
  // If native 3D may be disabled, preserve last actual visible canvas until
  // native restore status. Retained stale pixels are not interactive.
  const staleHold=retained&&!mayShow;
  if(attempt?.shield)attempt.shield.hidden=!staleHold;
  if(canvas){canvas.style.visibility=mayShow||retained?'visible':'hidden';canvas.style.pointerEvents=mayShow?'auto':'none';}
  interaction.observe();const i=interaction.uiState();
  const shown=mayShow&&i.available&&i.enabled;
  if(canvas&&!shown){canvas.style.visibility=retained?'visible':'hidden';canvas.style.pointerEvents='none';if(attempt?.shield)attempt.shield.hidden=!retained;}
  if(inputNote){const h=interaction.hudState();inputNote.textContent=h.pending?'等待原生回應':h.reason==='no unambiguous eligible native action'?'目標不清楚・未發送指令':i.ready?'點選／框選・雙指移動':'等待原生畫面同步';inputNote.hidden=!shown;}
  if(hud){try{const h=interaction.hudState();if(shown&&last?.active){hud.element.style.visibility='visible';hud.update(last,inputSurface,h,h.lastReply);}else{hud.element.style.visibility='hidden';if(!attempt&&!hud.element.hidden)hud.clear();}}catch(e){hudFault=String(e);hud.dispose?.();hud.element.remove();hud=null;}}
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
  try{a.recordLongTasks?.(a.longTaskObserver?.takeRecords?.()??[])}catch(_){}a.longTaskObserver?.disconnect();a.longTaskObserver=null;a.canvas?.remove();a.shield?.remove();a.scene=null;
 }
 function finish(a,reason,fault=null){
  if(!owned(a))return;
  if(lease.retainsVisual()){
   a.leaseClosing={reason,fault};lease.requestRelease(reason);inputUI();return;
  }
  // An armed lease leaves native 3D enabled; request release before close.
  lease.requestRelease(reason);target.setTimeout(()=>lease.tick(),0);
  if(fault)a.fault=fault;
  readRenderer(a);
  if(a.fault)lastPreviewFault=a.fault;
  phase(a,a.fault?'failed':'closed',{reason});
  a.endedAt=now();a.closedReason=reason;a.opening=false;a.shown=false;
  // Snapshot before disposal keeps the last real phase/renderer receipt.
  interaction.unbind();attempt=null;disposeOwn(a);archive(a);inputUI();
  if(arena)arena.hidden=true;
  if(button){button.hidden=!last?.active;button.textContent=a.fault?'3D 預覽未確認':'進入 3D 戰局';button.title=a.fault?'3D preview held: '+a.fault:'';}
  if(status)status.textContent='';
 }
 function hide(reason='closed'){if(attempt)finish(attempt,reason);else {if(arena)arena.hidden=true;if(button)button.hidden=!last?.active;}}
 function updateRenderer(a,{diagnostics=false}={}){
  if(!owned(a)||!a.scene)return;
  // The full rendered asset/fit receipt is read only on explicit debug read
  // and archival, not every RAF or native packet.
  const r=readProjection(a);
  if(diagnostics)readRenderer(a);
  if(r?.error){a.fault=String(r.error);lastPreviewFault=a.fault;phase(a,'scene_error',{error:a.fault});interaction.close('scene projection fault');}
  else if(r?.actualFrame&&!a.fault)phase(a,'rendered',{session:r.session,sequence:r.sequence,tick:r.tick});
  inputUI();
  if(status){
   status.textContent=r?.interactiveScope&&a.canvas.style.visibility==='visible'?(r.progressive?.optionalPending?'六人戰場 · 高畫質載入中':'六人戰場 · 已載入來源'):(lease.retainsVisual()?'等待目前畫面 · 正在復原原生戰局':'原生戰局可操作 · 3D 美術準備中');status.title=r?.actualFrame?'Tick '+r.tick+' · 已渲染 '+(r.rendered?.length??0)+' · 未有來源 '+(r.missingCount??0):'';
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
  updateRenderer(a);lease.tick();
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
  catch(e){a.fault='scene.sync: '+strError(e);lastPreviewFault=a.fault;phase(a,'scene_error');interaction.close('scene sync fault');inputUI();}
 }
 function setActive(s){
  if(!s?.active||last?.session!==s.session)lastNativeHandoff=null;
  if(attempt&&s?.active&&s.session!==attempt.startingNative.session)hide('native-session-changed');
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
  const canvas=doc.createElement('canvas');canvas.id='vc-r46-parallel-render';
  Object.assign(canvas.style,{position:'absolute',inset:'0',display:'block',width:'100%',height:'100%',visibility:'hidden',pointerEvents:'none',touchAction:'none'});
  arena.insertBefore(canvas,gestureFeedback.element);
  const shield=doc.createElement('div');shield.hidden=true;shield.setAttribute('aria-label','等待原生畫面復原');Object.assign(shield.style,{position:'absolute',inset:'0',zIndex:'3',pointerEvents:'auto',touchAction:'none',background:'transparent'});
  for(const event of ['pointerdown','pointerup','pointermove','click','touchstart','touchmove','touchend'])shield.addEventListener(event,e=>{e.preventDefault();e.stopPropagation();},{passive:false});
  arena.append(shield);
  const a={epoch:++epoch,canvas,shield,scene:null,frame:null,startedAt:now(),phaseStartedMs:0,phase:'starting',events:[{stage:'starting',atMs:0}],timings:{},fault:null,renderer:null,
   startingNative:{session:last.session,sequence:last.sequence,tick:last.tick},latestNative:{session:last.session,sequence:last.sequence,tick:last.tick},syncCalls:0,opening:true,shown:false,longTasks:[],syncTiming:[],longTaskSupport:false,longTaskObserver:null};
  attempt=a;interaction.bind(canvas);if(!interaction.requestOpen(e,{epoch:a.epoch,session:a.startingNative.session,canvas,trigger:button})){finish(a,'trusted-preview-intent-rejected');return;}watchLongTasks(a);lastPreviewFault=null;previewPhase='starting';button.hidden=true;button.title='';arena.hidden=false;status.textContent='原生戰局可操作 · 3D 美術準備中';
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
   a.scene=next;a.opening=false;a.shown=true;phase(a,'waiting_frame');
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
  button=doc.createElement('button');button.type='button';button.id='vc-r46-parallel-preview';button.textContent='進入 3D 戰局';button.hidden=!last?.active;
  Object.assign(button.style,{position:'fixed',zIndex:'10001',bottom:'max(10px, env(safe-area-inset-bottom))',left:'50%',transform:'translateX(-50%)',minHeight:'44px',padding:'8px 16px',background:'#23332c',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'5px',font:'bold 14px system-ui',touchAction:'manipulation'});
  button.addEventListener('click',open);doc.body.append(button);
  arena=doc.createElement('section');arena.id='vc-r46-parallel-readonly';arena.hidden=true;Object.assign(arena.style,{position:'fixed',zIndex:'10002',inset:'0',background:'transparent',overflow:'hidden',pointerEvents:'none'});
  arena.append(gestureFeedback.element);
  status=doc.createElement('div');status.setAttribute('role','status');Object.assign(status.style,{position:'absolute',top:'max(53px, calc(env(safe-area-inset-top,0px) + 51px))',left:'max(8px,calc(env(safe-area-inset-left,0px) + 5px))',padding:'3px 7px',pointerEvents:'none',color:'#efdeb2',background:'#17231fbb',font:'600 11px system-ui',border:'1px solid #b59a6288',borderRadius:'3px'});arena.append(status);
  close=doc.createElement('button');close.type='button';close.id='vc-r46-parallel-preview-close';close.textContent='返回戰局';close.setAttribute('aria-label','返回原生戰局');Object.assign(close.style,{position:'absolute',right:'max(8px,calc(env(safe-area-inset-right,0px) + 5px))',top:'max(7px,calc(env(safe-area-inset-top,0px) + 5px))',minHeight:'44px',minWidth:'92px',padding:'8px 9px',background:'linear-gradient(145deg,#4a5544,#202c24)',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'3px',font:'bold 12px system-ui',boxShadow:'0 2px 6px #0b130db0',touchAction:'manipulation',pointerEvents:'auto',zIndex:'4'});close.addEventListener('click',e=>{if(e.isTrusted)hide('trusted-close');});arena.append(close);
  inputNote=doc.createElement('div');Object.assign(inputNote.style,{position:'absolute',top:'max(53px,calc(env(safe-area-inset-top,0px) + 51px))',right:'max(8px,calc(env(safe-area-inset-right,0px) + 5px))',maxWidth:'35%',padding:'3px 6px',background:'#18231fbb',color:'#efdeb2',font:'11px system-ui',pointerEvents:'none',textAlign:'right',borderRadius:'3px'});arena.append(inputNote);try{hud=mountParallelHud(doc,arena,(e,intent)=>{interaction.pressHUD(e,intent);inputUI()},ground,project)}catch(e){hudFault=String(e)}inputUI();doc.body.append(arena);
 }
 const host={enabled:true,protocol:PROTOCOL,six_authority_profile:SIX_PROFILE,six_authority_geometry:SIX_GEOMETRY,six_semantic_input_profile:'vc-r73-six-semantic-context/1',six_presentation_lease_profile:LEASE_PROFILE,attach(cb){if(typeof cb!=='function')throw Error('HOLD_R46_PARALLEL native callback');nativeCallback=cb;attached=true;},detach(){lease.detached();attached=false;nativeCallback=null;inputSurface=null;lastNativeHandoff=null;authority.clear();last=null;hide('native-detach');interaction.close('native-detach');},
  receive(encoded){
   let s,p,ack=null;
   try{
    p=JSON.parse(encoded);if(p?.schema!==PROTOCOL)throw Error('wrong native packet schema');const raw=p.snapshot;
    if(last?.active&&raw?.active&&(raw.session<last.session||raw.session===last.session&&raw.sequence<=last.sequence)){stalePackets++;return;}
    s=authority.validate(raw);seen++;packetFault=null;lastPacketAt=now();
    inputSurface=s.active?parseNativeInputSurface(raw):null;lease.observe(raw,p.lease_ack??null);
    if(Number.isSafeInteger(p.request_id))ack=interaction.acknowledge(p,s);
   }catch(e){rejected++;packetFault=strError(e);authority.clear();last=null;inputSurface=null;hide('packet-rejected');if(button)button.hidden=true;return;}
   // Exact ACK for a real native placement/rally command automatically
   // returns to the already-running native view; never dispatch placement,
   // payment, duplicate command or fake success. No native viewport lease.
   const handoff=attempt?.shown&&nativePlacementHandoff(ack,s,inputSurface);
   if(handoff){
    last=s;
    lastNativeHandoff={request_id:ack.request_id,session:s.session,sequence:s.sequence,tick:s.tick,pending:inputSurface.pending,rally:inputSurface.rally,nativeCanvasRetained:true,extraRequest:false};
    hide('exact-native-placement-handoff');
   }
   // Packet success never clears a preview attempt failure.
   setActive(s);
  }
 };
 target.ValleyCrownRenderBridge=host;
 target.ValleyCrownParallelPresentation=Object.freeze({previewAim:request=>interaction.previewAim(request),read:()=>{
  let a=attempt;if(a?.scene)updateRenderer(a,{diagnostics:true});
  a=attempt;
  const active=dto(a,now());if(active){active.scenePhase=copy(a.scenePhase);active.currentPhaseMs=Math.max(0,now()-a.startedAt-a.phaseStartedMs);}
  return {profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,pack:packAdmission.loadedPckSha256,nativeAttached:attached,acceptedPackets:seen,rejectedPackets:rejected,stalePackets,hostFault:packetFault,packetFault,lastPacketAt,active:last?.active===true,session:last?.session??null,sequence:last?.sequence??null,tick:last?.tick??null,authority:last?.proof??null,
   nativeRows:last?.rows?Object.fromEntries(Object.entries(last.rows).map(([k,v])=>[k,v.length])):null,exactMasks:last?.masks?.size??0,progressiveNativeFirst:true,trustedPreviewOpenDirectInput:true,semanticInputProfile:inputSurface?.semanticInputProfile??null,actualThreeInteractiveScope:!!(a?.shown&&!a.fault&&readProjection(a)?.interactiveScope&&a.canvas.style.visibility==='visible'),nativeCanvasRetained:true,nativeFallbackActive:!lease.retainsVisual()&&(!a?.canvas||a.canvas.style.visibility!=='visible'),previewOpen:!!a?.shown,previewOpening:!!a?.opening,previewPhase,previewFault:lastPreviewFault,previewAttempt:active,lastPreviewAttempt:copy(lastAttempt),previewAttemptHistory:copy(attemptHistory),renderer:active?.renderer??null,interaction:interaction.read(),hudMounted:!!hud,hudFault,actualR55MobileHud:hud?.read?.()??null,lastNativeHandoff:copy(lastNativeHandoff),contextualRawPointLane:true,readOnly:!interaction.read().enabled,playable:false,nativeDrawLease:false,actualR90PresentationLease:lease.read(),public:false};
 }});
 if(doc.body)ui();else doc.addEventListener('DOMContentLoaded',ui,{once:true});return host;
}
