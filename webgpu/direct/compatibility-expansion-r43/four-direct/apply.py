"""Isolated R43 exact direct ore pointer routing. Private source only."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE='211ff5c248a8078492833e3145f23542f6f40087784377dcec9048d6c6ec6b40'
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R43 direct iron anchor {a[:120]}: {s.count(a)}')
 return s.replace(a,b,1)
def transform_console(s):
 s=once(s,'from "./compatibility-resource-orders-r42.mjs";','from "./compatibility-resource-orders-r43.mjs";\nimport {captureDirectIron,resolveDirectIron} from "./compatibility-direct-iron-r43.mjs";')
 s=once(s,'premiumCurrent=false,placementPreview=false})','premiumCurrent=false,placementPreview=false,probeDirectIron=()=>null})')
 s=once(s,'active.set(e.pointerId,{a:p,p,css:','const ironIntent=active.size===0&&!actorIntent&&!hostileIntent&&!groundIntent&&e.pointerType==="touch"&&sameVisibleCamera()&&!blockedWorld(p)?captureDirectIron(snapshot,client.snapshot,result,p,canvas.getBoundingClientRect(),performance.now(),probeDirectIron,xy=>document.elementFromPoint(...xy)===canvas,blockedWorld):null;active.set(e.pointerId,{ironIntent,a:p,p,css:')
 s=once(s,'else{const target=q.hostileIntent?resolveHostileContact','else{const direct=q.ironIntent?resolveDirectIron(q.ironIntent,snapshot,client.snapshot,result,p,canvas.getBoundingClientRect(),performance.now(),probeDirectIron,xy=>document.elementFromPoint(...xy)===canvas,blockedWorld):null;const target=direct??(q.hostileIntent?resolveHostileContact')
 s=once(s,'performance.now(),blockedWorld);if(target.at){const state=client.snapshot;const rid=client.worldTap(target.at);','performance.now(),blockedWorld));if(target.at){const state=client.snapshot;const rid=client.worldTap(target.at);')
 s=once(s,'onGesture({type:"tap",request_id:rid,session:state.session,at:target.at,...(q.actorIntent?', 'onGesture({type:"tap",request_id:rid,session:state.session,at:target.at,...(target.directIron?{direct_iron_r43:target.directIron}:{}),...(q.actorIntent?')
 return s
def transform_scene(s):
 s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {raycastCurrentIron} from "./compatibility-direct-iron-r43.mjs";')
 s=once(s,'return {backend:actualBackend,gpuFrameState:', 'return {backend:actualBackend,probeDirectIron:(s,at)=>activeScope&&lastEvidence?raycastCurrentIron(T,nonwoodGroup,cam,s,lastEvidence,at):null,gpuFrameState:')
 return s
def transform_integrate(s):
 s=once(s,'expectedBackend,placementPreview,premiumCurrent});','expectedBackend,placementPreview,premiumCurrent,probeDirectIron:(shown,at)=>!nativeFallback&&shown===displayedSnapshot?scene?.probeDirectIron(shown,at)??null:null});')
 s=once(s,'return {get heldRecoveryState(){','return {probeDirectIron(at){return !nativeFallback&&!view.host.hidden&&displayedSnapshot?.input_allowed&&displayedSnapshot?.hud?.lifecycle_state==="battle"&&client.snapshot?.session===displayedSnapshot.session&&client.snapshot.input_allowed?scene?.probeDirectIron(displayedSnapshot,at)??null:null;},get heldRecoveryState(){')
 return s
def transform_launch(s):
 # Read-only narrow point probe. No new request, state, frame, lease or cached authority.
 s=once(s,'readActionProbe:r36ReadActionProbe,readFrameTrace:', 'readActionProbe:r36ReadActionProbe,probeDirectIron:at=>structuredClone(game?.probeDirectIron(at)??null),readFrameTrace:')
 return s
def overlay(src):
 old=src/'runtime/compatibility-resource-orders-r42.mjs'
 if hashlib.sha256(old.read_bytes()).hexdigest()!=BASE:raise ValueError('R42 exact resource source differs')
 return {f'runtime/{n}':(HERE/n).read_bytes() for n in ('compatibility-resource-orders-r43.mjs','compatibility-direct-iron-r43.mjs')}
