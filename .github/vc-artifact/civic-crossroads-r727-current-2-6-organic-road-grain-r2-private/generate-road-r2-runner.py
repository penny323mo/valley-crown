from pathlib import Path
import sys,hashlib
prior,out=map(Path,sys.argv[1:3]);H=lambda b:hashlib.sha256(b).hexdigest();b=prior.read_bytes();assert H(b)=='85cee23ab29dfd0f90e2679c7ebeb9a26622d194d2c9e99d47ca4ede3542e0a1';s=b.decode()
def R(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
R('7fb0ae68e2a29f7493d0e9145d8f32c71faa5fa2a70fef815e6e8621bf2c3482','004062be2b72ed2f0329d639f36a16bff77f3fca7772e3e5e9b5f33b86fe0fb6')
R('vc-count-current-organic-road-frozen-native-ab/1','vc-count-current-organic-road-grain-frozen-native-ab-r2/1')
R("'actualUnknownAndNonReservedUnchanged']", "'actualUnknownAndNonReservedUnchanged','actualOrganicRoadPreservesBaselineGrain']")
R('rec.pixel={changedOver12:changed,','''// Independent local luma residual within a fully interior projected
// actual road ROI. This is a bounded texture-retention witness, not a
// substitute for human review of the authentic original close crops.
const lum=(a,i)=>.2126*a[i*4]+.7152*a[i*4+1]+.0722*a[i*4+2];const grain=[0,0];let grainPixels=0;
for(let y=1;y<389;y++)for(let x=1;x<843;x++){const i=y*844+x,j=[i-845,i-844,i-843,i-1,i,i+1,i+843,i+844,i+845];if(!j.every(p=>bitmap[p]))continue;grainPixels++;for(let k=0;k<2;k++){const a=im[k].data,mu=j.reduce((n,p)=>n+lum(a,p),0)/9;grain[k]+=Math.abs(lum(a,i)-mu);}}
const grainMean=grain.map(v=>v/Math.max(1,grainPixels));const grainRatio=grainMean[1]/Math.max(.0001,grainMean[0]);rec.pixel={actual_road_interior_grain_pixels:grainPixels,actual_road_interior_grain_luma_mean:grainMean,actual_road_interior_grain_ratio:grainRatio,changedOver12:changed,''')
R('A(inside>=150&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))&&nonblank.every(s=>s.size>60));','A(inside>=150&&changed<844*390*.30&&outside<=Math.max(30,Math.ceil(changed*.02))&&nonblank.every(s=>s.size>60)&&grainPixels>=100&&grainRatio>=.82&&grainRatio<=1.4);')
out.write_bytes(s.encode());print(len(s.encode()),H(s.encode()))
