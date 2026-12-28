"""Additive loopback-only WebGL2 access to native exact orchard and R286b mineral resources.
Run only on named copies of expansion launch + scene made by the central packager.
No original bytes, asset pins, native authorization, economy or terrain changed.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected anchor '+a[:90])
    return s.replace(a,b,1)

def patch_launch(s):
    return once(s,'candidatePaidMass:true,candidateMatureHouse:true','candidatePaidMass:true,candidateNonwood:true,candidateIronstoneLedge:true,nonwoodAssetBase:local("nonwood/"),candidateMatureHouse:true')

def patch_scene(s):
    s=once(s,'./current-nonwood-stock-pilot.mjs','./compatibility-nonwood-stock-pilot.mjs')
    s=once(s,'candidatePaidMass&&!candidateNonwood&&candidateMatureHouse','candidatePaidMass&&candidateNonwood&&candidateIronstoneLedge&&candidateMatureHouse')
    s=once(s,'candidateIronstoneLedge&&(!candidateNonwood||!explicitCombinedWebGPU||expectedBackend!=="webgpu")','candidateIronstoneLedge&&(!candidateNonwood||!explicitCastleGL||expectedBackend!=="webgl2")')
    return s

def patch_stock(s):
    s=once(s,'./r286b-ironstone-mineral-atlas-factory.mjs','./compatibility-mineral-atlas-factory.mjs')
    s=once(s,"mapCount===4&&expectedBackend==='webgpu'","mapCount===4&&expectedBackend==='webgl2'&&['127.0.0.1','localhost'].includes(location.hostname)")
    # Existing food plan supplies genuine creator fruit-bearing apple and
    # berry geometry; maintain all fit search, opacity, and material checks.
    return s

def patch_mineral(s):
    return once(s,"renderer.backend?.isWebGPUBackend===true&&renderer.backend.device?.queue?.onSubmittedWorkDone,'explicit actual WebGPU'","renderer.backend?.isWebGLBackend===true&&(renderer.backend.gl??renderer.backend.context) instanceof WebGL2RenderingContext&&['127.0.0.1','localhost'].includes(location.hostname),'explicit actual loopback WebGL2'")

def overlay(p):
    p=Path(p)
    return {'runtime/compatibility-nonwood-stock-pilot.mjs':patch_stock((p/'runtime/current-nonwood-stock-pilot.mjs').read_text()).encode(),
            'runtime/compatibility-mineral-atlas-factory.mjs':patch_mineral((p/'runtime/r286b-ironstone-mineral-atlas-factory.mjs').read_text()).encode()}
