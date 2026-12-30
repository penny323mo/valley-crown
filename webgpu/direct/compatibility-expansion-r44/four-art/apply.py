from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
TERRAIN='compatibility-expansion-r39-habitat-terrain.mjs'
ROAD='compatibility-earthwork-r37.mjs'
R44='compatibility-expansion-r44-cartway-terrain.mjs'
R44_ROAD='compatibility-earthwork-r44.mjs'
PINS={TERRAIN:'046e5b97913142103310d600adcece7b08d59e14a1eb760d758b90c4e81b9b3f',ROAD:'713a8eff9a6f01e1f0bcfa9ccd04e30f7621fce05303818eabb22559a4000ff6'}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R44 expected exact source occurrence {a[:96]}')
 return s.replace(a,b,1)
def transform_scene(s):
 return once(s,'"./'+TERRAIN+'"','"./'+R44+'"')
def overlay(src):
 for p,v in PINS.items():
  if hashlib.sha256((src/'runtime'/p).read_bytes()).hexdigest()!=v:raise ValueError(f'R44 inherited exact source pin {p}')
 t=(src/'runtime'/TERRAIN).read_text()
 t=once(t,"'./"+ROAD+"'","'./"+R44_ROAD+"'")
 # Evidence marker describes material configuration only; runtime rendering
 # and user-visible improvement require separately captured same-camera proof.
 old='actualR37OchreGravelAndCutClay:{actualPhotoBodyWeight:.50,actualPhotoTreadWeight:.32,actualWornMineralCrownAndDarkMeasuredTread:true,actualGranularExistingNativeBedAndTread:true,actualSameNativeCurrentReservedMask:true,actualSameExactLicensedPhotoBindings:true}'
 new="actualR44LimestoneAndWheelClay:{schema:'vc-r44-limestone-cartway/1',actualPhotoBodyWeight:.43,actualPhotoTreadWeight:.23,actualNativeCrownAndMeasuredTread:true,actualSameNativeCurrentReservedMask:true,actualSameExactLicensedPhotoBindings:true,actualNoNewSamplerDrawGeometryOrGameplay:true,actualSameCrossSectionAlpha:true,visualAdmission:false}"
 t=once(t,old,new)
 return {'runtime/'+R44:t.encode(),'runtime/'+R44_ROAD:(HERE/R44_ROAD).read_bytes()}
