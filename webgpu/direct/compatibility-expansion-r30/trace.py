"""R30 bounded, read-only timing evidence; no scheduling, rendering or authority changes.

Apply after held-render/launcher patches. Every insertion is exact and fail-closed.
The trace is inline in only the new private launch (classic script).
"""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1: raise ValueError(f'R30 trace anchor {s.count(a)} {a[:155]}')
 return s.replace(a,b,1)

# Fixed preallocated arrays, overwritten on every mark; nothing stores a snapshot
# or actual encoded packet. No logging/network/timer/readback inside real frames.
TRACE=r'''
function createR30FrameTrace({capacity=512,clock=()=>performance.now(),visibility=()=>document.visibilityState}={}){
 const cap=Math.min(512,Math.max(16,Number.isSafeInteger(capacity)?capacity:512));
 const rows=Array.from({length:cap},()=>Array(13).fill(null));
 const schema=["wallMs","stage","frame","session","tick","sequence","visibility","active","paused","holdGeneration","detail","value","ordinal"];
 let head=0,count=0,ordinal=0,lastFrame=0,activeFrame=null,lastHoldKey=null,holdDump=null,dumpCount=0;
 const scalar=v=>typeof v==="number"?Number.isFinite(v)?v:null:typeof v==="boolean"?v:typeof v==="string"?v.slice(0,96):null;
 const integer=v=>Number.isSafeInteger(v)?v:null;
 function mark(stage,s=null,detail=null,value=null){
  try{
   const row=rows[head];row[0]=clock();row[1]=scalar(stage);row[2]=activeFrame;
   row[3]=integer(s?.session);row[4]=integer(s?.tick);row[5]=integer(s?.sequence);
   row[6]=scalar(visibility());row[7]=scalar(s?.active);row[8]=scalar(s?.paused);
   row[9]=integer(s?.native_viewport_recovery?.generation??s?.generation);
   row[10]=scalar(detail);row[11]=scalar(value);row[12]=++ordinal;
   head=(head+1)%cap;count=Math.min(count+1,cap);
  }catch(_){} // Diagnostics must never change game control or failure behavior.
 }
 function copyRows(){const result=[];for(let i=0;i<count;i++)result.push(rows[(head-count+i+cap)%cap].slice());return result;}
 function enterFrame(rafNow){activeFrame=++lastFrame;mark("frame-entry",null,null,rafNow);}
 function leaveFrame(s,actualDraw){mark("frame-exit",s,null,actualDraw);activeFrame=null;}
 function onSnapshot(s){
  // Only an actual authoritative received hold packet can freeze the ring.
  // A generation or hold-tick distinguishes a later independent fault.
  const n=s?.native_viewport_recovery;
  if(s?.active!==true||s.paused!==true||s.input_allowed!==false||n?.hold!==true||n.actual_paused!==true||n.actual_hold_tick!==s.tick||n.actual_tick!==s.tick){if(!s?.active||n?.hold!==true)lastHoldKey=null;return;}
  if(!Number.isSafeInteger(s.session)||!Number.isSafeInteger(s.tick)||!Number.isSafeInteger(s.sequence))return;
  const generation=integer(n.generation);
  const key=s.session+":"+String(generation??"legacy")+":"+s.tick;
  if(key===lastHoldKey)return;
  lastHoldKey=key;mark("actual-native-hold",s,n.reason??n.actual_reason??null);
  holdDump={key,session:s.session,tick:s.tick,sequence:s.sequence,generation,reason:scalar(n.reason??n.actual_reason),ordinal,rows:copyRows()};
  ++dumpCount;
 }
 // Explicit read only. Ordinary runtime/health polling never copies the ring.
 function read(){return {schema:"vc-r30-frame-timing/1",columns:schema.slice(),capacity:cap,totalMarks:ordinal,holdDumpCount:dumpCount,lastHold:holdDump?{...holdDump,rows:holdDump.rows.map(r=>r.slice())}:null,tail:copyRows(),diagnosticOnly:true,noGameMutation:true};}
 return Object.freeze({mark,enterFrame,leaveFrame,onSnapshot,read});
}
const r30FrameTrace=createR30FrameTrace();
'''

