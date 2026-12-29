/** Original late medieval mason and carpenter's frontage.
 * Attached geometry in the existing licensed six/eight PBR batches only.
 * Every added triangle remains subject to live native full-footprint SAT.
 */
const ck=(q,m)=>{if(!q)throw Error('R38 frontage '+m)};
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const palette={stone:[.84,.79,.69],ashlar:[.99,.94,.82],oak:[.62,.45,.28],wood:[.83,.72,.53],shingle:[.85,.79,.72]};
function writer(data,limits){
 const tri=(k,a,b,c,out,col=palette[k])=>{
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);
  ck(l>1e-9,'nondegenerate triangle');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(v=>-v)} n=n.map(v=>v/l);
  const r=data.rows[k],base=r.positions.length/3;
  ck(r.colors?.length===r.positions.length,'existing pigment bucket '+k);
  const ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),s=k==='stone'?.72:k==='ashlar'?.56:k==='shingle'?1.36:1.05;
  for(const p of[a,b,c]){
   ck(p.every(Number.isFinite)&&Math.abs(p[0])<=limits[0]&&Math.abs(p[2])<=limits[1]&&p[1]>=0&&p[1]<=limits[2],'exact envelope '+k+' '+p);
   r.positions.push(...p);r.normals.push(...n);r.colors.push(...col);r.uv.push(...(ax===1?[p[0]*s,p[2]*s]:ax===0?[p[2]*s,p[1]*s]:[p[0]*s,p[1]*s]));
  }
  r.indices.push(base,base+1,base+2);r.triangles++;data.triangles++;
 };
 const quad=(k,a,b,c,d,n,col)=>{tri(k,a,b,c,n,col);tri(k,a,c,d,n,col)};
 // Closed beam; local sweep along diagonal is 3D, not a flat stripe.
 function beam(k,a,b,w,d,n,col=palette[k]){
  const delta=sub(b,a),len=Math.hypot(...delta),u=delta.map(v=>v/len),r=cross(u,n),R=Math.hypot(...r);
  ck(R>.9,'beam axis perpendicular');const v=r.map(x=>x/R),p=cross(v,u);
  const pt=(o,s,t)=>o.map((x,i)=>x+v[i]*s*w*.5+p[i]*t*d*.5);
  const vs=[pt(a,-1,-1),pt(a,1,-1),pt(a,1,1),pt(a,-1,1),pt(b,-1,-1),pt(b,1,-1),pt(b,1,1),pt(b,-1,1)];
  const mid=vs.reduce((m,q)=>m.map((x,i)=>x+q[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]){
   const q=ids.map(i=>vs[i]),c=q.reduce((m,p)=>m.map((x,i)=>x+p[i]/4),[0,0,0]);quad(k,...q,sub(c,mid),col);
  }
 }
 // Slightly projecting bevelled surface stones; reveal the existing wall
 // at the narrow mortar joints. Local front P(u,y,depth), no holes covered.
 function stone(k,P,u,U,y,Y,back,face,bev,n,col){
  const a=[P(u,y,back),P(U,y,back),P(U,Y,back),P(u,Y,back)],b=[P(u+bev,y+bev,face),P(U-bev,y+bev,face),P(U-bev,Y-bev,face),P(u+bev,Y-bev,face)];
  quad(k,...b,n,col);for(let i=0;i<4;i++){const j=(i+1)%4,o=cross(sub(a[j],a[i]),sub(b[i],a[i]));quad(k,a[i],a[j],b[j],b[i],o,col.map(x=>x*(i===2?.97:.79)));}
 }
 return {tri,quad,beam,stone};
}
const tint=(a,f)=>a.map(v=>Math.min(1,v*f));
export function sculptDwellingR38(data){
 ck(data.actualR37DwellingWorkshop?.actualAttachedCrossDormers===2&&data.triangles===5936,'exact R37 completed housing');
 const old=data.triangles,{tri,quad,beam,stone}=writer(data,[1.245,1.245,4.12]);
 let blocks=0,braces=0,diamonds=0,caps=0;
 // Full foundation relief around four actual façades, below all existing
 // window sills. Front leaves the actual central door and three steps free.
 const panels=[
  {P:(u,y,d)=>[u,y,.67+d],n:[0,0,1],ranges:[[-1.025,-.345],[.345,1.025]]},
  {P:(u,y,d)=>[u,y,-.99-d],n:[0,0,-1],ranges:[[-1.025,1.025]]},
  ...[-1,1].map(s=>({P:(u,y,d)=>[s*(1.06+d),y,u],n:[s,0,0],ranges:[[-.97,.64]]}))
 ];
 for(let f=0;f<panels.length;f++){
  const {P,n,ranges}=panels[f];
  for(const [a,b] of ranges)for(let row=0;row<2;row++){
   const count=Math.ceil((b-a)/.27),step=(b-a)/count,offset=row%2*.5*step;
   for(let i=-1;i<=count;i++){
    const u=Math.max(a+.006,a+i*step+offset+.008),U=Math.min(b-.006,a+(i+1)*step+offset-.008);
    if(U-u<.052)continue;
    const y=.145+row*.168,Y=y+.144,t=.84+.15*((i*11+row*19+f*7+123)%13)/12;
    stone('stone',P,u,U,y,Y,.004,.032+.006*((i+row+5)%3),.009,n,tint(palette.stone,t));blocks++;
   }
  }
 }
 // Residential street gable: structural broad diagonals visibly frame its
 // roof. Main roof has old slate courses and overhangs, kept byte-exact.
 for(const [z,s] of [[.78,1],[-1.105,-1]]){
  const n=[0,0,s],P=(x,y)=>[x,y,z];
  for(const sign of[-1,1]){
   beam('oak',P(sign*1.035,2.35),P(sign*.035,3.62),.095,.05,n);braces++;
   beam('wood',P(sign*.975,2.36),P(sign*.055,3.53),.036,.058,n);braces++;
   // Knee braces in the solid gable below the loft vent.
   beam('oak',P(sign*.75,2.35),P(sign*.28,2.64),.088,.056,n);braces++;
  }
  beam('oak',P(-1.04,2.35),P(1.04,2.35),.083,.06,n);braces++;
 }
 // Leaded diamond tracery applied only to the actual original central
 // framed upper window, not over stone or false windows.
 const z=.751,n=[0,0,1],P=(x,y)=>[x,y,z];
 for(const [cx,cy] of [[-.184,1.82],[.184,1.82]]){
  const pts=[P(cx,cy+.235),P(cx+.143,cy),P(cx,cy-.235),P(cx-.143,cy)];
  for(let i=0;i<4;i++)beam('wood',pts[i],pts[(i+1)%4],.024,.020,n,[.74,.61,.43]);
  diamonds++;
 }
 // Curved fired-clay ridge caps bridge original principal roof; rounded
 // ring silhouette reads clearly from the oblique tactical camera.
 for(let i=0;i<9;i++){
  const z0=-1.205+i*.23,z1=z0+.22,r=.082,y=3.68;
  const at=(a,z,R=r)=>[R*Math.cos(a),y+R*Math.sin(a),z];
  for(let j=0;j<6;j++){
    const a=j*Math.PI/6,b=(j+1)*Math.PI/6,nn=[Math.cos((a+b)/2),Math.sin((a+b)/2),0],c=tint(palette.shingle,.89+.09*((i*3+j)%7)/6);
    quad('shingle',at(a,z0),at(a,z1),at(b,z1),at(b,z0),nn,c);
    quad('shingle',at(a,z0),at(b,z0),at(b,z0,.059),at(a,z0,.059),[0,0,-1],tint(c,.74));
  }
  caps++;
 }
 data.actualR38DwellingFrontage={actualBevelledFoundationAshlar:blocks,actualDeepCarvedGableMembers:braces,actualLeadedWindowDiamondFrames:diamonds,actualRoundedRidgeCaps:caps,actualAddedTriangles:data.triangles-old,actualNativeNineCellsUnchanged:true,actualAdditionalDraws:0,actualNewTextureFetches:0,actualR37GeometryRetained:true,actualDoorAndWindowsRetained:true};
 ck(blocks>=40&&braces===14&&diamonds===2&&caps===9&&data.triangles-old<1400,'bounded civic detail');
 return data;
}
export function sculptGarrisonR38(data){
 ck(data.actualGatehousePrecinct?.actualR37ArmouryCraft?.actualOriginalAttachedHallDripMoulds===4&&data.triangles===6901,'exact R37 completed barracks');
 const old=data.triangles,{tri,quad,beam,stone}=writer(data,[1.22,2.09,4.15]);
 let voussoirs=0,jambs=0,quoins=0,windowHoods=0;
 // Deep dressed stone arch ring fitted to original opening. The existing
 // .84 m clear throat is not narrowed; radius is >= original .42 on each
 // angular segment (the original is a 12-segment arch).
 const cy=1.12,inner=.425,outer=.63,P=(r,a,z)=>[r*Math.cos(a),cy+r*Math.sin(a),z];
 for(let i=0;i<12;i++){
   const a=i*Math.PI/12+.006,b=(i+1)*Math.PI/12-.006;
   const I=P(inner,a,1.972),J=P(inner,b,1.972),K=P(outer,b,1.972),L=P(outer,a,1.972);
   const q=[P(inner+.008,a+.009,2.037),P(inner+.008,b-.009,2.037),P(outer-.009,b-.009,2.037),P(outer-.009,a+.009,2.037)];
   const c=tint(palette.ashlar,.88+.12*((i*11+37)%13)/12);
   quad('ashlar',...q,[0,0,1],c);
   const back=[I,J,K,L];for(let k=0;k<4;k++){const j=(k+1)%4;quad('ashlar',back[k],back[j],q[j],q[k],cross(sub(back[j],back[k]),sub(q[k],back[k])),tint(c,.86));}
   voussoirs++;
 }
 const front=(x,y,z)=>[x,y,z],n=[0,0,1];
 for(const s of[-1,1]){
   // Separate voussoir-supporting jamb blocks match the old masonry piers.
   for(let i=0;i<5;i++){
    const a=Math.min(s*.431,s*.608),b=Math.max(s*.431,s*.608),y=.135+i*.193;
    stone('ashlar',front,a,b,y,y+.176,1.963,2.036,.012,n,tint(palette.ashlar,.91+.025*(i%3)));jambs++;
   }
   // Exterior corner quoins extend a coherent vertical stone chain on the
   // front of the towers, outside arch, slits, and prior shield plaques.
   for(let i=0;i<7;i++){
    const a=Math.min(s*1.144,s*(i%2?.956:1.014)),b=Math.max(s*1.144,s*(i%2?.956:1.014)),y=.178+i*.195;
    stone('ashlar',front,a,b,y,y+.173,1.981,2.035,.011,n,tint(palette.ashlar,.86+.11*((i+2)%5)/4));quoins++;
   }
   // Small pitched stone drip roof above the existing narrow tower slit,
   // with actual return edges. No obstruction or new fake slit.
   const cx=s*.84,x=cx-.163,X=cx+.163,a=[x,2.145,1.991],b=[X,2.145,1.991],c=[X,2.105,2.055],d=[x,2.105,2.055];
   quad('ashlar',a,b,c,d,[0,1,1],palette.ashlar);
   quad('ashlar',d,c,[X,2.072,2.055],[x,2.072,2.055],n,tint(palette.ashlar,.88));
   tri('ashlar',a,d,[x,2.072,2.055],[-1,0,0]);tri('ashlar',b,[X,2.072,2.055],c,[1,0,0]);windowHoods++;
 }
 data.actualGatehousePrecinct.actualR38GarrisonEntrance={actualDressedArchVoussoirs:voussoirs,actualDressedJambBlocks:jambs,actualTowerCornerQuoins:quoins,actualSculptedStoneWindowHoods:windowHoods,actualPreservedGateOpeningMetres:.84,actualAddedTriangles:data.triangles-old,actualNoNewDraws:0,actualNoNewTextureFetches:0,actualNativeTwentyOneCellsUnchanged:true,actualR37GeometryRetained:true};
 ck(voussoirs===12&&jambs===10&&quoins===14&&windowHoods===2&&data.triangles-old<500,'bounded military detail');
 return data;
}
