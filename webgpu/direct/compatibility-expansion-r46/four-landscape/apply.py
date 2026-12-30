from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
OLD_TERRAIN='compatibility-expansion-r44-cartway-terrain.mjs'
OLD_VERGES='compatibility-ecological-verges-r39.mjs'
NEW_TERRAIN='compatibility-expansion-r46-groundcover-terrain.mjs'
NEW_VERGES='compatibility-ecological-verges-r46.mjs'
GEOMETRY='compatibility-groundcover-r46.mjs'
MATERIAL='compatibility-groundcover-material-r46.mjs'
PALETTE='compatibility-groundcover-palette-r46.mjs'
PINS={
 'runtime/'+OLD_TERRAIN:'99c297c536576ce5ffb51eb8e0056bb81db2f42577ed6a2f144de8fcc18c352b',
 'runtime/'+OLD_VERGES:'2f37eea95eb11c620a4a7a92b759c72e35f25fa5ea58bfb81d0265fd29b12385',
 'runtime/meadow-turf-r39.mjs':'384e14ffabe14201037b7aa722b35a6c1c5ba25075647d4c30529652a4df97e0',
 'runtime/landscape-fields-r39.mjs':'e7b7bffb8654ae329bcfb1a70eb5e8ff1eaf665fecec010b12be5614d353c1ac',
 'assets/terrain-pbr/meadow_photo.jpg':'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',
 'assets/terrain-pbr/MEADOW-PHOTO-PROVENANCE.json':'9f5150840a7ef544c197f0125aa890f68169461eecac4981e3382472fd0dfde3'}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R46 exact source anchor '+a[:110])
 return s.replace(a,b,1)
def transform_scene(s):
 s=once(s,'"./'+OLD_TERRAIN+'"','"./'+NEW_TERRAIN+'"')
 s=once(s,'"./'+OLD_VERGES+'"','"./'+NEW_VERGES+'"')
 s=once(s,'tufts=combined?createCurrentTufts({renderer,scene}):null','tufts=combined?createCurrentTufts({renderer,scene,software:r28bQuality.software===true}):null')
 return s
def overlay(src):
 src=Path(src)
 for p,v in PINS.items():
  if hashlib.sha256((src/p).read_bytes()).hexdigest()!=v:raise ValueError('R46 exact source/asset pin '+p)
 samples=json.loads((HERE/'source-samples.json').read_bytes())
 if samples['sha256']!=PINS['assets/terrain-pbr/meadow_photo.jpg'] or samples['rgb']!=[[126,104,72],[138,117,80],[146,126,86],[154,134,92],[165,145,100],[184,161,115]]:raise ValueError('R46 derived photo palette mismatch')
 credits=json.loads((src/'assets/terrain-pbr/MEADOW-PHOTO-PROVENANCE.json').read_bytes())['meadow_photo']
 if credits['license']!='CC0 1.0' or credits['author']!='Charlotte Baglioni' or credits['derived_sha256']!=samples['sha256']:raise ValueError('R46 exact photo license source pin')
 palette='// Existing pinned licensed source palette, no runtime asset fetch.\nexport const MEADOW_SHA='+json.dumps(samples['sha256'])+';\nexport const MEADOW_RGB=Object.freeze('+json.dumps(samples['rgb'],separators=(',',':'))+'.map(v=>Object.freeze(v)));\n'
 t=(src/'runtime'/OLD_TERRAIN).read_text()
 t=once(t,"import {landscapeFields,habitatNodes} from './landscape-fields-r39.mjs';","import {landscapeFields,habitatNodes} from './landscape-fields-r39.mjs';\nimport {r46GroundcoverMaterial} from './"+MATERIAL+"';")
 start='''  const greenBank=mix(graze,photoHue.mul(vec3(.74,1.10,.68)),.28);
  const shortPasture=mix(graze,photoHue.mul(vec3(1.03,1.04,.82)),.32);
  pasture=mix(pasture,greenBank,habitat.lush.mul(habitat.drift).mul(.71));
  pasture=mix(pasture,shortPasture,habitat.ridge.mul(.54));
  pasture=mix(pasture,photoHue,.43);'''
 t=once(t,start,'''  pasture=mix(pasture,photoHue,.43);
  const r46Groundcover=r46GroundcoverMaterial({pasture,graze,photoHue,photoClump,photoBroad,habitat,detail});
  pasture=r46Groundcover.tone;''')
 t=once(t,'actualR39SharedHabitat:{','actualR46ConnectedGroundcover:{schema:"vc-r46-connected-groundcover/1",actualExistingLicensedMeadowPhotoSHA:pins.meadow_photo.sha,actualFourExistingPhotoReadsOnly:true,actualCoherentNativeHabitatRootAndCrownCarpets:true,actualUnchangedNativePaintAndCurrentGate:true,actualNoNewTextureDrawGeometryOrGameplay:true,visualAdmission:false},actualR39SharedHabitat:{')
 v=(src/'runtime'/OLD_VERGES).read_text()
 v=once(v,"import {buildR39MeadowTurf} from './meadow-turf-r39.mjs';","import {buildR46Groundcover} from './"+GEOMETRY+"';")
 v=once(v,'function geom(){return buildR39MeadowTurf();}','function geom(software){return buildR46Groundcover(software);}')
 v=once(v,'export function createCurrentTufts({renderer,scene}){','export function createCurrentTufts({renderer,scene,software=false}){')
 v=once(v,'const g=geom(),mat=','const g=geom(software),mat=')
 v=once(v,'actualR23SevenBladeRootSkirt:true','actualR23SevenBladeRootSkirt:false')
 v=once(v,'actualR39HabitatMeadow:{actualSharedMetreWorldField:true,actualSevenFoldedBasalLeaves:true,actualSevenArchedGrassBlades:true,actualSame63TriangleBudget:g.index.count===189,','actualR46ConnectedGroundcover:{...g.userData.actualR46GroundcoverSource,actualNativeCurrentCellFitChecked:true,actualNoNewMeshTextureOrEntity:true,visualAdmission:false},actualR39HabitatMeadow:{actualSharedMetreWorldField:true,actualSevenFoldedBasalLeaves:false,actualSevenArchedGrassBlades:false,actualSame63TriangleBudget:g.index.count===189,')
 v=once(v,'actualR34LowCoherentSward:{actualLivingBlades:7,','actualR34LowCoherentSward:{actualLivingBlades:software?6:9,')
 return {'runtime/'+NEW_TERRAIN:t.encode(),'runtime/'+NEW_VERGES:v.encode(),'runtime/'+GEOMETRY:(HERE/GEOMETRY).read_bytes(),'runtime/'+MATERIAL:(HERE/MATERIAL).read_bytes(),'runtime/'+PALETTE:palette.encode()}
