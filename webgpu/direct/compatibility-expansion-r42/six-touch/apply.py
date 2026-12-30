#!/usr/bin/env python3
"""Compose isolated R42 touch handoff with already-composed R42 six scene.
Usage: apply.py SCENE_R42 HOST_R41 INTERACTION_R41 OUT_DIR.
Exact anchors fail closed; only changes input handoff, not art/fit.
"""
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('scene',type=Path);p.add_argument('host',type=Path);p.add_argument('interaction',type=Path);p.add_argument('outdir',type=Path);args=p.parse_args()
def rep(s,old,new):
    assert s.count(old)==1, f'anchor expected once: {old[:180]}'
    return s.replace(old,new)
s=args.scene.read_text()
s=rep(s," let pump;\n const stockFitCache=",""" let pump;
 // A small attempt-owned input projection, never the full diagnostic receipt.
 // It is committed only by the exact-latest pump's presented phase after
 // synchronous draw and its post-draw current-packet check both succeed.
 let inputProjection=Object.freeze({actualFrame:false,invalidated:'waiting-snapshot'}),drawBeganAt=null;
 const commitProjection=state=>{
  const q=receipt,stamp=state.rendered;
  if(!q.actualFrame||!stamp||q.session!==stamp.session||q.sequence!==stamp.sequence||q.tick!==stamp.tick)throw Error('exact input projection stamp');
  const v=q.actualCamera;
  const actualCamera=Object.freeze({logical_rect:Object.freeze(v.logical_rect.slice()),position:Object.freeze(v.position.slice()),basis:Object.freeze(v.basis.map(row=>Object.freeze(row.slice()))),orthographic_size:v.orthographic_size,keep_aspect:v.keep_aspect,near:v.near,far:v.far});
  inputProjection=Object.freeze({actualFrame:true,session:q.session,sequence:q.sequence,tick:q.tick,actualCamera,rendered:Object.freeze(q.rendered.map(row=>Object.freeze({id:row.id}))),missingCount:q.missing.length,drawBeganAt,drawCommittedAt:performance.now()});
 };
 const stockFitCache=""")
s=rep(s,"function invalidate(reason){canvas.style.visibility='hidden';const fault=receipt.error;","function invalidate(reason){inputProjection=Object.freeze({actualFrame:false,invalidated:reason,...(receipt.error?{error:receipt.error}:{})});canvas.style.visibility='hidden';const fault=receipt.error;")
s=rep(s,"pump=createSixWorkPump({draw,invalidate,onPhase(state){phase(state.stage,{pump:state,assetPool:pool.read()})},onFault(fault){receipt={...receipt,status:'HOLD_R40_SIX_DRAW_FAULT',actualFrame:false,error:fault.message};}});",
"""pump=createSixWorkPump({draw,invalidate,onPhase(state){
  if(state.stage==='draw')drawBeganAt=performance.now();
  if(state.stage==='presented'){
   try{commitProjection(state)}catch(e){inputProjection=Object.freeze({actualFrame:false,error:String(e),invalidated:'projection-commit-fault'});}
  }
  phase(state.stage,{pump:state,assetPool:pool.read()});
 },onFault(fault){inputProjection=Object.freeze({actualFrame:false,error:fault.message,invalidated:'draw-fault'});receipt={...receipt,status:'HOLD_R40_SIX_DRAW_FAULT',actualFrame:false,error:fault.message};}});""")
s=rep(s,"   read(){return structuredClone({...receipt,diagnostics:{","""   readInputProjection(){
    const gl=renderer.backend.gl??renderer.backend.context;
    return disposed||gl.isContextLost()?Object.freeze({actualFrame:false,error:'WebGL2 context unavailable',invalidated:'context-lost-or-disposed'}):inputProjection;
   },
   read(){return structuredClone({...receipt,diagnostics:{""")
