from pathlib import Path
import sys,hashlib
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes();assert H(b)=='7fb0ae68e2a29f7493d0e9145d8f32c71faa5fa2a70fef815e6e8621bf2c3482';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('let organicTone,organicBed,organicWheel,organicSide,organicRut;','let organicTone,organicBed,organicWheel,organicSide,organicRut,organicRoadLum;')
R('organicTone=tone;organicBed=bedCore;organicWheel=wheelCov;organicSide=sideCov;organicRut=rutCov;','organicTone=tone;organicBed=bedCore;organicWheel=wheelCov;organicSide=sideCov;organicRut=rutCov;organicRoadLum=roadLum;')
R('tone=mix(tone,organicTone,roadSupport);','''// Keep the entire baseline grain at the native verge/weak bed. The
 // authored ochre/rut finish only contributes in the continuous physical
 // bed and existing compacted rut/wheel support, never across cell/fog
 // boundaries. No new tracks or texture sources.
 const centerCoverage=smoothstep(.34,.90,bed).mul(float(.40).add(smoothstep(.15,.75,rut.max(wheel.mul(.80))).mul(.60)));
 const appearanceWeight=roadSupport.mul(centerCoverage).mul(.54);
 const exactPhotoGrain=clamp(trackLum.sub(organicRoadLum).mul(.75),-.11,.11);
 const coherentGrainTone=organicTone.mul(float(1).add(exactPhotoGrain));
 tone=mix(tone,coherentGrainTone,appearanceWeight);''')
R('soilWeight=mix(priorSoilWeight,organicSoilWeight,roadSupport);','soilWeight=mix(priorSoilWeight,organicSoilWeight,appearanceWeight);')
R('const reliefWeight=roadSupport.mul(organicBed.max(organicSide))','const reliefWeight=appearanceWeight.mul(organicBed.max(organicSide))')
R("name:'VC_R727_COUNT_AUTHORIZED_ORGANIC_CART_TRACK'","name:'VC_R727_COUNT_AUTHORIZED_ORGANIC_CART_TRACK_BASELINE_GRAIN'")
R('mix(originalRough,organicRough,roadSupport)','mix(originalRough,organicRough,appearanceWeight)')
R('organicWheel.mul(roadSupport).mul(.06)','organicWheel.mul(appearanceWeight).mul(.06)')
R('actualUnknownAndNonReservedUnchanged:true,','actualUnknownAndNonReservedUnchanged:true,actualOrganicRoadPreservesBaselineGrain:true,')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
