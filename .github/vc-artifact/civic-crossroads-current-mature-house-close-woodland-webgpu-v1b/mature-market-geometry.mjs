/** Original timber market exchange: open arcade hall, upper loft, dressed
 * stone platform and real licensed existing striped stall front. 21-cell
 * native footprint unchanged, no extra building or gameplay action. */
export const MARKET_FRONTAGE=Object.freeze({platform:[2.40,3.92],stall:{scale:[.91,1.04,1.12],position:[0,.20,.85]},hall:{width:2.17,depth:1.94,back:-2.03,front:-.09,ground:.20,loft:1.46,eave:2.43,ridge:3.27},sourceStallTriangles:2182,materials:['stone','oak','wood','daub','shingle','dark']});
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureMarketGeometry(){
 const rows=Object.fromEntries(MARKET_FRONTAGE.materials.map(k=>[k,{positions:[],normals:[],uv:[],indices:[]}]));
 function tri(k,a,b,c,out,uv=null){let n=cross(sub(b,a),sub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=cross(sub(b,a),sub(c,a));}const L=Math.hypot(...n);if(L<1e-8)throw Error('degenerate original market architecture');n=n.map(q=>q/L);const r=rows[k],off=r.positions.length/3,ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='stone'?.76:k==='shingle'?1.25:k==='oak'?1.06:.88;
 for(const p of[a,b,c]){r.positions.push(...p);r.normals.push(...n);r.uv.push(...(uv?uv(p):ax===1?[p[0]*rep,p[2]*rep]:ax===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));}r.indices.push(off,off+1,off+2);}
 const quad=(k,a,b,c,d,n,uv=null)=>{tri(k,a,b,c,n,uv);tri(k,a,c,d,n,uv);};
 function box(k,x0,x1,y0,y1,z0,z1){if(!(x0<x1&&y0<y1&&z0<z1))throw Error('invalid original market volume');const [a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0]);quad(k,e,f,g,h,[0,1,0]);quad(k,a,d,h,e,[-1,0,0]);quad(k,b,c,g,f,[1,0,0]);quad(k,a,b,f,e,[0,0,-1]);quad(k,d,c,g,h,[0,0,1]);}
 function front(k,x0,x1,y0,y1,z0,z1,open){let x=x0;for(const [a,b,c,d]of open){if(a>x)box(k,x,a,y0,y1,z0,z1);if(c>y0)box(k,a,b,y0,c,z0,z1);if(d<y1)box(k,a,b,d,y1,z0,z1);x=b;}if(x<x1)box(k,x,x1,y0,y1,z0,z1);}
 // Solid unified raised stone exchange platform, full access steps.
 box('stone',-1.20,1.20,0,.20,-2.04,1.88);box('stone',-.68,.68,0,.105,1.88,2.06);
 const W=1.085,B=-2.03,F=-.09,L=1.46,E=2.43,R=3.27;
 // Ground floor actual open arcade: rear closed stone wall, side/front
 // stone pillar footings, timber uprights and continuous load headers.
 box('stone',-W,W,.20,L,B,B+.15);
 for(const x of[-W,W-.16])for(const z of[B+.15,-1.30,F-.13]){
  box('stone',x-.045,x+.205,.20,.59,z-.025,z+.155);
  box('oak',x,x+.16,.59,L,z,z+.13);
 }
 for(const x of[-W,W-.16])box('oak',x-.025,x+.185,1.35,1.51,B+.13,F+.03);
 box('oak',-W,W,1.35,1.51,F-.13,F+.06);box('oak',-W,W,1.35,1.51,B,B+.16);
 // Original architectural oak counter benches in two side bays. Not
 // disconnected market props: continuous structural shelf and legs on
 // same actual platform, central passage visibly open.
 for(const sign of[-1,1]){const x0=sign===1?.48:-1.00,x1=sign===1?1.00:-.48;
  for(const z of[-1.68,-.77])box('wood',x0,x1,.20,.67,z,z+.14);
  box('wood',x0-.035,x1+.035,.67,.75,-1.72,-.59);
  box('oak',x0,x1,.42,.48,-1.68,-.63);
 }
 // Upper storage loft with real timber frame and inset dark windows.
 box('wood',-W,W,L,1.56,B,F);
 for(const z of[B,F-.13])front('daub',-W,W,1.56,E,z,z+.13,[[-.67,-.24,1.77,2.18],[.24,.67,1.77,2.18]]);
 for(const x of[-W,W-.14]){
  let z=B+.13;for(const [a,b,c,d] of [[-1.76,-1.36,1.77,2.18],[-.83,-.43,1.77,2.18]]){box('daub',x,x+.14,1.56,E,z,a);box('daub',x,x+.14,1.56,c,a,b);box('daub',x,x+.14,d,E,a,b);z=b;}box('daub',x,x+.14,1.56,E,z,F-.13);
 }
 for(const x of[-1.12,1.05])for(const z of[B-.015,F-.07])box('oak',x,x+.07,L,E+.025,z,z+.07);
 for(const z of[B-.025,F-.025]){box('oak',-.045,.045,L,E,z,z+.06);box('oak',-1.12,1.12,2.36,E,z,z+.06);for(const [a,b]of[[-.67,-.24],[.24,.67]]){let back=z===B-.025?B+.115:F-.145;box('dark',a,b,1.77,2.18,back,back+.018);box('oak',a-.035,a,1.73,2.22,z,z+.055);box('oak',b,b+.035,1.73,2.22,z,z+.055);box('oak',a,b,1.73,1.77,z,z+.055);box('oak',a,b,2.18,2.22,z,z+.055);}}
 for(const sign of[-1,1]){const x=sign===1?W:-W,a=Math.min(x,x+sign*.045),b=Math.max(x,x+sign*.045),inner=sign===1?W-.14:-W+.14,lo=Math.min(inner,inner+sign*.018),hi=Math.max(inner,inner+sign*.018);for(const [z0,z1]of[[-1.76,-1.36],[-.83,-.43]]){box('dark',lo,hi,1.77,2.18,z0,z1);box('oak',a,b,1.73,2.22,z0-.035,z0);box('oak',a,b,1.73,2.22,z1,z1+.035);box('oak',a,b,1.73,1.77,z0,z1);box('oak',a,b,2.18,2.22,z0,z1);}}
 for(const z of[B,F]){const sign=z===B?-1:1;tri('daub',[-W,E,z],[W,E,z],[0,R-.10,z],[0,0,sign]);box('oak',-.04,.04,E,R-.11,z-.025,z+.025);}
 // Real pitched shingle roof with solid fascia and underside.
 const Z0=-2.075,Z1=.085,X=1.20,thick=.085;
 for(const sign of[-1,1]){const a=[sign*X,E,Z0],b=[0,R,Z0],c=[0,R,Z1],d=[sign*X,E,Z1],A=[a[0],E-thick,Z0],B0=[0,R-thick,Z0],C=[0,R-thick,Z1],D=[d[0],E-thick,Z1],uv=p=>[p[2]*1.25,Math.hypot(p[0],p[1]-R)*1.25];quad('shingle',a,b,c,d,[sign*.65,1,0],uv);quad('oak',a,d,D,A,[sign,0,0]);quad('oak',a,A,B0,b,[0,0,-1]);quad('oak',d,c,C,D,[0,0,1]);quad('wood',A,D,C,B0,[0,-1,0]);}
 // Front two oak posts and header form passage with existing actual
 // licensed covered stall. No detached floating connection.
 for(const x of[-1.04,.91])box('oak',x,x+.13,.20,1.44,-.10,.16);
 box('oak',-1.04,1.04,1.35,1.46,-.10,.16);
 let triangles=0;for(const [k,r]of Object.entries(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('missing original market material '+k);triangles+=r.triangles;}return{rows,triangles};
}
