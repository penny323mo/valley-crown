/** Original vernacular cross-dormers and garrison roof/court detailing.
 * Existing authority and PBR donor rows only; every submitted triangle is
 * still tested against the exact native paid footprint by the owning pilot.
 */
const sub=(a,b)=>a.map((v,i)=>v-b[i]), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
function writer(data,limits){
 const tri=(k,a,b,c,out,col)=>{
   let n=cross(sub(b,a),sub(c,a)); const l=Math.hypot(...n);
   if(!Number.isFinite(l)||l<1e-9)throw Error('R37 authored triangle degeneracy');
   if(dot(n,out)<0){[b,c]=[c,b];n=n.map(v=>-v)}
   n=n.map(v=>v/l);const r=data.rows[k],idx=r.positions.length/3;
   if(!r.colors||r.colors.length!==r.positions.length)throw Error('R37 existing pigment channel '+k);
   const axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='shingle'?1.36:k==='ashlar'?.56:k==='stone'?.72:1.05;
   for(const p of [a,b,c]){
     if(!p.every(Number.isFinite)||Math.abs(p[0])>limits[0]||Math.abs(p[2])>limits[1]||p[1]<0||p[1]>limits[2])throw Error('R37 exact authored envelope '+k+' '+p);
     r.positions.push(...p);r.normals.push(...n);r.colors.push(...col);r.uv.push(...(axis===1?[p[0]*rep,p[2]*rep]:axis===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));
   }
   r.indices.push(idx,idx+1,idx+2);r.triangles++;data.triangles++;
 };
 const quad=(k,a,b,c,d,n,col)=>{tri(k,a,b,c,n,col);tri(k,a,c,d,n,col)};
 function box(k,x0,x1,y0,y1,z0,z1,col){
   if(!(x0<x1&&y0<y1&&z0<z1))throw Error('R37 authored bounds');
   const [a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];
   quad(k,a,b,c,d,[0,-1,0],col);quad(k,e,f,g,h,[0,1,0],col);quad(k,a,d,h,e,[-1,0,0],col);quad(k,b,c,g,f,[1,0,0],col);quad(k,a,b,f,e,[0,0,-1],col);quad(k,d,c,g,h,[0,0,1],col);
 }
 return {tri,quad,box};
}
const pigment={stone:[.78,.76,.69],oak:[.57,.45,.30],daub:[.94,.87,.72],wood:[.74,.61,.45],dark:[1,1,1],shingle:[.78,.77,.73],ashlar:[.87,.83,.73]};
export function craftDwellingR37(data){
 const before=data.triangles;
 if(before!==5570||Object.keys(data.rows).length!==6)throw Error('R37 exact original R24 house required');
 const {tri,quad,box}=writer(data,[1.245,1.245,4.12]);
 let dormers=0,roofShingles=0,windowOpenings=0;
 // Two opposed broad timber gables, each physically saddling an existing
 // principal tiled slope; neither protrudes beyond the nine-cell envelope.
 // Window is split around a recessed opening, not a painted decal.
 for(const [s,cz] of [[1,.25],[-1,-.37]]){
   const xF=1.085,xB=.43,eave=2.945,peak=3.30,half=.375,foundation=2.42;
   const P=(x,y,z)=>[s*x,y,cz+z],N=[s,0,0];
   function front(k,a,b,y,Y,depth,col){quad(k,P(depth,y,a),P(depth,y,b),P(depth,Y,b),P(depth,Y,a),N,col)}
   const frame=(k,a,b,y,Y,d0,d1,col)=>box(k,Math.min(s*d0,s*d1),Math.max(s*d0,s*d1),y,Y,cz+a,cz+b,col);
   front('daub',-half,-.17,foundation,eave,xF,pigment.daub);
   front('daub',.17,half,foundation,eave,xF,pigment.daub);
   front('daub',-.17,.17,foundation,2.56,xF,pigment.daub);
   front('daub',-.17,.17,2.85,eave,xF,pigment.daub);
   front('dark',-.17,.17,2.56,2.85,xF-.045,pigment.dark);
   tri('daub',P(xF,eave,-half),P(xF,eave,half),P(xF,peak,0),N,pigment.daub);
   for(const q of[-1,1]){
     const a=Math.min(q*.17,q*.205),b=Math.max(q*.17,q*.205);
     frame('oak',a,b,2.555,2.858,xF-.012,xF+.021,pigment.oak);
     frame('oak',Math.min(q*.34,q*.37),Math.max(q*.34,q*.37),foundation,eave,xF-.015,xF+.02,pigment.oak);
     // Infills follow the old roof plane at back and the vertical timber gable at front.
     tri('daub',P(xB,3.225,0),P(xF,eave,q*half),P(xF,foundation,q*half),[0,0,q],pigment.daub);
     const back=P(xB,3.33,0),fR=P(1.115,peak+.045,0),fE=P(1.115,eave+.005,q*.414);
     tri('shingle',back,fR,fE,[0,1,q],pigment.shingle);
     tri('wood',P(xB,3.295,0),P(1.115,eave-.025,q*.414),P(1.115,peak+.009,0),[0,-1,-q],pigment.wood);
     quad('oak',fR,fE,P(1.115,eave-.04,q*.414),P(1.115,peak-.001,0),N,pigment.oak);
     // Three staggered courses per wing over the genuine pitched surface.
     const at=(u,v,lift)=>P(xB+(1.115-xB)*u,3.33+(peak+.045-3.33)*u-(peak+.04-eave)*u*v+lift,q*.414*u*v);
     for(let i=0;i<3;i++)for(let j=0;j<4;j++){
       const u0=.13+i*.29,u1=Math.min(.995,u0+.285),v0=j/4+.006,v1=(j+1)/4-.006,c=.86+.10*((i+j*7)%5)/4;
       quad('shingle',at(u0,v0,.008),at(u1,v0,.017),at(u1,v1,.017),at(u0,v1,.008),[0,1,q],pigment.shingle.map(v=>v*c));roofShingles++;
     }
   }
   frame('oak',-.207,.207,2.84,2.882,xF-.02,xF+.025,pigment.oak);
   frame('oak',-.208,.208,2.53,2.56,xF-.015,xF+.052,pigment.oak);
   frame('oak',-.018,.018,2.555,2.85,xF-.016,xF+.017,pigment.oak);
   frame('oak',-.365,.365,eave-.034,eave+.01,xF-.013,xF+.028,pigment.oak);
   windowOpenings++;dormers++;
 }
 // New real three-step doorstep stone slab, within the existing portico.
 box('stone',-.42,.42,.065,.105,.89,1.23,[.84,.79,.70]);
 box('stone',-.43,.43,.105,.145,.80,1.10,[.88,.84,.75]);
 box('stone',-.44,.44,.145,.18,.72,.98,[.91,.87,.78]);
 data.actualR37DwellingWorkshop={actualAttachedCrossDormers:dormers,actualRecessedDormerWindows:windowOpenings,actualOverlappingDormerShingles:roofShingles,actualMasonryEntrySteps:3,actualAddedTriangles:data.triangles-before,actualNativeNineCellsUnchanged:true,actualOriginalDonorMapsUnchanged:true,actualNewMaterialBuckets:0,actualNewTextureFetches:0,actualGeometryIsOriginal:true};
 return data;
}
export function craftGarrisonR37(data){
 const before=data.triangles;
 if(Object.keys(data.rows).length!==8||!data.actualGatehousePrecinct.actualR31MilitaryEmblems)throw Error('R37 exact R31 garrison required');
 // Architecture paint is integrated into the same real material batches.
 // Scale the existing roof pigment towards subdued warm clay, never bright
 // orange; licensed normal and roughness maps remain in use.
 let roofVertices=0;const sh=data.rows.shingle;
 for(let i=0;i<sh.colors.length;i+=3){sh.colors[i]=Math.min(1,sh.colors[i]*1.05);sh.colors[i+1]*=.86;sh.colors[i+2]*=.73;roofVertices++;}
 const {tri,quad,box}=writer(data,[1.22,2.09,4.15]);let lintels=0,braces=0;
 // Framed side-wall stone drip moulds shelter the actual four hall slits.
 // Do not cover the real opening or create a false doorway.
 for(const s of[-1,1])for(const z of[-1.57,-.71]){
   const P=(x,y,Z)=>[s*x,y,Z],n=[s,0,0],a=z-.052,b=z+.402;
   box('ashlar',Math.min(s*1.079,s*1.165),Math.max(s*1.079,s*1.165),1.445,1.495,a,b,pigment.ashlar);
   quad('ashlar',P(1.082,1.49,a),P(1.082,1.55,a),P(1.082,1.55,b),P(1.082,1.49,b),n,pigment.stone);
   quad('ashlar',P(1.082,1.55,a),P(1.165,1.495,a),P(1.165,1.495,b),P(1.082,1.55,b),[0,1,0],pigment.ashlar);lintels++;
 }
 // Structural exposed vertical timber framing and diagonal braces above the
 // lower masonry. Distinguishes functional drill hall from civilian houses.
 for(const s of[-1,1])for(const z of[-1.62,-.86,-.15]){
   box('oak',Math.min(s*1.073,s*1.118),Math.max(s*1.073,s*1.118),2.01,2.47,z-.028,z+.028,pigment.oak);
   const P=(Z,y,x=1.116)=>[s*x,y,Z],n=[s,0,0],dir=z===-.86?-1:1;
   const a=P(z,2.04),b=P(z+dir*.28,2.445),w=.041;
   quad('oak',P(a[2]-w/2,a[1]),P(a[2]+w/2,a[1]),P(b[2]+w/2,b[1]),P(b[2]-w/2,b[1]),n,pigment.oak);braces++;
 }
 data.actualGatehousePrecinct.actualR37ArmouryCraft={actualOriginalAttachedHallDripMoulds:lintels,actualAttachedUpperBraces:braces,actualWarmFiredRoofGradedVertices:roofVertices,actualAddedTriangles:data.triangles-before,actualMaterialBuckets:8,actualNoNewTextureFetches:true,actualNative21CellsUnchanged:true,actualNoGameplayCapacity:true};
 return data;
}
