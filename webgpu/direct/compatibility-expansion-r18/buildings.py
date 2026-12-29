"""R18 paid house: original jettied medieval hall with a real covered entrance.
Own exact Warden 9-cell native housing and six existing licensed material families."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R18 exact architecture anchor '+a[:100])
 return s.replace(a,b,1)
def transform_scene(s):
 return once(s,'./compatibility-r17-town-pilot.mjs','./compatibility-r18-town-pilot.mjs')

HOUSE=r'''
export const HOUSE_FRONTAGE=Object.freeze({wall:[2.14,1.67],roof:[2.44,2.20],foundation:[2.30,2.26],ridge:3.64,lowerTop:1.16,upperTop:2.32,door:[-.30,.30,1.05],sourceMaterials:['stone','daub','oak','wood','shingle','dark']});
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function matureHouseFrontageGeometry(){
 const rows=Object.fromEntries(HOUSE_FRONTAGE.sourceMaterials.map(k=>[k,{positions:[],normals:[],uv:[],indices:[],colors:[]}]));
 const tint={stone:[.90,.91,.88],daub:[1,.965,.88],oak:[.78,.72,.61],wood:[.93,.84,.72],shingle:[.96,.92,.84],dark:[1,1,1]};
 function tri(k,a,b,c,out,uv=null,variation=1){
  let n=cross(sub(b,a),sub(c,a));if(n.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];n=n.map(v=>-v)}const l=Math.hypot(...n);if(!(l>1e-9))throw Error('R18 degenerate house geometry');n=n.map(v=>v/l);
  const r=rows[k],base=r.positions.length/3,axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='shingle'?1.36:k==='stone'?.72:1.05;
  for(const p of[a,b,c]){if(Math.abs(p[0])>1.245||Math.abs(p[2])>1.245||p[1]<0||!p.every(Number.isFinite))throw Error('R18 exact authored envelope');
   r.positions.push(...p);r.normals.push(...n);r.uv.push(...(uv?uv(p):axis===1?[p[0]*rep,p[2]*rep]:axis===0?[p[2]*rep,p[1]*rep]:[p[0]*rep,p[1]*rep]));
   const varg=k==='dark'?1:variation*(.95+.05*Math.cos(p[0]*8+p[2]*13+p[1]*5));r.colors.push(...tint[k].map(v=>Math.max(.04,Math.min(1,v*varg))));}r.indices.push(base,base+1,base+2);}
 const quad=(k,a,b,c,d,n,uv=null,v=1)=>{tri(k,a,b,c,n,uv,v);tri(k,a,c,d,n,uv,v);};
 function box(k,x0,x1,y0,y1,z0,z1,v=1){if(!(x0<x1&&y0<y1&&z0<z1))throw Error('R18 solid bounds');const[a,b,c,d,e,f,g,h]=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];quad(k,a,b,c,d,[0,-1,0],null,v);quad(k,e,f,g,h,[0,1,0],null,v);quad(k,a,d,h,e,[-1,0,0],null,v);quad(k,b,c,g,f,[1,0,0],null,v);quad(k,a,b,f,e,[0,0,-1],null,v);quad(k,d,c,g,h,[0,0,1],null,v);}
 function frame(axis,s,at){let a=axis==='x';return(k,u0,u1,y0,y1,inset0,inset1,v=1)=>{const q0=at+s*inset0,q1=at+s*inset1;if(a)box(k,Math.min(q0,q1),Math.max(q0,q1),y0,y1,u0,u1,v);else box(k,u0,u1,y0,y1,Math.min(q0,q1),Math.max(q0,q1),v)};}
 function beam(a,b,width,depth,axis,kind='oak'){const d=sub(b,a),l=Math.hypot(...d),n=axis==='x'?[depth/2,0,0]:[0,0,depth/2],p=axis==='x'?[0,-d[2]*width/l/2,d[1]*width/l/2]:[-d[1]*width/l/2,d[0]*width/l/2,0],add=(v,u,t)=>v.map((q,i)=>q+u*p[i]+t*n[i]);const A=add(a,1,1),B=add(a,-1,1),C=add(b,-1,1),D=add(b,1,1),E=add(a,1,-1),F=add(a,-1,-1),G=add(b,-1,-1),H=add(b,1,-1);quad(kind,A,B,C,D,n);quad(kind,E,H,G,F,n.map(q=>-q));quad(kind,A,E,F,B,d.map(q=>-q));quad(kind,D,C,G,H,d);quad(kind,A,D,H,E,p);quad(kind,B,F,G,C,p.map(q=>-q));}
 let windows=0,doors=0;
 function facade(axis,sign,at,a,b,y0,y1,k,ops){const f=frame(axis,sign,at);let c=a;for(const [lo,hi,bot,top,type] of ops){
  if(lo>c)f(k,c,lo,y0,y1,-.125,0);if(bot>y0)f(k,lo,hi,y0,bot,-.125,0);if(top<y1)f(k,lo,hi,top,y1,-.125,0);c=hi;
  f('dark',lo,hi,bot,top,-.125,-.105);const w=.044;
  f('oak',lo-w,lo,bot,top+.023,-.01,.035);f('oak',hi,hi+w,bot,top+.023,-.01,.035);f('oak',lo-w,hi+w,top,top+w,-.012,.035);
  if(type==='door'){doors++;f('wood',lo+.016,hi-.016,bot+.018,top-.018,-.103,-.069);for(const frac of [.22,.75]){const y=bot+(top-bot)*frac;f('oak',lo+.035,hi-.035,y,y+.037,-.068,-.043);}f('stone',lo-.04,hi+.04,bot-.045,bot+.004,0,.10);}
  else{windows++;f('stone',lo-.048,hi+.048,bot-.036,bot,0,.067);f('oak',(lo+hi)/2-.018,(lo+hi)/2+.018,bot,top,-.025,.024);if(hi-lo>.42){f('oak',lo,hi,(top+bot)/2-.018,(top+bot)/2+.018,-.023,.024);}f('wood',lo-.09,lo-.045,bot+.012,top-.012,.006,.032);f('wood',hi+.045,hi+.09,bot+.012,top-.012,.006,.032);}
 }if(c<b)f(k,c,b,y0,y1,-.125,0);return f;}
 const L=1.16,U=2.32,R=3.64,front=.67,back=-.99,upperFront=.72,upperBack=-1.05;
 // Heavy full-length stone lower hall and a true broad timber jetty above.
 box('stone',-1.15,1.15,0,.12,-1.10,.76);box('stone',-.57,.57,0,.065,.76,1.22);
 facade('z',-1,back,-1.04,1.04,.12,L,'stone',[[-.73,-.32,.58,1.02,'window'],[.32,.73,.58,1.02,'window']]);
 facade('z',1,front,-1.04,1.04,.12,L,'stone',[[-.82,-.49,.56,.99,'window'],[-.30,.30,.125,1.06,'door'],[.49,.82,.56,.99,'window']]);
 for(const s of[-1,1])facade('x',s,s*1.06,back,front,.12,L,'stone',[[-.71,-.34,.58,1.02,'window'],[.01,.39,.58,1.02,'window']]);
 box('oak',-1.12,1.12,L-.06,L+.105,upperBack,upperFront);
 const up=(axis,sign,at,lo,hi,ops)=>{const f=facade(axis,sign,at,lo,hi,L+.10,U,'daub',ops);for(const x of[lo,hi-.075])f('oak',x,x+.065,L+.065,U+.02,-.009,.042);for(const y of [L+.14,U-.063])f('oak',lo,hi,y,y+.059,-.01,.04);return f;};
 up('z',1,upperFront,-1.10,1.10,[[-.93,-.54,1.54,2.08,'window'],[-.38,.38,1.53,2.11,'window'],[.54,.93,1.54,2.08,'window']]);
 up('z',-1,upperBack,-1.10,1.10,[[-.79,-.36,1.54,2.10,'window'],[.36,.79,1.54,2.10,'window']]);
 for(const s of[-1,1]){up('x',s,s*1.10,upperBack+.02,upperFront-.02,[[-.78,-.47,1.53,2.08,'window'],[-.23,.14,1.56,2.11,'window'],[.36,.62,1.53,2.08,'window']]);
  for(const z of[-.93,-.21,.48])beam([s*1.05,.90,z],[s*1.143,1.34,z],.066,.038,'z');
  for(const z of[-.40,.19])beam([s*1.121,1.32,z-.06],[s*1.121,1.60,z+.06],.061,.046,'x');
 }
 for(const x of[-.98,-.48,.48,.98]){beam([x,.92,front],[x,1.32,upperFront+.047],.065,.04,'x');beam([x,.92,back],[x,1.32,upperBack-.047],.065,.04,'x');}
 // Tower-free principal gables, exposed truss members and actual open loft
 // vents. Build facade as strips around the vent (not painted-on windows).
 for(const s of[-1,1]){
  const z=s===1?upperFront:upperBack,n=[0,0,s],point=(x,y)=>[x,y,z],f=frame('z',s,z);
  // Triangular lower stretches and sloping upper stretches flank the central vent.
  const left=-1.10,right=1.10,yv=2.67,yt=3.08,w=.18,ridge=0;
  const xAt=y=>1.10*(R-y)/(R-U);
  quad('daub',point(left,U),point(-w,U),point(-w,yv),point(-xAt(yv),yv),n);
  quad('daub',point(w,U),point(right,U),point(xAt(yv),yv),point(w,yv),n);
  quad('daub',point(-w,U),point(w,U),point(w,yv),point(-w,yv),n);
  quad('daub',point(-xAt(yv),yv),point(-w,yv),point(-w,yt),point(-xAt(yt),yt),n);
  quad('daub',point(w,yv),point(xAt(yv),yv),point(xAt(yt),yt),point(w,yt),n);
  tri('daub',point(-xAt(yt),yt),point(xAt(yt),yt),point(0,R),n);
  f('dark',-w,w,yv,yt,-.14,-.12);f('oak',-w-.045,-w,yv,yt+.045,-.025,.036);f('oak',w,w+.045,yv,yt+.045,-.025,.036);f('oak',-w-.045,w+.045,yt,yt+.045,0,.035);f('wood',-w+.04,w-.04,yv+.13,yv+.17,-.026,.018);f('wood',-w+.04,w-.04,yv+.26,yv+.30,-.026,.018);
  for(const xx of[-1,1]){const zz=z+s*.024;
    beam([xx*1.07,U+.018,zz],[0,R-.042,zz],.078,.043,'z');
    beam([xx*.48,U+.03,zz],[xx*.21,2.64,zz],.058,.039,'z');
  }f('oak',-1.10,1.10,U-.057,U+.022,0,.041);
 }
 // Main roof: two fully connected steep tiled roof slopes running along the
 // whole hall, 16 physical courses and shaded projecting eaves.
 let tiles=0,courses=0;
 const roofPoint=(s,a,b,h=0)=>[s*1.22*a,R+(U-.045-R)*a+h,-1.215+2.09*b];
 for(const sign of [-1,1]){
  const n=[sign*1.31,1,0],P=(a,b,h=0)=>roofPoint(sign,a,b,h),uv=p=>[p[2]*1.36,p[1]*1.36];
  quad('shingle',P(0,0),P(1,0),P(1,1),P(0,1),n,uv);quad('wood',P(0,0,-.06),P(0,1,-.06),P(1,1,-.06),P(1,0,-.06),[0,-1,0]);quad('oak',P(1,0),P(1,1),P(1,1,-.08),P(1,0,-.08),[sign,0,0]);
  for(const b of [0,1])quad('oak',P(0,b),P(1,b),P(1,b,-.065),P(0,b,-.065),[0,0,b?1:-1]);
  for(let i=0;i<8;i++){courses++;const a0=i/8,a1=(i+1)/8,steps=[0];for(let j=1;j<9;j++)steps.push((j+(i%2?.31:0))/9);steps.push(1);
   for(let j=0;j<steps.length-1;j++){const b0=steps[j]+(j===0?0:.002),b1=steps[j+1]-(j===steps.length-2?0:.002),v=.85+.13*((i*7+j*3)%11)/10;quad('shingle',P(a0,b0,.014),P(a1,b0,.038),P(a1,b1,.038),P(a0,b1,.014),n,uv,v);quad('shingle',P(a1,b0,.038),P(a1,b0,.005),P(a1,b1,.005),P(a1,b1,.038),[sign,.2,0],uv,v*.86);tiles++;}
  }
 }
 for(let i=0;i<10;i++){const z=-1.20+i*.206;box('shingle',-.053,.053,R+.005,R+.061,z,z+.199,.97);}
 // Covered street entrance: a genuine structural oak framed lean-to
 // supported by two masonry footings, sloping shingled rain canopy.
 const PX=.60,PZ0=.64,PZ1=1.235,PY0=1.48,PY1=1.24;
 for(const sign of[-1,1]){const x=sign*.485;box('stone',x-.09,x+.09,.06,.25,1.00,1.18);box('oak',x-.051,x+.051,.25,PY1,1.04,1.14);
  beam([x,.91,1.092],[x-.14*sign,1.20,1.092],.065,.064,'z');}
 box('oak',-.53,.53,PY1-.095,PY1,1.04,1.15);box('oak',-.58,.58,PY0-.10,PY0,PZ0,PZ0+.08);
 const PL=(a,b,h=0)=>[-PX+2*PX*b,PY0+(PY1-PY0)*a+h,PZ0+(PZ1-PZ0)*a],pn=[0,1,1];
 quad('shingle',PL(0,0),PL(1,0),PL(1,1),PL(0,1),pn);quad('wood',PL(0,0,-.048),PL(0,1,-.048),PL(1,1,-.048),PL(1,0,-.048),[0,-1,0]);
 for(const b of [0,1])quad('oak',PL(0,b),PL(1,b),PL(1,b,-.06),PL(0,b,-.06),[b?1:-1,0,0]);
 for(let i=0;i<4;i++){courses++;for(let j=0;j<6;j++){const a=i/4,b=(i+1)/4,c=j/6,d=(j+1)/6;quad('shingle',PL(a,c,.013),PL(b,c,.035),PL(b,d,.035),PL(a,d,.013),pn,null,.9+.08*((i+j)%4)/3);quad('shingle',PL(b,c,.035),PL(b,c,.005),PL(b,d,.005),PL(b,d,.035),[0,.3,1]);tiles++;}}
 // Strong rear side masonry chimney and true hollow flue.
 box('stone',.63,.92,2.28,3.72,-.86,-.52);box('stone',.60,.95,3.64,3.73,-.89,-.49);
 for(const [x0,x1,z0,z1] of [[.60,.67,-.89,-.49],[.88,.95,-.89,-.49],[.67,.88,-.89,-.82],[.67,.88,-.56,-.49]])box('stone',x0,x1,3.73,3.91,z0,z1);
 box('dark',.67,.88,3.72,3.74,-.82,-.56);
 let tris=0;for(const r of Object.values(rows)){r.triangles=r.indices.length/3;if(!r.triangles)throw Error('R18 source material bucket');tris+=r.triangles;}
 return {rows,triangles:tris,actualR18GuildHouse:{actualLongHallJetty:true,actualPrincipalRoofSections:2,actualEntranceCanopy:true,actualEntranceSupports:2,actualPhysicalShingles:tiles,actualRoofCourses:courses,actualRecessedWindows:windows,actualRecessedDoorways:doors,actualGableLoftVents:2,actualOpenMasonryFlue:true,actualNoNewMaterialBuckets:true,actualRoofPeak:3.701,actualChimneyPeak:3.91}};
}
'''
def transform_house(s,n):
 s=once(s,'./compatibility-r14-house-geometry.mjs','./compatibility-r18-house-geometry.mjs')
 s=once(s,'if(data.triangles!==4113||data.actualR14CrossGabledHouse.actualRoofSlopeSections!==5||data.actualR14CrossGabledHouse.actualPhysicalShingles!==231||data.actualR14CrossGabledHouse.actualRoofCourses!==35)',f'if(data.triangles!=={n}||data.actualR18GuildHouse.actualPrincipalRoofSections!==2||data.actualR18GuildHouse.actualPhysicalShingles!==168||data.actualR18GuildHouse.actualRoofCourses!==20||data.actualR18GuildHouse.actualEntranceSupports!==2)')
 s=once(s,'exact original R14 cross-gabled architecture budget','exact original R18 jettied guild house architecture budget')
 s=once(s,'original asymmetric cross-gabled late-medieval merchant house, true jettied upper storey over L-plan stone hall, connected valley-cut tile roof and large recessed framed windows','original late-medieval gabled guild house, genuine stone base and broad timber jetty, continuous steep tiled roof, open masonry flue and column-supported street canopy')
 s=once(s,'actualR14CrossGabledHouse:{...data.actualR14CrossGabledHouse','actualR18GuildHouse:{...data.actualR18GuildHouse')
 s=once(s,'actual_roof_chimney_height:3.83,actual_openings:{lower_door:1,lower_windows:5,upper_windows:7}','actual_roof_chimney_height:3.91,actual_openings:{doors:data.actualR18GuildHouse.actualRecessedDoorways,windows:data.actualR18GuildHouse.actualRecessedWindows,loft_vents:2}')
 return s
def transform_town(s,n):
 s=once(s,'./compatibility-r14-house-frontage.mjs','./compatibility-r18-house-frontage.mjs')
 s=once(s,'triangles(node)!==4113||!composed?.evidence.original_authored_geometry',f'triangles(node)!=={n}||!composed?.evidence.original_authored_geometry||composed?.evidence?.actualR18GuildHouse?.actualEntranceSupports!==2')
 s=once(s,'actualSourceTriangles:4113,',f'actualSourceTriangles:{n},')
 s=once(s,'candidateMatureHouse?4113:10982',f'candidateMatureHouse?{n}:10982')
 return s
def overlay(p):
 d=Path(p)/'runtime';n=TRIANGLES
 return {'runtime/compatibility-r18-house-geometry.mjs':HOUSE.encode(),'runtime/compatibility-r18-house-frontage.mjs':transform_house((d/'compatibility-r14-house-frontage.mjs').read_text(),n).encode(),'runtime/compatibility-r18-town-pilot.mjs':transform_town((d/'compatibility-r17-town-pilot.mjs').read_text(),n).encode()}
TRIANGLES=4502
