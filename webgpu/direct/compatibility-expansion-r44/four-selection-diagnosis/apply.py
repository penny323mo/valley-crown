"""R44 bounded real canvas input reason receipt, no new dispatch or looser gate."""
from pathlib import Path
def one(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R44 touch diagnosis anchor {a[:100]}: {s.count(a)}')
    return s.replace(a,b,1)
def transform_console(s):
    old=' function point(e){return logical(client.snapshot.view,canvas.getBoundingClientRect(),e.clientX,e.clientY);}'
    new=old+'''
 // Read-only bounded witness. Does not change gating, target, camera,
 // native request, pointer ownership or any actual game state.
 let r44TouchRows=[];
 function r44TouchDiagnostic(e,stage,reason,extra={}){
  if(!e?.isTrusted)return;
  try{
   const n=client.snapshot,d=snapshot,v={stage,reason,at_ms:performance.now(),event_stamp:Number.isFinite(e.timeStamp)?e.timeStamp:null,pointer_type:e.pointerType,pointer_id:e.pointerId,css:[e.clientX,e.clientY],live:n?{session:n.session,sequence:n.sequence,tick:n.tick,input_allowed:n.input_allowed}:null,shown:d?{session:d.session,sequence:d.sequence,tick:d.tick,input_allowed:d.input_allowed}:null,evidence:result?{session:result.session,sequence:result.sequence,status:result.status,missing:result.missing?.length??null}:null,...extra};
   if(n?.view&&d?.view){v.same_camera=sameVisibleCamera();v.logical=point(e);}
   if(stage==="down")r44TouchRows=[];
   r44TouchRows.push(v);r44TouchRows=r44TouchRows.slice(-6);host.dataset.r44TouchDiagnostic=JSON.stringify(r44TouchRows);
  }catch{/* diagnostic cannot interrupt native input */}
 }'''
    s=one(s,old,new)
    a='listen(canvas,"pointerdown",e=>run(()=>{if(!e.isTrusted||!available()||!pointInside(canvas,e))return;'
    s=one(s,a,'listen(canvas,"pointerdown",e=>run(()=>{if(!e.isTrusted)return;if(!available()||!pointInside(canvas,e)){r44TouchDiagnostic(e,"down","unavailable_or_outside",{available:available(),inside:pointInside(canvas,e)});return;}r44TouchDiagnostic(e,"down","admitted");')
    a='listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted||!q)return;'
    s=one(s,a,'listen(canvas,"pointerup",e=>run(()=>{const q=active.get(e.pointerId);if(!e.isTrusted)return;if(!q){r44TouchDiagnostic(e,"up","no_active_pointer");return;}r44TouchDiagnostic(e,"up","active_pointer",{actor_intent:q.actorIntent?.id??null,actor_intent_sequence:q.actorIntent?.sequence??null,historical:!!q.actorIntent?.historical,multi,boxing:q.boxing});')
    for a,b in [
        ('if(!valid||!sameVisibleCamera()){worldFeedback.reject(null,"戰場畫面已更新','if(!valid||!sameVisibleCamera()){r44TouchDiagnostic(e,"reject","same_gesture_or_camera",{same_gesture:valid});worldFeedback.reject(null,"戰場畫面已更新'),
        ('else if(!inside){worldFeedback.reject(null,"手指已移出','else if(!inside){r44TouchDiagnostic(e,"reject","outside_canvas");worldFeedback.reject(null,"手指已移出'),
        ('if(blockedWorld(p)||blockedWorld(q.a)){worldFeedback.reject(xy,','if(blockedWorld(p)||blockedWorld(q.a)){r44TouchDiagnostic(e,"reject","native_control_exclusion",{down_logical:q.a,up_logical:p});worldFeedback.reject(xy,'),
        ('else if(dragged&&Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])<14){worldFeedback.reject(xy,','else if(dragged&&Math.hypot(e.clientX-q.css[0],e.clientY-q.css[1])<14){r44TouchDiagnostic(e,"reject","small_drag");worldFeedback.reject(xy,'),
        ('if(target.at){const state=client.snapshot;const rid=client.worldTap(target.at);','if(target.at){const state=client.snapshot;const rid=client.worldTap(target.at);r44TouchDiagnostic(e,"sent","native_world_tap",{request_id:rid,raw_at:p,routed_at:target.at,corrected:target.corrected===true});'),
        ('}else{worldFeedback.reject(xy,q.hostileIntent?','}else{r44TouchDiagnostic(e,"reject","contextual_resolution",{resolver_reason:target.reason??null,actor_intent:q.actorIntent?.id??null,actor_intent_sequence:q.actorIntent?.sequence??null,actor_intent_tick:q.actorIntent?.tick??null});worldFeedback.reject(xy,q.hostileIntent?')]:
        s=one(s,a,b)
    return s
