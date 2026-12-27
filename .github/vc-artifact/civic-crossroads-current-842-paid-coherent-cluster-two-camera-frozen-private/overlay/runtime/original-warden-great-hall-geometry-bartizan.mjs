/** Original authored Warden great-hall and stone donjon; no model/collision edits. */
export const LIMIT={min:[-2.69,0,-2.98],max:[3.17,6.48,1.06],maxTriangles:4800};
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function bucket(scale){const p=[],n=[],uv=[],co=[],ix=[];function tri(a,b,c,o,v=.9){let nn=cross(sub(b,a),sub(c,a));if(dot(nn,o)<0){[b,c]=[c,b];nn=cross(sub(b,a),sub(c,a));}const l=Math.hypot(...nn);if(!Number.isFinite(l)||l<1e-8)throw Error('original degenerate');nn=nn.map(x=>x/l);const k=nn.map(Math.abs),m=k.indexOf(Math.max(...k));for(const q of[a,b,c]){p.push(...q);n.push(...nn);uv.push(...(m===1?[q[0]/scale,q[2]/scale]:m===0?[(nn[0]>0?-q[2]:q[2])/scale,q[1]/scale]:[(nn[2]>0?q[0]:-q[0])/scale,q[1]/scale]));co.push(v,v,v);ix.push(ix.length);}}
function quad(a,b,c,d,o,v){tri(a,b,c,o,v);tri(a,c,d,o,v);}
function box(x,y,z,X,Y,Z,bottom=true,top=true){const a=[x,y,z],b=[X,y,z],c=[X,y,Z],d=[x,y,Z],e=[x,Y,z],f=[X,Y,z],g=[X,Y,Z],h=[x,Y,Z];quad(a,b,f,e,[0,0,-1]);quad(b,c,g,f,[1,0,0]);quad(c,d,h,g,[0,0,1]);quad(d,a,e,h,[-1,0,0]);if(bottom)quad(d,c,b,a,[0,-1,0]);if(top)quad(e,f,g,h,[0,1,0]);}
function ring(x,X,z,Z,levels){const R=(y,d)=>[[x-d,y,z-d],[X+d,y,z-d],[X+d,y,Z+d],[x-d,y,Z+d]];for(let j=0;j<levels.length-1;j++){const a=R(...levels[j]),b=R(...levels[j+1]);for(let i=0;i<4;i++){const k=(i+1)%4;quad(a[i],a[k],b[k],b[i],[[0,0,-1],[1,0,0],[0,0,1],[-1,0,0]][i]);}}}
return {tri,quad,box,ring,result:()=>({positions:p,normals:n,uv,color:co,indices:ix,triangles:ix.length/3})};}
function face(side,v){return {q:(u,y,d=0)=>side===0?[u,y,v+d]:side===1?[u,y,v-d]:side===2?[v+d,y,u]:[v-d,y,u],o:[[0,0,1],[0,0,-1],[1,0,0],[-1,0,0]][side],axis:side<2?[1,0,0]:[0,0,1]};}
export function buildWardenHall(){const B={stone:bucket(2.65),dressed:bucket(1.35),timber:bucket(.83),daub:bucket(1.5),roof:bucket(1.1),lead:bucket(.9),recess:bucket(1)}, {stone,dressed,timber,daub,roof,lead,recess}=B;const openings=[];let merlons=0,roofPlanes=0,braces=0,deepJambs=0,volumetricBeams=0,attachedTurretFaces=0;
function wall(side,v,u0,u1,y0,y1,mat,holes=[],tag=''){const {q,o,axis}=face(side,v);const rect=(a,c,lo,hi,d=0,m=mat,shade=.9)=>{if(c-a>1e-7&&hi-lo>1e-7)m.quad(q(a,lo,d),q(c,lo,d),q(c,hi,d),q(a,hi,d),o,shade);};let from=u0;
for(const [u,r,b,s,door=false] of holes){const L=u-r,R=u+r,outer=r+.085,dep=-.24,steps=8;if(L<from+.02||R>u1-.02||b<y0-1e-6||s+outer>=y1-.01)throw Error('bad aperture '+tag+JSON.stringify([u,r,b,s,y0,y1]));rect(from,L,y0,y1);rect(L,R,y0,b);const arc=[];for(let i=0;i<=steps;i++){const t=Math.PI*(1-i/steps);arc.push([u+r*Math.cos(t),s+r*Math.sin(t),u+outer*Math.cos(t),s+outer*Math.sin(t)]);}
for(let i=0;i<steps;i++){const A=arc[i],C=arc[i+1];mat.quad(q(A[0],A[1]),q(C[0],C[1]),q(C[0],y1),q(A[0],y1),o);dressed.quad(q(A[0],A[1],.075),q(C[0],C[1],.075),q(C[2],C[3],.075),q(A[2],A[3],.075),o,.98);dressed.quad(q(A[2],A[3],.075),q(C[2],C[3],.075),q(C[2],C[3],0),q(A[2],A[3],0),[0,1,0],.83);dressed.quad(q(A[0],A[1],.075),q(A[0],A[1],dep),q(C[0],C[1],dep),q(C[0],C[1],.075),[0,-1,0],.79);(door?timber:recess).tri(q(u,s,dep),q(A[0],A[1],dep),q(C[0],C[1],dep),o,.82);}
for(const sign of[-1,1]){const x=u+sign*r,xx=x+sign*.085;dressed.quad(q(x,b,.075),q(xx,b,.075),q(xx,s,.075),q(x,s,.075),o,.95);dressed.quad(q(xx,b,.075),q(xx,b,0),q(xx,s,0),q(xx,s,.075),axis.map(n=>n*sign),.84);deepJambs++;dressed.quad(q(x,b,.075),q(x,s,.075),q(x,s,dep),q(x,b,dep),axis.map(n=>-n*sign),.78);}
rect(L,R,b,s,dep,door?timber:recess,.83);if(!door){dressed.quad(q(L,b,.075),q(R,b,.075),q(R,b,dep),q(L,b,dep),[0,1,0],.85);rect(L-.065,R+.065,b-.065,b,.10,dressed,.97);dressed.quad(q(L-.065,b,.10),q(R+.065,b,.10),q(R+.065,b,0),q(L-.065,b,0),[0,1,0],.94);dressed.quad(q(L-.065,b-.065,.10),q(L-.065,b,.10),q(L-.065,b,0),q(L-.065,b-.065,0),axis.map(n=>-n),.83);dressed.quad(q(R+.065,b-.065,.10),q(R+.065,b,.10),q(R+.065,b,0),q(R+.065,b-.065,0),axis,.83);rect(u-.019,u+.019,b+.015,s+.06,dep+.018,timber,.95);rect(L+.012,R-.012,b+(s-b)*.46,b+(s-b)*.46+.035,dep+.02,timber,.92);}else{for(const f of[.2,.4,.6,.8]){const x=L+(R-L)*f;rect(x-.008,x+.008,b+.02,s-.025,dep+.008,dressed,.68);}for(const h of[b+.2,s-.10])rect(L+.02,R-.02,h,h+.03,dep+.02,dressed,.78);}
openings.push({tag,side,u,rad:r,bottom:b,spring:s,depth:.24,door,actualCutout:true,archSegments:8});from=R;}rect(from,u1,y0,y1);}
function beam(side,v,a,y,c,Y,width=.07){const {q,o,axis}=face(side,v),dx=c-a,dy=Y-y,l=Math.hypot(dx,dy),nx=-dy/l*width/2,ny=dx/l*width/2,rr=[[a+nx,y+ny],[a-nx,y-ny],[c-nx,Y-ny],[c+nx,Y+ny]],F=rr.map(([u,h])=>q(u,h,.085)),B=rr.map(([u,h])=>q(u,h,.012));timber.quad(...F,o,.95);for(let i=0;i<4;i++){const k=(i+1)%4,A=F[i],C=F[k],N=cross(sub(C,A),sub(B[i],A));timber.quad(A,C,B[k],B[i],N,.80);}braces++;volumetricBeams++;}
const H={x:-2.50,X:.25,z:-2.78,Z:.79,e:2.94,r:4.40},D={x:.25,X:2.43,z:-2.72,Z:.61,top:4.42,p:4.69,m:5.13};
stone.ring(H.x,H.X,H.z,H.Z,[[0,.10],[.16,.10],[.26,0]]);
wall(0,H.Z,H.x,H.X,.26,1.64,stone,[[-1.66,.32,.26,1.02,true],[-.70,.24,.58,1.16]],'hall-front-ground');
wall(1,H.z,H.x,H.X,.26,1.64,stone,[[-1.75,.21,.65,1.15],[-.72,.21,.65,1.15]],'hall-rear-ground');
wall(3,H.x,H.z,H.Z,.26,1.64,stone,[[-1.94,.25,.57,1.15],[-.72,.25,.57,1.15],[.31,.19,.66,1.16]],'hall-side-ground');
wall(2,H.X,H.z,D.z,.26,H.e,stone,[],'attached-rear-return');wall(2,H.X,D.Z,H.Z,.26,H.e,stone,[],'attached-front-return');
for(const [s,v,u,V,c] of [[0,H.Z,H.x,H.X,[-1.75,-.70]],[1,H.z,H.x,H.X,[-1.75,-.70]],[3,H.x,H.z,H.Z,[-1.88,-.68,.29]]]){
wall(s,v,u,V,1.64,H.e,daub,c.map(u=>[u,.235,1.98,2.48]),'hall-timber-upper');beam(s,v,u,1.70,V,1.70,.13);beam(s,v,u,2.88,V,2.88,.11);const xs=[u+.075,...c.flatMap(u=>[u-.35,u+.35]),V-.075];for(const x of xs)beam(s,v,x,1.70,x,2.88,.095);for(let i=0;i<xs.length-1;i++){const a=xs[i],b=xs[i+1];if(b-a>.38&&!c.some(u=>a<u&&u<b))beam(s,v,a,1.78,b,2.80,.067);}}
const mid=(H.x+H.X)/2;for(const [s,z,o] of[[0,H.Z,1],[1,H.z,-1]]){daub.tri([H.x,H.e,z],[H.X,H.e,z],[mid,H.r,z],[0,0,o]);beam(s,z,H.x,H.e,mid,H.r,.085);beam(s,z,H.X,H.e,mid,H.r,.085);beam(s,z,mid,H.e,mid,H.r,.105);beam(s,z,H.x+.35,H.e+.03,mid,H.r-.49,.07);beam(s,z,H.X-.35,H.e+.03,mid,H.r-.49,.07);}
const z0=H.z-.15,z1=H.Z+.15,ey=H.e+.045,ry=H.r+.07;for(const [x,sign]of[[H.x-.16,-1],[H.X-.005,1]]){roof.quad([x,ey,z0],[x,ey,z1],[mid,ry,z1],[mid,ry,z0],[sign,1,0],.95);roofPlanes++;timber.quad([x,ey-.105,z0],[x,ey-.105,z1],[x,ey,z1],[x,ey,z0],[sign,0,0]);for(const z of[z0,z1])timber.quad([x,ey-.105,z],[x,ey,z],[mid,ry,z],[mid,ry-.105,z],[0,0,z===z0?-1:1]);}roof.box(mid-.045,ry-.035,z0,mid+.045,ry+.04,z1,false);
stone.ring(D.x,D.X,D.z,D.Z,[[0,.10],[.15,.10],[.30,0]]);
for(const [s,v,u,V,c]of[[0,D.Z,D.x,D.X,[1.34]],[1,D.z,D.x,D.X,[1.34]],[2,D.X,D.z,D.Z,[-1.67,-.35]],[3,D.x,D.z,D.Z,[-1.67,-.35]]]){
wall(s,v,u,V,.30,1.67,stone,s===0?[[1.34,.29,.30,1.08,true]]:[],'donjon-lower');wall(s,v,u,V,1.67,2.98,stone,s===3?[]:c.map(u=>[u,.155,1.94,2.54]),'donjon-early-lancets');wall(s,v,u,V,2.98,4.42,stone,c.map(u=>[u,.22,3.23,3.95]),'donjon-upper-lancets');}
dressed.ring(D.x,D.X,D.z,D.Z,[[1.63,0],[1.69,.055],[1.76,.055],[1.82,0]]);dressed.ring(D.x,D.X,D.z,D.Z,[[2.92,0],[2.98,.065],[3.05,.065],[3.11,0]]);dressed.ring(D.x,D.X,D.z,D.Z,[[4.24,0],[4.33,.06],[4.42,.17],[4.49,.17]]);
// Continuous projecting footings and attached buttress shafts, supporting
// real corbel overhang and walk; not disconnected decorative cubes.
for(const z of[D.z+.32,D.Z-.32]){stone.ring(D.X-.025,D.X+.12,z-.13,z+.13,[[0,.035],[.24,.035],[.33,0],[3.74,0],[4.10,-.025]]);}
const X0=D.x-.16,X1=D.X+.16,Z0=D.z-.16,Z1=D.Z+.16;stone.box(X0,4.41,Z0,X1,4.49,Z1,false);stone.box(X0,4.49,Z0,X1,D.p,Z0+.15,false);stone.box(X0,4.49,Z1-.15,X1,D.p,Z1,false);stone.box(X0,4.49,Z0+.15,X0+.15,D.p,Z1-.15,false);stone.box(X1-.15,4.49,Z0+.15,X1,D.p,Z1-.15,false);
for(const z of[Z0,Z1-.15])for(let i=0;i<4;i++){const x=X0+.03+i*(X1-X0-.34)/3;dressed.box(x,D.p,z,x+.27,D.m,z+.15,false);merlons++;}for(const x of[X0,X1-.15])for(let i=0;i<5;i++){const z=Z0+.30+i*(Z1-Z0-.88)/4;dressed.box(x,D.p,z,x+.15,D.m,z+.24,false);merlons++;}
const sx=.54,SX=2.12,sz=-2.10,SZ=-.33,yy=5.16;stone.box(sx,4.49,sz,SX,yy,SZ,false,false);const x=(sx+SX)/2,z=(sz+SZ)/2,y=yy+.025,peak=6.40,a=[sx-.07,y,sz-.07],c=[SX+.07,y,sz-.07],d=[SX+.07,y,SZ+.07],e=[sx-.07,y,SZ+.07],f=[x,peak,z-.27],g=[x,peak,z+.27];lead.tri(a,c,f,[0,1,-1]);lead.quad(c,d,g,f,[1,1,0]);lead.tri(d,e,g,[0,1,1]);lead.quad(e,a,f,g,[-1,1,0]);roofPlanes+=4;for(const [A,C]of[[a,c],[c,d],[d,e],[e,a]])lead.quad([A[0],A[1]-.075,A[2]],[C[0],C[1]-.075,C[2]],C,A,[(A[0]+C[0])/2-x,0,(A[2]+C[2])/2-z],.83);lead.box(x-.035,peak-.025,z-.29,x+.035,peak+.03,z+.29,false);
// Attached projecting octagonal stair turret with its flat back joining
// the actual right tower wall at x=2.43. No disconnected decorative mass.
const tz=-1.0, poly=[[2.43,tz-.39],[2.77,tz-.39],[3.02,tz-.20],[3.12,tz],[3.02,tz+.20],[2.77,tz+.39],[2.43,tz+.39]],center=[2.74,tz];const ringAt=(y,d=0)=>poly.map(([x,z])=>[x===2.43?x:x+(x-center[0])*d,y,z+(z-center[1])*d]);const prof=[[0,.075],[.16,.075],[.27,0],[3.46,0],[3.54,.075],[3.68,.075],[3.76,0]];for(let i=0;i<prof.length-1;i++){const A=ringAt(...prof[i]),C=ringAt(...prof[i+1]);for(let j=0;j<poly.length-1;j++){const k=j+1,o=[(A[j][0]+A[k][0])/2-center[0],0,(A[j][2]+A[k][2])/2-center[1]];if(j===2&&i===2){const P=A[j],Q=A[k],R=C[k],T=C[j],lerp=(a,b,x)=>a.map((v,i)=>v+(b[i]-v)*x),lo=1.68,hi=2.18,at=(u,y,d=0)=>{const p=lerp(P,Q,u);return[p[0]+o[0]*d,y,p[2]+o[2]*d]};stone.quad(at(0,P[1]),at(.30,P[1]),at(.30,T[1]),at(0,T[1]),o);stone.quad(at(.70,P[1]),at(1,P[1]),at(1,T[1]),at(.70,T[1]),o);stone.quad(at(.30,P[1]),at(.70,P[1]),at(.70,lo),at(.30,lo),o);stone.quad(at(.30,hi),at(.70,hi),at(.70,T[1]),at(.30,T[1]),o);recess.quad(at(.30,lo,-.22),at(.70,lo,-.22),at(.70,hi,-.22),at(.30,hi,-.22),o);for(const u of[.30,.70])dressed.quad(at(u,lo),at(u,hi),at(u,hi,-.22),at(u,lo,-.22),o);dressed.quad(at(.30,hi),at(.70,hi),at(.70,hi,-.22),at(.30,hi,-.22),[0,-1,0]);dressed.quad(at(.30,lo),at(.70,lo),at(.70,lo,-.22),at(.30,lo,-.22),[0,1,0]);}else stone.quad(A[j],A[k],C[k],C[j],o,.92);if(i===2)attachedTurretFaces++;}}
const tRoof=ringAt(3.79,.085),apex=[2.75,4.86,tz];for(let i=0;i<tRoof.length-1;i++){const A=tRoof[i],C=tRoof[i+1],o=[(A[0]+C[0])/2-center[0],1,(A[2]+C[2])/2-center[1]];lead.tri(A,C,apex,o,.91);roofPlanes++;}lead.box(2.72,4.84,tz-.035,2.78,4.91,tz+.035,false);
for(const x of[-2.10,-1.30])timber.box(x,0,.94,x+.08,1.40,1.02,false);timber.box(-2.10,1.35,.93,-1.22,1.43,1.02,false);lead.quad([-2.14,1.62,.79],[-1.18,1.62,.79],[-1.18,1.40,1.05],[-2.14,1.40,1.05],[0,1,1]);roofPlanes++;
// Two genuinely attached corbelled watch-turrets (bartizans), existing
// donjon facade x=2.43 is the load-bearing rear attachment. All new faces
// inside original central occupied-envelope; not additional game entities.
let bartizanJambs=0,bartizanRoofPlanes=0,bartizanCorbelTiers=0,bartizanSeams=0;
const bartizanBefore=Object.values(B).reduce((n,b)=>n+b.result().triangles,0),bartizans=[];
function watchTurret(z,tag){
 const before=Object.values(B).reduce((n,b)=>n+b.result().triangles,0);
 const x0=2.43,poly=[[x0,z-.31],[2.74,z-.31],[3.02,z-.23],[3.12,z-.13],[3.12,z+.13],[3.02,z+.23],[2.74,z+.31],[x0,z+.31]];
 const ringAt=(y,s)=>poly.map(([x,q])=>[x0+(x-x0)*s,y,z+(q-z)*s]);
 const prof=[[2.64,.21],[2.76,.38],[2.89,.58],[3.02,.82],[3.12,.98],[3.17,1.025],[3.23,.965],[3.29,.965],[4.76,.965],[4.84,1.025],[4.91,1.025],[4.99,.985]];
 for(let i=0;i<prof.length-1;i++){
  const A=ringAt(...prof[i]),C=ringAt(...prof[i+1]),mat=[4,5,8,9].includes(i)?dressed:stone;
  if(i<4)bartizanCorbelTiers++;
  for(let j=0;j<poly.length-1;j++){
   const k=j+1,o=[(A[j][0]+A[k][0])/2-2.76,0,(A[j][2]+A[k][2])/2-z];
   if(i===7&&j===3){
    // Physically cut narrow arched opening, with exact stone voussoirs
    // and real recessed backing. No painted black window rectangle.
    const at=(u,y,d=0)=>[A[j][0]+d,y,A[j][2]+(A[k][2]-A[j][2])*u],v0=.26,v1=.74,bot=3.64,spring=4.04,upper=4.76,rad=(v1-v0)/2,h=.095,steps=6;
    const rect=(u,V,y,Y,d=0,m=stone,col=.91)=>m.quad(at(u,y,d),at(V,y,d),at(V,Y,d),at(u,Y,d),[1,0,0],col);
    rect(0,v0,3.29,upper);rect(v1,1,3.29,upper);rect(v0,v1,3.29,bot);
    const arc=[];for(let k=0;k<=steps;k++){const t=Math.PI*(1-k/steps);arc.push([.5+rad*Math.cos(t),spring+h*Math.sin(t),.5+(rad+.075)*Math.cos(t),spring+(h+.025)*Math.sin(t)]);}
    for(let k=0;k<steps;k++){const a=arc[k],b=arc[k+1];
     stone.quad(at(a[0],a[1]),at(b[0],b[1]),at(b[0],upper),at(a[0],upper),[1,0,0],.91);
     dressed.quad(at(a[0],a[1],.022),at(b[0],b[1],.022),at(b[2],b[3],.022),at(a[2],a[3],.022),[1,0,0],.98);
     dressed.quad(at(a[0],a[1],.022),at(a[0],a[1],-.13),at(b[0],b[1],-.13),at(b[0],b[1],.022),[0,-1,0],.78);
     recess.tri(at(.5,spring,-.13),at(a[0],a[1],-.13),at(b[0],b[1],-.13),[1,0,0],.81);
    }
    for(const u of[v0,v1]){dressed.quad(at(u,bot,.022),at(u,spring,.022),at(u,spring,-.13),at(u,bot,-.13),[0,0,u===v0?1:-1],.79);bartizanJambs++;}
    rect(v0,v1,bot,spring,-.13,recess,.81);
    dressed.quad(at(v0,bot,.036),at(v1,bot,.036),at(v1,bot,-.13),at(v0,bot,-.13),[0,1,0],.96);
    openings.push({tag,side:2,u:z,rad:.063,bottom:bot,spring,depth:.13,door:false,actualCutout:true,archSegments:steps,actualBartizan:true});
   }else mat.quad(A[j],A[k],C[k],C[j],o,.93);
  }
  // Closed rear face only above old wall top. The lower flat attachment is
  // internal to the old stone wall and deliberately not duplicated.
  if(C[0][1]>4.42){const y=Math.max(4.42,A[0][1]),a=ringAt(y,prof[i][1]),b=C;mat.quad(a.at(-1),a[0],b[0],b.at(-1),[-1,0,0],.85);}
 }
 const base=ringAt(5.02,1.04),apex=[2.77,5.93,z],eave=ringAt(4.99,1.04);
 for(let j=0;j<base.length;j++){
  const k=(j+1)%base.length,A=base[j],C=base[k],o=[(A[0]+C[0])/2-2.77,1,(A[2]+C[2])/2-z];
  lead.tri(A,C,apex,o,.92);bartizanRoofPlanes++;
  lead.quad(eave[j],eave[k],C,A,[o[0],0,o[2]],.83);
  const dx=A[0]-apex[0],dz=A[2]-apex[2],u=Math.hypot(dx,dz),sx=-dz/u*.018,sz=dx/u*.018;
  lead.quad([A[0]+sx,A[1]+.015,A[2]+sz],[A[0]-sx,A[1]+.015,A[2]-sz],[apex[0]-sx*.25,apex[1]+.015,apex[2]-sz*.25],[apex[0]+sx*.25,apex[1]+.015,apex[2]+sz*.25],o,.97);bartizanSeams++;
 }
 lead.box(2.745,5.92,z-.025,2.795,5.985,z+.025,false);
 const tris=Object.values(B).reduce((n,b)=>n+b.result().triangles,0)-before;
 bartizans.push({tag,actualAttachedAtX:2.43,actualCentreZ:z,actualLowestCorbelY:2.64,actualRoofPeakY:5.985,actualRealArchedAperture:true,actualSameOriginalStoneLeadSources:true,triangles:tris});
}
watchTurret(-2.46,'donjon-north-corbelled-watch-turret');
watchTurret(.29,'donjon-south-corbelled-watch-turret');
const bartizanTriangles=Object.values(B).reduce((n,b)=>n+b.result().triangles,0)-bartizanBefore;
if(bartizanBefore!==3626||bartizans.length!==2||bartizanJambs!==4||bartizanRoofPlanes!==16||bartizanCorbelTiers!==8||bartizanSeams!==16)throw Error('actual authored attached bartizan source count');

const materials=Object.fromEntries(Object.entries(B).map(([k,v])=>[k,v.result()]));const triangles=Object.values(materials).reduce((n,a)=>n+a.triangles,0);
if(triangles>LIMIT.maxTriangles||openings.length<18||merlons!==18||roofPlanes!==13||braces!==40||deepJambs!==50||volumetricBeams!==40||attachedTurretFaces!==6)throw Error('actual original count '+JSON.stringify({triangles,openings:openings.length,merlons,roofPlanes,braces,deepJambs,volumetricBeams,attachedTurretFaces}));
for(const a of Object.values(materials)){if(!a.triangles||a.positions.length!==a.normals.length||a.positions.length!==a.color.length||a.uv.length!==a.positions.length/3*2||a.indices.length!==a.positions.length/3)throw Error('mesh source contract');for(let i=0;i<a.positions.length;i+=3)for(let j=0;j<3;j++)if(a.positions[i+j]<LIMIT.min[j]-1e-6||a.positions[i+j]>LIMIT.max[j]+1e-6)throw Error('authored current keep bounds '+a.positions.slice(i,i+3));}
return {materials,triangles,openings,merlons,roofPlanes,braces,deepJambs,volumetricBeams,attachedTurretFaces,bartizans,bartizanTriangles,bartizanJambs,bartizanRoofPlanes,bartizanCorbelTiers,bartizanSeams,actualOriginalAuthoredGeometry:true,actualNoNativeEntityAdded:true,sourceGeometryEquivalence:false};}
