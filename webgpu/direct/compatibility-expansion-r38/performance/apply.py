from pathlib import Path
HERE=Path(__file__).resolve().parent

def once(s,a,b):
 if s.count(a)!=1: raise ValueError(f'R38 performance anchor {a[:120]!r} count={s.count(a)}')
 return s.replace(a,b,1)

def transform_scene(s):
 a='import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";'
 s=once(s,a,a+'\nimport {createR38GroundViewSubset} from "./compatibility-r38-ground-view-subset.mjs";')
 a='const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);'
 s=once(s,a,a+'\n const r38GroundView=createR38GroundViewSubset(T,terrain);')
 a='function rebuildTerrain(s){'
 s=once(s,a,a+'\n  r38GroundView.beforeNativeRebuild();')
 a='if(!currentScope(s)){r20Ground.clear();'
 s=once(s,a,'if(!currentScope(s)){r38GroundView.beforeNativeRebuild();r20Ground.clear();')
 # Source groups available to all authority/geometry routines above. Only
 # change the final terrain draw submission after all source proofs.
 a='const r11Submit=performance.now(),firstSubmitStart=firstSyncStart===null?null:r11Submit;'
 s=once(s,a,'const actualR38GroundViewSubset=r38GroundView.afterUpdate(cam,terrainInfo?.nativeMapGeometry?.actualRendererQualified===true&&newTerrain?.material===mats[0]&&terrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG",terrainInfo);\n  '+a)
 a='actualR37WoodlandViewCull,actualR29SoftwareGpuQueue:r29Gate.receipt()'
 s=once(s,a,'actualR37WoodlandViewCull,actualR38GroundViewSubset,actualR29SoftwareGpuQueue:r29Gate.receipt()')
 return s

def overlay(src):
 return {'runtime/compatibility-r38-ground-view-subset.mjs':(HERE/'compatibility-r38-ground-view-subset.mjs').read_bytes()}
