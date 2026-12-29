// R37 layered ochre-gravel cartway with dark wheel-cut clay, using only the admitted native
// reserved channel footprint and the same exact licensed photo samples.
// No generated track axis, terrain class or additional sampler/draw.
import {color,vec3,float,mix,smoothstep,clamp} from 'three/tsl';
import * as T from 'three/webgpu';

const tint=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
export function nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather}){
 const aggregate=tint(.67,.57,.40),dryEarth=tint(.49,.38,.255),moistEarth=tint(.315,.237,.166),darkEarth=tint(.225,.178,.12);
 const grain=clamp(trackLum.sub(roadLum).mul(1.69).add(shoulderLum.sub(trackLum).mul(1.06)),-.27,.29);
 const dust=smoothstep(.085,.39,roadLum);
 const photo=mix(roadBroad,phTrack,.69).mul(vec3(1.04,.91,.76));
 const tread=wheelCov.max(rutCov.mul(.83));
 const treadCore=smoothstep(.12,.83,tread);
 // Real texture color, not monochrome airbrushed strips. The mid-scale
 // aggregate forms irregular exposed grit and fines at normal RTS zoom.
 const exposedGrit=smoothstep(.018,.20,grain);
 const crown=mix(mix(dryEarth,aggregate,dust.mul(.61)),photo,.50);
 const granular=mix(crown,aggregate,exposedGrit.mul(.32)).mul(float(1).add(grain.mul(1.12)));
 // Weathered compacted fines, less extreme dark stripe than earlier art.
 // Rain darkens the actual wheel channel, never draws another lane.
 const treadBody=mix(mix(moistEarth,darkEarth,laneWeather.mul(.68)),photo,.32).mul(float(1).add(grain.mul(.58)));
 const body=mix(granular,treadBody,treadCore.mul(.94));
 const coverage=scuffedBed.max(sideCov.mul(.26)).mul(reserved).mul(valid);
 const edge=smoothstep(.04,.76,bedCore);
 // Local grain interrupts the edge rather than painting a white border.
 const breakup=float(.46).add(smoothstep(.055,.33,shoulderLum).mul(.54));
 const alpha=coverage.mul(mix(.30,.99,edge)).mul(breakup);
 return {tone:mix(tone,body,alpha),coverage,tread,grain};
}

const sat=x=>Math.max(0,Math.min(1,x));
const sm=(a,b,x)=>{const t=sat((x-a)/(b-a));return t*t*(3-2*t)};
const mix1=(x,y,k)=>x+(y-x)*k;
const vMix=(x,y,k)=>x.map((v,i)=>mix1(v,y[i],k));
const linear=xs=>xs.map(s=>s<.04045?s/12.92:((s+.055)/1.055)**2.4);
export function cartwayScalar(i){
 const values=[...i.tone,i.bedCore,i.scuffedBed,i.sideCov,i.rutCov,i.wheelCov,i.reserved,i.valid,i.trackLum,i.roadLum,i.shoulderLum,...i.roadBroad,...i.phTrack,i.laneWeather];
 if(values.some(x=>!Number.isFinite(x)||x<0||x>1))throw Error('native cartway scalar input');
 const aggregate=linear([.67,.57,.40]),dryEarth=linear([.49,.38,.255]),moistEarth=linear([.315,.237,.166]),darkEarth=linear([.225,.178,.12]);
 const grain=Math.max(-.27,Math.min(.29,(i.trackLum-i.roadLum)*1.69+(i.shoulderLum-i.trackLum)*1.06));
 const dust=sm(.085,.39,i.roadLum),photo=vMix(i.roadBroad,i.phTrack,.69).map((x,j)=>x*[1.04,.91,.76][j]);
 const tread=Math.max(i.wheelCov,i.rutCov*.83),treadCore=sm(.12,.83,tread),exposedGrit=sm(.018,.20,grain);
 const crown=vMix(vMix(dryEarth,aggregate,dust*.61),photo,.50);
 const granular=vMix(crown,aggregate,exposedGrit*.32).map(x=>x*(1+grain*1.12));
 const treadBody=vMix(vMix(moistEarth,darkEarth,i.laneWeather*.68),photo,.32).map(x=>x*(1+grain*.58));
 const body=vMix(granular,treadBody,treadCore*.94),coverage=Math.max(i.scuffedBed,i.sideCov*.26)*i.reserved*i.valid;
 const edge=sm(.04,.76,i.bedCore),breakup=.46+sm(.055,.33,i.shoulderLum)*.54,alpha=coverage*mix1(.30,.99,edge)*breakup;
 return {tone:vMix(i.tone,body,alpha),coverage,tread,grain,alpha,body};
}
