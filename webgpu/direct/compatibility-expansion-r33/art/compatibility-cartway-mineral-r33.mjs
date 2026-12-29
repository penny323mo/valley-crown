// Mature actual native cartway. Wheel/bed authority from the existing Godot
// 3x producer, never derive a lane from screen geometry or an invented axis.
// Replace prior overpaint with strongly readable mineral crown, damp clay
// wear, and uneven grass fringe. No new sampler, texture, object or collision.
import {color,vec3,float,mix,smoothstep,clamp} from 'three/tsl';
import * as T from 'three/webgpu';

const tint=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));

export function nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather}){
 // Broad warm limestone/ochre aggregate, with three calibrated values:
 // light dry shoulders, weathered hard-packed crown, cool damp wheel cuts.
 // Actual tracked depression channels, no assumed pair or synthetic stripe.
 const grit=tint(.69,.62,.48),gravel=tint(.54,.49,.39),clay=tint(.31,.265,.21),damp=tint(.22,.19,.164);
 const grain=clamp(trackLum.sub(roadLum).mul(1.48).add(shoulderLum.sub(trackLum).mul(.82)),-.23,.24);
 const dust=smoothstep(.095,.35,roadLum);
 const photo=mix(roadBroad,phTrack,.46).mul(vec3(.98,.94,.85));
 const tread=wheelCov.max(rutCov.mul(.83));
 const treadCore=smoothstep(.09,.77,tread);
 const dryStone=smoothstep(.015,.16,grain);
 const hardPack=mix(mix(gravel,grit,dust.mul(.54)),photo,.34);
 const crown=mix(hardPack,grit,dryStone.mul(.52)).mul(float(1).add(grain.mul(.73)));
 // Weather is continuous across the native district, not a repeating
 // texture stripe: clay compacts under wheels, crown has exposed aggregate.
 const clayBody=mix(mix(clay,damp,laneWeather.mul(.61)),photo,.28).mul(float(1).add(grain.mul(.36)));
 const body=mix(crown,clayBody,treadCore.mul(.96));
 // Permit no overpaint beyond admitted native bed or verge. Intermittent
 // root-side green already exists in upstream tone; keep that at low
 // shoulder coverage so bare mineral road does not become a wide ribbon.
 const coverage=scuffedBed.max(sideCov.mul(.30)).mul(reserved).mul(valid);
 const edge=smoothstep(.10,.72,bedCore);
 const breakup=float(.74).add(smoothstep(.075,.32,shoulderLum).mul(.26));
 const alpha=coverage.mul(mix(.56,.98,edge)).mul(breakup);
 return {tone:mix(tone,body,alpha),coverage,tread,grain};
}

// Independent scalar evaluator of the same numeric equation; useful for
// testing real admitted footprint/wear and tone without claiming a WebGL frame.
const sat=x=>Math.max(0,Math.min(1,x));
const sm=(a,b,x)=>{const t=sat((x-a)/(b-a));return t*t*(3-2*t)};
const mix1=(x,y,k)=>x+(y-x)*k;
const vMix=(x,y,k)=>x.map((v,i)=>mix1(v,y[i],k));
const linear=xs=>xs.map(s=>s<.04045?s/12.92:((s+.055)/1.055)**2.4);
export function cartwayScalar(i){
 const values=[...i.tone,i.bedCore,i.scuffedBed,i.sideCov,i.rutCov,i.wheelCov,i.reserved,i.valid,i.trackLum,i.roadLum,i.shoulderLum,...i.roadBroad,...i.phTrack,i.laneWeather];
 if(values.some(x=>!Number.isFinite(x)||x<0||x>1))throw Error('native cartway scalar input');
 const grit=linear([.69,.62,.48]),gravel=linear([.54,.49,.39]),clay=linear([.31,.265,.21]),damp=linear([.22,.19,.164]);
 const grain=Math.max(-.23,Math.min(.24,(i.trackLum-i.roadLum)*1.48+(i.shoulderLum-i.trackLum)*.82));
 const dust=sm(.095,.35,i.roadLum),photo=vMix(i.roadBroad,i.phTrack,.46).map((x,j)=>x*[.98,.94,.85][j]);
 const tread=Math.max(i.wheelCov,i.rutCov*.83),treadCore=sm(.09,.77,tread),dryStone=sm(.015,.16,grain);
 const hardPack=vMix(vMix(gravel,grit,dust*.54),photo,.34);
 const crown=vMix(hardPack,grit,dryStone*.52).map(x=>x*(1+grain*.73));
 const clayBody=vMix(vMix(clay,damp,i.laneWeather*.61),photo,.28).map(x=>x*(1+grain*.36));
 const body=vMix(crown,clayBody,treadCore*.96),coverage=Math.max(i.scuffedBed,i.sideCov*.30)*i.reserved*i.valid;
 const edge=sm(.1,.72,i.bedCore),breakup=.74+sm(.075,.32,i.shoulderLum)*.26,alpha=coverage*mix1(.56,.98,edge)*breakup;
 return {tone:vMix(i.tone,body,alpha),coverage,tread,grain,alpha,body};
}
