"""R28b actual SOFTWARE WebGL2 quality profile, exact native camera/lease unchanged."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R28b anchor {s.count(a)} {a[:90]}")
    return s.replace(a,b,1)

QUALITY=r'''
// Strict positive evidence of software rasterization only. Generic ANGLE,
// missing debug extension or privacy-redacted renderer never lower hardware
// quality. No device sniffing or native gameplay/lease overrides.
export function softwareGraphicsProfile(gl,backend,pixelRatio){
 const normal=Object.freeze({software:false,source:"not-confirmed",rendererToken:null,pixelRatio,shadowSize:2048});
 if(backend!=="webgl2"||!gl)return normal;
 const identify=(raw,source)=>{
  if(typeof raw!=="string")return null;
  const m=raw.match(/SwiftShader|llvmpipe|softpipe|Software Rasterizer|Microsoft Basic Render Driver/i);
  return m?Object.freeze({software:true,source,rendererToken:m[0],pixelRatio:Math.min(.5,pixelRatio),shadowSize:512}):null;
 };
 try {
  const ext=gl.getExtension("WEBGL_debug_renderer_info");
  if(ext){const exact=identify(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),"WEBGL_debug_renderer_info.UNMASKED_RENDERER_WEBGL");if(exact)return exact;}
 } catch(_){}
 try {return identify(gl.getParameter(gl.RENDERER),"WebGL.RENDERER")??normal;} catch(_){return normal;}
}
export function actualGraphicsReceipt(profile,gl,sun,logical){
 return {softwareConfirmed:profile.software,source:profile.source,rendererToken:profile.rendererToken,
  effectivePixelRatio:profile.pixelRatio,actualFramebuffer:[gl?.drawingBufferWidth??null,gl?.drawingBufferHeight??null],
  actualShadowMap:[sun.shadow.mapSize.x,sun.shadow.mapSize.y],
  nativeLogicalViewport:logical.slice(),nativeLogicalCameraAndInputUnchanged:true,
  nativeHeartbeatAndAuthorityUnchanged:true,visualFramebufferQualityReduced:profile.software};
}
'''

def transform_scene(s):
    s=once(s,'./compatibility-daylight-r28.mjs','./compatibility-daylight-r28b.mjs')
    # import through a stable one-line anchor, no variant-specific filename chain.
    s=once(s,'import {createLiveDirectedDaylight} from "./compatibility-daylight-r28b.mjs";',
          'import {createLiveDirectedDaylight} from "./compatibility-daylight-r28b.mjs";\nimport {softwareGraphicsProfile,actualGraphicsReceipt} from "./compatibility-software-quality-r28b.mjs";')
    s=once(s,' renderer.setPixelRatio(pixelRatio);',' const r28bQuality=softwareGraphicsProfile(gl,actualBackend,pixelRatio);renderer.setPixelRatio(r28bQuality.pixelRatio);')
    s=once(s,'sun.shadow.mapSize.set(2048,2048);','sun.shadow.mapSize.set(r28bQuality.shadowSize,r28bQuality.shadowSize);')
    s=once(s,'quality:canopy?"tevy-current-canopy":"tevy-current"}):null;','quality:canopy?"tevy-current-canopy":"tevy-current",shadowMapSize:r28bQuality.shadowSize}):null;')
    s=once(s,'lastEvidence={actualR23OriginalRoleResources:','lastEvidence={actualR28bGraphicsQuality:actualGraphicsReceipt(r28bQuality,gl,sun,s.view.logical_rect),actualR23OriginalRoleResources:')
    return s

def daylight(s):
    s=once(s,'quality="tevy-current",targetTexel=.04})','quality="tevy-current",targetTexel=.04,shadowMapSize=2048})')
    s=once(s,' sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);',' if(![512,2048].includes(shadowMapSize))throw Error("unqualified shadow map size");\n sun.castShadow=true;sun.shadow.mapSize.set(shadowMapSize,shadowMapSize);')
    s=once(s,'const texel=span/2048,','const texel=span/shadowMapSize,')
    s=once(s,'sun.shadow.radius=T.MathUtils.clamp(.112/texel,2.4,3.25);','const r28bShadowRatio=shadowMapSize/2048;sun.shadow.radius=T.MathUtils.clamp(.112/texel,2.4*r28bShadowRatio,3.25*r28bShadowRatio);')
    s=once(s,'actualR25ShadowResolutionUnchanged:true','actualR25ShadowResolutionUnchanged:shadowMapSize===2048,actualR28bReducedSoftwareShadowMap:shadowMapSize===512')
    s=once(s,'actualR25SingleShadowMapSize:2048','actualR25SingleShadowMapSize:shadowMapSize')
    return s

def overlay(p):
    p=Path(p)
    return {
      "runtime/compatibility-software-quality-r28b.mjs":QUALITY.encode(),
      "runtime/compatibility-daylight-r28b.mjs":daylight((p/"runtime/compatibility-daylight-r28.mjs").read_text()).encode()
    }
