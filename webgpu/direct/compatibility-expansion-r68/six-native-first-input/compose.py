#!/usr/bin/env python3
"""Transform exact R66 native-first host/R53 interaction. No browser."""
from pathlib import Path
import argparse,hashlib
p=argparse.ArgumentParser();p.add_argument('runtime',type=Path);p.add_argument('output',type=Path);p.add_argument('--scene',default='compatibility-parallel-scene-r66-architecture.mjs',choices=['compatibility-parallel-scene-r66-architecture.mjs','compatibility-parallel-scene-r67-paid-plaster.mjs']);a=p.parse_args()
host=a.runtime/'compatibility-parallel-host-r66-landscape-architecture.mjs'
inter=a.runtime/'compatibility-parallel-interaction-r53.mjs'
assert hashlib.sha256(host.read_bytes()).hexdigest()=='86398fe30f193d859eeb8ae774f50c5f1726eeb84fc117f2a913094834beb143'
assert hashlib.sha256(inter.read_bytes()).hexdigest()=='d162f5a9a2948b5feedf044a79382ba96d0a2bd506357838abee688d246b08dc'
assert a.output.resolve()!=a.runtime.resolve()
a.output.mkdir(parents=True,exist_ok=True)
def replace(s,x,y):
 assert s.count(x)==1,(x[:90],s.count(x));return s.replace(x,y)
s=inter.read_text()
def rep(x,y):
 global s
 s=replace(s,x,y)
