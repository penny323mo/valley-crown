from pathlib import Path
HERE=Path(__file__).resolve().parent
def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R36 performance anchor '+a[:80]+' count '+str(s.count(a)))
    return s.replace(a,b,1)
def transform_scene(s):
    anchor='import {createCurrentTufts} from "./compatibility-ecological-verges-r35.mjs";'
    # Other workstreams may rename the existing terrain importer. Anchor on
    # independent scene declaration so composition is insensitive to that rename.
    a='import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";'
    s=once(s,a,a+'\nimport {createR36CurrentVegetationCull} from "./compatibility-r36-current-vegetation-cull.mjs";')
    a='const veil=combined?createCurrentFogVeil({renderer,scene}):null,tufts=combined?createCurrentTufts({renderer,scene}):null;'
    b='const veil=combined?createCurrentFogVeil({renderer,scene}):null;const r36BeforeTufts=new Set(scene.children),tufts=combined?createCurrentTufts({renderer,scene}):null;\n const r36Foliage=createR36CurrentVegetationCull(T,scene.children.filter(o=>!r36BeforeTufts.has(o)),r28bQuality.software===true);'
    s=once(s,a,b)
    s=once(s,'veil?.hide();tufts?.hide();pilot?.sync(s);','veil?.hide();tufts?.hide();r36Foliage.clear();pilot?.sync(s);')
    a='const currentFogVeil=veil?.update(s,cam)??null,currentTufts=tufts?.update(s,terrainArt)??null;'
    b='const currentFogVeil=veil?.update(s,cam)??null;r36Foliage.beforeUpdate();const currentTufts=tufts?.update(s,terrainArt)??null;const actualR36FoliageViewCull=r36Foliage.afterUpdate(cam,currentTufts);'
    s=once(s,a,b)
    s=once(s,'lastEvidence={actualR29SoftwareGpuQueue:', 'lastEvidence={actualR36FoliageViewCull,actualR29SoftwareGpuQueue:')
    return s
def transform_launch(s):
    a='const r28ReadMatch=()=>'
    # This closure is an ordinary script; use the already bundled module
    # implementation inlined from exactly the same tested source function.
    helper=(HERE/'compatibility-r36-action-probe.mjs').read_text().replace('export function readR36ActionProbe','function readR36ActionProbe',1)
    s=once(s,a,helper+'\nconst r36ReadActionProbe=(afterRequestId=-1)=>readR36ActionProbe({started,loading,fatal,message,actualNativeFallback:game?.nativeFallback??false,native:client.snapshot,displayed:game?.displayedSnapshot,evidence:game?.evidence,requests,replies},afterRequestId);\n'+a)
    s=once(s,'readMatch:r28ReadMatch,readFrameTrace:', 'readMatch:r28ReadMatch,readActionProbe:r36ReadActionProbe,readFrameTrace:')
    return s
def overlay(src):
    return {'runtime/compatibility-r36-current-vegetation-cull.mjs': (HERE/'compatibility-r36-current-vegetation-cull.mjs').read_bytes()}
