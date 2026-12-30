"""R44 raw native rally point + neutral targeting UI; independent four-player lane."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE_CONSOLE="c626d0a523f4c156e218d9aaa620764ce6f663c0a12e63b104d9d6aa3b0e96f8"
BASE_TOUCH_INTENT="e6f31f2b4bdc3219a45d6a98fd1ebd2bd6298882577f544fbb4d046b52c4db49"
def one(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R44 rally anchor {a[:100]!r}: {s.count(a)}")
    return s.replace(a,b,1)
def transform_console(s):
    s=one(s,'import {mountWorkerSwitch,switchWorkerTarget} from "./compatibility-worker-switch-r43.mjs";','import {mountWorkerSwitch,switchWorkerTarget} from "./compatibility-worker-switch-r43.mjs";\nimport {mountRallyTarget,rallyTap,rallyArmed} from "./compatibility-rally-target-r44.mjs";')
    s=one(s,'const commandDesk=mountNativeCommandDesk({host,msg});','const rallyTarget=mountRallyTarget({host,canvas,statusRail:msg,svg,onReceipt:onGesture});\n const commandDesk=mountNativeCommandDesk({host,msg});')
    s=one(s,'function resetGesture(){touchSiteOutline.hide();','function resetGesture(){rallyTarget.cancelTouch();touchSiteOutline.hide();')
    s=one(s,'const p=point(e),actorIntent=active.size===0','const p=point(e),rallyAtDown=rallyArmed(snapshot,client.snapshot),rallyIntent=active.size===0&&rallyAtDown?rallyTap(snapshot,client.snapshot,result,p):null,actorIntent=!rallyAtDown&&active.size===0')
    for a in ['hostileIntent=active.size===0','groundIntent=active.size===0','ironIntent=active.size===0']:
        s=one(s,a,a.replace('=active','=!rallyAtDown&&active'))
    s=one(s,'active.set(e.pointerId,{ironIntent,a:p,p,','active.set(e.pointerId,{rallyAtDown,rallyIntent,ironIntent,a:p,p,')
    s=one(s,'if(active.size===1&&!multi&&!client.snapshot.hud.pending&&!blockedWorld(p))worldFeedback.mark','if(active.size===1&&!multi&&rallyIntent&&!blockedWorld(p)&&!rallyTarget.waiting())rallyTarget.touch(rallyIntent,[e.clientX,e.clientY]);if(active.size===1&&!multi&&!rallyAtDown&&!client.snapshot.hud.pending&&!blockedWorld(p))worldFeedback.mark')
    s=one(s,'if(active.size>=2){touchSiteOutline.hide();','if(active.size>=2){rallyTarget.cancelTouch();touchSiteOutline.hide();')
    s=one(s,'if(q.boxing){worldFeedback.cancel();','if(q.boxing){rallyTarget.cancelTouch();worldFeedback.cancel();')
    s=one(s,'}else {boxPreview.hide();boxContacts.hide();if(!q.outside&&client.snapshot.hud.pending','}else {boxPreview.hide();boxContacts.hide();if(q.rallyIntent&&!q.outside&&sameVisibleCamera()&&!blockedWorld(q.p)){const t=rallyTap(snapshot,client.snapshot,result,q.p,q.rallyIntent);if(t)rallyTarget.touch(t,q.endCss);else rallyTarget.cancelTouch();}else rallyTarget.cancelTouch();if(!q.outside&&client.snapshot.hud.pending')
    s=one(s,'active.delete(e.pointerId);touchSiteOutline.hide();','active.delete(e.pointerId);rallyTarget.cancelTouch();touchSiteOutline.hide();')
    s=one(s,'else if(!q.hostileIntent&&placement?.scope(client.snapshot)){','''else if(q.rallyAtDown||rallyArmed(snapshot,client.snapshot)){
      const state=client.snapshot,t=q.rallyIntent&&!rallyTarget.waiting()?rallyTap(snapshot,state,result,p,q.rallyIntent):null;
      if(!t||blockedWorld(t.at)||state.session!==t.session||state.sequence!==t.sequence||state.tick!==t.tick||document.elementFromPoint(...xy)!==canvas){worldFeedback.reject(xy,"集合點狀態已變更 · 未有送出指令");}
      else {clearMarchAndGroup();worldFeedback.clear();const rid=client.worldTap(t.at);if(rallyTarget.sent(rid,t,xy))onGesture({type:"r44-native-rally-target",...t,request_id:rid,source_sequence:t.sequence,native_world_tap_only:true,coordinate_corrected:false});else worldFeedback.reject(xy,"未能確認集合點指令已送出");}
     }else if(!q.hostileIntent&&placement?.scope(client.snapshot)){''')
    s=one(s,'r31FieldHUD.sync(s.hud.status,contextHint(s,!!placement?.scope(s)));','r31FieldHUD.sync(s.hud.status,contextHint(s,!!placement?.scope(s)));rallyTarget.sync(s,client.snapshot,r,renderReady());')
    s=one(s,'if(!s?.active){resourceOrders.hide();','if(!s?.active){rallyTarget.hide();resourceOrders.hide();')
    s=one(s,'return {host,canvas,sync,reply(p){stockLocator.reply(p);','return {host,canvas,sync,reply(p){if(rallyTarget.reply(p))return;stockLocator.reply(p);')
    s=one(s,'hide(){resourceOrders.hide();','hide(){rallyTarget.hide();resourceOrders.hide();')
    s=one(s,'dispose(){stockLocator.dispose();','dispose(){rallyTarget.dispose();stockLocator.dispose();')
    return s
def overlay(src):
    root=Path(src)
    for p,sha in [('runtime/compatibility-expansion-r43-console.mjs',BASE_CONSOLE),('runtime/compatibility-touch-intent.mjs',BASE_TOUCH_INTENT)]:
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=sha:raise ValueError("R44 rally exact base pin "+p)
    return {'runtime/compatibility-rally-target-r44.mjs':(HERE/'compatibility-rally-target-r44.mjs').read_bytes()}
