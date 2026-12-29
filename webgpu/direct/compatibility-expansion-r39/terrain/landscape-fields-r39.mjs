/** Shared metre-world meadow habitat for current visible grass only.
 * Corresponding CPU rule chooses decorative clump species and density.
 * No hidden map inputs, additional samplers, or terrain/collision objects.
 */
import {sin,cos,vec2,clamp,smoothstep,float} from 'three/tsl';
const clamp01=n=>Math.max(0,Math.min(1,n));
const smooth=(a,b,x)=>{const t=clamp01((x-a)/(b-a));return t*t*(3-2*t);};
export function landscapeFields(q){
 const sx=sin(q.y.mul(.113).add(1.51)),sz=cos(q.x.mul(.074).sub(.31));
 const warp=vec2(sx,sz).mul(1.50);
 // Deeply curved wet basins and grassed ridge shoulders, not tiled blobs.
 const u=q.x.mul(.081).add(sx.mul(2.02)),v=q.y.mul(.126).add(sz.mul(1.48));
 const b=sin(u.add(v.mul(.38))),c=cos(v.sub(u.mul(.43)));
 const broadWet=clamp(b.mul(.36).add(c.mul(.14)).add(.5),0,1);
 const m=sin(u.mul(2.78).sub(v.mul(1.39)).add(b.mul(.83)));
 const n=cos(v.mul(2.18).add(u.mul(1.06)).add(c.mul(.76)));
 const midWet=clamp(m.mul(.26).add(n.mul(.24)).add(.5),0,1);
 const smallWet=sin(u.mul(7.59).add(v.mul(1.36)).add(m.mul(.69))).mul(cos(v.mul(6.10).sub(u.mul(2.08)).add(n.mul(.57)))).mul(.5).add(.5);
 const grazeScuff=sin(u.mul(9.11).add(v.mul(4.82)).add(c.mul(.71))).mul(cos(v.mul(10.08).sub(u.mul(3.31)).add(b.mul(.48)))).mul(.5).add(.5);
 return {warp,broadWet,midWet,smallWet,grazeScuff};
}
export function habitatNodes(f,wet,fallow){
 const moisture=clamp(f.broadWet.mul(.42).add(f.midWet.mul(.18)).add(f.smallWet.mul(.08)).add(wet.mul(.58)).sub(fallow.mul(.23)),0,1);
 const lush=smoothstep(.30,.70,moisture);
 const ridge=smoothstep(.35,.78,float(1).sub(moisture)).mul(float(.28).add(smoothstep(.27,.72,fallow).mul(.72)));
 const drift=smoothstep(.28,.78,f.broadWet.mul(.52).add(f.midWet.mul(.33)).add(f.smallWet.mul(.15)));
 return {moisture,lush,ridge,drift};
}
export function landscapeScalar(x,z){
 if(![x,z].every(Number.isFinite))throw Error('finite decorative coordinates');
 const sx=Math.sin(z*.113+1.51),sz=Math.cos(x*.074-.31),u=x*.081+sx*2.02,v=z*.126+sz*1.48;
 const b=Math.sin(u+v*.38),c=Math.cos(v-u*.43),m=Math.sin(u*2.78-v*1.39+b*.83),n=Math.cos(v*2.18+u*1.06+c*.76);
 return {warp:[sx*1.50,sz*1.50],broadWet:clamp01(b*.36+c*.14+.5),midWet:clamp01(m*.26+n*.24+.5),smallWet:Math.sin(u*7.59+v*1.36+m*.69)*Math.cos(v*6.10-u*2.08+n*.57)*.5+.5,grazeScuff:Math.sin(u*9.11+v*4.82+c*.71)*Math.cos(v*10.08-u*3.31+b*.48)*.5+.5};
}
export function habitatScalar(cx,cz,wet,fallow){
 if(![cx,cz].every(Number.isSafeInteger)||![wet,fallow].every(x=>Number.isFinite(x)&&x>=0&&x<=1))throw Error('native habitat inputs');
 // Exact shader q rotation/reflection and native .85m cell scale.
 const x=cx*.85,z=cz*.85,f=landscapeScalar(x*.7518+z*.6594,z*.7518-x*.6594);
 const moisture=clamp01(f.broadWet*.42+f.midWet*.18+f.smallWet*.08+wet*.58-fallow*.23),lush=smooth(.30,.70,moisture);
 const ridge=smooth(.35,.78,1-moisture)*(.28+smooth(.27,.72,fallow)*.72);
 const drift=smooth(.28,.78,f.broadWet*.52+f.midWet*.33+f.smallWet*.15);
 // Substrate and geometry share the exact broad drift; native wet/fallow
 // retains green vs dry family, while open grazed ground stays legible.
 const patch=clamp01(drift*.65+lush*.35);
 const chance=.026+.92*smooth(.20,.82,patch);
 const family=fallow*.69+(1-moisture)*.31>.67?'dry-seedhead':'living-green';
 return {moisture,lush,ridge,drift,patch,chance,family};
}
