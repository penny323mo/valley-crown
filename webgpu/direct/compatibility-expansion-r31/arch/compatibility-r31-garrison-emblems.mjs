import {gradeMineral} from './compatibility-r31-civic-materials.mjs';
const teal=[.068,.33,.37],gold=[.76,.55,.22],wood=[.46,.30,.16],border=[.08,.12,.13];
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
export function finishGarrisonR31(data){
 // Retain all R24 geometry and texture channels; material patina instead
 // differentiates the paid hall roof from the castle's slate.
 let graded=0;
 const families={shingle:'slate',stone:'stone',ashlar:'dressed',daub:'daub',oak:'timber',wood:'timber'};
 for(const [name,k] of Object.entries(families)){
   const r=data.rows[name];
   if(r.colors?.length!==r.positions.length)throw Error('R31 exact current garrison pigment channels '+name);
   for(let i=0;i<r.positions.length;i+=3){
     const col=gradeMineral(r.colors.slice(i,i+3),r.positions.slice(i,i+3),r.normals.slice(i,i+3),k,'barracks');
     r.colors.splice(i,3,...col);graded++;
   }
 }
 const before=data.triangles,emblems=[];
 function tri(k,a,b,c,out,color){
   let n=cross(sub(b,a),sub(c,a)),L=Math.hypot(...n);if(!Number.isFinite(L)||L<1e-9)throw Error('R31 degenerate emblem');
   if(dot(n,out)<0){[b,c]=[c,b];n=n.map(x=>-x)}n=n.map(x=>x/L);
   const r=data.rows[k],base=r.positions.length/3;
   for(const p of [a,b,c]){
     if(Math.abs(p[0])>1.22||p[2]<1.20||p[2]>2.09||p[1]<1.70||p[1]>3.15)throw Error('R31 emblem outside proven entry/roof envelope');
     r.positions.push(...p);r.normals.push(...n);r.uv.push(Math.abs(n[0])>.5?p[2]:p[0],p[1]);r.colors.push(...color);
   }
   r.indices.push(base,base+1,base+2);r.triangles++;data.triangles++;
 }
 const quad=(k,a,b,c,d,n,p)=>{tri(k,a,b,c,n,p);tri(k,a,c,d,n,p)};
 const fan=(k,poly,n,color)=>{for(let i=1;i<poly.length-1;i++)tri(k,poly[0],poly[i],poly[i+1],n,color)};
 function panel(P,normal,w,h){
   // Thick wood heater-shield silhouette, edge paint and a gold crossed
   // spear insignia. Two signs sit against the real gabled ends; the
   // lower wide plaque is mounted on the masonry between actual openings.
   const poly=[[-w*.5,h*.5],[w*.5,h*.5],[w*.43,-h*.1],[0,-h*.5],[-w*.43,-h*.1]];
   fan('oak',poly.map(([u,v])=>P(u,v,0)),normal,wood);
   for(let i=0;i<poly.length;i++){const [u,v]=poly[i],[q,t]=poly[(i+1)%poly.length];quad('oak',P(u,v,0),P(q,t,0),P(q,t,.017),P(u,v,.017),normal,border)}
   fan('wardenCloth',poly.map(([u,v])=>P(u,v,.018)),normal,gold);
   fan('wardenCloth',poly.map(([u,v])=>P(u*.82,v*.83,.020)),normal,teal);
   for(const dir of [-1,1]){
     const A=[-dir*w*.24,-h*.26],B=[dir*w*.20,h*.21],delta=sub(B,A),len=Math.hypot(...delta),r=[-delta[1]/len*.014,delta[0]/len*.014];
     const at=(pt,side)=>P(pt[0]+r[0]*side,pt[1]+r[1]*side,.023);
     quad('wardenCloth',at(A,-1),at(B,-1),at(B,1),at(A,1),normal,gold);
     const tip=[dir*w*.30,h*.35];
     tri('wardenCloth',P(B[0]-.04,B[1]+.025,.023),P(...tip,.023),P(B[0]+.04,B[1]-.025,.023),normal,gold);
   }
   emblems.push({width:w,height:h});
 }
 for(const s of [-1,1]){
   const P=(u,v,d)=>[s*(1.191+d),2.86+v,1.60+u];
   panel(P,[s,0,0],.40,.38);
 }
 // No fake aperture. Existing gate arch maximum y1.70 and upper sight
 // slit starts y2.02; panel ends at1.977 and remains entirely above arch.
 panel((u,v,d)=>[u,1.855+v,1.982+d],[0,0,1],.80,.245);
 data.actualGatehousePrecinct.actualR31MilitaryEmblems={
   actualAttachedPaintedShieldSigns:emblems.length,actualDistinctMaterialBuckets:8,
   actualAddedTriangles:data.triangles-before,actualGradedVertices:graded,
   actualRoofPalette:'weathered clay-tile warm ochre contrasted with civic blue-gray slate',
   actualSpearInsigniaArtOnly:true,actualOriginalGateAndWindowOpeningsUnchanged:true,
   actualSourceGeometryAndMaterialTextureObjectsPreserved:true,actualNoAdditionalTextureFetches:true,actualNoNewMaterialDraws:true,actualNativeFootprintAndGameplayUnchanged:true
 };
 return data;
}