h=args.host.read_text()
h=h.replace('compatibility-six-scene-r41.mjs','compatibility-six-scene-r42.mjs').replace('compatibility-six-interaction-r41.mjs','compatibility-six-interaction-r42.mjs')
h=rep(h,"const a=attempt;return a?.shown&&!a.fault?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,r:a.renderer,at:lastPacketAt,surface:inputSurface}:null;",
"""const a=attempt;return a?.shown&&!a.fault?{epoch:a.epoch,startingSession:a.startingNative.session,canvas:a.canvas,a:last,r:readProjection(a),hostCached:a.renderer?{session:a.renderer.session,sequence:a.renderer.sequence,tick:a.renderer.tick,actualFrame:a.renderer.actualFrame}:null,at:lastPacketAt,surface:inputSurface}:null;""")
h=rep(h,"interaction.observe();const i=interaction.read();","interaction.observe();const i=interaction.uiState();")
h=rep(h," function archive(a){",""" function readProjection(a){
  if(!a?.scene)return null;
  try{return a.scene.readInputProjection()}
  catch(e){a.fault='scene.readInputProjection: '+strError(e);if(owned(a)){lastPreviewFault=a.fault;phase(a,'scene_error');}return null;}
 }
 function archive(a){""")
h=rep(h," function updateRenderer(a){\n  if(!owned(a)||!a.scene)return;\n  const r=readRenderer(a);",
""" function updateRenderer(a,{diagnostics=false}={}){
  if(!owned(a)||!a.scene)return;
  // The full rendered asset/fit receipt is read only on explicit debug read
  // and archival, not every RAF or native packet.
  const r=readProjection(a);
  if(diagnostics)readRenderer(a);""")
h=rep(h,"(r.missing?.length??0)","(r.missingCount??0)")
h=rep(h,"const onPhase=p=>{if(!owned(a)||!p||typeof p.stage!=='string')return;a.scenePhase=copy(p);if(!a.fault)phase(a,'scene:'+p.stage,p);};","const onPhase=p=>{if(!owned(a)||!p||typeof p.stage!=='string')return;a.scenePhase=copy(p);if(!a.fault)phase(a,'scene:'+p.stage,p);if(p.stage==='presented'||p.stage==='draw-fault')updateRenderer(a);};")
h=rep(h,"let a=attempt;if(a?.scene)updateRenderer(a);","let a=attempt;if(a?.scene)updateRenderer(a,{diagnostics:true});")
i=args.interaction.read_text()
start=i.index("function fresh(ctx,t){");stop=i.index("function toLogical(ctx,client){")
i=i[:start]+"""// Named predicates on the same current projection consumed by the gesture.
 // Native packet receipt (at) remains the only freshness clock.
function freshnessFailure(ctx,t){
 const {a,surface,r,canvas,at,epoch,armed}=ctx??{};
 if(!ctx)return 'no-owned-context';
 if(!armed)return 'not-armed';
 if(!canvas?.isConnected)return 'canvas-disconnected';
 if(!Number.isSafeInteger(epoch))return 'epoch-invalid';
 if(!a?.active)return 'native-inactive';
 if(!a.native?.input_allowed)return 'native-input-disallowed';
 if(a.native.paused)return 'native-paused';
 if(a.native.winner>=0)return 'native-winner';
 if(r?.error)return 'projection-fault';
 if(!r?.actualFrame)return 'projection-uncommitted';
 if(canvas.style.visibility!=='visible')return 'canvas-hidden';
 if(!match(a,r))return 'projection-stamp-mismatch';
 if(!match(a,surface))return 'native-surface-stamp-mismatch';
 if(surface.pending)return 'native-pending';
 if(surface.rally)return 'native-rally';
 if(!Number.isFinite(at)||t-at<0)return 'packet-clock-invalid';
 if(t-at>MAX_AGE)return 'packet-expired';
 if(!r.actualCamera||cameraKey(a.view)!==cameraKey(r.actualCamera))return 'camera-mismatch';
 const box=canvas.getBoundingClientRect(),[, ,w,h]=a.view.logical_rect;
 if(!(box.width>0&&box.height>0&&Math.abs(box.width/box.height-w/h)<.02))return 'canvas-aspect-mismatch';
 return null;
}
const fresh=(ctx,t)=>freshnessFailure(ctx,t)===null;
const stamp=x=>x?{session:x.session??null,sequence:x.sequence??null,tick:x.tick??null}:null;
""" + i[stop:]
i=rep(i," const counts={sent:0,accepted:0,rejected:0,blocked:0,unknown:0};",""" const counts={sent:0,accepted:0,rejected:0,blocked:0,unknown:0};
 const pointerTrace=[];
 function witness(event,e,c,t,predicate){
  const a=c?.a,r=c?.r,h=c?.hostCached;
  pointerTrace.push({event,pointerId:e.pointerId,at:t,epoch:c?.epoch??null,enabled,pending:!!pending,predicate,
   native:stamp(a),projection:stamp(r),hostCached:stamp(h),hostCachedFrame:h?.actualFrame??null,
   packetReceivedAt:Number.isFinite(c?.at)?c.at:null,packetAgeMs:Number.isFinite(c?.at)?t-c.at:null,drawBeganAt:r?.drawBeganAt??null,drawCommittedAt:r?.drawCommittedAt??null,
   projectionFrame:r?.actualFrame??false,projectionInvalidated:r?.invalidated??null,
   cameraMatches:!!(a?.view&&r?.actualCamera&&cameraKey(a.view)===cameraKey(r.actualCamera)),
   inputAllowed:a?.native?.input_allowed??null,nativePaused:a?.native?.paused??null,nativePending:!!c?.surface?.pending,nativeRally:!!c?.surface?.rally,canvasVisible:c?.canvas?.style?.visibility==='visible'});
  if(pointerTrace.length>24)pointerTrace.shift();
 }
 const eventFailure=(c,t)=>!getCallback()?'native-callback-missing':pending?'request-pending':freshnessFailure(c,t);""")
