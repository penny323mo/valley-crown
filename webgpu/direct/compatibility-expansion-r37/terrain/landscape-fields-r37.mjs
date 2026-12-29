/** Lowland pasture and wind-brushed crest fields. Decorative only: source
 * native wet/fallow/paint/visibility channels remain the authority. Uses ten
 * shared trigonometric phases (same as R36), with no per-cell classification. */
import {sin,cos,vec2,clamp} from 'three/tsl';
export const FIELD_PARAMETERS=Object.freeze({bendX:.078,bendZ:.065,u:.109,v:.152,interlock:.51});
export function landscapeFields(q){
 const sx=sin(q.y.mul(.078).add(1.7)),sz=cos(q.x.mul(.065).sub(.5));
 const warp=vec2(sx,sz).mul(1.65);
 const u=q.x.mul(.109).add(sx.mul(2.05)),v=q.y.mul(.152).add(sz.mul(1.17));
 // Long, overlapping water-table basins with narrower ridges. The two
 // directional lobes cross naturally rather than repeating tiles or stripes.
 const b=sin(u.add(v.mul(.51))),c=cos(v.sub(u.mul(.27)));
 const broadWet=clamp(b.mul(.43).add(c.mul(.07)).add(.5),0,1);
 const m=sin(u.mul(3.44).sub(v.mul(1.44)).add(b.mul(1.09)));
 const n=cos(v.mul(2.47).add(u.mul(1.11)).add(c.mul(.92)));
 const midWet=clamp(m.mul(.31).add(n.mul(.19)).add(.5),0,1);
 const smallWet=sin(u.mul(7.89).add(v.mul(1.45)).add(m.mul(.72))).mul(cos(v.mul(5.83).sub(u.mul(2.16)).add(n.mul(.63)))).mul(.5).add(.5);
 const grazeScuff=sin(u.mul(9.27).add(v.mul(4.86)).add(c.mul(.71))).mul(cos(v.mul(10.13).sub(u.mul(3.35)).add(b.mul(.48)))).mul(.5).add(.5);
 return {warp,broadWet,midWet,smallWet,grazeScuff};
}
export function landscapeScalar(x,z){
 if(!Number.isFinite(x)||!Number.isFinite(z))throw Error('finite decorative coords');
 const sx=Math.sin(z*.078+1.7),sz=Math.cos(x*.065-.5),u=x*.109+sx*2.05,v=z*.152+sz*1.17;
 const b=Math.sin(u+v*.51),c=Math.cos(v-u*.27),clamp=x=>Math.max(0,Math.min(1,x));
 const m=Math.sin(u*3.44-v*1.44+b*1.09),n=Math.cos(v*2.47+u*1.11+c*.92);
 return {warp:[sx*1.65,sz*1.65],broadWet:clamp(b*.43+c*.07+.5),midWet:clamp(m*.31+n*.19+.5),smallWet:Math.sin(u*7.89+v*1.45+m*.72)*Math.cos(v*5.83-u*2.16+n*.63)*.5+.5,grazeScuff:Math.sin(u*9.27+v*4.86+c*.71)*Math.cos(v*10.13-u*3.35+b*.48)*.5+.5};
}
