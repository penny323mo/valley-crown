#!/usr/bin/env python3
"""R43 bounded timing witnesses, apply to exact R42 production host and interaction.
No gesture timing, age, callback or authority gate changes.
"""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('host',type=Path);p.add_argument('interaction',type=Path);p.add_argument('outdir',type=Path);a=p.parse_args()
def rep(s,old,new):
 assert s.count(old)==1, f'anchor expected once: {old[:180]}'
 return s.replace(old,new)
s=a.interaction.read_text()
s=rep(s," const pointerTrace=[];",""" const pointerTrace=[],motionTiming=[];
 let gestureSerial=0;
 // Event timestamp and handler clock are evidence only. Never use event.timeStamp
 // to extend lease, freshness or the 2500ms gesture lifetime measured by now().
 function eventTiming(e,t){
  const eventTimestampMs=Number.isFinite(e.timeStamp)?e.timeStamp:null;
  return {eventTimestampMs,eventDispatchLagMs:eventTimestampMs!==null&&eventTimestampMs>=0&&eventTimestampMs<=t?t-eventTimestampMs:null};
 }
 function motionWitness(e,c,t){
  const g=gesture;if(!g)return;
  const p={at:t,...eventTiming(e,t),native:stamp(c.a),projection:stamp(c.r),packetAgeMs:Number.isFinite(c.at)?t-c.at:null,client:[e.clientX,e.clientY],gestureAgeMs:t-g.at};
  let row=motionTiming.find(x=>x.gestureSerial===g.serial&&x.pointerId===e.pointerId);
  if(!row){row={gestureSerial:g.serial,pointerId:e.pointerId,count:0,first:p,last:p};motionTiming.push(row);if(motionTiming.length>12)motionTiming.shift();}
  row.count++;row.last=p;
 }""")
s=rep(s,"pointerTrace.push({event,pointerId:e.pointerId,at:t,epoch:c?.epoch??null,enabled,pending:!!pending,predicate,",
"""pointerTrace.push({event,pointerId:e.pointerId,at:t,...eventTiming(e,t),client:[e.clientX,e.clientY],gestureSerial:gesture?.serial??(event==='pointerdown'&&predicate==='exact-current'?gestureSerial+1:null),gestureStartedAt:gesture?.at??(event==='pointerdown'&&predicate==='exact-current'?t:null),gestureAgeMs:gesture?t-gesture.at:(event==='pointerdown'&&predicate==='exact-current'?0:null),epoch:c?.epoch??null,enabled,pending:!!pending,predicate,""")
# Keep t exactly as existing gesture initialization (fresh handler clock after witness).
s=rep(s,"if(!gesture)gesture={epoch:c.epoch,session:c.a.session,camera:cameraKey(c.a.view),at:now(),points:new Map(),multi:false};",
"if(!gesture){gesture={serial:++gestureSerial,epoch:c.epoch,session:c.a.session,camera:cameraKey(c.a.view),at:now(),points:new Map(),multi:false};const w=pointerTrace.at(-1);w.gestureStartedAt=gesture.at;w.gestureAgeMs=0;}")
s=rep(s,"  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();",
"""  motionWitness(e,c,now());
  gesture.points.get(e.pointerId).end=toLogical(c,[e.clientX,e.clientY]);e.preventDefault();e.stopPropagation();""")
s=rep(s,"pointerTrace:copy(pointerTrace),nativeDrawLease:false","pointerTrace:copy(pointerTrace),motionTiming:copy(motionTiming),gestureTimingLimits:{maxAgeMs:MAX_AGE,maxGestureMs:MAX_GESTURE,ackMs:ACK_MS},nativeDrawLease:false")
h=a.host.read_text().replace('compatibility-six-scene-r42.mjs','compatibility-six-scene-r43.mjs').replace('compatibility-six-interaction-r42.mjs','compatibility-six-interaction-r43.mjs')
h=rep(h,"events:copy(a.events),fault:a.fault,","events:copy(a.events),timingWitness:{longTaskSupport:a.longTaskSupport,longTasks:copy(a.longTasks),syncTiming:copy(a.syncTiming)},fault:a.fault,")
h=rep(h," function archive(a){",""" function watchLongTasks(a){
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
 function archive(a){""")
h=rep(h,"  a.canvas?.remove();a.scene=null;","  try{a.recordLongTasks?.(a.longTaskObserver?.takeRecords?.()??[])}catch(_){}a.longTaskObserver?.disconnect();a.longTaskObserver=null;a.canvas?.remove();a.scene=null;")
h=rep(h,"  try{a.scene.sync(s);updateRenderer(a)}","""  try{
   const began=now();a.scene.sync(s);const queued=now();updateRenderer(a);const done=now();
   a.syncTiming.push({session:s.session,sequence:s.sequence,tick:s.tick,packetReceivedAt:lastPacketAt,began,queued,done,sceneSyncMs:queued-began,hostUpdateMs:done-queued});
   if(a.syncTiming.length>32)a.syncTiming.shift();
  }""")
h=rep(h,"opening:true,shown:false};","opening:true,shown:false,longTasks:[],syncTiming:[],longTaskSupport:false,longTaskObserver:null};")
h=rep(h,"attempt=a;lastPreviewFault=null;","attempt=a;watchLongTasks(a);lastPreviewFault=null;")
a.outdir.mkdir(parents=True,exist_ok=True)
for name,text in [('host',h),('interaction',s)]:
 (a.outdir/f'compatibility-six-{name}-r43.mjs').write_text(text)