i=rep(i,"  if(!ready()||pending)return deny('not ready or pending');\n  const c=ctx(),p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p))return deny('native UI exclusion');",
"""  const c=ctx(),t=now(),failure=eventFailure(c,t);
  if(failure){witness('pointerdown',e,c,t,failure);return deny(failure);}
  const p=toLogical(c,[e.clientX,e.clientY]);if(blocked(c,p)){witness('pointerdown',e,c,t,'native-ui-exclusion');return deny('native UI exclusion');}
  witness('pointerdown',e,c,t,'exact-current');""")
i=rep(i,"  const c=ctx(),g=gesture;if(!c||!ready()||pending||g.epoch!==c.epoch||g.session!==c.a.session||g.camera!==cameraKey(c.a.view)||now()-g.at>MAX_GESTURE){release();return deny('release not exact current');}",
"""  const c=ctx(),g=gesture,t=now(),failure=eventFailure(c,t)??(g.epoch!==c.epoch?'gesture-epoch-changed':g.session!==c.a.session?'gesture-session-changed':g.camera!==cameraKey(c.a.view)?'gesture-camera-changed':t-g.at>MAX_GESTURE?'gesture-expired':null);
  witness('pointerup',e,c,t,failure??'exact-current');
  if(failure){release();return deny(failure);}""")
i=rep(i,"lastRequest={...copy(pending),type:rest.type,","lastRequest={...copy(pending),camera:copy(c.a.view),projection:stamp(c.r),packetReceivedAt:c.at,packetAgeMs:now()-c.at,drawBeganAt:c.r.drawBeganAt??null,drawCommittedAt:c.r.drawCommittedAt??null,type:rest.type,")
i=rep(i,"return {bind,unbind,close,toggle,observe,acknowledge,read(){","return {bind,unbind,close,toggle,observe,acknowledge,uiState(){return{enabled,available:available(),ready:ready()}},read(){")
i=rep(i,"lastReply:copy(lastReply),nativeDrawLease:false","lastReply:copy(lastReply),pointerTrace:copy(pointerTrace),nativeDrawLease:false")
args.outdir.mkdir(parents=True,exist_ok=True)
for name,value in [('scene',s),('host',h),('interaction',i)]:
    (args.outdir/f'compatibility-six-{name}-r42.mjs').write_text(value)
