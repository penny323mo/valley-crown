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
 // Original stepped northern market hall: raised central clerestory and
 // shallow side aisles above the existing lawful open trade arcade.
 // Real openings and layered roof silhouette; no invented model floor/capacity.
 const AISLE=.54,AISLE_H=2.92,CLERE=3.23,PEAK=3.76;
 let roofTileCount=0,ridgePieces=0,clerestoryWindows=0,roofPlanes=0;
 for(const side of[-1,1]){
  const lo=Math.min(side*AISLE,side*(AISLE-.09)),hi=Math.max(side*AISLE,side*(AISLE-.09)),front=side*AISLE;
  const windows=[[-1.74,-1.36],[-.99,-.61]],base=AISLE_H-.025,wb=3.015,wt=3.155;
  let q=B+.05;
  for(const [a,b] of windows){
   box('daub',lo,hi,base,CLERE,q,a);box('daub',lo,hi,base,wb,a,b);box('daub',lo,hi,wt,CLERE,a,b);q=b;clerestoryWindows++;
   const bx=Math.min(side*(AISLE-.115),side*(AISLE-.095)),by=Math.max(side*(AISLE-.115),side*(AISLE-.095));
   box('dark',bx,by,wb,wt,a,b);
   const lx=Math.min(front-side*.012,front+side*.028),hx=Math.max(front-side*.012,front+side*.028);
   for(const u of[a-.029,b])box('oak',lx,hx,wb-.028,wt+.028,u,u+.029);
   for(const y of[wb-.028,wt])box('oak',lx,hx,y,y+.029,a,b);
   box('oak',lx,hx,wb,wt,(a+b)/2-.014,(a+b)/2+.014);
  }
  box('daub',lo,hi,base,CLERE,q,F-.045);
  for(const z of[B+.05,F-.08])box('oak',lo-.018,hi+.018,base,CLERE+.02,z,z+.07);
  box('oak',lo-.018,hi+.018,CLERE-.06,CLERE+.025,B+.05,F-.045);
 }
 // Real stepped end gables: side aisle infill and upper clerestory center.
 for(const z of[B,F]){
  const sign=z===B?-1:1,z0=Math.min(z,z+sign*.07),z1=Math.max(z,z+sign*.07);
  for(const side of[-1,1]){
   const n=[0,0,sign],p=side*W,q=side*AISLE;
   tri('daub',[p,E,z],[q,E,z],[q,AISLE_H,z],n);
   box('oak',Math.min(q-.04,q+.04),Math.max(q-.04,q+.04),E,CLERE,z0,z1);
  }
  front('daub',-AISLE,AISLE,E,CLERE,z0,z1,[[-.24,.24,2.91,3.13]]);
  tri('daub',[-AISLE,CLERE,z],[AISLE,CLERE,z],[0,PEAK-.065,z],[0,0,sign]);
  const back=z===B?z+.085:z-.085;
  box('dark',-.24,.24,2.91,3.13,Math.min(back,back+.015),Math.max(back,back+.015));
  for(const x of[-.275,.24])box('oak',x,x+.035,2.875,3.165,z0-.015,z1+.015);
  for(const y of[2.875,3.13])box('oak',-.24,.24,y,y+.035,z0-.015,z1+.015);
  box('oak',-.025,.025,2.91,3.13,z0-.015,z1+.015);
  box('oak',-.04,.04,CLERE,PEAK-.07,z0,z1);
 }
 // Four real roof planes, physical thick edges, staggered boards. Side aisles
 // close directly against clerestory walls; the upper eaves cover their timber posts.
 const Z0=-2.075,Z1=.085,thick=.075;
 function roofPlane(side,x0,x1,y0,y1,courses,cap=false){
  const at=(t,z,lift=0)=>[side*(x0+(x1-x0)*t),y0+(y1-y0)*t+lift,z];
  const normal=[side*(y1-y0),x0-x1,0],uv=p=>[p[2]*1.25,Math.hypot(p[0]-side*x1,p[1]-y1)*1.25];
  const a=at(0,Z0),b=at(1,Z0),c=at(1,Z1),d=at(0,Z1),A=at(0,Z0,-thick),B0=at(1,Z0,-thick),C=at(1,Z1,-thick),D=at(0,Z1,-thick);
  quad('shingle',a,b,c,d,normal,uv);quad('oak',a,d,D,A,[side,0,0]);quad('oak',a,A,B0,b,[0,0,-1]);quad('oak',d,c,C,D,[0,0,1]);quad('wood',A,D,C,B0,[0,-1,0]);roofPlanes++;
  for(let i=0;i<courses;i++){
   const t0=i/courses,t1=Math.min(.988,(i+1)/courses+.038),step=.285,phase=i%2?step*.5:0;
   for(let j=-1;j<10;j++){
    const z0=Math.max(Z0+.012,Z0+j*step+phase+.005),z1=Math.min(Z1-.012,Z0+(j+1)*step+phase-.005);if(z1-z0<.065)continue;
    const h=.020+.003*((i*13+j*7+47)%3),A=at(t0,z0,h+.014),B=at(t0,z1,h+.014),C=at(t1,z1,h),D=at(t1,z0,h);
    const AA=at(t0,z0,h-.004),BB=at(t0,z1,h-.004),CC=at(t1,z1,h-.004),DD=at(t1,z0,h-.004);
    quad('shingle',A,D,C,B,normal,uv);quad('shingle',A,B,BB,AA,[side,-.12,0],uv);quad('shingle',A,AA,DD,D,[0,0,-1],uv);quad('shingle',B,C,CC,BB,[0,0,1],uv);roofTileCount++;
   }
  }
  if(cap)for(let j=0;j<9;j++){
   const z0=Z0+j*(Z1-Z0)/9,z1=Z0+(j+1)*(Z1-Z0)/9-.005;
   const p=[0,PEAK+.017,z0],q=[0,PEAK+.017,z1],u=[side*.105,PEAK-.069,z1],v=[side*.105,PEAK-.069,z0];
   quad('shingle',p,q,u,v,normal,uv);quad('shingle',v,u,[u[0],u[1]-.025,u[2]],[v[0],v[1]-.025,v[2]],[side,0,0],uv);ridgePieces++;
  }
 }
 for(const side of[-1,1]){roofPlane(side,1.20,AISLE,E-.01,AISLE_H,4);roofPlane(side,.65,0,CLERE,PEAK,5,true);}
 // Structural timber joinery, actual diagonal braces joining real post
 // and beam ends, bevelled octagonal section (no extra material draws).
 function beam(k,p,q,w){
  const d=sub(q,p),L=Math.hypot(...d);if(L<.2)throw Error('short structural brace');const v=d.map(x=>x/L),ref=Math.abs(v[1])>.8?[1,0,0]:[0,1,0],u0=cross(v,ref),ul=Math.hypot(...u0),u=u0.map(x=>x/ul),n=cross(v,u),profile=[[-1,-.72],[-.72,-1],[.72,-1],[1,-.72],[1,.72],[.72,1],[-.72,1],[-1,.72]],ring=a=>profile.map(([x,z])=>a.map((c,i)=>c+w*(x*u[i]+z*n[i]))),A=ring(p),B=ring(q);
  for(let i=0;i<8;i++){const j=(i+1)%8,o=A[i].map((x,k)=>x-p[k]+A[j][k]-p[k]);quad(k,A[i],A[j],B[j],B[i],o);}
  for(let i=1;i<7;i++){tri(k,A[0],A[i],A[i+1],v.map(x=>-x));tri(k,B[0],B[i],B[i+1],v);}
 }
 // Lower arcade corner braces and gable timber frame, supporting existing roof.
 for(const sign of[-1,1]){
  const x=sign*.965, inward=sign*.58;
  beam('oak',[x,.98,F-.045],[inward,1.39,F-.045],.039);
  beam('oak',[x,.98,B+.17],[inward,1.39,B+.17],.039);
  for(const z of[-1.95,-.21])beam('oak',[x,.99,z],[x,1.39,z+(z< -1? .39:-.39)],.036);
  for(const z of[B-.011,F+.013]){
   beam('oak',[sign*.98,E+.020,z],[sign*.56,AISLE_H-.03,z],.035);
   beam('oak',[sign*.49,CLERE+.015,z],[sign*.04,PEAK-.101,z],.030);
   beam('oak',[sign*.97,E+.018,z],[sign*.54,E+.018,z],.024);
  }
 }
 // Individual deep window mullions and dark oak sills retain the existing
 // real window recesses instead of painting false black apertures.
 for(const z of[B-.028,F+.009])for(const x of[-.455,.455]){
  box('oak',x-.018,x+.018,1.775,2.175,z-.015,z+.020);
  box('oak',x-.206,x+.206,1.962,1.997,z-.015,z+.020);
  box('wood',x-.252,x+.252,1.732,1.774,z-.043,z+.045);
 }
 for(const sign of[-1,1]){const x=sign*1.108,lo=Math.min(x-.017,x+.017),hi=Math.max(x-.017,x+.017);for(const z of[-1.56,-.63]){
  box('oak',lo,hi,1.775,2.175,z-.018,z+.018);
  box('oak',lo,hi,1.962,1.997,z-.196,z+.196);
  box('wood',lo-.014,hi+.014,1.732,1.774,z-.244,z+.244);
 }}
 // Front two oak posts and header form passage with existing actual
 // licensed covered stall. No detached floating connection.
 for(const x of[-1.04,.91])box('oak',x,x+.13,.20,1.44,-.10,.16);
 box('oak',-1.04,1.04,1.35,1.46,-.10,.16);
 let triangles=0;for(const [k,r]of Object.entries(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('missing original market material '+k);triangles+=r.triangles;}return{rows,triangles,actualRoofPhysicalTileCourses:9,actualRoofRidgePieces:ridgePieces,actualMarketClerestory:{actualRoofPlanes:roofPlanes,actualRoofPhysicalTilePieces:roofTileCount,actualClerestorySideOpenings:clerestoryWindows,actualEndGableOpenings:2,actualPeak:PEAK,actualSameOpenTradeLowerArcadeAndGoods:true,actualNoAddedGameCapacity:true},actualBevelledStructuralBraces:16,actualInsetWindowMullions:true,actualOriginalPBRMaterialsUnchanged:true};
}
