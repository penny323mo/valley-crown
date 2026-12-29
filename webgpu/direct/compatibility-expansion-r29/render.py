"""R29 bounded actual software GPU queue. Never renew a lease for an omitted draw."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R29 render anchor {s.count(a)} {a[:100]}')
 return s.replace(a,b,1)

GATE=r'''
// On explicitly confirmed software WebGL2 only, keep at most one submitted
// GPU command batch pending. Never wait synchronously or signal the native
// draw lease from here. Poll the real fence at zero timeout, not a timer
// heartbeat. If a fence faults, existing native safe recovery is authoritative.
export function createR29SoftwareFrameGate(gl,enabled){
 let fence=null,fault=null,submitted=0,polls=0,deferred=0,completed=0,lastCompleteWall=null;
 const active=enabled===true;
 function fail(reason){fault=reason;return 'fault';}
 function state(){
  if(!active)return 'ready';
  if(fault)return 'fault';
  if(!fence)return 'ready';
  try{
   ++polls;const q=gl.clientWaitSync(fence,0,0);
   if(q===gl.TIMEOUT_EXPIRED){deferred++;return 'pending';}
   if(q!==gl.ALREADY_SIGNALED&&q!==gl.CONDITION_SATISFIED)return fail('software actual GPU fence wait failed');
   gl.deleteSync(fence);fence=null;completed++;lastCompleteWall=performance.now();return 'ready';
  }catch(e){return fail('software actual GPU fence poll: '+String(e));}
 }
 function submittedFrame(){
  if(!active)return;
  if(fault||fence)throw Error('HOLD software in-flight GPU frame gate');
  try{fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);if(!fence)throw Error('no actual fence');gl.flush();submitted++;}
  catch(e){fail('software actual GPU fence submit: '+String(e));throw Error(fault);}
 }
 function dispose(){if(fence){try{gl.deleteSync(fence);}catch(_){}fence=null;}}
 function receipt(){return {actualEnabled:active,actualFencePending:!!fence,actualGpuSubmissions:submitted,actualZeroWaitPolls:polls,actualPendingDeferrals:deferred,actualCompletedFences:completed,lastActualFenceCompleteWallMs:lastCompleteWall,actualFault:fault,oneInFlight:true,blockingWait:false,nativeSimulationMutation:false,heartbeatFromGate:false};}
 return {state,submittedFrame,dispose,receipt};
}
'''

def transform_scene(s):
 s=once(s,'./compatibility-daylight-r28b.mjs','./compatibility-daylight-r29.mjs')
 s=once(s,'import {softwareGraphicsProfile,actualGraphicsReceipt} from "./compatibility-software-quality-r28b.mjs";','import {softwareGraphicsProfile,actualGraphicsReceipt} from "./compatibility-software-quality-r28b.mjs";\nimport {createR29SoftwareFrameGate} from "./compatibility-software-frame-gate-r29.mjs";')
 s=once(s,'const r28bQuality=softwareGraphicsProfile(gl,actualBackend,pixelRatio);renderer.setPixelRatio(r28bQuality.pixelRatio);renderer.shadowMap.enabled=true;','const r28bQuality=softwareGraphicsProfile(gl,actualBackend,pixelRatio),r29Gate=createR29SoftwareFrameGate(gl,r28bQuality.software);renderer.setPixelRatio(r28bQuality.pixelRatio);renderer.shadowMap.enabled=!r28bQuality.software;')
 s=once(s,'shadowMapSize:r28bQuality.shadowSize}):null;','shadowMapSize:r28bQuality.shadowSize,softwareNoShadow:r28bQuality.software}):null;')
 s=once(s,'return {backend:actualBackend,deviceHealth:','return {backend:actualBackend,gpuFrameState:()=>r29Gate.state(),gpuFrameDiagnostics:()=>r29Gate.receipt(),deviceHealth:')
 # Both actual submission sites, never synthetic.
 a='renderer.info.reset();renderer.render(scene,cam);'
 if s.count(a)!=2:raise ValueError('R29 expected two real render sites')
 s=s.replace(a,'renderer.info.reset();renderer.render(scene,cam);r29Gate.submittedFrame();')
 s=once(s,'lastEvidence={actualR28bGraphicsQuality:actualGraphicsReceipt(r28bQuality,gl,sun,s.view.logical_rect),','lastEvidence={actualR29SoftwareGpuQueue:r29Gate.receipt(),actualR29SoftwareShadowPass:{enabled:renderer.shadowMap.enabled,softwareOnly:r28bQuality.software,actualSunCastsShadow:sun.castShadow},actualR28bGraphicsQuality:actualGraphicsReceipt(r28bQuality,gl,sun,s.view.logical_rect),')
 s=once(s,'r23OriginalRoleOwnership.release();renderer.dispose();','r23OriginalRoleOwnership.release();r29Gate.dispose();renderer.dispose();')
 return s

def transform_daylight(s):
 s=once(s,'targetTexel=.04,shadowMapSize=2048})','targetTexel=.04,shadowMapSize=2048,softwareNoShadow=false})')
 s=once(s,'renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;','renderer.shadowMap.enabled=!softwareNoShadow;renderer.shadowMap.type=T.PCFShadowMap;')
 s=once(s,'sun.castShadow=true;sun.shadow.mapSize.set(shadowMapSize,shadowMapSize);','sun.castShadow=!softwareNoShadow;sun.shadow.mapSize.set(shadowMapSize,shadowMapSize);')
 # Preserve the exact daylight rig, but never fit nonexistent software
 # shadow maps or manufacture caster numbers. Source camera validated.
 anchor='  camera.updateMatrixWorld(true);const before=snapCamera(camera);'
 s=once(s,anchor,anchor+'''
  if(softwareNoShadow){
   const focus=new T.Vector3(...snapshot.view.focus),h=new T.Vector3(-28,0,19).normalize(),e=T.MathUtils.degToRad(solarAltitude),offset=h.multiplyScalar(58*Math.cos(e));offset.y=58*Math.sin(e);
   sun.target.position.copy(focus);sun.position.copy(focus).add(offset);sun.shadow.needsUpdate=false;
   if(before!==snapCamera(camera))throw Error("software daylight changed authoritative camera");
   last={quality,source_material_unchanged:true,scope:"actual software WebGL2 direct sunlight and sky fill; real GPU shadow passes disabled",actual_backend:backend,actual_source_session:snapshot.session,actual_source_sequence:snapshot.sequence,actual_source_tick:snapshot.tick,actual_current_visibility_unchanged:true,actual_camera_unchanged:true,actual_entities_unchanged:true,actual_caster_meshes:null,actual_caster_triangles:null,actual_shadow_fit:null,shadow_world_units_per_texel:null,target_world_units_per_texel:null,within_target_texel:null,physical_hardware_perf_unverified:true,actualR29SoftwareShadowOmitted:true,lighting:{sun_intensity:sun.intensity,hemisphere_intensity:hemisphere.intensity,exposure:renderer.toneMappingExposure,solar_altitude_deg:solarAltitude,actualShadowFitPreserved:false,actualShadowPassEnabled:false}};
   return last;
  }
''')
 return s

def transform_integrate(s):
 # Check after device/native hold checks, before actual rendering. Current
 # native snapshot is still read each RAF; latest match is never reused.
 anchor='   if(!s?.active){restore();onEvidence({kind:"actual-native-lifecycle-seam"});}'
 s=once(s,anchor,anchor+'''
   else if(scene.gpuFrameState()==="fault"){onEvidence({kind:"actual-r29-software-gpu-queue-fault",queue:scene.gpuFrameDiagnostics(),actualR28State:r28State()});restore("actual-r29-software-gpu-queue-fault");}
   else if(r29FrameState==="pending"){} // Pending real GPU work; no draw or heartbeat.
'''.replace('scene.gpuFrameState()===','r29FrameState==='))
 # Evaluate exactly once, before branches. Poll only if no inactive scope.
 s=once(s,anchor,'   const r29FrameState=s?.active?scene.gpuFrameState():"ready";\n'+anchor)
 s=once(s,'get renderDiagnostics(){return {fault:r28Fault,lastLease:r28LastLease,lastRender:r28LastRender};}','get renderDiagnostics(){return {fault:r28Fault,lastLease:r28LastLease,lastRender:r28LastRender,actualR29SoftwareGpuQueue:scene?.gpuFrameDiagnostics?.()??null};}')
 return s

def overlay(p):
 p=Path(p)/'runtime'
 return {'runtime/compatibility-software-frame-gate-r29.mjs':GATE.encode(),'runtime/compatibility-daylight-r29.mjs':transform_daylight((p/'compatibility-daylight-r28b.mjs').read_text()).encode()}
