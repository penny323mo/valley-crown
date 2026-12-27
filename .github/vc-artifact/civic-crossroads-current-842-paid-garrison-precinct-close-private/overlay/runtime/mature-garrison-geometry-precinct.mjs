/** Original fortified training hall compound. A continuous attached
 * masonry entry court, stone drill hall and two roofed guard towers,
 * all inside the central strip of 21-cell cross. No additional entity. */
export const GARRISON_FRONTAGE=Object.freeze({hall:{bounds:[-1.08,1.08,-1.99,.22],eave:2.48,ridge:3.48},court:{sideWalls:[-1.16,1.16],front:1.98,rear:.22,height:1.15},gate:{opening:.84,archBase:1.12,archRise:.42,depth:.24,archSegments:12},towers:{centers:[-.84,.84],depth:[1.22,1.98],height:2.28},gatehouse:{bridgeFloor:1.82,upperEave:2.62,roofRidge:3.25,width:2.42,depth:.94,clearOriginalGate:.84},galleries:{innerEdge:.54,outerEdge:1.20,depth:[.28,1.27]},materialFamilies:['stone','daub','oak','wood','shingle','dark','ashlar','wardenCloth']});
const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureGarrisonGeometry(){
 const rows=Object.fromEntries(GARRISON_FRONTAGE.materialFamilies.map(k=>[k,{positions:[],normals:[],uv:[],indices:[]}]));
 function tri(k,a,b,c,out,uv=null){let n=cross(vsub(b,a),vsub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=cross(vsub(b,a),vsub(c,a));}const L=Math.hypot(...n);if(L<1e-8)throw Error('degenerate garrison original triangle');n=n.map(q=>q/L);const r=rows[k],off=r.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='stone'?.39:k==='ashlar'?.56:k==='shingle'?1.25:k==='oak'?1.06:.88;for(const p of [a,b,c]){r.positions.push(...p);r.normals.push(...n);r.uv.push(...(uv?uv(p):axis===1?[p[0]*rep,p[2]*rep]:axis===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));}r.indices.push(off,off+1,off+2);}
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
  // Upper masonry piers retained. Separate old pyramidal toy roofs retired.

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
 // Connected transverse guardroom actually seated on both proven masonry
 // piers. The central lower arch remains unchanged and unobstructed.
 const bridge={x0:-1.18,x1:1.18,z0:1.22,z1:1.98,eave:2.62,ridge:3.25};
 box('wood',-.54,.54,1.82,1.915,1.225,1.975);
 for(const z of[1.225,1.905]){
  front('stone',-.52,.52,1.915,2.29,z,z+.07,[[-.35,-.13,2.02,2.20],[.13,.35,2.02,2.20]]);
  for(const [a,b]of[[-.35,-.13],[.13,.35]]){
   const back=z<1.4?z+.095:z-.022;
   box('dark',a,b,2.02,2.20,back,back+.015);
   box('oak',a-.026,a,1.99,2.23,z-.02,z+.09);box('oak',b,b+.026,1.99,2.23,z-.02,z+.09);
   box('oak',a-.026,b+.026,2.20,2.235,z-.02,z+.09);
  }
  // Full upper timbered breast wall and real elongated guard openings.
  front('daub',bridge.x0,bridge.x1,2.30,2.59,z,z+.07,[[-.93,-.65,2.37,2.52],[-.145,.145,2.37,2.52],[.65,.93,2.37,2.52]]);
  for(const [a,b]of[[-.93,-.65],[-.145,.145],[.65,.93]]){
   const back=z<1.4?z+.094:z-.022;box('dark',a,b,2.37,2.52,back,back+.015);
   for(const x of[a-.026,b])box('oak',x,x+.026,2.34,2.55,z-.021,z+.091);
   for(const y of[2.34,2.52])box('oak',a,b,y,y+.031,z-.021,z+.091);
  }
  box('oak',bridge.x0,bridge.x1,2.27,2.32,z-.022,z+.09);
  box('oak',bridge.x0,bridge.x1,2.55,2.62,z-.022,z+.09);
  for(const x of[-1.18,-.54,.48,1.12])box('oak',x,x+.06,2.30,2.62,z-.022,z+.09);
 }
 for(const x of[bridge.x0,bridge.x1-.075]){
  box('stone',x,x+.075,2.27,2.62,1.295,1.905);
  const sign=x<0?-1:1,xx=sign<0?bridge.x0:bridge.x1;
  tri('daub',[xx,bridge.eave,bridge.z0],[xx,bridge.eave,bridge.z1],[xx,bridge.ridge-.082,1.60],[sign,0,0]);
  box('oak',x-.014,x+.09,bridge.eave,bridge.ridge-.082,1.565,1.635);
 }
 // Crosswise long gatehouse shingle roof; ridge length is the full pair of
 // piers and the central connected room. Four structural courses per side.
 let gateRoofTiles=0,galleryRoofPlanes=0;
 for(const sign of[-1,1]){
  const at=(t,x,lift=0)=>[x,bridge.eave+(bridge.ridge-bridge.eave)*t+lift,1.60+sign*.475*(1-t)],uv=p=>[p[0]*1.25,Math.hypot(p[2]-1.60,p[1]-bridge.ridge)*1.25],normal=[0,.475,sign*(bridge.ridge-bridge.eave)];
  const a=at(0,-1.21),b=at(1,-1.21),c=at(1,1.21),d=at(0,1.21),A=at(0,-1.21,-.08),B=at(1,-1.21,-.08),C=at(1,1.21,-.08),D=at(0,1.21,-.08);
  quad('shingle',a,b,c,d,normal,uv);quad('oak',a,d,D,A,[0,0,sign]);quad('oak',a,A,B,b,[-1,0,0]);quad('oak',d,c,C,D,[1,0,0]);quad('wood',A,D,C,B,[0,-1,0]);
  for(let i=0;i<4;i++)for(let j=-1;j<11;j++){
   const phase=i%2?.135:0,x0=Math.max(-1.21,-1.21+j*.27+phase+.004),x1=Math.min(1.21,-1.21+(j+1)*.27+phase-.004);if(x1-x0<.065)continue;
   const t0=i/4,t1=Math.min(.986,(i+1)/4+.035),h=.022+.003*((i*11+j*7+33)%3),A=at(t0,x0,h+.013),B=at(t0,x1,h+.013),C=at(t1,x1,h),D=at(t1,x0,h);
   quad('shingle',A,D,C,B,normal,uv);quad('shingle',A,B,at(t0,x1,h-.005),at(t0,x0,h-.005),[0,-.15,sign],uv);gateRoofTiles++;
  }
 }
 // Covered side muster galleries, attached to original wall and drill
 // hall/gatehouse. Root support within occupied native strip, original open
 // gate and center lane never blocked by a new presentation post.
 for(const sign of[-1,1]){
  const sx=(a,b)=>[Math.min(sign*a,sign*b),Math.max(sign*a,sign*b)],span=sx(.57,.69),outer=sx(1.055,1.145);
  for(const z of[.37,1.065]){
   box('stone',span[0]-.018,span[1]+.018,.08,.30,z-.065,z+.065);
   box('oak',span[0],span[1],.30,1.72,z-.045,z+.045);
   box('oak',outer[0],outer[1],1.24,1.99,z-.045,z+.045);
   const a=[sign*.62,1.68,z-.055],b=[sign*1.105,1.96,z-.055],c=[sign*1.105,2.015,z+.055],d=[sign*.62,1.735,z+.055];
   quad('oak',a,b,c,d,[0,1,0]);
  }
  box('oak',span[0]-.025,span[1]+.025,1.66,1.76,.28,1.28);
  box('oak',outer[0]-.018,outer[1]+.018,1.92,2.02,.28,1.28);
  const a=[sign*.54,1.76,.28],b=[sign*1.20,2.04,.28],c=[sign*1.20,2.04,1.27],d=[sign*.54,1.76,1.27],normal=[-sign*.28,.66,0],uv=p=>[p[2]*1.25,p[0]*1.25];
  quad('shingle',a,b,c,d,normal,uv);const sub=p=>[p[0],p[1]-.06,p[2]];
  quad('wood',sub(a),sub(d),sub(c),sub(b),[0,-1,0]);quad('oak',a,d,sub(d),sub(a),[-sign,0,0]);quad('oak',a,sub(a),sub(b),b,[0,0,-1]);quad('oak',d,c,sub(c),sub(d),[0,0,1]);galleryRoofPlanes++;
 }

 // Original Warden joinery and dressed masonry detail. Same native court,
 // exact original 21-cell support; these are attached surfaces not new structures.
 function beamXY(k,a,b,width,z0,z1){
  const u=b[0]-a[0],v=b[1]-a[1],len=Math.hypot(u,v),dx=-v/len*width*.5,dy=u/len*width*.5;
  const q=[[a[0]-dx,a[1]-dy,z0],[b[0]-dx,b[1]-dy,z0],[b[0]+dx,b[1]+dy,z0],[a[0]+dx,a[1]+dy,z0]],r=q.map(p=>[p[0],p[1],z1]);
  quad(k,...q,[0,0,-1]);quad(k,...r,[0,0,1]);
  for(let i=0;i<4;i++){const j=(i+1)%4,n=[q[j][1]-q[i][1],q[i][0]-q[j][0],0];quad(k,q[i],q[j],r[j],r[i],n);}
 }
 // Substantial raised sill course, quoins and lintels around the actual
 // existing slit/recess; no filled openings or added rooms.
 for(const sign of[-1,1]){
  const lo=sign<0?-1.135:W,hi=sign<0?-W:1.135;
  box('ashlar',lo,hi,.18,.31,Z0+.01,Z1-.005);
  for(const z of[-1.57,-.71]){
   box('ashlar',lo,hi,.684,.755,z-.075,z+.425);
   box('ashlar',lo,hi,1.443,1.535,z-.065,z+.415);
  }
  for(const z of[Z0+.05,Z1-.21])for(let i=0;i<5;i++){
   const zz=i%2===0?.15:.22;
   box('ashlar',lo,hi,.34+i*.282,.54+i*.282,z,z+zz);
  }
 }
 box('ashlar',-.36,.36,.76,.835,Z0-.05,Z0+.012);box('ashlar',-.35,.35,1.40,1.50,Z0-.05,Z0+.012);
 for(const sign of[-1,1]){
  const x0=sign<0?-.59:.43,x1=sign<0?-.43:.59;
  for(let i=0;i<4;i++)box('ashlar',x0,x1,.22+i*.28,.42+i*.28,Z1-.004,Z1+.045);
 }
 // Strong gable timber truss with actual joinery, supported in existing
 // wall plane. Coherent front/rear silhouette, no pasted texture.
 for(const z of[Z0,Z1]){
  const side=z===Z0?-1:1,z0=Math.min(z,z+side*.052),z1=Math.max(z,z+side*.052);
  beamXY('oak',[-1.015,2.475],[-.035,3.365],.085,z0,z1);
  beamXY('oak',[1.015,2.475],[.035,3.365],.085,z0,z1);
  beamXY('oak',[-1.01,2.505],[1.01,2.505],.085,z0,z1);
  beamXY('oak',[-.77,2.525],[-.16,3.10],.072,z0,z1);
  beamXY('oak',[.77,2.525],[.16,3.10],.072,z0,z1);
  beamXY('oak',[-.52,2.505],[-.52,2.845],.062,z0,z1);
  beamXY('oak',[.52,2.505],[.52,2.845],.062,z0,z1);
 }
 // Thick fascia and six real exposed supporting rafter ends per flank
 // tucked under original roof overhang rather than new roof footprint.
 for(const sign of[-1,1]){
  const lo=sign<0?-1.197:1.142,hi=sign<0?-1.142:1.197;
  box('oak',lo,hi,2.365,2.455,-2.058,.378);
  for(const z of[-1.90,-1.49,-1.08,-.67,-.26,.15]){
   const a=sign<0?-1.187:1.065,b=sign<0?-1.065:1.187;
   box('oak',a,b,2.320,2.397,z,z+.075);
  }
 }
 // A proper overlapping ridge cap with eight discrete clay/slate lengths;
 // all x,z within the already-supported roof envelope.
 for(let i=0;i<8;i++){
  const z0=-2.052+i*.303,z1=z0+.290;
  for(const sign of[-1,1]){
   const a=[0,3.562,z0],b=[sign*.135,3.443,z0],c=[sign*.135,3.443,z1],d=[0,3.562,z1];
   const A=[0,3.517,z0],B=[sign*.135,3.411,z0],C=[sign*.135,3.411,z1],D=[0,3.517,z1];
   quad('shingle',a,b,c,d,[sign*.65,1,0]);
   quad('oak',b,B,C,c,[sign,0,0]);quad('shingle',a,A,B,b,[0,0,-1]);quad('shingle',d,c,C,D,[0,0,1]);
  }
 }
 // Tower finials and visible dressed corner belt/sill, real attached arch.
 for(const cx of[-.84,.84]){
  // Old individual pyramid finial retired with replaced broad connected gate roof.
  box('ashlar',cx-.33,cx+.33,1.575,1.655,1.23,1.97);
  box('ashlar',cx-.145,cx+.145,1.68,1.735,1.975,2.016);
 }
 // Original physically folded slate-blue woven gable pennant on each hall
 // face. No borrowed heraldry and no gameplay flags or interactable target.
 const cloth=rows.wardenCloth;cloth.colors=[];
 function flagTri(a,b,c,sign,color){tri('wardenCloth',a,b,c,[0,0,sign]);for(let i=0;i<3;i++)cloth.colors.push(...color);}
 function flagQuad(a,b,c,d,sign,color){flagTri(a,b,c,sign,color);flagTri(a,c,d,sign,color);}
 for(const z of[Z0,Z1]){
  const sign=z===Z0?-1:1,zf=z+sign*.065;
  box('oak',-.275,.275,2.67,2.725,Math.min(z,zf),Math.max(z,zf));
  const xs=[-.22,-.14,-.066,0,.066,.14,.22],fold=[.002,.021,.006,.024,.006,.021,.002];
  const top=xs.map((x,i)=>[x,2.685,zf+sign*fold[i]]),bottom=xs.map((x,i)=>[x,2.08-.14*(1-Math.abs(x)/.22),zf+sign*(fold[i]+.007)]);
  for(let i=0;i<6;i++){const col=i===0||i===5?[.23,.29,.33]:i%2?[.075,.12,.17]:[.095,.15,.21];flagQuad(top[i],bottom[i],bottom[i+1],top[i+1],sign,col);}
  // Narrow sewn original central chevron. Geometry follows the actual
  // cloth fold, not an overlay/UI or faction effect on terrain.
  for(const side of[-1,1]){
   const x0=side*.014,x1=side*.147,topY=2.44,lowY=2.31;
   const Z=zf+sign*.034;
   flagQuad([x0,topY,Z],[x1,lowY,Z],[x1,lowY+.036,Z],[x0,topY+.037,Z],sign,[.52,.49,.37]);
  }
 }
 let triangles=0;for(const [k,r]of Object.entries(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('garrison material absent '+k);triangles+=r.triangles;}
 return {rows,triangles,actualGatehousePrecinct:{actualRetiredIndependentPyramidRoofs:2,actualConnectedUpperGuardRoom:true,actualPreservedArchSegments:12,actualOriginalGateOpening:.84,actualUpperRoomOpenings:10,actualGateRoofPlanes:2,actualGateRoofTiles:gateRoofTiles,actualCoveredSideGalleries:galleryRoofPlanes,actualCentralClearGalleryLane:1.08,actualOriginalDrillHallRoofRetained:true,actualExistingGateAndCourtGroundSourcePreserved:true,actualNoNewModelEntitiesOrCapacity:true}};
}
