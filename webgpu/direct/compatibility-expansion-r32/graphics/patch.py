"""R32 measured render pixel-budget ladder. No draw/lease, no fake screenshots."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R32 graphics anchor {s.count(a)} {a[:90]}')
    return s.replace(a,b,1)

def transform_scene(s):
    a='import {softwareGraphicsProfile,actualGraphicsReceipt} from "./compatibility-software-quality-r28b.mjs";'
    s=once(s,a,a+'\nimport {createMeasuredRasterBudget} from "./compatibility-measured-raster-r32.mjs";')
    a='renderer.setPixelRatio(r28bQuality.pixelRatio);renderer.shadowMap.enabled=!r28bQuality.software;'
    s=once(s,a,a+'const r32Raster=createMeasuredRasterBudget(r28bQuality,pixelRatio);')
    # These are the two genuine draw entrypoints. The gate must be ready before
    # resolution changes; held recovery never promotes and retains base sizing.
    s=once(s,'renderer.info.reset();diagnosticTrace?.mark("render-call-enter",s);',
        'r32Raster.beforeDraw(renderer,r29Gate.receipt(),performance.now(),r30HeldFrame!==null);renderer.info.reset();diagnosticTrace?.mark("render-call-enter",s);')
    s=once(s,'renderer.info.reset();diagnosticTrace?.mark("render-call-enter",lastEvidence);',
        'r32Raster.beforeDraw(renderer,r29Gate.receipt(),performance.now(),false);renderer.info.reset();diagnosticTrace?.mark("render-call-enter",lastEvidence);')
    s=once(s,'diagnosticTrace?.mark("render-call-return",lastEvidence);',
        'diagnosticTrace?.mark("render-call-return",lastEvidence);lastEvidence.actualR32RasterBudget=r32Raster.receipt(gl);lastEvidence.actualR28bGraphicsQuality.effectivePixelRatio=r32Raster.effectiveRatio();lastEvidence.actualR28bGraphicsQuality.actualFramebuffer=lastEvidence.actualR32RasterBudget.actualFramebuffer.slice();')
    s=once(s,'actualR28bGraphicsQuality:actualGraphicsReceipt(r28bQuality,gl,sun,s.view.logical_rect),',
        'actualR32RasterBudget:r32Raster.receipt(gl),actualR28bGraphicsQuality:actualGraphicsReceipt({...r28bQuality,pixelRatio:r32Raster.effectiveRatio()},gl,sun,s.view.logical_rect),')
    return s

def overlay(src):
    return {'runtime/compatibility-measured-raster-r32.mjs':Path(__file__).with_name('measured-raster.mjs').read_bytes()}

def actor_contact(s):
    # Existing native-current actor membership and full ellipse land test are
    # retained. Software only: point the same contact batch away from actual
    # light along +28,-19 world axes. This is a visual approximation, not a
    # real light-space shadow pass, and does not claim terrain/actor changes.
    s=once(s,'export function contactRows(s,rendered,onCamera,cap=256){',
        'export function contactRows(s,rendered,onCamera,cap=256,softwareNoShadow=false){')
    s=once(s,'const [x,y,z]=a.world,[rx,rz]=dim;\n  if(!contactFootprint(s.terrain,x,z,rx,rz,a.yaw))continue;\n  found.set(a.id,{id:a.id,kind:a.kind,world:a.world.slice(),yaw:a.yaw,rx,rz,score:valid(f)?Math.hypot(x-f[0],z-f[2]):0});', '''const [x,y,z]=a.world,[rx0,rz0]=dim;
  const n=Math.hypot(28,19),dx=28/n,dz=-19/n,shift=softwareNoShadow?.23:0;
  const rx=softwareNoShadow?Math.min(.46,rx0):rx0,rz=softwareNoShadow?.79:rz0;
  const yaw=softwareNoShadow?Math.atan2(dx,dz):a.yaw,px=x+dx*shift,pz=z+dz*shift;
  if(!contactFootprint(s.terrain,px,pz,rx,rz,yaw))continue;
  found.set(a.id,{id:a.id,kind:a.kind,world:a.world.slice(),centre:[px,y,pz],yaw,rx,rz,score:valid(f)?Math.hypot(x-f[0],z-f[2]):0});''')
    s=once(s,'export function createR25ActorContact(group){\n const size=48,tex=new T.DataTexture(contactAlpha(size),size,size,T.RGBAFormat,T.UnsignedByteType);', '''// Existing contact texture allocation and one instanced plane batch; only
// the software profile uses the coherent foot core + tapered projected tail.
export function directionalContactAlpha(size=48){
 const data=new Uint8Array(size*size*4);
 for(let j=0;j<size;j++)for(let i=0;i<size;i++){
  const x=(i+.5)*2/size-1,z=1-(j+.5)*2/size,edge=Math.max(0,1-Math.hypot(x,z));
  // Local -z is the feet (centre is offset +z). Geometry UV y is -z.
  const core=Math.exp(-4.1*x*x-13*(z+.29)*(z+.29));
  const tail=Math.exp(-7*x*x-2.7*(z-.12)*(z-.12));
  const a=Math.min(.86,(.56*core+.64*tail)*Math.min(1,edge*7)),k=(j*size+i)*4;
  data[k]=data[k+1]=data[k+2]=255;data[k+3]=Math.round(255*a);
 }
 return data;
}
export function createR25ActorContact(group,softwareNoShadow=false){
 const size=48,tex=new T.DataTexture(softwareNoShadow?directionalContactAlpha(size):contactAlpha(size),size,size,T.RGBAFormat,T.UnsignedByteType);''')
    # Verify orientation carefully: for standard plane rotated onto the ground
    # geometry UV v=0 maps local +z, so z=1-2v is exact.
    s=once(s,'const rows=contactRows(s,actual,onCamera);','const rows=contactRows(s,actual,onCamera,256,softwareNoShadow);')
    s=once(s,'at.set(a.world[0],a.world[1]+.014,a.world[2]);','at.set(a.centre[0],a.centre[1]+.014,a.centre[2]);')
    s=once(s,'actualNoFakeMovementTrails:true','actualNoFakeMovementTrails:true,actualR32SoftwareDirectionalContactApproximation:softwareNoShadow,actualRealShadowPassClaim:false,actualCurrentLandConservativeShiftedEllipse:true,actualOriginalHardwareFootProfile:!softwareNoShadow,actualNoAddedContactDraws:true')
    return s

_base_transform_scene=transform_scene
def transform_scene(s):
    s=_base_transform_scene(s)
    s=once(s,'./compatibility-actor-contact-r25.mjs','./compatibility-actor-contact-r32.mjs')
    return once(s,'createR25ActorContact(entityGroup);','createR25ActorContact(entityGroup,r28bQuality.software);')

_base_overlay=overlay
def overlay(src):
    out=_base_overlay(src)
    out['runtime/compatibility-actor-contact-r32.mjs']=actor_contact((src/'runtime/compatibility-actor-contact-r25.mjs').read_text()).encode()
    return out