rep('function freshnessFailure(ctx,t){','function freshnessFailure(ctx,t,{allowHidden=false}={}){')
rep("if(!r?.actualFrame)return 'projection-uncommitted';\n if(canvas.style.visibility!=='visible')return 'canvas-hidden';","if(!r?.actualFrame||r.interactiveScope!==true)return 'projection-uncommitted';\n if(!allowHidden&&(canvas.style.visibility!=='visible'||canvas.style.pointerEvents!=='auto'))return 'canvas-hidden';")
rep('const fresh=(ctx,t)=>freshnessFailure(ctx,t)===null;','const fresh=(ctx,t,options)=>freshnessFailure(ctx,t,options)===null;')
rep("let enabled=false,armedEpoch=null,pending=null","let enabled=false,armedEpoch=null,openIntent=null,pending=null")
rep("function close(r='closed'){enabled=false;armedEpoch=null;","function close(r='closed'){enabled=false;armedEpoch=null;openIntent=null;")
lo=s.index(' function ctx(){');hi=s.index(' function down(e){',lo)
s=s[:lo]+''' // The genuine preview click is the only user intent. It is latched
 // synchronously before import/startup, but never arms a hidden/stale frame.
 const ownsIntent=c=>!!openIntent&&!!c&&c.epoch===openIntent.epoch&&c.startingSession===openIntent.session&&c.a?.session===openIntent.session&&c.canvas===openIntent.canvas;
 function ctx(){const c=getContext();return c?{...c,armed:enabled&&armedEpoch===c.epoch&&ownsIntent(c)}:null;}
 function requestOpen(e,{epoch,session,canvas:requestedCanvas,trigger}){
  if(!e?.isTrusted||e.currentTarget!==trigger||trigger?.id!=='vc-r46-parallel-preview'||requestedCanvas!==canvas||!canvas?.isConnected||!Number.isSafeInteger(epoch)||!Number.isSafeInteger(session)||session<=0||typeof getCallback()!=='function'||openIntent)return false;
  openIntent={epoch,session,canvas:requestedCanvas,requestedAt:now(),trustedPreviewOpen:true};reason='trusted preview open; waiting exact native frame';return true;
 }
 // Only structural freshness can make the host show its canvas; visibility
 // is intentionally excluded here to avoid the previous hide/ready cycle.
 // Actual arming and all physical gestures still require visible exact canvas.
 function canPresent(){const c=getContext();return ownsIntent(c)&&typeof getCallback()==='function'&&fresh({...c,armed:true},now(),{allowHidden:true});}
 function available(){const c=getContext();return ownsIntent(c)&&fresh({...c,armed:true},now())&&typeof getCallback()==='function';}
 function ready(){return enabled&&!pending&&available()&&fresh(ctx(),now());}
 function suspend(r){enabled=false;armedEpoch=null;release();if(!pending)reason=r;}
'''+s[hi:]
rep("const c=ctx();if(!c||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera or ownership changed');}","const c=ctx();if(!c||!fresh(c,now())||gesture.epoch!==c.epoch||cameraKey(c.a.view)!==gesture.camera){release();return deny('camera, current projection or ownership changed');}")
lo=s.index(' function observe(){');hi=s.index(' return {bind,unbind,close,toggle,observe',lo)
s=s[:lo]+''' function observe(){
  if(!openIntent)return;
  const c=getContext(),t=now();
  // Even in native fallback, an outstanding exact request expires once,
  // revoking its intent. Never retry or re-dispatch on a later frame.
  if(pending&&t-pending.sentAt>ACK_MS){close('ack timeout');return;}
  if(!c){suspend('waiting exact attempt projection');return;}
  if(!ownsIntent(c)||!c.a?.active||c.a.native.winner>=0||typeof getCallback()!=='function'){close('native attempt/session no longer owned');return;}
  const failure=freshnessFailure({...c,armed:true},t);
  if(failure){suspend('native fallback: '+failure);return;}
  const first=!enabled;enabled=true;armedEpoch=c.epoch;
  if(first&&!pending)reason='armed by trusted preview open on exact current frame';
  const current=ctx();recordCameraFrame(current,t);
  if(gesture&&t-gesture.at>MAX_GESTURE)release();
 }
'''+s[hi:]
rep('return {bind,unbind,close,toggle,observe,acknowledge,pressHUD,','return {bind,unbind,close,requestOpen,canPresent,observe,acknowledge,pressHUD,')
rep("read(){return{enabled,available:available(),ready:ready(),armedEpoch,pending:","read(){return{enabled,available:available(),ready:ready(),armedEpoch,previewOpenIntent:openIntent?{epoch:openIntent.epoch,session:openIntent.session,requestedAt:openIntent.requestedAt,trustedPreviewOpen:true,armedCurrentFrame:enabled&&available(),suspended:!enabled||!available()}:null,pending:")
(a.output/'compatibility-parallel-interaction-r68-native-first.mjs').write_text(s)
s=host.read_text()
rep("./compatibility-parallel-interaction-r53.mjs","./compatibility-parallel-interaction-r68-native-first.mjs")
if a.scene!='compatibility-parallel-scene-r66-architecture.mjs':rep("./compatibility-parallel-scene-r66-architecture.mjs","./"+a.scene)
rep('inputSurface=null,inputToggle=null,inputNote=null','inputSurface=null,inputNote=null')
lo=s.index(' function inputUI(){');hi=s.index(' const owned=',lo)
s=s[:lo]+''' function inputUI(){
  // Scene render and native current packet must agree before showing or
  // letting the Three canvas intercept touch. Hidden overlay is inert.
  const canvas=attempt?.canvas;
  const mayShow=!!(attempt?.shown&&!attempt.fault&&interaction.canPresent());
  if(canvas){canvas.style.visibility=mayShow?'visible':'hidden';canvas.style.pointerEvents=mayShow?'auto':'none';}
  interaction.observe();const i=interaction.uiState();
  const shown=mayShow&&i.available&&i.enabled;
  if(canvas&&!shown){canvas.style.visibility='hidden';canvas.style.pointerEvents='none';}
  if(inputNote){const h=interaction.hudState();inputNote.textContent=h.pending?'等待原生回應':h.reason==='no unambiguous eligible native action'?'目標不清楚・未發送指令':i.ready?'點選／框選・雙指移動':'等待原生畫面同步';inputNote.hidden=!shown;}
  if(hud){try{const h=interaction.hudState();if(shown&&last?.active){hud.element.style.visibility='visible';hud.update(last,inputSurface,h,h.lastReply);}else{hud.element.style.visibility='hidden';if(!attempt&&!hud.element.hidden)hud.clear();}}catch(e){hudFault=String(e);hud.dispose?.();hud.element.remove();hud=null;}}
 }
'''+s[hi:]
rep("if(r?.error){a.fault=String(r.error);lastPreviewFault=a.fault;phase(a,'scene_error',{error:a.fault});}","if(r?.error){a.fault=String(r.error);lastPreviewFault=a.fault;phase(a,'scene_error',{error:a.fault});interaction.close('scene projection fault');}")
rep("catch(e){a.fault='scene.sync: '+strError(e);lastPreviewFault=a.fault;phase(a,'scene_error');}","catch(e){a.fault='scene.sync: '+strError(e);lastPreviewFault=a.fault;phase(a,'scene_error');interaction.close('scene sync fault');inputUI();}")
rep("if(!s?.active||last?.session!==s.session)lastNativeHandoff=null;\n  last=s;","if(!s?.active||last?.session!==s.session)lastNativeHandoff=null;\n  if(attempt&&s?.active&&s.session!==attempt.startingNative.session)hide('native-session-changed');\n  last=s;")
rep("visibility:'hidden',pointerEvents:'auto',touchAction:'none'","visibility:'hidden',pointerEvents:'none',touchAction:'none'")
rep("attempt=a;watchLongTasks(a);","attempt=a;interaction.bind(canvas);if(!interaction.requestOpen(e,{epoch:a.epoch,session:a.startingNative.session,canvas,trigger:button})){finish(a,'trusted-preview-intent-rejected');return;}watchLongTasks(a);")
rep("a.scene=next;a.opening=false;a.shown=true;interaction.bind(a.canvas);","a.scene=next;a.opening=false;a.shown=true;")
lo=s.index("  inputToggle=doc.createElement");hi=s.index("  inputNote=doc.createElement",lo)
s=s[:lo]+s[hi:]
rep("progressiveNativeFirst:true,actualThreeInteractiveScope:","progressiveNativeFirst:true,trustedPreviewOpenDirectInput:true,actualThreeInteractiveScope:")
# No independent enable button; one intentional preview activation.
s=s.replace("3D 戰場預覽","進入 3D 戰局")
(a.output/'compatibility-parallel-host-r68-native-first.mjs').write_text(s)
print('R68 source composition',a.scene,a.output)
