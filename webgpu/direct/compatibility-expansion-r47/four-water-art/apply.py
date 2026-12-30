from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
OLD_TERRAIN='compatibility-expansion-r46-groundcover-terrain.mjs'
NEW_TERRAIN='compatibility-expansion-r47-water-source-terrain.mjs'
WATER='compatibility-water-material-r47.mjs'
EVIDENCE='compatibility-water-evidence-r47.mjs'
PINS={
 'runtime/compatibility-expansion-r46-scene.mjs':'88007c819a95e52c6b68005b482d1a2c65362875ebac4828fa169a03071794ca',
 'runtime/'+OLD_TERRAIN:'175191b30df947f052ae31ab2bdb02a5c854bc8b6f2fbcc95f4ec0d3b120f268',
 'runtime/compatibility-native-water-r39.mjs':'fdfedee2e1a9d7ba374232b0480381f1262bc713cee83c4b0f0660b9e3c9a010',
 'runtime/compatibility-r21-sparse-shore.mjs':'b648320d9fca8d555f4a323f3642b9d25c91926024e0e9fa13be6fd7a1cf815c',
 'runtime/compatibility-r42-native-ground-cache.mjs':'c1884f0ba72f72983729b86679d83d2692e0e984d8944379111d70ee8745920e',
 'runtime/compatibility-r38-ground-view-subset.mjs':'bec09545746bb04510bab2799571bcee753484b88590e774e1db7ccfa72c92d3',
 'assets/terrain-pbr/track_photo.jpg':'cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08',
 'assets/terrain-pbr/MEADOW-PHOTO-PROVENANCE.json':'9f5150840a7ef544c197f0125aa890f68169461eecac4981e3382472fd0dfde3'
}
BASE_MANIFEST_SHA='94c535156fe0825b732370ea900d9f108541984268fb4c5dda8ef8c18a724e54'
def sha(b):return hashlib.sha256(b).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R47 exact water anchor mismatch: '+a[:100])
 return s.replace(a,b,1)
def transform_scene(s):
 # Compose only exact independent anchors; root validates original R46
 # manifest; other facility/asset lane transforms commute with this lane.
 s=once(s,'"./'+OLD_TERRAIN+'"','"./'+NEW_TERRAIN+'"')
 s=once(s,'import {createR12CurrentWaterMaterial} from "./compatibility-native-water-r39.mjs";','import {createR12CurrentWaterMaterial} from "./compatibility-native-water-r39.mjs";\nimport {createR47CurrentWaterMaterial,validR47SedimentSource,R47_WATER_SCHEMA} from "./'+WATER+'";\nimport {createR47WaterEvidence,hasR47NativeCurrentWater} from "./'+EVIDENCE+'";')
 s=once(s,'const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T);','const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T),r47ShoreEvidence=createR47WaterEvidence();')
 s=once(s,'  const shore=r21Shore.apply(geometry,s);','''  const shore=r21Shore.apply(geometry,s);
  // The exact current Timber plain map has no water. Do not even create
  // the new water graph on dry openings, or touch the existing bank/road
  // shader. If a qualified native water group is exposed, borrow the
  // already-decoded exact PBR source once; terrain owner keeps disposal.
  if(hasR47NativeCurrentWater(s,shore)&&mats[1].userData.actualR47WaterSource?.schema!==R47_WATER_SCHEMA){
   const source=newTerrain?.actualR47ShoreSedimentSource;
   if(validR47SedimentSource(source)){const water=createR47CurrentWaterMaterial(source);mats[1].dispose();mats[1]=water;}
  }''')
 # Read-only inspection AFTER R38 has restored/compacted group index buffer.
 # Attach only after actual renderer.render returns as inherited receipt.
 anchor='  const actualR38GroundViewSubset=r38GroundView.afterUpdate(cam,terrainInfo?.nativeMapGeometry?.actualRendererQualified===true&&newTerrain?.material===mats[0]&&terrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG",terrainInfo);'
 s=once(s,anchor,anchor+'\n  const actualR47WaterSurface=r47ShoreEvidence.read(s,terrain.geometry,terrainInfo?.actualR12CurrentShoreline,mats[1],actualR38GroundViewSubset);')
 s=once(s,'currentTerrainArt:terrainArt,actualR37ConfiguredRiverMaterial:','currentTerrainArt:terrainArt,actualR47WaterSurface,actualR37ConfiguredRiverMaterial:')
 return s
def overlay(src):
 src=Path(src)
 for p,v in PINS.items():
  if sha((src/p).read_bytes())!=v:raise ValueError('R47 original source/asset pin '+p)
 credit=json.loads((src/'assets/terrain-pbr/MEADOW-PHOTO-PROVENANCE.json').read_text())['track_photo']
 if credit['author']!='Rob Tuytel' or credit['license']!='CC0 1.0' or credit['derived_sha256']!=PINS['assets/terrain-pbr/track_photo.jpg'] or (src/'assets/terrain-pbr/track_photo.jpg').stat().st_size!=157672:raise ValueError('R47 exact licensed photo provenance')
 # Only lend an immutable descriptor of the exact existing loaded source;
 # the entire land, shoreline-bank, road shading graph remains byte-exact.
 t=(src/'runtime'/OLD_TERRAIN).read_text()
 t=once(t,' return {material,actualRidgeToePastureSource,update(s){',''' const actualR47ShoreSedimentSource=Object.freeze({schema:'vc-r47-shared-pbr-track-photo/1',sha256:pins.track_photo.sha,bytes:pins.track_photo.bytes,borrowedExistingVerifiedTexture:true,photo:track});
 return {material,actualRidgeToePastureSource,actualR47ShoreSedimentSource,update(s){''')
 return {'runtime/'+NEW_TERRAIN:t.encode(),'runtime/'+WATER:(HERE/WATER).read_bytes(),'runtime/'+EVIDENCE:(HERE/EVIDENCE).read_bytes()}
if __name__=='__main__':
 src=Path(sys.argv[1]);out=Path(sys.argv[2])
 if src.resolve()==out.resolve() or src.resolve() in out.resolve().parents:raise ValueError('do not edit exact base')
 paths=overlay(src)
 paths['runtime/compatibility-expansion-r47-water-scene.mjs']=transform_scene((src/'runtime/compatibility-expansion-r46-scene.mjs').read_text()).encode()
 if any((out/n).exists() for n in paths):raise ValueError('refusing overwrite')
 for n,data in paths.items():
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
 print(json.dumps({'scope':'R47 source-only exact dry Timber dormant water material and receipt','base_manifest_sha256':BASE_MANIFEST_SHA,'input_pins':PINS,'generated':{n:sha(d) for n,d in paths.items()},'added_meshes':0,'additional_water_sampler_bindings_when_qualified':1,'existing_photo_reused':True,'no_extra_texture_download_or_decoding':True},indent=2))
