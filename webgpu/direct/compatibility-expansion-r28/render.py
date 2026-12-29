"""R28 exact-current shadow-bound reuse, adaptive optional pacing and safe recovery diagnostics."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f"R28 exact anchor {s.count(a)}x: {a[:90]}")
    return s.replace(a,b,1)

# The original light fit reads geometry.boundingBox, matrixWorld and visibility.
# Cache only that exact world AABB, never a packet, caster list, projected
# light fit, texture, render, fog mask, light map or native frame.
BOUNDS=r'''
export function createExactCasterBounds(){
 const entries=new WeakMap();let tested=0,hits=0,misses=0;
 const equal=(a,b)=>a.length===b.length&&a.every((v,i)=>Object.is(v,b[i]));
 function world(out,node){
  const b=node.geometry.boundingBox,m=node.matrixWorld;
  const sig=[b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z,...m.elements];
  tested++;
  const prev=entries.get(node);
  if(prev&&prev.geometry===node.geometry&&equal(prev.sig,sig)){
   hits++;out.copy(prev.world);return out;
  }
  misses++;out.copy(b).applyMatrix4(m);
  entries.set(node,{geometry:node.geometry,sig,world:out.clone()});
  return out;
 }
 return {world,receipt:()=>({actualWorldAabbTests:tested,actualExactWorldAabbHits:hits,actualWorldAabbMisses:misses,
  exactGeometryIdentityBoundsAndWorldMatrix:true,instancedCastersUseOriginalPath:true,
  nativeVisibilityAndLightProjectionUnchanged:true})};
}
'''

def daylight(s):
    s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {createExactCasterBounds} from "./compatibility-r28-caster-bounds.mjs";')
    # traverseVisible is equivalent to the old ancestor visible walk:
    # Object3D.traverseVisible returns immediately if visible===false.
    # Keep the same original predicate on each node as a defensive check.
    s=once(s,' let last=null;',' let last=null;const r28CasterBounds=createExactCasterBounds();')
    s=once(s,'  scene.traverse(n=>{','  scene.traverseVisible(n=>{')
    s=once(s,'   worldBox.copy(n.geometry.boundingBox).applyMatrix4(n.matrixWorld);','   r28CasterBounds.world(worldBox,n);')
    s=once(s,'actualR15ShadowFit:{actualStreamedPoints:','actualR28CasterBounds:r28CasterBounds.receipt(),actualR15ShadowFit:{actualStreamedPoints:')
    return s

def pacer(s):
    s=once(s,'deferredOptional=0,plannedWindows=0,completedWindows=0,windowMs=0,','deferredOptional=0,severeDeferred=0,plannedWindows=0,completedWindows=0,windowMs=0,')
    s=once(s,'plannedWindows=completedWindows=windowMs=maxWindowMs=lastPlannedMs=0;yieldStarted=null;','severeDeferred=plannedWindows=completedWindows=windowMs=maxWindowMs=lastPlannedMs=0;yieldStarted=null;')
    s=once(s,'const interval=Math.max(1000/30,Math.min(120,lastDrawMs*.22));','''// On a heavily oversubscribed device (e.g. CPU-rendered browser), do
  // not immediately launch another redundant interpolated draw of the same
  // native sequence. New native sequences bypass this check entirely.
  // Preserve a bounded real repaint even when the source is stationary.
  const severe=lastDrawMs>=180;
  const interval=severe?Math.max(180,Math.min(360,lastDrawMs*.24)):Math.max(1000/30,Math.min(120,lastDrawMs*.22));''')
    s=once(s,'if(!ok)deferredOptional++;','if(!ok){deferredOptional++;if(severe)severeDeferred++;}')
    s=once(s,'const delay=Math.round(Math.max(12,Math.min(72,(end-start)*.15)));','const delay=Math.round(Math.max(12,Math.min(end-start>=180?32:72,(end-start)*.15)));')
    s=once(s,'actualOptionalAnimationNotDueChecks:deferredOptional,','actualOptionalAnimationNotDueChecks:deferredOptional,actualR28HeavyOptionalDrawDeferrals:severeDeferred,actualR28OptionalSevereMaxIntervalMs:360,actualR28HeavyTaskWindowCapMs:32,')
    return s

def transform_scene(s):
    return once(s,'./compatibility-daylight-r25.mjs','./compatibility-daylight-r28.mjs')

def transform_integrate(s):
    s=once(s,'./compatibility-r25-presentation-pacer.mjs','./compatibility-r28-presentation-pacer.mjs')
    s=once(s,' let safeRecoveryEvidence=null;',''' let safeRecoveryEvidence=null;
 let r28Fault=null,r28LastLease=null,r28LastRender=null;
 const r28State=()=>{const s=client.snapshot,n=s?.native_viewport_recovery,b=s?.native_draw_budget;
   return {session:s?.session??null,sequence:s?.sequence??null,tick:s?.tick??null,active:s?.active??null,paused:s?.paused??null,
    lifecycle:s?.hud?.lifecycle_state??null,inputAllowed:s?.input_allowed??null,
    evidence:latest?{status:latest.status,session:latest.session,sequence:latest.sequence,missingCount:latest.missing?.length??null}:null,
    nativeRecovery:n?{profile:n.profile,hold:n.hold,actual_paused:n.actual_paused,actual_hold_tick:n.actual_hold_tick,actual_tick:n.actual_tick,reason:n.reason??n.actual_reason??null}:null,
    nativeDraw:b?{suppressed:b.suppressed,actual_native_camera_mask:b.actual_native_camera_mask,saved_native_camera_mask:b.saved_native_camera_mask}:null,
    lastLease:r28LastLease,lastRender:r28LastRender,wall:performance.now()};
 };
 function r28Capture(reason,detail=null){r28Fault={reason,detail,...r28State()};
  // Bounded diagnostics; never delay native safety recovery or mutate the
  // host/heartbeat. The exact reason is kept in the normal bounded event log.
  try{onEvidence({kind:"actual-r28-render-recovery-fault",...r28Fault})}catch(_){}
 }''')
    s=once(s,'   if(nativeFallback)return;\n   nativeFallback=true;','   if(nativeFallback)return;\n   r28Capture(reason);nativeFallback=true;')
    s=once(s,'if(!drawLease.present(s,latest,visible)&&latest?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH")restore();','''const presented=drawLease.present(s,latest,visible);
  r28LastLease={presented,visible,session:s?.session??null,sequence:s?.sequence??null,tick:s?.tick??null,wall:performance.now(),status:latest?.status??null};
  if(!presented&&latest?.status!=="PRIVATE_PLAYABLE_RENDERER_RESEARCH")restore("actual-draw-lease-nonadmitted-render");''')
    s=once(s,'   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}','''   // Native recovery is already authoritative. Do not spend another costly
   // GPU frame or attempt to renew a held lease; take the existing safe handoff.
   if(s?.paused===true&&s.native_viewport_recovery?.profile==="r268-viewport-safe-title-recovery-v1"&&s.native_viewport_recovery.hold===true){restore("actual-native-recovery-already-held");return;}
   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}''')
    # Record fault stage, actual render completion, and exact lease result.
    # The existing first sync and genuine native frame paths are unchanged.
    s=once(s,'latest=scene.sync(s,now);const r14Scene=performance.now();','latest=scene.sync(s,now);const r14Scene=performance.now();r28LastRender={kind:"native",session:s.session,sequence:s.sequence,tick:s.tick,wall:r14Scene,durationMs:r14Scene-r14Start,status:latest?.status??null};')
    s=once(s,'onEvidence({kind:"actual-compatibility-webgl2-sync-fault",error:String(e)});restore("actual-compatibility-webgl2-sync-fault");','onEvidence({kind:"actual-compatibility-webgl2-sync-fault",error:String(e),actualR28State:r28State()});restore("actual-compatibility-webgl2-sync-fault");')
    s=once(s,'const frame=scene.frame?.(now);lastFrame=now;renewDraw(s);if(frame?.actual_render_frame===true){r25Pacer.draw(r25FrameStart,performance.now(),"animation");r25ActualDraw=true;}}catch(e){','''const frame=scene.frame?.(now);lastFrame=now;if(frame?.actual_render_frame===true){
    const end=performance.now();r28LastRender={kind:"animation",session:s.session,sequence:s.sequence,tick:s.tick,wall:end,durationMs:end-r25FrameStart,status:latest?.status??null};
    renewDraw(s);r25Pacer.draw(r25FrameStart,performance.now(),"animation");r25ActualDraw=true;
   }}catch(e){''')
    s=once(s,'onEvidence({kind:"actual-compatibility-webgl2-frame-fault",error:String(e)});restore("actual-compatibility-webgl2-frame-fault");','onEvidence({kind:"actual-compatibility-webgl2-frame-fault",error:String(e),actualR28State:r28State()});restore("actual-compatibility-webgl2-frame-fault");')
    s=once(s,'get safeRecoveryEvidence(){return safeRecoveryEvidence?structuredClone(safeRecoveryEvidence):null;},','get safeRecoveryEvidence(){return safeRecoveryEvidence?structuredClone(safeRecoveryEvidence):null;},get renderDiagnostics(){return {fault:r28Fault,lastLease:r28LastLease,lastRender:r28LastRender};},')
    return s

def transform_launch(s):
    return once(s,'safeRecoveryEvidence:game?.safeRecoveryEvidence??null,','safeRecoveryEvidence:game?.safeRecoveryEvidence??null,actualR28RenderDiagnostics:game?.renderDiagnostics??null,')

def overlay(p):
    p=Path(p)
    return {
      "runtime/compatibility-r28-caster-bounds.mjs":BOUNDS.encode(),
      "runtime/compatibility-daylight-r28.mjs":daylight((p/"runtime/compatibility-daylight-r25.mjs").read_text()).encode(),
      "runtime/compatibility-r28-presentation-pacer.mjs":pacer((p/"runtime/compatibility-r25-presentation-pacer.mjs").read_text()).encode()
    }
