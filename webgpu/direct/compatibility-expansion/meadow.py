"""Private compatibility-castle natural meadow port (source transforms only).

Call patch_scene and patch_terrain during a separately named isolated
compatibility bundle; never invoke on canonical WebGPU modules.
"""
def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError(f"exact source anchor required: {a[:80]}")
    return s.replace(a,b,1)

def patch_scene(s):
    # The existing castle scope already requires actual WebGL2, loopback,
    # native matched-frame and validated scene authority. No ridge opt-in
    # or private source dependency is fabricated to turn on this material.
    s=once(s,
      'const candidateNaturalCurrentMeadow=privateActualLiveRidgeSource?.actualPrivateNaturalCurrentMeadow===true;',
      'const candidateNaturalCurrentMeadow=explicitCastleGL===true&&actualBackend==="webgl2"&&combined===true;')
    s=once(s,
      'if(candidateNaturalCurrentMeadow&&(!combined||!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.public!==false))throw Error("HOLD exact private current natural meadow scope");',
      'if(!candidateNaturalCurrentMeadow||privateActualLiveRidgeSource!==null)throw Error("HOLD exact isolated WebGL2 meadow scope");')
    return s

def patch_terrain(s):
    # Keep all exact photo pins, texture loaders, authority validation,
    # current-cell gate, actual road/paid/gate/contact exclusions, and
    # canonical WebGPU shader modules unchanged.
    s=once(s,
      'if(candidateNaturalCurrentMeadow&&renderer.backend?.isWebGPUBackend!==true)throw Error("HOLD actual private WebGPU natural current meadow");',
      'if(candidateNaturalCurrentMeadow&&(renderer.backend?.isWebGLBackend!==true||!["127.0.0.1","localhost"].includes(location.hostname)||!candidateArchitectureContact))throw Error("HOLD actual private WebGL2 natural current meadow");')
    return s

if __name__=='__main__':
    from pathlib import Path
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('package',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    for f,fn in [('compatibility-castle-scene.mjs',patch_scene),('compatibility-castle-terrain.mjs',patch_terrain)]:
        (a.out/f).write_text(fn((a.package/'runtime'/f).read_text()))
