"""Local named-copy WebGL2 woodland-floor / meadow interface overlay.

Independent stage: no write to previous routes or canonical sources.
Call patch_scene and patch_terrain on the *new* named expansion copies, then
write woodland_module(package) into runtime/compatibility-forest-floor.mjs.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected exact source '+a[:120])
    return s.replace(a,b,1)

def patch_scene(s):
    s=once(s,'privateActualWoodlandFloorSource:privateActualMatureGroveSource}',
      'privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}}')
    return once(s,'const woodlandFloor=privateActualMatureGroveSource?newTerrain.updateWoodlandFloor(s,woodsArt):null;',
      'const woodlandFloor=candidateNaturalCurrentMeadow?newTerrain.updateWoodlandFloor(s,woodsArt):null;')

def patch_terrain(s):
    s=once(s,"from './current-woodland-mature-grove-floor.mjs'", "from './compatibility-forest-floor.mjs'")
    s=once(s,'{renderer,photoBase:privateActualWoodlandFloorSource.base}',
      '{renderer,photoBase:privateActualWoodlandFloorSource.base,explicitPrivateWebGL2:privateActualWoodlandFloorSource.explicitPrivateWebGL2===true}')
    s=once(s,'const humus=mix(mix(W,WB,.28),ridgeToePastureField,.12);',
      '''// Preserve licensed forest litter chroma while making the transition
  // less severe at sparse roots; woodlandWeight is authority-gated.
  const photoLitter=mix(W,WB,.38),leafGrain=clamp(dot(photoLitter,vec3(.27,.64,.09)).sub(.18).mul(1.7),-.18,.25);
  const litter=photoLitter.mul(vec3(.96,1.03,.88)).mul(float(1).add(leafGrain.mul(.45)));
  const humus=mix(litter,ridgeToePastureField,float(.29).add(float(1).sub(woodlandWeight).mul(.22)));''')
    return once(s,'tone=mix(tone,humus,woodlandWeight.mul(.92));','tone=mix(tone,humus,woodlandWeight.mul(.96));')

def woodland_module(package):
    s=(Path(package)/'runtime/current-woodland-mature-grove-floor.mjs').read_text()
    s=once(s,'export async function createCurrentWoodlandFloor({renderer,photoBase}){','export async function createCurrentWoodlandFloor({renderer,photoBase,explicitPrivateWebGL2=false}){')
    s=once(s,"ck(renderer.backend?.isWebGPUBackend===true,'actual private WebGPU only');", "ck(explicitPrivateWebGL2===true&&renderer.backend?.isWebGLBackend===true&&['127.0.0.1','localhost'].includes(location.hostname),'actual explicit loopback WebGL2 only');")
    # Coverage remains bounded by exact occupied/current/nonroad cells. Vary
    # the edge threshold within each real mask, never create hidden coverage.
    s=once(s,'const shade=Math.max(...trees.map(t=>t(wx,wz))),w=Math.round(255*shade*smooth(0,.61,border)),o=((Z*F+dz)*cap*F+X*F+dx)*4;', '''const shade=Math.max(...trees.map(t=>t(wx,wz)));
    // Metre-space deterministic variation (not world-axis stripes): broad
    // irregular drifts and finer leaf-scatter edge. Fall off from zero at
    // the true stock boundary; the exact packed support is unchanged.
    const drift=Math.sin(wx*1.71+wz*.81)*Math.sin(wz*1.92-wx*.47),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);
    const edgeWidth=.80+.18*drift+.075*scatter;
    const clump=.79+.14*drift+.065*scatter;
    const w=Math.round(255*shade*smooth(0,edgeWidth,border)*clump),o=((Z*F+dz)*cap*F+X*F+dx)*4;''')
    s=once(s,'actualNativeStockAndPathsUnchanged:true,noHiddenOrOutsideSupport:true,noNewGeometry:true,public:false','actualNativeStockAndPathsUnchanged:true,noHiddenOrOutsideSupport:true,noNewGeometry:true,actualForestFloorPhoto:"forest.jpg",actualIrregularInwardBoundary:true,public:false')
    return s
