#!/usr/bin/env python3
"""Pinned R44 -> R45 experimental 6P live camera; default release-only unchanged."""
import argparse,hashlib,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('host',type=Path);p.add_argument('interaction',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--scene-name',default='compatibility-six-scene-r45.mjs');p.add_argument('--live-route',action='store_true');a=p.parse_args()
def pin(p,sha):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,f'wrong R44 base {p}'
 return p.read_text()
def rep(s,o,n):
 assert s.count(o)==1,o[:150]
 return s.replace(o,n)
s=pin(a.interaction,'f26602c7c6d0fba605983180aee0ec620f9f265881c6613d96b715b5b89b8119')
s=rep(s,"import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';", """import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';
import {makeLiveCamera,LIVE_PROFILE} from './compatibility-six-live-camera-r45.mjs';""")
s=rep(s,"now=()=>performance.now(),onCue=()=>{}})", "now=()=>performance.now(),onCue=()=>{},schedule=fn=>setTimeout(fn,0)})")
s=rep(s," let awaitingCameraFrame=null,cueActive=false;", """ let awaitingCameraFrame=null,cueActive=false;
 let liveMode=false,liveState=null,liveQueued=null,liveDirty=false,liveLayout=null;
 const liveHistory=[];
 // Finger coordinates can be coalesced while an owned step is pending;
 // dispatch still requires the unmodified exact-current freshness gate.
 // Layout changes invalidate coalesced endpoints rather than remapping them.
 const layout=c=>{const b=c?.canvas?.getBoundingClientRect();return b?[b.left,b.top,b.width,b.height]:null;};
 const layoutExact=c=>!!liveLayout&&JSON.stringify(layout(c))===JSON.stringify(liveLayout);
 function liveAllowed(c,t){
  return c&&layoutExact(c)&&liveState?.context(c)&&c.a.native.input_allowed&&!c.a.native.paused&&c.a.native.winner<0&&c.surface&&!c.surface.pending&&!c.surface.rally&&t-gesture.at<=MAX_GESTURE&&getCallback();
 }
 function archiveLive(reason='gesture ended'){
  if(!liveState)return;
  if(!liveState.terminal())liveState.abort(reason,now());
  liveHistory.push(liveState.read());if(liveHistory.length>8)liveHistory.shift();
  liveState=null;liveQueued=null;liveDirty=false;liveLayout=null;
 }
 function queueLive(){
  if(!liveState||liveState.terminal()||liveQueued||!liveDirty||pending||liveState.phase()!=='ready')return;
  const c=ctx(),t=now();
  if(!liveAllowed(c,t)||!fresh(c,t))return;
  if([...gesture.points.values()].some(p=>blocked(c,p.end))){release('native UI exclusion before substep');deny('native UI exclusion before substep');return;}
  const token={state:liveState,serial:gesture.serial};liveQueued=token;
  // Macrotask, never synchronous inside host.receive/native _send while busy.
  try{schedule(()=>{
   if(liveQueued!==token||liveState!==token.state||gesture?.serial!==token.serial)return;
   liveQueued=null;const c=ctx(),t=now();
   if(!liveAllowed(c,t)){release('ownership/deadline lost before substep');deny('ownership/deadline lost before substep');return;}
   if(pending||!fresh(c,t))return;
   if([...gesture.points.values()].some(p=>blocked(c,p.end))){release('native UI exclusion before substep');deny('native UI exclusion before substep');return;}
   const step=liveState.propose(c,t);
   if(liveState.terminal()){release();return;}
   if(!step){liveDirty=false;return;}
   liveDirty=false;
   const cmd={type:'camera',pan:step.pan,zoom:step.zoom,expected:{kind:'live-camera',serial:gesture.serial,final:step.final}};
   send(c,cmd,t,null,step);
  });}catch(_){release('substep scheduling failed');deny('substep scheduling failed');}
 }
 function updateLiveIntent(final,t){
  if(!liveState)return;
  liveState.intent([...gesture.points.values()],final,t);
  if(liveState.terminal()){release();return;}
  liveDirty=true;queueLive();
 }
 function toggleLive(e){
  if(!e?.isTrusted||!enabled||!ready()||pending||gesture)return deny('live camera opt-in unavailable');
  liveMode=!liveMode;return true;
 }""")
s=rep(s,"if(!g||!fresh(c,t)||g.camera!==cameraKey(c.a.view)||t-g.at>MAX_GESTURE)", "if(!g||!fresh(c,t)||(!liveState&&g.camera!==cameraKey(c.a.view))||(liveState&&!liveAllowed(c,t))||t-g.at>MAX_GESTURE)")
s=rep(s,"if(cue){cueActive=true;onCue(cue);}else clearCue();", "if(cue){if(liveState&&cue.type==='pair')cue.label=cue.label.replace('放手生效','同步原生鏡頭');cueActive=true;onCue(cue);}else clearCue();")
s=rep(s," function release(){clearCue();if(gesture&&canvas)"," function release(reason){clearCue();archiveLive(reason);if(gesture&&canvas)")
s=rep(s,"function close(r='closed'){enabled=false;armedEpoch=null;release();","function close(r='closed'){enabled=false;armedEpoch=null;liveMode=false;release(r);")
s=rep(s,"  const c=ctx(),t=now(),failure=eventFailure(c,t);", """  if(liveState){release('additional pointer during live gesture');return deny('live gesture ownership');}
  const c=ctx(),t=now(),failure=eventFailure(c,t);""")
s=rep(s,"camera:cameraKey(c.a.view),at:now(),points:", "camera:cameraKey(c.a.view),layout:layout(c),at:now(),points:")
s=rep(s,"gesture.points.set(e.pointerId,{start:p,end:p,up:false});","gesture.points.set(e.pointerId,{start:p,end:p,up:false,pointerType:e.pointerType});")
s=rep(s,"  updateCue(c,now());\n }\n function move(e){", """  if(liveMode&&gesture.multi&&gesture.camera===cameraKey(c.a.view)&&JSON.stringify(gesture.layout)===JSON.stringify(layout(c))&&[...gesture.points.values()].every(p=>p.pointerType==='touch')){
   const bound=c.a.terrain.radius*c.a.terrain.cell_m;
   liveState=makeLiveCamera({epoch:gesture.epoch,session:gesture.session,serial:gesture.serial,baseView:c.a.view,bound,startedAt:gesture.at});
   if(liveState)liveLayout=layout(c);
  }
  updateCue(c,now());
 }
 function move(e){""")
s=rep(s,"  const c=ctx();if(!c||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera or ownership changed');}", """  const c=ctx(),t=now();
  if(liveState){
   if(gesture.points.get(e.pointerId).up)return;
   if(!liveAllowed(c,t)){release('camera or ownership changed during live gesture');return deny('camera or ownership changed');}
   const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){release('live motion native UI exclusion');return deny('native UI exclusion');}
   motionWitness(e,c,t);gesture.points.get(e.pointerId).end=p;e.preventDefault();e.stopPropagation();updateCue(c,t);
   if(![...gesture.points.values()].some(p=>p.up))updateLiveIntent(false,t);
   return;
  }
  if(!c||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera or ownership changed');}""")
s=rep(s,"function cancel(e){if(gesture?.points.has(e.pointerId)){release();deny('pointer cancelled');}}","function cancel(e){if(gesture?.points.has(e.pointerId)){release('pointer cancelled');deny('pointer cancelled');}}")
s=rep(s,"if(p&&!p.up){release();deny('capture lost');}","if(p&&!p.up){release('capture lost');deny('capture lost');}")
s=rep(s,"  const c=ctx(),g=gesture,t=now(),failure=eventFailure(c,t)??", """  if(liveState){
   const c=ctx(),g=gesture,t=now(),failure=freshnessFailure(c,t)??(!liveAllowed(c,t)?'live-gesture-ownership-or-deadline':null);
   // Do not send a final residual on uncertain stale pointer-up. Preserve
   // exact-current release edge requirement; pending only blocks dispatch.
   witness('pointerup',e,c,t,failure??'exact-current');
   if(failure){release('live final edge '+failure);return deny(failure);}
   const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){release('live final native UI exclusion');return deny('native UI exclusion');}
   const point=g.points.get(e.pointerId);point.end=p;point.up=true;
   e.preventDefault();e.stopPropagation();if([...g.points.values()].some(p=>!p.up)){updateCue(c,t);return;}
   clearCue();for(const id of g.points.keys())try{if(canvas.hasPointerCapture?.(id))canvas.releasePointerCapture(id)}catch(_){}
   updateLiveIntent(true,t);return;
  }
  const c=ctx(),g=gesture,t=now(),failure=eventFailure(c,t)??""")
s=rep(s," function send(c,command,releasedAt,releaseEvent){"," function send(c,command,releasedAt,releaseEvent,liveStep=null){")
s=rep(s,"  const cb=getCallback();if(pending||!ready()||!cb)return deny('lost input ownership');","  const cb=getCallback();if(pending||!ready()||!cb){if(liveStep)release('lost exact input at substep dispatch');return deny('lost input ownership');}")
s=rep(s,"  if(rest.type==='camera'){","""  if(liveStep&&(!liveState||!liveState.sent(seq,liveStep,pending.sentAt))){pending=null;release('live step contract at dispatch');return deny('live step contract');}
  if(rest.type==='camera'&&!liveStep){""")
s=rep(s,"  const m=awaitingCameraFrame;\n  if(m&&m.request_id===p.id){","""  if(p.expected?.kind==='live-camera'&&liveState){
   if(!liveState.ack(packet,validated,now()))release('exact live-camera acknowledgement lost');
  }
  const m=awaitingCameraFrame;
  if(m&&m.request_id===p.id){""")
s=rep(s,"  if(pending&&now()-pending.sentAt>ACK_MS)close('ack timeout');", """  if(pending&&now()-pending.sentAt>ACK_MS){close('ack timeout');return;}
  if(liveState){
   if(!layoutExact(c)||!liveState.context(c)){release('native layout or camera owner changed');return;}
   if(fresh(c,t)&&liveState.frame(c,t))liveDirty=true;
   liveState.deadline(t);
   if(liveState.terminal()){release();return;}
   if(liveState.phase()==='ready'&&liveDirty)queueLive();
  }""")
s=rep(s,"return {bind,unbind,close,toggle,observe,acknowledge,uiState(){return{enabled,available:available(),ready:ready()}},read(){return{enabled,available:available(),ready:ready(),armedEpoch", """return {bind,unbind,close,toggle,toggleLive,observe,acknowledge,uiState(){return{enabled,available:available(),ready:ready(),liveMode,liveToggleAvailable:!!(enabled&&ready()&&!pending&&!gesture)}},read(){return{enabled,available:available(),ready:ready(),liveMode,liveProfile:LIVE_PROFILE,liveAttempt:liveState?.read()??null,liveHistory:copy(liveHistory),armedEpoch""")
h=pin(a.host,'caf84a0eb2b1b3c0e6fc6a56f4b4fc17babe7dec13d6eb58249108f3d5fc1e36')
h=h.replace('compatibility-six-interaction-r44.mjs','compatibility-six-interaction-r45.mjs').replace('compatibility-six-scene-r44.mjs',a.scene_name)
h=rep(h,"let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null;","let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,liveToggle=null;")
h=rep(h,"createSixInteraction({now,onCue:gestureFeedback.show,getCallback", "createSixInteraction({now,onCue:gestureFeedback.show,schedule:fn=>target.setTimeout(fn,0),getCallback")
h=rep(h,"  if(inputNote)inputNote.textContent=i.enabled?(i.ready?'雙指移動／縮放（放手生效）・單指點選或框選':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';", """  if(liveToggle){liveToggle.hidden=!i.enabled;liveToggle.disabled=!i.liveToggleAvailable;liveToggle.textContent=i.liveMode?'關閉原生連續鏡頭':'試用原生連續鏡頭';liveToggle.setAttribute('aria-pressed',String(i.liveMode));}
  if(inputNote)inputNote.textContent=i.enabled?(i.ready?(i.liveMode?'雙指原生分段同步・單指點選或框選':'雙指移動／縮放（放手生效）・單指點選或框選'):'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';""")
h=rep(h,"  inputNote=doc.createElement('div');","""  liveToggle=doc.createElement('button');liveToggle.type='button';liveToggle.id='vc-r45-six-live-camera';liveToggle.textContent='試用原生連續鏡頭';liveToggle.hidden=true;liveToggle.disabled=true;
  Object.assign(liveToggle.style,{position:'absolute',right:'10px',top:'60px',minHeight:'44px',padding:'8px 12px',background:'#21342a',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui',touchAction:'manipulation'});
  liveToggle.addEventListener('click',e=>{interaction.toggleLive(e);inputUI();});arena.append(liveToggle);
  inputNote=doc.createElement('div');""")
a.outdir.mkdir(parents=True,exist_ok=True)
if a.live_route:h=h.replace('compatibility-six-interaction-r45.mjs','compatibility-six-interaction-live-r45.mjs')
for k,v in [('host',h),('interaction',s)]: (a.outdir/f'compatibility-six-{k}{"-live" if a.live_route else ""}-r45.mjs').write_text(v)
shutil.copyfile(Path(__file__).with_name('compatibility-six-live-camera-r45.mjs'),a.outdir/'compatibility-six-live-camera-r45.mjs')