def transform_launch(s):
 if not s.startswith('(()=>{\n'):raise ValueError('R30 trace launch prefix')
 s='(()=>{\n'+TRACE+'\n'+s[len('(()=>{\n'):]
 s=once(s,'    receive(encoded){\n      try{','    receive(encoded){\n      r30FrameTrace.mark("native-receive-enter",snapshot,null,typeof encoded==="string"?encoded.length:null);\n      try{')
 s=once(s,'        let raw=p.snapshot;','        let raw=p.snapshot;\n        r30FrameTrace.mark("native-json-parsed",raw);')
 s=once(s,'if(snapshot?.active&&raw?.active&&snapshot.session===raw.session&&raw.sequence<=snapshot.sequence)return;','if(snapshot?.active&&raw?.active&&snapshot.session===raw.session&&raw.sequence<=snapshot.sequence){r30FrameTrace.mark("native-stale-rejected",raw);return;}')
 s=once(s,'snapshot=next;queueMicrotask(()=>onSnapshot(next));','snapshot=next;r30FrameTrace.mark("native-snapshot-return",next);queueMicrotask(()=>onSnapshot(next));')
 s=once(s,'if("accepted" in p)queueMicrotask(()=>onReply(p));','if("accepted" in p)queueMicrotask(()=>onReply(p));r30FrameTrace.mark("native-receive-return",next);r30FrameTrace.onSnapshot(next);')
 s=once(s,'}catch(e){clearArt();r14Fog.clear();r14Clock.clear();queueMicrotask(()=>onError(e));}','}catch(e){r30FrameTrace.mark("native-receive-error",snapshot);clearArt();r14Fog.clear();r14Clock.clear();queueMicrotask(()=>onError(e));}')
 s=once(s,'module.openCompatibilityGame({preverifiedPortraits:','module.openCompatibilityGame({diagnosticTrace:r30FrameTrace,preverifiedPortraits:')
 s=once(s,'value:Object.freeze({readRuntime:r28ReadHealth,readMatch:r28ReadMatch,read:','value:Object.freeze({readRuntime:r28ReadHealth,readMatch:r28ReadMatch,readFrameTrace:()=>r30FrameTrace.read(),read:')
 return s

