#!/usr/bin/env python3
"""Detached exact source adaptation only; never change native pack or R46 route."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,shutil
ROOT=Path('/tmp/vc-r46-parallel-private')
ORE=Path('/tmp/vc-r46-prep/six-resource-model')
HELM=Path('/tmp/vc-r47-prep/six-unit-art')
PIN={
 'parallel-pilot-stage-receipt.json':'5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b',
 'parallel-pilot-manifest-r46.json':'2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3',
 'frontier-six-r46-parallel-pilot.html':'a837fe121f6b6a2eaad47c3baeb288cce4750cfd815031595355bbb431af313a',
 'runtime/compatibility-parallel-authority-r46.mjs':'02317e05ed68a92fba2926bf41e275cd8139344e6fca4645699a1fc698ec48ac',
 'runtime/compatibility-parallel-scene-r46.mjs':'e8b38fe007c2304dcbefa14ffe80bf84cc7e8a3b849c8460d4ddde430d9e5ff8',
 'runtime/compatibility-parallel-host-r46.mjs':'0b85e5cb633a85d09ce4565bb6a6c241701d25406123d22060a467142831185c',
 'runtime/boot_verified_parallel_r46.mjs':'8dc2db8987e655c5f54ea7566a34fe4edb1ea52fd1c8b40266be6a379c44aecc',
 'runtime/parallel-pack-admission-r46.mjs':'ddd8cd6dfb3468682b7508248bac2cd9c5d31ffdd203f13252deb84aa797a2e6',
 'runtime/parallel-ground-r46.mjs':'bf0ad3ed22fcf3225715cb5555d7520909f3b0dc0e6e6073197ea83371d82455',
 'runtime/compatibility-six-stock-fit-r42.mjs':'5a8460e0835077277bf90bbdb5e63a942fbbf2890491bcd36807688b76c916aa',
 'runtime/compatibility-six-contact-r44.mjs':'37b3a6ce3e6a67c4ca35fc063252696b10dd7442cab7321d7153239dfe09fa5c',
 'runtime/compatibility-six-resource-pigment-r44.mjs':'15d6ed443fd81de4f075742d0b4922eee13c13bd1b15268f711efbec57b41b6f'}
ORE_APPLY='24a05c67df8beb482c140af80fa52093d9bf44d1c82367445aa84069bf5f629d'
HELM_APPLY='00b978bc02ff98a25e60caa05e66cf199747b16ce699bbd852eaf4ed1442728d'
ORE_MODULE='2f0529f298033a8f6dc8762bf5f0ad32ca64fedb581d18e1f7cc9ae31a900a08'
HELM_MODULE='2d5bb979d051c55e7e37c3fc0ceb7353de82c88a6ee8c9f3495c9b2f0ebf97d7'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('missing/non-unique exact anchor '+a[:150])
    return s.replace(a,b,1)
def lane(path,digest,tag):
    assert sha(path/'apply.py')==digest
    spec=importlib.util.spec_from_file_location(tag,path/'apply.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def compose(base,out,ore_lane=ORE,helm_lane=HELM):
    base,out,ore_lane,helm_lane=map(Path,(base,out,ore_lane,helm_lane))
    # The target old route and its byte-verified manifest/pack are never changed.
    assert not out.resolve().is_relative_to(base.resolve()),'never write to prior pilot'
    for name,d in PIN.items():assert sha(base/name)==d,name
    m=json.loads((base/'parallel-pilot-manifest-r46.json').read_text());assert m['profile']=='vc-r46-parallel-fronts-six/1' and m['model']=='v45_civic_parallel_fronts_6p_native_model_candidate_v1' and m['geometry']=='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1' and m['saveMode']=='fresh_only_codec_unqualified' and m['private'] is True and m['public'] is False and m['pack']['sha256']=='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
    # Existing frozen independent art transforms, applied in sequence to the
    # parallel route; rebind physical fit to *parallel* authority explicitly.
    ore=lane(ore_lane,ORE_APPLY,'ore_frozen_apply');helm=lane(helm_lane,HELM_APPLY,'helm_frozen_apply')
    assert sha(ore_lane/'compatibility-six-ore-outcrop-r46.mjs')==ORE_MODULE and sha(helm_lane/'compatibility-six-stone-helm-r47.mjs')==HELM_MODULE
    r=base/'runtime'
    scene=helm.transform_scene(ore.transform_scene((r/'compatibility-parallel-scene-r46.mjs').read_text()))
    scene=once(scene,"SIX_PROFILE,current,SIX_MODEL} from './compatibility-parallel-authority-r46.mjs'","SIX_PROFILE,current,SIX_MODEL,SIX_GEOMETRY} from './compatibility-parallel-authority-r46.mjs'")
    scene=once(scene,"from './compatibility-six-stock-fit-r42.mjs'","from './compatibility-parallel-stock-fit-r47-art.mjs'")
    scene=once(scene,"from './compatibility-six-contact-r46.mjs'","from './compatibility-parallel-contact-r47-art.mjs'")
    scene=once(scene,"from './compatibility-six-ore-outcrop-r46.mjs'","from './compatibility-parallel-ore-outcrop-r47-art.mjs'")
    scene=once(scene,"from './compatibility-six-stone-helm-r47.mjs'","from './compatibility-parallel-stone-helm-r47-art.mjs'")
    scene=once(scene,"need(!disposed&&a?.active&&a.proof?.profile===SIX_PROFILE&&a.proof?.model===SIX_MODEL,'validated current six');","need(!disposed&&a?.active&&a.proof?.profile===SIX_PROFILE&&a.proof?.model===SIX_MODEL&&a.proof?.geometry===SIX_GEOMETRY&&a.proof?.saveMode==='fresh_only_codec_unqualified'&&a.proof?.currentOnlyEntities===true&&a.proof?.nativeMutation===false,'validated current explicit parallel six');")
    scene=once(scene,"actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,","actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualR47ParallelArt:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,nativeSaveMode:a.proof.saveMode,exactCurrentOnly:true,nativeMutation:false,oreAdmittedIds:rend.filter(row=>row.actualR46SixOreOutcrop).map(row=>row.id),helmAdmittedActorIds:rend.filter(row=>row.actualR47SixStoneSpearHelm).map(row=>row.id)},")
    fit=once((r/'compatibility-six-stock-fit-r42.mjs').read_text(),"from './compatibility-six-authority-r39.mjs'","from './compatibility-parallel-authority-r46.mjs'")
    fit=once(fit,"r42-rigid-component-padded-triangles-wood-art-yaw/1","r47-parallel-r42-rigid-component-padded-triangles-wood-art-yaw/1")
    contact=once(ore.transform_contact((r/'compatibility-six-contact-r44.mjs').read_text()),"from './compatibility-six-resource-pigment-r46.mjs'","from './compatibility-parallel-resource-pigment-r47-art.mjs'")
    pigment=once(ore.transform_pigment((r/'compatibility-six-resource-pigment-r44.mjs').read_text()),"from './compatibility-six-ore-outcrop-r46.mjs'","from './compatibility-parallel-ore-outcrop-r47-art.mjs'")
    host=once((r/'compatibility-parallel-host-r46.mjs').read_text(),"import('./compatibility-parallel-scene-r46.mjs')","import('./compatibility-parallel-scene-r47-art.mjs')")
    boot=once((r/'boot_verified_parallel_r46.mjs').read_text(),"from './compatibility-parallel-host-r46.mjs'","from './compatibility-parallel-host-r47-art.mjs'")
    html=once((base/'frontier-six-r46-parallel-pilot.html').read_text(),"import('./runtime/boot_verified_parallel_r46.mjs')","import('./runtime/boot_verified_parallel_r47_art.mjs')")
    # Retain exact original native pack config and manifest path. This is a
    # new private *presentation route*, not a new export or save model.
    html=once(html,"<title>Valley Crown Rebuild</title>","<title>Valley Crown — Parallel Fronts R47 Art Pilot</title>")
    files={
      'runtime/compatibility-parallel-scene-r47-art.mjs':scene,
      'runtime/compatibility-parallel-stock-fit-r47-art.mjs':fit,
      'runtime/compatibility-parallel-contact-r47-art.mjs':contact,
      'runtime/compatibility-parallel-resource-pigment-r47-art.mjs':pigment,
      'runtime/compatibility-parallel-host-r47-art.mjs':host,
      'runtime/boot_verified_parallel_r47_art.mjs':boot,
      'runtime/compatibility-parallel-ore-outcrop-r47-art.mjs':(ore_lane/'compatibility-six-ore-outcrop-r46.mjs').read_text(),
      'runtime/compatibility-parallel-stone-helm-r47-art.mjs':(helm_lane/'compatibility-six-stone-helm-r47.mjs').read_text(),
      'frontier-six-r47-parallel-art-pilot.html':html}
    out.mkdir(parents=True,exist_ok=True)
    for name,s in files.items():
        dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(s)
    # Protect source route lineage and all source assets from modifications.
    assert all(sha(base/name)==d for name,d in PIN.items())
    return {'schema':'vc-r47-parallel-art-detached-compose/1','scope':'source-only exact parallel R46 route derivation; native pack/manifest unchanged; no stage/engine/browser/deployment','prior_stage_sha256':PIN['parallel-pilot-stage-receipt.json'],'native_profile':m['profile'],'native_geometry':m['geometry'],'native_model':m['model'],'native_pack_sha256':m['pack']['sha256'],'native_manifest_sha256':PIN['parallel-pilot-manifest-r46.json'],'route':'frontier-six-r47-parallel-art-pilot.html','new_files':{name:{'sha256':sha(out/name),'bytes':(out/name).stat().st_size} for name in files},'old_route_unchanged':True,'required_new_assets':[{'path':'assets/landscape/photo-ore-cluster.glb','sha256':ore.SRC_SHA,'bytes':250652},{'path':'assets/roles/donor-man-at-arms.glb','sha256':helm.SOURCE_SHA,'bytes':1255176}]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');p.add_argument('--ore-lane',default=str(ORE));p.add_argument('--helm-lane',default=str(HELM));a=p.parse_args();r=compose(a.base,a.out,a.ore_lane,a.helm_lane);Path(a.out).joinpath('compose-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
