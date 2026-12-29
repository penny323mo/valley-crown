"""R20 trusted two-pointer native camera: coalesced samples and anchored pinch.
Does not synthesize input, change camera renderer or introduce game state."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R20 camera exact anchor: '+a[:100]+' count='+str(s.count(a)))
 return s.replace(a,b,1)

def transform_console(s):
 s=once(s,'import {createNativeMarchReadback,paintMarchReadback} from "./compatibility-native-march-r19.mjs";','import {createNativeMarchReadback,paintMarchReadback} from "./compatibility-native-march-r19.mjs";\nimport {pairedCameraSample,nativePinchStep} from "./compatibility-native-camera-r20.mjs";')
 s=once(s,'gestureSession=null,multi=false,pinch=null;const active=new Map();','gestureSession=null,multi=false,pinch=null,pinchAborted=false,pinchFrame=null;const active=new Map();')
 s=once(s,'function resetGesture(){worldFeedback.cancel();active.clear();gestureSession=null;multi=false;pinch=null;boxPreview.hide();}','function resetGesture(){worldFeedback.cancel();active.clear();gestureSession=null;multi=false;pinch=null;pinchAborted=false;cancelPinchFrame();boxPreview.hide();}')
 s=once(s,'function point(e){return logical(client.snapshot.view,canvas.getBoundingClientRect(),e.clientX,e.clientY);}','''function point(e){return logical(client.snapshot.view,canvas.getBoundingClientRect(),e.clientX,e.clientY);}
 // Pair pointer updates on one rendering frame. DOM pointermove events are
 // delivered individually, so calculating at every event invents half-motion
 // zoom/pan even for a user's equal-width two-finger translation.
 function cancelPinchFrame(){if(pinchFrame!==null){cancelAnimationFrame(pinchFrame);pinchFrame=null;}}
 function pinchPair(){
  if(active.size!==2||pinchAborted||!sameGesture())return null;
  const v=client.snapshot.view;
  return pairedCameraSample([...active.values()],v,p=>blockedWorld(p));
 }
 function abortPinch(){pinchAborted=true;pinch=null;cancelPinchFrame();}
 function flushPinch(){
  cancelPinchFrame();
  if(!pinch||pinchAborted||!multi)return;
  const next=pinchPair();if(!next){abortPinch();return;}
  const state=client.snapshot,step=nativePinchStep(state.view,pinch,next);
  if(!step)return;
  const rid=client.camera(step.pan,step.zoom);
  onGesture({type:"pinch-pan",request_id:rid,session:state.session,source_sequence:state.sequence,source_size:state.view.orthographic_size,pan:step.pan,zoom:step.zoom,from_center:pinch.center,to_center:next.center,from_span:pinch.span,to_span:next.span,r20_frame_paired:true,native_only:true});
  pinch=next;
 }
 function queuePinch(){if(pinchFrame===null&&pinch&&!pinchAborted)pinchFrame=requestAnimationFrame(()=>run(()=>{pinchFrame=null;flushPinch();}));}''')
 s=once(s,'boxing:false,outside:false,actorIntent,groundIntent});','boxing:false,outside:false,kind:e.pointerType,actorIntent,groundIntent});')
 s=once(s,'const [a,b]=[...active.values()].map(q=>q.p);pinch=active.size===2?{c:[(a[0]+b[0])/2,(a[1]+b[1])/2],d:Math.hypot(a[0]-b[0],a[1]-b[1])}:null;','cancelPinchFrame();if(active.size!==2)abortPinch();else {pinch=pinchPair();if(!pinch)abortPinch();}')
 s=once(s,'''  if(active.size!==2)return;const [a,b]=[...active.values()].map(q=>q.p),center=[(a[0]+b[0])/2,(a[1]+b[1])/2],d=Math.hypot(a[0]-b[0],a[1]-b[1]);
  if(pinch&&pinch.d>1&&d>1){const pan=pinch.c.map((n,i)=>n-center[i]),zoom=Math.max(.5,Math.min(2,pinch.d/d));if(Math.hypot(...pan)>=1||Math.abs(zoom-1)>=.015){const rid=client.camera(pan,zoom);onGesture({type:"pinch-pan",request_id:rid,pan,zoom});pinch={c:center,d};}}else pinch={c:center,d};}));''','''  if(active.size!==2)return;
  if(!pinchPair()){abortPinch();return;}queuePinch();}));''')
 s=once(s,'const inside=pointInside(canvas,e),valid=sameGesture(),p=inside&&valid?point(e):null,xy=[e.clientX,e.clientY];active.delete(e.pointerId);boxPreview.hide();','const inside=pointInside(canvas,e),valid=sameGesture(),p=inside&&valid?point(e):null,xy=[e.clientX,e.clientY];if(multi&&active.size===2){if(valid&&inside&&p){q.p=p;q.outside=false;flushPinch();}else abortPinch();}cancelPinchFrame();active.delete(e.pointerId);boxPreview.hide();')
 return s

CAMERA=r'''/** Exact physical paired-sample camera adapter, no bridge or game mutation.
 * Consumed only by trusted canvas event handlers. Native applies clamp, zoom
 * then pan_pixels. One render-frame batch prevents per-finger event artifacts.
 */
const number=Number.isFinite,point=p=>Array.isArray(p)&&p.length===2&&p.every(number);
const clamp=(x,l,h)=>Math.min(h,Math.max(l,x));
const inside=(p,r)=>point(p)&&p[0]>=r[0]&&p[1]>=r[1]&&p[0]<r[0]+r[2]&&p[1]<r[1]+r[3];
const rect=r=>Array.isArray(r)&&r.length===4&&r.every(number)&&r[2]>0&&r[3]>0;
export function pairedCameraSample(rows,view,blocked){
 const r=view?.logical_rect;
 if(!Array.isArray(rows)||rows.length!==2||!rect(r)||typeof blocked!=="function")return null;
 if(rows.some(q=>q.kind!=="touch"||q.outside||!inside(q.a,r)||!inside(q.p,r)||blocked(q.a)||blocked(q.p)))return null;
 const [a,b]=rows.map(q=>q.p);
 const span=Math.hypot(a[0]-b[0],a[1]-b[1]);
 if(span<2||!number(span))return null;
 return {center:[(a[0]+b[0])/2,(a[1]+b[1])/2],span};
}
export function nativePinchStep(view,from,to){
 const r=view?.logical_rect,size=view?.orthographic_size;
 if(!rect(r)||!number(size)||size<12-1e-5||size>145+1e-5||!from||!to||!inside(from.center,r)||!inside(to.center,r)||!number(from.span)||!number(to.span)||from.span<2||to.span<2)return null;
 let desired=clamp(from.span/to.span,.5,2);
 // Slight width noise in an otherwise steady translation is not zoom intent.
 // Ignore only this sample's width error. With no pan the original baseline
 // is retained, so a small intentional pure pinch accumulates.
 if(Math.abs(desired-1)<.015)desired=1;
 const zoom=clamp(size*desired,12,145)/size;
 const mid=[r[0]+r[2]/2,r[1]+r[3]/2];
 // Camera's pan_pixels runs AFTER size scaling. In logical pixels, preserve
 // the actual ground anchor under the old midpoint at the new midpoint.
 // At zoom==1 this becomes old centroid minus new centroid exactly.
 const raw=from.center.map((p,i)=>(p-mid[i])/zoom-(to.center[i]-mid[i]));
 const pan=raw.map((p,i)=>clamp(p,-r[i+2],r[i+2]));
 if(!pan.every(number)||!number(zoom)||zoom<.5-1e-7||zoom>2+1e-7)return null;
 if(Math.hypot(...pan)<1&&Math.abs(zoom-1)<1e-5)return null;
 return {pan,zoom:clamp(zoom,.5,2)};
}
'''
def overlay(p):
 return {'runtime/compatibility-native-camera-r20.mjs':CAMERA.encode()}
