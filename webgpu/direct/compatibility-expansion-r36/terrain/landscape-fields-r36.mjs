/** Coherent inexpensive decorative hillside fields, never source masks. */
import {sin,cos,vec2,clamp} from 'three/tsl';
// Six 4-corner value noises in R35 performed 24 hashed sine evaluations.
// These ten shared analytic phases replace them. The same native wet/fallow
// information and original licensed grass photos still select surface colour.
export function landscapeFields(q){
 const sx=sin(q.y.mul(.093).add(1.7)),sz=cos(q.x.mul(.081).sub(.5));
 const warp=vec2(sx,sz).mul(1.65);
 const u=q.x.mul(.143).add(sx.mul(1.55)),v=q.y.mul(.177).add(sz.mul(.82));
 const b=sin(u.add(v.mul(.43))),c=cos(v.sub(u.mul(.34)));
 const broadWet=clamp(b.mul(.33).add(c.mul(.17)).add(.50),0,1);
 const m=sin(u.mul(2.73).sub(v.mul(1.71)).add(b.mul(.83)));
 const n=cos(v.mul(2.33).add(u.mul(.75)).add(c.mul(.79)));
 const midWet=clamp(m.mul(.29).add(n.mul(.21)).add(.50),0,1);
 const smallWet=sin(u.mul(6.81).add(v.mul(1.19)).add(m.mul(.55)))
   .mul(cos(v.mul(5.46).sub(u.mul(1.91)).add(n.mul(.45)))).mul(.50).add(.50);
 const grazeScuff=sin(u.mul(8.41).add(v.mul(5.31)).add(c.mul(.6)))
   .mul(cos(v.mul(9.19).sub(u.mul(2.81)).add(b.mul(.3)))).mul(.50).add(.50);
 return {warp,broadWet,midWet,smallWet,grazeScuff};
}
export function landscapeScalar(x,z){
 if(!Number.isFinite(x)||!Number.isFinite(z))throw Error('finite decorative coords');
 const sx=Math.sin(z*.093+1.7),sz=Math.cos(x*.081-.5),u=x*.143+sx*1.55,v=z*.177+sz*.82;
 const b=Math.sin(u+v*.43),c=Math.cos(v-u*.34),clamp=x=>Math.max(0,Math.min(1,x));
 const m=Math.sin(u*2.73-v*1.71+b*.83),n=Math.cos(v*2.33+u*.75+c*.79);
 return {warp:[sx*1.65,sz*1.65],broadWet:clamp(b*.33+c*.17+.5),midWet:clamp(m*.29+n*.21+.5),smallWet:Math.sin(u*6.81+v*1.19+m*.55)*Math.cos(v*5.46-u*1.91+n*.45)*.5+.5,grazeScuff:Math.sin(u*8.41+v*5.31+c*.6)*Math.cos(v*9.19-u*2.81+b*.3)*.5+.5};
}
