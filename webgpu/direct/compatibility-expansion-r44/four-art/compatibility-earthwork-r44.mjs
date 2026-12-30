// R44 worn limestone cartway: preserve the native measured road silhouette.
// No new road axis, sampler, UV, geometry, collision or gameplay data.
import {color,vec3,float,mix,smoothstep,clamp} from 'three/tsl';
import * as T from 'three/webgpu';

const tint=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
export function nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather}){
 const limestone=tint(.72,.68,.57),roadEarth=tint(.49,.455,.39),dryClay=tint(.36,.28,.20),wetClay=tint(.23,.19,.145);
 // Real licensed texture differences form mineral/crushed grit and fines.
 // Contrast survives the source mipmaps at the default oblique camera.
 const grain=clamp(trackLum.sub(roadLum).mul(1.70).add(shoulderLum.sub(trackLum).mul(1.03)),-.28,.30);
 const dust=smoothstep(.075,.36,roadLum);
 const photo=mix(roadBroad,phTrack,.61).mul(vec3(1.08,1.02,.91));
 const tread=wheelCov.max(rutCov.mul(.83));
 const treadCore=smoothstep(.10,.72,tread);
 const exposedGrit=smoothstep(.005,.18,grain);
 const crown=mix(mix(roadEarth,limestone,dust.mul(.80)),photo,.43);
 const granular=mix(crown,limestone,exposedGrit.mul(.43)).mul(float(1).add(grain.mul(1.12)));
 // Top of crushed gravel is pale and desaturated; actual wheel-cut clay
 // retains warmer hues and its own rain-related value. Never paint an
 // imaginary second wheel channel or a full uniform border.
 const treadBody=mix(mix(dryClay,wetClay,laneWeather.mul(.70)),photo,.23).mul(float(1).add(grain.mul(.63)));
 const body=mix(granular,treadBody,treadCore.mul(.98));
 const coverage=scuffedBed.max(sideCov.mul(.26)).mul(reserved).mul(valid);
 const edge=smoothstep(.04,.76,bedCore);
 const breakup=float(.46).add(smoothstep(.055,.33,shoulderLum).mul(.54));
 const alpha=coverage.mul(mix(.30,.99,edge)).mul(breakup);
 return {tone:mix(tone,body,alpha),coverage,tread,grain};
}

const sat=x=>Math.max(0,Math.min(1,x));
const sm=(a,b,x)=>{const t=sat((x-a)/(b-a));return t*t*(3-2*t);};
const mix1=(x,y,k)=>x+(y-x)*k;
const vMix=(x,y,k)=>x.map((v,i)=>mix1(v,y[i],k));
const linear=xs=>xs.map(s=>s<.04045?s/12.92:((s+.055)/1.055)**2.4);
export function cartwayScalar(i){
 const vals=[...i.tone,i.bedCore,i.scuffedBed,i.sideCov,i.rutCov,i.wheelCov,i.reserved,i.valid,i.trackLum,i.roadLum,i.shoulderLum,...i.roadBroad,...i.phTrack,i.laneWeather];
 if(vals.some(x=>!Number.isFinite(x)||x<0||x>1))throw Error('native cartway scalar input');
 const limestone=linear([.72,.68,.57]),roadEarth=linear([.49,.455,.39]),dryClay=linear([.36,.28,.20]),wetClay=linear([.23,.19,.145]);
 const grain=Math.max(-.28,Math.min(.30,(i.trackLum-i.roadLum)*1.70+(i.shoulderLum-i.trackLum)*1.03));
 const dust=sm(.075,.36,i.roadLum),photo=vMix(i.roadBroad,i.phTrack,.61).map((x,j)=>x*[1.08,1.02,.91][j]);
 const tread=Math.max(i.wheelCov,i.rutCov*.83),treadCore=sm(.10,.72,tread),exposedGrit=sm(.005,.18,grain);
 const crown=vMix(vMix(roadEarth,limestone,dust*.80),photo,.43);
 const granular=vMix(crown,limestone,exposedGrit*.43).map(x=>x*(1+grain*1.12));
 const treadBody=vMix(vMix(dryClay,wetClay,i.laneWeather*.70),photo,.23).map(x=>x*(1+grain*.63));
 const body=vMix(granular,treadBody,treadCore*.98),coverage=Math.max(i.scuffedBed,i.sideCov*.26)*i.reserved*i.valid;
 const edge=sm(.04,.76,i.bedCore),breakup=.46+sm(.055,.33,i.shoulderLum)*.54,alpha=coverage*mix1(.30,.99,edge)*breakup;
 return {tone:vMix(i.tone,body,alpha),coverage,tread,grain,alpha,body};
}
