"""R43 selection-only worker switching, independent of resource/perf lanes."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
def one(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R43 worker switch anchor {a[:90]}: {s.count(a)}')
    return s.replace(a,b,1)
def transform_console(s):
    s=one(s,'import {mountQuickWorker} from "./compatibility-quick-worker-r28.mjs";',
          'import {mountQuickWorker} from "./compatibility-quick-worker-r28.mjs";\nimport {mountWorkerSwitch,switchWorkerTarget} from "./compatibility-worker-switch-r43.mjs";')
    a=' let r38Detach=null;'
    b=''' let r38Detach=null;
 const canSwitchWorker=()=>available()&&sameVisibleCamera()&&!active.size&&!multi&&!nativeTouch&&!r38Detach&&!host.querySelector('[aria-modal="true"]:not([hidden])')&&!host.querySelector('.vc-economy-toggle[aria-expanded="true"]');
 const workerSwitch=mountWorkerSwitch({host,mapbox,canvas,getShown:()=>snapshot,getLive:()=>client.snapshot,getEvidence:()=>result,getMetrics:nativeBoxMetrics,ready:canSwitchWorker,onPick(q){let rid=null;run(()=>{
  if(!canSwitchWorker())return;
  const state=client.snapshot,target=switchWorkerTarget(snapshot,state,result,canvas.getBoundingClientRect(),xy=>document.elementFromPoint(...xy)===canvas,nativeBoxMetrics(),q);
  if(!target||target.id!==q.id||target.session!==q.session||target.sequence!==state.sequence||target.tick!==state.tick||blockedWorld(target.a)||blockedWorld(target.b)){worldFeedback.reject(null,"戰場已更新 · 未換選村民");return;}
  const prospective=previewGroup(snapshot,result,target.a,target.b);
  if(!prospective.ready||prospective.ids.length!==1||prospective.ids[0]!==target.id){worldFeedback.reject(null,"未能核實選取範圍");return;}
  resetGesture();clearMarchAndGroup();rid=client.worldBox(target.a,target.b);
  if(!Number.isSafeInteger(rid)||rid<=0)return;
  worldFeedback.sent(rid,state,{type:"box",xy:target.xy,prospective});
  onGesture({type:"r43-native-worker-switch",request_id:rid,session:target.session,sequence:target.sequence,tick:target.tick,actor:target.id,group_before:target.group_before,a:target.a,b:target.b,displayed_sequence:target.displayed_sequence,idle:target.idle,mode:target.mode,native_box_only:true,assignment_issued:false});
 });return rid;},onReceipt:onGesture});
'''
    s=one(s,a,b)
    a='quickWorker.hide();quickFacility.hide();'
    if s.count(a)!=2:raise ValueError('R43 exact two disposal/hide contexts')
    s=s.replace(a,a+'workerSwitch.hide();')
    s=one(s,'quickWorker.sync(s,renderReady());quickFacility.sync(s,r,renderReady());','quickWorker.sync(s,renderReady());quickFacility.sync(s,r,renderReady());workerSwitch.sync(s,renderReady());')
    s=one(s,'quickFacility.reply(p);marchReadback.reply','quickFacility.reply(p);workerSwitch.reply(p);marchReadback.reply')
    s=one(s,'quickWorker.dispose();quickFacility.dispose();','quickWorker.dispose();quickFacility.dispose();workerSwitch.dispose();')
    return s
def overlay(src):
    return {'runtime/compatibility-worker-switch-r43.mjs':(HERE/'compatibility-worker-switch-r43.mjs').read_bytes()}
