#!/usr/bin/env python3
"""Read-only dry Timber route and exact local source/provenance checks."""
import hashlib,json,subprocess,importlib.util
from pathlib import Path
from apply import PINS,BASE_MANIFEST_SHA,overlay,transform_scene
here=Path(__file__).resolve().parent
src=Path('/tmp/vc-r46-qualified/package');native=Path('/tmp/vc-r39-work/native/project');repo=Path('/tmp/vc-r32-repo')
def sha(b):return hashlib.sha256(b).hexdigest()
def dig(p):return sha(p.read_bytes())
nt={
 'frontier_v17_civic_crossroads_timber_match.gd':'0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691',
 'frontier_v15_civic_crossroads_geometry.gd':'069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1',
 'frontier_v19_civic_crossroads_product_versions.gd':'102005e794959ea4b2cc80b5634d0e88e91269d22fb86b11c8be0dadd827ec7d',
 'frontier_v21_crossroads_webgpu_bridge.gd':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b'
}
def read(name):return (native/name).read_text()
checks=[]
def ck(v,label):
 if not v:raise AssertionError(label)
 checks.append(label)
ck(dig(src.parent/'manifest.json')==BASE_MANIFEST_SHA and all(dig(src/n)==v for n,v in PINS.items()),'exact frozen R46 source package and all eight lane pins')
ck(all(dig(native/n)==v for n,v in nt.items()),'exact reviewed Timber/geometry/bridge source pins')
m=read('frontier_v17_civic_crossroads_timber_match.gd');g=read('frontier_v15_civic_crossroads_geometry.gd');vers=read('frontier_v19_civic_crossroads_product_versions.gd');br=read('frontier_v21_crossroads_webgpu_bridge.gd')
ck('const TimberModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")' in vers and 'const TIMBER=3' in vers and 'g.sim.get_script()==Versions.TimberModel' in br,'exact lineage3 Timber typed model')
ck('landscape_profile!="plain"' in m and 'map.landscape_profile=="plain"' in m and 'OpenMap=preload("res://frontier_v15_civic_crossroads_geometry.gd")' in m,'Timber model admits only plain map')
ck('pond_cells.clear();pond_centers.clear()' in g and 'if landscape_profile=="river" and' in g and g.count('pond_cells[p]=-1')==1 and 'if landscape_profile=="ponds" and not _make_balanced_ponds()' in g,'native geometry inserts water only explicit other landscape')
ck('data[i]=2 if g.sim.map.pond_cells.has(q)' in br,'native known-water code derives only actual native pond cells')
head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()
tracked={}
for f in ('track_photo.jpg','MEADOW-PHOTO-PROVENANCE.json'):
 name='rebuild/art/civic/'+f
 b=subprocess.check_output(['git','-C',str(repo),'show','HEAD:'+name]);blob=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD:'+name]).decode().strip()
 expected=PINS['assets/terrain-pbr/'+f]
 ck(sha(b)==expected,'tracked repo '+f+' equals staged exact licensed source')
 tracked[name]={'blob':blob,'sha256':expected,'bytes':len(b)}
outputs=overlay(src)
baseline=(src/'runtime/compatibility-expansion-r46-scene.mjs').read_text()
result=transform_scene(baseline)
ck(all((here/'generated'/n).read_bytes()==b for n,b in outputs.items()) and (here/'generated/runtime/compatibility-expansion-r47-water-scene.mjs').read_text()==result,'exact overlay reproducible')
base_terrain=(src/'runtime/compatibility-expansion-r46-groundcover-terrain.mjs').read_text()
candidate=outputs['runtime/compatibility-expansion-r47-water-source-terrain.mjs'].decode()
insertion=" const actualR47ShoreSedimentSource=Object.freeze({schema:'vc-r47-shared-pbr-track-photo/1',sha256:pins.track_photo.sha,bytes:pins.track_photo.bytes,borrowedExistingVerifiedTexture:true,photo:track});\n return {material,actualRidgeToePastureSource,actualR47ShoreSedimentSource,update(s){"
ck(candidate.replace(insertion,' return {material,actualRidgeToePastureSource,update(s){')==base_terrain,'entire original land/road/bank shader bytes preserved, only source reference added')
ck('hasR47NativeCurrentWater(s,shore)&&' in result and 'if(validR47SedimentSource(source))' in result,'water material lazily created only after genuine current group; no dry graph construction')
ck('actualR47WaterSurface=r47ShoreEvidence.read' in result and result.index('actualR47WaterSurface=r47ShoreEvidence.read')>result.index('const actualR38GroundViewSubset=r38GroundView.afterUpdate') and result.index('currentTerrainArt:terrainArt,actualR47WaterSurface')>result.index('renderer.render(scene,cam);diagnosticTrace?.mark("render-call-return",s)'),'current water submission evidence read after camera compaction and returned only after actual render submission')
# Other source lane transforms commute with these independent anchors.
facility=Path('/tmp/vc-r47-prep/four-facility-art/apply.py')
spec=importlib.util.spec_from_file_location('other_facility',facility);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
ck(transform_scene(mod.transform_scene(baseline))==mod.transform_scene(result),'four-facility art scene transform commutes exactly')
print(json.dumps({'pass':True,'checks':len(checks),'cases':checks,'native_source_pins':nt,'base_manifest_sha256':BASE_MANIFEST_SHA,'tracked_repo_head':head,'tracked_existing_assets':tracked,'current_exact_Timber_plain_has_no_native_water_source_by_setup':True,'actual_rendered_water_evidence':False,'scope':'read-only source inspection and exact source transform replay; no actual native runtime or water screenshot'},indent=2))
