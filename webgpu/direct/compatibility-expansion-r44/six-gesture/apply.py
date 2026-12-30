#!/usr/bin/env python3
"""Compose R44 host + interaction changes from exact R43 inputs. Scene untouched."""
from pathlib import Path
import argparse,hashlib,shutil
p=argparse.ArgumentParser();p.add_argument('host',type=Path);p.add_argument('interaction',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--scene-name',default='compatibility-six-scene-r44.mjs');a=p.parse_args()
def pinned(f,sha):
 assert hashlib.sha256(f.read_bytes()).hexdigest()==sha, f'wrong R43 base {f}'
 return f.read_text()
def rep(s,old,new):
 assert s.count(old)==1, f'anchor expected once: {old[:140]}'
 return s.replace(old,new)
s=pinned(a.interaction,'db6f07660726a4eebf8ba0dbdc4d4e732d7a2ba559d87e4cda38355430b89c35')
s=rep(s,"import {current} from './compatibility-six-authority-r39.mjs';","""import {current} from './compatibility-six-authority-r39.mjs';
import {cueGeometry} from './compatibility-six-gesture-feedback-r44.mjs';""")
s=rep(s,"export function createSixInteraction({getContext,getCallback,now=()=>performance.now()}){",
"export function createSixInteraction({getContext,getCallback,now=()=>performance.now(),onCue=()=>{}}){")
s=rep(s," const pointerTrace=[],motionTiming=[];",""" const pointerTrace=[],motionTiming=[],cameraTiming=[];
 let awaitingCameraFrame=null,cueActive=false;
 // Visual cue is strictly advisory; failures never change the command path.
 function clearCue(){if(!cueActive)return;cueActive=false;try{onCue(null)}catch(_){}}
 function updateCue(c,t){
  const g=gesture;
  if(!g||!fresh(c,t)||g.camera!==cameraKey(c.a.view)||t-g.at>MAX_GESTURE){clearCue();return;}
  const points=[...g.points.values()];
  if(points.some(p=>blocked(c,p.end))){clearCue();return;}
  try{
   const cue=cueGeometry(c.a.view.logical_rect,points,g.multi);
   if(cue){cueActive=true;onCue(cue);}else clearCue();
  }catch(_){clearCue();}
 }
 function endCameraTiming(status){if(awaitingCameraFrame){awaitingCameraFrame.status=status;awaitingCameraFrame.endedAt=now();awaitingCameraFrame=null;}}
 function recordCameraFrame(c,t){
  const m=awaitingCameraFrame,r=c?.r,a=c?.a;
  if(!m||m.status!=='awaiting-exact-frame'||!a?.active||!r?.actualFrame||r.error||!c.canvas?.isConnected||c.canvas.style.visibility!=='visible')return;
  if(c.epoch!==m.epoch||a.session!==m.session||!match(a,r)||r.sequence<m.ack.sequence||!r.actualCamera)return;
  if(cameraKey(a.view)!==m.ack.cameraKey||cameraKey(r.actualCamera)!==m.ack.cameraKey)return;
  const committed=r.drawCommittedAt;
  if(!finite(committed)||committed<m.ack.at||committed<m.releasedAt||committed>t)return;
  m.frame={session:r.session,sequence:r.sequence,tick:r.tick,drawCommittedAt:committed,observedAt:t,releaseToFrameCommitMs:committed-m.releasedAt,releaseToObservationMs:t-m.releasedAt,eventReleaseToFrameCommitMs:finite(m.releaseEvent?.eventTimestampMs)&&m.releaseEvent.eventTimestampMs>=0&&m.releaseEvent.eventTimestampMs<=m.releasedAt?committed-m.releaseEvent.eventTimestampMs:null,ackToFrameCommitMs:committed-m.ack.at};
  m.status='matching-visible-render-committed';m.endedAt=t;awaitingCameraFrame=null;
 }""")
s=rep(s,"function release(){if(gesture&&canvas)","function release(){clearCue();if(gesture&&canvas)")
s=rep(s,"function close(r='closed'){enabled=false;armedEpoch=null;release();","function close(r='closed'){enabled=false;armedEpoch=null;release();endCameraTiming('unmeasured: '+r);")
s=rep(s,"  e.preventDefault();e.stopPropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){release();return deny('pointer capture failed');}","  e.preventDefault();e.stopPropagation();try{canvas.setPointerCapture(e.pointerId)}catch(_){release();return deny('pointer capture failed');}\n  updateCue(c,now());")
s=rep(s,"  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();","  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();updateCue(c,now());")
s=rep(s,"  e.preventDefault();e.stopPropagation();if([...g.points.values()].some(p=>!p.up))return;","  e.preventDefault();e.stopPropagation();if([...g.points.values()].some(p=>!p.up)){updateCue(c,now());return;}")
s=rep(s,"  release();if(!command)return deny('no unambiguous eligible native action');send(c,command);","  release();if(!command)return deny('no unambiguous eligible native action');send(c,command,t,eventTiming(e,t));")
s=rep(s," function send(c,command){"," function send(c,command,releasedAt,releaseEvent){")
s=rep(s,"  lastRequest={...copy(pending),camera:copy(c.a.view)","""  if(rest.type==='camera'){
   endCameraTiming('unmeasured: superseded by subsequent camera request');
   awaitingCameraFrame={request_id:seq,epoch:c.epoch,session:c.a.session,releasedAt,sentAt:pending.sentAt,source:stamp(c.a),sourceCameraKey:cameraKey(c.a.view),releaseEvent:copy(releaseEvent),status:'awaiting-exact-ack'};
   cameraTiming.push(awaitingCameraFrame);if(cameraTiming.length>12)cameraTiming.shift();
  }
  lastRequest={...copy(pending),camera:copy(c.a.view)""")
s=rep(s,"  const p=pending;pending=null;packet.accepted?counts.accepted++:counts.rejected++;","""  const p=pending;pending=null;packet.accepted?counts.accepted++:counts.rejected++;
  const m=awaitingCameraFrame;
  if(m&&m.request_id===p.id){
   const k=cameraKey(validated.view);
   if(packet.request_id!==p.id)endCameraTiming('unmeasured: zero-id acknowledgement');
   else if(!packet.accepted)endCameraTiming('unmeasured: native rejected');
   else if(k===m.sourceCameraKey)endCameraTiming('unmeasured: camera unchanged');
   else{m.ack={at:now(),request_id:packet.request_id,sequence:validated.sequence,tick:validated.tick,cameraKey:k};m.status='awaiting-exact-frame';}
  }""")
s=rep(s,"  const c=ctx();\n  if(!c||c.epoch!==armedEpoch","""  const c=ctx(),t=now();
  recordCameraFrame(c,t);
  if(gesture&&(!fresh(c,t)||t-gesture.at>MAX_GESTURE))clearCue();
  if(!c||c.epoch!==armedEpoch""")
s=rep(s,"motionTiming:copy(motionTiming),gestureTimingLimits", "motionTiming:copy(motionTiming),cameraTiming:copy(cameraTiming),cameraTimingScope:'exact matching committed frame while canvas visible, not compositor scanout or hardware latency',cueActive,gestureTimingLimits")
h=pinned(a.host,'c7cb58f9548efba4be341536da4982649d3a8543710d2f88cc2d7616709a3f85')
h=h.replace('compatibility-six-interaction-r43.mjs','compatibility-six-interaction-r44.mjs').replace('compatibility-six-scene-r43.mjs',a.scene_name)
h=rep(h,"const PROTOCOL='vc-crossroads-render/1';","""import {createGestureFeedback} from './compatibility-six-gesture-feedback-r44.mjs';
const PROTOCOL='vc-crossroads-render/1';""")
h=rep(h," const interaction=createSixInteraction({now,getCallback:()=>nativeCallback,"," const gestureFeedback=createGestureFeedback(doc);\n const interaction=createSixInteraction({now,onCue:gestureFeedback.show,getCallback:()=>nativeCallback,")
h=rep(h,"'雙指移動／縮放・單指點選或框選（限清晰區域）'","'雙指移動／縮放（放手生效）・單指點選或框選'")
h=rep(h,"  arena.insertBefore(canvas,status);","  arena.insertBefore(canvas,gestureFeedback.element);")
h=rep(h,"  status=doc.createElement('div');","  arena.append(gestureFeedback.element);\n  status=doc.createElement('div');")
a.outdir.mkdir(parents=True,exist_ok=True)
for name,body in [('host',h),('interaction',s)]:
 (a.outdir/f'compatibility-six-{name}-r44.mjs').write_text(body)
shutil.copyfile(Path(__file__).with_name('compatibility-six-gesture-feedback-r44.mjs'),a.outdir/'compatibility-six-gesture-feedback-r44.mjs')
