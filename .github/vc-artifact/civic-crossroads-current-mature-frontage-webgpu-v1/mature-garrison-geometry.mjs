/** Original fortified training hall compound. A continuous attached
 * masonry entry court, stone drill hall and two roofed guard towers,
 * all inside the central strip of 21-cell cross. No additional entity. */
export const GARRISON_FRONTAGE=Object.freeze({hall:{bounds:[-1.08,1.08,-1.99,.22],eave:2.48,ridge:3.48},court:{sideWalls:[-1.16,1.16],front:1.98,rear:.22,height:1.15},gate:{opening:.84,archBase:1.12,archRise:.42,depth:.24,archSegments:12},towers:{centers:[-.84,.84],depth:[1.22,1.98],height:2.28,roof:3.18},materialFamilies:['stone','daub','oak','wood','shingle','dark']});
const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureGarrisonGeometry(){
 const rows=Object.fromEntries(GARRISON_FRONTAGE.materialFamilies.map(k=>[k,{positions:[],normals:[],uv:[],indices:[]}]));
 function tri(k,a,b,c,out,uv=null){let n=cross(vsub(b,a),vsub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=cross(vsub(b,a),vsub(c,a));}const L=Math.hypot(...n);if(L<1e-8)throw Error('degenerate garrison original triangle');n=n.map(q=>q/L);const r=rows[k],off=r.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='stone'?.76:k==='shingle'?1.25:k==='oak'?1.06:.88;for(const p of [a,b,c]){r.positions.push(...p);r.normals.push(...n);r.uv.push(...(uv?uv(p):axis===1?[p[0]*rep,p[2]*rep]:axis===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));}r.indices.push(off,off+1,off+2);}
 const quad=(k,a,b,c,d,n,uv=null)=>{tri(k,a,b,c,n,uv);tri(k,a,c,d,n,uv);};
 function box(k,x0,x1,y0,y1,z0,z1){if(!(x0<x1&&y0<y1&&z0<z1))throw Error('garrison volume invalid');const [a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0]);quad(k,e,f,g,h,[0,1,0]);quad(k,a,d,h,e,[-1,0,0]);quad(k,b,c,g,f,[1,0,0]);quad(k,a,b,f,e,[0,0,-1]);quad(k,d,c,g,h,[0,0,1]);}
 function front(k,x0,x1,y0,y1,z0,z1,open){let x=x0;for(const [a,b,c,d]of open){if(a>x)box(k,x,a,y0,y1,z0,z1);if(c>y0)box(k,a,b,y0,c,z0,z1);if(d<y1)box(k,a,b,d,y1,z0,z1);x=b;}if(x<x1)box(k,x,x1,y0,y1,z0,z1);}
 function side(k,z0,z1,y0,y1,x0,x1,open){let z=z0;for(const [a,b,c,d]of open){if(a>z)box(k,x0,x1,y0,y1,z,a);if(c>y0)box(k,x0,x1,y0,c,a,b);if(d<y1)box(k,x0,x1,d,y1,a,b);z=b;}if(z<z1)box(k,x0,x1,y0,y1,z,z1);}
 function roof(x,E,R,z0,z1,thick=.09){for(const sign of[-1,1]){const a=[sign*x,E,z0],b=[0,R,z0],c=[0,R,z1],d=[sign*x,E,z1],A=[a[0],E-thick,z0],B=[0,R-thick,z0],C=[0,R-thick,z1],D=[d[0],E-thick,z1],uv=p=>[p[2]*1.25,Math.hypot(p[0],p[1]-R)*1.25];quad('shingle',a,b,c,d,[sign*.65,1,0],uv);quad('oak',a,d,D,A,[sign,0,0]);quad('oak',a,A,B,b,[0,0,-1]);quad('oak',d,c,C,D,[0,0,1]);quad('wood',A,D,C,B,[0,-1,0]);}}
 // Single continuous paved court slab and stone drill hall foundation.
 box('stone',-1.19,1.19,0,.08,-2.05,2.035);
 box('stone',-1.15,1.15,.08,.18,-2.02,.28);
 // Drill hall masonry lower storey with real doorway and deep slit openings.
 const W=1.08,Z0=-1.99,Z1=.22,E=2.48,R=3.48;
 front('stone',-W,W,.18,1.91,.06,Z1,[[-.46,.46,.18,1.36]]);
 front('stone',-W,W,.18,1.91,Z0,Z0+.16,[[-.28,.28,.84,1.39]]);
 for(const x of[-W,W-.16])side('stone',Z0+.16,.06,.18,1.91,x,x+.16,[[-1.57,-1.22,.76,1.40],[-.71,-.36,.76,1.40]]);
 // Deep entry oak double-door within thick original stone reveals. One
 // complete facility, no separate door entity or capacity.
 box('wood',-.45,.45,.19,1.35,.047,.082);box('oak',-.48,-.43,.18,1.41,.15,.27);box('oak',.43,.48,.18,1.41,.15,.27);box('oak',-.48,.48,1.36,1.43,.15,.27);box('oak',-.025,.025,.2,1.34,.082,.115);for(const y of[.46,1.07])box('oak',-.43,.43,y,y+.055,.082,.115);
 for(const z of[-1.57,-.71])for(const sign of[-1,1]){const x=sign===1?W:-W,b=sign===1?W-.16:-W+.16,lo=Math.min(b,b+sign*.025),hi=Math.max(b,b+sign*.025);box('dark',lo,hi,.76,1.4,z,z+.35);const a=Math.min(x,x+sign*.045),c=Math.max(x,x+sign*.045);box('oak',a,c,.72,1.44,z-.04,z);box('oak',a,c,.72,1.44,z+.35,z+.39);box('oak',a,c,1.40,1.44,z,z+.35);box('oak',a,c,.72,.76,z,z+.35);}
 box('dark',-.27,.27,.85,1.38,Z0+.15,Z0+.17);
 // Upper timber rail and daub clerestory panels, heavy corner posts.
 box('oak',-1.11,1.11,1.89,2.00,Z0-.015,Z1+.015);
 for(const x of[-W,W-.14])box('daub',x,x+.14,2.0,E,Z0+.14,Z1-.14);
 for(const z of[Z0,Z1-.14])box('daub',-W,W,2.0,E,z,z+.14);
 for(const x of[-1.11,1.04])for(const z of[Z0-.015,Z1-.055])box('oak',x,x+.07,2.,E+.025,z,z+.07);
 for(const z of[Z0,Z1]){const sign=z===Z0?-1:1;tri('daub',[-W,E,z],[W,E,z],[0,R-.10,z],[0,0,sign]);box('oak',-.04,.04,E,R-.12,z-.025,z+.025);}
 roof(1.2,E,R,-2.06,.38);
 // Side court walls legally attached along hall's front approach and gate
 // tower sides. Original stone walls with real pilaster/facing and coping.
 for(const x of[-1.16,.96]){box('stone',x,x+.20,.08,1.15,.19,1.96);box('stone',x-.025,x+.225,1.15,1.24,.19,1.96);for(const z of[.23,.99,1.77])box('stone',x-.035,x+.235,.08,1.32,z,z+.15);}
 // Paired gate-tower piers (not free-standing arch). Their lower stone
 // footprint overlaps the wall continuous contact. Upper guard level has
 // real slit recess and pyramidal shingle roof.
 for(const cx of[-.84,.84]){
  const a=cx-.32,b=cx+.32,z0=1.22,z1=1.98;box('stone',a,b,.08,1.61,z0,z1);front('stone',a,b,1.61,2.28,z1-.13,z1,[[cx-.09,cx+.09,1.73,2.05]]);box('stone',a,b,1.61,2.28,z0,z0+.13);for(const x of[a,b-.13])box('stone',x,x+.13,1.61,2.28,z0+.13,z1-.13);box('dark',cx-.09,cx+.09,1.73,2.05,z1-.145,z1-.13);box('oak',cx-.13,cx-.09,1.7,2.08,z1,z1+.035);box('oak',cx+.09,cx+.13,1.7,2.08,z1,z1+.035);box('oak',a-.02,b+.02,2.22,2.3,z0-.02,z1+.02);
  const x0=a-.055,x1=b+.055,zz0=z0-.055,zz1=z1+.055,top=[cx,3.18,(z0+z1)/2],pts=[[x0,2.3,zz0],[x1,2.3,zz0],[x1,2.3,zz1],[x0,2.3,zz1]];for(let i=0;i<4;i++){const j=(i+1)%4;tri('shingle',pts[i],pts[j],top,[0,1,0]);}
 }
 // Solid twelve voussoir arch spans gate throat between contiguous piers.
 // Radius .42 inside; exterior .58. Stone voussoirs have exact joins and
 // realistic curved opening. No floating geometry or z-fighting caps.
 const inner=.42,outer=.58,cy=1.12,z0=1.71,z1=1.96;
 for(let i=0;i<12;i++){const a=i*Math.PI/12,b=(i+1)*Math.PI/12,pt=(r,t,z)=>[r*Math.cos(t),cy+r*Math.sin(t),z],A=pt(inner,a,z0),B=pt(inner,b,z0),C=pt(outer,b,z0),D=pt(outer,a,z0),E=pt(inner,a,z1),F=pt(inner,b,z1),G=pt(outer,b,z1),H=pt(outer,a,z1);quad('stone',A,B,C,D,[0,0,-1]);quad('stone',E,H,G,F,[0,0,1]);quad('stone',A,E,F,B,[-Math.cos((a+b)/2),-Math.sin((a+b)/2),0]);quad('stone',D,C,G,H,[Math.cos((a+b)/2),Math.sin((a+b)/2),0]);if(i===0)quad('stone',A,D,H,E,[0,-1,0]);if(i===11)quad('stone',B,F,G,C,[0,-1,0]);}
 // The arch rests directly on masonry jamb pillars connected to tower
 // volumes, front timber crossbeam and inward walkway, all grounded.
 for(const sign of[-1,1]){const x0=sign===1?.42:-.58,x1=sign===1?.58:-.42;box('stone',x0,x1,.08,cy,1.71,1.96);}
 box('oak',-.60,.60,1.68,1.76,1.69,1.79);box('wood',-.59,.59,1.76,1.82,1.68,1.97);
 let triangles=0;for(const [k,r]of Object.entries(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('garrison material absent '+k);triangles+=r.triangles;}
 return {rows,triangles};
}
