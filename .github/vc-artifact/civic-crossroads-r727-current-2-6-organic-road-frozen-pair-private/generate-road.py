from pathlib import Path
import hashlib,sys,json
base,approved,out=map(Path,sys.argv[1:4]);H=lambda b:hashlib.sha256(b).hexdigest()
b=base.read_bytes();a=approved.read_bytes()
assert H(b)=='c134e48ea22ea5520aacfca5f06bb0ef240aad17344c25a30c6f7e0c0370d9df'
assert H(a)=='477069791c0490ce49197bffac811c4d09d750e8a9fc0e09e31ee5ee20c7d588'
s=b.decode();v=a.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('let R=null,C=null,total=float(0);','let R=null,C=null,total=float(0),dRoadX=vec4(0),dRoadZ=vec4(0),dWeightX=float(0),dWeightZ=float(0);')
R('positionWorld,uniform,vec2,vec3,float,','positionWorld,uniform,vec2,vec3,vec4,float,')
R('const roadSample=texture(road,sample).mul(weight),courtSample=texture(court,sample).mul(weight);R=R===null?roadSample:R.add(roadSample);C=C===null?courtSample:C.add(courtSample);total=total.add(weight);','''const nativeRoad=texture(road,sample),roadSample=nativeRoad.mul(weight),courtSample=texture(court,sample).mul(weight);R=R===null?roadSample:R.add(roadSample);C=C===null?courtSample:C.add(courtSample);total=total.add(weight);
  // Analytic same-cell radial gradient with the exact already-fetched samples.
  // xx/zz are local metric-scale coordinates in either square or true hex.
  const dwx=w.mul(xx).mul(-4/(SUPPORT*SUPPORT)),dwz=w.mul(zz).mul(-4/(SUPPORT*SUPPORT));dRoadX=dRoadX.add(nativeRoad.mul(dwx));dRoadZ=dRoadZ.add(nativeRoad.mul(dwz));dWeightX=dWeightX.add(dwx);dWeightZ=dWeightZ.add(dwz);''')
R('R=R.div(total.max(.000001)).mul(inside);C=C.div(total.max(.000001)).mul(inside);','''const normalizedRoad=R.div(total.max(.000001)),gradientX=dRoadX.sub(normalizedRoad.mul(dWeightX)).div(total.max(.000001)).mul(inside).div(.85),gradientZ=dRoadZ.sub(normalizedRoad.mul(dWeightZ)).div(total.max(.000001)).mul(inside).div(.85);
 R=normalizedRoad.mul(inside);C=C.div(total.max(.000001)).mul(inside);''')
# Exact admitted R727 organic road source, same licensed photo and source channels,
# adapt q to the prior count renderer's world-space rot2, never local axial q.
# Original baseline grass and paid/gate court blending remain byte-equivalent.
road=v[v.index(' // Actual bed/rut/verge/wheel channels constrain'):v.index(' // Finite difference of the exact native road profile')]
road=road.replace('q.mul(.67)','rot2.mul(.67)').replace('q.mul(.125)','rot2.mul(.125)')
assert 'q.mul(' not in road
R(' const paid=step(.5,A.b),gate=step(.5,A.a),',''' const roadSupport=valid.mul(reserved).mul(inside).mul(step(.000001,bed.max(rut).max(verge).max(wheel)));
 let organicTone,organicBed,organicWheel,organicSide,organicRut;
 {
'''+road+''' organicTone=tone;organicBed=bedCore;organicWheel=wheelCov;organicSide=sideCov;organicRut=rutCov;
 }
 tone=mix(tone,organicTone,roadSupport);
 const paid=step(.5,A.b),gate=step(.5,A.a),''')
R('const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight);','''const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),priorSoilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight),organicSoilWeight=organicBed.mul(.55).max(organicWheel).max(earthWeight),soilWeight=mix(priorSoilWeight,organicSoilWeight,roadSupport);''')
R('interiorN=mix(grassN,earthN,soilWeight),finalN=mix(interiorN,texture(norm,sUV).xyz,stoneWeight);','''interiorN=mix(grassN,earthN,soilWeight);
 const reliefWeight=roadSupport.mul(organicBed.max(organicSide)).mul(float(1).sub(stoneWeight.max(earthWeight)));
 // Exact height coefficients from admitted 4P, analytic derivative within
 // immutable vcCell; no neighboring crop source reads/no height displacement.
 const profile=vec4(.040,-.029,.012,-.036);
 const xSlope=dot(gradientX,profile),zSlope=dot(gradientZ,profile);
 const shapedN=vec3(clamp(interiorN.x.sub(xSlope.mul(.48).mul(reliefWeight)),0,1),clamp(interiorN.y.sub(zSlope.mul(.48).mul(reliefWeight)),0,1),interiorN.z);
 const finalN=mix(shapedN,texture(norm,sUV).xyz,stoneWeight);''')
R("name:'VC_R215_COUNT_CONTINUOUS_PHOTO_CHROMA_PASTURE'","name:'VC_R727_COUNT_AUTHORIZED_ORGANIC_CART_TRACK'")
R('material.roughnessNode=mix(mix(float(.96),float(.85),soilWeight),stoneData.g,stoneWeight.mul(valid));','''const originalRough=mix(float(.96),float(.85),priorSoilWeight),organicRough=mix(mix(float(.97),mix(float(.94),float(.76),organicWheel),organicSoilWeight),mix(float(.88),float(.74),organicWheel),reliefWeight.mul(.72));
 material.roughnessNode=mix(mix(originalRough,organicRough,roadSupport),stoneData.g,stoneWeight.mul(valid));''')
R('material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid));','material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid)).mul(float(1).sub(organicWheel.mul(roadSupport).mul(.06))).mul(float(1).sub(organicRut.mul(reliefWeight).mul(.09)));')
R("return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',","return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',actualOrganicCountRoad:true,actualRoadReliefSameCellAnalytic:true,actualUnknownAndNonReservedUnchanged:true,")
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