def transform_integrate(s):
 s=once(s,'openCompatibilityGame({preverifiedPortraits=','openCompatibilityGame({diagnosticTrace=null,preverifiedPortraits=')
 s=once(s,'  if(closed)return;\n  if(delay>0)','  if(closed)return;\n  diagnosticTrace?.mark("frame-schedule",client.snapshot,"delay-ms",delay);\n  if(delay>0)')
 # Record timer callback separately from RAF entry; exact current visibility is included.
 s=once(s,'renderYieldTimer=0;r25Pacer.finishWindow','renderYieldTimer=0;diagnosticTrace?.mark("schedule-timer-fired",client.snapshot);r25Pacer.finishWindow')
 s=once(s,'  if(closed)return;const r25Start=','  if(closed)return;diagnosticTrace?.enterFrame(now);const r25Start=')
 s=once(s,'try{if(!nativeFallback){const s=client.snapshot;','try{if(!nativeFallback){const s=client.snapshot;diagnosticTrace?.mark("frame-current-snapshot",s);')
 s=once(s,'const r29FrameState=s?.active?scene.gpuFrameState():"ready";','diagnosticTrace?.mark("gpu-poll-enter",s);const r29FrameState=s?.active?scene.gpuFrameState():"ready";diagnosticTrace?.mark("gpu-poll-result",s,r29FrameState,scene.gpuFrameDiagnostics().actualCompletedFences);')
 s=once(s,'latest=scene.sync(s,now);const r14Scene','diagnosticTrace?.mark("scene-sync-enter",s);latest=scene.sync(s,now);diagnosticTrace?.mark("scene-sync-return",s,latest?.status);const r14Scene')
 s=once(s,'const r25FrameStart=performance.now();if(safeViewportRecovery)','const r25FrameStart=performance.now();diagnosticTrace?.mark("scene-animation-enter",s);if(safeViewportRecovery)')
 # two branches, only actual frame call; both diagnostic only.
 anchor='const frame=scene.frame?.(now);lastFrame=now;'
 if s.count(anchor)!=2:raise ValueError(f'R30 trace frame anchor {s.count(anchor)}')
 s=s.replace(anchor,'const frame=scene.frame?.(now);diagnosticTrace?.mark("scene-animation-return",s,null,frame?.actual_render_frame===true);lastFrame=now;')
 s=once(s,'const presented=drawLease.present(s,latest,visible);','diagnosticTrace?.mark("visible-lease-enter",s,null,visible);const presented=drawLease.present(s,latest,visible);diagnosticTrace?.mark("visible-lease-return",s,visible?"visible":"not-visible",presented);')
 s=once(s,'r28Fault={reason,detail,...r28State()};','r28Fault={reason,detail,...r28State()};diagnosticTrace?.mark("restore-fault",client.snapshot,reason);')
 s=once(s,'r15Profiler.end(r15Session,r25End);r25Schedule','r15Profiler.end(r15Session,r25End);diagnosticTrace?.leaveFrame(client.snapshot,r25ActualDraw);r25Schedule')
 s=once(s,'scene=await createDynamicBattle({onStartupStage,canvas:','scene=await createDynamicBattle({diagnosticTrace,onStartupStage,canvas:')
 if 'function r30ProcessHeld(s,now)' in s:
  s=once(s,'const state=scene.gpuFrameState();','diagnosticTrace?.mark("held-gpu-poll-enter",s);const state=scene.gpuFrameState();diagnosticTrace?.mark("held-gpu-poll-result",s,state,scene.gpuFrameDiagnostics().actualCompletedFences);')
  s=once(s,'const p=r30Pending,done=scene.gpuFrameCompletion();r30Pending=null;','const p=r30Pending,done=scene.gpuFrameCompletion();r30Pending=null;if(done?.actualGpuComplete===true)diagnosticTrace?.mark("held-completion-readback",done,null,done.submission_id);')
  s=once(s,'const receipt=drawLease.presentRecovery({heldAtStart:p.heldAtStart,currentHeld:current,renderedHeld:p.renderedHeld,evidence:p.evidence,frameCompletion:done,visible});','diagnosticTrace?.mark("held-visible-lease-enter",p.renderedHeld,"confirmed-completion",done.submission_id);const receipt=drawLease.presentRecovery({heldAtStart:p.heldAtStart,currentHeld:current,renderedHeld:p.renderedHeld,evidence:p.evidence,frameCompletion:done,visible});diagnosticTrace?.mark("held-visible-lease-return",p.renderedHeld,receipt?"admitted":"rejected",receipt?.heartbeat??null);')
  s=once(s,'const e=scene.sync(held,now,metadata);','diagnosticTrace?.mark("held-scene-sync-enter",held);const e=scene.sync(held,now,metadata);diagnosticTrace?.mark("held-scene-sync-return",held,e?.status);')
 return s

def transform_scene(s):
 s=once(s,'createDynamicBattle({canvas,catalog,','createDynamicBattle({diagnosticTrace=null,canvas,catalog,')
 # No assumption about the fence/method argument; preserve held renderer's
 # generation-bound submission call and instrument only real renderer.render.
 anchor='renderer.info.reset();renderer.render(scene,cam);'
 if s.count(anchor)!=2:raise ValueError(f'R30 trace scene submit anchor {s.count(anchor)}')
 s=once(s,'\n  '+anchor,'\n  renderer.info.reset();diagnosticTrace?.mark("render-call-enter",s);renderer.render(scene,cam);diagnosticTrace?.mark("render-call-return",s);')
 s=once(s,anchor,'renderer.info.reset();diagnosticTrace?.mark("render-call-enter",lastEvidence);renderer.render(scene,cam);diagnosticTrace?.mark("render-call-return",lastEvidence);')
 # Actual gate submission call may be extended by held-render patch.
 import re
 a=r'r29Gate\.submittedFrame\(([^;]*)\);'
 matches=list(re.finditer(a,s))
 if len(matches)!=2:raise ValueError(f'R30 trace gate submit anchor {len(matches)}')
 # Mark return only if actual call succeeded; no fabricated GPU completion.
 def ins(match,which):
  snap='s' if which==0 else 'lastEvidence'
  return match.group(0)+f'diagnosticTrace?.mark("fence-submit-return",{snap},null,r29Gate.receipt().actualGpuSubmissions);'
 for which in (1,0):
  match=matches[which]
  s=s[:match.start()]+ins(match,which)+s[match.end():]
 return s

def overlay(_):return {}
