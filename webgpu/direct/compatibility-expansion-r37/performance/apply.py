from pathlib import Path
HERE=Path(__file__).resolve().parent
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R37 performance anchor '+repr(a[:100])+' count '+str(s.count(a)))
 return s.replace(a,b,1)
def transform_scene(s):
 a='import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";'
 s=once(s,a,a+'\nimport {createR37WoodlandViewCull} from "./compatibility-r37-woodland-view-cull.mjs";')
 a='const [pilot,nonwood,woods,newTerrain]=r18Wave.values;'
 s=once(s,a,a+'\n const r37WoodViewCull=createR37WoodlandViewCull(T,woodsGroup.children,r28bQuality.software===true&&actualBackend==="webgl2",renderer.shadowMap);')
 a='pilot?.sync(s);barracksPilot?.sync(s);woods?.sync(s);'
 s=once(s,a,'pilot?.sync(s);barracksPilot?.sync(s);r37WoodViewCull.beforeUpdate();woods?.sync(s);r37WoodViewCull.clear();')
 a='const art=pilot?.sync(s)??null,terrainArt=newTerrain?.update(s)??null,woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;'
 s=once(s,a,'r37WoodViewCull.beforeUpdate();'+a+'const actualR37WoodlandViewCull=r37WoodViewCull.afterUpdate(cam,woodsArt);')
 # Do not anchor on current first evidence property; other lanes can prepend.
 a='actualR36FoliageViewCull,actualR29SoftwareGpuQueue:r29Gate.receipt()'
 s=once(s,a,'actualR36FoliageViewCull,actualR37WoodlandViewCull,actualR29SoftwareGpuQueue:r29Gate.receipt()')
 return s
def overlay(src):
 return {'runtime/compatibility-r37-woodland-view-cull.mjs':(HERE/'compatibility-r37-woodland-view-cull.mjs').read_bytes()}
