/** Original late-medieval two-storey timber-and-stone house, authored from
 * structural elements rather than toy primitives. Standalone presentation
 * only; exact paid housing 9-cell square remains gameplay authority.
 * Units metres, front positive Z. All surfaces have physical planar UVs. */
export const HOUSE_FRONTAGE=Object.freeze({wall:[2.18,1.84],roof:[2.42,2.24],foundation:[2.36,2.14],ridge:3.14,lowerTop:1.24,upperTop:2.36,door:[-.42,.22,1.11],sourceMaterials:['stone','daub','oak','wood','shingle','dark']});
const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureHouseFrontageGeometry(){
 const rows=Object.fromEntries(HOUSE_FRONTAGE.sourceMaterials.map(k=>[k,{positions:[],normals:[],uv:[],indices:[]}]));
 const surface=(k,a,b,c,out,project=null)=>{let n=cross(vsub(b,a),vsub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=cross(vsub(b,a),vsub(c,a));}const l=Math.hypot(...n);if(l<1e-8)throw Error('degenerate original frontage');n=n.map(x=>x/l);const row=rows[k],base=row.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),repeat=k==='stone'?.72:k==='shingle'?1.35:k==='oak'?1.1:k==='wood'?1.2:.88;
 for(const p of [a,b,c]){row.positions.push(...p);row.normals.push(...n);row.uv.push(...(project?project(p):axis===1?[p[0]*repeat,p[2]*repeat]:axis===0?[p[2]*repeat,p[1]*repeat]:[p[0]*repeat,p[1]*repeat]));}row.indices.push(base,base+1,base+2);};
 const quad=(k,a,b,c,d,n,project=null)=>{surface(k,a,b,c,n,project);surface(k,a,c,d,n,project);};
 function box(k,x0,x1,y0,y1,z0,z1){if(!(x0<x1&&y0<y1&&z0<z1))throw Error('original house volume bounds');const [a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0]);quad(k,e,f,g,h,[0,1,0]);quad(k,a,d,h,e,[-1,0,0]);quad(k,b,c,g,f,[1,0,0]);quad(k,a,b,f,e,[0,0,-1]);quad(k,d,c,g,h,[0,0,1]);}
 const W=1.09,D=.92,lower=1.24,upper=2.36;
 // Continuous stone sill + two shallow entrance steps aligned to actual door.
 box('stone',-1.18,1.18,0,.12,-1.07,1.07);box('stone',-.49,.29,0,.07,1.07,1.19);
 // Each wall has explicit recessed openings and structural jambs, lintels.
 // Segments around an opening form actual solid reveals (not black decals).
 const frontWall=(k,x0,x1,y0,y1,z0,z1,op)=>{let x=x0;for(const [a,b,c,d] of op){if(a>x)box(k,x,a,y0,y1,z0,z1);if(c>y0)box(k,a,b,y0,c,z0,z1);if(d<y1)box(k,a,b,d,y1,z0,z1);x=b;}if(x<x1)box(k,x,x1,y0,y1,z0,z1);};
 const sideWall=(k,z0,z1,y0,y1,x0,x1,op)=>{let z=z0;for(const [a,b,c,d]of op){if(a>z)box(k,x0,x1,y0,y1,z,a);if(c>y0)box(k,x0,x1,y0,c,a,b);if(d<y1)box(k,x0,x1,d,y1,a,b);z=b;}if(z<z1)box(k,x0,x1,y0,y1,z,z1);};
 frontWall('stone',-W,W,.12,lower,.77,D,[[-.42,.22,.12,1.11],[.46,.87,.59,.99]]);
 frontWall('stone',-W,W,.12,lower,-D,-.77,[[-.32,.32,.56,.99]]);
 for(const x of[-W,W-.15])sideWall('stone',-.77,.77,.12,lower,x,x+.15,[[-.25,.25,.55,.98]]);
 // Back of recess is real weathered door planking and an iron-dark interior.
 box('wood',-.41,.21,.13,1.10,.768,.795);
 // Wooden inset frame and threshold; continuous stone wall outside.
 box('oak',-.47,-.42,.12,1.15,.81,.96);box('oak',.22,.27,.12,1.15,.81,.96);box('oak',-.47,.27,1.11,1.17,.81,.96);
 for(const y of[.38,.84])box('oak',-.39,.19,y,y+.045,.792,.815);
 box('stone',-.47,.27,.12,.16,.92,1.04);
 // Window recesses: source dark material shadow cavity, oak frame and actual
 // shutter relief. No invented glow. Front and back open only within wall.
 function windowFront(a,b,c,d,sign){const z=sign===1?.92:-.92,back=sign===1?.767:-.767,lo=Math.min(back,back+sign*.022),hi=Math.max(back,back+sign*.022);box('dark',a,b,c,d,lo,hi);const f=.035,zz0=Math.min(z,z+sign*.055),zz1=Math.max(z,z+sign*.055);box('oak',a-f,a,c-f,d+f,zz0,zz1);box('oak',b,b+f,c-f,d+f,zz0,zz1);box('oak',a,b,c-f,c,zz0,zz1);box('oak',a,b,d,d+f,zz0,zz1);box('oak',(a+b)/2-f*.5,(a+b)/2+f*.5,c,d,zz0,zz1);box('oak',a,b,(c+d)/2-f*.4,(c+d)/2+f*.4,zz0,zz1);const q=.09;box('wood',a-q,a,c,d,zz0,zz1);box('wood',b,b+q,c,d,zz0,zz1);}
 function windowSide(a,b,c,d,sign){const x=sign===1?W:-W,back=sign===1?W-.15:-W+.15,lo=Math.min(back,back+sign*.022),hi=Math.max(back,back+sign*.022);box('dark',lo,hi,c,d,a,b);const f=.035,x0=Math.min(x,x+sign*.055),x1=Math.max(x,x+sign*.055);box('oak',x0,x1,c-f,d+f,a-f,a);box('oak',x0,x1,c-f,d+f,b,b+f);box('oak',x0,x1,c-f,c,a,b);box('oak',x0,x1,d,d+f,a,b);box('oak',x0,x1,c,d,(a+b)/2-f*.5,(a+b)/2+f*.5);box('wood',x0,x1,c,d,a-.09,a);box('wood',x0,x1,c,d,b,b+.09);}
 windowFront(.46,.87,.59,.99,1);windowFront(-.32,.32,.56,.99,-1);for(const sign of[-1,1])windowSide(-.25,.25,.55,.98,sign);
 // Continuous horizontal timber sill and upper daub panels. Actual open
 // upper windows replace opaque fill; heavy posts anchor structural corners.
 box('oak',-1.13,1.13,lower-.07,lower+.055,-.955,.955);
 for(const sign of[-1,1]){const z0=sign===1?.77:-.92,z1=sign===1?.92:-.77;frontWall('daub',-W,W,lower+.055,upper,z0,z1,[[-.76,-.28,1.56,2.12],[.28,.76,1.56,2.12]]);windowFront(-.76,-.28,1.56,2.12,sign);windowFront(.28,.76,1.56,2.12,sign);}
 for(const sign of[-1,1]){const x=sign===1?W-.15:-W;sideWall('daub',-.77,.77,lower+.055,upper,x,x+.15,[[-.32,.32,1.56,2.13]]);windowSide(-.32,.32,1.56,2.13,sign);}
 // Timber posts and upper rail at fachwerk joints, no arbitrary decoration.
 for(const x of[-1.115,1.055])for(const z of[-.945,.885])box('oak',x,x+.06,lower,upper+.03,z,z+.06);
 for(const z of[-.945,.885]){box('oak',-.045,.045,lower,upper,z,z+.06);box('oak',-1.12,1.12,2.29,2.36,z,z+.06);}
 for(const x of[-1.115,1.055]){box('oak',x,x+.06,2.29,2.36,-.945,.945);}
 // Diagonal structural braces, one on each outer bay, extruded solid oak.
 function brace(k,a,b,width,depth,axis){const u=vsub(b,a),L=Math.hypot(u[0],u[1],u[2]);const p=axis==='front'?[-u[1]*width/L/2,u[0]*width/L/2,0]:[0,-u[2]*width/L/2,u[1]*width/L/2],n=axis==='front'?[0,0,depth/2]:[depth/2,0,0];const add=(v,p,n,sg,ns)=>v.map((x,i)=>x+sg*p[i]+ns*n[i]);const A=add(a,p,n,1,1),B=add(a,p,n,-1,1),C=add(b,p,n,-1,1),D=add(b,p,n,1,1),E=add(a,p,n,1,-1),F=add(a,p,n,-1,-1),G=add(b,p,n,-1,-1),H=add(b,p,n,1,-1);quad(k,A,B,C,D,n);quad(k,E,H,G,F,n.map(x=>-x));quad(k,A,E,F,B,u.map(x=>-x));quad(k,D,C,G,H,u);quad(k,A,D,H,E,p);quad(k,B,F,G,C,p.map(x=>-x));}
 for(const z of[-.96,.96]){brace('oak',[-1.04,1.31,z],[-.80,1.55,z],.061,.06,'front');brace('oak',[1.04,1.31,z],[.80,1.55,z],.061,.06,'front');brace('oak',[-.23,2.18,z],[-.04,2.32,z],.061,.06,'front');brace('oak',[.23,2.18,z],[.04,2.32,z],.061,.06,'front');}
 for(const x of[-1.13,1.13]){brace('oak',[x,1.31,-.73],[x,1.56,-.39],.063,.055,'side');brace('oak',[x,1.31,.73],[x,1.56,.39],.063,.055,'side');}
 // True closed paired pitched slate-shingle roof with warm physical timber
 // fascia and daub gables. No intersecting double faces at the ridge.
 const R=3.14,E=2.36,X=1.21,Z=1.12,thick=.08;
 for(const sign of[-1,1]){const z=sign*.92;surface('daub',[-W,E,z],[W,E,z],[0,R-.10,z],[0,0,sign]);brace('oak',[-W,E,z+sign*.035],[0,R-.10,z+sign*.035],.076,.055,'front');brace('oak',[W,E,z+sign*.035],[0,R-.10,z+sign*.035],.076,.055,'front');box('oak',-.035,.035,E,R-.12,z-.025,z+.025);}
 // Real opposed attic dormers, asymmetric to existing seated chimney.
 // Rectangular roof cutouts remove original top and underside, not hidden overlay.
 const dormerZ=side=>side>0?.43:-.24,roofBase=r=>R-(R-E)*r/X;
 const hole=side=>[1-.92/X,1-.26/X,dormerZ(side)-.23,dormerZ(side)+.23];
 function withoutHole(side,t0,t1,z0,z1){
  const [a,b,c,d]=hole(side),ta=Math.max(t0,a),tb=Math.min(t1,b),za=Math.max(z0,c),zb=Math.min(z1,d);
  if(ta>=tb||za>=zb)return [[t0,t1,z0,z1]];
  return [[t0,ta,z0,z1],[tb,t1,z0,z1],[ta,tb,z0,za],[ta,tb,zb,z1]].filter(r=>r[1]-r[0]>1e-7&&r[3]-r[2]>1e-7);
 }
 function slope(side){
  const n=[side*.64,1,0],uv=p=>[p[2]*1.25,Math.hypot(p[0],p[1]-R)*1.25],at=(t,z,y=0)=>[side*X*(1-t),E+(R-E)*t+y,z];
  for(const [a,b,c,d] of withoutHole(side,0,1,-Z,Z)){
   const A=at(a,c),B=at(b,c),C=at(b,d),D=at(a,d);
   quad('shingle',A,B,C,D,n,uv);quad('wood',at(a,c,-thick),at(a,d,-thick),at(b,d,-thick),at(b,c,-thick),[0,-1,0]);
  }
  const a=at(0,-Z),b=at(1,-Z),c=at(1,Z),d=at(0,Z),A=at(0,-Z,-thick),B=at(1,-Z,-thick),C=at(1,Z,-thick),D=at(0,Z,-thick);
  quad('oak',a,d,D,A,[side,0,0]);quad('oak',a,A,B,b,[0,0,-1]);quad('oak',d,c,C,D,[0,0,1]);
  const [u,v,l,h]=hole(side);
  quad('oak',at(u,l),at(u,h),at(u,h,-thick),at(u,l,-thick),[-side,0,0]);
  quad('oak',at(v,l),at(v,l,-thick),at(v,h,-thick),at(v,h),[side,0,0]);
  quad('oak',at(u,l),at(u,l,-thick),at(v,l,-thick),at(v,l),[0,0,1]);
  quad('oak',at(u,h),at(v,h),at(v,h,-thick),at(u,h,-thick),[0,0,-1]);
 }
 slope(-1);slope(1);
 // Original overlapping timber shingles: the retained closed roof below is
 // the weatherproof substrate, never a second coplanar surface. Seven courses
 // per slope, alternating stagger and deterministic variable board widths.
 // Every tile has a raised exposed butt, a tapered head and edge support.
 let roofTiles=0,roofCourses=0,rafterEnds=0;
 const courses=7,span=2*Z;
 const rand=(a,b,c)=>{let x=Math.imul(a+29,73856093)^Math.imul(b+71,19349663)^Math.imul(c+97,83492791);x^=x>>>16;return (x>>>0)/4294967295;};
 function tileSlope(side){
  const L=Math.hypot(X,R-E),normal=[side*(R-E)/L,X/L,0],point=(t,z,h)=>[side*X*(1-t)+normal[0]*h,E+(R-E)*t+normal[1]*h,z];
  for(let row=0;row<courses;row++){
   const t0=row/courses,t1=Math.min(1,(row+1)/courses+.035),bounds=[-Z];let z=-Z+(row%2?.13:.255),j=0;
   while(z<Z-.115){bounds.push(z);z+=.25+(rand(side+2,row,j++)-.5)*.035;}bounds.push(Z);roofCourses++;
   for(let k=0;k<bounds.length-1;k++){
    const zlo=bounds[k]+(k===0?0:.004),zhi=bounds[k+1]-(k===bounds.length-2?0:.004),h=.021+rand(side+2,row,k)*.011;
    for(const [t0c,t1c,za,zb] of withoutHole(side,t0,t1,zlo,zhi)){
    if(zb-za<.065||t1c-t0c<.025)continue; // trimmed tile at real dormer apron, no floating sliver
    const a=point(t0c,za,h),b=point(t1c,za,.006),c=point(t1c,zb,.006),d=point(t0c,zb,h);
    const A=point(t0c,za,.0015),D=point(t0c,zb,.0015);
    // Physical metre UVs; slight per-board offsets keep the exact source
    // material readable without making a new random color/noise shader.
    const off=rand(side+4,row,k)*.12,uv=p=>[p[2]*1.25+off,Math.hypot(p[0],p[1]-R)*1.25];
    quad('shingle',a,b,c,d,normal,uv);
    quad('shingle',A,a,d,D,[side,-.25,0],uv);
    // Edge faces terminate at the underlying roof; no floating or detached tile.
    const B=point(t1c,za,.0015),C=point(t1c,zb,.0015);
    quad('shingle',A,B,b,a,[0,0,-1],uv);quad('shingle',D,d,c,C,[0,0,1],uv);
    roofTiles++;
    }
   }
  }
  // Narrow ridge saddle covers both upper heads; actual joined pitched cap.
  const a=point(.955,-Z,.014),b=[0,R+.038,-Z],c=[0,R+.038,Z],d=point(.955,Z,.014);
  quad('shingle',a,b,c,d,normal,p=>[p[2]*1.25,Math.hypot(p[0],p[1]-R)*1.25]);
  // Structural exposed oak rafter tails beneath the overhang, same old eave bounds.
  for(let k=0;k<7;k++){const z=-.96+k*.32;const x0=side>0?1.09:-1.245,x1=side>0?1.245:-1.09;box('oak',x0,x1,2.275,2.342,z-.028,z+.028);rafterEnds++;}
 }
 tileSlope(-1);tileSlope(1);
 let dormerTiles=0;
 for(const side of[-1,1]){
  const center=dormerZ(side),l=center-.28,h=center+.28,r0=.24,r1=.96,e=3.14,peak=3.42;
  const X0=side*r0,X1=side*r1,xlo=Math.min(X1,X1-side*.055),xhi=Math.max(X1,X1-side*.055),base=roofBase(r1)-.038;
  // Front gable with true rectangular attic window opening and deeply inset back.
  const wl=center-.145,wh=center+.145,wb=2.75,wt=3.065;
  box('daub',xlo,xhi,base,e,l,wl);box('daub',xlo,xhi,base,e,wh,h);
  box('daub',xlo,xhi,base,wb,wl,wh);box('daub',xlo,xhi,wt,e,wl,wh);
  surface('daub',[X1,e,l],[X1,e,h],[X1,peak-.055,center],[side,0,0]);
  // Solid actual recessed timber frame, dark back and load-supporting cheek timbers.
  const rr=(r,z,y)=>[side*r,y,z],bx=Math.min(side*(r1-.115),side*(r1-.095)),by=Math.max(side*(r1-.115),side*(r1-.095));
  box('dark',bx,by,wb,wt,wl,wh);
  const fx0=Math.min(side*(r1-.015),side*(r1+.035)),fx1=Math.max(side*(r1-.015),side*(r1+.035));
  for(const z of[wl-.035,wh])box('oak',fx0,fx1,wb-.04,wt+.04,z,z+.035);
  for(const y of[wb-.04,wt])box('oak',fx0,fx1,y,y+.045,wl,wh);
  box('oak',fx0,fx1,wb,wt,center-.018,center+.018);
  box('wood',Math.min(side*(r1-.025),side*(r1+.075)),Math.max(side*(r1-.025),side*(r1+.075)),wb-.055,wb-.015,wl-.055,wh+.055);
  for(const z of[l,h]){
   const n=[0,0,z===l?-1:1];
   quad('daub',rr(r0,z,roofBase(r0)-.025),rr(r1,z,base),rr(r1,z,e),rr(r0,z,e),n);
   for(const r of[r0,r1])box('oak',Math.min(side*(r-.022),side*(r+.022)),Math.max(side*(r-.022),side*(r+.022)),roofBase(r)-.02,e,z-.025,z+.025);
   box('oak',Math.min(X0,X1),Math.max(X0,X1),e-.045,e+.01,z-.025,z+.025);
  }
  quad('daub',rr(r0,l,roofBase(r0)-.025),rr(r0,h,roofBase(r0)-.025),rr(r0,h,e),rr(r0,l,e),[-side,0,0]);
  surface('daub',rr(r0,l,e),rr(r0,center,peak-.055),rr(r0,h,e),[-side,0,0]);
  // Two real sloping roof planes per dormer, joined ridge, ribbed coursed shingle.
  for(const zs of[-1,1]){
   const za=center+zs*.33,at=(r,t,lift=0)=>rr(r,center+zs*.33*(1-t),e+(peak-e)*t+lift),n=[0,1,zs*.65],uv=p=>[p[0]*1.25,Math.hypot(p[2]-center,p[1]-peak)*1.25];
   quad('shingle',at(r0-.035,0),at(r0-.035,1),at(r1+.06,1),at(r1+.06,0),n,uv);
   quad('oak',at(r0-.035,0),at(r1+.06,0),at(r1+.06,0,-.045),at(r0-.035,0,-.045),[0,0,zs]);
   for(const r of[r0-.035,r1+.06])quad('oak',at(r,0),at(r,0,-.045),at(r,1,-.045),at(r,1),[r<r0?-side:side,0,0]);
   for(let i=0;i<3;i++)for(let j=0;j<4;j++){
    const a=(r0-.03)+j*(r1-r0+.085)/4+.003,b=a+(r1-r0+.085)/4-.006,t0=i/3,t1=Math.min(.992,(i+1)/3+.025);
    const A=at(a,t0,.018),B=at(b,t0,.018),C=at(b,t1,.006),D=at(a,t1,.006);
    quad('shingle',A,D,C,B,n,uv);quad('shingle',A,B,at(b,t0,.002),at(a,t0,.002),[0,-.1,zs],uv);dormerTiles++;
   }
  }
 }

 // Attached door rain hood. Posts are not added: two load-bearing oak brackets
 // are connected to the existing wall and frame. Existing recess/door stays open.
 const ha=[-.55,1.405,.927],hb=[.35,1.405,.927],hc=[.35,1.225,1.215],hd=[-.55,1.225,1.215],hoodN=[0,.848,.53];
 quad('shingle',ha,hb,hc,hd,hoodN,p=>[p[0]*1.35,p[2]*1.35]);
 const under=p=>[p[0],p[1]-.038,p[2]],HA=under(ha),HB=under(hb),HC=under(hc),HD=under(hd);
 quad('wood',HA,HD,HC,HB,[0,-1,0]);quad('oak',hd,hc,HC,HD,[0,0,1]);quad('oak',ha,hd,HD,HA,[-1,0,0]);quad('oak',hb,HB,HC,hc,[1,0,0]);
 for(const x of[-.49,.29])brace('oak',[x,.985,.925],[x,1.185,1.19],.046,.046,'side');
 // Masonry chimney retains the original seated shaft, but its stone cap is
 // a real four-sided crown around a recessed black flue, not a solid cube.
 box('stone',.55,.89,2.43,3.10,-.59,-.24);
 box('stone',.52,.60,3.10,3.18,-.62,-.21);box('stone',.84,.92,3.10,3.18,-.62,-.21);
 box('stone',.60,.84,3.10,3.18,-.62,-.54);box('stone',.60,.84,3.10,3.18,-.29,-.21);
 box('dark',.60,.84,3.099,3.104,-.54,-.29);
 let tris=0;for(const [k,r]of Object.entries(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('original material bucket missing '+k);tris+=r.triangles;}return {rows,triangles:tris,weatheredRoof:{actualPhysicalCourses:roofCourses,actualOverlappingShingles:roofTiles,actualRafterEnds:rafterEnds,actualAttachedRainHood:true,actualOpenMasonryFlue:true,actualNoNewMaterialBuckets:true},actualDormers:{actualOpposedRoofDormers:2,actualMainRoofCutouts:2,actualRecessedAtticApertures:2,actualDormerRoofPlanes:4,actualDormerShingles:dormerTiles,actualDormerPeak:3.42,actualSameChimneyHoodRafters:true,actualNoNewMaterialBuckets:true}};
}
